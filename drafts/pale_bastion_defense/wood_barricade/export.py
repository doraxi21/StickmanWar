"""Export the standalone wood_barricade prop with its three states.

Input: the approved, finished intact frame plus the deterministic damaged and
destroyed states. Output: game-ready PNGs, previews, manifest and provenance
under assets/pale_bastion_defense/wood_barricade/. Generated media stays out of git.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, PngImagePlugin

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "drafts" / "pale_bastion_defense" / "wood_barricade"
DEFAULT_STATES = BASE / "finish" / "states"
DEFAULT_OUTPUT = ROOT / "assets" / "pale_bastion_defense" / "wood_barricade"

CELL = (96, 64)
PIVOT = (48, 58)
STATES = ("intact", "damaged", "destroyed")
NODE_ID = "node_yy543vrmqw"
SUBMIT_ID = "cd225e80-a493-4534-bdc8-a1379d8c5464"
RESOURCE_ID = "05db6f6e-4743-4459-8ef4-3b49b34e390c"
SOURCE_SHA256 = "2b93016372b0881021b4a615344360dcef138f29471313226937327ca66b7df6"
CREDITS = 12
BACKGROUND = (92, 96, 104, 255)
GUTTER = 24


def palette(image: Image.Image) -> list[str]:
    arr = np.asarray(image.convert("RGBA"))
    visible = arr[arr[..., 3] > 0][:, :3]
    return sorted({f"#{r:02x}{g:02x}{b:02x}" for r, g, b in visible.tolist()})


def png_metadata(state: str) -> PngImagePlugin.PngInfo:
    meta = PngImagePlugin.PngInfo()
    meta.add_text("object", "wood_barricade")
    meta.add_text("state", state)
    meta.add_text("pivot", f"{PIVOT[0]},{PIVOT[1]}")
    return meta


def preview(frame: Image.Image, scale: int, background: tuple[int, int, int, int]) -> Image.Image:
    big = frame.resize((frame.width * scale, frame.height * scale), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", big.size, background)
    canvas.alpha_composite(big)
    return canvas


def sheet(frames: list[Image.Image], scale: int) -> Image.Image:
    panel = CELL[0] * scale, CELL[1] * scale
    width = panel[0] * len(frames) + GUTTER * (len(frames) - 1)
    canvas = Image.new("RGBA", (width, panel[1]), BACKGROUND)
    for index, frame in enumerate(frames):
        big = frame.resize(panel, Image.Resampling.NEAREST)
        canvas.alpha_composite(big, (index * (panel[0] + GUTTER), 0))
    return canvas


def build(states_dir: Path, output_dir: Path) -> dict:
    loaded = {}
    for state in STATES:
        path = states_dir / f"{state}.png"
        if not path.exists():
            raise FileNotFoundError(path)
        frame = Image.open(path).convert("RGBA")
        if frame.size != CELL:
            raise ValueError(f"{state} frame size must be {CELL}, got {frame.size}")
        if not np.all(np.isin(np.asarray(frame)[..., 3], (0, 255))):
            raise ValueError(f"{state} frame alpha must be binary")
        loaded[state] = frame

    output_dir.mkdir(parents=True, exist_ok=True)
    previews = []
    state_palettes = {}
    for state, frame in loaded.items():
        name = f"wood_barricade_{state}.png"
        frame.save(output_dir / name, pnginfo=png_metadata(state))
        for scale in (1, 4):
            preview_name = f"preview_{state}_{scale}x.png"
            preview(frame, scale, BACKGROUND).save(output_dir / preview_name)
            previews.append(preview_name)
        state_palettes[state] = palette(frame)

    sheet(list(loaded.values()), 4).save(output_dir / "states_sheet_4x.png")

    colours = sorted({colour for values in state_palettes.values() for colour in values})
    manifest = {
        "schema": "stickman-war.asset-package.v1",
        "id": "wood_barricade",
        "kind": "prop",
        "version": 1,
        "role": "destructible ground barricade",
        "cell": list(CELL),
        "pivot": list(PIVOT),
        "baseline": PIVOT[1],
        "collision": {"x": 0, "y": 38, "w": 96, "h": 20},
        "render": {"scale": 1, "snap": "art-px", "blend": "normal"},
        "layers": [
            {
                "id": "base",
                "role": "base",
                "pattern": "wood_barricade_{state}.png",
                "frameSize": list(CELL),
                "frames": len(STATES),
                "states": {state: index for index, state in enumerate(STATES)},
                "loop": False,
                "z": 0,
                "source": "finish/frames/base.png",
                "derived": None,
            }
        ],
        "anchors": {"center": [48, 32], "smoke": [48, 10], "impact": [48, 58]},
        "palette": colours,
        "provenance": {
            "route": "dreamina-canvas",
            "model": "dreamina_gpt_image_2_5_flare",
            "mode": "t2i",
            "recipe": "drafts/pale_bastion_defense/wood_barricade/provenance.json",
            "credit": CREDITS,
            "note": "intact approved master; damaged/destroyed deterministic, 0 credit",
        },
        "previews": previews + ["states_sheet_4x.png"],
        "notes": "Standalone prop, unit-agnostic. intact is the approved still; damaged/destroyed are deterministic derivations with no extra credit.",
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    provenance = {
        "schema": "stickman-war.wood_barricade.provenance.v2",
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
        "states": {
            "intact": "approved master, finish/frames/base.png",
            "damaged": "states.py: top plank smashed, right post nicked, two boards bitten, broken chunk dropped on the ground; 0 credit",
            "destroyed": "states.py: two splintered post stumps plus a relocated plank debris pile; 0 credit",
        },
        "prompt_file": "drafts/pale_bastion_defense/wood_barricade/prompt/prompt.txt",
        "notes": "Standalone prop, unit-agnostic. No characters, UI, text or ground in the source. Generated media not committed.",
    }
    (output_dir / "provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--states-dir", type=Path, default=DEFAULT_STATES)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    manifest = build(args.states_dir, args.output_dir)
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
