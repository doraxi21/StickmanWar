"""Upgraded 3200x360 (5 full 640x360 viewports) panoramic Hi-Bit Frost Night map
with genuine 2D Side-View Hi-Bit extracted props (Nordic stone ruin arch, glowing runestone,
ice crystal clusters, snow-laden pine & ice-lantern graves) placed non-repetitively along
the horizon snowline (ZERO flat Pillow boxes, ZERO flags, ZERO dashed lines) + 7-zone
map template JSON with a spacious 960px Central Clash Zone.

Outputs crisp nearest-neighbor parallax layers + composite preview + template JSON into:
  animation/test/v3/map_frost_wide/
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
V3_DIR = ROOT / "animation" / "test" / "v3"
PROPS_DIR = V3_DIR / "props"
OUT_DIR = V3_DIR / "map_frost_wide"

VIEW_W = 640
VIEW_H = 360
WORLD_W = 3200
HORIZON_Y = 176

# Locked Frost Night Hi-Bit palette
SKY_0 = (11, 25, 44, 255)
SKY_1 = (16, 37, 62, 255)
SKY_2 = (22, 52, 82, 255)
SKY_3 = (30, 70, 102, 255)

HALO_0 = (26, 74, 98, 255)
HALO_1 = (42, 112, 134, 255)
HALO_2 = (74, 166, 184, 255)
HALO_3 = (132, 224, 234, 255)
MOON_OUT = (188, 248, 254, 255)
MOON_IN = (224, 253, 255, 255)
STAR_COL = (206, 248, 255, 255)

MTN_FAR = (34, 62, 92, 255)
MTN_DARK = (46, 80, 114, 255)
MTN_MID = (68, 108, 142, 255)
MTN_SNOW = (184, 234, 248, 255)
MTN_SNOW_HI = (224, 250, 255, 255)

PINE_DARK = (16, 38, 56, 255)
PINE_MID = (24, 54, 76, 255)

SNOW_SHADE = (158, 228, 240, 255)
SNOW_MID = (196, 244, 250, 255)
SNOW_BRIGHT = (222, 251, 255, 255)
SNOW_HIGH = (236, 254, 255, 255)

EARTH_DARK = (108, 72, 42, 255)
EARTH_MID = (150, 106, 62, 255)


def build_sky_moon() -> Image.Image:
    im = Image.new("RGBA", (VIEW_W, VIEW_H), SKY_0)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, VIEW_W, 54), fill=SKY_0)
    d.rectangle((0, 54, VIEW_W, 106), fill=SKY_1)
    d.rectangle((0, 106, VIEW_W, 152), fill=SKY_2)
    d.rectangle((0, 152, VIEW_W, 210), fill=SKY_3)

    mx, my = 320, 102
    for r, col in [
        (112, HALO_0), (94, HALO_1), (78, HALO_2),
        (65, HALO_3), (56, MOON_OUT), (46, MOON_IN),
    ]:
        d.ellipse((mx - r, my - r, mx + r, my + r), fill=col)

    for cx, cy, cr in [(296, 86, 9), (338, 118, 7), (344, 82, 5), (308, 126, 6)]:
        d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=MOON_OUT)

    rng = random.Random(303)
    for _ in range(58):
        sx = rng.randint(8, VIEW_W - 8)
        sy = rng.randint(6, 146)
        if math.hypot(sx - mx, sy - my) < 118:
            continue
        sz = 2 if rng.random() < 0.25 else 1
        d.rectangle((sx, sy, sx + sz - 1, sy + sz - 1), fill=STAR_COL)
    return im


def build_mountains() -> Image.Image:
    w, h = 1920, 220
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    far_peaks = [
        (0, h), (0, 142), (120, 100), (245, 134), (380, 86), (510, 126),
        (650, 92), (795, 130), (930, 80), (1075, 122), (1210, 90),
        (1365, 132), (1505, 84), (1650, 124), (1790, 94), (w, 136), (w, h),
    ]
    d.polygon(far_peaks, fill=MTN_FAR)

    peaks = [
        (90, 92, 118), (265, 74, 138), (450, 102, 128), (640, 60, 158),
        (850, 86, 136), (1055, 58, 162), (1260, 88, 132), (1465, 66, 152),
        (1675, 84, 140), (1855, 72, 120),
    ]
    for px, py, half_w in peaks:
        d.polygon([(px - half_w, h), (px, py), (px + 12, h)], fill=MTN_DARK)
        d.polygon([(px, py), (px + half_w, h), (px + 8, h)], fill=MTN_MID)
        snow_y = py + int((h - py) * 0.36)
        d.polygon([
            (px, py), (px + int(half_w * 0.44), snow_y), (px + int(half_w * 0.24), snow_y - 6),
            (px + int(half_w * 0.10), snow_y + 7), (px - int(half_w * 0.16), snow_y - 4),
        ], fill=MTN_SNOW)
        d.polygon([
            (px, py), (px + int(half_w * 0.28), py + int((h - py) * 0.22)),
            (px + int(half_w * 0.08), py + int((h - py) * 0.20)),
        ], fill=MTN_SNOW_HI)
    return im


def build_trees() -> Image.Image:
    w, h = 2400, 120
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = random.Random(707)
    d.rectangle((0, h - 22, w, h), fill=PINE_DARK)

    for row_col, base_off, min_h, max_h in [(PINE_MID, 18, 34, 62), (PINE_DARK, 14, 36, 70)]:
        x = rng.randint(0, 8)
        while x < w:
            tw = rng.randint(14, 26)
            th = rng.randint(min_h, max_h)
            cx = x + tw // 2
            top_y = h - base_off - th
            for tier in range(3):
                ty = top_y + tier * (th // 4)
                bw = int(tw * (0.42 + tier * 0.31))
                d.polygon([(cx, ty), (cx - bw, ty + th // 2), (cx + bw, ty + th // 2)], fill=row_col)
            x += rng.randint(11, 19)
    return im


def paste_prop(
    canvas: Image.Image,
    prop_img: Image.Image,
    cx: int,
    base_y: int,
    scale: float = 1.0,
    flip_x: bool = False,
) -> None:
    """Composite a Hi-Bit 2D side-view prop onto the snow horizon with nearest-neighbor clarity."""
    p = prop_img
    if flip_x:
        p = p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if abs(scale - 1.0) > 1e-3:
        nw = max(8, round(p.width * scale))
        nh = max(8, round(p.height * scale))
        p = p.resize((nw, nh), Image.Resampling.NEAREST)
    px = int(cx - p.width // 2)
    py = int(base_y - p.height)
    # Soft contact snow shadow right beneath the flat base
    d = ImageDraw.Draw(canvas)
    d.ellipse((px + 4, base_y - 4, px + p.width - 4, base_y + 3), fill=SNOW_SHADE)
    canvas.alpha_composite(p, (px, py))


def build_ground_3200() -> Image.Image:
    im = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 3 crisp snow depth contours across 3200px
    pts = (
        [(0, VIEW_H)]
        + [(x, int(HORIZON_Y + math.sin(x * 0.0065) * 8 + math.cos(x * 0.017) * 4)) for x in range(0, WORLD_W + 16, 16)]
        + [(WORLD_W, VIEW_H)]
    )
    d.polygon(pts, fill=SNOW_MID)

    pts2 = (
        [(0, VIEW_H)]
        + [(x, int(HORIZON_Y + 26 + math.sin(x * 0.0085 + 1.2) * 7)) for x in range(0, WORLD_W + 24, 24)]
        + [(WORLD_W, VIEW_H)]
    )
    d.polygon(pts2, fill=SNOW_BRIGHT)

    pts3 = (
        [(0, VIEW_H)]
        + [(x, int(228 + math.sin(x * 0.005 + 2.4) * 5)) for x in range(0, WORLD_W + 32, 32)]
        + [(WORLD_W, VIEW_H)]
    )
    d.polygon(pts3, fill=SNOW_HIGH)

    # Organic non-repeating angular snowdrift shadow wedges across combat lane
    drifts = [
        (65, 294, 88, 9), (295, 338, 124, 11), (560, 248, 102, 8),
        (820, 342, 134, 12), (1090, 286, 118, 10), (1345, 336, 136, 11),
        (1600, 272, 146, 10), (1865, 334, 132, 11), (2125, 250, 106, 8),
        (2385, 340, 130, 12), (2665, 292, 112, 9), (2940, 336, 126, 11),
        (3110, 296, 84, 9),
    ]
    for x, y, w, h in drifts:
        d.polygon([(x, y), (x + w, y - h // 2), (x + w - 18, y + h // 2), (x - 14, y + h // 3)], fill=SNOW_SHADE)

    # Subtle exposed frozen-earth ridges tucked right along upper snowbank
    for ex, ey, ew in [
        (42, 212, 84), (490, 208, 78), (970, 212, 92), (1440, 208, 86),
        (1785, 212, 94), (2260, 208, 88), (2735, 212, 90), (3090, 209, 92),
    ]:
        d.polygon(
            [(ex, ey), (ex + ew // 3, ey - 6), (ex + int(ew * 0.72), ey - 4), (ex + ew, ey + 2), (ex + ew - 10, ey + 5), (ex + 8, ey + 4)],
            fill=EARTH_DARK,
        )
        d.polygon(
            [(ex + 8, ey - 1), (ex + ew // 3, ey - 5), (ex + int(ew * 0.70), ey - 3), (ex + ew - 12, ey + 1)],
            fill=EARTH_MID,
        )

    # Load real extracted 2D Side-View Hi-Bit props (fall back gracefully only if missing)
    prop_files = {
        "ruin_arch": PROPS_DIR / "ruin_arch.png",
        "runestone": PROPS_DIR / "runestone.png",
        "ice_crystals": PROPS_DIR / "ice_crystals.png",
        "pine_grave": PROPS_DIR / "pine_grave.png",
    }
    props = {k: Image.open(p).convert("RGBA") for k, p in prop_files.items() if p.exists()}

    # Carefully curated, non-repeating environmental landmarks across all 3200px!
    # Every landmark rests flush on the snow horizon (y = 204..216), leaving the 2.5D combat lane (y = 236..344) 100% clean.
    placements = [
        # Player Defense & Safe flank
        ("pine_grave",   210, 210, 0.96, False),
        ("ice_crystals", 530, 214, 0.85, False),
        # Player Attack zone
        ("ruin_arch",    780, 212, 0.95, False),
        ("pine_grave",  1025, 210, 0.88, True),
        # Wide Central Clash Zone (1120..2080 — 960px open!)
        ("ice_crystals", 1255, 214, 1.00, True),
        ("runestone",    1600, 212, 1.05, False),  # Iconic glowing Frost Runestone marking midfield center!
        ("ruin_arch",    1935, 212, 0.90, True),
        # Enemy Attack zone
        ("pine_grave",   2210, 210, 0.92, False),
        ("ice_crystals", 2465, 214, 0.92, False),
        # Enemy Defense & Safe flank
        ("runestone",    2705, 211, 0.84, True),
        ("pine_grave",   2995, 210, 0.96, True),
    ]
    for name, cx, by, sc, fl in placements:
        if name in props:
            paste_prop(im, props[name], cx, by, scale=sc, flip_x=fl)

    # Subtle foreground snow tufts along very bottom rim (y = 352..359) for depth
    for fx in (110, 390, 710, 1040, 1370, 1690, 2020, 2360, 2700, 3040):
        d.polygon([(fx - 18, 360), (fx - 4, 351), (fx + 14, 353), (fx + 22, 360)], fill=SNOW_MID)
        d.polygon([(fx - 12, 360), (fx - 2, 353), (fx + 10, 355), (fx + 14, 360)], fill=SNOW_HIGH)

    return im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Clean old 1920px filenames if present
    for old_name in ("layer_ground_1920.png", "plate_frost_1920.png", "layer_mountains_1280.png", "layer_trees_1600.png"):
        old_p = OUT_DIR / old_name
        if old_p.exists():
            old_p.unlink()

    sky = build_sky_moon()
    mtns = build_mountains()
    trees = build_trees()
    ground = build_ground_3200()

    sky.save(OUT_DIR / "layer_sky_moon.png")
    mtns.save(OUT_DIR / "layer_mountains_1920.png")
    trees.save(OUT_DIR / "layer_trees_2400.png")
    ground.save(OUT_DIR / "layer_ground_3200.png")

    comp = Image.new("RGBA", (WORLD_W, VIEW_H), SKY_0)
    for tx in range(0, WORLD_W, VIEW_W):
        if tx == VIEW_W * 2:
            comp.alpha_composite(sky, (tx, 0))
        else:
            strip = sky.crop((0, 0, 180, VIEW_H)).resize((VIEW_W, VIEW_H), Image.Resampling.NEAREST)
            comp.alpha_composite(strip, (tx, 0))
    comp.alpha_composite(mtns, (0, 26))
    comp.alpha_composite(mtns.crop((0, 0, WORLD_W - 1920, 220)), (1920, 26))
    comp.alpha_composite(trees, (0, 100))
    comp.alpha_composite(trees.crop((0, 0, WORLD_W - 2400, 120)), (2400, 100))
    comp.alpha_composite(ground, (0, 0))
    comp.save(OUT_DIR / "plate_frost_3200.png")

    # 7-Zone Map Composition Blueprint (3200px = 5.0 viewports):
    # an toan____|-----thu------|>>>>>cong>>>>>|...........giao tranh (960px).............|<<<<<<cong<<<<<|----thu-----|____an toan
    template = {
        "schema": "stickman-war.map-template.v3",
        "template_id": "frost_night_standard_7zone_3200",
        "note": "Standard 2D Hi-Bit 3200px (5-viewport) 7-zone Frost Night map with 960px Central Clash Zone, side-view Hi-Bit props, and wooden stakes borders.",
        "viewport": [VIEW_W, VIEW_H],
        "render_scale": 2,
        "world_size": [WORLD_W, VIEW_H],
        "screen_span": 5.0,
        "vertical_bands_px": {
            "sky_and_celestial": [0, 152],
            "mountains_and_treeline": [58, 184],
            "horizon_line_y": HORIZON_Y,
            "edge_landmarks_strip": [140, 220],
            "open_combat_field_2_5d": [224, 348],
            "foreground_margin": [348, 360],
        },
        "horizontal_zones_px": {
            "player_safe_zone": [-160, 120],
            "player_stakes_x": 120,
            "player_defend_zone": [120, 640],
            "player_statue_x": 380,
            "player_attack_zone": [640, 1120],
            "central_clash_zone": [1120, 2080],
            "center_line_x": 1600,
            "enemy_attack_zone": [2080, 2560],
            "enemy_statue_x": 2820,
            "enemy_defend_zone": [2560, 3080],
            "enemy_stakes_x": 3080,
            "enemy_safe_zone": [3080, 3360],
        },
        "parallax_layers": [
            {"id": "sky_moon", "file": "layer_sky_moon.png", "size": [640, 360], "parallax": 0.06, "y": 0},
            {"id": "mountains", "file": "layer_mountains_1920.png", "size": [1920, 220], "parallax": 0.28, "y": 24},
            {"id": "trees", "file": "layer_trees_2400.png", "size": [2400, 120], "parallax": 0.52, "y": 100},
            {"id": "ground", "file": "layer_ground_3200.png", "size": [3200, 360], "parallax": 1.0, "y": 0},
        ],
        "mine_slots_offline": [
            {"side": 0, "zone": "behind_statue", "x": 265,  "y": 268},
            {"side": 0, "zone": "border",        "x": 625,  "y": 318},
            {"side": 0, "zone": "attack",        "x": 825,  "y": 256},
            {"side": 0, "zone": "attack",        "x": 1020, "y": 320},
            {"side": 1, "zone": "safe",          "x": 3138, "y": 262},
            {"side": 1, "zone": "border",        "x": 2575, "y": 318},
            {"side": 1, "zone": "attack",        "x": 2375, "y": 256},
            {"side": 1, "zone": "attack",        "x": 2180, "y": 320},
        ],
    }
    (OUT_DIR / "map_template_frost.json").write_text(
        json.dumps(template, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Generated upgraded 3200x360 Hi-Bit Frost map (side-view props, 960px clash zone) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
