"""Build a 2x-wider (1920x360 = 3 full 640x360 viewports) panoramic Hi-Bit Frost Night map
and standard map-composition template based on the approved Frost Night layout.

Outputs crisp palette-exact nearest-neighbor layers + composite preview + template JSON into:
  animation/test/v3/map_frost_wide/
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "animation" / "test" / "v3" / "map_frost_wide"

VIEW_W = 640
VIEW_H = 360
WORLD_W = 1920
HORIZON_Y = 176

# Locked Frost Night Hi-Bit palette (matching approved 03_frost_night)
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

STONE_OUT = (28, 42, 54, 255)
STONE_DARK = (86, 106, 122, 255)
STONE_MID = (126, 148, 164, 255)
STONE_HI = (168, 192, 206, 255)

BANNER_BLUE = (84, 198, 210, 255)
BANNER_RED = (224, 86, 72, 255)


def build_sky_moon() -> Image.Image:
    im = Image.new("RGBA", (VIEW_W, VIEW_H), SKY_0)
    d = ImageDraw.Draw(im)
    # Stepped crisp sky bands (no blurry gradient)
    d.rectangle((0, 0, VIEW_W, 54), fill=SKY_0)
    d.rectangle((0, 54, VIEW_W, 106), fill=SKY_1)
    d.rectangle((0, 106, VIEW_W, 152), fill=SKY_2)
    d.rectangle((0, 152, VIEW_W, 210), fill=SKY_3)

    # Giant luminous moon with crisp concentric Hi-Bit halo rings
    mx, my = 320, 102
    for r, col in [
        (112, HALO_0),
        (94, HALO_1),
        (78, HALO_2),
        (65, HALO_3),
        (56, MOON_OUT),
        (46, MOON_IN),
    ]:
        d.ellipse((mx - r, my - r, mx + r, my + r), fill=col)

    # Subtle moon craters
    for cx, cy, cr in [(296, 86, 9), (338, 118, 7), (344, 82, 5), (308, 126, 6)]:
        d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), fill=MOON_OUT)

    # Crisp pixel stars (1px and 2px)
    rng = random.Random(303)
    for _ in range(44):
        sx = rng.randint(8, VIEW_W - 8)
        sy = rng.randint(6, 146)
        if math.hypot(sx - mx, sy - my) < 118:
            continue
        sz = 2 if rng.random() < 0.25 else 1
        d.rectangle((sx, sy, sx + sz - 1, sy + sz - 1), fill=STAR_COL)
    return im


def build_mountains() -> Image.Image:
    w, h = 1280, 220
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Far ridge silhouettes
    far_peaks = [
        (0, h), (0, 145), (120, 102), (240, 134), (370, 88), (500, 128),
        (640, 96), (780, 132), (910, 82), (1050, 122), (1180, 92), (w, 136), (w, h),
    ]
    d.polygon(far_peaks, fill=MTN_FAR)

    # Main crisp jagged alpine peaks with lit right-snow facets and dark left slopes
    peaks = [
        (85, 92, 115),
        (255, 76, 135),
        (435, 104, 125),
        (620, 62, 155),
        (825, 86, 135),
        (1015, 58, 160),
        (1195, 88, 130),
    ]
    base_y = h
    for px, py, half_w in peaks:
        # Left shadowed face
        d.polygon([(px - half_w, base_y), (px, py), (px + 12, base_y)], fill=MTN_DARK)
        # Right lit face
        d.polygon([(px, py), (px + half_w, base_y), (px + 8, base_y)], fill=MTN_MID)
        # Jagged snow cap on peak & right ridge
        snow_y = py + int((base_y - py) * 0.36)
        d.polygon(
            [
                (px, py),
                (px + int(half_w * 0.44), snow_y),
                (px + int(half_w * 0.24), snow_y - 6),
                (px + int(half_w * 0.10), snow_y + 7),
                (px - int(half_w * 0.16), snow_y - 4),
            ],
            fill=MTN_SNOW,
        )
        d.polygon(
            [
                (px, py),
                (px + int(half_w * 0.28), py + int((base_y - py) * 0.22)),
                (px + int(half_w * 0.08), py + int((base_y - py) * 0.20)),
            ],
            fill=MTN_SNOW_HI,
        )
    return im


def build_trees() -> Image.Image:
    w, h = 1600, 120
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = random.Random(707)

    # Solid dark forest floor base
    d.rectangle((0, h - 22, w, h), fill=PINE_DARK)

    # Back spruce row (mid tone)
    x = 6
    while x < w:
        tw = rng.randint(14, 24)
        th = rng.randint(34, 62)
        cx = x + tw // 2
        top_y = h - 18 - th
        for tier in range(3):
            ty = top_y + tier * (th // 4)
            bw = int(tw * (0.45 + tier * 0.30))
            d.polygon([(cx, ty), (cx - bw, ty + th // 2), (cx + bw, ty + th // 2)], fill=PINE_MID)
        x += rng.randint(11, 18)

    # Front spruce row (deep crisp silhouette)
    x = 0
    while x < w:
        tw = rng.randint(16, 26)
        th = rng.randint(36, 70)
        cx = x + tw // 2
        top_y = h - 14 - th
        for tier in range(3):
            ty = top_y + tier * (th // 4)
            bw = int(tw * (0.42 + tier * 0.32))
            d.polygon([(cx, ty), (cx - bw, ty + th // 2), (cx + bw, ty + th // 2)], fill=PINE_DARK)
        x += rng.randint(12, 20)
    return im


def draw_tombstone(d: ImageDraw.ImageDraw, x: int, y: int, kind: str) -> None:
    if kind == "big":
        d.rectangle((x - 13, y - 34, x + 13, y), fill=STONE_OUT)
        d.ellipse((x - 13, y - 44, x + 13, y - 22), fill=STONE_OUT)
        d.rectangle((x - 11, y - 32, x + 11, y - 1), fill=STONE_MID)
        d.ellipse((x - 11, y - 42, x + 11, y - 22), fill=STONE_MID)
        d.rectangle((x - 11, y - 32, x - 6, y - 1), fill=STONE_HI)
        d.rectangle((x + 5, y - 32, x + 11, y - 1), fill=STONE_DARK)
        d.rectangle((x - 6, y - 26, x + 4, y - 24), fill=STONE_DARK)
        d.rectangle((x - 5, y - 20, x + 2, y - 18), fill=STONE_DARK)
    elif kind == "small":
        d.polygon([(x - 8, y), (x - 7, y - 20), (x, y - 25), (x + 8, y - 19), (x + 8, y)], fill=STONE_OUT)
        d.polygon([(x - 6, y - 1), (x - 5, y - 18), (x, y - 22), (x + 6, y - 17), (x + 6, y - 1)], fill=STONE_MID)
        d.rectangle((x + 2, y - 17, x + 6, y - 1), fill=STONE_DARK)
    elif kind == "cross":
        d.rectangle((x - 3, y - 28, x + 3, y), fill=STONE_OUT)
        d.rectangle((x - 9, y - 22, x + 9, y - 16), fill=STONE_OUT)
        d.rectangle((x - 1, y - 26, x + 1, y - 1), fill=STONE_MID)
        d.rectangle((x - 7, y - 20, x + 7, y - 18), fill=STONE_HI)
    elif kind == "slab":
        d.polygon([(x - 24, y), (x - 16, y - 10), (x + 18, y - 14), (x + 26, y - 4), (x + 12, y + 4)], fill=STONE_OUT)
        d.polygon([(x - 21, y - 1), (x - 14, y - 8), (x + 16, y - 12), (x + 23, y - 4), (x + 11, y + 2)], fill=STONE_MID)
        d.polygon([(x - 14, y - 8), (x + 16, y - 12), (x + 18, y - 8), (x - 10, y - 4)], fill=STONE_HI)


def draw_cairn_marker(d: ImageDraw.ImageDraw, x: int, y: int, flag_col: tuple[int, int, int, int]) -> None:
    d.rectangle((x - 2, y - 34, x + 2, y), fill=STONE_OUT)
    d.polygon([(x + 2, y - 33), (x + 18, y - 27), (x + 2, y - 20)], fill=flag_col)
    d.rectangle((x - 8, y - 6, x + 8, y), fill=STONE_OUT)
    d.rectangle((x - 6, y - 5, x + 6, y - 1), fill=STONE_MID)


def build_ground_1920() -> Image.Image:
    im = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Gentle rolling snow horizon around HORIZON_Y = 176 across the full 1920px battlefield
    pts = [(0, VIEW_H)]
    for x in range(0, WORLD_W + 16, 16):
        hy = int(HORIZON_Y + math.sin(x * 0.0085) * 8 + math.cos(x * 0.021) * 4)
        pts.append((x, hy))
    pts.append((WORLD_W, VIEW_H))
    d.polygon(pts, fill=SNOW_MID)

    # Crisp mid-horizon snow shadow contour band
    pts2 = [(0, VIEW_H)]
    for x in range(0, WORLD_W + 24, 24):
        hy = int(HORIZON_Y + 26 + math.sin(x * 0.011 + 1.2) * 7)
        pts2.append((x, hy))
    pts2.append((WORLD_W, VIEW_H))
    d.polygon(pts2, fill=SNOW_BRIGHT)

    # Expansive ultra-bright snowfield combat strip (y = 222..360) for maximum Stickman readability!
    pts3 = [(0, VIEW_H)]
    for x in range(0, WORLD_W + 32, 32):
        hy = int(226 + math.sin(x * 0.006 + 2.4) * 5)
        pts3.append((x, hy))
    pts3.append((WORLD_W, VIEW_H))
    d.polygon(pts3, fill=SNOW_HIGH)

    # Subtle angular frost-drift accent wedges (low visual noise, classic Hi-Bit paper-cut shapes)
    for x, y, w, h in [
        (40, 290, 96, 10), (310, 336, 130, 12), (610, 244, 110, 9),
        (880, 340, 160, 14), (1180, 250, 120, 9), (1470, 334, 140, 12), (1730, 294, 110, 10),
    ]:
        d.polygon([(x, y), (x + w, y - h // 2), (x + w - 18, y + h // 2), (x - 14, y + h // 3)], fill=SNOW_SHADE)

    # Subtle exposed frozen-earth ridges tucked right along upper snowbank edge (y ~ 205..216)
    for ex, ey, ew in [(48, 210, 96), (520, 206, 84), (940, 212, 108), (1380, 208, 92), (1760, 210, 112)]:
        d.polygon(
            [(ex, ey), (ex + ew // 3, ey - 7), (ex + int(ew * 0.72), ey - 5), (ex + ew, ey + 2), (ex + ew - 10, ey + 6), (ex + 8, ey + 5)],
            fill=EARTH_DARK,
        )
        d.polygon(
            [(ex + 8, ey - 1), (ex + ew // 3, ey - 6), (ex + int(ew * 0.70), ey - 4), (ex + ew - 12, ey + 1)],
            fill=EARTH_MID,
        )

    # Weathered graveyard landmarks tucked ONLY along upper edge (y = 186..218) so combat lanes stay 100% clear!
    landmarks = [
        (170, 196, "cross"), (214, 202, "big"), (268, 198, "small"),
        (430, 214, "slab"), (635, 198, "small"), (710, 204, "big"),
        (762, 194, "cross"), (845, 216, "slab"), (1040, 198, "big"),
        (1088, 195, "small"), (1165, 214, "slab"), (1310, 196, "cross"),
        (1480, 202, "small"), (1665, 204, "big"), (1720, 196, "cross"),
    ]
    for lx, ly, kind in landmarks:
        draw_tombstone(d, lx, ly, kind)

    # Tactical zone markers along horizon edge (Player Defend x=560, Center x=960, Enemy Defend x=1360)
    draw_cairn_marker(d, 560, 212, BANNER_BLUE)
    draw_cairn_marker(d, 960, 212, (232, 186, 102, 255))
    draw_cairn_marker(d, 1360, 212, BANNER_RED)

    return im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sky = build_sky_moon()
    mtns = build_mountains()
    trees = build_trees()
    ground = build_ground_1920()

    sky.save(OUT_DIR / "layer_sky_moon.png")
    mtns.save(OUT_DIR / "layer_mountains_1280.png")
    trees.save(OUT_DIR / "layer_trees_1600.png")
    ground.save(OUT_DIR / "layer_ground_1920.png")

    # Full 1920x360 composite preview plate
    comp = Image.new("RGBA", (WORLD_W, VIEW_H), SKY_0)
    for tx in range(0, WORLD_W, VIEW_W):
        # Tile sky bands, keep moon centered once over midfield
        if tx == VIEW_W:
            comp.alpha_composite(sky, (tx, 0))
        else:
            strip = sky.crop((0, 0, 180, VIEW_H)).resize((VIEW_W, VIEW_H), Image.Resampling.NEAREST)
            comp.alpha_composite(strip, (tx, 0))
    comp.alpha_composite(mtns, (0, 26))
    comp.alpha_composite(mtns.crop((0, 0, 640, 220)), (1280, 26))
    comp.alpha_composite(trees, (0, 100))
    comp.alpha_composite(trees.crop((0, 0, 320, 120)), (1600, 100))
    comp.alpha_composite(ground, (0, 0))
    comp.save(OUT_DIR / "plate_frost_1920.png")

    # Standard Map Composition Blueprint (Frost Night layout locked as template for future maps!)
    template = {
        "schema": "stickman-war.map-template.v1",
        "template_id": "frost_night_standard",
        "note": "Standard 2D Hi-Bit map composition locked from Frost Night feedback. Reuse these exact zone proportions, parallax speeds, and horizon/combat-strip ratios for all future campaign biomes.",
        "viewport": [VIEW_W, VIEW_H],
        "render_scale": 2,
        "world_size": [WORLD_W, VIEW_H],
        "screen_span": 3.0,
        "vertical_bands_px": {
            "sky_and_celestial": [0, 152],
            "mountains_and_treeline": [58, 184],
            "horizon_line_y": HORIZON_Y,
            "edge_landmarks_strip": [168, 220],
            "open_combat_field_2_5d": [222, 348],
            "foreground_margin": [348, 360],
        },
        "horizontal_zones_px": {
            "player_safe_zone": [0, 220],
            "player_statue_x": 118,
            "player_defend_zone": [220, 560],
            "midfield_frontier": [560, 1360],
            "center_line_x": 960,
            "enemy_defend_zone": [1360, 1700],
            "enemy_statue_x": 1802,
            "enemy_safe_zone": [1700, 1920],
        },
        "parallax_layers": [
            {"id": "sky_moon", "file": "layer_sky_moon.png", "size": [640, 360], "parallax": 0.08, "y": 0},
            {"id": "mountains", "file": "layer_mountains_1280.png", "size": [1280, 220], "parallax": 0.30, "y": 24},
            {"id": "trees", "file": "layer_trees_1600.png", "size": [1600, 120], "parallax": 0.55, "y": 100},
            {"id": "ground", "file": "layer_ground_1920.png", "size": [1920, 360], "parallax": 1.0, "y": 0},
        ],
        "props_reference": {
            "gold_mine": "assets/ổn/gold_mine_2x/gold_mine_2x_base.png",
            "gold_mine_glint": "assets/ổn/gold_mine_2x/gold_mine_2x_glint.png",
            "statue": "assets/ổn/stone_stickman_statue_2x/stone_stickman_statue_2x_base.png",
        },
        "mine_slots": [
            {"side": 0, "x": 228, "y": 256},
            {"side": 0, "x": 296, "y": 312},
            {"side": 0, "x": 384, "y": 252},
            {"side": 0, "x": 456, "y": 318},
            {"side": 1, "x": 1692, "y": 256},
            {"side": 1, "x": 1624, "y": 312},
            {"side": 1, "x": 1536, "y": 252},
            {"side": 1, "x": 1464, "y": 318},
        ],
    }
    (OUT_DIR / "map_template_frost.json").write_text(json.dumps(template, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated 1920x360 wide Hi-Bit Frost map + standard template -> {OUT_DIR}")


if __name__ == "__main__":
    main()
