"""Derive damaged/destroyed states of the wood_barricade from its intact frame.

Deterministic and 0 credit: pixels are only removed, or copied from the intact
frame to a new position, so the palette never leaves the approved 14 colours.
Run after `finish_frames`; output goes to `finish/states/`.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "drafts" / "pale_bastion_defense" / "wood_barricade"
DEFAULT_SOURCE = BASE / "finish" / "frames" / "base.png"
DEFAULT_OUTPUT = BASE / "finish" / "states"


def _paste(arr: np.ndarray, source: np.ndarray, sx: int, sy: int, w: int, h: int, dx: int, dy: int) -> None:
    """Copy an opaque source block onto transparent destination pixels only."""
    block = source[sy : sy + h, sx : sx + w].copy()
    target = arr[dy : dy + h, dx : dx + w]
    opaque = block[..., 3] > 0
    write = opaque & (target[..., 3] == 0)
    target[write] = block[write]


def make_damaged(frame: Image.Image) -> Image.Image:
    """Still a barricade, but the top plank is smashed and two boards are bitten."""
    arr = np.array(frame.convert("RGBA"), copy=True)

    # 1) Break the top plank in the middle; jagged edges read as splinters.
    for y in range(15, 25):
        left = 34 + (y * 3) % 4
        right = 62 - (y * 5) % 3
        arr[y, left : right + 1, 3] = 0
    for x, y in ((61, 16), (60, 18), (59, 22)):
        arr[y, x, 3] = 0

    # 2) Nick the right post above the top plank.
    for y in range(6, 11):
        arr[y, 74 + y % 3 :, 3] = 0

    # 3) Bite the top edge of the middle plank on the left.
    for y in range(27, 31):
        arr[y, 34 : 34 + (y - 26) * 2 + 2, 3] = 0

    # 4) Small notch in the third plank, right side.
    for y in range(39, 44):
        arr[y, 68 - (y - 38) * 2 : 78, 3] = 0

    # 5) Drop the broken top-plank chunk on the ground between the posts.
    source = np.array(frame.convert("RGBA"), copy=True)
    _paste(arr, source, 22, 16, 12, 4, 38, 53)
    return Image.fromarray(arr, "RGBA")


def make_destroyed(frame: Image.Image) -> Image.Image:
    """Only two splintered post stumps and a debris pile at ground level remain."""
    source = np.array(frame.convert("RGBA"), copy=True)
    arr = np.array(frame.convert("RGBA"), copy=True)

    # Rub everything above the feet out, keep the two post stumps.
    arr[:50, :, 3] = 0
    stumps = np.zeros_like(arr[..., 3], dtype=bool)
    stumps[50:58, 13:26] = True
    stumps[50:58, 70:84] = True
    arr[..., 3] = np.where(stumps & (arr[..., 3] > 0), 255, 0)

    # Splinter the stump tops so they are not flat cuts.
    for x in range(13, 26):
        arr[50, x, 3] = 0
        if x % 3 == 0:
            arr[51, x, 3] = 0
    for x in range(70, 84):
        arr[50, x, 3] = 0
        if x % 4 == 0:
            arr[51, x, 3] = 0

    # Debris: relocate plank chunks onto the ground between the stumps.
    _paste(arr, source, 20, 16, 14, 4, 30, 53)
    _paste(arr, source, 52, 16, 10, 4, 47, 54)
    _paste(arr, source, 26, 27, 9, 3, 57, 55)
    return Image.fromarray(arr, "RGBA")


def validate(state: Image.Image, allowed: set[tuple[int, int, int]]) -> None:
    if state.size != (96, 64):
        raise ValueError(f"state size must be (96, 64), got {state.size}")
    arr = np.asarray(state.convert("RGBA"))
    alpha = arr[..., 3]
    if not np.all(np.isin(alpha, (0, 255))):
        raise ValueError("state alpha must be binary")
    visible = arr[alpha > 0][:, :3]
    colours = {tuple(int(c) for c in row) for row in visible.tolist()}
    extra = colours - allowed
    if extra:
        raise ValueError(f"state added colours outside the intact palette: {sorted(extra)}")


def build(source: Path, output_dir: Path) -> dict:
    intact = Image.open(source).convert("RGBA")
    arr = np.asarray(intact)
    allowed = {tuple(int(c) for c in row) for row in arr[arr[..., 3] > 0][:, :3].tolist()}

    states = {
        "intact": intact,
        "damaged": make_damaged(intact),
        "destroyed": make_destroyed(intact),
    }
    for name, state in states.items():
        validate(state, allowed)

    output_dir.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name, state in states.items():
        state.save(output_dir / f"{name}.png")
        visible = np.asarray(state)[..., 3] > 0
        ys, xs = np.where(visible)
        summary[name] = {
            "file": f"{name}.png",
            "pixels": int(visible.sum()),
            "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    summary = build(args.source, args.output_dir)
    import json

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
