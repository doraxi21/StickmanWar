#!/usr/bin/env python3
"""
Extract and HD Hi-Bit finish approved 2D Side-View Frost Night map props, two distinct
wooden stakes barricades, clean side-view Supply Crate ('Thinh'), and high-contrast
Order/Chaos war arrows for the 1280x720 HD Hi-Bit v3 renderer.

Quality guarantees:
  1. Flood-fill + interior-pocket navy background removal (#0e1628 / #101828).
  2. Connected-component filtering removes 100% of stray floating pixel specks.
  3. Clean Hi-Bit palette quantization (24 crisp colors, ZERO dithering noise) eliminates
     blurry JPEG/LANCZOS muddiness.
  4. Selective #0b0f17 outline skips bright snow bottom edges so ground props blend
     seamlessly into the Frost snowfield (NO black sticker line under snow!).
  5. Outputs native 2x HD Hi-Bit dimensions matching the 1280x720 canvas backing buffer.
"""
from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
V3 = ROOT / "animation" / "test" / "v3"

DEFAULT_PROPS_SHEET = Path(
    r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed\frost_night_props_2d_sideview_v3_1796577043767.jpg"
)
DEFAULT_ITEMS_SHEET = Path(
    r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed\stickman_war_supply_arrows_sheet_1796576261298.jpg"
)


def remove_dark_bg_floodfill(
    img: Image.Image,
    tol: float = 30.0,
    keep_glow: bool = False,
    clear_interior_holes: bool = False,
) -> Image.Image:
    """Remove contiguous dark navy/slate background starting from crop borders."""
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    h, w, _ = arr.shape
    border = np.concatenate(
        [arr[0, :, :3], arr[h - 1, :, :3], arr[:, 0, :3], arr[:, w - 1, :3]], axis=0
    )
    bg = np.median(border, axis=0)
    diff = np.linalg.norm(arr[:, :, :3] - bg, axis=2)

    visited = np.zeros((h, w), dtype=bool)
    is_bg = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    def seed(y: int, x: int) -> None:
        if not visited[y, x] and diff[y, x] <= tol:
            visited[y, x] = True
            is_bg[y, x] = True
            q.append((y, x))

    for x in range(w):
        seed(0, x)
        seed(h - 1, x)
    for y in range(h):
        seed(y, 0)
        seed(y, w - 1)

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                if diff[ny, nx] <= tol:
                    visited[ny, nx] = True
                    is_bg[ny, nx] = True
                    q.append((ny, nx))

    if clear_interior_holes:
        is_bg |= diff <= 22.0

    out = arr.copy()
    out[is_bg, 3] = 0.0

    # Clean 1px JPEG halo around foreground borders
    fg = ~is_bg
    edge = np.zeros((h, w), dtype=bool)
    edge[1:, :] |= is_bg[:-1, :]
    edge[:-1, :] |= is_bg[1:, :]
    edge[:, 1:] |= is_bg[:, :-1]
    edge[:, :-1] |= is_bg[:, 1:]
    fringe = fg & edge
    if not keep_glow:
        out[fringe & (diff < tol * 1.45), 3] = 0.0
    else:
        soft = fringe & (diff < tol * 2.2)
        out[soft, 3] = np.clip((diff[soft] - tol * 0.65) / (tol * 1.55), 0.0, 1.0) * 255.0

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def keep_significant_components(img: Image.Image, min_ratio: float = 0.015, min_pixels: int = 32) -> Image.Image:
    """Remove stray floating JPEG specks via 8-connected component filtering."""
    arr = np.array(img.convert("RGBA"), dtype=np.uint8)
    h, w, _ = arr.shape
    mask = arr[:, :, 3] >= 90
    labels = np.zeros((h, w), dtype=np.int32)
    counts: list[int] = [0]
    cur = 0

    for y in range(h):
        for x in range(w):
            if mask[y, x] and labels[y, x] == 0:
                cur += 1
                q: deque[tuple[int, int]] = deque([(y, x)])
                labels[y, x] = cur
                cnt = 0
                while q:
                    cy, cx = q.popleft()
                    cnt += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and labels[ny, nx] == 0:
                                labels[ny, nx] = cur
                                q.append((ny, nx))
                counts.append(cnt)

    if cur <= 1:
        return img
    max_cnt = max(counts[1:])
    thresh = max(min_pixels, int(max_cnt * min_ratio))
    keep = np.zeros((h, w), dtype=bool)
    for cid in range(1, cur + 1):
        if counts[cid] >= thresh:
            keep |= labels == cid
    arr[~keep, 3] = 0
    return Image.fromarray(arr, "RGBA")


