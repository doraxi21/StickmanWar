"""Prepare the approved master for the pixel finish.

The generated still includes a few detached shards near the top-left corner.
A free-standing barricade must be one connected silhouette, so keep only the
largest 4-connected component and write it as the single registered frame.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "drafts" / "pale_bastion_defense" / "wood_barricade"
DEFAULT_SOURCE = BASE / "master" / "master_rgba.png"
DEFAULT_OUTPUT = BASE / "frames" / "base.png"


def largest_component(alpha: np.ndarray) -> np.ndarray:
    height, width = alpha.shape
    seen = np.zeros_like(alpha, dtype=bool)
    best: list[tuple[int, int]] = []
    for y in range(height):
        for x in range(width):
            if not alpha[y, x] or seen[y, x]:
                continue
            pending = [(y, x)]
            seen[y, x] = True
            pixels: list[tuple[int, int]] = []
            while pending:
                py, px = pending.pop()
                pixels.append((py, px))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = py + dy, px + dx
                    if 0 <= ny < height and 0 <= nx < width and alpha[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        pending.append((ny, nx))
            if len(pixels) > len(best):
                best = pixels
    mask = np.zeros_like(alpha, dtype=bool)
    for y, x in best:
        mask[y, x] = True
    return mask


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    image = Image.open(args.source).convert("RGBA")
    arr = np.array(image, copy=True)
    alpha = arr[..., 3] > 0
    keep = largest_component(alpha)
    removed = int(alpha.sum() - keep.sum())
    arr[~keep, 3] = 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr, "RGBA").save(args.output)
    print(f"{args.output} removed_px={removed}")


if __name__ == "__main__":
    main()
