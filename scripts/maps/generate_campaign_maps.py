"""Generate distinct HD Hi-Bit (6400x720 render / 3200x360 logical = 5 viewports)
parallax layers, composite preview plates, and dual Offline/Online map JSONs for
Campaign Maps 1, 2, 4, and 5 (each built with independent palette, sky, architecture,
and open high-contrast 2.5D combat lane):
  - assets/maps/01_meadow_dawn/
  - assets/maps/02_canyon_dusk/
  - assets/maps/04_arcane_ruins/
  - assets/maps/05_volcanic_citadel/
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
MAPS_ROOT = ROOT / "assets" / "maps"
PROPS_ROOT = ROOT / "assets" / "props"


def paste_biome_props(
    canvas: Image.Image,
    biome: str,
    placements: list[tuple[str, int, int, float, bool]],
    shadow_col: tuple[int, int, int, int],
) -> None:
    pdir = PROPS_ROOT / biome
    if not pdir.is_dir():
        return
    cache: dict[str, Image.Image] = {}
    d = ImageDraw.Draw(canvas)
    for name, cx_log, by_log, sc, flip_x in placements:
        if name not in cache:
            p = pdir / f"{name}.png"
            if not p.exists():
                continue
            cache[name] = Image.open(p).convert("RGBA")
        im = cache[name]
        if flip_x:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if abs(sc - 1.0) > 1e-3:
            im = im.resize((max(16, round(im.width * sc)), max(16, round(im.height * sc))), Image.Resampling.NEAREST)
        cx, by = cx_log * SCALE, by_log * SCALE
        px, py = int(cx - im.width // 2), int(by - im.height)
        d.ellipse((px + 10, by - 7, px + im.width - 10, by + 6), fill=shadow_col)
        canvas.alpha_composite(im, (px, py))

SCALE = 2
VIEW_W = 640 * SCALE      # 1280
VIEW_H = 360 * SCALE      # 720
WORLD_W = 3200 * SCALE    # 6400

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


def draw_sky_bands(bands: list[tuple[int, int, tuple[int, int, int, int]]]) -> Image.Image:
    im = Image.new("RGBA", (VIEW_W, VIEW_H), bands[0][2])
    d = ImageDraw.Draw(im)
    for y0, y1, col in bands:
        d.rectangle((0, y0 * SCALE, VIEW_W, y1 * SCALE), fill=col)
    return im


def save_map_bundle(
    map_id: str,
    title: str,
    sky: Image.Image,
    mtns: Image.Image,
    trees: Image.Image,
    ground: Image.Image,
) -> None:
    out_dir = MAPS_ROOT / map_id
    out_dir.mkdir(parents=True, exist_ok=True)
    sky.save(out_dir / "layer_sky.png")
    mtns.save(out_dir / "layer_mountains_3840.png")
    trees.save(out_dir / "layer_trees_4800.png")
    ground.save(out_dir / "layer_ground_6400.png")

    comp = Image.new("RGBA", (WORLD_W, VIEW_H), sky.getpixel((4, 4)))
    for tx in range(0, WORLD_W, VIEW_W):
        if tx == VIEW_W * 2:
            comp.alpha_composite(sky, (tx, 0))
        else:
            strip = sky.crop((0, 0, 220, VIEW_H)).resize((VIEW_W, VIEW_H), Image.Resampling.NEAREST)
            comp.alpha_composite(strip, (tx, 0))
    comp.alpha_composite(mtns, (0, 24 * SCALE))
    comp.alpha_composite(mtns.crop((0, 0, WORLD_W - mtns.width, mtns.height)), (mtns.width, 24 * SCALE))
    comp.alpha_composite(trees, (0, 100 * SCALE))
    comp.alpha_composite(trees.crop((0, 0, WORLD_W - trees.width, trees.height)), (trees.width, 100 * SCALE))
    comp.alpha_composite(ground, (0, 0))
    comp.save(out_dir / "plate_6400.png")

    base_doc = {
        "schema": "stickman-war.map-template.v4",
        "map_id": map_id,
        "title": title,
        "viewport": [640, 360],
        "render_viewport": [VIEW_W, VIEW_H],
        "render_scale": SCALE,
        "world_size": [3200, 360],
        "render_world_size": [WORLD_W, VIEW_H],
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
    print(f"Generated HD 6400x720 map + dual templates -> {out_dir}")


# ---------------- MAP 1: MEADOW DAWN ----------------
def build_map_01_meadow() -> None:
    sky = draw_sky_bands([
        (0, 48, (64, 146, 214, 255)),
        (48, 96, (94, 174, 232, 255)),
        (96, 148, (138, 204, 244, 255)),
        (148, 220, (186, 228, 248, 255)),
    ])
    d = ImageDraw.Draw(sky)
    sx, sy = 440 * SCALE, 84 * SCALE
    for r, col in [(76, (255, 242, 186, 90)), (52, (255, 246, 198, 255)), (36, (255, 252, 230, 255))]:
        d.ellipse((sx - r * SCALE, sy - r * SCALE, sx + r * SCALE, sy + r * SCALE), fill=col)
    for cx, cy, cw, ch in [(110, 56, 92, 22), (260, 74, 118, 26), (520, 50, 84, 20)]:
        d.rounded_rectangle((cx * SCALE, cy * SCALE, (cx + cw) * SCALE, (cy + ch) * SCALE), radius=16, fill=(242, 250, 255, 255))
        d.rounded_rectangle(((cx + 18) * SCALE, (cy - 10) * SCALE, (cx + cw - 16) * SCALE, (cy + 12) * SCALE), radius=14, fill=(252, 254, 255, 255))

    # Rolling emerald hills
    mw, mh = 1920 * SCALE, 220 * SCALE
    mtns = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mtns)
    far = [(0, mh)] + [(x * SCALE, int((112 + math.sin(x * 0.009) * 26 + math.cos(x * 0.021) * 10) * SCALE)) for x in range(0, 1921, 16)] + [(mw, mh)]
    dm.polygon(far, fill=(76, 148, 128, 255))
    mid = [(0, mh)] + [(x * SCALE, int((138 + math.sin(x * 0.013 + 1.5) * 22) * SCALE)) for x in range(0, 1921, 16)] + [(mw, mh)]
    dm.polygon(mid, fill=(64, 152, 92, 255))
    # Distant stone keep silhouette
    for kx in (420, 1380):
        x0 = kx * SCALE
        dm.rectangle((x0, 96 * SCALE, x0 + 44 * SCALE, mh), fill=(86, 108, 118, 255))
        dm.rectangle((x0 + 12 * SCALE, 74 * SCALE, x0 + 32 * SCALE, 96 * SCALE), fill=(96, 118, 128, 255))

    # Broadleaf meadow treeline
    tw, th = 2400 * SCALE, 120 * SCALE
    trees = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dt = ImageDraw.Draw(trees)
    rng = random.Random(101)
    dt.rectangle((0, th - 24 * SCALE, tw, th), fill=(40, 102, 54, 255))
    for x0 in range(0, 2400, 26):
        r = rng.randint(14, 24) * SCALE
        cy = th - rng.randint(24, 42) * SCALE
        cx = x0 * SCALE
        dt.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(48, 122, 62, 255))
        dt.ellipse((cx - int(r * 0.7), cy - r, cx + int(r * 0.5), cy), fill=(78, 160, 74, 255))

    # Ground + wooden palisade towers & sunlit dirt road
    ground = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(ground)
    top_grass = [(0, VIEW_H)] + [(x * SCALE, int((178 + math.sin(x * 0.007) * 6) * SCALE)) for x in range(0, 3201, 16)] + [(WORLD_W, VIEW_H)]
    dg.polygon(top_grass, fill=(104, 178, 78, 255))
    dg.rectangle((0, 212 * SCALE, WORLD_W, VIEW_H), fill=(156, 206, 102, 255))
    # Wide sunlit ochre dirt battlefield lane (high figure-ground contrast!)
    dg.rectangle((0, 232 * SCALE, WORLD_W, 338 * SCALE), fill=(218, 198, 146, 255))
    dg.rectangle((0, 242 * SCALE, WORLD_W, 326 * SCALE), fill=(230, 214, 166, 255))
    for rx in range(90, 3140, 190):
        dg.ellipse((rx * SCALE, 266 * SCALE, (rx + 96) * SCALE, 276 * SCALE), fill=(206, 184, 130, 255))
    for fx in range(60, 3180, 74):
        dg.rectangle((fx * SCALE, 218 * SCALE, fx * SCALE + 4, 222 * SCALE), fill=(252, 238, 120, 255))
        dg.rectangle(((fx + 14) * SCALE, 344 * SCALE, (fx + 14) * SCALE + 4, 348 * SCALE), fill=(250, 180, 140, 255))

    paste_biome_props(ground, "01_meadow_dawn", [
        ("stone_keep", 170, 212, 1.0, False), ("medieval_banner", 295, 215, 0.95, False),
        ("oak_tree", 475, 213, 1.0, False), ("hay_cart", 605, 217, 0.96, False),
        ("wood_watchtower", 770, 212, 0.98, False), ("wildflower_bush", 915, 218, 1.0, False),
        ("milestone_sign", 1060, 216, 0.96, False), ("oak_tree", 1225, 213, 0.94, True),
        ("stone_bridge_arch", 1410, 216, 1.02, False), ("medieval_banner", 1545, 215, 0.92, False),
        ("stone_keep", 1600, 211, 0.92, False), ("wildflower_bush", 1720, 218, 0.95, True),
        ("hay_cart", 1860, 217, 0.94, True), ("wood_watchtower", 2010, 212, 0.96, True),
        ("oak_tree", 2160, 213, 0.98, False), ("milestone_sign", 2310, 216, 0.95, True),
        ("stone_bridge_arch", 2465, 216, 0.96, True), ("wildflower_bush", 2640, 218, 1.0, False),
        ("hay_cart", 2770, 217, 0.92, False), ("medieval_banner", 2925, 215, 0.95, True),
        ("stone_keep", 3040, 212, 1.0, True),
    ], shadow_col=(118, 168, 72, 255))

    save_map_bundle("01_meadow_dawn", "Màn 1 · Thảo Nguyên Bình Minh", sky, mtns, trees, ground)


# ---------------- MAP 2: CANYON DUSK ----------------
def build_map_02_canyon() -> None:
    sky = draw_sky_bands([
        (0, 44, (68, 30, 56, 255)),
        (44, 92, (124, 52, 58, 255)),
        (92, 142, (194, 92, 56, 255)),
        (142, 220, (242, 166, 90, 255)),
    ])
    d = ImageDraw.Draw(sky)
    sx, sy = 320 * SCALE, 128 * SCALE
    for r, col in [(92, (255, 190, 110, 110)), (62, (255, 212, 130, 255)), (44, (255, 238, 178, 255))]:
        d.ellipse((sx - r * SCALE, sy - r * SCALE, sx + r * SCALE, sy + r * SCALE), fill=col)

    # Terraced red sandstone mesas
    mw, mh = 1920 * SCALE, 220 * SCALE
    mtns = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mtns)
    mesas = [(40, 90, 260), (360, 68, 290), (740, 84, 250), (1080, 62, 310), (1480, 80, 280)]
    for mx, my, mwidth in mesas:
        x0, y0, x1 = mx * SCALE, my * SCALE, (mx + mwidth) * SCALE
        dm.polygon([(x0 - 40, mh), (x0, y0), (x1, y0), (x1 + 48, mh)], fill=(132, 54, 46, 255))
        dm.polygon([(x0, y0), (x1, y0), (x1 + 14, y0 + 26), (x0 - 10, y0 + 26)], fill=(178, 82, 56, 255))

    # Midground desert arches & canyon ridges
    tw, th = 2400 * SCALE, 120 * SCALE
    trees = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dt = ImageDraw.Draw(trees)
    dt.rectangle((0, th - 26 * SCALE, tw, th), fill=(104, 46, 36, 255))
    for ax in (180, 660, 1180, 1720, 2180):
        x = ax * SCALE
        dt.polygon([(x - 70, th), (x - 42, 30 * SCALE), (x + 42, 30 * SCALE), (x + 70, th)], fill=(122, 54, 38, 255))
        dt.ellipse((x - 24, 58 * SCALE, x + 24, 110 * SCALE), fill=(0, 0, 0, 0))

    # Dusty ochre sandstone battlefield
    ground = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(ground)
    dg.rectangle((0, 182 * SCALE, WORLD_W, VIEW_H), fill=(186, 114, 68, 255))
    dg.rectangle((0, 212 * SCALE, WORLD_W, VIEW_H), fill=(214, 152, 96, 255))
    dg.rectangle((0, 232 * SCALE, WORLD_W, 342 * SCALE), fill=(230, 188, 134, 255))
    for rx in range(70, 3140, 175):
        dg.polygon([(rx * SCALE, 286 * SCALE), ((rx + 105) * SCALE, 278 * SCALE), ((rx + 92) * SCALE, 294 * SCALE)], fill=(198, 146, 94, 255))
    paste_biome_props(ground, "02_canyon_dusk", [
        ("archer_outpost", 175, 213, 1.0, False), ("desert_banner", 295, 215, 0.96, False),
        ("saguaro_cactus", 475, 214, 1.0, False), ("sun_bleached_bones", 605, 218, 0.96, False),
        ("canyon_arch", 775, 214, 1.0, False), ("rock_cairn", 925, 218, 0.98, False),
        ("supply_tent", 1070, 215, 0.96, False), ("saguaro_cactus", 1225, 214, 0.94, True),
        ("mesa_totem", 1405, 214, 1.0, False), ("sun_bleached_bones", 1510, 218, 0.94, True),
        ("canyon_arch", 1600, 213, 1.04, False), ("desert_banner", 1720, 215, 0.92, True),
        ("rock_cairn", 1855, 218, 0.96, True), ("archer_outpost", 2005, 213, 0.96, True),
        ("supply_tent", 2165, 215, 0.98, True), ("saguaro_cactus", 2315, 214, 0.96, False),
        ("mesa_totem", 2465, 214, 0.96, True), ("rock_cairn", 2645, 218, 0.98, False),
        ("supply_tent", 2775, 215, 0.92, False), ("desert_banner", 2925, 215, 0.96, True),
        ("archer_outpost", 3040, 213, 1.0, True),
    ], shadow_col=(168, 108, 62, 255))

    save_map_bundle("02_canyon_dusk", "Màn 2 · Hẻm Núi Hoàng Hôn", sky, mtns, trees, ground)


# ---------------- MAP 4: ARCANE RUINS ----------------
def build_map_04_arcane() -> None:
    sky = draw_sky_bands([
        (0, 46, (16, 14, 42, 255)),
        (46, 98, (28, 22, 68, 255)),
        (98, 150, (46, 34, 96, 255)),
        (150, 220, (66, 48, 122, 255)),
    ])
    d = ImageDraw.Draw(sky)
    ex, ey = 320 * SCALE, 96 * SCALE
    d.ellipse((ex - 72 * SCALE, ey - 72 * SCALE, ex + 72 * SCALE, ey + 72 * SCALE), fill=(102, 214, 255, 95))
    d.ellipse((ex - 48 * SCALE, ey - 48 * SCALE, ex + 48 * SCALE, ey + 48 * SCALE), fill=(154, 236, 255, 255))
    d.ellipse((ex - 40 * SCALE, ey - 42 * SCALE, ex + 42 * SCALE, ey + 40 * SCALE), fill=(24, 18, 56, 255))
    rng = random.Random(404)
    for _ in range(90):
        sx, sy = rng.randint(16, VIEW_W - 16), rng.randint(14, 150 * SCALE)
        d.rectangle((sx, sy, sx + 2, sy + 2), fill=(190, 232, 255, 255))

    # Distant broken aqueducts & floating rune spires
    mw, mh = 1920 * SCALE, 220 * SCALE
    mtns = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mtns)
    dm.rectangle((0, 134 * SCALE, mw, mh), fill=(36, 32, 74, 255))
    for bx in range(40, 1900, 180):
        x = bx * SCALE
        dm.rectangle((x, 82 * SCALE, x + 150 * SCALE, 102 * SCALE), fill=(52, 46, 96, 255))
        dm.rectangle((x + 12 * SCALE, 102 * SCALE, x + 36 * SCALE, mh), fill=(46, 40, 88, 255))
        dm.rectangle((x + 110 * SCALE, 102 * SCALE, x + 134 * SCALE, mh), fill=(46, 40, 88, 255))

    # Midground ruined colonnades & glowing crystal spires
    tw, th = 2400 * SCALE, 120 * SCALE
    trees = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dt = ImageDraw.Draw(trees)
    dt.rectangle((0, th - 20 * SCALE, tw, th), fill=(44, 42, 76, 255))
    for rx in range(90, 2340, 150):
        x = rx * SCALE
        h_off = (rx % 3) * 14 * SCALE
        dt.rectangle((x, 26 * SCALE + h_off, x + 20 * SCALE, th), fill=(68, 66, 108, 255))
        dt.polygon([(x + 62 * SCALE, 18 * SCALE), (x + 74 * SCALE, 44 * SCALE), (x + 62 * SCALE, 70 * SCALE), (x + 50 * SCALE, 44 * SCALE)], fill=(122, 224, 255, 220))

    # Pale moonlit-slate ancient courtyard lane (crisp contrast for stickmen!)
    ground = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(ground)
    dg.rectangle((0, 184 * SCALE, WORLD_W, VIEW_H), fill=(96, 104, 136, 255))
    dg.rectangle((0, 214 * SCALE, WORLD_W, VIEW_H), fill=(138, 150, 180, 255))
    dg.rectangle((0, 232 * SCALE, WORLD_W, 342 * SCALE), fill=(168, 180, 206, 255))
    for gx in range(0, WORLD_W, 96):
        dg.line([(gx, 232 * SCALE), (gx - 28, 342 * SCALE)], fill=(136, 148, 176, 255), width=2)
    paste_biome_props(ground, "04_arcane_ruins", [
        ("broken_aqueduct", 175, 213, 1.0, False), ("rune_brazier", 295, 215, 0.96, False),
        ("arcane_pillar", 475, 214, 1.0, False), ("mana_crystal_cluster", 605, 218, 0.96, False),
        ("mossy_archway", 775, 213, 1.0, False), ("ancient_statue_ruin", 925, 214, 0.98, False),
        ("floating_obelisk", 1070, 213, 0.96, False), ("mana_crystal_cluster", 1225, 218, 0.98, True),
        ("astral_orrery", 1405, 214, 1.0, False), ("rune_brazier", 1515, 215, 0.94, True),
        ("floating_obelisk", 1600, 212, 1.08, False), ("arcane_pillar", 1720, 214, 0.95, True),
        ("ancient_statue_ruin", 1855, 214, 0.96, True), ("mossy_archway", 2005, 213, 0.96, True),
        ("broken_aqueduct", 2165, 213, 0.95, True), ("mana_crystal_cluster", 2315, 218, 0.98, False),
        ("astral_orrery", 2465, 214, 0.96, True), ("arcane_pillar", 2645, 214, 0.98, False),
        ("ancient_statue_ruin", 2775, 214, 0.92, False), ("rune_brazier", 2925, 215, 0.96, True),
        ("broken_aqueduct", 3040, 213, 1.0, True),
    ], shadow_col=(104, 114, 144, 255))

    save_map_bundle("04_arcane_ruins", "Màn 4 · Tàn Tích Huyền Bí", sky, mtns, trees, ground)


# ---------------- MAP 5: VOLCANIC CITADEL ----------------
def build_map_05_volcanic() -> None:
    sky = draw_sky_bands([
        (0, 44, (28, 10, 14, 255)),
        (44, 92, (58, 18, 18, 255)),
        (92, 144, (108, 32, 22, 255)),
        (144, 220, (168, 56, 26, 255)),
    ])
    d = ImageDraw.Draw(sky)
    sx, sy = 320 * SCALE, 114 * SCALE
    for r, col in [(88, (255, 112, 42, 95)), (56, (255, 146, 56, 255)), (38, (255, 208, 108, 255))]:
        d.ellipse((sx - r * SCALE, sy - r * SCALE, sx + r * SCALE, sy + r * SCALE), fill=col)

    # Jagged volcanic peaks & glowing distant lava falls
    mw, mh = 1920 * SCALE, 220 * SCALE
    mtns = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mtns)
    peaks = [(140, 46, 170), (500, 62, 180), (920, 34, 210), (1360, 56, 185), (1740, 48, 160)]
    for px0, py0, hw0 in peaks:
        px, py, hw = px0 * SCALE, py0 * SCALE, hw0 * SCALE
        dm.polygon([(px - hw, mh), (px - 26, py), (px + 26, py), (px + hw, mh)], fill=(44, 22, 24, 255))
        dm.polygon([(px - 10, py + 4), (px + 10, py + 4), (px + 28, mh), (px - 24, mh)], fill=(238, 92, 32, 220))
        dm.polygon([(px - 4, py + 6), (px + 4, py + 6), (px + 12, mh), (px - 10, mh)], fill=(255, 198, 72, 240))

    # Obsidian citadel ramparts & spiked iron silhouettes
    tw, th = 2400 * SCALE, 120 * SCALE
    trees = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dt = ImageDraw.Draw(trees)
    dt.rectangle((0, th - 26 * SCALE, tw, th), fill=(36, 18, 20, 255))
    for cx in range(60, 2360, 140):
        x = cx * SCALE
        dt.polygon([(x - 16, th), (x, 28 * SCALE), (x + 16, th)], fill=(54, 26, 28, 255))
        dt.rectangle((x + 36, 56 * SCALE, x + 92, th), fill=(46, 22, 24, 255))

    # Warm ash-basalt stone battlefield (light enough for dark stickmen to stay sharp!)
    ground = Image.new("RGBA", (WORLD_W, VIEW_H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(ground)
    dg.rectangle((0, 184 * SCALE, WORLD_W, VIEW_H), fill=(96, 62, 54, 255))
    dg.rectangle((0, 214 * SCALE, WORLD_W, VIEW_H), fill=(138, 114, 104, 255))
    dg.rectangle((0, 232 * SCALE, WORLD_W, 342 * SCALE), fill=(164, 146, 136, 255))
    # Subtle glowing lava fissure along upper rim (outside combat feet)
    dg.rectangle((0, 214 * SCALE, WORLD_W, 219 * SCALE), fill=(244, 112, 36, 220))
    for rx in range(80, 3140, 185):
        dg.polygon([(rx * SCALE, 282 * SCALE), ((rx + 84) * SCALE, 274 * SCALE), ((rx + 70) * SCALE, 290 * SCALE)], fill=(134, 116, 108, 255))
    paste_biome_props(ground, "05_volcanic_citadel", [
        ("horned_bastion_gate", 175, 213, 0.96, False), ("lava_brazier", 295, 215, 0.96, False),
        ("chained_iron_pylon", 475, 214, 1.0, False), ("magma_vent", 605, 218, 0.98, False),
        ("obsidian_spire", 775, 213, 1.0, False), ("forged_anvil_shrine", 925, 216, 0.98, False),
        ("war_cage_post", 1070, 214, 0.96, False), ("magma_vent", 1225, 218, 0.96, True),
        ("chained_iron_pylon", 1405, 214, 1.0, False), ("cracked_skull_banner", 1515, 215, 0.96, False),
        ("horned_bastion_gate", 1600, 212, 1.04, False), ("lava_brazier", 1720, 215, 0.94, True),
        ("forged_anvil_shrine", 1855, 216, 0.96, True), ("obsidian_spire", 2005, 213, 0.98, True),
        ("war_cage_post", 2165, 214, 0.96, True), ("magma_vent", 2315, 218, 0.98, False),
        ("chained_iron_pylon", 2465, 214, 0.98, True), ("cracked_skull_banner", 2645, 215, 0.98, True),
        ("forged_anvil_shrine", 2775, 216, 0.94, False), ("lava_brazier", 2925, 215, 0.96, True),
        ("horned_bastion_gate", 3040, 213, 0.96, True),
    ], shadow_col=(104, 78, 70, 255))

    save_map_bundle("05_volcanic_citadel", "Màn 5 · Pháo Đài Dung Nham", sky, mtns, trees, ground)


def main() -> None:
    build_map_01_meadow()
    build_map_02_canyon()
    build_map_04_arcane()
    build_map_05_volcanic()


if __name__ == "__main__":
    main()