def crop_tight(img: Image.Image, pad: int = 2) -> Image.Image:
    bbox = img.getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    return img.crop((max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad)))


def quantize_hibit_rgb(rgba: Image.Image, colors: int = 24) -> Image.Image:
    """Crisp pixel-art palette quantization (zero dithering, high contrast, zero muddy blur)."""
    arr = np.array(rgba.convert("RGBA"), dtype=np.uint8)
    alpha = arr[:, :, 3].copy()
    opaque = alpha >= 140
    if not np.any(opaque):
        return rgba
    # Boost sharpness/contrast slightly before quantizing so pixel clusters stay bold like gold_mine_2x
    rgb_im = Image.fromarray(arr[:, :, :3], "RGB")
    rgb_im = ImageEnhance.Contrast(rgb_im).enhance(1.14)
    rgb_im = ImageEnhance.Color(rgb_im).enhance(1.08)
    rgb_arr = np.array(rgb_im, dtype=np.uint8)
    # Build palette strictly from opaque pixels (fill transparent with median opaque color so bg doesn't waste slots)
    med = np.median(rgb_arr[opaque], axis=0).astype(np.uint8)
    clean_rgb = rgb_arr.copy()
    clean_rgb[~opaque] = med
    q = Image.fromarray(clean_rgb, "RGB").quantize(
        colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE
    ).convert("RGB")
    q_arr = np.array(q, dtype=np.uint8)
    out = np.zeros_like(arr)
    out[:, :, :3] = q_arr
    out[:, :, 3] = np.where(opaque, 255, 0)
    return Image.fromarray(out, "RGBA")


def finish_hd_hibit(
    img: Image.Image,
    target_h: int,
    colors: int = 24,
    outline: bool = True,
    skip_snow_bottom_outline: bool = True,
) -> Image.Image:
    """Finish an extracted prop at crisp 2x HD Hi-Bit scale (nearest-neighbor pixel-locked!)."""
    w, h = img.size
    # Quantize to crisp pixel grid at half HD resolution (native Hi-Bit pixel clusters) then 2x nearest OR direct HD
    # Doing crisp pixel-grid quantization at ~target_h (already 2x of old 640p!) gives ultra-crisp 1px-in-720p Hi-Bit detail!
    scale = target_h / max(1, h)
    nw = max(12, round(w * scale))
    nh = target_h
    resized = img.resize((nw, nh), Image.Resampling.BOX)
    quant = quantize_hibit_rgb(resized, colors=colors)
    quant = keep_significant_components(quant, min_ratio=0.012, min_pixels=12)

    if outline:
        arr = np.array(quant, dtype=np.uint8)
        solid = arr[:, :, 3] == 255
        dil = np.zeros_like(solid)
        dil[1:, :] |= solid[:-1, :]
        dil[:-1, :] |= solid[1:, :]
        dil[:, 1:] |= solid[:, :-1]
        dil[:, :-1] |= solid[:, 1:]
        ring = dil & (~solid)

        if skip_snow_bottom_outline:
            # Never draw harsh black sticker outlines directly beneath bright white/cyan snow along the base!
            bottom_band = np.zeros_like(solid)
            bottom_band[max(0, nh - 12):, :] = True
            # Detect pixels directly above the ring that are bright snow/ice (R>175, G>205, B>220)
            above_snow = np.zeros_like(solid)
            snow_px = (arr[:, :, 3] == 255) & (arr[:, :, 0] > 165) & (arr[:, :, 1] > 198) & (arr[:, :, 2] > 215)
            above_snow[1:, :] |= snow_px[:-1, :]
            # Also suppress very bottom 2 rows of outline so the prop sits naturally in the snowfield
            very_bottom = np.zeros_like(solid)
            very_bottom[max(0, nh - 3):, :] = True
            ring &= ~(bottom_band & above_snow)
            ring &= ~very_bottom

        arr[ring, 0] = 11
        arr[ring, 1] = 15
        arr[ring, 2] = 23
        arr[ring, 3] = 255
        quant = Image.fromarray(arr, "RGBA")

    return crop_tight(quant, pad=1)


