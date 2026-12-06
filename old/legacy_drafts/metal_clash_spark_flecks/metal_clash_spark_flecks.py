"""Beanfx draft 3: scattered white-yellow metal flecks, no central core."""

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
import fxlib as fl
import light as lt
import pfx

NAME = "metal_clash_spark_flecks"
W = H = 96
FPS = 12
FRAMES = 6
PIVOT = (48, 48)
CENTER = (48.5, 48.5)
ANCHOR = (48.0, 48.0)
SEED = 37
PALETTE = ["#6b3510", "#b86a18", "#ffc040", "#ffe9a0", "#ffffff"]
LIGHT_RAMP = ["#ff8a20", "#ffd36a", "#fff0b0", "#ffffff"]
STATES = {"contact": [0, 0], "peak": [1, 1], "spread": [2, 2], "dissolve": [3, 5]}

X, Y = fl.grid(W, H, CENTER[0], CENTER[1])
C = SimpleNamespace(
    x=np.broadcast_to(np.arange(W)[None, :] + 0.5, (H, W)),
    y=np.broadcast_to(np.arange(H)[:, None] + 0.5, (H, W)),
)


def flecks(seed=SEED):
    """Seeded ring of tiny flecks, never at the contact point itself."""
    rng = np.random.default_rng(seed)
    n = 10
    ang = np.linspace(0, math.tau, n, endpoint=False) + 0.35 * (rng.random(n) - 0.5)
    rad = 3.6 + 7.0 * rng.random(n)
    return np.stack([rad * np.cos(ang), rad * np.sin(ang)], 1)


def fleck_world(local, f):
    return dr.world(local, ANCHOR, scale=1.0 + 0.09 * (f - 1))


def shade_at(f, seed=SEED):
    local = flecks(seed)
    world = fleck_world(local, f)
    m = fl.empty(W, H)
    pen = fl.Pen(PIVOT[0], PIVOT[1])
    for i, (wx, wy) in enumerate(world):
        if f == 5 and i != 6:
            continue
        if f == 4 and i % 2:
            continue
        x, y = wx - ANCHOR[0], wy - ANCHOR[1]
        shade = 4 if (f == 1 and i % 3 == 0) else (3 if f <= 2 and i % 3 == 1 else 2)
        pen.put(m, x, y, shade)
        norm = max(1e-6, math.hypot(x, y))
        pen.put(m, x + 0.6 * x / norm, y + 0.6 * y / norm, max(1, shade - 1))
        if f < 5 and i % 3 == 0:
            pen.put(m, x + 1.2 * x / norm, y + 1.2 * y / norm, 1)
    return m


def light_at(f, seed=SEED):
    local = flecks(seed)
    world = fleck_world(local, f)
    L = lt.buffer(C)
    ks = (0.10, 0.14, 0.10, 0.08, 0.06, 0.04)
    for i, (wx, wy) in enumerate(world):
        if f == 5 and i != 6:
            continue
        if f == 4 and i % 2:
            continue
        lt.glow(L, C, wx + 0.5, wy + 0.5, 1.5, ks[f] * lt.flicker(i, f, seed))
    return L


def render(f, seed=SEED, trace=False):
    if trace:
        m = shade_at(1, seed)
        parts = np.where(m >= 0, 1, -1).astype(np.int8)
        return m, parts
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
