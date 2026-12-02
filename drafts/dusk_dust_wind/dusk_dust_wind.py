"""Beanfx draft: low dusk dust and wind over the Pale Bastion strip (side view, seamless loop)."""

import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "kit"))

import export as ex
import facing as fc
import fxkit
import fxlib as fl
import light as lt
import pfx

NAME = "dusk_dust_wind"
W, H = 192, 108
FPS = 24
FRAMES = 48
PIVOT = (0, 108)
SEED = 520
LOOP = True
TAU = math.tau

PALETTE = [
    "#3a2438",    # 0 shadow
    "#6b4630",    # 1 deep
    "#a9713f",    # 2 mid
    "#d9a45f",    # 3 light
    "#f2d7a2",    # 4 pale
    "#ffb45c",    # 5 sun
    "#fff1cf",    # 6 core
    "#a9713f66",  # 7 haze mid
    "#d9a45f40",  # 8 haze light
    "#3a243855",  # 9 haze shadow
]

WARM = np.array([1.0, 0.706, 0.361])  # #ffb45c

BANDS = (
    dict(y=90.5, h=7.0, ph=0.10, seed=3, n=0.0),
    dict(y=80.0, h=5.2, ph=0.42, seed=11, n=0.35),
    dict(y=70.0, h=4.0, ph=0.78, seed=29, n=0.68),
)

XS = np.arange(W) + 0.5
X = np.broadcast_to(XS[None, :], (H, W)).astype(float)
Y = np.broadcast_to((np.arange(H) + 0.5)[:, None], (H, W)).astype(float)
XM = W - X  # mirrored grid so fxkit's top-left light lands top-right
C = SimpleNamespace(x=X.copy(), y=Y.copy())


