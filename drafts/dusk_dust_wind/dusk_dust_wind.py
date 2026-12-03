"""Beanfx draft: a short, sparse dusk dust gust for the Pale Bastion strip (side view, one-shot, chainable)."""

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
FRAMES = 20
PIVOT = (0, 108)
SEED = 520
LOOP = False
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

# One short gust low over the ground: two thin bands, no haze sheets.
BANDS = (
    dict(y=100.2, h=2.3, ph=0.10, seed=3),
    dict(y=95.4, h=1.5, ph=0.55, seed=11),
)

# The burst rises fast, peaks in the second third, and settles before the last frame.
GUST = dict(rise=(0.02, 0.30), fall=(0.58, 0.94))

# Two settled grains keep the ground readable for the whole clip, so no frame is empty.
BASE_GRAINS = (
    dict(x=26.0, y=103.2, tone=2),
    dict(x=148.0, y=102.4, tone=3),
)

STATES = {"burst": [0, FRAMES - 1]}

PREVIEW_GAP_S = 0.5  # only the gif adds a calm gap, so the preview reads as intermittent

SEQUENCE = {
    "burst": [0, FRAMES - 1],
    "gap_s": [0.5, 1.6],
    "note": "one-shot gust; trigger it again after a calm gap, or chain two bursts back to back",
}

XS = np.arange(W) + 0.5
X = np.broadcast_to(XS[None, :], (H, W)).astype(float)
Y = np.broadcast_to((np.arange(H) + 0.5)[:, None], (H, W)).astype(float)
XM = W - X  # mirrored grid so fxkit's top-left light lands top-right
C = SimpleNamespace(x=X.copy(), y=Y.copy())


