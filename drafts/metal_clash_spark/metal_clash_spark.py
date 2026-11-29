"""Beanfx draft: shared metal-on-metal clash sparks (96x96, 6 frames at 12 fps)."""

import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "kit"))

import derive as dr
import export as ex
import facing as fc
import fxkit
import fxlib as fl
import light as lt
import pfx

NAME = "metal_clash_spark"
W = H = 96
FPS = 12
FRAMES = 6
PIVOT = (48, 48)
CENTER = (48.5, 48.5)
ANCHOR = (48.0, 48.0)
SEED = 11
PALETTE = ["#3a1020", "#8a2a18", "#e0601c", "#ffc040", "#fff4d0"]
LIGHT_RAMP = ["#5a1608", "#ff8a20", "#ffd36a", "#ffffff"]
STATES = {"contact": [0, 0], "peak": [1, 1], "spread": [2, 2], "dissolve": [3, 5]}

X, Y = fl.grid(W, H, CENTER[0], CENTER[1])
C = SimpleNamespace(
    x=np.broadcast_to(np.arange(W)[None, :] + 0.5, (H, W)),
    y=np.broadcast_to(np.arange(H)[:, None] + 0.5, (H, W)),
)


def peak_maps(seed=SEED):
    m = fl.empty(W, H)
    parts = np.full((H, W), -1, np.int8)
    r = np.hypot(X, Y)
    core = r < 7.0
    m[core] = 1
    m[r < 4.6] = 2
    m[r < 2.6] = 3
    m[r < 1.3] = 4
    parts[core] = 0

    fan = fxkit.streaks(m, X, Y, 0.0, 0.0, 10, 2.8, 27.0, 2.6, (1, 2, 3),
                        seed=seed, spin=0.12, hot=0.33)
    parts[fan & (parts < 0)] = 1

    rng = np.random.default_rng(seed + 7)
    for j in (0, 3, 6):
        a = math.tau * (j + 0.35) / 10 + 0.12 + 0.12 * (rng.random() - 0.5)
        p0 = (0.52 * 27.0 * math.cos(a), 0.52 * 27.0 * math.sin(a))
        p1 = (0.95 * 27.0 * math.cos(a + 0.12), 0.95 * 27.0 * math.sin(a + 0.12))
        d, t, _ = fl.stroke(X, Y, [p0, p1], 1.5, 0.0)
        fork = (d < 0) & (parts < 0)
        m[fork] = 2
        m[(d < 0) & (t < 0.4)] = 3
        parts[fork] = 2

    embers = dr.scatter(m >= 2, 12, seed=seed + 5)
    pen = fl.Pen(PIVOT[0], PIVOT[1])
    local = dr.local(embers, ANCHOR)
    for i, (x, y) in enumerate(local):
        pen.put(m, x, y, 4 if i < 3 else 3)
        parts[int(round(y)) + PIVOT[1], int(round(x)) + PIVOT[0]] = 3
    return m, parts, local


def rescale(m, k):
    ys, xs = np.mgrid[0:H, 0:W]
    rx = np.round(ANCHOR[0] + (xs - ANCHOR[0]) / k).astype(int)
    ry = np.round(ANCHOR[1] + (ys - ANCHOR[1]) / k).astype(int)
    inside = (rx >= 0) & (rx < W) & (ry >= 0) & (ry < H)
    out = np.full_like(m, -1)
    out[inside] = m[ry[inside], rx[inside]]
    return out


def ember_world(local, f):
    scale = 1.0 + 0.1 * (f - 1)
    return dr.world(local, ANCHOR, scale=scale)


