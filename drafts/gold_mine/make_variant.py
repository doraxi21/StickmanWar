"""Build the two still variants for the isolated gold_mine object.

The base frame comes from the keyed master and the pixel finish. This script
adds a glint variant without changing the silhouette, then writes the game-ready
PNGs, previews and manifest. It is deterministic and does not need an image API.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, PngImagePlugin

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = ROOT / "drafts" / "gold_mine" / "finish" / "frames" / "base.png"
DEFAULT_OUTPUT = ROOT / "assets" / "gold_mine"

CELL = (96, 64)
PIVOT = (48, 56)
GLINT = "#fff0b0"
GOLD_COLOURS = (
    "#ef8d04",
    "#febc00",
    "#ffd806",
    "#ffec1c",
    "#fffc67",
)
MAX_GLINTS = 5
GLINT_SPACING = 5


def rgb(value: str) -> tuple[int, int, int]:
    text = value.lstrip("#")
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))


def components(mask: np.ndarray):
    """Yield 4-connected components as lists of (y, x)."""
    height, width = mask.shape
    seen = np.zeros_like(mask)
    neighbours = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for y in range(height):
        for x in range(width):
            if not mask[y, x] or seen[y, x]:
                continue
            pending = [(y, x)]
            seen[y, x] = True
            pixels = []
            while pending:
                py, px = pending.pop()
                pixels.append((py, px))
                for dy, dx in neighbours:
                    ny, nx = py + dy, px + dx
                    if 0 <= ny < height and 0 <= nx < width and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        pending.append((ny, nx))
            yield pixels


def palette(image: Image.Image) -> list[str]:
    arr = np.asarray(image.convert("RGBA"))
    visible = arr[arr[..., 3] > 0][:, :3]
    return sorted({f"#{r:02x}{g:02x}{b:02x}" for r, g, b in visible.tolist()})


def make_glint(base: Image.Image) -> tuple[Image.Image, list[tuple[int, int]]]:
    """Return a glint still and the (y, x) pixels changed from warm gold."""
    if base.size != CELL:
        raise ValueError(f"base size must be {CELL}, got {base.size}")
    arr = np.array(base.convert("RGBA"), copy=True)
    if not np.all(np.isin(arr[..., 3], (0, 255))):
        raise ValueError("base alpha must be binary")

    mask = np.zeros(arr.shape[:2], dtype=bool)
    for colour in GOLD_COLOURS:
        mask |= np.all(arr[..., :3] == rgb(colour), axis=2)

    candidates = []
    for pixels in components(mask):
        if len(pixels) < 2:
            continue
        y, x = max(
            pixels,
            key=lambda p: (
                int(arr[p[0], p[1], 0]) * 299
                + int(arr[p[0], p[1], 1]) * 587
                + int(arr[p[0], p[1], 2]) * 114,
                -p[0],
                -p[1],
            ),
        )
        r, g, b = (int(v) for v in arr[y, x, :3])
        candidates.append((-(r * 299 + g * 587 + b * 114), y, x))

    picks: list[tuple[int, int]] = []
    for _, y, x in sorted(candidates):
        if all(max(abs(y - py), abs(x - px)) >= GLINT_SPACING for py, px in picks):
            picks.append((y, x))
        if len(picks) == MAX_GLINTS:
            break
    if not picks:
        raise ValueError("no gold pixels available for the glint variant")

    glint = arr.copy()
    for y, x in picks:
        glint[y, x, :3] = rgb(GLINT)
    return Image.fromarray(glint, "RGBA"), picks


def png_metadata() -> PngImagePlugin.PngInfo:
    meta = PngImagePlugin.PngInfo()
    meta.add_text("object", "gold_mine")
    meta.add_text("pivot", f"{PIVOT[0]},{PIVOT[1]}")
    return meta


def build(source: Path, output_dir: Path) -> dict:
    base = Image.open(source).convert("RGBA")
    glint, picks = make_glint(base)
    output_dir.mkdir(parents=True, exist_ok=True)

    meta = png_metadata()
    base.save(output_dir / "gold_mine_base.png", pnginfo=meta)
    glint.save(output_dir / "gold_mine_glint.png", pnginfo=meta)

    contact = Image.new("RGBA", (CELL[0] * 2 + 4, CELL[1]), (0, 0, 0, 0))
    contact.paste(base, (0, 0))
    contact.paste(glint, (CELL[0] + 4, 0))
    contact.save(output_dir / "preview_1x.png")
    contact.resize((contact.width * 4, contact.height * 4), Image.Resampling.NEAREST).save(
        output_dir / "preview_4x.png"
    )

    manifest = {
        "schema": "stickman-war.gold_mine.v1",
        "object": "gold_mine",
        "cell": list(CELL),
        "pivot": list(PIVOT),
        "frames": [
            {"id": "base", "file": "gold_mine_base.png"},
            {"id": "glint", "file": "gold_mine_glint.png"},
        ],
        "fps": None,
        "loop": False,
        "alpha": "binary",
        "palette": palette(glint),
        "glint_colour": GLINT,
        "changed_pixels": [[x, y] for y, x in picks],
        "previews": ["preview_1x.png", "preview_4x.png"],
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    provenance = {
        "schema": "stickman-war.gold_mine.provenance.v1",
        "object": "gold_mine",
        "image_route": "dreamina-canvas",
        "model": "dreamina_gpt_image_2_5_flare",
        "node_id": "node_m167qj4gw5",
        "submit_id": "0756d3ea-a584-4005-80af-ac6c7e411256",
        "resource_id": "3bf3c3ed-32ce-4e98-86aa-97dc051ddcc9",
        "source_sha256": "ba41688a5a1ff2f01b37921df531d622877704a1c08197f69df679113a1dd589",
        "credit_cost": 9,
        "master_key": "solid magenta #FF00FF, removed by master_still approve",
        "pixel_finish": "finish_frames pixel, 1x, 17 base colours, canvas-fit and rest-height warnings; bbox 59x47",
        "glint": "deterministic in-project script, no external generation",
    }
    (output_dir / "provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    manifest = build(args.source, args.output_dir)
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
