"""Upgraded 2x-wider (1920x360 = 3 full 640x360 viewports) panoramic Hi-Bit Frost Night map
with rich, non-repeating environmental storytelling props across the entire horizon edge
(ZERO artificial flags or dashed zone lines!) + updated 7-zone map template JSON.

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

STONE_OUT = (20, 32, 42, 255)
STONE_DARK = (74, 92, 108, 255)
STONE_MID = (118, 140, 156, 255)
STONE_HI = (168, 192, 206, 255)

WOOD_DARK = (54, 36, 24, 255)
WOOD_MID = (94, 64, 42, 255)
ICE_DARK = (58, 142, 192, 255)
ICE_MID = (118, 212, 244, 255)
ICE_HI = (218, 252, 255, 255)
EMBER_M = (246, 126, 38, 255)
EMBER_HI = (255, 228, 118, 255)
RUNE_CYAN = (102, 238, 248, 255)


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
    for _ in range(52):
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

    far_peaks = [
        (0, h), (0, 145), (120, 102), (240, 134), (370, 88), (500, 128),
        (640, 96), (780, 132), (910, 82), (1050, 122), (1180, 92), (w, 136), (w, h),
    ]
    d.polygon(far_peaks, fill=MTN_FAR)

    peaks = [
        (85, 92, 115), (255, 76, 135), (435, 104, 125), (620, 62, 155),
        (825, 86, 135), (1015, 58, 160), (1195, 88, 130),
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
    w, h = 1600, 120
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


# ---------------------------------------------------------------------------
# UNIQUE NON-REPEATING ENVIRONMENTAL STORYTELLING PROPS ALONG HORIZON EDGE
# ---------------------------------------------------------------------------
def draw_gnarled_dead_tree(d: ImageDraw.ImageDraw, x: int, y: int, flip: int = 1, tall: int = 58) -> None:
    """Twisted frosted ancient oak silhouette with snow-dusted dead branches."""
    # Thick base trunk
    d.polygon([(x - 7, y), (x - 4, y - tall // 2), (x + 3, y - tall // 2), (x + 8, y)], fill=STONE_OUT)
    d.polygon([(x - 5, y - 1), (x - 2, y - tall // 2), (x + 2, y - tall // 2), (x + 5, y - 1)], fill=WOOD_DARK)
    d.polygon([(x - 2, y - 1), (x, y - tall // 2), (x + 2, y - tall // 2), (x + 4, y - 1)], fill=WOOD_MID)
    # Asymmetric gnarled branches
    branches = [
        ((x, y - tall // 2), (x + 18 * flip, y - tall + 8), (x + 28 * flip, y - tall)),
        ((x - 1, y - int(tall * 0.45)), (x - 16 * flip, y - int(tall * 0.78)), (x - 24 * flip, y - tall + 10)),
        ((x + 4 * flip, y - int(tall * 0.65)), (x + 2 * flip, y - tall - 4), (x + 12 * flip, y - tall - 8)),
    ]
    for p0, p1, p2 in branches:
        d.line([p0, p1, p2], fill=STONE_OUT, width=5)
        d.line([p0, p1, p2], fill=WOOD_DARK, width=3)
        # Snow cap along upper branch edge
        d.line([(p0[0], p0[1] - 2), (p1[0], p1[1] - 2)], fill=SNOW_BRIGHT, width=1)


def draw_ruined_arch(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Crumbled frost-covered ancient stone archway."""
    # Left & right broken pillars
    d.rectangle((x - 32, y - 54, x - 16, y), fill=STONE_OUT)
    d.rectangle((x - 30, y - 52, x - 18, y - 1), fill=STONE_MID)
    d.rectangle((x - 30, y - 52, x - 25, y - 1), fill=STONE_HI)
    d.rectangle((x + 16, y - 42, x + 32, y), fill=STONE_OUT)
    d.rectangle((x + 18, y - 40, x + 30, y - 1), fill=STONE_MID)
    d.rectangle((x + 25, y - 40, x + 30, y - 1), fill=STONE_DARK)
    # Broken lintel stone atop left pillar
    d.polygon([(x - 36, y - 54), (x + 8, y - 56), (x + 2, y - 46), (x - 36, y - 46)], fill=STONE_OUT)
    d.polygon([(x - 34, y - 53), (x + 5, y - 54), (x + 1, y - 48), (x - 34, y - 48)], fill=STONE_HI)
    # Snow cap on lintel
    d.rectangle((x - 33, y - 56, x + 4, y - 53), fill=SNOW_HIGH)


