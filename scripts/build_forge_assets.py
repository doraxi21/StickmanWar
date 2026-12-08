"""Forge-backed Asset Builder for StickmanWar:
Uses the installed workspace art skills (generate2dmap/conform_background.py,
generate2dmap/hibit_plate.py) + pixel-exact chroma/slate keying to build:
  1. Home Backdrop (1280x720) & transparent metallic "StickmanWar" Logo -> assets/ui/
  2. Authentic Sylvan & Inferno Statues (144x156) & Pack Cards (240x140) extracted
     directly from the user-approved concept sheets -> assets/props/statues/ & assets/ui/
  3. Authentic HD 6400x720 Campaign Maps 1, 2, 4, 5 processed via generate2dmap
     hibit_plate.py directly from the approved map concept sheets -> assets/maps/
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
UI_DIR = ASSETS / "ui"
STATUES_DIR = ASSETS / "props" / "statues"
MAPS_ROOT = ASSETS / "maps"
SKILLS = ROOT / ".agents" / "skills"
HIBIT_PLATE = SKILLS / "generate2dmap" / "scripts" / "hibit_plate.py"
CONFORM_BG = SKILLS / "generate2dmap" / "scripts" / "conform_background.py"
SCRATCH = ROOT / "drafts" / "forge_work"

# Default artifact sources (override via CLI if needed)
BRAIN = Path("C:/Users/Admin/.gemini/antigravity/brain/270746de-9600-4783-a73b-6eda5a7bbaed")
SRC_HOME_BG = BRAIN / "stickfront_title_bg_clean_1796611438817.jpg"
SRC_HOME_BG_DAWN = BRAIN / "home_bg_golden_dawn_clean_1796623352394.jpg"
SRC_FLANK_ORDER = BRAIN / "page_flank_order_raw_1796725950624.jpg"
SRC_FLANK_INFERNO = BRAIN / "page_flank_inferno_raw_1796725932086.jpg"
SRC_LOGO = BRAIN / "stickmanwar_title_logo_magenta_1796611442959.jpg"
SRC_MAPS_12 = BRAIN / "game_env_concept_meadow_canyon_1796590756378.jpg"
SRC_MAPS_45 = BRAIN / "map4_map5_environment_concept_sheet_1796590755789.jpg"
SRC_SYLVAN = BRAIN / "sylvan_emerald_guard_lineup_1796590757738.jpg"
SRC_INFERNO = BRAIN / "inferno_magma_legion_lineup_1796590759658.jpg"

MINE_SLOTS_OFFLINE = [
    {"side": 0, "zone": "behind_statue", "x": 265,  "y": 268},
    {"side": 0, "zone": "border",        "x": 625,  "y": 318},
    {"side": 0, "zone": "attack",        "x": 825,  "y": 256},
    {"side": 0, "zone": "attack",        "x": 1020, "y": 320},
    {"side": 1, "zone": "safe",          "x": 3138, "y": 262},
    {"side": 1, "zone": "border",        "x": 2575, "y": 318},
    {"side": 1, "zone": "attack",        "x": 2375, "y": 256},
    {"side": 1, "zone": "attack",        "x": 2180, "y": 320},
]

MINE_SLOTS_ONLINE = [
    {"side": 0, "zone": "behind_statue", "x": 265,  "y": 268},
    {"side": 0, "zone": "border",        "x": 625,  "y": 318},
    {"side": 0, "zone": "attack",        "x": 825,  "y": 256},
    {"side": 0, "zone": "attack",        "x": 1020, "y": 320},
    {"side": 1, "zone": "behind_statue", "x": 2935, "y": 268},
    {"side": 1, "zone": "border",        "x": 2575, "y": 318},
    {"side": 1, "zone": "attack",        "x": 2375, "y": 256},
    {"side": 1, "zone": "attack",        "x": 2180, "y": 320},
]


def _fresh_dir(p: Path) -> Path:
    if p.exists():
        shutil.rmtree(p)
    return p


def _flood_key_bg(
    im: Image.Image,
    bg_rgb: tuple[int, int, int],
    tol: int = 44,
    magenta_mode: bool = False,
) -> Image.Image:
    """Border-connected flood-fill keying so interior dark details stay 100% opaque."""
    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.int16)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    if magenta_mode:
        is_bg = ((r > 155) & (b > 145) & (g < 120) & ((r - g) > 55) & ((b - g) > 45))
    else:
        br, bg, bb = bg_rgb
        dist = np.abs(r - br) + np.abs(g - bg) + np.abs(b - bb)
        is_bg = dist <= tol

    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if is_bg[0, x]:
            visited[0, x] = True; q.append((0, x))
        if is_bg[h - 1, x]:
            visited[h - 1, x] = True; q.append((h - 1, x))
    for y in range(h):
        if is_bg[y, 0] and not visited[y, 0]:
            visited[y, 0] = True; q.append((y, 0))
        if is_bg[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True; q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    out = arr.astype(np.uint8)
    out[visited, 3] = 0

    # Clean 1px magenta fringe despill if magenta chroma key
    if magenta_mode:
        fg = ~visited
        fringe = fg & (
            np.roll(visited, 1, axis=0)
            | np.roll(visited, -1, axis=0)
            | np.roll(visited, 1, axis=1)
            | np.roll(visited, -1, axis=1)
        )
        pinkish = fringe & (r > 110) & (b > 100) & (g < 95) & ((r - g) > 28)
        out[pinkish, 3] = 0

    return Image.fromarray(out, "RGBA")


def build_home_backdrop_and_logo() -> None:
    UI_DIR.mkdir(parents=True, exist_ok=True)
    # 1. Conform clean Midnight Citadel Siege backdrop to 1280x720 via generate2dmap conform_background.py
    bg_out = _fresh_dir(SCRATCH / "home_bg")
    res = subprocess.run(
        [
            sys.executable,
            str(CONFORM_BG),
            "conform",
            "--input", str(SRC_HOME_BG),
            "--size", "1280x720",
            "--mode", "cover",
            "--output-dir", str(bg_out),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"conform_background failed: {res.stdout}\n{res.stderr}")
    conformed = next(bg_out.glob("*.png"))
    shutil.copy2(conformed, UI_DIR / "home_bg_midnight.png")
    print(f"[UI] Home Midnight Citadel backdrop (conform_background.py) -> {UI_DIR / 'home_bg_midnight.png'}")

    # 1b. Conform clean Golden Dawn Warfront backdrop to 1280x720 via generate2dmap conform_background.py
    if SRC_HOME_BG_DAWN.exists():
        dawn_out = _fresh_dir(SCRATCH / "home_bg_dawn")
        res_dawn = subprocess.run(
            [
                sys.executable,
                str(CONFORM_BG),
                "conform",
                "--input", str(SRC_HOME_BG_DAWN),
                "--size", "1280x720",
                "--mode", "cover",
                "--output-dir", str(dawn_out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if res_dawn.returncode != 0:
            raise RuntimeError(f"conform_background (dawn) failed: {res_dawn.stdout}\n{res_dawn.stderr}")
        conformed_dawn = next(dawn_out.glob("*.png"))
        shutil.copy2(conformed_dawn, UI_DIR / "home_bg_golden_dawn.png")
        print(f"[UI] Home Golden Dawn backdrop (conform_background.py) -> {UI_DIR / 'home_bg_golden_dawn.png'}")

    # 1c. Build outer-page dual-faction flank murals (540x960 RGBA with soft inner-edge feathering)
    for src_path, out_name, fade_side in (
        (SRC_FLANK_ORDER, "page_flank_order.png", "right"),
        (SRC_FLANK_INFERNO, "page_flank_inferno.png", "left"),
    ):
        if src_path.exists():
            raw_fl = Image.open(src_path).convert("RGBA").resize((540, 960), Image.Resampling.LANCZOS)
            arr = np.array(raw_fl)
            h_f, w_f = arr.shape[:2]
            alpha = np.ones((h_f, w_f), dtype=np.float32)
            # Soft feather along inner edge facing the game frame + top/bottom vignette blend
            inner_px = int(w_f * 0.22)
            ramp_x = np.linspace(0.0, 1.0, inner_px, dtype=np.float32)
            if fade_side == "right":
                alpha[:, w_f - inner_px:] *= ramp_x[::-1][None, :]
            else:
                alpha[:, :inner_px] *= ramp_x[None, :]
            tb_px = int(h_f * 0.08)
            ramp_y = np.linspace(0.0, 1.0, tb_px, dtype=np.float32)
            alpha[:tb_px, :] *= ramp_y[:, None]
            alpha[h_f - tb_px:, :] *= ramp_y[::-1][:, None]
            arr[:, :, 3] = np.clip(arr[:, :, 3].astype(np.float32) * alpha, 0, 255).astype(np.uint8)
            Image.fromarray(arr, "RGBA").save(UI_DIR / out_name)
            print(f"[UI] Page flank mural (540x960 RGBA) -> {UI_DIR / out_name}")

    # 2. Extract crisp transparent StickmanWar logo from pure #FF00FF magenta key
    raw_logo = Image.open(SRC_LOGO).convert("RGBA")
    keyed = _flood_key_bg(raw_logo, (255, 0, 255), magenta_mode=True)
    bbox = keyed.getbbox()
    if not bbox:
        raise RuntimeError("Failed to key StickmanWar logo")
    cropped = keyed.crop(bbox)
    target_w = 640
    target_h = max(64, round(cropped.height * (target_w / cropped.width)))
    logo_final = cropped.resize((target_w, target_h), Image.Resampling.BOX)
    # Hard alpha cleanup after BOX downscale
    la = np.array(logo_final)
    la[:, :, 3] = np.where(la[:, :, 3] >= 120, 255, 0).astype(np.uint8)
    Image.fromarray(la, "RGBA").save(UI_DIR / "logo_stickmanwar.png")
    print(f"[UI] StickmanWar transparent pixel logo ({target_w}x{target_h}) -> {UI_DIR / 'logo_stickmanwar.png'}")


def _clean_interior_slate(im: Image.Image, bg_rgb: tuple[int, int, int], tol: int = 24) -> Image.Image:
    """Clear enclosed pockets (between legs, bows, shields) that match the flat slate sheet backdrop."""
    arr = np.array(im.convert("RGBA"), dtype=np.int16)
    br, bg, bb = bg_rgb
    dist = np.abs(arr[:, :, 0] - br) + np.abs(arr[:, :, 1] - bg) + np.abs(arr[:, :, 2] - bb)
    out = arr.astype(np.uint8)
    out[(out[:, :, 3] > 0) & (dist <= tol), 3] = 0
    return Image.fromarray(out, "RGBA")


def _remove_small_specks(im: Image.Image, min_pixels: int = 24) -> Image.Image:
    """Drop stray disconnected neighbor-edge specks while keeping embers/floating rune dots intact when large enough."""
    arr = np.array(im.convert("RGBA"))
    alpha = arr[:, :, 3] > 0
    h, w = alpha.shape
    seen = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if alpha[y, x] and not seen[y, x]:
                q: deque[tuple[int, int]] = deque([(y, x)])
                seen[y, x] = True
                comp = [(y, x)]
                while q:
                    cy, cx = q.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
                            comp.append((ny, nx))
                if len(comp) < min_pixels:
                    for py, px in comp:
                        arr[py, px, 3] = 0
    return Image.fromarray(arr, "RGBA")


def build_authentic_statues_and_pack_cards() -> None:
    STATUES_DIR.mkdir(parents=True, exist_ok=True)
    UI_DIR.mkdir(parents=True, exist_ok=True)

    # Extract authentic Faction Statues directly from Image 3 (Sylvan) and Image 4 (Inferno)
    statue_crops = [
        ("sylvan", SRC_SYLVAN, (12, 165, 206, 602), (36, 43, 53), 42, 30),
        ("inferno", SRC_INFERNO, (24, 155, 250, 646), (80, 94, 103), 48, 8),
    ]
    for pack_id, src_path, box, bg_rgb, tol, min_speck in statue_crops:
        im = Image.open(src_path).convert("RGBA").crop(box)
        keyed = _flood_key_bg(im, bg_rgb, tol=tol, magenta_mode=False)
        keyed = _clean_interior_slate(keyed, bg_rgb, tol=22)
        keyed = _remove_small_specks(keyed, min_pixels=min_speck)
        bb = keyed.getbbox()
        if bb:
            keyed = keyed.crop(bb)
        # Fit crisply inside 144x156 anchored near bottom center
        canvas = Image.new("RGBA", (144, 156), (0, 0, 0, 0))
        sc = min(132 / keyed.width, 148 / keyed.height)
        nw, nh = max(16, round(keyed.width * sc)), max(16, round(keyed.height * sc))
        resized = keyed.resize((nw, nh), Image.Resampling.BOX)
        ra = np.array(resized)
        ra[:, :, 3] = np.where(ra[:, :, 3] >= 110, 255, 0).astype(np.uint8)
        resized = Image.fromarray(ra, "RGBA")
        canvas.alpha_composite(resized, ((144 - nw) // 2, 154 - nh))
        canvas.save(STATUES_DIR / f"statue_{pack_id}.png")
        print(f"[STATUE] Extracted authentic {pack_id} statue ({nw}x{nh}) -> {STATUES_DIR / f'statue_{pack_id}.png'}")

    # Build crisp 260x148 Pack Select preview cards for ALL 4 packs (ZERO blank canvas, 100% matching approved art!)
    for pack_id, src_path, bg_rgb, tol, strip_box, bg_grad in [
        ("sylvan", SRC_SYLVAN, (36, 43, 53), 42, (16, 118, 1360, 602), ((18, 38, 30, 255), (10, 20, 18, 255))),
        ("inferno", SRC_INFERNO, (80, 94, 103), 48, (24, 148, 1360, 646), ((48, 22, 20, 255), (18, 10, 12, 255))),
    ]:
        card = Image.new("RGBA", (260, 148), bg_grad[1])
        cd = ImageDraw.Draw(card)
        for y in range(148):
            t = y / 147
            col = tuple(round(bg_grad[0][c] * (1 - t) + bg_grad[1][c] * t) for c in range(4))
            cd.line([(0, y), (260, y)], fill=col)
        cd.rectangle((0, 124, 260, 148), fill=(12, 18, 24, 175))

        raw_lineup = Image.open(src_path).convert("RGBA").crop(strip_box)
        keyed_lineup = _flood_key_bg(raw_lineup, bg_rgb, tol=tol, magenta_mode=False)
        keyed_lineup = _clean_interior_slate(keyed_lineup, bg_rgb, tol=24)
        bb = keyed_lineup.getbbox()
        if bb:
            keyed_lineup = keyed_lineup.crop(bb)
        sc = min(248 / keyed_lineup.width, 128 / keyed_lineup.height)
        nw, nh = max(32, round(keyed_lineup.width * sc)), max(32, round(keyed_lineup.height * sc))
        res_lineup = keyed_lineup.resize((nw, nh), Image.Resampling.BOX)
        rla = np.array(res_lineup)
        rla[:, :, 3] = np.where(rla[:, :, 3] >= 100, 255, 0).astype(np.uint8)
        card.alpha_composite(Image.fromarray(rla, "RGBA"), ((260 - nw) // 2, 134 - nh))
        card.save(UI_DIR / f"pack_card_{pack_id}.png")
        print(f"[PACK CARD] Built authentic {pack_id} lineup card -> {UI_DIR / f'pack_card_{pack_id}.png'}")

    # 2) Order & Chaos cards: matching 260x148 cards composed from real Order & Chaos statues + units!
    for pack_id, bg_grad in [
        ("order", ((20, 42, 58, 255), (10, 20, 30, 255))),
        ("chaos", ((52, 20, 26, 255), (20, 10, 14, 255))),
    ]:
        card = Image.new("RGBA", (260, 148), bg_grad[1])
        cd = ImageDraw.Draw(card)
        for y in range(148):
            t = y / 147
            col = tuple(round(bg_grad[0][c] * (1 - t) + bg_grad[1][c] * t) for c in range(4))
            cd.line([(0, y), (260, y)], fill=col)
        cd.rectangle((0, 124, 260, 148), fill=(12, 18, 24, 175))

        st = Image.open(STATUES_DIR / f"statue_{pack_id}.png").convert("RGBA")
        st_sm = st.resize((round(st.width * 0.68), round(st.height * 0.68)), Image.Resampling.NEAREST)
        card.alpha_composite(st_sm, (6, 136 - st_sm.height))

        for unit_name, cw, ch, sc, ox in [
            ("sword", 192, 160, 0.56, 52),
            ("sparta", 192, 160, 0.58, 96),
            ("giant", 288, 240, 0.54, 134),
        ]:
            sp_path = ASSETS / "units" / pack_id / unit_name / "idle" / "idle_sheet_1x.png"
            if sp_path.exists():
                fr = Image.open(sp_path).convert("RGBA").crop((0, 0, cw, ch))
                fr_sm = fr.resize((round(cw * sc), round(ch * sc)), Image.Resampling.NEAREST)
                card.alpha_composite(fr_sm, (ox, 142 - fr_sm.height))
        card.save(UI_DIR / f"pack_card_{pack_id}.png")
        print(f"[PACK CARD] Built {pack_id} lineup card -> {UI_DIR / f'pack_card_{pack_id}.png'}")


def _build_map_from_strip(
    map_id: str,
    title: str,
    src_img: Path,
    crop_box: tuple[int, int, int, int],
    ground_y_ratio: float,
    colors: int = 28,
) -> None:
    """Process an approved concept strip via generate2dmap/scripts/hibit_plate.py
    and assemble seamless 6400x720 HD panoramic layers aligned to combat lane y=224..346."""
    raw_strip = Image.open(src_img).convert("RGB").crop(crop_box)
    tmp_in = SCRATCH / f"{map_id}_raw.png"
    tmp_in.parent.mkdir(parents=True, exist_ok=True)
    raw_strip.save(tmp_in)

    # Run installed Forge skill: generate2dmap/scripts/hibit_plate.py
    plate_out = _fresh_dir(SCRATCH / f"plate_{map_id}")
    res = subprocess.run(
        [
            sys.executable,
            str(HIBIT_PLATE),
            "plate",
            "--input", str(tmp_in),
            "--output-dir", str(plate_out),
            "--size", "1280x360",
            "--colors", str(colors),
            "--smooth", "1",
            "--preview-scale", "2",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"hibit_plate failed for {map_id}: {res.stdout}\n{res.stderr}")

    # Load the crisp 1280x360 native Forge Hi-Bit plate -> align ground lane to y=224..360 logical!
    plate_1x = Image.open(plate_out / "plate.png").convert("RGBA")
    pw, ph = plate_1x.size  # 1280 x 360

    # Reposition vertically so the strip's horizon/ground line sits cleanly at y=224 logical (448px HD)
    src_ground_y = round(ph * ground_y_ratio)
    target_ground_y = 224

    aligned_1x = Image.new("RGBA", (pw, 360), plate_1x.getpixel((4, 4)))
    if src_ground_y > target_ground_y:
        # Upper scene is taller -> shift slightly up while keeping full ground band cleanly stretched to bottom
        upper = plate_1x.crop((0, src_ground_y - target_ground_y, pw, src_ground_y))
        aligned_1x.paste(upper, (0, 0))
    else:
        # Extend top sky seamlessly above upper scene
        pad_top = target_ground_y - src_ground_y
        top_strip = plate_1x.crop((0, 0, pw, 12)).resize((pw, pad_top), Image.Resampling.NEAREST)
        aligned_1x.paste(top_strip, (0, 0))
        aligned_1x.paste(plate_1x.crop((0, 0, pw, src_ground_y)), (0, pad_top))

    # Stretch flat ground combat lane crisply from y=224..360 (136px logical) so stickmen stand cleanly ON ground!
    ground_src = plate_1x.crop((0, src_ground_y, pw, ph))
    ground_fit = ground_src.resize((pw, 360 - target_ground_y), Image.Resampling.NEAREST)
    aligned_1x.paste(ground_fit, (0, target_ground_y))

    # Upscale 2x nearest-neighbor -> crisp 2560x720 HD Hi-Bit panoramic tile!
    tile_hd = aligned_1x.resize((pw * 2, 720), Image.Resampling.NEAREST)  # 2560 x 720
    tile_flip = tile_hd.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    # Assemble seamless 6400x720 panoramic world (tile + mirrored tile + tile cropped to 6400 -> ZERO hard seams!)
    world_hd = Image.new("RGBA", (6400, 720), (0, 0, 0, 0))
    world_hd.paste(tile_hd, (0, 0))
    world_hd.paste(tile_flip, (2560, 0))
    world_hd.paste(tile_hd.crop((0, 0, 6400 - 5120, 720)), (5120, 0))

    # Sky layer (1280x720) & transparent empty parallax helpers so full authentic art shines without clipping
    sky_hd = world_hd.crop((640, 0, 1920, 720))
    empty_mtns = Image.new("RGBA", (3840, 440), (0, 0, 0, 0))
    empty_trees = Image.new("RGBA", (4800, 240), (0, 0, 0, 0))

    out_dir = MAPS_ROOT / map_id
    out_dir.mkdir(parents=True, exist_ok=True)
    sky_hd.save(out_dir / "layer_sky.png")
    empty_mtns.save(out_dir / "layer_mountains_3840.png")
    empty_trees.save(out_dir / "layer_trees_4800.png")
    world_hd.save(out_dir / "layer_ground_6400.png")
    world_hd.save(out_dir / "plate_6400.png")
    shutil.copy2(plate_out / "palette.json", out_dir / "palette.json")

    base_doc = {
        "schema": "stickman-war.map-template.v4",
        "map_id": map_id,
        "title": title,
        "art_source": "host_image + generate2dmap/hibit_plate.py",
        "viewport": [640, 360],
        "render_viewport": [1280, 720],
        "render_scale": 2,
        "world_size": [3200, 360],
        "render_world_size": [6400, 720],
        "parallax_layers": [
            {"id": "sky", "file": "layer_sky.png", "size": [1280, 720], "parallax": 0.06, "y": 0},
            {"id": "mountains", "file": "layer_mountains_3840.png", "size": [3840, 440], "parallax": 0.28, "y": 24},
            {"id": "trees", "file": "layer_trees_4800.png", "size": [4800, 240], "parallax": 0.52, "y": 100},
            {"id": "ground", "file": "layer_ground_6400.png", "size": [6400, 720], "parallax": 1.0, "y": 0},
        ],
    }
    (out_dir / "map.offline.json").write_text(
        json.dumps({**base_doc, "mode": "offline", "symmetric": False, "mine_slots": MINE_SLOTS_OFFLINE}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (out_dir / "map.online.json").write_text(
        json.dumps({**base_doc, "mode": "online", "symmetric": True, "pack_exclusivity": True, "mine_slots": MINE_SLOTS_ONLINE}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"[MAP] Built Forge hibit_plate 6400x720 map -> {out_dir}")


def main() -> None:
    build_home_backdrop_and_logo()
    build_authentic_statues_and_pack_cards()
    _build_map_from_strip("01_meadow_dawn", "Màn 1 · Thảo Nguyên Bình Minh", SRC_MAPS_12, (0, 0, 1376, 380), ground_y_ratio=0.73, colors=28)
    _build_map_from_strip("02_canyon_dusk", "Màn 2 · Hẻm Núi Hoàng Hôn", SRC_MAPS_12, (0, 388, 1376, 768), ground_y_ratio=0.74, colors=28)
    _build_map_from_strip("04_arcane_ruins", "Màn 4 · Tàn Tích Huyền Bí", SRC_MAPS_45, (0, 0, 1376, 380), ground_y_ratio=0.74, colors=28)
    _build_map_from_strip("05_volcanic_citadel", "Màn 5 · Pháo Đài Dung Nham", SRC_MAPS_45, (0, 388, 1376, 768), ground_y_ratio=0.76, colors=28)
    if SCRATCH.exists():
        shutil.rmtree(SCRATCH)
    print("ALL Forge-processed UI, Statues, Pack Cards, and 4 Campaign Maps rebuilt successfully!")


if __name__ == "__main__":
    main()
