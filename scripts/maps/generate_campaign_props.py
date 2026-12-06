"""Generate 32 independent 2D Side-View HD Hi-Bit props (8 per biome) for Campaign Maps 1, 2, 4, and 5:
  - assets/props/01_meadow_dawn/      (8 props)
  - assets/props/02_canyon_dusk/      (8 props)
  - assets/props/04_arcane_ruins/     (8 props)
  - assets/props/05_volcanic_citadel/ (8 props)

Every prop is drawn crisp at 2x HD pixel scale with dark Hi-Bit outlines (leaving bottom ground edge clean!).
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
PROPS_ROOT = ROOT / "assets" / "props"
OUTLINE = (12, 16, 22, 255)


def _new(w: int, h: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _apply_hibit_outline(im: Image.Image) -> Image.Image:
    """Apply crisp 1px dark Hi-Bit outline except on the very bottom 2 rows so props blend into ground cleanly."""
    w, h = im.size
    px = im.load()
    pts: list[tuple[int, int]] = []
    for y in range(h - 2):
        for x in range(w):
            if px[x, y][3] == 0:
                if (
                    (x > 0 and px[x - 1, y][3] > 0)
                    or (x + 1 < w and px[x + 1, y][3] > 0)
                    or (y > 0 and px[x, y - 1][3] > 0)
                    or (y + 1 < h and px[x, y + 1][3] > 0)
                ):
                    pts.append((x, y))
    for x, y in pts:
        px[x, y] = OUTLINE
    return im


def _save(biome: str, name: str, im: Image.Image) -> None:
    out_dir = PROPS_ROOT / biome
    out_dir.mkdir(parents=True, exist_ok=True)
    _apply_hibit_outline(im).save(out_dir / f"{name}.png")


# ===========================================================================
# MAP 1 — MEADOW DAWN (8 crisp medieval countryside props)
# ===========================================================================
def build_meadow_props() -> None:
    b = "01_meadow_dawn"
    # 1. stone_keep
    im, d = _new(140, 148)
    d.rectangle((24, 52, 116, 144), fill=(122, 134, 146, 255))
    d.rectangle((24, 52, 62, 144), fill=(96, 108, 120, 255))
    d.rectangle((46, 20, 94, 62), fill=(134, 146, 158, 255))
    for mx in range(20, 116, 18):
        d.rectangle((mx, 44, mx + 11, 56), fill=(148, 160, 172, 255))
    for mx in range(44, 96, 16):
        d.rectangle((mx, 12, mx + 10, 24), fill=(158, 170, 182, 255))
    d.pieslice((54, 96, 86, 144), 180, 360, fill=(58, 42, 30, 255))
    d.rectangle((54, 120, 86, 144), fill=(58, 42, 30, 255))
    d.rectangle((66, 36, 74, 50), fill=(36, 46, 58, 255))
    _save(b, "stone_keep", im)

    # 2. wood_watchtower
    im, d = _new(96, 140)
    d.rectangle((28, 54, 38, 138), fill=(108, 72, 42, 255))
    d.rectangle((58, 54, 68, 138), fill=(90, 58, 34, 255))
    d.line([(34, 70), (62, 124)], fill=(126, 86, 50, 255), width=6)
    d.line([(62, 70), (34, 124)], fill=(96, 64, 38, 255), width=6)
    d.rectangle((18, 42, 78, 64), fill=(142, 98, 56, 255))
    d.polygon([(12, 44), (48, 14), (84, 44)], fill=(166, 68, 46, 255))
    d.polygon([(48, 14), (84, 44), (54, 44)], fill=(132, 48, 34, 255))
    _save(b, "wood_watchtower", im)

    # 3. medieval_banner
    im, d = _new(72, 112)
    d.rectangle((24, 14, 30, 110), fill=(116, 80, 46, 255))
    d.rectangle((16, 24, 58, 30), fill=(158, 116, 64, 255))
    d.polygon([(28, 30), (56, 30), (56, 76), (42, 90), (28, 76)], fill=(46, 124, 178, 255))
    d.polygon([(42, 30), (56, 30), (56, 76), (42, 90)], fill=(32, 92, 142, 255))
    d.polygon([(42, 42), (49, 54), (42, 66), (35, 54)], fill=(246, 206, 92, 255))
    _save(b, "medieval_banner", im)

    # 4. stone_bridge_arch
    im, d = _new(148, 86)
    d.rectangle((10, 22, 138, 84), fill=(136, 144, 152, 255))
    d.rectangle((10, 22, 138, 34), fill=(172, 180, 188, 255))
    d.pieslice((38, 42, 110, 126), 180, 360, fill=(0, 0, 0, 0))
    d.rectangle((10, 14, 138, 24), fill=(114, 122, 132, 255))
    for sx in range(16, 134, 22):
        d.rectangle((sx, 24, sx + 14, 38), fill=(154, 162, 170, 255))
    _save(b, "stone_bridge_arch", im)

    # 5. oak_tree
    im, d = _new(124, 136)
    d.polygon([(52, 134), (56, 74), (68, 74), (74, 134)], fill=(104, 70, 42, 255))
    d.ellipse((14, 26, 86, 86), fill=(44, 118, 56, 255))
    d.ellipse((46, 22, 112, 82), fill=(54, 138, 62, 255))
    d.ellipse((28, 10, 96, 68), fill=(86, 174, 74, 255))
    d.ellipse((42, 14, 82, 42), fill=(130, 204, 92, 255))
    _save(b, "oak_tree", im)

    # 6. hay_cart
    im, d = _new(108, 72)
    d.ellipse((20, 12, 86, 48), fill=(228, 188, 84, 255))
    d.ellipse((32, 8, 76, 34), fill=(248, 218, 118, 255))
    d.rectangle((14, 34, 92, 54), fill=(134, 88, 48, 255))
    d.ellipse((24, 42, 52, 70), fill=(94, 60, 34, 255))
    d.ellipse((32, 50, 44, 62), fill=(182, 142, 84, 255))
    d.ellipse((64, 42, 92, 70), fill=(94, 60, 34, 255))
    d.ellipse((72, 50, 84, 62), fill=(182, 142, 84, 255))
    _save(b, "hay_cart", im)

    # 7. milestone_sign
    im, d = _new(64, 84)
    d.rectangle((28, 16, 36, 82), fill=(110, 76, 44, 255))
    d.polygon([(12, 22), (48, 22), (58, 30), (48, 38), (12, 38)], fill=(158, 114, 68, 255))
    d.polygon([(52, 44), (16, 44), (8, 52), (16, 60), (52, 60)], fill=(136, 94, 54, 255))
    _save(b, "milestone_sign", im)

    # 8. wildflower_bush
    im, d = _new(84, 52)
    d.ellipse((8, 14, 54, 50), fill=(48, 128, 58, 255))
    d.ellipse((32, 10, 76, 50), fill=(72, 158, 70, 255))
    for fx, fy, fc in [(24, 26, (254, 224, 86, 255)), (44, 20, (252, 142, 128, 255)), (58, 30, (254, 240, 120, 255)), (34, 34, (255, 255, 255, 255))]:
        d.rectangle((fx, fy, fx + 5, fy + 5), fill=fc)
    _save(b, "wildflower_bush", im)


# ===========================================================================
# MAP 2 — CANYON DUSK (8 crisp desert sandstone props)
# ===========================================================================
def build_canyon_props() -> None:
    b = "02_canyon_dusk"
    # 1. canyon_arch
    im, d = _new(152, 118)
    d.polygon([(12, 116), (26, 28), (58, 12), (96, 12), (126, 28), (140, 116)], fill=(166, 78, 52, 255))
    d.polygon([(26, 28), (58, 12), (96, 12), (126, 28), (112, 42), (40, 42)], fill=(214, 118, 72, 255))
    d.pieslice((42, 46, 110, 154), 180, 360, fill=(0, 0, 0, 0))
    _save(b, "canyon_arch", im)

    # 2. archer_outpost
    im, d = _new(112, 134)
    d.rectangle((26, 50, 36, 132), fill=(104, 62, 38, 255))
    d.rectangle((76, 50, 86, 132), fill=(86, 48, 30, 255))
    d.rectangle((14, 46, 98, 60), fill=(138, 86, 48, 255))
    d.polygon([(10, 36), (102, 22), (102, 36), (10, 46)], fill=(214, 152, 88, 255))
    d.rectangle((48, 58, 64, 132), fill=(76, 44, 28, 255))
    _save(b, "archer_outpost", im)

    # 3. mesa_totem
    im, d = _new(76, 124)
    d.rectangle((28, 16, 48, 122), fill=(142, 82, 50, 255))
    d.polygon([(10, 34), (66, 34), (58, 50), (18, 50)], fill=(192, 118, 68, 255))
    d.rectangle((32, 24, 44, 30), fill=(252, 208, 116, 255))
    d.rectangle((32, 64, 44, 72), fill=(242, 124, 64, 255))
    _save(b, "mesa_totem", im)

    # 4. saguaro_cactus
    im, d = _new(76, 108)
    d.rounded_rectangle((30, 14, 46, 106), radius=8, fill=(64, 122, 66, 255))
    d.rounded_rectangle((12, 36, 26, 68), radius=6, fill=(52, 104, 56, 255))
    d.rectangle((18, 56, 34, 68), fill=(52, 104, 56, 255))
    d.rounded_rectangle((50, 28, 64, 62), radius=6, fill=(78, 144, 76, 255))
    d.rectangle((42, 50, 58, 62), fill=(78, 144, 76, 255))
    _save(b, "saguaro_cactus", im)

    # 5. sun_bleached_bones
    im, d = _new(92, 54)
    d.ellipse((14, 16, 52, 48), fill=(236, 224, 198, 255))
    d.polygon([(14, 24), (4, 8), (24, 18)], fill=(214, 198, 168, 255))
    d.polygon([(50, 24), (62, 8), (42, 18)], fill=(214, 198, 168, 255))
    d.ellipse((22, 26, 30, 34), fill=(56, 36, 30, 255))
    d.ellipse((36, 26, 44, 34), fill=(56, 36, 30, 255))
    d.arc((50, 20, 84, 52), 200, 350, fill=(228, 214, 186, 255), width=6)
    _save(b, "sun_bleached_bones", im)

    # 6. supply_tent
    im, d = _new(124, 86)
    d.polygon([(10, 84), (44, 16), (80, 16), (114, 84)], fill=(198, 126, 74, 255))
    d.polygon([(44, 16), (80, 16), (114, 84), (62, 84)], fill=(164, 96, 56, 255))
    d.polygon([(48, 84), (62, 46), (76, 84)], fill=(64, 34, 26, 255))
    _save(b, "supply_tent", im)

    # 7. rock_cairn
    im, d = _new(88, 68)
    d.polygon([(10, 66), (22, 42), (68, 42), (80, 66)], fill=(154, 78, 52, 255))
    d.polygon([(22, 44), (32, 24), (58, 24), (68, 44)], fill=(186, 102, 64, 255))
    d.polygon([(34, 26), (40, 12), (50, 12), (56, 26)], fill=(222, 140, 86, 255))
    _save(b, "rock_cairn", im)

    # 8. desert_banner
    im, d = _new(70, 108)
    d.rectangle((24, 12, 30, 106), fill=(96, 56, 34, 255))
    d.polygon([(30, 22), (62, 30), (50, 44), (64, 58), (30, 66)], fill=(214, 86, 44, 255))
    d.polygon([(30, 34), (48, 44), (30, 54)], fill=(252, 206, 104, 255))
    _save(b, "desert_banner", im)


# ===========================================================================
# MAP 4 — ARCANE RUINS (8 crisp twilight magic props)
# ===========================================================================
def build_arcane_props() -> None:
    b = "04_arcane_ruins"
    # 1. floating_obelisk
    im, d = _new(84, 146)
    d.polygon([(24, 144), (34, 120), (50, 120), (60, 144)], fill=(76, 78, 118, 255))
    d.polygon([(42, 12), (64, 52), (42, 108), (20, 52)], fill=(84, 76, 134, 255))
    d.polygon([(42, 26), (52, 54), (42, 86), (32, 54)], fill=(124, 236, 255, 255))
    _save(b, "floating_obelisk", im)

    # 2. broken_aqueduct
    im, d = _new(152, 128)
    d.rectangle((14, 24, 138, 44), fill=(92, 96, 138, 255))
    d.rectangle((18, 44, 40, 126), fill=(76, 80, 120, 255))
    d.rectangle((66, 44, 88, 126), fill=(84, 88, 128, 255))
    d.rectangle((112, 44, 134, 126), fill=(72, 76, 114, 255))
    d.polygon([(92, 24), (110, 14), (138, 24)], fill=(116, 124, 166, 255))
    d.rectangle((22, 44, 34, 62), fill=(58, 138, 92, 255))
    _save(b, "broken_aqueduct", im)

    # 3. mossy_archway
    im, d = _new(136, 124)
    d.rectangle((18, 26, 118, 122), fill=(96, 102, 142, 255))
    d.pieslice((42, 48, 94, 144), 180, 360, fill=(0, 0, 0, 0))
    d.rectangle((14, 18, 122, 30), fill=(126, 134, 174, 255))
    d.ellipse((18, 14, 66, 36), fill=(52, 142, 92, 255))
    d.rectangle((64, 30, 72, 42), fill=(138, 238, 255, 255))
    _save(b, "mossy_archway", im)

    # 4. mana_crystal_cluster
    im, d = _new(96, 88)
    d.polygon([(22, 86), (14, 44), (30, 24), (46, 86)], fill=(78, 178, 240, 255))
    d.polygon([(40, 86), (48, 14), (66, 36), (62, 86)], fill=(132, 238, 255, 255))
    d.polygon([(56, 86), (76, 44), (84, 60), (74, 86)], fill=(168, 112, 246, 255))
    _save(b, "mana_crystal_cluster", im)

    # 5. astral_orrery
    im, d = _new(104, 120)
    d.polygon([(34, 118), (44, 78), (60, 78), (70, 118)], fill=(86, 88, 128, 255))
    d.ellipse((20, 16, 84, 80), outline=(176, 142, 244, 255), width=6)
    d.ellipse((32, 28, 72, 68), outline=(126, 232, 255, 255), width=4)
    d.ellipse((44, 40, 60, 56), fill=(214, 250, 255, 255))
    _save(b, "astral_orrery", im)

    # 6. ancient_statue_ruin
    im, d = _new(92, 118)
    d.rectangle((22, 92, 70, 116), fill=(86, 92, 128, 255))
    d.polygon([(30, 92), (34, 34), (58, 34), (64, 92)], fill=(108, 114, 152, 255))
    d.ellipse((36, 12, 58, 36), fill=(122, 130, 168, 255))
    d.rectangle((42, 48, 50, 64), fill=(128, 238, 255, 255))
    _save(b, "ancient_statue_ruin", im)

    # 7. rune_brazier
    im, d = _new(74, 98)
    d.polygon([(22, 96), (30, 52), (44, 52), (52, 96)], fill=(80, 82, 120, 255))
    d.polygon([(14, 42), (60, 42), (50, 58), (24, 58)], fill=(112, 118, 158, 255))
    d.polygon([(24, 42), (37, 12), (50, 42)], fill=(134, 238, 255, 255))
    d.polygon([(30, 42), (37, 22), (44, 42)], fill=(230, 252, 255, 255))
    _save(b, "rune_brazier", im)

    # 8. arcane_pillar
    im, d = _new(64, 122)
    d.rectangle((16, 102, 48, 120), fill=(90, 94, 134, 255))
    d.rectangle((20, 22, 44, 104), fill=(108, 114, 154, 255))
    d.polygon([(16, 22), (32, 12), (48, 22)], fill=(132, 138, 178, 255))
    d.rectangle((28, 38, 36, 86), fill=(130, 234, 255, 255))
    _save(b, "arcane_pillar", im)


# ===========================================================================
# MAP 5 — VOLCANIC CITADEL (8 crisp obsidian-and-magma props)
# ===========================================================================
def build_volcanic_props() -> None:
    b = "05_volcanic_citadel"
    # 1. horned_bastion_gate
    im, d = _new(156, 144)
    d.rectangle((22, 34, 134, 142), fill=(52, 34, 38, 255))
    d.polygon([(22, 50), (4, 12), (42, 34)], fill=(84, 58, 60, 255))
    d.polygon([(134, 50), (152, 12), (114, 34)], fill=(84, 58, 60, 255))
    d.pieslice((48, 64, 108, 152), 180, 360, fill=(236, 86, 26, 255))
    d.pieslice((58, 76, 98, 150), 180, 360, fill=(255, 206, 88, 255))
    for bx in range(54, 104, 12):
        d.rectangle((bx, 68, bx + 4, 142), fill=(26, 16, 18, 255))
    _save(b, "horned_bastion_gate", im)

    # 2. chained_iron_pylon
    im, d = _new(88, 134)
    d.polygon([(26, 132), (34, 18), (54, 18), (62, 132)], fill=(64, 46, 48, 255))
    d.polygon([(34, 18), (44, 4), (54, 18)], fill=(116, 88, 86, 255))
    for cy in range(36, 114, 16):
        d.ellipse((10, cy, 32, cy + 12), outline=(92, 74, 76, 255), width=4)
        d.ellipse((56, cy + 6, 78, cy + 18), outline=(92, 74, 76, 255), width=4)
    _save(b, "chained_iron_pylon", im)

    # 3. lava_brazier
    im, d = _new(80, 102)
    d.polygon([(22, 100), (30, 56), (50, 56), (58, 100)], fill=(58, 38, 40, 255))
    d.polygon([(12, 44), (68, 44), (56, 60), (24, 60)], fill=(88, 62, 62, 255))
    d.polygon([(20, 44), (40, 8), (60, 44)], fill=(238, 92, 28, 255))
    d.polygon([(28, 44), (40, 18), (52, 44)], fill=(255, 218, 98, 255))
    _save(b, "lava_brazier", im)

    # 4. obsidian_spire
    im, d = _new(86, 136)
    d.polygon([(14, 134), (42, 10), (72, 134)], fill=(46, 30, 34, 255))
    d.polygon([(42, 10), (72, 134), (48, 134)], fill=(74, 52, 56, 255))
    d.line([(42, 34), (36, 74), (46, 110)], fill=(255, 148, 44, 255), width=4)
    _save(b, "obsidian_spire", im)

    # 5. war_cage_post
    im, d = _new(88, 126)
    d.rectangle((22, 14, 30, 124), fill=(66, 44, 44, 255))
    d.rectangle((22, 14, 68, 22), fill=(82, 58, 56, 255))
    d.rectangle((50, 22, 54, 44), fill=(96, 76, 76, 255))
    d.rectangle((36, 44, 68, 86), outline=(108, 82, 80, 255), width=5)
    d.line([(46, 44), (46, 86)], fill=(108, 82, 80, 255), width=3)
    d.line([(58, 44), (58, 86)], fill=(108, 82, 80, 255), width=3)
    _save(b, "war_cage_post", im)

    # 6. magma_vent
    im, d = _new(104, 64)
    d.polygon([(10, 62), (28, 22), (76, 22), (94, 62)], fill=(66, 44, 44, 255))
    d.ellipse((28, 16, 76, 32), fill=(242, 98, 28, 255))
    d.ellipse((38, 19, 66, 29), fill=(255, 224, 104, 255))
    _save(b, "magma_vent", im)

    # 7. forged_anvil_shrine
    im, d = _new(96, 86)
    d.rectangle((24, 60, 72, 84), fill=(58, 40, 42, 255))
    d.polygon([(10, 38), (86, 38), (72, 62), (24, 62)], fill=(96, 78, 80, 255))
    d.rectangle((44, 10, 52, 42), fill=(255, 168, 56, 255))
    d.rectangle((34, 22, 62, 28), fill=(116, 92, 92, 255))
    _save(b, "forged_anvil_shrine", im)

    # 8. cracked_skull_banner
    im, d = _new(76, 114)
    d.rectangle((24, 12, 30, 112), fill=(76, 54, 54, 255))
    d.polygon([(30, 20), (66, 20), (62, 74), (48, 92), (30, 72)], fill=(142, 26, 24, 255))
    d.ellipse((38, 34, 58, 54), fill=(238, 220, 192, 255))
    d.rectangle((42, 42, 46, 46), fill=(24, 14, 16, 255))
    d.rectangle((50, 42, 54, 46), fill=(24, 14, 16, 255))
    _save(b, "cracked_skull_banner", im)


def main() -> None:
    build_meadow_props()
    build_canyon_props()
    build_arcane_props()
    build_volcanic_props()
    print("Generated 32 HD 2D side-view props for Maps 1, 2, 4, and 5!")


if __name__ == "__main__":
    main()
