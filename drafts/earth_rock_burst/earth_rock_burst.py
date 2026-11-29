"""Beanfx draft: dirt clods, angular rock chips and dust bursting upward (side view)."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "kit"))

import export as ex
import facing as fc
import fxkit
import fxlib as fl
import pfx

NAME = "earth_rock_burst"
W = H = 96
FPS = 12
FRAMES = 8
PIVOT = (48, 88)
ANCHOR = (48.0, 88.0)
SEED = 41
PALETTE = ["#2b1d14", "#6b4a2b", "#a87945", "#8a9096", "#c9cdd0", "#d9c8a8"]
STATES = {
    "contact": [0, 0], "burst": [1, 1], "peak": [2, 2],
    "fall": [3, 5], "settle": [6, 7],
}
HEIGHTS = (0.12, 0.62, 1.0, 0.92, 0.74, 0.48, 0.22, 0.04)
SPREAD = (0.05, 0.30, 0.55, 0.78, 0.98, 1.12, 1.22, 1.28)

X = np.broadcast_to(np.arange(W)[None, :] + 0.5 - ANCHOR[0], (H, W))
Y = np.broadcast_to(np.arange(H)[:, None] + 0.5 - ANCHOR[1], (H, W))


def pieces(seed=SEED):
    """Seeded clods, chips and dust puffs; x is relative to the ground pivot."""
    rng = np.random.default_rng(seed)
    out = []
    for i in range(5):
        delta = (i - 2) * 0.36 + 0.10 * (rng.random() - 0.5)
        a = -math.pi / 2 + delta
        speed = 18.0 + 10.0 * rng.random()
        out.append(dict(kind="clod", x0=1.6 * (rng.random() - 0.5),
                        vx=math.cos(a) * speed, h=22.0 + 12.0 * rng.random(),
                        ang=a, size=1.0 + rng.random(), seed=seed + i))
    for i in range(6):
        delta = (i - 2.5) * 0.34 + 0.12 * (rng.random() - 0.5)
        a = -math.pi / 2 + delta
        speed = 20.0 + 12.0 * rng.random()
        out.append(dict(kind="chip", x0=2.0 * (rng.random() - 0.5),
                        vx=math.cos(a) * speed, h=26.0 + 12.0 * rng.random(),
                        ang=a, size=2.0 + 2.0 * rng.random(), seed=seed + 20 + i))
    for i, delta in enumerate((-0.8, 0.0, 0.8)):
        a = -math.pi / 2 + delta + 0.10 * (rng.random() - 0.5)
        speed = 14.0 + 6.0 * rng.random()
        out.append(dict(kind="dust", x0=2.0 * (rng.random() - 0.5),
                        vx=math.cos(a) * speed, h=10.0 + 6.0 * rng.random(),
                        ang=a, size=3.2 + 1.6 * rng.random(), seed=seed + 40 + i))
    return out


def point(p, f):
    return p["x0"] + p["vx"] * SPREAD[f], -p["h"] * HEIGHTS[f]


def shade_at(f, seed=SEED):
    m = fl.empty(W, H)
    pen = fl.Pen(PIVOT[0], PIVOT[1])
    if f == 0:
        pen.line(m, -7, 0, 7, 0, 0)
        pen.line(m, -4, 1, 5, 1, 0)
    elif f == 1:
        pen.line(m, -4, 0, 4, 0, 0)

    for idx, p in enumerate(pieces(seed)):
        kind = p["kind"]
        if kind == "dust" and f >= 6:
            continue
        if f == 7 and (kind == "dust" or idx % 3):
            continue
        if kind == "chip" and f >= 6 and idx % 2:
            continue
        x, y = point(p, f)

        if kind == "clod":
            cells = ((0, 0),) if f >= 6 else ((0, 0), (1, 0), (0, 1), (-1, 0), (1, -1))
            for dx, dy in cells:
                shade = 2 if (dx >= 0 and dy <= 0) else (1 if dy < 1 else 0)
                if f >= 5:
                    shade = max(0, shade - 1)
                pen.put(m, x + dx, y + dy, shade)
        elif kind == "chip":
            tones = (3, 3, 3, 3) if f >= 5 else (3, 3, 4, 4)
            fxkit.kite(m, X, Y, x, y, p["ang"], p["size"], 1.6, tones, tail=0.25)
        else:
            tones = (1, 5, 5)
            fxkit.puff(m, X, Y, x, y, p["size"], tones,
                       brk=0.35 + 0.08 * f, seed=p["seed"], ph=0.3 * idx)
    return m


def light_at(f, seed=SEED):
    return np.zeros((H, W, 3), float)


def render(f, seed=SEED, trace=False):
    if trace:
        shade = shade_at(2, seed)
        parts = np.where(shade >= 0, 1, -1).astype(np.int8)
        return shade, parts
    shade = shade_at(f, seed)
    col = pfx.paint(shade, PALETTE)
    return col, light_at(f, seed), shade


def metrics(cols, lights):
    peak_px = int((cols[2][..., 3] > 0).sum())
    last_px = int((cols[-1][..., 3] > 0).sum())
    return {
        "peak_px": peak_px,
        "last_share": round(last_px / max(1, peak_px), 3),
        "cover": 0.0,
        "mean": 0.0,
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
    peak_base = pfx.paint(shades[2], PALETTE)
    peak_final = finals[2]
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
    print(f"peak={m['peak_px']}px last={m['last_share']} (no light by design)")
    if bad:
        print("FAIL\n" + "\n".join(bad))
        return 1
    print("checks: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
