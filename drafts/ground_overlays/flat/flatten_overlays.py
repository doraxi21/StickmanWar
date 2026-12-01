"""Create flatter, lower-detail ground overlays from the original keyed overlays."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SMOOTH_SCRIPT = ROOT / "drafts" / "ground_overlays" / "smooth" / "smooth_overlays.py"
spec = importlib.util.spec_from_file_location("smooth_overlays", SMOOTH_SCRIPT)
smooth_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smooth_mod)

INPUT_DIR = ROOT / "output" / "ground_overlays"
OUTPUT_DIR = ROOT / "output" / "ground_overlays_flat"
BACKGROUND_DIR = ROOT / "output" / "map_concepts"

MEDIAN_SIZE = 15
BLUR_RADIUS = 3.0
WIDE_BLUR_RADIUS = 14.0
KEEP_ORIGINAL = 0.05
COLOURS = 18

ITEMS = (
    {"name": "ember_desert_ground_flat", "source": "ember_desert_ground.png", "background": "ember_desert.png"},
    {"name": "frostreach_ground_flat", "source": "frostreach_ground.png", "background": "frostreach.png"},
)


def make_flat(image):
    return smooth_mod.smooth_overlay(
        image,
        median_size=MEDIAN_SIZE,
        blur_radius=BLUR_RADIUS,
        keep_original=KEEP_ORIGINAL,
        colours=COLOURS,
        wide_blur_radius=WIDE_BLUR_RADIUS,
    )


def build_item(item: dict) -> dict:
    from PIL import Image

    source_path = INPUT_DIR / item["source"]
    source = Image.open(source_path).convert("RGBA")
    before = smooth_mod.np.asarray(source, copy=True)
    flat = make_flat(source)
    after = smooth_mod.np.asarray(flat, copy=True)

    if not smooth_mod.np.array_equal(before[..., 3], after[..., 3]):
        raise ValueError(f"alpha mask changed for {item['name']}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / f"{item['name']}.png"
    flat.save(out_path)

    background = Image.open(BACKGROUND_DIR / item["background"]).convert("RGBA")
    preview = Image.alpha_composite(background, flat).convert("RGB")
    preview_path = OUTPUT_DIR / f"{item['name']}_preview.png"
    preview.save(preview_path)

    ys, xs = smooth_mod.np.nonzero(after[..., 3] > 0)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    ground_height = int(after.shape[0] - ys.min())

    manifest = {
        "schema": "stickman-war.ground_overlay_flat.v1",
        "name": item["name"],
        "source": "output/ground_overlays/" + item["source"],
        "source_sha256": smooth_mod.sha256(source_path),
        "file": out_path.name,
        "preview": preview_path.name,
        "size": [int(after.shape[1]), int(after.shape[0])],
        "ground_bbox": bbox,
        "ground_height_px": ground_height,
        "ground_height_ratio": round(ground_height / after.shape[0], 4),
        "alpha": "unchanged-binary",
        "params": {
            "median_size": MEDIAN_SIZE,
            "gaussian_radius": BLUR_RADIUS,
            "wide_blur_radius": WIDE_BLUR_RADIUS,
            "keep_original": KEEP_ORIGINAL,
            "colours": COLOURS,
            "dither": "none",
        },
        "metrics": {
            "unique_colours_before": smooth_mod.unique_colours(before),
            "unique_colours_after": smooth_mod.unique_colours(after),
            "detail_ratio_before": smooth_mod.detail_ratio(before),
            "detail_ratio_after": smooth_mod.detail_ratio(after),
        },
    }
    (OUTPUT_DIR / f"{item['name']}.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    provenance = {
        "schema": "stickman-war.ground_overlay_flat.provenance.v1",
        "name": item["name"],
        "route": "deterministic in-project image processing",
        "image_api": None,
        "credit_cost": 0,
        "source_sha256": manifest["source_sha256"],
        "output_sha256": hashlib.sha256(out_path.read_bytes()).hexdigest(),
        "no_overwrite": "original overlay, smooth overlay and background files were not modified",
    }
    (OUTPUT_DIR / f"{item['name']}.provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = [build_item(item) for item in ITEMS]
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