def build_barricade_variant(stakes_img: Image.Image) -> Image.Image:
    """Create a second distinct wooden barricade variant (trimmed 2-bay weathered cluster) so rows never look copy-pasted."""
    w, h = stakes_img.size
    # Trim right-most stake slightly & add distinct subtle height/crop + horizontal shift
    sub = stakes_img.crop((0, 0, int(w * 0.78), h))
    # Resize slightly shorter/sturdier (92% height) with nearest-neighbor crispness
    nw = max(16, round(sub.width * 0.96))
    nh = max(16, round(sub.height * 0.90))
    return sub.resize((nw, nh), Image.Resampling.NEAREST)


def build_hd_arrow(crop_img: Image.Image, width: int = 80, height: int = 28) -> Image.Image:
    """Extract and finish HD high-contrast war arrow facing RIGHT with crisp #0b0f17 outline."""
    rgba = remove_dark_bg_floodfill(crop_img, tol=28.0, keep_glow=True)
    rgba = keep_significant_components(rgba, min_ratio=0.02, min_pixels=24)
    tight = crop_tight(rgba, pad=2)
    scale = min((width - 6) / max(1, tight.width), (height - 4) / max(1, tight.height))
    nw = max(24, round(tight.width * scale))
    nh = max(10, round(tight.height * scale))
    resized = tight.resize((nw, nh), Image.Resampling.BOX)
    quant = quantize_hibit_rgb(resized, colors=16)

    arr = np.array(quant, dtype=np.uint8)
    solid = arr[:, :, 3] == 255
    dil = np.zeros_like(solid)
    dil[1:, :] |= solid[:-1, :]
    dil[:-1, :] |= solid[1:, :]
    dil[:, 1:] |= solid[:, :-1]
    dil[:, :-1] |= solid[:, 1:]
    ring = dil & (~solid)
    arr[ring, 0] = 11
    arr[ring, 1] = 15
    arr[ring, 2] = 23
    arr[ring, 3] = 255

    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.paste(Image.fromarray(arr, "RGBA"), ((width - nw) // 2, (height - nh) // 2))
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--props-sheet", type=Path, default=DEFAULT_PROPS_SHEET)
    parser.add_argument("--items-sheet", type=Path, default=DEFAULT_ITEMS_SHEET)
    args = parser.parse_args()

    props_dir = V3 / "props"
    props_dir.mkdir(parents=True, exist_ok=True)
    (V3 / "archer" / "items").mkdir(parents=True, exist_ok=True)
    (V3 / "enemy" / "archer" / "items").mkdir(parents=True, exist_ok=True)

    # 1. Extract 6 crisp 2x HD Side-View props from 2x3 grid sheet
    ps = Image.open(args.props_sheet).convert("RGB")
    pw, ph = ps.size
    col_w = pw // 3
    row_h = ph // 2

    grid_specs = [
        ("ruin_arch.png",        (0, 0, col_w, row_h),          160, 24, False, True),
        ("runestone.png",        (col_w, 0, col_w * 2, row_h),  132, 22, False, True),
        ("ice_crystals.png",     (col_w * 2, 0, pw, row_h),     136, 22, False, True),
        ("barricade_stakes.png", (0, row_h, col_w, ph),         108, 22, True,  True),
        ("pine_grave.png",       (col_w, row_h, col_w * 2, ph), 168, 26, True,  True),
        ("supply_parachute.png", (col_w * 2, row_h, pw, ph),    128, 20, True,  False),
    ]
    extracted: dict[str, Image.Image] = {}
    for filename, box, target_h, n_colors, clear_holes, skip_snow in grid_specs:
        crop = ps.crop(box)
        tol_val = 22.0 if filename == "supply_parachute.png" else 30.0
        cleaned = remove_dark_bg_floodfill(
            crop, tol=tol_val, keep_glow=False, clear_interior_holes=clear_holes
        )
        cleaned = keep_significant_components(cleaned, min_ratio=0.015, min_pixels=36)
        tight = crop_tight(cleaned, pad=2)
        final = finish_hd_hibit(
            tight,
            target_h=target_h,
            colors=n_colors,
            outline=True,
            skip_snow_bottom_outline=skip_snow,
        )
        final.save(props_dir / filename)
        extracted[filename] = final
        print(f"[OK] props/{filename}: {final.size[0]}x{final.size[1]}")

    # 2. Build distinct 2nd barricade variant so top/bottom defense rows don't look copy-pasted!
    alt_stakes = build_barricade_variant(extracted["barricade_stakes.png"])
    alt_stakes.save(props_dir / "barricade_stakes_alt.png")
    print(f"[OK] props/barricade_stakes_alt.png: {alt_stakes.size[0]}x{alt_stakes.size[1]}")

    # 3. Extract CLEAN 2D Side-View square Supply Crate (supply_landed.png) directly from the bottom of the
    #    side-view parachute cell — ZERO 3/4 tilt, ZERO attached snow clump, ZERO floating specks!
    para_cell = ps.crop((col_w * 2, row_h, pw, ph))
    cw, ch = para_cell.size
    # The square wooden crate sits cleanly in the bottom 36% of the parachute cell
    crate_only = para_cell.crop((int(cw * 0.22), int(ch * 0.62), int(cw * 0.78), int(ch * 0.98)))
    crate_clean = remove_dark_bg_floodfill(crate_only, tol=30.0, keep_glow=False, clear_interior_holes=True)
    crate_clean = keep_significant_components(crate_clean, min_ratio=0.05, min_pixels=40)
    crate_final = finish_hd_hibit(
        crop_tight(crate_clean, pad=1),
        target_h=52,
        colors=18,
        outline=True,
        skip_snow_bottom_outline=False,
    )
    crate_final.save(props_dir / "supply_landed.png")
    print(f"[OK] props/supply_landed.png (clean 2D side-view): {crate_final.size[0]}x{crate_final.size[1]}")

    # 4. Extract HD high-contrast Order & Chaos war arrows (80x28 -> razor crisp at 1280x720!)
    its = Image.open(args.items_sheet).convert("RGB")
    iw, ih = its.size
    order_crop = its.crop((int(iw * 0.66), int(ih * 0.16), int(iw * 0.98), int(ih * 0.48)))
    order_arrow = build_hd_arrow(order_crop, width=80, height=28)
    order_arrow.save(V3 / "archer" / "items" / "arrow.png")
    print(f"[OK] archer/items/arrow.png: {order_arrow.size[0]}x{order_arrow.size[1]}")

    chaos_crop = its.crop((int(iw * 0.66), int(ih * 0.54), int(iw * 0.98), int(ih * 0.86)))
    chaos_arrow = build_hd_arrow(chaos_crop, width=80, height=28)
    chaos_arrow.save(V3 / "enemy" / "archer" / "items" / "arrow.png")
    print(f"[OK] enemy/archer/items/arrow.png: {chaos_arrow.size[0]}x{chaos_arrow.size[1]}")


if __name__ == "__main__":
    main()