def draw_ice_crystals(d: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0) -> None:
    """Cluster of jagged glowing glacial ice crystals."""
    shards = [(-14, 24, 6, -16), (-4, 38, 8, -4), (8, 30, 7, 12), (16, 18, 5, 22)]
    for ox, sh, bw, tilt in shards:
        bx = x + int(ox * scale)
        h = int(sh * scale)
        w = max(3, int(bw * scale))
        tx = bx + int(math.sin(math.radians(tilt)) * h)
        ty = y - h
        d.polygon([(bx - w - 1, y), (tx, ty - 1), (bx + w + 1, y)], fill=STONE_OUT)
        d.polygon([(bx - w, y - 1), (tx, ty), (bx + w, y - 1)], fill=ICE_DARK)
        d.polygon([(bx - w, y - 1), (tx, ty), (bx + 1, y - 1)], fill=ICE_MID)
        d.polygon([(bx - w // 2, y - 1), (tx, ty), (bx - 1, y - 1)], fill=ICE_HI)


def draw_runestone(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Tall standing monolith carved with glowing cyan frost runes."""
    d.polygon([(x - 13, y), (x - 11, y - 44), (x - 2, y - 56), (x + 11, y - 42), (x + 13, y)], fill=STONE_OUT)
    d.polygon([(x - 11, y - 1), (x - 9, y - 42), (x - 2, y - 53), (x + 9, y - 40), (x + 11, y - 1)], fill=STONE_MID)
    d.polygon([(x - 11, y - 1), (x - 9, y - 42), (x - 2, y - 53), (x - 3, y - 1)], fill=STONE_HI)
    # Glowing ancient rune glyph
    d.line([(x - 1, y - 40), (x - 1, y - 16)], fill=RUNE_CYAN, width=2)
    d.line([(x - 5, y - 34), (x - 1, y - 38), (x + 4, y - 33)], fill=RUNE_CYAN, width=1)
    d.line([(x - 5, y - 24), (x + 4, y - 28)], fill=RUNE_CYAN, width=1)


def draw_battle_relic(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Embedded rusted sword & cracked shield left from an earlier battle."""
    # Cracked half-buried shield
    d.ellipse((x - 16, y - 12, x + 2, y + 4), fill=STONE_OUT)
    d.ellipse((x - 14, y - 10, x, y + 2), fill=STONE_DARK)
    d.ellipse((x - 11, y - 8, x - 3, y), fill=WOOD_MID)
    # Angled rusted sword jammed into snow
    d.line([(x + 6, y), (x + 14, y - 24)], fill=STONE_OUT, width=5)
    d.line([(x + 6, y), (x + 14, y - 24)], fill=STONE_HI, width=2)
    d.line([(x + 8, y - 19), (x + 18, y - 16)], fill=WOOD_MID, width=3)


def draw_brazier(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Iron outpost fire brazier glowing warmly in the snow."""
    d.polygon([(x - 8, y), (x - 5, y - 16), (x + 5, y - 16), (x + 8, y)], fill=STONE_OUT)
    d.polygon([(x - 12, y - 16), (x + 12, y - 16), (x + 8, y - 24), (x - 8, y - 24)], fill=STONE_DARK)
    d.polygon([(x - 7, y - 24), (x, y - 38), (x + 7, y - 24)], fill=EMBER_M)
    d.polygon([(x - 4, y - 24), (x, y - 33), (x + 4, y - 24)], fill=EMBER_HI)


def draw_fallen_log(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    """Snow-dusted fallen pine trunk & protruding branch."""
    d.polygon([(x - 32, y + 2), (x - 28, y - 8), (x + 30, y - 6), (x + 32, y + 4)], fill=STONE_OUT)
    d.polygon([(x - 30, y + 1), (x - 26, y - 6), (x + 28, y - 4), (x + 30, y + 2)], fill=WOOD_DARK)
    d.polygon([(x - 26, y - 6), (x + 26, y - 4), (x + 24, y - 1), (x - 24, y - 2)], fill=WOOD_MID)
    d.line([(x - 22, y - 7), (x + 18, y - 5)], fill=SNOW_HIGH, width=2)


def draw_tombstone(d: ImageDraw.ImageDraw, x: int, y: int, kind: str) -> None:
    if kind == "big":
        d.rectangle((x - 13, y - 34, x + 13, y), fill=STONE_OUT)
        d.ellipse((x - 13, y - 44, x + 13, y - 22), fill=STONE_OUT)
        d.rectangle((x - 11, y - 32, x + 11, y - 1), fill=STONE_MID)
        d.ellipse((x - 11, y - 42, x + 11, y - 22), fill=STONE_MID)
        d.rectangle((x - 11, y - 32, x - 6, y - 1), fill=STONE_HI)
        d.rectangle((x + 5, y - 32, x + 11, y - 1), fill=STONE_DARK)
    elif kind == "cross":
        d.rectangle((x - 3, y - 28, x + 3, y), fill=STONE_OUT)
        d.rectangle((x - 9, y - 22, x + 9, y - 16), fill=STONE_OUT)
        d.rectangle((x - 1, y - 26, x + 1, y - 1), fill=STONE_MID)
        d.rectangle((x - 7, y - 20, x + 7, y - 18), fill=STONE_HI)
    elif kind == "slab":
        d.polygon([(x - 24, y), (x - 16, y - 10), (x + 18, y - 14), (x + 26, y - 4), (x + 12, y + 4)], fill=STONE_OUT)
        d.polygon([(x - 21, y - 1), (x - 14, y - 8), (x + 16, y - 12), (x + 23, y - 4), (x + 11, y + 2)], fill=STONE_MID)
        d.polygon([(x - 14, y - 8), (x + 16, y - 12), (x + 18, y - 8), (x - 10, y - 4)], fill=STONE_HI)


def build_ground_1920() -> Image.Image:
    im = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 3 crisp snow depth contours across 1920px
    pts = [(0, VIEW_H)] + [(x, int(HORIZON_Y + math.sin(x * 0.0085) * 8 + math.cos(x * 0.021) * 4)) for x in range(0, WORLD_W + 16, 16)] + [(WORLD_W, VIEW_H)]
    d.polygon(pts, fill=SNOW_MID)

    pts2 = [(0, VIEW_H)] + [(x, int(HORIZON_Y + 26 + math.sin(x * 0.011 + 1.2) * 7)) for x in range(0, WORLD_W + 24, 24)] + [(WORLD_W, VIEW_H)]
    d.polygon(pts2, fill=SNOW_BRIGHT)

    pts3 = [(0, VIEW_H)] + [(x, int(226 + math.sin(x * 0.006 + 2.4) * 5)) for x in range(0, WORLD_W + 32, 32)] + [(WORLD_W, VIEW_H)]
    d.polygon(pts3, fill=SNOW_HIGH)

    # Organic non-repeating angular snowdrift shadow wedges across combat lane
    for x, y, w, h in [
        (55, 294, 86, 9), (260, 338, 122, 11), (485, 246, 98, 8),
        (705, 342, 134, 12), (915, 286, 118, 10), (1140, 336, 128, 11),
        (1385, 248, 102, 8), (1595, 334, 138, 12), (1795, 298, 92, 9),
    ]:
        d.polygon([(x, y), (x + w, y - h // 2), (x + w - 18, y + h // 2), (x - 14, y + h // 3)], fill=SNOW_SHADE)

    # Exposed frozen-earth ridges tucked right along upper snowbank
    for ex, ey, ew in [(34, 212, 82), (370, 208, 76), (765, 211, 94), (1105, 207, 88), (1515, 212, 96), (1805, 209, 98)]:
        d.polygon([(ex, ey), (ex + ew // 3, ey - 7), (ex + int(ew * 0.72), ey - 5), (ex + ew, ey + 2), (ex + ew - 10, ey + 6), (ex + 8, ey + 5)], fill=EARTH_DARK)
        d.polygon([(ex + 8, ey - 1), (ex + ew // 3, ey - 6), (ex + int(ew * 0.70), ey - 4), (ex + ew - 12, ey + 1)], fill=EARTH_MID)

    # RICH, NON-REPEATING UNIQUE LANDMARKS across all 1920px (ZERO flags, ZERO dashed lines!)
    draw_brazier(d, 150, 208)                    # Player base warm watch-brazier
    draw_gnarled_dead_tree(d, 225, 204, 1, 62)   # Twisted ancient oak behind Player statue
    draw_tombstone(d, 345, 200, "cross")         # Lone weathered cross
    draw_ice_crystals(d, 445, 212, 1.05)         # Glacial crystal outcrop near Player defense rim
    draw_battle_relic(d, 555, 215)               # Old buried sword & shield
    draw_ruined_arch(d, 685, 206)                # Crumbled frost archway
    draw_fallen_log(d, 820, 214)                 # Snow-covered fallen pine trunk entering center clash
    draw_runestone(d, 960, 205)                  # Ancient glowing Frost Runestone marking midfield naturally!
    draw_tombstone(d, 1065, 214, "slab")         # Cracked ancient stone slab
    draw_ice_crystals(d, 1185, 208, 1.2)         # Tall glacial spires on Bot flank
    draw_gnarled_dead_tree(d, 1315, 202, -1, 56) # Opposite gnarled dead oak
    draw_battle_relic(d, 1435, 216)              # Another unique rusted relic
    draw_tombstone(d, 1545, 202, "big")          # Tall monolithic gravestone near Bot statue
    draw_brazier(d, 1755, 208)                   # Bot outpost ember brazier

    # Subtle foreground snow tufts along very bottom rim (y = 352..359) for depth!
    for fx in (90, 340, 620, 875, 1080, 1350, 1640, 1850):
        d.polygon([(fx - 18, 360), (fx - 4, 351), (fx + 14, 353), (fx + 22, 360)], fill=SNOW_MID)
        d.polygon([(fx - 12, 360), (fx - 2, 353), (fx + 10, 355), (fx + 14, 360)], fill=SNOW_HIGH)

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

    comp = Image.new("RGBA", (WORLD_W, VIEW_H), SKY_0)
    for tx in range(0, WORLD_W, VIEW_W):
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

    # Updated 7-Zone Map Composition Blueprint: __|........|>>>>>>>>>>|-------------|<<<<<<<<<<|........|__
    template = {
        "schema": "stickman-war.map-template.v2",
        "template_id": "frost_night_standard_7zone",
        "note": "Standard 2D Hi-Bit 7-zone map layout (half-width Safe zones with wooden stakes + Defense + Attack + Central Clash & Supply Drop zone).",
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
            "player_safe_zone": [-120, 105],
            "player_stakes_x": 105,
            "player_defend_zone": [105, 475],
            "player_statue_x": 290,
            "player_attack_zone": [475, 810],
            "central_clash_zone": [810, 1110],
            "center_line_x": 960,
            "enemy_attack_zone": [1110, 1445],
            "enemy_statue_x": 1630,
            "enemy_defend_zone": [1445, 1815],
            "enemy_stakes_x": 1815,
            "enemy_safe_zone": [1815, 2040],
        },
        "parallax_layers": [
            {"id": "sky_moon", "file": "layer_sky_moon.png", "size": [640, 360], "parallax": 0.08, "y": 0},
            {"id": "mountains", "file": "layer_mountains_1280.png", "size": [1280, 220], "parallax": 0.30, "y": 24},
            {"id": "trees", "file": "layer_trees_1600.png", "size": [1600, 120], "parallax": 0.55, "y": 100},
            {"id": "ground", "file": "layer_ground_1920.png", "size": [1920, 360], "parallax": 1.0, "y": 0},
        ],
        "mine_slots_offline": [
            {"side": 0, "zone": "behind_statue", "x": 202, "y": 266},
            {"side": 0, "zone": "border",        "x": 455, "y": 314},
            {"side": 0, "zone": "attack",        "x": 600, "y": 254},
            {"side": 0, "zone": "attack",        "x": 735, "y": 318},
            {"side": 1, "zone": "safe",          "x": 1860, "y": 258},
            {"side": 1, "zone": "border",        "x": 1465, "y": 314},
            {"side": 1, "zone": "attack",        "x": 1320, "y": 254},
            {"side": 1, "zone": "attack",        "x": 1185, "y": 318},
        ],
    }
    (OUT_DIR / "map_template_frost.json").write_text(json.dumps(template, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated upgraded 1920x360 Hi-Bit Frost map (unique landmarks, no flags) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