def shade_at(f, seed=SEED):
    peak, _, local = peak_maps(seed)
    if f == 0:
        m = rescale(peak, 0.72)
    elif f == 1:
        m = peak.copy()
    elif f == 2:
        m = fxkit.fade(rescale(peak, 0.95), 0.10)
    else:
        amount = (0.35, 0.65, 0.94)[f - 3]
        m = fxkit.fade(peak, amount)
        if f == 5:
            rng = np.random.default_rng(seed + f)
            ys, xs = np.nonzero(m >= 0)
            keep = rng.choice(len(xs), size=min(10, len(xs)), replace=False)
            drop = np.ones(len(xs), bool)
            drop[keep] = False
            m[ys[drop], xs[drop]] = -1

    if f in (2, 3):
        pen = fl.Pen(PIVOT[0], PIVOT[1])
        for i, (x, y) in enumerate(ember_world(local, f)):
            shade = 3 if i % 2 else 4
            pen.put(m, x - ANCHOR[0], y - ANCHOR[1], shade)
    return m


def light_at(f, seed=SEED):
    _, _, local = peak_maps(seed)
    L = lt.buffer(C)
    lt.flash_at(L, C, f, 0, CENTER[0], CENTER[1], 11.0, 0.55, life=4)
    if f in (1, 2):
        k = 0.62 if f == 1 else 0.32
        lt.glow(L, C, CENTER[0], CENTER[1], 7.0, k)
        lt.glow(L, C, CENTER[0], CENTER[1], 16.0, k * 0.32)
    ks = (0.20, 0.24, 0.20, 0.15, 0.10, 0.06)
    for i, (x, y) in enumerate(ember_world(local, f)):
        lt.glow(L, C, x + 0.5, y + 0.5, 3.2, ks[f] * lt.flicker(i, f, seed))
    return L


def render(f, seed=SEED, trace=False):
    if trace:
        return peak_maps(seed)[:2]
    shade = shade_at(f, seed)
    col = pfx.paint(shade, PALETTE)
    L = np.clip(light_at(f, seed), 0.0, 1.0)
    lit = pfx.tint(np.repeat(L[..., None], 3, -1), LIGHT_RAMP)
    return col, lit, shade


def metrics(cols, lights):
    covers, means = [], []
    for col, L in zip(cols, lights):
        ys, xs = np.nonzero(col[..., 3])
        if not len(xs):
            covers.append(0.0)
            means.append(0.0)
            continue
        box = np.clip(L[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 0, 1)
        covers.append(float((box > 0.03).mean()))
        m = box[box > 0.03]
        means.append(float(m.mean()) if len(m) else 0.0)
    peak_px = int((cols[1][..., 3] > 0).sum())
    return {
        "cover": round(float(np.median(covers)), 3),
        "mean": round(float(np.median(means)), 3),
        "last_share": round(int((cols[-1][..., 3] > 0).sum()) / max(1, peak_px), 3),
        "peak_px": peak_px,
    }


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
    peak_base = pfx.paint(shades[1], PALETTE)
    peak_final = finals[1]
    Image.fromarray(peak_base).save(out / "peak_base.png")
    Image.fromarray(peak_final).save(out / "peak_1x.png")
    Image.fromarray(peak_final).resize((W * 4, H * 4), Image.NEAREST).save(out / "peak_4x.png")
    pfx.strip(finals, out / "strip.png")
    pfx.gif(finals, out / "preview.gif", FPS, scale=4)
    pfx.contact(out / "contact.png", finals, FPS)

    hits = [ex.hit(0, FPS, freeze=0.05, shake=1, weight="light", dir=0)]
    act = ex.act(hits=hits)
    pfx.gif(ex.hitstop(finals, hits, FPS), out / "hit.gif", FPS, scale=4)
    meta = fc.check(fc.meta("side", W, H, PIVOT))
    bad = ex.check(cols, lights, loop=False, src=__file__)
    bad += ex.check_seeds(lambda f, sd: render(f, sd)[0], FRAMES)
    bad += ex.check_act(act, FRAMES, FPS)
    ex.write(out, NAME, finals, FPS, PIVOT, loop=False, light=lights, color=cols,
             states=STATES, hits=hits, extra=meta)

    m = metrics(cols, lights)
    print(f"{NAME}: {W}x{H}, {FRAMES} frames @ {FPS} fps -> {out}")
    print(f"peak={m['peak_px']}px cover={m['cover']} mean={m['mean']} last={m['last_share']}")
    if bad:
        print("FAIL\n" + "\n".join(bad))
        return 1
    print("checks: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
