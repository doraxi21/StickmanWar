#!/usr/bin/env python3
"""
Extract and Hi-Bit finish approved 2D Side-View Frost Night map props, wooden stakes
barricade, supply crate ('Thinh'), and high-contrast Order/Chaos war arrows into
animation/test/v3/.

Reads the generated showcase sheets from the conversation artifact directory (or custom
--props-sheet / --items-sheet CLI paths) and outputs crisp transparent RGBA Hi-Bit PNGs
with #0b0f17 outline cleanup and exact game-native pixel dimensions.
"""
from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V3 = ROOT / "animation" / "test" / "v3"

DEFAULT_PROPS_SHEET = Path(
    r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed\frost_night_props_2d_sideview_v3_1796577043767.jpg"
)
DEFAULT_ITEMS_SHEET = Path(
    r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed\stickman_war_supply_arrows_sheet_1796576261298.jpg"
)


def remove_dark_bg_floodfill(
    img: Image.Image, tol: float = 30.0, keep_glow: bool = False, clear_interior_holes: bool = False
) -> Image.Image:
    """Remove contiguous dark navy/slate background starting from crop borders."""
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    h, w, _ = arr.shape
    # Sample border pixels for median background color
    border = np.concatenate(
        [arr[0, :, :3], arr[h - 1, :, :3], arr[:, 0, :3], arr[:, w - 1, :3]], axis=0
    )
    bg = np.median(border, axis=0)

    diff = np.linalg.norm(arr[:, :, :3] - bg, axis=2)
    # Also detect dark low-saturation background pixels very close to bg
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
        # Also clear enclosed pockets matching the exact dark navy background (e.g., between parachute cords & wooden stakes)
        interior_bg = diff <= 19.0
        is_bg |= interior_bg

    out = arr.copy()
    out[is_bg, 3] = 0.0

    # Clean 1-2px JPEG halo around foreground edges
    fg = ~is_bg
    # Dilate bg by 1px to find edge fringe
    edge = np.zeros((h, w), dtype=bool)
    edge[1:, :] |= is_bg[:-1, :]
    edge[:-1, :] |= is_bg[1:, :]
    edge[:, 1:] |= is_bg[:, :-1]
    edge[:, :-1] |= is_bg[:, 1:]
    fringe = fg & edge
    if not keep_glow:
        # Remove dim dark-blue JPEG compression fringe while keeping true dark outlines (#0b0f17)
        fringe_diff = diff < (tol * 1.45)
        out[fringe & fringe_diff, 3] = 0.0
    else:
        # Smooth alpha for glowing streaks/sparkles near dark bg
        soft = fringe & (diff < tol * 2.2)
        alpha_scale = np.clip((diff[soft] - tol * 0.65) / (tol * 1.55), 0.0, 1.0)
        out[soft, 3] = alpha_scale * 255.0

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def crop_tight(img: Image.Image, pad: int = 2) -> Image.Image:
    bbox = img.getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(img.width, x1 + pad)
    y1 = min(img.height, y1 + pad)
    return img.crop((x0, y0, x1, y1))


def resize_hibit(img: Image.Image, target_h: int | None = None, target_w: int | None = None, add_outline: bool = True) -> Image.Image:
    """Resize crisply to Hi-Bit pixel resolution and snap opaque/transparent alpha."""
    w, h = img.size
    if target_h is not None and target_w is None:
        scale = target_h / max(1, h)
        nw, nh = max(1, round(w * scale)), target_h
    elif target_w is not None and target_h is None:
        scale = target_w / max(1, w)
        nw, nh = target_w, max(1, round(h * scale))
    else:
        nw, nh = target_w or w, target_h or h

    # Downsample with BOX/LANCZOS to crisp pixel art then snap alpha cleanly
    small = img.resize((nw, nh), Image.Resampling.LANCZOS)
    arr = np.array(small, dtype=np.uint8)
    alpha = arr[:, :, 3]
    # Hard-snap low alpha noise while keeping semi-transparent glow if needed
    arr[alpha < 95, 3] = 0
    arr[alpha >= 165, 3] = 255

    if add_outline:
        opaque = arr[:, :, 3] >= 165
        # Add clean 1px dark outline (#0b0f17) around solid silhouette where transparent
        dil = np.zeros_like(opaque)
        dil[1:, :] |= opaque[:-1, :]
        dil[:-1, :] |= opaque[1:, :]
        dil[:, 1:] |= opaque[:, :-1]
        dil[:, :-1] |= opaque[:, 1:]
        ring = dil & (~opaque) & (arr[:, :, 3] < 95)
        arr[ring, 0] = 11
        arr[ring, 1] = 15
        arr[ring, 2] = 23
        arr[ring, 3] = 255

    return Image.fromarray(arr, "RGBA")


