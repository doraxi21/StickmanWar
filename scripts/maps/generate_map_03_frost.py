"""Upgraded TRUE HD Hi-Bit (6400x720 render / 3200x360 logical = 5 full 1280x720 viewports)
panoramic Frost Night map with 1:1 HD extracted 2D Side-View Hi-Bit props (Nordic stone ruin arch,
glowing runestone, ice crystal clusters, snow-laden pine & ice-lantern graves) blended cleanly
into the snowline (ZERO bottom black sticker edges, ZERO flags, ZERO dashed lines).

Outputs crisp HD parallax layers + composite preview + dual Offline/Online map JSON into:
  assets/maps/03_frost/
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "assets"
PROPS_DIR = ASSETS_DIR / "props" / "03_frost"
OUT_DIR = ASSETS_DIR / "maps" / "03_frost"

# Logical coordinates remain 640x360 / 3200x360; rendered at true 2x HD Hi-Bit (1280x720 / 6400x720)!
SCALE = 2
VIEW_W = 640 * SCALE       # 1280
VIEW_H = 360 * SCALE       # 720
WORLD_W = 3200 * SCALE     # 6400
HORIZON_Y = 176 * SCALE    # 352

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
    d.rectangle((0, 0, VIEW_W, 54 * SCALE), fill=SKY_0)
    d.rectangle((0, 54 * SCALE, VIEW_W, 106 * SCALE), fill=SKY_1)
    d.rectangle((0, 106 * SCALE, VIEW_W, 152 * SCALE), fill=SKY_2)
    d.rectangle((0, 152 * SCALE, VIEW_W, 210 * SCALE), fill=SKY_3)

    mx, my = 320 * SCALE, 102 * SCALE
    for r, col in [
        (112, HALO_0), (94, HALO_1), (78, HALO_2),
        (65, HALO_3), (56, MOON_OUT), (46, MOON_IN),
    ]:
        rs = r * SCALE
        d.ellipse((mx - rs, my - rs, mx + rs, my + rs), fill=col)

    for cx, cy, cr in [(296, 86, 9), (338, 118, 7), (344, 82, 5), (308, 126, 6)]:
        cxs, cys, crs = cx * SCALE, cy * SCALE, cr * SCALE
        d.ellipse((cxs - crs, cys - crs, cxs + crs, cys + crs), fill=MOON_OUT)

    rng = random.Random(303)
    for _ in range(96):
        sx = rng.randint(12, VIEW_W - 12)
        sy = rng.randint(10, 148 * SCALE)
        if math.hypot(sx - mx, sy - my) < 118 * SCALE:
            continue
        sz = 3 if rng.random() < 0.25 else 2
        d.rectangle((sx, sy, sx + sz - 1, sy + sz - 1), fill=STAR_COL)
    return im


def build_mountains() -> Image.Image:
    w, h = 1920 * SCALE, 220 * SCALE
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    far_peaks = [
        (0, h), (0, 142 * SCALE), (120 * SCALE, 100 * SCALE), (245 * SCALE, 134 * SCALE),
        (380 * SCALE, 86 * SCALE), (510 * SCALE, 126 * SCALE), (650 * SCALE, 92 * SCALE),
        (795 * SCALE, 130 * SCALE), (930 * SCALE, 80 * SCALE), (1075 * SCALE, 122 * SCALE),
        (1210 * SCALE, 90 * SCALE), (1365 * SCALE, 132 * SCALE), (1505 * SCALE, 84 * SCALE),
        (1650 * SCALE, 124 * SCALE), (1790 * SCALE, 94 * SCALE), (w, 136 * SCALE), (w, h),
    ]
    d.polygon(far_peaks, fill=MTN_FAR)

    peaks = [
        (90, 92, 118), (265, 74, 138), (450, 102, 128), (640, 60, 158),
        (850, 86, 136), (1055, 58, 162), (1260, 88, 132), (1465, 66, 152),
        (1675, 84, 140), (1855, 72, 120),
    ]
    for px0, py0, hw0 in peaks:
        px, py, half_w = px0 * SCALE, py0 * SCALE, hw0 * SCALE
        d.polygon([(px - half_w, h), (px, py), (px + 12 * SCALE, h)], fill=MTN_DARK)
        d.polygon([(px, py), (px + half_w, h), (px + 8 * SCALE, h)], fill=MTN_MID)
        snow_y = py + int((h - py) * 0.36)
        d.polygon([
            (px, py), (px + int(half_w * 0.44), snow_y), (px + int(half_w * 0.24), snow_y - 6 * SCALE),
            (px + int(half_w * 0.10), snow_y + 7 * SCALE), (px - int(half_w * 0.16), snow_y - 4 * SCALE),
        ], fill=MTN_SNOW)
        d.polygon([
            (px, py), (px + int(half_w * 0.28), py + int((h - py) * 0.22)),
            (px + int(half_w * 0.08), py + int((h - py) * 0.20)),
        ], fill=MTN_SNOW_HI)
    return im


def build_trees() -> Image.Image:
    w, h = 2400 * SCALE, 120 * SCALE
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = random.Random(707)
    d.rectangle((0, h - 22 * SCALE, w, h), fill=PINE_DARK)

    for row_col, base_off, min_h, max_h in [(PINE_MID, 18, 34, 62), (PINE_DARK, 14, 36, 70)]:
        x = rng.randint(0, 8) * SCALE
        while x < w:
            tw = rng.randint(14, 26) * SCALE
            th = rng.randint(min_h, max_h) * SCALE
            cx = x + tw // 2
            top_y = h - base_off * SCALE - th
            for tier in range(3):
                ty = top_y + tier * (th // 4)
                bw = int(tw * (0.42 + tier * 0.31))
                d.polygon([(cx, ty), (cx - bw, ty + th // 2), (cx + bw, ty + th // 2)], fill=row_col)
            x += rng.randint(11, 19) * SCALE
    return im


def paste_prop_hd(
    canvas: Image.Image,
    prop_img: Image.Image,
    cx_logical: int,
    base_y_logical: int,
    scale: float = 1.0,
    flip_x: bool = False,
) -> None:
    """Composite a 1:1 HD Hi-Bit 2D side-view prop onto the 6400x720 snow horizon."""
    p = prop_img
    if flip_x:
        p = p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if abs(scale - 1.0) > 1e-3:
        nw = max(16, round(p.width * scale))
        nh = max(16, round(p.height * scale))
        p = p.resize((nw, nh), Image.Resampling.NEAREST)
    cx = cx_logical * SCALE
    by = base_y_logical * SCALE
    px = int(cx - p.width // 2)
    py = int(by - p.height)
    # Soft snowdrift shadow blending cleanly beneath the snow base (NO black line!)
    d = ImageDraw.Draw(canvas)
    d.ellipse((px + 10, by - 7, px + p.width - 10, by + 6), fill=SNOW_SHADE)
    canvas.alpha_composite(p, (px, py))


def build_ground_6400() -> Image.Image:
    im = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 3 crisp snow depth contours across 6400px
    pts = (
        [(0, VIEW_H)]
        + [(x * SCALE, int((176 + math.sin(x * 0.0065) * 8 + math.cos(x * 0.017) * 4) * SCALE)) for x in range(0, 3201, 12)]
        + [(WORLD_W, VIEW_H)]
    )
    d.polygon(pts, fill=SNOW_MID)

    pts2 = (
        [(0, VIEW_H)]
        + [(x * SCALE, int((202 + math.sin(x * 0.0085 + 1.2) * 7) * SCALE)) for x in range(0, 3201, 16)]
        + [(WORLD_W, VIEW_H)]
    )
    d.polygon(pts2, fill=SNOW_BRIGHT)

    pts3 = (
        [(0, VIEW_H)]
        + [(x * SCALE, int((228 + math.sin(x * 0.005 + 2.4) * 5) * SCALE)) for x in range(0, 3201, 24)]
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
    for x0, y0, w0, h0 in drifts:
        x, y, w, h = x0 * SCALE, y0 * SCALE, w0 * SCALE, h0 * SCALE
        d.polygon([(x, y), (x + w, y - h // 2), (x + w - 18 * SCALE, y + h // 2), (x - 14 * SCALE, y + h // 3)], fill=SNOW_SHADE)

    # Subtle exposed frozen-earth ridges tucked right along upper snowbank
    for ex0, ey0, ew0 in [
        (42, 212, 84), (490, 208, 78), (970, 212, 92), (1440, 208, 86),
        (1785, 212, 94), (2260, 208, 88), (2735, 212, 90), (3090, 209, 92),
    ]:
        ex, ey, ew = ex0 * SCALE, ey0 * SCALE, ew0 * SCALE
        d.polygon(
            [(ex, ey), (ex + ew // 3, ey - 6 * SCALE), (ex + int(ew * 0.72), ey - 4 * SCALE), (ex + ew, ey + 2 * SCALE), (ex + ew - 10 * SCALE, ey + 5 * SCALE), (ex + 8 * SCALE, ey + 4 * SCALE)],
            fill=EARTH_DARK,
        )
        d.polygon(
            [(ex + 8 * SCALE, ey - 1 * SCALE), (ex + ew // 3, ey - 5 * SCALE), (ex + int(ew * 0.70), ey - 3 * SCALE), (ex + ew - 12 * SCALE, ey + 1 * SCALE)],
            fill=EARTH_MID,
        )

    # Load all 10 1:1 HD extracted 2D Side-View Hi-Bit props (Pack 1 + Pack 2!)
    prop_files = {
        "ruin_arch": PROPS_DIR / "ruin_arch.png",
        "runestone": PROPS_DIR / "runestone.png",
        "ice_crystals": PROPS_DIR / "ice_crystals.png",
        "pine_grave": PROPS_DIR / "pine_grave.png",
        "watchtower": PROPS_DIR / "watchtower.png",
        "viking_prow": PROPS_DIR / "viking_prow.png",
        "brazier_banner": PROPS_DIR / "brazier_banner.png",
        "fallen_axe_log": PROPS_DIR / "fallen_axe_log.png",
        "battle_relics": PROPS_DIR / "battle_relics.png",
        "winter_oak": PROPS_DIR / "winter_oak.png",
    }
    props = {k: Image.open(p).convert("RGBA") for k, p in prop_files.items() if p.exists()}

    # Rich, non-repeating environmental storytelling across ALL 5 viewports (3200px logical / 6400px HD)!
    # Every landmark sits flush along the snow horizon (y = 208..218 logical), keeping the combat lane (y = 236..344) 100% open.
    placements = [
        # Player Safe & Defense flank (0..640)
        ("watchtower",     175, 211, 0.94, False),
        ("brazier_banner", 285, 213, 0.88, False),
        ("pine_grave",     485, 211, 0.92, False),
        ("battle_relics",  605, 216, 0.90, False),
        # Player Attack Zone (640..1120)
        ("ruin_arch",      765, 212, 0.96, False),
        ("fallen_axe_log", 915, 216, 0.95, False),
        ("winter_oak",    1055, 211, 0.92, False),
        # Wide Central Clash Zone (1120..2080 — 960px rich Nordic battlefield!)
        ("ice_crystals",  1215, 214, 0.96, True),
        ("viking_prow",   1395, 213, 0.98, False),
        ("battle_relics", 1505, 217, 0.88, True),
        ("runestone",     1600, 212, 1.06, False),  # Glowing Frost Runestone marking midfield center!
        ("brazier_banner",1715, 214, 0.86, True),
        ("fallen_axe_log",1845, 216, 0.92, True),
        ("ruin_arch",     1995, 212, 0.92, True),
        # Enemy Attack Zone (2080..2560)
        ("winter_oak",    2155, 211, 0.95, True),
        ("battle_relics", 2295, 217, 0.92, False),
        ("ice_crystals",  2445, 214, 0.94, False),
        # Enemy Defense & Safe flank (2560..3200)
        ("pine_grave",    2635, 211, 0.92, True),
        ("viking_prow",   2755, 213, 0.86, True),
        ("brazier_banner",2920, 213, 0.88, True),
        ("watchtower",    3035, 211, 0.94, True),
    ]
    for name, cx, by, sc, fl in placements:
        if name in props:
            paste_prop_hd(im, props[name], cx, by, scale=sc, flip_x=fl)

    # Subtle foreground snow tufts along very bottom rim
    for fx0 in (110, 390, 710, 1040, 1370, 1690, 2020, 2360, 2700, 3040):
        fx = fx0 * SCALE
        d.polygon([(fx - 36, VIEW_H), (fx - 8, VIEW_H - 18), (fx + 28, VIEW_H - 14), (fx + 44, VIEW_H)], fill=SNOW_MID)
        d.polygon([(fx - 24, VIEW_H), (fx - 4, VIEW_H - 14), (fx + 20, VIEW_H - 10), (fx + 28, VIEW_H)], fill=SNOW_HIGH)

    return im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old_name in (
        "layer_ground_1920.png", "plate_frost_1920.png",
        "layer_mountains_1280.png", "layer_trees_1600.png",
        "layer_mountains_1920.png", "layer_trees_2400.png",
        "layer_ground_3200.png", "plate_frost_3200.png",
    ):
        old_p = OUT_DIR / old_name
        if old_p.exists():
            old_p.unlink()

    sky = build_sky_moon()
    mtns = build_mountains()
    trees = build_trees()
    ground = build_ground_6400()

    sky.save(OUT_DIR / "layer_sky_moon.png")
    mtns.save(OUT_DIR / "layer_mountains_3840.png")
    trees.save(OUT_DIR / "layer_trees_4800.png")
    ground.save(OUT_DIR / "layer_ground_6400.png")

    # Save 3200x360 half-scale preview plate for lightweight overview while layers stay full 6400x720 HD!
    comp = Image.new("RGBA", (WORLD_W, VIEW_H), SKY_0)
    for tx in range(0, WORLD_W, VIEW_W):
        if tx == VIEW_W * 2:
            comp.alpha_composite(sky, (tx, 0))
        else:
            strip = sky.crop((0, 0, 360, VIEW_H)).resize((VIEW_W, VIEW_H), Image.Resampling.NEAREST)
            comp.alpha_composite(strip, (tx, 0))
    comp.alpha_composite(mtns, (0, 26 * SCALE))
    comp.alpha_composite(mtns.crop((0, 0, WORLD_W - mtns.width, mtns.height)), (mtns.width, 26 * SCALE))
    comp.alpha_composite(trees, (0, 100 * SCALE))
    comp.alpha_composite(trees.crop((0, 0, WORLD_W - trees.width, trees.height)), (trees.width, 100 * SCALE))
    comp.alpha_composite(ground, (0, 0))
    comp.save(OUT_DIR / "plate_frost_6400.png")

    mine_slots_offline = [
        {"side": 0, "zone": "behind_statue", "x": 265,  "y": 268},
        {"side": 0, "zone": "border",        "x": 625,  "y": 318},
        {"side": 0, "zone": "attack",        "x": 825,  "y": 256},
        {"side": 0, "zone": "attack",        "x": 1020, "y": 320},
        {"side": 1, "zone": "safe",          "x": 3138, "y": 262},
        {"side": 1, "zone": "border",        "x": 2575, "y": 318},
        {"side": 1, "zone": "attack",        "x": 2375, "y": 256},
        {"side": 1, "zone": "attack",        "x": 2180, "y": 320},
    ]
    mine_slots_online = [
        {"side": 0, "zone": "behind_statue", "x": 265,  "y": 268},
        {"side": 0, "zone": "border",        "x": 625,  "y": 318},
        {"side": 0, "zone": "attack",        "x": 825,  "y": 256},
        {"side": 0, "zone": "attack",        "x": 1020, "y": 320},
        {"side": 1, "zone": "behind_statue", "x": 2935, "y": 268},
        {"side": 1, "zone": "border",        "x": 2575, "y": 318},
        {"side": 1, "zone": "attack",        "x": 2375, "y": 256},
        {"side": 1, "zone": "attack",        "x": 2180, "y": 320},
    ]

    base_template = {
        "schema": "stickman-war.map-template.v4",
        "map_id": "03_frost",
        "template_id": "frost_night_hd_7zone_3200",
        "note": "HD Hi-Bit 1280x720 (6400x720 render / 3200x360 logical = 5 viewports) 7-zone Frost Night map with 960px logical Central Clash Zone and 1:1 HD side-view props.",
        "viewport": [640, 360],
        "render_viewport": [VIEW_W, VIEW_H],
        "render_scale": SCALE,
        "world_size": [3200, 360],
        "render_world_size": [WORLD_W, VIEW_H],
        "screen_span": 5.0,
        "vertical_bands_px": {
            "sky_and_celestial": [0, 152],
            "mountains_and_treeline": [58, 184],
            "horizon_line_y": 176,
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
            {"id": "sky_moon", "file": "layer_sky_moon.png", "size": [1280, 720], "parallax": 0.06, "y": 0},
            {"id": "mountains", "file": "layer_mountains_3840.png", "size": [3840, 440], "parallax": 0.28, "y": 24},
            {"id": "trees", "file": "layer_trees_4800.png", "size": [4800, 240], "parallax": 0.52, "y": 100},
            {"id": "ground", "file": "layer_ground_6400.png", "size": [6400, 720], "parallax": 1.0, "y": 0},
        ],
    }

    offline_doc = {
        **base_template,
        "mode": "offline",
        "symmetric": False,
        "mine_slots": mine_slots_offline,
    }
    online_doc = {
        **base_template,
        "mode": "online",
        "symmetric": True,
        "pack_exclusivity": True,
        "mine_slots": mine_slots_online,
    }
    combined_doc = {
        **base_template,
        "mine_slots_offline": mine_slots_offline,
        "mine_slots_online": mine_slots_online,
    }

    (OUT_DIR / "map.offline.json").write_text(
        json.dumps(offline_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (OUT_DIR / "map.online.json").write_text(
        json.dumps(online_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (OUT_DIR / "map_template_frost.json").write_text(
        json.dumps(combined_doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Generated HD 6400x720 Hi-Bit Frost map + map.offline.json & map.online.json -> {OUT_DIR}")


if __name__ == "__main__":
    main()
