"""Dedicated HD Hi-Bit Asset Generator for Expansion Packs 3 & 4:
  - Pack 3: SYLVAN (Emerald Guard) -> assets/units/sylvan/ + assets/props/statues/statue_sylvan.png + assets/vfx/statue_shield/sheet_sylvan.png
  - Pack 4: INFERNO (Magma Legion) -> assets/units/inferno/ + assets/props/statues/statue_inferno.png + assets/vfx/statue_shield/sheet_inferno.png

Each pack is independently styled (distinct silhouette, headgear, weapons, shields, statues,
and shield VFX) while matching the exact unified cell & action contract of src/config/units.js.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ROOT / "scripts" / "units" / "order"))

from rig_math import (  # noqa: E402
    draw_capsule,
    draw_curved_torso,
    draw_flowing_ribbon,
    draw_heroic_cape,
    draw_pleated_robe,
    draw_stick_leg,
    pt_from_angle,
    scissor_leg_angles,
)

W, H = 640, 640
GY = 520.0
CX = 280.0


def _lp(origin: tuple[float, float], tilt: float, lx: float, ly: float) -> tuple[float, float]:
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)
    return (origin[0] + lx * ca - ly * sa, origin[1] + lx * sa + ly * ca)


def _pixelize_frame(
    raw: Image.Image,
    cell: tuple[int, int],
    anchor: tuple[int, int],
    scale: float,
    outline_col: tuple[int, int, int, int] = (8, 13, 16, 255),
) -> Image.Image:
    """Downscale high-res flat-cel frame into crisp 1px-outlined Hi-Bit sprite aligned to anchor."""
    cw, ch = cell
    ax, ay = anchor
    sw = max(4, round(raw.width * scale))
    sh = max(4, round(raw.height * scale))
    small = raw.resize((sw, sh), Image.Resampling.BOX)

    # Hard alpha threshold for crisp pixel silhouette
    px = small.load()
    for y in range(sh):
        for x in range(sw):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 110 else (0, 0, 0, 0)

    # Place aligned so (CX, GY) in raw maps cleanly to (ax, ay) in cell
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox = round(ax - CX * scale)
    oy = round(ay - GY * scale)
    out.alpha_composite(small, (ox, oy))

    # Crisp 4-connected 1px Hi-Bit dark outline
    opx = out.load()
    outline_pts: list[tuple[int, int]] = []
    for y in range(ch):
        for x in range(cw):
            if opx[x, y][3] == 0:
                if (
                    (x > 0 and opx[x - 1, y][3] > 0)
                    or (x + 1 < cw and opx[x + 1, y][3] > 0)
                    or (y > 0 and opx[x, y - 1][3] > 0)
                    or (y + 1 < ch and opx[x, y + 1][3] > 0)
                ):
                    outline_pts.append((x, y))
    for x, y in outline_pts:
        opx[x, y] = outline_col
    return out


def _export_unit(
    pack_id: str,
    unit: str,
    cell: tuple[int, int],
    anchor: tuple[int, int],
    scale: float,
    actions: list[tuple[str, int, int, bool, list[Image.Image]]],
    items: dict[str, Image.Image] | None = None,
) -> None:
    out_root = ASSETS / "units" / pack_id / unit
    out_root.mkdir(parents=True, exist_ok=True)
    cw, ch = cell
    manifest_actions = []

    for name, n_frames, fps, loop, raw_frames in actions:
        act_dir = out_root / name
        act_dir.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGBA", (cw * len(raw_frames), ch), (0, 0, 0, 0))
        for i, rf in enumerate(raw_frames):
            spr = _pixelize_frame(rf, cell, anchor, scale)
            sheet.paste(spr, (i * cw, 0))
        sheet.save(act_dir / f"{name}_sheet_1x.png")
        manifest_actions.append({
            "action": name,
            "frames": len(raw_frames),
            "fps": fps,
            "loop": loop,
            "frameSize": [cw, ch],
            "anchor": [anchor[0], anchor[1]],
            "sheet": f"{name}/{name}_sheet_1x.png",
        })

    saved_items: dict[str, str] = {}
    if items:
        idir = out_root / "items"
        idir.mkdir(parents=True, exist_ok=True)
        for k, im in items.items():
            im.save(idir / f"{k}.png")
            saved_items[k] = f"items/{k}.png"

    manifest = {
        "pack": pack_id,
        "unit": unit,
        "version": "v4_hibit",
        "canvas": [cw, ch],
        "items": saved_items,
        "actions": manifest_actions,
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ===========================================================================
# SHARED POSE CURVES + FACTION-SPECIFIC RENDERERS (SYLVAN vs INFERNO)
# ===========================================================================
PACK_THEMES = {
    "sylvan": {
        "body": (22, 46, 32, 255),
        "body_b": (14, 30, 22, 255),
        "rim": (72, 146, 94, 255),
        "cloth_d": (24, 78, 46, 255),
        "cloth_m": (52, 152, 82, 255),
        "cloth_l": (122, 226, 138, 255),
        "metal_d": (78, 56, 36, 255),
        "metal_m": (132, 98, 58, 255),
        "metal_l": (196, 162, 102, 255),
        "glow_d": (46, 184, 118, 255),
        "glow_l": (176, 255, 206, 255),
        "eye": (176, 255, 206, 255),
        "style": "sylvan",
    },
    "inferno": {
        "body": (40, 18, 16, 255),
        "body_b": (24, 10, 10, 255),
        "rim": (136, 54, 32, 255),
        "cloth_d": (92, 20, 18, 255),
        "cloth_m": (182, 46, 24, 255),
        "cloth_l": (250, 128, 42, 255),
        "metal_d": (42, 34, 36, 255),
        "metal_m": (84, 68, 70, 255),
        "metal_l": (152, 128, 126, 255),
        "glow_d": (236, 86, 24, 255),
        "glow_l": (255, 222, 108, 255),
        "eye": (255, 198, 66, 255),
        "style": "inferno",
    },
}


def _draw_headgear(d: ImageDraw.ImageDraw, hd, ht: float, t: dict, role: str) -> None:
    st = t["style"]
    if st == "sylvan":
        if role == "miner":
            # Moss-woven woodland hood + glowing emerald crystal lantern
            d.polygon([_lp(hd, ht, -30, 8), _lp(hd, ht, -24, -26), _lp(hd, ht, 4, -34), _lp(hd, ht, 26, -16), _lp(hd, ht, 26, 4)], fill=t["cloth_m"])
            d.polygon([_lp(hd, ht, -24, -26), _lp(hd, ht, -40, -14), _lp(hd, ht, -26, 6)], fill=t["cloth_d"])
            d.polygon([_lp(hd, ht, 16, -22), _lp(hd, ht, 28, -14), _lp(hd, ht, 18, -6), _lp(hd, ht, 12, -14)], fill=t["glow_l"])
        elif role == "sword":
            # Ranger leaf-crest circlet + twin emerald leaves
            d.polygon([_lp(hd, ht, -26, -8), _lp(hd, ht, 26, -8), _lp(hd, ht, 26, 2), _lp(hd, ht, -26, 2)], fill=t["cloth_m"])
            d.polygon([_lp(hd, ht, -16, -10), _lp(hd, ht, -44, -34), _lp(hd, ht, -4, -18)], fill=t["cloth_l"])
            d.polygon([_lp(hd, ht, -2, -14), _lp(hd, ht, -26, -42), _lp(hd, ht, 10, -16)], fill=t["glow_d"])
            d.rectangle((_lp(hd, ht, 12, -4)[0] - 3, _lp(hd, ht, 12, -4)[1] - 3, _lp(hd, ht, 12, -4)[0] + 5, _lp(hd, ht, 12, -4)[1] + 2), fill=t["eye"])
        elif role == "archer":
            # Pointed forest ranger hood + emerald feather
            d.polygon([_lp(hd, ht, -36, 4), _lp(hd, ht, -44, -12), _lp(hd, ht, -14, -34), _lp(hd, ht, 24, -22), _lp(hd, ht, 26, 0), _lp(hd, ht, -24, 12)], fill=t["cloth_d"])
            d.polygon([_lp(hd, ht, -18, -28), _lp(hd, ht, -46, -48), _lp(hd, ht, -8, -22)], fill=t["glow_l"])
        elif role == "sparta":
            # Antler-crowned oak-and-bronze guardian helm
            d.polygon([_lp(hd, ht, -28, 6), _lp(hd, ht, -24, -26), _lp(hd, ht, 6, -32), _lp(hd, ht, 28, -14), _lp(hd, ht, 26, 10)], fill=t["metal_m"])
            d.polygon([_lp(hd, ht, -10, -28), _lp(hd, ht, -26, -64), _lp(hd, ht, -16, -46), _lp(hd, ht, -2, -62), _lp(hd, ht, -2, -28)], fill=t["metal_l"])
            d.polygon([_lp(hd, ht, 8, -28), _lp(hd, ht, 20, -58), _lp(hd, ht, 26, -42), _lp(hd, ht, 16, -26)], fill=t["metal_l"])
            d.polygon([_lp(hd, ht, 10, -8), _lp(hd, ht, 22, -8), _lp(hd, ht, 22, -2), _lp(hd, ht, 10, -2)], fill=t["eye"])
        elif role == "mage":
            # Floating druid hood + leaf halo crown
            d.polygon([_lp(hd, ht, -34, 12), _lp(hd, ht, -44, -16), _lp(hd, ht, -8, -42), _lp(hd, ht, 28, -18), _lp(hd, ht, 28, 8)], fill=t["cloth_d"])
            d.polygon([_lp(hd, ht, -8, -42), _lp(hd, ht, 4, -56), _lp(hd, ht, 16, -38)], fill=t["glow_l"])
            d.ellipse((_lp(hd, ht, 14, -4)[0] - 4, _lp(hd, ht, 14, -4)[1] - 4, _lp(hd, ht, 14, -4)[0] + 4, _lp(hd, ht, 14, -4)[1] + 4), fill=t["eye"])
        elif role == "giant":
            # Mossy treant-golem crown + glowing emerald core brow
            d.polygon([_lp(hd, ht, -44, -8), _lp(hd, ht, -34, -46), _lp(hd, ht, 0, -58), _lp(hd, ht, 34, -44), _lp(hd, ht, 44, -8)], fill=t["cloth_m"])
            d.polygon([_lp(hd, ht, -22, -46), _lp(hd, ht, -42, -88), _lp(hd, ht, -8, -52)], fill=t["metal_m"])
            d.polygon([_lp(hd, ht, 12, -46), _lp(hd, ht, 34, -86), _lp(hd, ht, 26, -42)], fill=t["metal_m"])
            d.polygon([_lp(hd, ht, 12, -22), _lp(hd, ht, 28, -12), _lp(hd, ht, 12, -2), _lp(hd, ht, 4, -12)], fill=t["glow_l"])
    else:
        # INFERNO MAGMA LEGION headgear
        if role == "miner":
            # Forged-iron furnace helm + glowing orange visor slit
            d.polygon([_lp(hd, ht, -28, 2), _lp(hd, ht, -22, -28), _lp(hd, ht, 4, -34), _lp(hd, ht, 28, -18), _lp(hd, ht, 28, 4)], fill=t["metal_m"])
            d.polygon([_lp(hd, ht, 6, -14), _lp(hd, ht, 26, -12), _lp(hd, ht, 26, -4), _lp(hd, ht, 6, -6)], fill=t["glow_l"])
        elif role == "sword":
            # Jagged cinder-crowned helm + glowing flame visor
            d.polygon([_lp(hd, ht, -28, 4), _lp(hd, ht, -24, -28), _lp(hd, ht, 6, -34), _lp(hd, ht, 28, -16), _lp(hd, ht, 26, 6)], fill=t["metal_d"])
            d.polygon([_lp(hd, ht, -14, -28), _lp(hd, ht, -24, -52), _lp(hd, ht, -4, -30), _lp(hd, ht, 6, -54), _lp(hd, ht, 16, -26)], fill=t["glow_d"])
            d.polygon([_lp(hd, ht, 8, -12), _lp(hd, ht, 24, -10), _lp(hd, ht, 24, -3), _lp(hd, ht, 8, -5)], fill=t["eye"])
        elif role == "archer":
            # Scorched ember hood + blazing brow band
            d.polygon([_lp(hd, ht, -34, 6), _lp(hd, ht, -40, -14), _lp(hd, ht, -10, -34), _lp(hd, ht, 26, -18), _lp(hd, ht, 24, 6)], fill=t["cloth_d"])
            d.polygon([_lp(hd, ht, -26, -12), _lp(hd, ht, 26, -12), _lp(hd, ht, 26, -4), _lp(hd, ht, -26, -4)], fill=t["glow_d"])
            d.ellipse((_lp(hd, ht, 14, -2)[0] - 4, _lp(hd, ht, 14, -2)[1] - 4, _lp(hd, ht, 14, -2)[0] + 4, _lp(hd, ht, 14, -2)[1] + 4), fill=t["eye"])
        elif role == "sparta":
            # Heavy iron furnace greathelm with blazing flame plume
            d.polygon([_lp(hd, ht, -28, 12), _lp(hd, ht, -26, -28), _lp(hd, ht, 8, -34), _lp(hd, ht, 28, -18), _lp(hd, ht, 26, 12)], fill=t["metal_m"])
            d.polygon([_lp(hd, ht, -22, -30), _lp(hd, ht, -42, -56), _lp(hd, ht, -10, -48), _lp(hd, ht, 4, -64), _lp(hd, ht, 16, -34)], fill=t["glow_d"])
            d.polygon([_lp(hd, ht, -8, -42), _lp(hd, ht, 2, -56), _lp(hd, ht, 10, -38)], fill=t["glow_l"])
            d.polygon([_lp(hd, ht, 10, -10), _lp(hd, ht, 26, -8), _lp(hd, ht, 26, -1), _lp(hd, ht, 10, -3)], fill=t["eye"])
        elif role == "mage":
            # Ash-cowl pyromancer hood + solar ember halo
            d.polygon([_lp(hd, ht, -34, 14), _lp(hd, ht, -42, -16), _lp(hd, ht, -6, -44), _lp(hd, ht, 28, -18), _lp(hd, ht, 26, 10)], fill=t["metal_d"])
            d.polygon([_lp(hd, ht, -10, -40), _lp(hd, ht, 4, -64), _lp(hd, ht, 16, -38)], fill=t["glow_l"])
            d.ellipse((_lp(hd, ht, 14, -4)[0] - 5, _lp(hd, ht, 14, -4)[1] - 5, _lp(hd, ht, 14, -4)[0] + 5, _lp(hd, ht, 14, -4)[1] + 5), fill=t["eye"])
        elif role == "giant":
            # Obsidian-armored magma titan horned iron crown + molten fissures
            d.polygon([_lp(hd, ht, -44, -4), _lp(hd, ht, -36, -44), _lp(hd, ht, 0, -54), _lp(hd, ht, 36, -42), _lp(hd, ht, 44, -4)], fill=t["metal_d"])
            d.polygon([_lp(hd, ht, -30, -38), _lp(hd, ht, -58, -84), _lp(hd, ht, -14, -46)], fill=t["metal_l"])
            d.polygon([_lp(hd, ht, 20, -38), _lp(hd, ht, 52, -82), _lp(hd, ht, 34, -36)], fill=t["metal_l"])
            d.polygon([_lp(hd, ht, -10, -46), _lp(hd, ht, 0, -72), _lp(hd, ht, 12, -46)], fill=t["glow_l"])
            d.polygon([_lp(hd, ht, 8, -18), _lp(hd, ht, 32, -14), _lp(hd, ht, 30, -4), _lp(hd, ht, 8, -8)], fill=t["eye"])


# ---------- 1. MINER ----------
def _render_miner(t: dict, hip, tor, ht, nl, fl, na, fa, pk):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 74, hip[1] - math.cos(tr) * 74)
    hd = (sh[0] + math.sin(tr) * 26, sh[1] - math.cos(tr) * 26)
    sx, sy = (hip[0] + sh[0]) * 0.5 - math.cos(tr) * 26, (hip[1] + sh[1]) * 0.5 - math.sin(tr) * 26
    d.ellipse((sx - 23, sy - 20, sx + 23, sy + 24), fill=t["cloth_d"])
    d.ellipse((sx - 16, sy - 14, sx + 16, sy + 16), fill=t["metal_m"])
    d.polygon([(sx - 9, sy - 14), (sx, sy - 27), (sx + 11, sy - 14)], fill=t["glow_l"])

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 58, 56, GY, t["body_b"], None, clamp_ground=True)
    fel = pt_from_angle(sh, 35, fa[0]); fha = pt_from_angle(fel, 33, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 7.8, 6.6, t["body_b"]); draw_capsule(d, fel, fha, 6.6, 6.0, t["body_b"])
    draw_curved_torso(d, hip, sh, tor, t["body"], t["rim"], r_base=10.2, r_chest_add=3.6)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.2, 7.2, t["body"])
    d.ellipse((hd[0] - 25, hd[1] - 25, hd[0] + 25, hd[1] + 25), fill=t["body"])
    _draw_headgear(d, hd, ht, t, "miner")

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 58, 56, GY, t["body"], t["rim"], clamp_ground=True)
    nel = pt_from_angle(sh, 35, na[0]); nha = pt_from_angle(nel, 33, na[0] + na[1])
    pr = math.radians(pk); ca, sa = math.cos(pr), math.sin(pr); nx, ny = -sa, ca
    def pp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa + ly * ny)
    d.polygon([pp(-26, -4.5), pp(84, -4.5), pp(84, 4.5), pp(-26, 4.5)], fill=t["metal_d"])
    d.polygon([pp(68, -40), pp(90, -10), pp(96, 0), pp(90, 10), pp(66, 42), pp(75, 14), pp(75, -14)], fill=t["metal_l"])
    d.polygon([pp(72, -32), pp(96, 0), pp(80, 0)], fill=t["glow_l"])
    draw_capsule(d, sh, nel, 8.2, 7.0, t["body"]); draw_capsule(d, nel, nha, 7.0, 6.4, t["body"])
    return img


# ---------- 2. SWORD ----------
def _render_sword(t: dict, hip, tor, ht, nl, fl, na, fa, sw_deg, phase, wind=0.6, smear=0.0):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 78, hip[1] - math.cos(tr) * 78)
    hd = (sh[0] + math.sin(tr) * 28, sh[1] - math.cos(tr) * 28)

    draw_flowing_ribbon(d, (hip[0] - 8, hip[1] + 5), phase, length=46 + 48 * wind, width=10, wind=wind, drop=40, col_dark=t["cloth_d"], col_mid=t["cloth_m"], col_light=t["cloth_l"], ground_y=GY, phase_shift=0.4, swallowtail=True)
    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 62, 60, GY, t["body_b"], None, clamp_ground=True, greave=(t["metal_d"], t["metal_m"]))
    fel = pt_from_angle(sh, 37, fa[0]); fha = pt_from_angle(fel, 35, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 8.2, 6.8, t["body_b"]); draw_capsule(d, fel, fha, 6.8, 6.2, t["body_b"])
    draw_flowing_ribbon(d, (hd[0] - 20, hd[1] - 2), phase, length=44 + 40 * wind, width=6.5, wind=wind, drop=28, col_dark=t["cloth_d"], col_mid=t["cloth_m"], col_light=t["glow_l"], ground_y=GY, phase_shift=1.0)

    draw_curved_torso(d, hip, sh, tor, t["body"], t["rim"], r_base=11.0, r_chest_add=4.0)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 10, hd[1] + math.cos(tr) * 10), 8.6, 7.6, t["body"])
    d.ellipse((hd[0] - 26, hd[1] - 26, hd[0] + 26, hd[1] + 26), fill=t["body"])
    _draw_headgear(d, hd, ht, t, "sword")

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 62, 60, GY, t["body"], t["rim"], clamp_ground=True, greave=(t["metal_d"], t["metal_m"]))
    nel = pt_from_angle(sh, 37, na[0]); nha = pt_from_angle(nel, 35, na[0] + na[1])
    sr = math.radians(sw_deg); ca, sa = math.cos(sr), math.sin(sr); nx, ny = -sa, ca
    def sp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa + ly * ny)
    if smear > 0.1:
        d.polygon([sp(18, -28), sp(132, -34 * smear), sp(148, 0), sp(114, 24 * smear), sp(18, 12)], fill=t["glow_d"])
    # Distinct faction blade: Sylvan curved emerald leaf-blade vs Inferno jagged molten falchion
    d.polygon([sp(-20, -4), sp(14, -4), sp(14, 4), sp(-20, 4)], fill=t["metal_d"])
    d.polygon([sp(10, -18), sp(18, -18), sp(18, 18), sp(10, 18)], fill=t["metal_l"])
    if t["style"] == "sylvan":
        d.polygon([sp(18, -9), sp(82, -16), sp(134, -2), sp(86, 12), sp(18, 9)], fill=t["cloth_l"])
        d.polygon([sp(22, -6), sp(82, -13), sp(134, -2), sp(82, -2)], fill=t["glow_l"])
    else:
        d.polygon([sp(18, -9), sp(58, -14), sp(68, -6), sp(98, -17), sp(138, -2), sp(102, 13), sp(18, 9)], fill=t["metal_m"])
        d.polygon([sp(24, -7), sp(96, -15), sp(138, -2), sp(96, 1)], fill=t["glow_l"])
    draw_capsule(d, sh, nel, 8.6, 7.2, t["body"]); draw_capsule(d, nel, nha, 7.2, 6.6, t["body"])
    return img


# ---------- 3. ARCHER ----------
def _render_archer(t: dict, hip, tor, ht, nl, fl, na, fa, draw_pull, phase, wind=0.5):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 74, hip[1] - math.cos(tr) * 74)
    hd = (sh[0] + math.sin(tr) * 26, sh[1] - math.cos(tr) * 26)
    draw_heroic_cape(d, sh, hip, phase, wind=wind, col_dark=t["cloth_d"], col_mid=t["cloth_m"], col_light=t["cloth_l"], ground_y=GY, length_base=58, length_wind=48)

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 60, 58, GY, t["body_b"], None, clamp_ground=True)
    fel = pt_from_angle(sh, 36, fa[0]); fha = pt_from_angle(fel, 34, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 7.8, 6.5, t["body_b"]); draw_capsule(d, fel, fha, 6.5, 5.8, t["body_b"])
    draw_curved_torso(d, hip, sh, tor, t["body"], t["rim"], r_base=10.2, r_chest_add=3.4)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.0, 7.2, t["body"])
    d.ellipse((hd[0] - 25, hd[1] - 25, hd[0] + 25, hd[1] + 25), fill=t["body"])
    _draw_headgear(d, hd, ht, t, "archer")

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 60, 58, GY, t["body"], t["rim"], clamp_ground=True)
    nel = pt_from_angle(sh, 36, na[0]); nha = pt_from_angle(nel, 34, na[0] + na[1])
    # Bow anchored at front hand
    bx, by = fha[0] + 8, fha[1]
    bend = 10 + 14 * draw_pull
    top_tip = (bx - bend * 0.7, by - 56)
    bot_tip = (bx - bend * 0.7, by + 56)
    pull_pt = (bx - 16 - 34 * draw_pull, by)
    d.line([top_tip, pull_pt, bot_tip], fill=(230, 236, 240, 255), width=3)
    d.line([top_tip, (bx + 14, by - 26), (bx + 18, by), (bx + 14, by + 26), bot_tip], fill=t["metal_m"], width=9)
    d.line([top_tip, (bx + 16, by - 24), (bx + 20, by), (bx + 16, by + 24), bot_tip], fill=t["glow_l"], width=3)
    if draw_pull > 0.08:
        d.line([pull_pt, (bx + 44, by)], fill=t["metal_l"], width=4)
        d.polygon([(bx + 44, by - 7), (bx + 60, by), (bx + 44, by + 7)], fill=t["glow_l"])
    draw_capsule(d, sh, nel, 8.2, 6.8, t["body"]); draw_capsule(d, nel, nha, 6.8, 6.2, t["body"])
    return img


# ---------- 4. SPARTA (SPEAR + SHIELD) ----------
def _render_sparta(t: dict, hip, tor, ht, nl, fl, na, fa, wp_deg, shield_raise, phase, mode="spear", wind=0.6):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 80, hip[1] - math.cos(tr) * 80)
    hd = (sh[0] + math.sin(tr) * 28, sh[1] - math.cos(tr) * 28)
    draw_heroic_cape(d, sh, hip, phase, wind=wind, col_dark=t["cloth_d"], col_mid=t["cloth_m"], col_light=t["cloth_l"], ground_y=GY)

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 64, 62, GY, t["body_b"], None, clamp_ground=True, greave=(t["metal_d"], t["metal_m"]))
    fel = pt_from_angle(sh, 38, fa[0]); fha = pt_from_angle(fel, 36, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 8.4, 7.0, t["body_b"]); draw_capsule(d, fel, fha, 7.0, 6.4, t["body_b"])
    draw_curved_torso(d, hip, sh, tor, t["body"], t["rim"], r_base=11.5, r_chest_add=4.2)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 10, hd[1] + math.cos(tr) * 10), 8.8, 7.8, t["body"])
    d.ellipse((hd[0] - 26.5, hd[1] - 26.5, hd[0] + 26.5, hd[1] + 26.5), fill=t["body"])
    _draw_headgear(d, hd, ht, t, "sparta")

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 64, 62, GY, t["body"], t["rim"], clamp_ground=True, greave=(t["metal_d"], t["metal_m"]))
    nel = pt_from_angle(sh, 38, na[0]); nha = pt_from_angle(nel, 36, na[0] + na[1])
    wr = math.radians(wp_deg); ca, sa = math.cos(wr), math.sin(wr); nx, ny = -sa, ca
    def wp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa + ly * ny)
    if mode == "spear":
        d.polygon([wp(-74, -4), wp(122, -4), wp(122, 4), wp(-74, 4)], fill=t["metal_d"])
        d.polygon([wp(114, -14), wp(164, 0), wp(114, 14), wp(124, 0)], fill=t["glow_l"])
    else:
        d.polygon([wp(-18, -4), wp(12, -4), wp(12, 4), wp(-18, 4)], fill=t["metal_d"])
        d.polygon([wp(12, -10), wp(96, -12), wp(116, 0), wp(94, 10), wp(12, 9)], fill=t["metal_l"])
        d.polygon([wp(20, -6), wp(92, -8), wp(116, 0), wp(90, 0)], fill=t["glow_l"])

    # Faction Shield on foreground arm (Sylvan kite wooden shield vs Inferno tower iron shield)
    sx, sy = fha[0] + 18, fha[1] - 10 * shield_raise
    if t["style"] == "sylvan":
        d.polygon([(sx - 20, sy - 44), (sx + 20, sy - 40), (sx + 24, sy + 6), (sx + 4, sy + 52), (sx - 18, sy + 14)], fill=t["metal_m"], outline=t["metal_d"])
        d.polygon([(sx - 12, sy - 34), (sx + 12, sy - 30), (sx + 14, sy + 4), (sx + 2, sy + 36), (sx - 10, sy + 10)], fill=t["cloth_m"])
        d.polygon([(sx, sy - 22), (sx + 8, sy), (sx, sy + 20), (sx - 8, sy)], fill=t["glow_l"])
    else:
        d.polygon([(sx - 22, sy - 48), (sx + 22, sy - 48), (sx + 24, sy + 46), (sx - 20, sy + 46)], fill=t["metal_d"])
        d.polygon([(sx - 16, sy - 40), (sx + 16, sy - 40), (sx + 18, sy + 38), (sx - 14, sy + 38)], fill=t["metal_m"])
        d.line([(sx - 10, sy - 24), (sx + 6, sy - 4), (sx - 6, sy + 16), (sx + 10, sy + 32)], fill=t["glow_l"], width=6)
    draw_capsule(d, sh, nel, 8.6, 7.2, t["body"]); draw_capsule(d, nel, nha, 7.2, 6.6, t["body"])
    return img


# ---------- 5. MAGE ----------
def _render_mage(t: dict, hip, tor, ht, na, fa, staff_deg, phase, charge=0.4):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 76, hip[1] - math.cos(tr) * 76)
    hd = (sh[0] + math.sin(tr) * 28, sh[1] - math.cos(tr) * 28)

    draw_pleated_robe(d, hip, sh, phase, float_amt=charge, col_dark=t["cloth_d"], col_mid=t["cloth_m"], col_light=t["cloth_l"], col_trim=t["glow_l"], ground_y=GY)
    fel = pt_from_angle(sh, 36, fa[0]); fha = pt_from_angle(fel, 34, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 8.0, 6.8, t["body_b"]); draw_capsule(d, fel, fha, 6.8, 6.0, t["body_b"])
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.2, 7.2, t["body"])
    d.ellipse((hd[0] - 25, hd[1] - 25, hd[0] + 25, hd[1] + 25), fill=t["body"])
    _draw_headgear(d, hd, ht, t, "mage")

    nel = pt_from_angle(sh, 36, na[0]); nha = pt_from_angle(nel, 34, na[0] + na[1])
    sr = math.radians(staff_deg); ca, sa = math.cos(sr), math.sin(sr); nx, ny = -sa, ca
    def stp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa + ly * ny)
    d.polygon([stp(-56, -4.5), stp(106, -4.5), stp(106, 4.5), stp(-56, 4.5)], fill=t["metal_m"])
    tip = stp(116, 0)
    orb_r = 14 + 10 * charge
    d.ellipse((tip[0] - orb_r - 5, tip[1] - orb_r - 5, tip[0] + orb_r + 5, tip[1] + orb_r + 5), fill=t["glow_d"])
    d.ellipse((tip[0] - orb_r, tip[1] - orb_r, tip[0] + orb_r, tip[1] + orb_r), fill=t["glow_l"])
    draw_capsule(d, sh, nel, 8.2, 7.0, t["body"]); draw_capsule(d, nel, nha, 7.0, 6.2, t["body"])
    return img


# ---------- 6. GIANT (288x240) ----------
def _render_giant(t: dict, hip, tor, ht, nl, fl, na, fa, club_deg):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 124, hip[1] - math.cos(tr) * 124)
    hd = (sh[0] + math.sin(tr) * 44, sh[1] - math.cos(tr) * 44)

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 92, 88, GY, t["body_b"], None, clamp_ground=True, r_thigh=17, r_shin=15)
    fel = pt_from_angle(sh, 64, fa[0]); fha = pt_from_angle(fel, 58, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 16, 14, t["body_b"]); draw_capsule(d, fel, fha, 14, 13, t["body_b"])
    draw_curved_torso(d, hip, sh, tor, t["body"], t["rim"], r_base=24, r_chest_add=14)
    # Armored shoulder pauldron
    d.ellipse((sh[0] - 32, sh[1] - 28, sh[0] + 32, sh[1] + 24), fill=t["metal_m"])
    d.ellipse((sh[0] - 18, sh[1] - 16, sh[0] + 18, sh[1] + 12), fill=t["glow_d"])
    d.ellipse((hd[0] - 40, hd[1] - 40, hd[0] + 40, hd[1] + 40), fill=t["body"])
    _draw_headgear(d, hd, ht, t, "giant")

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 92, 88, GY, t["body"], t["rim"], clamp_ground=True, r_thigh=18, r_shin=16)
    nel = pt_from_angle(sh, 64, na[0]); nha = pt_from_angle(nel, 58, na[0] + na[1])
    cr = math.radians(club_deg); ca, sa = math.cos(cr), math.sin(cr); nx, ny = -sa, ca
    def cp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa + ly * ny)
    if t["style"] == "sylvan":
        # Uprooted stone-bound ancient oak warclub
        d.polygon([cp(-24, -10), cp(92, -14), cp(168, -32), cp(184, 0), cp(168, 32), cp(92, 14), cp(-24, 10)], fill=t["metal_d"])
        d.polygon([cp(104, -22), cp(164, -28), cp(176, 0), cp(164, 28), cp(104, 22)], fill=t["cloth_m"])
        d.polygon([cp(128, -14), cp(156, 0), cp(128, 14)], fill=t["glow_l"])
    else:
        # Colossal molten-iron warhammer
        d.polygon([cp(-26, -8), cp(132, -8), cp(132, 8), cp(-26, 8)], fill=t["metal_d"])
        d.polygon([cp(112, -44), cp(172, -40), cp(178, 0), cp(172, 40), cp(112, 44)], fill=t["metal_m"])
        d.polygon([cp(124, -30), cp(164, -26), cp(168, 0), cp(164, 26), cp(124, 30)], fill=t["glow_d"])
        d.polygon([cp(136, -16), cp(158, 0), cp(136, 16)], fill=t["glow_l"])
    draw_capsule(d, sh, nel, 17, 15, t["body"]); draw_capsule(d, nel, nha, 15, 14, t["body"])
    return img


# ===========================================================================
# STATUES (144x156) + ITEMS (ARROW 48x14, SPEAR 96x20) + SHIELD VFX (1408x84)
# ===========================================================================
def build_statue(pack_id: str, t: dict) -> None:
    out_path = ASSETS / "props" / "statues" / f"statue_{pack_id}.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (144, 156), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if pack_id == "sylvan":
        # Ancient Oak & Emerald Crystal Monument
        d.polygon([(22, 150), (36, 126), (108, 126), (122, 150)], fill=(72, 54, 38, 255), outline=(8, 13, 16, 255))
        d.polygon([(38, 128), (48, 42), (72, 16), (96, 42), (106, 128)], fill=(96, 72, 48, 255), outline=(8, 13, 16, 255))
        # Mossy canopy arches
        d.ellipse((32, 22, 112, 68), fill=(36, 118, 62, 255), outline=(8, 13, 16, 255))
        d.ellipse((46, 10, 98, 48), fill=(68, 178, 96, 255), outline=(8, 13, 16, 255))
        # Glowing emerald guardian crystal core
        d.polygon([(72, 34), (92, 74), (72, 116), (52, 74)], fill=(46, 192, 122, 255), outline=(8, 13, 16, 255))
        d.polygon([(72, 44), (84, 74), (72, 104), (62, 74)], fill=(182, 255, 214, 255))
    else:
        # Volcanic Basalt Flame Altar Statue
        d.polygon([(18, 150), (34, 124), (110, 124), (126, 150)], fill=(46, 36, 38, 255), outline=(8, 13, 16, 255))
        d.polygon([(36, 126), (44, 44), (58, 26), (86, 26), (100, 44), (108, 126)], fill=(66, 52, 54, 255), outline=(8, 13, 16, 255))
        # Twin obsidian horns
        d.polygon([(44, 48), (22, 12), (56, 34)], fill=(96, 78, 78, 255), outline=(8, 13, 16, 255))
        d.polygon([(100, 48), (122, 12), (88, 34)], fill=(96, 78, 78, 255), outline=(8, 13, 16, 255))
        # Blazing magma core
        d.polygon([(72, 16), (92, 68), (72, 118), (52, 68)], fill=(238, 86, 24, 255), outline=(8, 13, 16, 255))
        d.polygon([(72, 34), (84, 70), (72, 104), (60, 70)], fill=(255, 224, 110, 255))
    im.save(out_path)


def build_arrow(t: dict) -> Image.Image:
    im = Image.new("RGBA", (48, 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 37, 8), fill=(18, 18, 22, 255))
    d.rectangle((7, 7, 36, 7), fill=t["metal_l"])
    d.polygon([(36, 3), (47, 7), (36, 11)], fill=t["glow_l"], outline=(8, 13, 16, 255))
    d.polygon([(2, 2), (11, 6), (2, 12), (6, 7)], fill=t["cloth_l"])
    return im


def build_spear(t: dict) -> Image.Image:
    im = Image.new("RGBA", (96, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 8, 72, 12), fill=t["metal_d"], outline=(8, 13, 16, 255))
    d.polygon([(70, 3), (95, 10), (70, 17), (76, 10)], fill=t["glow_l"], outline=(8, 13, 16, 255))
    return im


def build_shield_vfx(pack_id: str, t: dict) -> None:
    """Create 16-frame 88x84 (1408x84) statue shield energy dome sprite sheet."""
    out_path = ASSETS / "vfx" / "statue_shield" / f"sheet_{pack_id}.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fw, fh, frames = 88, 84, 16
    sheet = Image.new("RGBA", (fw * frames, fh), (0, 0, 0, 0))
    for i in range(frames):
        fr = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)
        pulse = math.sin(2 * math.pi * i / frames)
        rx = 34 + round(pulse * 2)
        ry = 36 + round(pulse * 2)
        cx, cy = fw // 2, fh // 2 + 2
        outer = (*t["glow_d"][:3], 70)
        rim = (*t["glow_l"][:3], 220)
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=outer, outline=rim, width=2)
        # Orbiting rune pips
        for k in range(3):
            ang = 2 * math.pi * (i / frames + k / 3.0)
            px = round(cx + math.cos(ang) * (rx - 4))
            py = round(cy + math.sin(ang) * (ry - 6))
            d.rectangle((px - 2, py - 2, px + 2, py + 2), fill=rim)
        sheet.paste(fr, (i * fw, 0))
    sheet.save(out_path)


def build_pack(pack_id: str) -> None:
    t = PACK_THEMES[pack_id]
    cell_n, anc_n, sc_n = (192, 160), (84, 142), 0.30
    cell_g, anc_g, sc_g = (288, 240), (114, 214), 0.42

    # 1. MINER (idle:6, walk:10, mine:10, die:8)
    m_idle = [_render_miner(t, (CX - 4, GY - 108 + math.sin(2 * math.pi * i / 6) * 2.5), 8, 4, (16, 18, 0), (-16, 8, 4), (24, 34), (-14, 32), -54) for i in range(6)]
    m_walk = [_render_miner(t, (CX - 4, GY - 108 - 8 * math.cos(4 * math.pi * i / 10)), 14, 6, scissor_leg_angles(2 * math.pi * i / 10, 32, 48), scissor_leg_angles(2 * math.pi * i / 10 + math.pi, 32, 48), (-10 - 20 * math.cos(2 * math.pi * i / 10), 44), (10 + 26 * math.cos(2 * math.pi * i / 10), 48), -34 - 20 * math.cos(2 * math.pi * i / 10)) for i in range(10)]
    m_mine_k = [(-4,12,(20,38),-56),(-8,4,(88,42),-110),(-12,-6,(144,34),-150),(-12,-8,(152,30),-158),(0,16,(92,16),-42),(12,36,(38,12),34),(14,38,(32,16),40),(8,28,(28,26),14),(2,18,(24,32),-22),(-4,12,(20,38),-56)]
    m_mine = [_render_miner(t, (CX + hx, GY - 108), tor, tor * 0.4, (24, 28, 0), (-22, 12, 4), na, (na[0] - 8, na[1] + 4), pk) for hx, tor, na, pk in m_mine_k]
    m_die = [_render_miner(t, (CX - i * 1.4, GY - 108 + i * 12), 4 - i * 13, -i * 11, (16 + i * 9, 18, -i * 2), (-16 + i * 12, 12, -i * 2), (24 + i * 8, 28 - i * 3), (-10 + i * 11, 26 - i * 3), -54 + i * 10) for i in range(8)]
    _export_unit(pack_id, "miner", cell_n, anc_n, sc_n, [("idle",6,10,True,m_idle),("walk",10,14,True,m_walk),("mine",10,14,True,m_mine),("die",8,12,False,m_die)])

    # 2. SWORD (idle:8, run:10, attack:10, block:6, leap_attack:12, die:8)
    s_idle = [_render_sword(t, (CX - 4, GY - 114 + math.sin(2 * math.pi * i / 8) * 3), 10, 4, (18, 20, 0), (-18, 10, 4), (24, 34), (-16, 30), -34, 2 * math.pi * i / 8, 0.3) for i in range(8)]
    s_run = [_render_sword(t, (CX - 4, GY - 114 - 10 * math.cos(4 * math.pi * i / 10)), 22, 8, scissor_leg_angles(2 * math.pi * i / 10, 38, 56), scissor_leg_angles(2 * math.pi * i / 10 + math.pi, 38, 56), (-18 - 22 * math.cos(2 * math.pi * i / 10), 42), (14 + 24 * math.cos(2 * math.pi * i / 10), 46), -48, 2 * math.pi * i / 10, 0.9) for i in range(10)]
    s_atk_a = [-48, -96, -138, -144, -22, 34, 48, 22, -10, -36]
    s_atk = [_render_sword(t, (CX + (8 if i in (4,5,6) else -4), GY - 114), 10 + (18 if i in (4,5,6) else -6 if i in (2,3) else 4), 4, (24, 24, 0), (-22, 12, 4), (100 - i * 8, 26), (-12, 34), a, i * 0.6, 0.8, 1.0 if i in (4, 5) else 0.0) for i, a in enumerate(s_atk_a)]
    s_blk = [_render_sword(t, (CX - 6, GY - 110), -4, -2, (20, 28, 0), (-22, 16, 4), (62, 54), (42, 48), -88, i * 0.5, 0.4) for i in range(6)]
    s_leap = [_render_sword(t, (CX + i * 3, GY - 114 - math.sin(math.pi * i / 11) * 56), 16, 6, (28, 36, 0), (-28, 32, 0), (130 - i * 8, 22), (-18, 30), -140 + i * 17, i * 0.5, 1.0, 1.0 if i in (6, 7, 8) else 0.0) for i in range(12)]
    s_die = [_render_sword(t, (CX - i * 1.5, GY - 114 + i * 13), 6 - i * 13, -i * 11, (18 + i * 9, 18, -i * 2), (-18 + i * 12, 12, -i * 2), (24 + i * 8, 26 - i * 3), (-10 + i * 11, 24 - i * 3), -34 + i * 10, i * 0.4, 0.2) for i in range(8)]
    _export_unit(pack_id, "sword", cell_n, anc_n, sc_n, [("idle",8,10,True,s_idle),("run",10,15,True,s_run),("attack",10,18,False,s_atk),("block",6,12,False,s_blk),("leap_attack",12,16,False,s_leap),("die",8,12,False,s_die)])

    # 3. ARCHER (idle:8, run:10, attack:10, die:8 + arrow)
    a_idle = [_render_archer(t, (CX - 4, GY - 112 + math.sin(2 * math.pi * i / 8) * 2.5), 8, 4, (16, 18, 0), (-16, 10, 4), (48, 38), (74, 16), 0.15, 2 * math.pi * i / 8, 0.3) for i in range(8)]
    a_run = [_render_archer(t, (CX - 4, GY - 112 - 9 * math.cos(4 * math.pi * i / 10)), 18, 6, scissor_leg_angles(2 * math.pi * i / 10, 34, 52), scissor_leg_angles(2 * math.pi * i / 10 + math.pi, 34, 52), (42, 34), (66, 20), 0.1, 2 * math.pi * i / 10, 0.8) for i in range(10)]
    a_pulls = [0.1, 0.35, 0.65, 0.9, 1.0, 1.0, 0.0, 0.0, 0.1, 0.15]
    a_atk = [_render_archer(t, (CX - 4, GY - 112), 8 - 6 * p, 2, (20, 22, 0), (-20, 12, 4), (44 - 28 * p, 64 * p + 24), (82, 8), p, i * 0.4, 0.5) for i, p in enumerate(a_pulls)]
    a_die = [_render_archer(t, (CX - i * 1.4, GY - 112 + i * 13), 4 - i * 13, -i * 11, (16 + i * 9, 18, -i * 2), (-16 + i * 12, 12, -i * 2), (32 + i * 8, 22), (56 + i * 5, 16), 0.0, i * 0.4, 0.2) for i in range(8)]
    _export_unit(pack_id, "archer", cell_n, anc_n, sc_n, [("idle",8,10,True,a_idle),("run",10,15,True,a_run),("attack",10,16,False,a_atk),("die",8,12,False,a_die)], items={"arrow": build_arrow(t)})

    # 4. SPARTA (idle:6, run:8, block:8, jab:6, throw:8, draw_sword:8, slash_down:8, slash_jab:6, draw_spear:8, die:8 + spear)
    sp_idle = [_render_sparta(t, (CX - 4, GY - 116 + math.sin(2 * math.pi * i / 6) * 2.5), 10, 4, (18, 22, 0), (-18, 12, 4), (24, 40), (62, 24), -16, 0.4, 2 * math.pi * i / 6, "spear", 0.3) for i in range(6)]
    sp_run = [_render_sparta(t, (CX - 4, GY - 116 - 9 * math.cos(4 * math.pi * i / 8)), 20, 6, scissor_leg_angles(2 * math.pi * i / 8, 36, 54), scissor_leg_angles(2 * math.pi * i / 8 + math.pi, 36, 54), (20, 38), (64, 24), -12, 0.5, 2 * math.pi * i / 8, "spear", 0.9) for i in range(8)]
    sp_blk = [_render_sparta(t, (CX - 6, GY - 112), -2, 0, (22, 30, 0), (-22, 18, 4), (16, 44), (72, 22), -26, 1.0, i * 0.5, "spear", 0.4) for i in range(8)]
    sp_jab = [_render_sparta(t, (CX + (16 if i in (2, 3) else -2), GY - 116), 16, 6, (26, 26, 0), (-22, 14, 4), (78 if i in (2, 3) else 18, 12 if i in (2, 3) else 44), (60, 22), 0 if i in (2, 3) else -18, 0.5, i * 0.6, "spear", 0.7) for i in range(6)]
    sp_thr = [_render_sparta(t, (CX + (10 if i >= 4 else -6), GY - 116), -8 + i * 4, 2, (24, 24, 0), (-24, 14, 4), (144 - i * 12, 24), (54, 26), -32 + i * 6, 0.4, i * 0.5, "spear", 0.8) for i in range(8)]
    sp_dsw = [_render_sparta(t, (CX - 4, GY - 116), 10, 4, (18, 22, 0), (-18, 12, 4), (20 + i * 8, 36), (62, 24), -70 + i * 10, 0.5, i * 0.4, "sword", 0.4) for i in range(8)]
    sp_sld = [_render_sparta(t, (CX + (10 if i in (3,4) else -2), GY - 116), 14, 4, (22, 24, 0), (-20, 12, 4), (112 - i * 12, 24), (62, 24), -124 + i * 24, 0.5, i * 0.5, "sword", 0.7) for i in range(8)]
    sp_slj = [_render_sparta(t, (CX + (14 if i in (2,3) else -2), GY - 116), 16, 6, (24, 24, 0), (-20, 12, 4), (76 if i in (2,3) else 26, 14), (62, 24), 4 if i in (2,3) else -28, 0.5, i * 0.6, "sword", 0.7) for i in range(6)]
    sp_dsp = [_render_sparta(t, (CX - 4, GY - 116), 10, 4, (18, 22, 0), (-18, 12, 4), (24 + i * 4, 40), (62, 24), -48 + i * 5, 0.5, i * 0.4, "spear", 0.4) for i in range(8)]
    sp_die = [_render_sparta(t, (CX - i * 1.5, GY - 116 + i * 13), 4 - i * 13, -i * 11, (18 + i * 9, 18, -i * 2), (-18 + i * 12, 12, -i * 2), (24 + i * 8, 26), (52 + i * 5, 22), -16 + i * 8, 0.2, i * 0.4, "spear", 0.2) for i in range(8)]
    _export_unit(pack_id, "sparta", cell_n, anc_n, sc_n, [("idle",6,10,True,sp_idle),("run",8,14,True,sp_run),("block",8,12,False,sp_blk),("jab",6,16,False,sp_jab),("throw",8,16,False,sp_thr),("draw_sword",8,14,False,sp_dsw),("slash_down",8,18,False,sp_sld),("slash_jab",6,16,False,sp_slj),("draw_spear",8,14,False,sp_dsp),("die",8,12,False,sp_die)], items={"spear": build_spear(t)})

    # 5. MAGE (idle:6, walk:8, fly:8, cast_single:8, cast_aoe:10, die:8)
    mg_idle = [_render_mage(t, (CX - 4, GY - 122 + math.sin(2 * math.pi * i / 6) * 5), 6, 2, (40, 34), (16, 30), -68, 2 * math.pi * i / 6, 0.35) for i in range(6)]
    mg_walk = [_render_mage(t, (CX - 4, GY - 122 + math.sin(2 * math.pi * i / 8) * 6), 12, 4, (44, 34), (14, 32), -62, 2 * math.pi * i / 8, 0.45) for i in range(8)]
    mg_fly = [_render_mage(t, (CX - 4, GY - 144 + math.sin(2 * math.pi * i / 8) * 8), 18, 6, (52, 28), (-10, 36), -46, 2 * math.pi * i / 8, 0.65) for i in range(8)]
    mg_cs = [_render_mage(t, (CX + (8 if i >= 4 else -2), GY - 126), 8 + (10 if i >= 4 else -4), 2, (74 if i >= 4 else 42, 16), (34, 24), -18 if i >= 4 else -78, i * 0.6, 1.0 if i in (3,4,5) else 0.4) for i in range(8)]
    mg_ca = [_render_mage(t, (CX - 2, GY - 134 - math.sin(math.pi * i / 9) * 14), 4, -4, (124 - i * 4, 18), (92, 20), -90, i * 0.6, 1.0 if i in (4,5,6,7) else 0.5) for i in range(10)]
    mg_die = [_render_mage(t, (CX - i * 1.4, GY - 120 + i * 14), 4 - i * 13, -i * 10, (40 + i * 6, 24), (16 + i * 8, 22), -68 + i * 12, i * 0.4, max(0.0, 0.4 - i * 0.08)) for i in range(8)]
    _export_unit(pack_id, "mage", cell_n, anc_n, sc_n, [("idle",6,10,True,mg_idle),("walk",8,12,True,mg_walk),("fly",8,14,True,mg_fly),("cast_single",8,16,False,mg_cs),("cast_aoe",10,16,False,mg_ca),("die",8,12,False,mg_die)])

    # 6. GIANT (idle:6, walk:10, smash:10, stomp:10, die:10)
    g_idle = [_render_giant(t, (CX - 6, GY - 172 + math.sin(2 * math.pi * i / 6) * 4), 10, 4, (14, 16, 0), (-14, 10, 4), (28, 36), (-18, 34), -48) for i in range(6)]
    g_walk = [_render_giant(t, (CX - 6, GY - 172 - 10 * math.cos(4 * math.pi * i / 10)), 16, 6, scissor_leg_angles(2 * math.pi * i / 10, 26, 38), scissor_leg_angles(2 * math.pi * i / 10 + math.pi, 26, 38), (22 - 14 * math.cos(2 * math.pi * i / 10), 38), (-14 + 18 * math.cos(2 * math.pi * i / 10), 36), -44) for i in range(10)]
    g_sm_a = [-56, -104, -142, -154, -92, 18, 42, 34, 4, -36]
    g_smash = [_render_giant(t, (CX + (14 if i in (5,6,7) else -6), GY - 172), 14 + (14 if i in (5,6,7) else -8 if i in (2,3) else 0), 4, (22, 20, 0), (-20, 12, 4), (118 - i * 9, 26), (-12, 36), a) for i, a in enumerate(g_sm_a)]
    g_stomp = [_render_giant(t, (CX - 4, GY - 172 - (20 if i in (2,3,4) else 0)), 12, 4, (44 if i in (2,3,4) else 18, 52 if i in (2,3,4) else 18, 0), (-16, 12, 4), (48, 36), (-22, 36), -68) for i in range(10)]
    g_die = [_render_giant(t, (CX - i * 1.6, GY - 172 + i * 15), 8 - i * 10, -i * 9, (14 + i * 7, 16, -i * 2), (-14 + i * 9, 10, -i * 2), (28 + i * 6, 26), (-14 + i * 8, 24), -48 + i * 8) for i in range(10)]
    _export_unit(pack_id, "giant", cell_g, anc_g, sc_g, [("idle",6,8,True,g_idle),("walk",10,10,True,g_walk),("smash",10,14,False,g_smash),("stomp",10,14,False,g_stomp),("die",10,11,False,g_die)])

    build_statue(pack_id, t)
    build_shield_vfx(pack_id, t)
    print(f"Generated complete playable pack '{pack_id}' (6 units, 35 sprite sheets, statue, arrow, spear, shield VFX)!")


def main() -> None:
    build_pack("sylvan")
    build_pack("inferno")


if __name__ == "__main__":
    main()