def smoothstep(a, b, v):
    t = np.clip((v - a) / max(b - a, 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


WIN = smoothstep(2.0, 18.0, XS) * smoothstep(2.0, 18.0, W - XS)

_GRAINS = {}


def grains(seed):
    if seed in _GRAINS:
        return _GRAINS[seed]
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(44):
        out.append(dict(
            x0=rng.uniform(0.0, W),
            gy=rng.uniform(97.5, 104.0),
            hop=rng.uniform(2.0, 8.5),
            cyc=int(rng.choice((4, 6, 8))),
            ph=rng.random(),
            size=1 if rng.random() < 0.82 else 2,
            tone=int(rng.choice((2, 3, 3, 3, 4))),
            trail=rng.random() < 0.5,
            thr=0.10 + 0.45 * rng.random(),
        ))
    _GRAINS[seed] = out
    return out


def breath(f):
    return 0.78 + 0.22 * math.cos(TAU * (f - 30) / FRAMES)


def band_columns(f, seed):
    """Thickness, centre and sunward light per column for every low dust band."""
    s = X - 4.0 * f
    n1 = fl.noise(s, Y, 30.0, seed, period=(W, 200.0))
    n2 = fl.noise(s, Y, 11.0, seed + 7, period=(W, 200.0))
    n3 = fl.noise(s, Y, 5.0, seed + 13, period=(W, 200.0))
    dens = 0.62 * n1 + 0.38 * n2
    b = breath(f)
    out = []
    for k, band in enumerate(BANDS):
        iy = min(H - 1, max(0, int(round(band["y"]))))
        lit = smoothstep(0.28, 0.96, XS / W) * (0.55 + 0.45 * n2[iy])
        gw = 0.5 + 0.5 * np.sin(TAU * (XS / W - f / FRAMES) + band["ph"] * TAU)
        th = (band["h"] * WIN * (0.30 + 1.15 * dens[iy]) * (0.45 + 0.75 * gw) * b + 0.35)
        cy = (band["y"]
              + 1.6 * np.sin(TAU * (XS / 58.0 - 3.0 * f / FRAMES + k * 0.35))
              + 0.8 * np.sin(TAU * (XS / 23.0 + 2.0 * f / FRAMES + band["ph"])))
        out.append((th, cy, lit, n3[iy]))
    return out


def draw_bands(m, f, seed):
    for th, cy, lit, grain in band_columns(f, seed):
        for x in range(W):
            h = th[x]
            if h < 1.1:
                continue
            top = cy[x] - h / 2.0
            bot = top + h
            y0 = max(1, int(math.floor(top)))
            y1 = min(H - 2, int(math.ceil(bot)))
            span = max(bot - top, 1e-6)
            for yy in range(y0, y1 + 1):
                t = (yy + 0.5 - top) / span
                if t < 0.0 or t > 1.0:
                    continue
                if t < 0.22 and grain[yy] < 0.30:  # ragged crest, no dither on the mass
                    continue
                if t < 0.16:
                    tone = 4 if lit[x] > 0.42 else 3
                    if lit[x] > 0.80 and grain[yy] > 0.84:
                        tone = 6
                elif t < 0.44:
                    tone = 3
                elif t < 0.76:
                    tone = 2
                elif t < 0.93:
                    tone = 1
                else:
                    tone = 0
                m[yy, x] = tone


def draw_wisps(m, f, seed):
    for k, band in enumerate(BANDS):
        for i in range(7):
            x = (i * (W / 7.0) + band["ph"] * W + 4.0 * f) % W
            r = (2.0 + 2.3 * fxkit.hsh(i + k * 17, seed)) * (0.80 + 0.45 * math.sin(TAU * (f / FRAMES) + i))
            if r < 1.5 or x - r < 4.0 or x + r > W - 5.0:
                continue
            y = band["y"] + 2.0 * math.sin(TAU * (i / 7.0 - f / FRAMES * 2.0 + k * 0.3))
            fxkit.puff(m, XM, Y, W - x, y, r, (1, 2, 3), brk=0.16,
                       seed=seed + i + k * 23, ph=TAU * (2.0 * f / FRAMES) + i * 0.4)


def draw_grains(m, f, seed):
    for i, g in enumerate(grains(seed)):
        x = (g["x0"] + 4.0 * f) % W
        if WIN[int(x)] < g["thr"]:
            continue
        t = (f * g["cyc"] / FRAMES + g["ph"]) % 1.0
        y = g["gy"] - g["hop"] * math.sin(math.pi * t)
        if 0.42 < t < 0.62:
            tone = 4
        elif 0.22 < t < 0.82:
            tone = 3
        else:
            tone = 2
        if t < 0.08 or t > 0.92:
            tone = 1
            fl.put(m, x + 0.5, g["gy"] + 1.0, 0)
        if g["trail"]:
            fl.put(m, x - 1.0, y + 0.4, 1)
            if g["size"] > 1:
                fl.put(m, x - 2.0, y + 0.4, 1)
        fl.put(m, x, y, tone)
        if g["size"] > 1:
            fl.put(m, x + 0.6, y - 0.6, 4)


def draw_haze(m, f, seed):
    s = X - 4.0 * f
    n = fl.noise(s, Y, 24.0, seed + 41, period=(W, 200.0))
    iy = 105
    for x in range(W):
        if WIN[x] < 0.18:
            continue
        if n[iy, x] > 0.58:
            m[iy, x] = 9 if n[iy, x] < 0.78 else 7
        if n[103, x] > 0.72 and WIN[x] > 0.40:
            m[103, x] = 8
    for i in range(6):
        y0 = 34.0 + i * 7.0
        length = 18 + int(14 * fxkit.hsh(i, seed))
        x = (i * 31.0 + 4.0 * f) % W
        if x < 6.0 or x + length > W - 7:
            continue
        for k in range(length):
            xx = int(x + k)
            yy = int(round(y0 + 0.35 * math.sin(TAU * (k / max(1, length - 1) + 2.0 * f / FRAMES) + i)))
            if 1 <= yy <= H - 2:
                m[yy, xx] = 8


def shade_at(f, seed=SEED):
    m = fl.empty(W, H)
    draw_haze(m, f, seed)
    draw_wisps(m, f, seed)
    draw_bands(m, f, seed)
    draw_grains(m, f, seed)
    m[[0, -1], :] = -1
    m[:, [0, -1]] = -1
    return m


def light_at(f, seed=SEED):
    L = lt.buffer(C)
    cols = band_columns(f, seed)
    for k, (th, cy, lit, _) in enumerate(cols):
        for j in range(9):
            x = 10.0 + j * (W - 20.0) / 8.0
            h = th[int(x)]
            if h < 1.4:
                continue
            y = cy[int(x)] - h / 2.0
            lt.glow(L, C, x, y, 4.2, 0.13 + 0.05 * fxkit.hsh(j, seed + k))
    for i, g in enumerate(grains(seed)):
        if i % 5:
            continue
        x = (g["x0"] + 4.0 * f) % W
        if WIN[int(x)] < 0.25:
            continue
        t = (f * g["cyc"] / FRAMES + g["ph"]) % 1.0
        if not 0.42 < t < 0.62:
            continue
        y = g["gy"] - g["hop"] * math.sin(math.pi * t)
        f0 = int(round((0.5 - g["ph"]) % 1.0 * FRAMES / g["cyc"]))
        for origin in (f0, f0 - FRAMES):
            lt.flash_at(L, C, f, origin, x, y, 1.8, 0.24, life=3)
    L = np.clip(L * WIN[None, :], 0.0, 1.0)
    L[[0, -1], :] = 0.0
    L[:, [0, -1]] = 0.0
    return np.clip(L[..., None] * WARM, 0.0, 1.0)


def render(f, seed=SEED, trace=False):
    if trace:
        shade = shade_at(f, seed)
        return shade, np.where(shade >= 0, 1, -1).astype(np.int8)
    shade = shade_at(f, seed)
    col = pfx.paint(shade, PALETTE)
    return col, light_at(f, seed), shade


def metrics(cols, lights, shades):
    on = [c[..., 3] > 0 for c in cols]
    cover = [int(a.sum()) / (W * H) for a in on]
    peak = int(np.argmax(cover))
    lum = [float((c[..., :3].mean(axis=-1) * (c[..., 3] > 0)).sum() / max(1, int((c[..., 3] > 0).sum())))
           for c in cols]
    lcover, lmean = [], []
    for c, L in zip(cols, lights):
        ys, xs = np.nonzero(c[..., 3] > 0)
        if not len(ys):
            continue
        Lm = L.max(axis=-1)
        box = np.clip(Lm[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 0.0, 1.0)
        sel = box > 0.03
        lcover.append(float(sel.mean()))
        lmean.append(float(box[sel].mean()) if sel.any() else 0.0)
    seam = int((np.any(cols[-1] != cols[0], axis=-1)).sum())
    steps = [int((np.any(cols[i] != cols[i + 1], axis=-1)).sum()) for i in range(len(cols) - 1)]
    edge_ok = not any(a[[0, -1], :].any() or a[:, [0, -1]].any() for a in on)
    return dict(peak=peak, cover=float(np.median(cover)), mean=float(np.median(lum)),
                light_cover=float(np.median(lcover)), light_mean=float(np.median(lmean)),
                peak_px=int(on[peak].sum()), seam=seam,
                step_med=int(np.median(steps)), edge_ok=edge_ok)


def build():
    out = HERE / "out"
    out.mkdir(parents=True, exist_ok=True)
    cols, lights, shades = [], [], []
    for f in range(FRAMES):
        col, lit, shade = render(f)
        cols.append(col)
        lights.append(lit)
        shades.append(shade)

    finals = [pfx.composite(c, l) for c, l in zip(cols, lights)]
    m = metrics(cols, lights, shades)
    peak = m["peak"]
    Image.fromarray(pfx.paint(shades[peak], PALETTE)).save(out / "peak_base.png")
    Image.fromarray(finals[peak]).save(out / "peak_1x.png")
    Image.fromarray(finals[peak]).resize((W * 4, H * 4), Image.NEAREST).save(out / "peak_4x.png")
    pfx.strip(finals, out / "strip.png")
    pfx.gif(finals, out / "preview.gif", FPS, scale=4, bg="#6e5a50")
    pfx.contact(out / "contact.png", finals, FPS, scale=3, bg="#6e5a50")

    meta = {"view": "side", "directions": 1, "facing": "east", "mirror": False,
            "sheets": {"east": {"file": f"{NAME}.png"},
                       "west": {"file": f"{NAME}.png", "shared": True,
                                "note": "weather wind is fixed to the east; this entry points at the same sheet"}},
            "ambient": True, "tile": "horizontal", "runtime_mirror": False,
            "note": "weather overlay, fixed wind to the east; do not mirror at runtime"}
    fc.check(meta)
    bad = ex.check(cols, lights, loop=LOOP, src=__file__)
    bad += ex.check_seeds(lambda f, sd: render(f, sd)[0], FRAMES)
    js = ex.write(out, NAME, finals, FPS, PIVOT, loop=LOOP, light=lights, color=cols,
                  states={"loop": [0, FRAMES - 1]}, extra=meta)
    fc.check(js["meta"]["beanfx"])

    print(f"{NAME}: {W}x{H}, {FRAMES} frames @ {FPS} fps -> {out}")
    print(f"peak=f{peak} colour_cover_med={m['cover']:.3f} colour_mean_med={m['mean']:.1f} "
          f"light_cover_med={m['light_cover']:.3f} light_mean_med={m['light_mean']:.3f} "
          f"peak_px={m['peak_px']} seam={m['seam']} step_med={m['step_med']} edges_clear={m['edge_ok']}")
    if bad:
        print("FAIL\n" + "\n".join(bad))
        return 1
    print("checks: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
