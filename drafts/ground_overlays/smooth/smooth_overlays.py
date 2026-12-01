"""Create smoother, lower-detail ground overlay variants without overwriting the originals."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
DRAFT = ROOT / "drafts" / "ground_overlays" / "smooth"
INPUT_DIR = ROOT / "assets" / "ground_overlays"
OUTPUT_DIR = ROOT / "assets" / "ground_overlays_smooth"
BACKGROUND_DIR = ROOT / "assets" / "map_concepts"

MEDIAN_SIZE = 7
BLUR_RADIUS = 1.2
KEEP_ORIGINAL = 0.25
COLOURS = 36

ITEMS = (
    {
        "name": "ember_desert_ground_smooth",
        "source": "ember_desert_ground.png",
        "background": "ember_desert.png",
    },
    {
        "name": "frostreach_ground_smooth",
        "source": "frostreach_ground.png",
        "background": "frostreach.png",
    },
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def visible_rgb(arr: np.ndarray) -> np.ndarray:
    return arr[arr[..., 3] > 0][:, :3]


def unique_colours(arr: np.ndarray) -> int:
    pixels = visible_rgb(arr)
    if not len(pixels):
        return 0
    return int(np.unique(pixels, axis=0).shape[0])


def detail_ratio(arr: np.ndarray) -> float:
    visible = arr[..., 3] > 0
    rgb = arr[..., :3].astype(np.int16)
    h_change = np.abs(rgb[:, 1:] - rgb[:, :-1]).sum(axis=2) > 18
    v_change = np.abs(rgb[1:] - rgb[:-1]).sum(axis=2) > 18
    h_valid = visible[:, 1:] & visible[:, :-1]
    v_valid = visible[1:] & visible[:-1]
    changed = int((h_change & h_valid).sum() + (v_change & v_valid).sum())
    total = int(h_valid.sum() + v_valid.sum())
    return round(changed / total, 6) if total else 0.0


def smooth_overlay(
    image: Image.Image,
    *,
    median_size: int = MEDIAN_SIZE,
    blur_radius: float = BLUR_RADIUS,
    keep_original: float = KEEP_ORIGINAL,
    colours: int = COLOURS,
    wide_blur_radius: float | None = None,
) -> Image.Image:
    src = np.asarray(image.convert("RGBA"), copy=True)
    alpha = src[..., 3]
    mask = alpha > 0
    ys, xs = np.nonzero(mask)
    if not len(ys):
        raise ValueError("source overlay has no visible pixels")

    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    fill_rgb = np.median(src[mask][:, :3], axis=0).astype(np.uint8)

    rgb = src[..., :3].copy()
    rgb[~mask] = fill_rgb
    base = Image.fromarray(rgb, "RGB")
    filtered = base.filter(ImageFilter.MedianFilter(median_size))
    filtered = filtered.filter(ImageFilter.GaussianBlur(blur_radius))
    filtered_arr = np.asarray(filtered).astype(np.float32)

    if wide_blur_radius is not None:
        wide = np.asarray(base.filter(ImageFilter.GaussianBlur(wide_blur_radius))).astype(np.float32)
        filtered_arr = filtered_arr * 0.65 + wide * 0.35

    blended = src[..., :3].astype(np.float32) * keep_original + filtered_arr * (1.0 - keep_original)
    blended = np.rint(blended).astype(np.uint8)
    blended[~mask] = fill_rgb

    ground = Image.fromarray(blended[y0:y1 + 1, x0:x1 + 1], "RGB")
    quantized = ground.quantize(
        colors=colours,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    ).convert("RGB")
    blended[y0:y1 + 1, x0:x1 + 1] = np.asarray(quantized)

    out = np.dstack((blended, alpha)).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def build_item(item: dict) -> dict:
    source_path = INPUT_DIR / item["source"]
    source = Image.open(source_path).convert("RGBA")
    before = np.asarray(source, copy=True)
    smoothed = smooth_overlay(source)
    after = np.asarray(smoothed, copy=True)

    if not np.array_equal(before[..., 3], after[..., 3]):
        raise ValueError(f"alpha mask changed for {item['name']}")
    if before.shape != after.shape:
        raise ValueError(f"size changed for {item['name']}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / f"{item['name']}.png"
    smoothed.save(out_path)

    background_path = BACKGROUND_DIR / item["background"]
    background = Image.open(background_path).convert("RGBA")
    preview = Image.alpha_composite(background, smoothed).convert("RGB")
    preview_path = OUTPUT_DIR / f"{item['name']}_preview.png"
    preview.save(preview_path)

    ys, xs = np.nonzero(after[..., 3] > 0)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    ground_height = int(after.shape[0] - ys.min())

    manifest = {
        "schema": "stickman-war.ground_overlay_smooth.v1",
        "name": item["name"],
        "source": str(source_path.relative_to(ROOT)).replace("\\", "/"),
        "source_sha256": sha256(source_path),
        "background": str(background_path.relative_to(ROOT)).replace("\\", "/"),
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
            "keep_original": KEEP_ORIGINAL,
            "colours": COLOURS,
            "dither": "none",
        },
        "metrics": {
            "unique_colours_before": unique_colours(before),
            "unique_colours_after": unique_colours(after),
            "detail_ratio_before": detail_ratio(before),
            "detail_ratio_after": detail_ratio(after),
        },
    }
    (OUTPUT_DIR / f"{item['name']}.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    provenance = {
        "schema": "stickman-war.ground_overlay_smooth.provenance.v1",
        "name": item["name"],
        "route": "deterministic in-project image processing",
        "image_api": None,
        "credit_cost": 0,
        "source_sha256": manifest["source_sha256"],
        "output_sha256": sha256(out_path),
        "no_overwrite": "original overlay and background files were not modified",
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