def build_clean_arrow(crop_img: Image.Image, width: int = 44, height: int = 16) -> Image.Image:
    """Extract and finish high-contrast war arrow facing RIGHT with crisp #0b0f17 outline."""
    rgba = remove_dark_bg_floodfill(crop_img, tol=28.0, keep_glow=True)
    tight = crop_tight(rgba, pad=2)
    scale = min((width - 4) / max(1, tight.width), (height - 2) / max(1, tight.height))
    nw = max(12, round(tight.width * scale))
    nh = max(6, round(tight.height * scale))
    resized = tight.resize((nw, nh), Image.Resampling.LANCZOS)
    arr = np.array(resized, dtype=np.uint8)
    arr[arr[:, :, 3] < 65, 3] = 0
    # Boost alpha on solid shaft/head & add crisp dark outline so it reads 100% on pure white snow
    solid = arr[:, :, 3] >= 140
    arr[solid, 3] = 255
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
    px = (width - nw) // 2
    py = (height - nh) // 2
    canvas.paste(Image.fromarray(arr, "RGBA"), (px, py))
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

    # 1. Extract 6 side-view props from 2x3 grid sheet
    ps = Image.open(args.props_sheet).convert("RGB")
    pw, ph = ps.size
    col_w = pw // 3
    row_h = ph // 2

    grid_specs = [
        ("ruin_arch.png", (0, 0, col_w, row_h), 78, True, False),
        ("runestone.png", (col_w, 0, col_w * 2, row_h), 64, True, False),
        ("ice_crystals.png", (col_w * 2, 0, pw, row_h), 66, True, False),
        ("barricade_stakes.png", (0, row_h, col_w, ph), 54, True, True),
        ("pine_grave.png", (col_w, row_h, col_w * 2, ph), 82, True, True),
        ("supply_parachute.png", (col_w * 2, row_h, pw, ph), 64, True, True),
    ]
    for filename, box, target_h, outline, clear_holes in grid_specs:
        crop = ps.crop(box)
        cleaned = remove_dark_bg_floodfill(
            crop, tol=30.0, keep_glow=False, clear_interior_holes=clear_holes
        )
        tight = crop_tight(cleaned, pad=2)
        final = resize_hibit(tight, target_h=target_h, add_outline=outline)
        out_path = props_dir / filename
        final.save(out_path)
        print(f"[OK] props/{filename}: {final.size[0]}x{final.size[1]}")

    # 2. Extract landed/open supply crate + high-contrast Order & Chaos arrows
    its = Image.open(args.items_sheet).convert("RGB")
    iw, ih = its.size

    # Center: landed open supply crate (approx x: 35%..65%, y: 18%..92%)
    crate_crop = its.crop((int(iw * 0.34), int(ih * 0.22), int(iw * 0.65), int(ih * 0.90)))
    crate_clean = remove_dark_bg_floodfill(crate_crop, tol=30.0, keep_glow=True)
    crate_final = resize_hibit(crop_tight(crate_clean, pad=2), target_h=34, add_outline=True)
    crate_final.save(props_dir / "supply_landed.png")
    print(f"[OK] props/supply_landed.png: {crate_final.size[0]}x{crate_final.size[1]}")

    # Top-right: Order emerald-cyan war arrow
    order_crop = its.crop((int(iw * 0.66), int(ih * 0.16), int(iw * 0.98), int(ih * 0.48)))
    order_arrow = build_clean_arrow(order_crop, width=44, height=16)
    order_arrow.save(V3 / "archer" / "items" / "arrow.png")
    print(f"[OK] archer/items/arrow.png: {order_arrow.size[0]}x{order_arrow.size[1]}")

    # Bottom-right: Chaos crimson barbed arrow
    chaos_crop = its.crop((int(iw * 0.66), int(ih * 0.54), int(iw * 0.98), int(ih * 0.86)))
    chaos_arrow = build_clean_arrow(chaos_crop, width=44, height=16)
    chaos_arrow.save(V3 / "enemy" / "archer" / "items" / "arrow.png")
    print(f"[OK] enemy/archer/items/arrow.png: {chaos_arrow.size[0]}x{chaos_arrow.size[1]}")


if __name__ == "__main__":
    main()