def smoothstep(a, b, v):
    t = np.clip((v - a) / max(b - a, 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


WIN = smoothstep(2.0, 16.0, XS) * smoothstep(2.0, 16.0, W - XS)


def envelope(f):
    """0 at the start, 1 in the middle of the burst, 0 again at the end."""
    u = f / (FRAMES - 1)
    return float(smoothstep(GUST["rise"][0], GUST["rise"][1], u)
                 * (1.0 - smoothstep(GUST["fall"][0], GUST["fall"][1], u)))


_GRAINS = {}


def grains(seed):
    if seed in _GRAINS:
        return _GRAINS[seed]
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(14):
        out.append(dict(
            x0=rng.uniform(8.0, W - 12.0),
            gy=rng.uniform(99.0, 104.0),
            hop=rng.uniform(1.2, 4.5),
            cyc=int(rng.choice((3, 4, 5))),
            ph=rng.random(),
            size=1 if rng.random() < 0.84 else 2,
            tone=int(rng.choice((2, 3, 3, 4))),
            trail=rng.random() < 0.35,
            thr=0.10 + 0.40 * rng.random(),
            start=rng.uniform(0.02, 0.62),
            life=rng.uniform(0.22, 0.42),
        ))
    _GRAINS[seed] = out
    return out


def band_columns(f, seed):
    """Thickness, centre and sunward light per column for both low dust bands."""
    s = X - 3.0 * f
    n1 = fl.noise(s, Y, 26.0, seed, period=(W, 200.0))
    n2 = fl.noise(s, Y, 9.0, seed + 7, period=(W, 200.0))
    n3 = fl.noise(s, Y, 4.0, seed + 13, period=(W, 200.0))
    dens = 0.60 * n1 + 0.40 * n2
    env = envelope(f)
    out = []
    for k, band in enumerate(BANDS):
        iy = min(H - 1, max(0, int(round(band["y"]))))
        lit = smoothstep(0.30, 0.95, XS / W) * (0.50 + 0.50 * n2[iy])
        gw = 0.5 + 0.5 * np.sin(TAU * (XS / W - 1.5 * f / FRAMES) + band["ph"] * TAU)
        th = band["h"] * WIN * (0.40 + 0.90 * dens[iy]) * (0.50 + 0.65 * gw) * env + 0.10
        cy = (band["y"]
              + 0.8 * np.sin(TAU * (XS / 54.0 - 2.0 * f / FRAMES + k * 0.35))
              + 0.4 * np.sin(TAU * (XS / 21.0 + 1.5 * f / FRAMES + band["ph"])))
        out.append((th, cy, lit, n3[iy]))
    return out


def draw_bands(m, f, seed):
    for th, cy, lit, grain in band_columns(f, seed):
        for x in range(W):
            h = th[x]
            if h < 1.0:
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
                if t < 0.25 and grain[yy] < 0.35:  # ragged crest, no dither on the mass
                    continue
                if t < 0.18:
                    tone = 4 if lit[x] > 0.45 else 3
                    if lit[x] > 0.82 and grain[yy] > 0.86:
                        tone = 6
                elif t < 0.50:
                    tone = 3
                elif t < 0.82:
                    tone = 2
                else:
                    tone = 1
                m[yy, x] = tone


def draw_wisps(m, f, seed):
    env = envelope(f)
    if env < 0.15:
        return
    for k, band in enumerate(BANDS):
        for i in range(2):
            x = (i * (W / 2.0) + band["ph"] * W + 3.0 * f) % W
            r = (1.2 + 1.2 * fxkit.hsh(i + k * 17, seed)) * (0.55 + 0.45 * env)
            if r < 1.4 or x - r < 4.0 or x + r > W - 5.0:
                continue
            y = band["y"] + 1.4 * math.sin(TAU * (i / 2.0 - f / FRAMES * 1.5 + k * 0.3))
            fxkit.puff(m, XM, Y, W - x, y, r, (1, 2, 3), brk=0.18,
                       seed=seed + i + k * 23, ph=TAU * (1.5 * f / FRAMES) + i * 0.4)


def draw_grains(m, f, seed):
    u = f / (FRAMES - 1)
    for g in BASE_GRAINS:
        fl.put(m, g["x"], g["y"], g["tone"])
    for g in grains(seed):
        a, b = g["start"], g["start"] + g["life"]
        if u < a or u > b:
            continue
        edge = float(smoothstep(a, a + 0.08, u) * (1.0 - smoothstep(b - 0.08, b, u)))
        if edge < 0.16:
            continue
        x = g["x0"] + 3.0 * f
        if x < 3.0 or x > W - 4.0 or WIN[int(x)] < g["thr"]:
            continue
        t = (f * g["cyc"] / FRAMES + g["ph"]) % 1.0
        y = g["gy"] - g["hop"] * math.sin(math.pi * t) * edge
        tone = 4 if edge > 0.72 else 3 if edge > 0.42 else 2
        if edge < 0.26:
            tone = 1
        if g["trail"]:
            fl.put(m, x - 1.0, y + 0.3, 1)
        fl.put(m, x, y, tone)
        if g["size"] > 1:
            fl.put(m, x + 0.6, y - 0.6, 4)


def draw_haze(m, f, seed):
    """A faint dust line right on the ground only; no high haze sheets."""
    env = envelope(f)
    if env < 0.10:
        return
    s = X - 3.0 * f
    n = fl.noise(s, Y, 22.0, seed + 41, period=(W, 200.0))
    iy = 105
    for x in range(W):
        if WIN[x] < 0.30:
            continue
        if env > 0.30 and n[iy, x] > 0.66:
            m[iy, x] = 9
        if env > 0.55 and n[103, x] > 0.78 and WIN[x] > 0.45:
            m[103, x] = 8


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
        for j in range(6):
            x = 14.0 + j * (W - 28.0) / 5.0
            h = th[int(x)]
            if h < 1.2:
                continue
            y = cy[int(x)] - h / 2.0
            lt.glow(L, C, x, y, 3.2, 0.10 + 0.04 * fxkit.hsh(j, seed + k))
    for i, g in enumerate(grains(seed)):
        if i % 5 or g["size"] < 2:
            continue
        x = g["x0"] + 3.0 * f
        if x < 3.0 or x > W - 4.0 or WIN[int(x)] < 0.25:
            continue
        t = (f * g["cyc"] / FRAMES + g["ph"]) % 1.0
        if not 0.35 < t < 0.65:
            continue
        y = g["gy"] - g["hop"] * math.sin(math.pi * t)
        f0 = int(round((0.5 - g["ph"]) % 1.0 * FRAMES / g["cyc"]))
        lt.flash_at(L, C, f, f0, x, y, 1.4, 0.14, life=2)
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
    peak_px = int(on[peak].sum())
    return dict(peak=peak, cover=float(np.median(cover)), mean=float(np.median(lum)),
                light_cover=float(np.median(lcover)), light_mean=float(np.median(lmean)),
                peak_px=peak_px, last_px=int(on[-1].sum()),
                last_share=float(on[-1].sum() / max(1, peak_px)),
                seam=seam, step_med=int(np.median(steps)), edge_ok=edge_ok)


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
    gap = [np.zeros((H, W, 4), np.uint8)] * int(round(PREVIEW_GAP_S * FPS))
    pfx.gif(finals + gap, out / "preview.gif", FPS, scale=4, bg="#6e5a50")
    pfx.contact(out / "contact.png", finals, FPS, scale=3, bg="#6e5a50")

    meta = {"view": "side", "directions": 1, "facing": "east", "mirror": False,
            "sheets": {"east": {"file": f"{NAME}.png"},
                       "west": {"file": f"{NAME}.png", "shared": True,
                                "note": "weather wind is fixed to the east; this entry points at the same sheet"}},
            "ambient": False, "trigger": "manual", "chainable": True, "gap_s": [0.5, 1.6],
            "runtime_mirror": False,
            "note": "one-shot gust, fixed wind to the east; trigger it again after a calm gap or chain bursts"}
    fc.check(meta)
    bad = ex.check(cols, lights, loop=LOOP, src=__file__)
    bad += ex.check_seeds(lambda f, sd: render(f, sd)[0], FRAMES)
    js = ex.write(out, NAME, finals, FPS, PIVOT, loop=LOOP, light=lights, color=cols,
                  states=STATES, extra=meta)
    fc.check(js["meta"]["beanfx"])

    print(f"{NAME}: {W}x{H}, {FRAMES} frames @ {FPS} fps, one-shot -> {out}")
    print(f"peak=f{peak} colour_cover_med={m['cover']:.3f} colour_mean_med={m['mean']:.1f} "
          f"light_cover_med={m['light_cover']:.3f} light_mean_med={m['light_mean']:.3f} "
          f"peak_px={m['peak_px']} last_px={m['last_px']} last_share={m['last_share']:.3f} "
          f"seam={m['seam']} step_med={m['step_med']} edges_clear={m['edge_ok']}")
    if bad:
        print("FAIL\n" + "\n".join(bad))
        return 1
    print("checks: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
