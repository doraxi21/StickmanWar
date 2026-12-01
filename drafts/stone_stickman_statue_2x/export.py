"""Export the single finished frame for the isolated stone_stickman_statue_2x object."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, PngImagePlugin

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = ROOT / "drafts" / "stone_stickman_statue_2x" / "finish" / "frames" / "base.png"
DEFAULT_OUTPUT = ROOT / "assets" / "stone_stickman_statue_2x"

CELL = (192, 192)
PIVOT = (96, 184)


def png_metadata() -> PngImagePlugin.PngInfo:
    meta = PngImagePlugin.PngInfo()
    meta.add_text("object", "stone_stickman_statue_2x")
    meta.add_text("pivot", f"{PIVOT[0]},{PIVOT[1]}")
    return meta


def palette(image: Image.Image) -> list[str]:
    arr = np.asarray(image.convert("RGBA"))
    visible = arr[arr[..., 3] > 0][:, :3]
    return sorted({f"#{r:02x}{g:02x}{b:02x}" for r, g, b in visible.tolist()})


def build(source: Path, output_dir: Path) -> dict:
    base = Image.open(source).convert("RGBA")
    if base.size != CELL:
        raise ValueError(f"base size must be {CELL}, got {base.size}")
    arr = np.asarray(base)
    if not np.all(np.isin(arr[..., 3], (0, 255))):
        raise ValueError("base alpha must be binary")

    output_dir.mkdir(parents=True, exist_ok=True)
    base.save(output_dir / "stone_stickman_statue_2x_base.png", pnginfo=png_metadata())
    base.save(output_dir / "preview_1x.png")
    base.resize((CELL[0] * 2, CELL[1] * 2), Image.Resampling.NEAREST).save(output_dir / "preview_2x.png")

    ys, xs = np.nonzero(arr[..., 3] > 0)
    manifest = {
        "schema": "stickman-war.stone_stickman_statue_2x.v1",
        "object": "stone_stickman_statue_2x",
        "cell": list(CELL),
        "pivot": list(PIVOT),
        "frames": [{"id": "base", "file": "stone_stickman_statue_2x_base.png"}],
        "fps": None,
        "loop": False,
        "facing": "right",
        "alpha": "binary",
        "palette": palette(base),
        "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "previews": ["preview_1x.png", "preview_2x.png"],
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    provenance = {
        "schema": "stickman-war.stone_stickman_statue_2x.provenance.v1",
        "object": "stone_stickman_statue_2x",
        "image_route": "dreamina-canvas",
        "model": "dreamina_gpt_image_2_5_flare",
        "node_id": "node_k6d8cch0sd",
        "submit_id": "1108c5dc-6c2b-455d-9ced-94ae4ebdcb5a",
        "resource_id": "2a49bdd3-8bc0-4165-8be1-b714a55d5834",
        "source_sha256": "b6a86747c8d7657466cd29ffb47749a2cb64488e885d9b00c1ce2e097b489988",
        "credit_cost": 9,
        "master_key": "solid magenta #FF00FF, removed by master_still approve",
        "pixel_finish": "finish_frames pixel, 1x, 10 grey tones, canvas-fit/rest-height/pixel-reduction warnings; bbox 91x131",
        "no_overwrite": "assets/stone_stickman_statue kept intact",
    }
    (output_dir / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    print(json.dumps(build(args.source, args.output_dir), ensure_ascii=False))


if __name__ == "__main__":
    main()
