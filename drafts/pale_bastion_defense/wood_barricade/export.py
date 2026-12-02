"""Export the standalone wood_barricade prop.

Input: the approved, finished 96x64 RGBA frame. Output: game-ready PNG,
reviews, manifest and provenance under assets/pale_bastion_defense/wood_barricade/.
Generated media stays out of git.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, PngImagePlugin

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "drafts" / "pale_bastion_defense" / "wood_barricade"
DEFAULT_SOURCE = BASE / "finish" / "frames" / "base.png"
DEFAULT_OUTPUT = ROOT / "assets" / "pale_bastion_defense" / "wood_barricade"

CELL = (96, 64)
PIVOT = (48, 58)
NODE_ID = "node_yy543vrmqw"
SUBMIT_ID = "cd225e80-a493-4534-bdc8-a1379d8c5464"
RESOURCE_ID = "05db6f6e-4743-4459-8ef4-3b49b34e390c"
SOURCE_SHA256 = "2b93016372b0881021b4a615344360dcef138f29471313226937327ca66b7df6"
CREDITS = 12


def palette(image: Image.Image) -> list[str]:
    arr = np.asarray(image.convert("RGBA"))
    visible = arr[arr[..., 3] > 0][:, :3]
    return sorted({f"#{r:02x}{g:02x}{b:02x}" for r, g, b in visible.tolist()})


def png_metadata() -> PngImagePlugin.PngInfo:
    meta = PngImagePlugin.PngInfo()
    meta.add_text("object", "wood_barricade")
    meta.add_text("pivot", f"{PIVOT[0]},{PIVOT[1]}")
    return meta


def preview(frame: Image.Image, scale: int, background: tuple[int, int, int, int]) -> Image.Image:
    big = frame.resize((frame.width * scale, frame.height * scale), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", big.size, background)
    canvas.alpha_composite(big)
    return canvas


def build(source: Path, output_dir: Path) -> dict:
    frame = Image.open(source).convert("RGBA")
    if frame.size != CELL:
        raise ValueError(f"frame size must be {CELL}, got {frame.size}")
    if not np.all(np.isin(np.asarray(frame)[..., 3], (0, 255))):
        raise ValueError("frame alpha must be binary")

    output_dir.mkdir(parents=True, exist_ok=True)
    meta = png_metadata()
    frame.save(output_dir / "wood_barricade_base.png", pnginfo=meta)

    # Mid-grey stays readable for warm wood; keep the real asset transparent.
    preview(frame, 1, (92, 96, 104, 255)).save(output_dir / "preview_1x.png")
    preview(frame, 4, (92, 96, 104, 255)).save(output_dir / "preview_4x.png")

    colours = palette(frame)
    manifest = {
        "schema": "stickman-war.wood_barricade.v1",
        "object": "wood_barricade",
        "role": "destructible ground barricade",
        "cell": list(CELL),
        "pivot": list(PIVOT),
        "frames": [{"id": "intact", "file": "wood_barricade_base.png"}],
        "fps": None,
        "loop": False,
        "alpha": "binary",
        "palette": colours,
        "previews": ["preview_1x.png", "preview_4x.png"],
        "notes": "Standalone prop; states damaged/destroyed are not part of this asset yet.",
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    provenance = {
        "schema": "stickman-war.wood_barricade.provenance.v1",
        "object": "wood_barricade",
        "image_route": "dreamina-canvas",
        "model": "dreamina_gpt_image_2_5_flare",
        "mode": "t2i",
        "ratio": "1:1",
        "resolution": "2K",
        "node_id": NODE_ID,
        "submit_id": SUBMIT_ID,
        "resource_id": RESOURCE_ID,
        "source_sha256": SOURCE_SHA256,
        "source_size": [2048, 2048],
        "credit_cost": CREDITS,
        "master_key": "solid magenta #FF00FF, removed by master_still approve",
        "pixel_finish": "finish_frames pixel, 1x, 14 base colours, target height 52, canvas 96x64, anchor (48,58)",
        "cleanup": "prepare_frames.py kept only the largest 4-connected component (removed 291 px of detached shards)",
        "prompt_file": "drafts/pale_bastion_defense/wood_barricade/prompt/prompt.txt",
        "notes": "Standalone prop, unit-agnostic. No characters, UI, text or ground in the source. Generated media not committed.",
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
