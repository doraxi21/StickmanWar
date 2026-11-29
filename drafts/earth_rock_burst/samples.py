"""Pixel review samples for the earth_rock_burst object only.

Draws isolated clods, chips and dust with the same palette and kit as the
effect, so the owner can judge the shapes before any animation change.
"""

import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "kit"))

import fxkit
import fxlib as fl
import pfx

spec = importlib.util.spec_from_file_location("earth", HERE / "earth_rock_burst.py")
earth = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earth)

CELL = 24
PAD = 12
SCALE = 8
BG = "#101018"
GAP = 8
LABEL = 18

X, Y = fl.grid(CELL, CELL, PAD, PAD)


def blank():
    return fl.empty(CELL, CELL)


def clod(shape):
    m = blank()
    cells = {
        "compact": ((0, 0), (1, 0), (0, 1)),
        "current": ((0, 0), (1, 0), (0, 1), (-1, 0), (1, -1)),
        "wide": ((0, 0), (1, 0), (0, 1), (-1, 0), (1, -1), (-1, -1), (0, -1)),
    }[shape]
    for dx, dy in cells:
        shade = 2 if (dx >= 0 and dy <= 0) else (1 if dy < 1 else 0)
        fl.put(m, PAD + dx, PAD + dy, shade)
    return m


def chip(length, angle, width=1.6):
    m = blank()
    fxkit.kite(m, X, Y, 0, 0, angle, length, width, (3, 3, 4, 4), tail=0.25)
    return m


def dust(radius, brk, seed):
    m = blank()
    fxkit.puff(m, X, Y, 0, 0, radius, (1, 5, 5), brk=brk, seed=seed, ph=0.3)
    return m


def peak_crop():
    """The real frame-2 debris, cropped to the sample cell size."""
    src = earth.shade_at(2)
    out = blank()
    fl.stamp(out, src[48:48 + CELL, 32:32 + CELL], 0, 0)
    return out


def samples():
    return [
        ("clod compact", clod("compact")),
        ("clod current", clod("current")),
        ("clod wide", clod("wide")),
        ("chip short", chip(3.0, -np.pi / 2, 1.6)),
        ("chip angled", chip(5.0, -np.pi / 3, 2.2)),
        ("chip long", chip(7.0, -2 * np.pi / 3, 2.8)),
        ("dust thin", dust(3.2, 0.35, 7)),
        ("dust broken", dust(4.8, 0.6, 9)),
        ("peak crop", peak_crop()),
    ]


def rgba(shade):
    return pfx.composite(pfx.paint(shade, earth.PALETTE),
                         np.zeros((*shade.shape, 3)), None)


def build():
    out = HERE / "out" / "samples"
    out.mkdir(parents=True, exist_ok=True)
    items = samples()
    for name, shade in items:
        Image.fromarray(rgba(shade)).save(out / f"{name.replace(' ', '_')}.png")

    tw, th = CELL * SCALE, CELL * SCALE
    sheet = Image.new("RGB", (len(items) * tw + (len(items) + 1) * GAP,
                              th + LABEL + 2 * GAP), BG)
    draw = ImageDraw.Draw(sheet)
    for i, (name, shade) in enumerate(items):
        tile = Image.fromarray(
            pfx.composite(pfx.paint(shade, earth.PALETTE),
                          np.zeros((*shade.shape, 3)), BG)[..., :3]
        ).resize((tw, th), Image.NEAREST)
        x = GAP + i * (tw + GAP)
        sheet.paste(tile, (x, GAP))
        draw.text((x + 2, GAP + th + 2), name, fill="#d9c8a8")
    sheet.save(out / "samples.png")
    print(f"earth samples: {len(items)} tiles -> {out}")
    print("sheet: samples.png; individual 1x RGBA PNGs alongside")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
