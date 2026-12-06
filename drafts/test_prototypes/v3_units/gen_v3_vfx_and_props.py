"""v3 Custom Hi-Bit VFX & Defense Border Prop Generator:
  1. animation/test/v3/props/barricade_stakes.png        (112x96)  — Sharpened forward-angled wooden palisade stakes
  2. animation/test/v3/vfx/mushroom_explosion/sheet.png  (14f @ 192x176) — Atomic-style Hi-Bit Mushroom Cloud Explosion
  3. animation/test/v3/vfx/ice_spikes/sheet.png          (12f @ 192x112) — Erupting Jagged Glacial Ice Spikes (Slow+DoT)
  4. animation/test/v3/vfx/lightning_strike/sheet.png    (10f @ 128x256) — Sky-to-Ground Jagged Thunderbolt Strike
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
V3 = ROOT / "animation" / "test" / "v3"
OUTLINE = (11, 15, 23, 255)


def add_1px_outline(im: Image.Image, outline_col: tuple[int, int, int, int] = OUTLINE) -> Image.Image:
    """Apply crisp 4-connected 1px pixel-art outline with strict binary alpha."""
    w, h = im.size
    src = im.load()
    out = im.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] < 128:
                dst[x, y] = (0, 0, 0, 0)
            else:
                r, g, b, _ = src[x, y]
                dst[x, y] = (r, g, b, 255)
    src2 = out.load()
    final = out.copy()
    fd = final.load()
    for y in range(h):
        for x in range(w):
            if src2[x, y][3] == 0:
                if (
                    (x > 0 and src2[x - 1, y][3] == 255)
                    or (x + 1 < w and src2[x + 1, y][3] == 255)
                    or (y > 0 and src2[x, y - 1][3] == 255)
                    or (y + 1 < h and src2[x, y + 1][3] == 255)
                ):
                    fd[x, y] = outline_col
    return final


# ---------------------------------------------------------------------------
# 1. WOODEN PALISADE STAKES (Chông gỗ hướng về phía trước tại ranh An toàn <-> Thủ)
# ---------------------------------------------------------------------------
def build_barricade_stakes() -> None:
    """Crisp Hi-Bit cheval-de-frise / sharpened wooden defense stakes angled forward (+x)."""
    w, h = 112, 96
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    WOOD_D = (74, 46, 26, 255)
    WOOD_M = (128, 84, 44, 255)
    WOOD_L = (182, 132, 76, 255)
    TIP_HI = (232, 206, 154, 255)
    IRON_D = (48, 56, 68, 255)
    IRON_L = (146, 162, 180, 255)
    SNOW_M = (196, 244, 250, 255)
    SNOW_HI = (236, 254, 255, 255)

    # Back-row angled sharpened logs (3 staggered stakes across depth)
    def draw_stake(bx: int, by: int, tx: int, ty: int, thick: int) -> None:
        dx, dy = tx - bx, ty - by
        ln = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux
        tip_base_x, tip_base_y = tx - ux * 14, ty - uy * 14
        # Main dark timber shaft
        d.polygon([
            (bx - nx * thick, by - ny * thick),
            (tip_base_x - nx * thick * 0.85, tip_base_y - ny * thick * 0.85),
            (tx, ty),
            (tip_base_x + nx * thick * 0.85, tip_base_y + ny * thick * 0.85),
            (bx + nx * thick, by + ny * thick),
        ], fill=WOOD_D)
        # Upper lit timber ridge
        d.polygon([
            (bx - nx * thick * 0.9, by - ny * thick * 0.9),
            (tip_base_x - nx * thick * 0.8, tip_base_y - ny * thick * 0.8),
            (tx, ty),
            (tip_base_x, tip_base_y),
            (bx, by),
        ], fill=WOOD_M)
        # Sharpened pale whittled wood tip!
        d.polygon([
            (tip_base_x - nx * thick * 0.85, tip_base_y - ny * thick * 0.85),
            (tx, ty),
            (tip_base_x + nx * thick * 0.65, tip_base_y + ny * thick * 0.65),
        ], fill=WOOD_L)
        d.polygon([
            (tip_base_x - nx * thick * 0.75, tip_base_y - ny * thick * 0.75),
            (tx, ty),
            (tip_base_x + nx * 0.5, tip_base_y + ny * 0.5),
        ], fill=TIP_HI)

    # Vertical heavy support beam + iron lashings
    d.rectangle((22, 34, 34, 86), fill=WOOD_D)
    d.rectangle((24, 34, 30, 86), fill=WOOD_M)
    d.rectangle((40, 44, 50, 88), fill=WOOD_D)
    d.rectangle((42, 44, 46, 88), fill=WOOD_M)

    # 4 sharpened forward-pointing stakes at fierce defensive angles!
    draw_stake(18, 66, 86, 18, 5)
    draw_stake(16, 76, 98, 36, 6)
    draw_stake(24, 84, 102, 56, 6)
    draw_stake(14, 86, 88, 74, 5)

    # Heavy horizontal crossbar + iron bands tying the palisade together
    d.rectangle((14, 62, 58, 70), fill=WOOD_D)
    d.rectangle((16, 63, 56, 66), fill=WOOD_L)
    for ix in (22, 40, 52):
        d.rectangle((ix, 60, ix + 5, 72), fill=IRON_D)
        d.rectangle((ix + 1, 61, ix + 3, 66), fill=IRON_L)

    # Snowdrift piled cleanly around wooden base so it blends into Frost ground
    d.polygon([(8, 88), (18, 78), (38, 76), (62, 80), (74, 88)], fill=SNOW_M)
    d.polygon([(16, 84), (24, 78), (42, 78), (56, 83)], fill=SNOW_HI)

    out = add_1px_outline(im)
    props_dir = V3 / "props"
    props_dir.mkdir(parents=True, exist_ok=True)
    out.save(props_dir / "barricade_stakes.png")
    print(f"Generated wooden barricade stakes -> {props_dir / 'barricade_stakes.png'}")


# ---------------------------------------------------------------------------
# 2. MUSHROOM CLOUD EXPLOSION VFX (14f @ 192x176) — distinct from Mage pixelfx!
# ---------------------------------------------------------------------------
def build_mushroom_explosion() -> None:
    fw, fh, n = 192, 176, 14
    cx, gy = fw // 2, fh - 22

    SMOKE_D = (44, 38, 48, 255)
    SMOKE_M = (86, 76, 88, 255)
    SMOKE_L = (138, 128, 138, 255)
    FIRE_D = (188, 44, 22, 255)
    FIRE_M = (244, 118, 28, 255)
    FIRE_L = (255, 206, 74, 255)
    CORE_W = (255, 252, 224, 255)

    sheet = Image.new("RGBA", (fw * n, fh), (0, 0, 0, 0))
    rng = random.Random(909)
    sparks_seed = [(rng.uniform(-1, 1), rng.uniform(0.4, 1.0), rng.randint(18, 66)) for _ in range(14)]

    for i in range(n):
        t = i / (n - 1)
        fr = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)

        # Ground shockwave ring (frames 0..7)
        if i <= 7:
            rt = i / 7.0
            rx = int(18 + 70 * (rt ** 0.7))
            ry = int(7 + 16 * rt)
            col = CORE_W if i <= 1 else (FIRE_L if i <= 3 else (FIRE_M if i <= 5 else SMOKE_M))
            d.ellipse((cx - rx, gy - ry, cx + rx, gy + ry), fill=col)
            if i >= 2:
                irx, iry = max(4, rx - 10), max(3, ry - 5)
                d.ellipse((cx - irx, gy - iry, cx + irx, gy + iry), fill=(0, 0, 0, 0))

        # Rising Mushroom Stem & Billowing Cap!
        if i <= 12:
            rise = min(1.0, (i / 6.5) ** 0.8)
            fade = max(0.0, (i - 7) / 6.0)
            stem_h = int(16 + 96 * rise)
            stem_w = int((18 + 10 * math.sin(rise * math.pi)) * (1.0 - 0.55 * fade))
            cap_y = gy - stem_h
            cap_rx = int((22 + 54 * (rise ** 0.85)) * (1.0 + 0.14 * fade))
            cap_ry = int((16 + 34 * (rise ** 0.85)) * (1.0 - 0.18 * fade))

            # Dark smoke under-billows of mushroom cap
            if fade < 0.85:
                # Stem pillar
                if stem_w >= 4:
                    d.polygon([
                        (cx - stem_w - 8, gy + 2),
                        (cx - stem_w, cap_y + 8),
                        (cx + stem_w, cap_y + 8),
                        (cx + stem_w + 8, gy + 2),
                    ], fill=SMOKE_D if i >= 5 else FIRE_D)
                    if i <= 8:
                        sw2 = max(2, int(stem_w * 0.62))
                        d.polygon([
                            (cx - sw2, gy), (cx - sw2 + 2, cap_y + 10),
                            (cx + sw2 - 2, cap_y + 10), (cx + sw2, gy),
                        ], fill=FIRE_M if i <= 6 else SMOKE_M)
                    if i <= 5:
                        sw3 = max(2, int(stem_w * 0.34))
                        d.rectangle((cx - sw3, cap_y + 12, cx + sw3, gy - 2), fill=CORE_W if i <= 2 else FIRE_L)

                # Collar condensation ring halfway up stem!
                if 3 <= i <= 9:
                    rrx = int(stem_w + 18 + (i - 3) * 4)
                    rry = 7
                    ry_pos = gy - int(stem_h * 0.45)
                    d.ellipse((cx - rrx, ry_pos - rry, cx + rrx, ry_pos + rry), fill=SMOKE_L if i >= 6 else FIRE_L)

                # Multi-lobe billowing mushroom cap!
                lobes = [
                    (-cap_rx * 0.58, 6, cap_rx * 0.52, cap_ry * 0.72),
                    (cap_rx * 0.58, 6, cap_rx * 0.52, cap_ry * 0.72),
                    (0, -cap_ry * 0.25, cap_rx * 0.74, cap_ry * 0.88),
                    (-cap_rx * 0.30, -cap_ry * 0.12, cap_rx * 0.48, cap_ry * 0.70),
                    (cap_rx * 0.30, -cap_ry * 0.12, cap_rx * 0.48, cap_ry * 0.70),
                ]
                outer_c = FIRE_D if i <= 2 else (SMOKE_D if i >= 6 else FIRE_D)
                mid_c = FIRE_M if i <= 4 else (SMOKE_M if i >= 7 else FIRE_M)
                hi_c = CORE_W if i <= 2 else (FIRE_L if i <= 5 else SMOKE_L)
                for ox, oy, rx, ry in lobes:
                    d.ellipse((cx + ox - rx, cap_y + oy - ry, cx + ox + rx, cap_y + oy + ry), fill=outer_c)
                for ox, oy, rx, ry in lobes:
                    d.ellipse((cx + ox - rx * 0.82, cap_y + oy - ry * 0.82 - 2, cx + ox + rx * 0.82, cap_y + oy + ry * 0.72), fill=mid_c)
                if i <= 10:
                    d.ellipse((cx - cap_rx * 0.56, cap_y - cap_ry * 0.78, cx + cap_rx * 0.56, cap_y + cap_ry * 0.16), fill=hi_c)
                if i <= 4:
                    d.ellipse((cx - cap_rx * 0.34, cap_y - cap_ry * 0.45, cx + cap_rx * 0.34, cap_y + cap_ry * 0.15), fill=CORE_W)

            # Flying ember chunks
            if 1 <= i <= 9:
                for sx_dir, sy_f, dist in sparks_seed:
                    st = i / 9.0
                    px = int(cx + sx_dir * dist * st * 1.35)
                    py = int(gy - 22 - sy_f * 95 * st + 48 * st * st)
                    if 4 < px < fw - 4 and 4 < py < fh - 4:
                        d.rectangle((px - 2, py - 2, px + 1, py + 1), fill=FIRE_L if i <= 5 else SMOKE_M)

        fr_out = add_1px_outline(fr)
        sheet.paste(fr_out, (i * fw, 0))

    vdir = V3 / "vfx" / "mushroom_explosion"
    vdir.mkdir(parents=True, exist_ok=True)
    sheet.save(vdir / "sheet.png")
    (vdir / "fx.json").write_text(
        json.dumps({"id": "mushroom_explosion", "frames": n, "fps": 16, "frameSize": [fw, fh], "anchor": [cx, gy]}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated Mushroom Explosion VFX ({n}f @ {fw}x{fh}) -> {vdir}")


# ---------------------------------------------------------------------------
# 3. ICE SPIKES SLOW VFX (12f @ 192x112) — Jagged glacial spikes erupting from ground
# ---------------------------------------------------------------------------
def build_ice_spikes() -> None:
    fw, fh, n = 192, 112, 12
    cx, gy = fw // 2, fh - 16

    ICE_D = (42, 116, 178, 255)
    ICE_M = (104, 198, 242, 255)
    ICE_L = (196, 244, 255, 255)
    ICE_W = (244, 254, 255, 255)

    # 7 asymmetric jagged glacial crystals across the target AOE width!
    spikes = [
        (-66, 36, 11, -18),
        (-42, 56, 14, -10),
        (-16, 74, 16, -4),
        (6,   82, 17,  3),
        (30,  64, 15,  9),
        (52,  48, 13, 15),
        (70,  32, 10, 22),
    ]

    sheet = Image.new("RGBA", (fw * n, fh), (0, 0, 0, 0))
    for i in range(n):
        fr = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)

        # Rapid eruption (f00..f03) -> crystalline hold (f04..f08) -> shatter/recede (f09..f11)
        if i <= 3:
            grow = (i + 1) / 4.0
        elif i <= 8:
            grow = 1.0
        else:
            grow = max(0.0, 1.0 - (i - 8) / 3.5)

        if grow > 0.05:
            # Frost ground fracture plate
            rx = int(84 * min(1.0, grow * 1.25))
            d.ellipse((cx - rx, gy - 8, cx + rx, gy + 8), fill=ICE_D)
            d.ellipse((cx - int(rx * 0.8), gy - 5, cx + int(rx * 0.8), gy + 5), fill=ICE_M)

            for ox, sh, bw, tilt_deg in spikes:
                h_cur = int(sh * grow)
                if h_cur < 6:
                    continue
                bx = cx + ox
                tx = bx + int(math.sin(math.radians(tilt_deg)) * h_cur)
                ty = gy - int(math.cos(math.radians(tilt_deg)) * h_cur)
                # Shadowed right facet + bright sunlit left crystal facet
                d.polygon([(bx - bw, gy + 2), (tx, ty), (bx + bw, gy + 2)], fill=ICE_D)
                d.polygon([(bx - bw, gy + 2), (tx, ty), (bx + 2, gy + 2)], fill=ICE_M)
                d.polygon([(bx - bw + 2, gy + 1), (tx, ty), (bx - 2, gy + 1)], fill=ICE_L)
                d.polygon([(bx - bw // 2, gy - h_cur // 3), (tx, ty), (bx - 1, gy - h_cur // 2)], fill=ICE_W)

            # Floating frost sparkle shards on peak/shatter frames
            if i >= 2:
                for k, (ox, sh, _, _) in enumerate(spikes):
                    py = gy - int(sh * grow) - 6 - ((i * 5 + k * 7) % 14)
                    px = cx + ox + ((k * 13 - i * 4) % 11) - 5
                    if 4 < py < fh - 4:
                        d.rectangle((px, py, px + 2, py + 2), fill=ICE_W)

        sheet.paste(add_1px_outline(fr), (i * fw, 0))

    vdir = V3 / "vfx" / "ice_spikes"
    vdir.mkdir(parents=True, exist_ok=True)
    sheet.save(vdir / "sheet.png")
    (vdir / "fx.json").write_text(
        json.dumps({"id": "ice_spikes", "frames": n, "fps": 14, "frameSize": [fw, fh], "anchor": [cx, gy]}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated Ice Spikes VFX ({n}f @ {fw}x{fh}) -> {vdir}")


# ---------------------------------------------------------------------------
# 4. SKY-TO-GROUND LIGHTNING STRIKE VFX (10f @ 128x256)
# ---------------------------------------------------------------------------
def build_lightning_strike() -> None:
    fw, fh, n = 128, 256, 10
    cx, gy = fw // 2, fh - 24

    BOLT_OUT = (68, 168, 248, 255)
    BOLT_MID = (255, 232, 92, 255)
    BOLT_CORE = (255, 255, 244, 255)

    sheet = Image.new("RGBA", (fw * n, fh), (0, 0, 0, 0))
    for i in range(n):
        fr = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)
        rng = random.Random(500 + i * 17)

        # Build jagged sky-to-ground path
        pts = [(cx + rng.randint(-6, 6), 4)]
        y = 4
        while y < gy - 16:
            y = min(gy, y + rng.randint(20, 32))
            jitter = 18 if y < gy - 20 else 4
            pts.append((cx + rng.randint(-jitter, jitter), y))
        pts.append((cx, gy))

        # f00: sky pre-flash, f01..f04: blinding thick strike + branches, f05..f08: crackling fade, f09: ground sparks
        if i == 0:
            d.ellipse((cx - 18, 2, cx + 18, 22), fill=BOLT_OUT)
            d.ellipse((cx - 10, 4, cx + 10, 16), fill=BOLT_CORE)
        elif i <= 7:
            thick = 10 if i in (1, 2) else (7 if i <= 4 else 4)
            # Outer electric cyan glow
            for a, b in zip(pts, pts[1:]):
                d.line([a, b], fill=BOLT_OUT, width=thick + 4)
            # Secondary jagged side forks on peak frames
            if i <= 5:
                for p_idx in (2, 4, 6):
                    if p_idx < len(pts) - 1:
                        px, py = pts[p_idx]
                        side = -1 if p_idx % 2 == 0 else 1
                        b1 = (px + side * rng.randint(14, 26), py + rng.randint(16, 26))
                        b2 = (b1[0] + side * rng.randint(8, 16), b1[1] + rng.randint(12, 20))
                        d.line([pts[p_idx], b1, b2], fill=BOLT_OUT, width=4)
                        d.line([pts[p_idx], b1, b2], fill=BOLT_MID, width=2)
            # Bright golden-yellow mid bolt
            for a, b in zip(pts, pts[1:]):
                d.line([a, b], fill=BOLT_MID, width=thick)
            # Blinding white core
            if i <= 5:
                for a, b in zip(pts, pts[1:]):
                    d.line([a, b], fill=BOLT_CORE, width=max(2, thick - 4))
            # Ground impact discharge starburst
            gr = 34 if i in (1, 2) else (26 if i <= 4 else 16)
            d.ellipse((cx - gr, gy - gr // 3, cx + gr, gy + gr // 3), fill=BOLT_OUT)
            d.ellipse((cx - int(gr * 0.65), gy - gr // 4, cx + int(gr * 0.65), gy + gr // 4), fill=BOLT_MID)
            if i <= 4:
                d.ellipse((cx - int(gr * 0.35), gy - gr // 6, cx + int(gr * 0.35), gy + gr // 6), fill=BOLT_CORE)
        elif i <= 9:
            # Residual crackling sparks at impact site
            for _ in range(8 if i == 8 else 4):
                sx = cx + rng.randint(-28, 28)
                sy = gy + rng.randint(-24, 6)
                d.rectangle((sx, sy, sx + 3, sy + 3), fill=BOLT_MID if rng.random() < 0.6 else BOLT_OUT)

        sheet.paste(add_1px_outline(fr), (i * fw, 0))

    vdir = V3 / "vfx" / "lightning_strike"
    vdir.mkdir(parents=True, exist_ok=True)
    sheet.save(vdir / "sheet.png")
    (vdir / "fx.json").write_text(
        json.dumps({"id": "lightning_strike", "frames": n, "fps": 20, "frameSize": [fw, fh], "anchor": [cx, gy]}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated Lightning Strike VFX ({n}f @ {fw}x{fh}) -> {vdir}")


def main() -> None:
    build_barricade_stakes()
    build_mushroom_explosion()
    build_ice_spikes()
    build_lightning_strike()


if __name__ == "__main__":
    main()
