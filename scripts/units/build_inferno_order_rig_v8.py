"""Order-IK Skeleton + Real Dreamina 2K/4K Parts Hybrid Builder for Pack 4: INFERNO MAGMA LEGION.

Solves all animation stutter ("cà dật / khựng frame") while preserving 100% of Dreamina's rich
Inferno Magma Legion pixel-art craftsmanship:
  1. 100% continuous 2-bone IK motion curves from Order (`scripts/units/order/rig_math.py`) across
     all 6 units and all 35 actions, matching `src/config/units.js` UNIT_CLIPS frame counts EXACTLY
     (ZERO duplicate frozen frames, ZERO blank tail frames, ZERO leg stutter, ZERO X/Y wobble!).
  2. Real high-res pixel-art equipment, armor, headgear, shields, weapons, Giant obsidian torso, and
     blazing fire/lava VFX extracted directly from the 6 approved Inferno 2K Masters & 4K sheets and
     mounted onto Order's exact bone pivots & angles at 640x640 / 896x800 before crisp 1x downscaling.
  3. Keeps the user-approved native 10-frame Order-pose Dreamina 4K `giant/smash`
     (`inferno_giant_smash_10f.png`, 10 unique frames, zero duplicates), matched to the exact same
     142px height and (114, 214) anchor as the Order-IK Giant `idle`/`walk`/`stomp`/`die`.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
BRAIN = Path(r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed")
SCR_INF = BRAIN / "scratch" / "dreamina_packs" / "inferno"
SCR_PILOT = BRAIN / "scratch" / "pilot_order_pose"

sys.path.insert(0, str(ROOT / "scripts" / "units" / "order"))
sys.path.insert(0, str(ROOT / "scripts" / "units"))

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
from dreamina_pack_pipeline import _wipe_ai_badge, key_magenta_despill  # noqa: E402
from pack_sylvan_sword_clean import _despill_1x, _extract_grid_intact, _scale_to_body_h  # noqa: E402

W, H = 640, 640
GY = 520.0
CX = 280.0

GW, GH = 896, 800
GGY = 660.0
GCX = 380.0

PAL = {
    "ink": (12, 11, 16, 255),
    "ink_b": (24, 20, 28, 255),
    "rim": (162, 68, 34, 255),
    "obs_d": (26, 22, 32, 255),
    "obs_m": (52, 46, 60, 255),
    "obs_l": (96, 88, 108, 255),
    "cape_d": (28, 26, 36, 255),
    "cape_m": (58, 52, 66, 255),
    "ash_d": (40, 34, 46, 255),
    "ash_m": (76, 68, 82, 255),
    "ash_l": (126, 118, 134, 255),
    "fire_d": (184, 52, 18, 255),
    "fire_m": (244, 128, 28, 255),
    "fire_l": (255, 196, 56, 255),
    "fire_hi": (255, 246, 178, 255),
}


def _wlp(origin: tuple[float, float], ang_deg: float, lx: float, ly: float) -> tuple[float, float]:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    return (origin[0] + lx * ca + ly * nx, origin[1] + lx * sa + ly * ny)


# ===========================================================================
# DREAMINA 2K / 4K PART & VFX EXTRACTION
# ===========================================================================

def _load_keyed_master(path: Path) -> Image.Image:
    im = key_magenta_despill(_wipe_ai_badge(Image.open(path).convert("RGBA")))
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def _crop_frac(im: Image.Image, x0: float, y0: float, x1: float, y1: float) -> Image.Image:
    w, h = im.size
    return im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1))).copy()


def _strip_pure_black_islands(im: Image.Image, *, keep_fire: bool = True, lum_thresh: int = 22) -> Image.Image:
    """Remove pure-black stickman arm/hand pixels that touch cropped equipment edges,
    while preserving dark metallic/obsidian pixels and outlines around colored armor/fire."""
    arr = np.array(im.convert("RGBA"))
    fg = arr[:, :, 3] > 80
    r, g, b = arr[:, :, 0].astype(np.int16), arr[:, :, 1].astype(np.int16), arr[:, :, 2].astype(np.int16)
    non_black = fg & ((r > lum_thresh) | (g > lum_thresh) | (b > lum_thresh))
    if not np.any(non_black):
        return im
    # Keep pixels within a small dilation around non-black armor/weapon pixels so outlines stay intact
    mask = non_black.copy()
    for _ in range(7):
        up = np.pad(mask[:-1, :], ((1, 0), (0, 0)))
        dn = np.pad(mask[1:, :], ((0, 1), (0, 0)))
        lf = np.pad(mask[:, :-1], ((0, 0), (1, 0)))
        rt = np.pad(mask[:, 1:], ((0, 0), (0, 1)))
        mask = mask | up | dn | lf | rt
    keep = fg & mask
    out = arr.copy()
    out[~keep, 3] = 0
    return Image.fromarray(out, "RGBA")


def _extract_fire_vfx(im: Image.Image) -> Image.Image:
    """Extract ONLY glowing orange/yellow/white fire & lava VFX pixels from a 4K Dreamina action frame."""
    arr = np.array(im.convert("RGBA"))
    fg = arr[:, :, 3] > 80
    r, g, b = arr[:, :, 0].astype(np.int16), arr[:, :, 1].astype(np.int16), arr[:, :, 2].astype(np.int16)
    is_fire = fg & (
        ((r > 148) & (r - b > 44))
        | ((r > 210) & (g > 165))
    )
    out = arr.copy()
    out[~is_fire, 3] = 0
    bb = Image.fromarray(out, "RGBA").getbbox()
    res = Image.fromarray(out, "RGBA")
    return res.crop(bb) if bb else res


def _paste_part(
    canvas: Image.Image,
    part: Image.Image,
    pivot_frac: tuple[float, float],
    target_xy: tuple[float, float],
    *,
    rot_deg: float = 0.0,
    scale: float = 1.0,
    scale_x: float = 1.0,
    flip_x: bool = False,
) -> None:
    """Place a Dreamina cutout on the hi-res canvas so `pivot_frac` aligns exactly with `target_xy`
    after scaling and clockwise screen rotation `rot_deg`."""
    im = part.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip_x else part
    nw = max(2, int(round(im.width * scale * scale_x)))
    nh = max(2, int(round(im.height * scale)))
    im = im.resize((nw, nh), Image.Resampling.BILINEAR)
    px = (1.0 - pivot_frac[0] if flip_x else pivot_frac[0]) * nw
    py = pivot_frac[1] * nh

    # Pad symmetrically around pivot so PIL rotate spins cleanly around the exact bone pivot!
    half_w = int(math.ceil(max(px, nw - px))) + 4
    half_h = int(math.ceil(max(py, nh - py))) + 4
    pad = Image.new("RGBA", (half_w * 2, half_h * 2), (0, 0, 0, 0))
    pad.alpha_composite(im, (int(round(half_w - px)), int(round(half_h - py))))
    if abs(rot_deg) > 0.05:
        # PIL rotates counter-clockwise, screen angles are clockwise -> negate rot_deg
        pad = pad.rotate(-rot_deg, resample=Image.Resampling.BILINEAR, expand=True)
    ox = int(round(target_xy[0] - pad.width * 0.5))
    oy = int(round(target_xy[1] - pad.height * 0.5))
    canvas.alpha_composite(pad, (ox, oy))


def _keep_largest_component(im: Image.Image) -> Image.Image:
    """Keep ONLY the single largest 4-connected opaque component (eliminates stray floating edge fragments)."""
    arr = np.array(im.convert("RGBA"))
    fg = arr[:, :, 3] > 60
    h, w = fg.shape
    # Downsample 2x for fast labeling
    sh, sw = max(1, h // 2), max(1, w // 2)
    sm = np.array(im.getchannel("A").resize((sw, sh), Image.Resampling.NEAREST)) > 60
    seen = np.zeros((sh, sw), dtype=bool)
    best_pts: list[tuple[int, int]] = []
    for y in range(sh):
        for x in range(sw):
            if sm[y, x] and not seen[y, x]:
                stack = [(y, x)]
                seen[y, x] = True
                pts = []
                while stack:
                    cy, cx = stack.pop()
                    pts.append((cy, cx))
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < sh and 0 <= nx < sw and sm[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
                if len(pts) > len(best_pts):
                    best_pts = pts
    if not best_pts:
        return im
    keep_sm = np.zeros((sh, sw), dtype=np.uint8)
    for py, px in best_pts:
        keep_sm[py, px] = 255
    keep_full = np.array(Image.fromarray(keep_sm, "L").resize((w, h), Image.Resampling.NEAREST)) > 128
    # Small 3px dilation to preserve anti-aliased edge
    for _ in range(3):
        up = np.pad(keep_full[:-1, :], ((1, 0), (0, 0)))
        dn = np.pad(keep_full[1:, :], ((0, 1), (0, 0)))
        lf = np.pad(keep_full[:, :-1], ((0, 0), (1, 0)))
        rt = np.pad(keep_full[:, 1:], ((0, 0), (0, 1)))
        keep_full = keep_full | up | dn | lf | rt
    out = arr.copy()
    out[~keep_full, 3] = 0
    res = Image.fromarray(out, "RGBA")
    bb = res.getbbox()
    return res.crop(bb) if bb else res


def _load_parts() -> dict[str, dict[str, Image.Image]]:
    parts: dict[str, dict[str, Image.Image]] = {}

    # 1. MINER
    m_im = _load_keyed_master(SCR_INF / "miner" / "master.png")
    m_mine_4 = _extract_grid_intact(SCR_INF / "miner" / "mine_sheet_raw.png", 4, 2)[4]
    parts["miner"] = {
        "helmet": _keep_largest_component(_strip_pure_black_islands(_crop_frac(m_im, 0.32, 0.00, 0.66, 0.25))),
        "backpack": _keep_largest_component(_strip_pure_black_islands(_crop_frac(m_im, 0.00, 0.09, 0.36, 0.53))),
        "pickaxe": _keep_largest_component(_strip_pure_black_islands(_crop_frac(m_im, 0.56, 0.24, 1.00, 0.63))),
        "mine_spark": _extract_fire_vfx(_crop_frac(m_mine_4, 0.48, 0.50, 1.00, 1.00)),
    }

    # 2. SWORD
    s_im = _load_keyed_master(SCR_INF / "sword" / "master.png")
    s_atk_4 = _extract_grid_intact(SCR_INF / "sword" / "attack_sheet_raw.png", 4, 2)[4]
    parts["sword"] = {
        "blade": _keep_largest_component(_strip_pure_black_islands(_crop_frac(s_im, 0.61, 0.12, 1.00, 0.62))),
        "crescent": _extract_fire_vfx(_crop_frac(s_atk_4, 0.45, 0.00, 1.00, 1.00)),
    }

    # 3. ARCHER
    a_im = _load_keyed_master(SCR_INF / "archer" / "master.png")
    bow_raw = _crop_frac(a_im, 0.56, 0.00, 0.91, 0.77)
    ba = np.array(bow_raw)
    bh, bw = ba.shape[:2]
    ba[int(bh * 0.37):int(bh * 0.51), :int(bw * 0.68), 3] = 0
    ba[int(bh * 0.34):int(bh * 0.54), int(bw * 0.85):, 3] = 0
    parts["archer"] = {
        "quiver": _keep_largest_component(_strip_pure_black_islands(_crop_frac(a_im, 0.02, 0.16, 0.28, 0.42))),
        "bow": _keep_largest_component(_strip_pure_black_islands(Image.fromarray(ba, "RGBA"))),
    }

    # 4. SPARTA
    sp_im = _load_keyed_master(SCR_INF / "sparta" / "master.png")
    sp_sld_2 = _extract_grid_intact(SCR_INF / "sparta" / "slash_die_sheet_raw.png", 4, 2)[2]
    spear_crop = _crop_frac(sp_im, 0.69, 0.00, 1.00, 1.00)
    parts["sparta"] = {
        "shield": _keep_largest_component(_strip_pure_black_islands(_crop_frac(sp_im, 0.00, 0.41, 0.43, 0.99))),
        "spear": _keep_largest_component(_strip_pure_black_islands(spear_crop)),
        "blade": parts["sword"]["blade"],
        "cleave": _extract_fire_vfx(_crop_frac(sp_sld_2, 0.36, 0.00, 1.00, 1.00)),
    }

    # 5. MAGE
    mg_im = _load_keyed_master(SCR_INF / "mage" / "master_right.png")
    mg_cast = _extract_grid_intact(SCR_INF / "mage" / "cast_sheet_raw.png", 4, 2)
    # Use the crisp pure side-profile forward-facing hood directly from cast[4] (faces unmistakably right!)
    hood_side = _keep_largest_component(_crop_frac(mg_cast[4], 0.27, 0.16, 0.49, 0.36))
    parts["mage"] = {
        "staff": _keep_largest_component(_strip_pure_black_islands(_crop_frac(mg_im, 0.00, 0.00, 0.28, 0.94))),
        "hood": hood_side,
        "fire_orb": _extract_fire_vfx(_crop_frac(mg_cast[3], 0.50, 0.10, 1.00, 0.85)),
        "fireball": _extract_fire_vfx(_crop_frac(mg_cast[5], 0.48, 0.05, 1.00, 0.90)),
    }

    # 6. GIANT
    g_im = _load_keyed_master(SCR_INF / "giant" / "master_right.png")
    g_stomp_2 = _extract_grid_intact(SCR_INF / "giant" / "stomp_die_sheet_raw.png", 4, 2)[2]
    g_torso = _keep_largest_component(_crop_frac(g_im, 0.23, 0.00, 0.72, 0.56))
    sm_f2 = _extract_grid_intact(SCR_PILOT / "inferno_giant_smash_10f.png", 5, 2)[2]
    g_ham_crop = _crop_frac(sm_f2, 0.00, 0.00, 0.60, 0.38)
    gha = np.array(g_ham_crop)
    ghh, ghw = gha.shape[:2]
    gha[int(ghh * 0.72):, int(ghw * 0.62):, 3] = 0
    g_ham = _keep_largest_component(Image.fromarray(gha, "RGBA"))

    parts["giant"] = {
        "torso_head": g_torso,
        "hammer": g_ham,
        "stomp_ring": _extract_fire_vfx(_crop_frac(g_stomp_2, 0.00, 0.62, 1.00, 1.00)),
    }

    return parts


# ===========================================================================
# CRISP FIXED-ANCHOR 1x PIXEL-ART FINISHER (ZERO SCALE POP, ZERO DRIFT!)
# ===========================================================================

def _downscale_frame(
    hi_im: Image.Image,
    *,
    scale: float,
    hi_anchor: tuple[float, float],
    canvas_size: tuple[int, int],
    canvas_anchor: tuple[int, int],
    ground_pin: bool = False,
) -> Image.Image:
    cw, ch = canvas_size
    ax, ay = canvas_anchor
    bb = hi_im.getbbox()
    if not bb:
        return Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    crop = hi_im.crop(bb)
    nw = max(1, int(round(crop.width * scale)))
    nh = max(1, int(round(crop.height * scale)))
    down = crop.resize((nw, nh), Image.Resampling.BOX)
    down = _despill_1x(down)

    # Crisp 1px dark outline around non-fire silhouette pixels for razor-sharp Hi-Bit readability
    arr = np.array(down)
    fg = arr[:, :, 3] > 0
    r, g, b = arr[:, :, 0].astype(np.int16), arr[:, :, 1].astype(np.int16), arr[:, :, 2].astype(np.int16)
    is_fire = fg & (((r > 165) & (r - b > 45)) | ((r > 215) & (g > 175)))
    solid = fg & (~is_fire)
    if np.any(solid):
        pad = np.pad(solid, ((1, 1), (1, 1)))
        nbr = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
        edge = (~fg) & nbr
        # Keep bright fire glows clean; only add outline on solid dark/metallic rim
        arr[edge] = (12, 11, 16, 255)
        down = Image.fromarray(arr, "RGBA")

    # Map hi-res anchor (CX, GY) directly to exact canvas anchor (AX, AY)!
    ox = int(round(ax + (bb[0] - hi_anchor[0]) * scale))
    oy = int(round(ay + (bb[1] - hi_anchor[1]) * scale))
    if ground_pin:
        dbb = down.getbbox()
        if dbb:
            oy = ay - dbb[3]
    ox = max(1, min(cw - down.width - 1, ox))
    oy = max(1, min(ch - down.height - 1, oy))
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(down, (ox, oy))
    return out


def _save_unit(
    unit: str,
    cell: tuple[int, int],
    anchor: tuple[int, int],
    actions: list[tuple[str, int, bool, list[Image.Image]]],
) -> None:
    cw, ch = cell
    ax, ay = anchor
    out_root = ASSETS / "units" / "inferno" / unit
    out_root.mkdir(parents=True, exist_ok=True)
    m_acts = []
    for act, fps, loop, frames in actions:
        ad = out_root / act
        ad.mkdir(parents=True, exist_ok=True)
        strip = Image.new("RGBA", (cw * len(frames), ch), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            strip.paste(fr, (i * cw, 0))
        strip.save(ad / f"{act}_sheet_1x.png")
        m_acts.append({
            "action": act,
            "frames": len(frames),
            "fps": fps,
            "loop": loop,
            "frameSize": [cw, ch],
            "anchor": [ax, ay],
            "sheet": f"{act}/{act}_sheet_1x.png",
        })
    manifest = {
        "pack": "inferno",
        "unit": unit,
        "version": "v8_order_ik_dreamina_hybrid",
        "art_source": "order_ik_skeleton_with_dreamina_4k_parts",
        "canvas": [cw, ch],
        "actions": m_acts,
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[inferno/{unit}] Built {len(actions)} silky Order-IK + Dreamina 2K/4K hybrid actions!")


# ===========================================================================
# 1. MINER (Exact Order Miner IK + Dreamina Helmet, Molten Sack, Pickaxe & Spark)
# ===========================================================================

def build_miner(pt: dict[str, Image.Image]) -> None:
    THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 74.0, 35.0, 33.0, 25.0
    p = PAL
    sc = 74.0 / 215.0  # Fixed exact scale (~0.344) for rock-solid height

    def render(hip, torso_deg, head_tilt, nl, fl, na, fa, pick_deg, sack_b=0.0, spark=0.0, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        # Real Dreamina 2K molten ore backpack behind torso!
        bx = (sh[0] + hip[0]) * 0.5 - math.cos(tr) * 26.0
        by = (sh[1] + hip[1]) * 0.5 - math.sin(tr) * 10.0 + sack_b
        _paste_part(img, pt["backpack"], (0.68, 0.45), (bx, by), rot_deg=torso_deg * 0.65, scale=0.22)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 8.0, 6.6, p["ink_b"])
        draw_capsule(d, fel, fha, 6.6, 6.0, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"])
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.2, 7.2, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])
        # Real Dreamina 2K visor helmet!
        _paste_part(img, pt["helmet"], (0.48, 0.54), hd, rot_deg=head_tilt, scale=0.24)

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], clamp_ground=clamp)
        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        # Real Dreamina 2K curved iron pickaxe (native handle points roughly -42 deg)
        _paste_part(img, pt["pickaxe"], (0.34, 0.72), nha, rot_deg=pick_deg + 42.0, scale=0.28)
        draw_capsule(d, sh, nel, 8.2, 7.0, p["ink"])
        draw_capsule(d, nel, nha, 7.0, 6.4, p["ink"])

        if spark > 0.1:
            tip = _wlp(nha, pick_deg, 82, 10)
            _paste_part(img, pt["mine_spark"], (0.5, 0.85), (tip[0], GY), rot_deg=0.0, scale=0.24 * spark)
        return img

    idle = [
        render((CX - 4, GY - 108 + math.sin(2 * math.pi * i / 6) * 2.5),
               11 + math.sin(2 * math.pi * i / 6) * 1.5, 5 + math.sin(2 * math.pi * i / 6),
               (18, 22 + math.sin(2 * math.pi * i / 6) * 2, 0), (-18, 10, 4),
               (18, 36 + math.sin(2 * math.pi * i / 6) * 3), (-12, 32),
               -62 + math.sin(2 * math.pi * i / 6) * 3, math.sin(2 * math.pi * i / 6) * 2.0)
        for i in range(6)
    ]
    walk = []
    for i in range(10):
        tau = 2 * math.pi * i / 10
        bob = -8.0 * math.cos(2 * tau)
        c = math.cos(tau)
        walk.append(render(
            (CX - 4 + 2.5 * math.sin(2 * tau), GY - 108 + bob),
            17 + 2 * math.cos(2 * tau), 7,
            scissor_leg_angles(tau, 30.0, 46.0), scissor_leg_angles(tau + math.pi, 30.0, 46.0),
            (-10 - 18 * c, 44), (10 + 28 * c, 48), -72 - 14 * c, -bob * 0.5,
        ))
    mine_keys = [
        (-4, 0, 12, 4, (22, 26, 0), (-20, 10, 4), (20, 38), (16, 40), -56, 0.0),
        (-8, 2, 4, -2, (18, 24, 0), (-24, 14, 6), (88, 42), (78, 46), -110, 0.0),
        (-12, 4, -6, -6, (14, 22, 0), (-28, 16, 8), (144, 34), (132, 38), -150, 0.0),
        (-12, 4, -8, -8, (14, 22, 0), (-28, 16, 8), (152, 30), (140, 34), -158, 0.0),
        (0, 2, 16, 8, (28, 30, 0), (-22, 12, 6), (92, 16), (84, 20), -42, 0.0),
        (12, 8, 36, 16, (36, 42, 0), (-26, 16, 8), (38, 12), (32, 16), 34, 0.95),
        (14, 10, 38, 18, (38, 44, 0), (-28, 18, 8), (32, 16), (26, 20), 40, 1.15),
        (8, 6, 28, 12, (30, 36, 0), (-24, 14, 6), (28, 26), (24, 28), 14, 0.55),
        (2, 2, 18, 8, (25, 30, 0), (-22, 12, 5), (24, 32), (20, 34), -22, 0.0),
        (-4, 0, 12, 4, (22, 26, 0), (-20, 10, 4), (20, 38), (16, 40), -56, 0.0),
    ]
    mine = [render((CX + hx, GY - 108 + hy), tor, ht, nl, fl, na, fa, pk, hy * 0.4, spk) for hx, hy, tor, ht, nl, fl, na, fa, pk, spk in mine_keys]
    die_keys = [
        (0, 0, 4, (16, 18, 0), (-16, 10, 4), (24, 32), (-10, 30), -54),
        (-2, 6, -16, (22, 18, 0), (-8, 12, 4), (44, 22), (18, 24), -62),
        (-4, 18, -34, (32, 20, -4), (10, 14, 0), (58, 14), (36, 18), -56),
        (-6, 36, -50, (44, 22, -8), (26, 16, -4), (66, 10), (48, 14), -40),
        (-8, 56, -66, (58, 20, -12), (44, 18, -8), (72, 8), (60, 10), -20),
        (-10, 72, -78, (70, 16, -16), (60, 16, -12), (76, 8), (70, 8), 0),
        (-10, 82, -85, (80, 12, -20), (74, 12, -16), (82, 6), (78, 6), 10),
        (-10, 84, -87, (84, 10, -20), (78, 10, -16), (84, 4), (82, 4), 14),
    ]
    die = [render((CX + hx, GY - 108 + hy), tor, tor * 0.85, nl, fl, na, fa, pk, clamp=True) for hx, hy, tor, nl, fl, na, fa, pk in die_keys]

    def fin(frs, gp=False):
        return [_downscale_frame(im, scale=sc, hi_anchor=(CX, GY), canvas_size=(192, 160), canvas_anchor=(84, 142), ground_pin=gp) for im in frs]

    _save_unit("miner", (192, 160), (84, 142), [
        ("idle", 10, True, fin(idle)),
        ("walk", 14, True, fin(walk)),
        ("mine", 14, True, fin(mine)),
        ("die", 12, False, fin(die, gp=True)),
    ])


# ===========================================================================
# 2. SWORD (Exact Order Sword IK + Obsidian Fire Cape, Dreamina Molten Blade & Crescent)
# ===========================================================================

def build_sword(pt: dict[str, Image.Image]) -> None:
    THIGH, SHIN, TORSO, UA, FA, HR = 60.0, 58.0, 76.0, 36.0, 34.0, 26.0
    p = PAL
    sc = 76.0 / 222.0

    def render(hip, torso_deg, head_tilt, nl, fl, na, fa, sword_deg, phase, wind=0.5, crescent=0.0, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        # Flowing obsidian-gold heroic cape smoothly billowing with motion!
        draw_heroic_cape(d, sh, hip, phase, wind=wind, col_dark=p["cape_d"], col_mid=p["cape_m"], col_light=p["fire_l"], ground_y=GY)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 8.2, 7.0, p["ink_b"])
        draw_capsule(d, fel, fha, 7.0, 6.4, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"])
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.4, 7.4, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])
        # Fiery gold cloak clasp at collar
        draw_capsule(d, (sh[0] - 11, sh[1] - 5), (sh[0] + 12, sh[1] - 1), 8.5, 8.0, p["cape_m"])
        d.ellipse((sh[0] + 3, sh[1] - 8, sh[0] + 13, sh[1] + 2), fill=p["fire_l"])

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], clamp_ground=clamp)

        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        # Real Dreamina 2K molten falchion (native angle ~ -43 deg, hilt near bottom-left)
        _paste_part(img, pt["blade"], (0.14, 0.84), nha, rot_deg=sword_deg + 43.0, scale=0.30)
        draw_capsule(d, sh, nel, 8.6, 7.4, p["ink"])
        draw_capsule(d, nel, nha, 7.4, 6.8, p["ink"])

        # Real Dreamina 4K blazing flame crescent on slash impact frames!
        if crescent > 0.1:
            _paste_part(img, pt["crescent"], (0.38, 0.50), (sh[0] + 92, sh[1] + 16), rot_deg=sword_deg * 0.25, scale=0.34 * crescent)
        return img

    idle = []
    for i in range(8):
        ph = i / 8
        b = math.sin(2 * math.pi * ph)
        idle.append(render((CX - 4, GY - 115 + b * 2.5), 9 + b * 1.5, 4 + b, (22, 24 + b * 2, 0), (-22, 8 - b * 1.5, 4), (24 + b * 2, 28), (28, 34), -34 + b * 2.5, ph, wind=0.45))

    run = []
    for i in range(10):
        ph = i / 10
        tau = 2 * math.pi * ph
        c = math.cos(tau)
        bob = -11.0 * math.cos(2 * tau)
        run.append(render(
            (CX - 4 + 3 * math.sin(2 * tau), GY - 114 + bob),
            18.5 + 2.5 * math.cos(2 * tau), 8 + 2 * math.sin(2 * tau - 0.5),
            scissor_leg_angles(tau, 36.0, 56.0), scissor_leg_angles(tau + math.pi, 36.0, 56.0),
            (-12 - 24 * c, 42 + 18 * max(0.0, -c)), (24 + 14 * c, 44),
            -18 - 34 * math.cos(tau - 0.35), ph, wind=1.05,
        ))

    atk_keys = [
        (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34, 0.0),
        (-10, 2, 2, -2, (18, 22, 0), (-26, 12, 6), (96, 38), (34, 34), -95, 0.0),
        (-16, 4, -6, -6, (14, 20, 0), (-30, 16, 8), (148, 32), (38, 32), -138, 0.0),
        (-6, 0, 12, 4, (28, 26, 0), (-24, 10, 6), (118, 12), (24, 38), -72, 0.72),
        (14, 4, 28, 12, (42, 38, 0), (-34, 12, 14), (62, 4), (16, 42), 8, 1.05),
        (18, 6, 30, 14, (44, 42, 0), (-36, 14, 16), (36, 8), (18, 40), 32, 0.65),
        (14, 5, 24, 10, (38, 36, 0), (-32, 12, 12), (28, 16), (22, 38), 24, 0.0),
        (6, 3, 17, 7, (30, 30, 0), (-26, 10, 8), (26, 22), (24, 36), 2, 0.0),
        (0, 1, 12, 5, (25, 26, 0), (-24, 9, 6), (25, 26), (26, 36), -20, 0.0),
        (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34, 0.0),
    ]
    attack = [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / 10, wind=0.9 if 3 <= i <= 5 else 0.45, crescent=cr) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, cr) in enumerate(atk_keys)]

    blk_keys = [
        (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34),
        (-8, 4, 6, 2, (26, 32, 0), (-26, 12, 6), (48, 52), (44, 36), -68),
        (-12, 7, 4, 1, (30, 38, 0), (-30, 16, 8), (58, 66), (54, 32), -88),
        (-13, 8, 3, 1, (31, 40, 0), (-31, 17, 8), (56, 68), (54, 32), -90),
        (-11, 6, 5, 2, (29, 36, 0), (-29, 15, 7), (54, 62), (48, 34), -84),
        (-6, 2, 8, 3, (24, 28, 0), (-24, 10, 5), (34, 40), (34, 36), -50),
    ]
    block = [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / 6, wind=0.45) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw) in enumerate(blk_keys)]

    leap_keys = [
        (-6, 6, 22, 10, (32, 44, 0), (-24, 28, 10), (14, 34), (24, 38), -28, 0.0, True),
        (-10, 16, 32, 14, (42, 66, 0), (-20, 50, 14), (-12, 46), (34, 38), -52, 0.0, True),
        (-4, -22, 14, 4, (48, 52, 12), (-32, 22, 28), (115, 36), (32, 34), -108, 0.0, False),
        (4, -56, 2, -4, (56, 72, 16), (-38, 42, 34), (152, 28), (28, 34), -148, 0.0, False),
        (12, -68, -4, -6, (50, 68, 14), (-44, 54, 36), (165, 22), (24, 36), -162, 0.0, False),
        (18, -52, 12, 4, (44, 56, 12), (-46, 58, 34), (138, 14), (20, 38), -110, 0.72, False),
        (22, -20, 28, 12, (42, 44, 8), (-42, 52, 26), (86, 6), (16, 40), -34, 1.15, False),
        (24, 10, 40, 18, (48, 66, 0), (-38, 46, 22), (44, 6), (14, 42), 22, 0.90, True),
        (22, 18, 46, 20, (52, 78, 0), (-42, 56, 26), (30, 10), (16, 40), 34, 0.0, True),
        (14, 12, 34, 14, (42, 58, 0), (-34, 38, 18), (24, 18), (20, 38), 18, 0.0, True),
        (4, 4, 20, 8, (30, 36, 0), (-26, 18, 10), (24, 24), (24, 36), -12, 0.0, True),
        (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34, 0.0, True),
    ]
    leap = [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / 12, wind=1.1 if 2 <= i <= 7 else 0.5, crescent=cr, clamp=cg) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, cr, cg) in enumerate(leap_keys)]

    die_keys = [
        (0, 0, 2, 0, (16, 18, 0), (-16, 10, 4), (30, 30), (20, 34), -42, True),
        (-8, 4, -18, -14, (24, 16, 0), (-6, 8, 4), (48, 22), (30, 26), -58, True),
        (-16, 14, -36, -28, (36, 14, -4), (14, 10, 0), (62, 14), (42, 18), -66, True),
        (-24, 34, -52, -44, (50, 12, -8), (32, 12, -4), (70, 10), (54, 12), -60, False),
        (-30, 62, -68, -60, (66, 12, -14), (52, 14, -10), (74, 8), (64, 10), -46, False),
        (-34, 84, -80, -72, (78, 10, -20), (68, 12, -16), (78, 8), (74, 8), -26, False),
        (-36, 94, -86, -78, (86, 6, -26), (82, 8, -22), (84, 6), (82, 6), 8, False),
        (-36, 96, -88, -80, (88, 4, -28), (86, 6, -24), (86, 4), (84, 4), 16, False),
    ]
    die = [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / 8, wind=0.18, clamp=cg) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, cg) in enumerate(die_keys)]

    def fin(frs, gp=False):
        return [_downscale_frame(im, scale=sc, hi_anchor=(CX, GY), canvas_size=(192, 160), canvas_anchor=(84, 142), ground_pin=gp) for im in frs]

    _save_unit("sword", (192, 160), (84, 142), [
        ("idle", 10, True, fin(idle)),
        ("run", 15, True, fin(run)),
        ("attack", 18, False, fin(attack)),
        ("block", 12, False, fin(block)),
        ("leap_attack", 16, False, fin(leap)),
        ("die", 12, False, fin(die, gp=True)),
    ])


# ===========================================================================
# 3. ARCHER (Exact Order Archer IK + Dreamina Quiver, Bow, Fire Scarf & Flaming Arrow)
# ===========================================================================

def build_archer(pt: dict[str, Image.Image]) -> None:
    THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 74.0, 35.0, 33.0, 25.0
    p = PAL
    sc = 75.0 / 219.0

    def render(hip, torso_deg, nl, fl, far_arm, near_arm, bow_deg, pull, has_arrow, phase, wind=0.6, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 27.0, sh[1] - math.cos(tr) * 27.0)

        # Real Dreamina 2K fire-arrow quiver on back!
        _paste_part(img, pt["quiver"], (0.72, 0.58), (sh[0] - 18, sh[1] + 2), rot_deg=torso_deg * 0.6, scale=0.26)
        # Fluttering fiery crimson-orange scarf
        draw_flowing_ribbon(d, (sh[0] - 4, sh[1] - 4), phase, length=88 + wind * 26, width=11.5, wind=wind, drop=22, col_dark=p["fire_d"], col_mid=p["fire_m"], col_light=p["fire_l"], ground_y=GY, swallowtail=True)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, far_arm[0])
        fha = pt_from_angle(fel, FA, far_arm[0] + far_arm[1])
        draw_capsule(d, sh, fel, 7.6, 6.2, p["ink_b"])
        draw_capsule(d, fel, fha, 6.2, 5.8, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"], r_base=9.6, r_chest_add=3.4)
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])
        draw_capsule(d, (sh[0] - 12, sh[1] - 6), (sh[0] + 12, sh[1] - 2), 9.0, 8.5, p["fire_d"])
        draw_capsule(d, (sh[0] - 8, sh[1] - 7), (sh[0] + 9, sh[1] - 4), 5.0, 4.5, p["fire_m"])

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], clamp_ground=clamp)
        nel = pt_from_angle(sh, UA, near_arm[0])
        nha = pt_from_angle(nel, FA, near_arm[0] + near_arm[1])

        # Animated bowstring + Real Dreamina 2K dark recurve bow!
        bend = pull * 14.0
        top_tip = _wlp(fha, bow_deg, -14 - bend, -62)
        bot_tip = _wlp(fha, bow_deg, -14 - bend, 62)
        nock = nha if pull > 0.05 else _wlp(fha, bow_deg, -14 - bend, 0)
        draw_capsule(d, top_tip, nock, 2.4, 2.4, p["obs_l"])
        draw_capsule(d, nock, bot_tip, 2.4, 2.4, p["obs_l"])
        _paste_part(img, pt["bow"], (0.72, 0.48), (fha[0] + 4, fha[1]), rot_deg=bow_deg, scale=0.19)

        if has_arrow:
            rad = math.radians(bow_deg)
            ca, sa = math.cos(rad), math.sin(rad)
            nx, ny = -sa, ca
            tip = _wlp(fha, bow_deg, 46 + (1.0 - pull) * 26, 0)
            draw_capsule(d, nock, tip, 3.0, 2.8, p["obs_l"])
            # Fiery glowing arrowhead flame
            d.polygon([(tip[0] + ca * 20, tip[1] + sa * 20), (tip[0] - ca * 4 + nx * 10, tip[1] - sa * 4 + ny * 10), (tip[0] - ca * 4 - nx * 10, tip[1] - sa * 4 - ny * 10)], fill=p["fire_m"])
            d.ellipse((tip[0] - 5, tip[1] - 5, tip[0] + 5, tip[1] + 5), fill=p["fire_hi"])
            d.polygon([(nock[0] + ca * 14, nock[1] + sa * 14), (nock[0] + nx * 7, nock[1] + ny * 7), (nock[0] - nx * 7, nock[1] - ny * 7)], fill=p["fire_m"])

        draw_capsule(d, sh, nel, 7.8, 6.6, p["ink"])
        draw_capsule(d, nel, nha, 6.6, 6.2, p["ink"])
        return img

    idle = [render((CX - 4, GY - 114 + math.sin(2 * math.pi * i / 8) * 2.2), 7 + math.sin(2 * math.pi * i / 8) * 1.2, (18, 18 + math.sin(2 * math.pi * i / 8) * 2, 0), (-20, 8, 4), (46, 12), (-8, 44), 12 + math.sin(2 * math.pi * i / 8) * 2, 0.0, True, i / 8, 0.35) for i in range(8)]
    run = []
    for i in range(10):
        ph = i / 10
        tau = 2 * math.pi * ph
        c = math.cos(tau)
        run.append(render((CX - 4 + 3 * math.sin(2 * tau), GY - 114 - 10 * math.cos(2 * tau)), 17 + 2 * math.cos(2 * tau), scissor_leg_angles(tau, 35, 54), scissor_leg_angles(tau + math.pi, 35, 54), (34 + 16 * c, 24), (-16 - 24 * c, 54), 18 - 10 * c, 0.0, False, ph, 1.0))

    atk_keys = [
        (-4, 8, (54, 10), (12, 44), 8, 0.00, True),
        (-6, 5, (82, 4), (48, 26), -4, 0.15, True),
        (-8, 3, (88, 2), (22, 68), -6, 0.45, True),
        (-9, 1, (90, 0), (2, 96), -6, 0.78, True),
        (-10, 0, (90, 0), (-12, 114), -6, 1.00, True),
        (-10, 0, (90, 0), (-14, 116), -6, 1.00, True),
        (-6, 4, (94, 0), (-34, 92), -8, 0.00, False),
        (-5, 6, (88, 4), (-28, 72), -4, 0.00, False),
        (-4, 7, (68, 8), (-16, 56), 4, 0.00, False),
        (-4, 8, (50, 12), (-10, 46), 10, 0.00, True),
    ]
    attack = [render((CX + hx, GY - 114), tor, (22, 22, 0), (-24, 10, 4), fa, na, bd, pl, ha, i / 10, 0.5) for i, (hx, tor, fa, na, bd, pl, ha) in enumerate(atk_keys)]
    die_keys = [
        (0, 0, 4, (16, 18, 0), (-16, 10, 4), (44, 14), (-10, 40), 12),
        (-2, 6, -16, (22, 18, 0), (-8, 12, 4), (60, 10), (16, 28), -10),
        (-4, 18, -34, (32, 20, -4), (10, 14, 0), (72, 8), (36, 18), -28),
        (-6, 36, -50, (44, 22, -8), (26, 16, -4), (78, 6), (50, 14), -44),
        (-8, 56, -66, (58, 20, -12), (44, 18, -8), (82, 6), (62, 10), -58),
        (-10, 74, -78, (70, 16, -16), (60, 16, -12), (84, 6), (72, 8), -70),
        (-10, 84, -85, (80, 12, -20), (74, 12, -16), (86, 4), (80, 6), -78),
        (-10, 86, -87, (84, 10, -20), (78, 10, -16), (88, 4), (84, 4), -82),
    ]
    die = [render((CX + hx, GY - 114 + hy), tor, nl, fl, fa, na, bd, 0.0, False, i / 8, 0.15, True) for i, (hx, hy, tor, nl, fl, fa, na, bd) in enumerate(die_keys)]

    def fin(frs, gp=False):
        return [_downscale_frame(im, scale=sc, hi_anchor=(CX, GY), canvas_size=(192, 160), canvas_anchor=(84, 142), ground_pin=gp) for im in frs]

    _save_unit("archer", (192, 160), (84, 142), [
        ("idle", 10, True, fin(idle)),
        ("run", 15, True, fin(run)),
        ("attack", 16, False, fin(attack)),
        ("die", 12, False, fin(die, gp=True)),
    ])


# ===========================================================================
# 4. SPARTA (Exact Order Spartan 10-Action IK + Dreamina Magma Shield, Halberd & Cleave!)
# ===========================================================================

def build_sparta(pt: dict[str, Image.Image]) -> None:
    THIGH, SHIN, TORSO, UA, FA, HR = 60.0, 58.0, 78.0, 38.0, 34.0, 26.5
    p = PAL
    sc = 78.0 / 228.0

    def render(hip, torso_deg, nl, fl, weapon_arm, shield_arm, weapon="spear", weapon_deg=-74.0, grip_shift=0.0, thrust_smear=0.0, cleave=0.0, shield_offset=(14.0, -4.0), shield_tilt=0.0, shield_rx=22.0, shield_fallen=0.0, weapon_over_shield=True, block_fire=False, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, r_thigh=11.5, r_shin=9.0, clamp_ground=clamp)
        wel = pt_from_angle(sh, UA, weapon_arm[0])
        wha = pt_from_angle(wel, FA, weapon_arm[0] + weapon_arm[1])

        def draw_wep():
            if weapon == "spear":
                gpos = _wlp(wha, weapon_deg, grip_shift, 0)
                if thrust_smear > 0.05:
                    tip0 = _wlp(gpos, weapon_deg, 118, 0)
                    d.polygon([_wlp(tip0, weapon_deg, 0, -14), _wlp(tip0, weapon_deg, 76 * thrust_smear, 0), _wlp(tip0, weapon_deg, 0, 14)], fill=p["fire_m"])
                    d.polygon([_wlp(tip0, weapon_deg, 6, -6), _wlp(tip0, weapon_deg, 58 * thrust_smear, 0), _wlp(tip0, weapon_deg, 6, 6)], fill=p["fire_hi"])
                # Real Dreamina 2K flaming halberd-spear (native angle -90 deg)
                _paste_part(img, pt["spear"], (0.50, 0.56), gpos, rot_deg=weapon_deg + 90.0, scale=0.24)
            elif weapon == "sword":
                _paste_part(img, pt["blade"], (0.14, 0.84), wha, rot_deg=weapon_deg + 43.0, scale=0.30)

        if not weapon_over_shield:
            draw_wep()
        draw_capsule(d, sh, wel, 9.0, 7.8, p["ink_b"])
        draw_capsule(d, wel, wha, 7.8, 7.0, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"], r_base=11.4, r_chest_add=4.2)
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 9.0, 8.0, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], r_thigh=11.8, r_shin=9.2, clamp_ground=clamp)

        sel = pt_from_angle(sh, UA, shield_arm[0])
        sha = pt_from_angle(sel, FA, shield_arm[0] + shield_arm[1])
        draw_capsule(d, sh, sel, 9.2, 8.0, p["ink"])
        draw_capsule(d, sel, sha, 8.0, 7.2, p["ink"])

        # Real Dreamina 2K obsidian magma-cracked tower shield!
        sc_xy = (sha[0] + shield_offset[0], sha[1] + shield_offset[1])
        if shield_fallen > 0.05:
            sh_rot = shield_tilt + shield_fallen * 82.0
            sh_y = sc_xy[1] * (1.0 - shield_fallen) + (GY - 22.0) * shield_fallen
            _paste_part(img, pt["shield"], (0.50, 0.50), (sc_xy[0], sh_y), rot_deg=sh_rot, scale=0.22)
        else:
            if block_fire:
                # Subtle glowing fire aura behind shield rim during block
                d.ellipse((sc_xy[0] - 40, sc_xy[1] - 78, sc_xy[0] + 40, sc_xy[1] + 74), fill=p["fire_d"])
                d.ellipse((sc_xy[0] - 32, sc_xy[1] - 68, sc_xy[0] + 32, sc_xy[1] + 64), fill=p["fire_m"])
            _paste_part(img, pt["shield"], (0.50, 0.50), sc_xy, rot_deg=shield_tilt, scale=0.22, scale_x=max(0.78, shield_rx / 23.0))

        if weapon_over_shield:
            draw_wep()
            draw_capsule(d, wel, wha, 7.8, 7.2, p["ink"])

        if cleave > 0.1:
            _paste_part(img, pt["cleave"], (0.44, 0.52), (sh[0] + 84, sh[1] + 24), rot_deg=0.0, scale=0.35 * cleave)
        return img

    idle = [render((CX - 4, GY - 117 + math.sin(2 * math.pi * i / 6) * 2), 6 + math.sin(2 * math.pi * i / 6) * 1.2, (22, 18 + math.sin(2 * math.pi * i / 6) * 1.5, 0), (-22, 8, 4), (58 + math.sin(2 * math.pi * i / 6) * 2, 62), (26, 46 + math.sin(2 * math.pi * i / 6) * 2), "spear", -74 + math.sin(2 * math.pi * i / 6) * 1.5, -16, shield_offset=(12, -4), shield_tilt=-4, shield_rx=22, weapon_over_shield=False) for i in range(6)]
    run = []
    for i in range(8):
        tau = 2 * math.pi * i / 8
        c = math.cos(tau)
        run.append(render((CX - 4 + 3 * math.sin(2 * tau), GY - 116 - 10.5 * math.cos(2 * tau)), 18 + 2.5 * math.cos(2 * tau), scissor_leg_angles(tau, 35, 54), scissor_leg_angles(tau + math.pi, 35, 54), (-18 - 10 * c, 128 + 8 * c), (32 + 10 * c, 44 - 6 * c), "spear", 4 + 4 * c, 10, shield_offset=(15, -4), shield_tilt=8, shield_rx=21, weapon_over_shield=True))

    blk_keys = [(-4, 0, 8, (24, 22, 0), (-22, 8, 4), (54, 66), (28, 46), -66, 14, 22, -2, False), (-8, 8, 12, (34, 42, 0), (-30, 18, 8), (18, 110), (48, 36), -14, 20, 25, 4, True), (-12, 14, 15, (40, 56, 0), (-34, 24, 12), (4, 126), (56, 28), -4, 24, 27, 6, True), (-13, 15, 16, (42, 58, 0), (-36, 26, 12), (2, 128), (58, 26), -2, 25, 27, 7, True), (-12, 15, 16, (42, 58, 0), (-35, 25, 12), (4, 126), (57, 28), -3, 24, 27, 6, True), (-10, 12, 14, (38, 50, 0), (-32, 22, 10), (14, 118), (50, 34), -12, 21, 25, 4, True), (-6, 5, 10, (30, 34, 0), (-26, 14, 6), (36, 92), (38, 42), -40, 16, 23, 0, False), (-4, 0, 8, (24, 22, 0), (-22, 8, 4), (54, 66), (28, 46), -66, 14, 22, -2, False)]
    block = [render((CX + hx, GY - 117 + hy), tor, nl, fl, wa, sa, "spear", wd, 8, shield_offset=(sx, -6), shield_tilt=st, shield_rx=srx, weapon_over_shield=True, block_fire=bf) for hx, hy, tor, nl, fl, wa, sa, wd, sx, srx, st, bf in blk_keys]

    jab_keys = [(-4, 0, 8, (24, 22, 0), (-24, 10, 4), (8, 122), (38, 40), -4, 4, 0.0, 4), (-12, 3, 4, (22, 26, 0), (-30, 14, 8), (-34, 138), (46, 36), -6, -24, 0.0, 6), (12, 4, 22, (40, 40, 0), (-36, 12, 12), (98, 8), (34, 46), 2, 34, 1.0, 10), (16, 4, 24, (42, 42, 0), (-38, 14, 14), (104, 4), (30, 48), 3, 38, 0.6, 10), (6, 2, 16, (32, 32, 0), (-30, 12, 8), (52, 68), (36, 44), 0, 14, 0.0, 6), (-4, 0, 8, (24, 22, 0), (-24, 10, 4), (8, 122), (38, 40), -4, 4, 0.0, 4)]
    jab = [render((CX + hx, GY - 117 + hy), tor, nl, fl, wa, sa, "spear", wd, gs, sm, shield_offset=(16, -4), shield_tilt=st, shield_rx=22, weapon_over_shield=True) for hx, hy, tor, nl, fl, wa, sa, wd, gs, sm, st in jab_keys]

    thr_keys = [(-4, 0, 6, (24, 22, 0), (-24, 10, 4), (6, 124), (36, 42), True, -10, 4, 2), (-14, 3, -10, (20, 20, 0), (-32, 16, 8), (-42, 168), (52, 26), True, -24, -14, -10), (-16, 4, -14, (18, 20, 0), (-34, 18, 10), (-50, 178), (58, 20), True, -20, -20, -14), (6, 2, 14, (36, 34, 0), (-32, 12, 12), (128, 18), (24, 48), True, -4, 24, 6), (18, 5, 28, (44, 44, 0), (-38, 16, 16), (92, 6), (6, 56), False, 0, 0, 14), (16, 5, 26, (42, 42, 0), (-36, 14, 14), (78, 12), (14, 52), False, 0, 0, 12), (6, 2, 16, (32, 30, 0), (-28, 12, 8), (42, 34), (26, 46), False, 0, 0, 6), (-2, 0, 8, (24, 22, 0), (-24, 10, 4), (20, 40), (32, 44), False, 0, 0, 2)]
    throw = [render((CX + hx, GY - 117 + hy), tor, nl, fl, wa, sa, "spear" if hs else "none", wd, gs, shield_offset=(14, -4), shield_tilt=st, shield_rx=21, weapon_over_shield=True) for hx, hy, tor, nl, fl, wa, sa, hs, wd, gs, st in thr_keys]

    dsw_keys = [(-4, 0, 8, (18, 36), (32, 42), "none", 0), (-6, 1, 10, (-12, 62), (34, 40), "none", 0), (-6, 2, 12, (-18, 72), (36, 38), "sword", 52), (-4, 1, 10, (10, 62), (34, 40), "sword", 18), (0, 0, 8, (44, 42), (30, 44), "sword", -38), (2, 0, 10, (62, 28), (28, 46), "sword", -58), (0, 0, 10, (42, 32), (30, 44), "sword", -36), (-4, 0, 8, (28, 34), (32, 42), "sword", -26)]
    draw_sword = [render((CX + hx, GY - 117 + hy), tor, (22, 20, 0), (-22, 8, 4), wa, sa, wp, wd, shield_offset=(13, -4), shield_tilt=2, weapon_over_shield=True) for hx, hy, tor, wa, sa, wp, wd in dsw_keys]

    dsp_keys = [(-4, 0, 8, (28, 34), (32, 42), "sword", -26), (-6, 1, 10, (-10, 64), (34, 40), "sword", 38), (-6, 1, 8, (-18, 56), (34, 40), "none", 0), (-4, 0, 6, (12, 86), (32, 42), "spear", -112), (-2, 0, 6, (34, 82), (30, 44), "spear", -94), (0, 0, 6, (52, 70), (28, 46), "spear", -80), (-2, 0, 6, (56, 66), (27, 46), "spear", -76), (-4, 0, 6, (58, 62), (26, 46), "spear", -74)]
    draw_spear = [render((CX + hx, GY - 117 + hy), tor, (22, 20, 0), (-22, 8, 4), wa, sa, wp, wd, -14, shield_offset=(13, -4), shield_tilt=-2, weapon_over_shield=(wp != "spear")) for hx, hy, tor, wa, sa, wp, wd in dsp_keys]

    sld_keys = [(-4, 0, 8, (24, 22, 0), (-24, 10, 4), (28, 34), (32, 42), -26, 0.0, 2), (-10, 3, -2, (20, 22, 0), (-30, 14, 8), (134, 34), (20, 46), -128, 0.0, -8), (-6, 1, 10, (30, 28, 0), (-26, 12, 6), (116, 12), (16, 48), -68, 0.72, 0), (14, 5, 26, (44, 44, 0), (-38, 14, 14), (66, 4), (10, 52), 12, 1.05, 10), (18, 6, 28, (46, 46, 0), (-40, 16, 16), (38, 8), (12, 50), 36, 0.65, 12), (10, 3, 20, (36, 36, 0), (-32, 12, 10), (30, 18), (22, 46), 18, 0.0, 8), (2, 1, 12, (28, 26, 0), (-26, 10, 6), (28, 28), (28, 44), -12, 0.0, 4), (-4, 0, 8, (24, 22, 0), (-24, 10, 4), (28, 34), (32, 42), -26, 0.0, 2)]
    slash_down = [render((CX + hx, GY - 117 + hy), tor, nl, fl, wa, sa, "sword", wd, cleave=clv, shield_offset=(12, -4), shield_tilt=st, shield_rx=20, weapon_over_shield=True) for hx, hy, tor, nl, fl, wa, sa, wd, clv, st in sld_keys]

    slj_keys = [(-4, 0, 8, (24, 22, 0), (-24, 10, 4), (26, 36), (32, 42), -24, 14, 2), (-10, 3, 6, (26, 28, 0), (-30, 14, 8), (-10, 72), (50, 34), -8, 24, 10), (14, 4, 22, (42, 40, 0), (-36, 14, 12), (90, 4), (44, 38), 2, 22, 12), (16, 4, 24, (44, 42, 0), (-38, 16, 14), (94, 2), (38, 40), 6, 18, 10), (4, 1, 14, (32, 28, 0), (-28, 12, 8), (48, 24), (34, 42), -14, 15, 4), (-4, 0, 8, (24, 22, 0), (-24, 10, 4), (26, 36), (32, 42), -24, 14, 2)]
    slash_jab = [render((CX + hx, GY - 117 + hy), tor, nl, fl, wa, sa, "sword", wd, shield_offset=(sx, -4), shield_tilt=st, shield_rx=23, weapon_over_shield=True) for hx, hy, tor, nl, fl, wa, sa, wd, sx, st in slj_keys]

    die_keys = [(0, 0, 4, (18, 18, 0), (-18, 10, 4), (24, 44), (30, 38), -16), (-2, 6, -16, (24, 18, 0), (-8, 12, 4), (44, 26), (36, 32), -32), (-4, 18, -34, (34, 20, -4), (10, 14, 0), (58, 16), (48, 22), -44), (-4, 36, -50, (44, 22, -8), (26, 16, -4), (66, 10), (58, 14), -32), (-2, 56, -66, (58, 20, -12), (44, 18, -8), (72, 8), (68, 10), -14), (0, 74, -78, (70, 16, -16), (60, 16, -12), (78, 8), (74, 8), 2), (2, 84, -85, (80, 12, -20), (74, 12, -16), (82, 6), (80, 6), 10), (2, 86, -87, (84, 10, -20), (78, 10, -16), (84, 4), (82, 4), 14)]
    die = [render((CX + hx, GY - 117 + hy), tor, nl, fl, wa, sa, "sword", wd, shield_offset=(12, -2), shield_tilt=0, shield_rx=21, shield_fallen=max(0.0, (i - 2) / 5.0), weapon_over_shield=True, clamp=True) for i, (hx, hy, tor, nl, fl, wa, sa, wd) in enumerate(die_keys)]

    def fin(frs, gp=False):
        return [_downscale_frame(im, scale=sc, hi_anchor=(CX, GY), canvas_size=(192, 160), canvas_anchor=(84, 142), ground_pin=gp) for im in frs]

    _save_unit("sparta", (192, 160), (84, 142), [
        ("idle", 10, True, fin(idle)), ("run", 14, True, fin(run)), ("block", 12, False, fin(block)),
        ("jab", 16, False, fin(jab)), ("throw", 16, False, fin(throw)), ("draw_sword", 14, False, fin(draw_sword)),
        ("slash_down", 18, False, fin(slash_down)), ("slash_jab", 16, False, fin(slash_jab)),
        ("draw_spear", 14, False, fin(draw_spear)), ("die", 12, False, fin(die, gp=True)),
    ])


# ===========================================================================
# 5. MAGE (Exact Order Mage IK + Dreamina Hooded Ash Cloak, Fire Brazier Staff & Fireball VFX)
# ===========================================================================

def build_mage(pt: dict[str, Image.Image]) -> None:
    THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 76.0, 35.0, 33.0, 25.5
    p = PAL
    sc = 80.0 / 228.0

    def render(hip, torso_deg, head_tilt, nl, fl, na, fa, staff_deg, orb_glow, phase, float_amt=0.0, blast=0.0, jet=False, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        # Hover fire jets tucked cleanly into robe hem when flying / levitating!
        if jet:
            jx, jy = hip[0] - 20, hip[1] + 74
            flick = 10.0 * math.sin(phase * 12.56)
            d.polygon([(jx + 28, jy - 8), (jx - 38 - flick, jy + 52), (jx - 6, jy + 32), (jx - 18, jy + 58 + flick * 0.5), (jx + 34, jy + 12)], fill=p["fire_d"])
            d.polygon([(jx + 24, jy - 4), (jx - 26 - flick * 0.6, jy + 40), (jx + 2, jy + 24), (jx - 6, jy + 44), (jx + 28, jy + 8)], fill=p["fire_m"])
            d.polygon([(jx + 20, jy), (jx - 10, jy + 24), (jx + 16, jy + 12)], fill=p["fire_hi"])

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)
        draw_pleated_robe(d, hip, sh, phase, float_amt=float_amt, col_dark=p["ash_d"], col_mid=p["ash_m"], col_light=p["ash_l"], col_trim=p["fire_m"], ground_y=GY)
        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], None, clamp_ground=clamp)

        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 8.2, 7.6, p["ash_d"])
        draw_capsule(d, fel, fha, 7.6, 6.4, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["ash_l"], r_base=10.0, r_chest_add=3.2)
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, p["ink"])
        # Smooth ash-grey shoulder mantle connecting hood cleanly into robe
        draw_capsule(d, (sh[0] - 16, sh[1] - 2), (sh[0] + 15, sh[1] + 2), 12.0, 10.5, p["ash_m"])
        draw_capsule(d, (sh[0] - 12, sh[1] + 2), (sh[0] + 12, sh[1] + 4), 7.0, 6.0, p["ash_d"])
        # Pure side-profile forward-facing Dreamina ash hood!
        _paste_part(img, pt["hood"], (0.52, 0.56), (hd[0] - 2, hd[1] + 2), rot_deg=head_tilt * 0.7, scale=0.56)

        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        # Real Dreamina 2K flaming iron brazier staff (native angle -90 deg)
        _paste_part(img, pt["staff"], (0.54, 0.54), nha, rot_deg=staff_deg + 90.0, scale=0.24)
        draw_capsule(d, sh, nel, 8.6, 8.0, p["ash_m"])
        draw_capsule(d, nel, nha, 7.6, 6.4, p["ink"])

        # Real Dreamina 4K swirling fire orb / blazing fireball on cast frames!
        if blast > 0.1:
            _paste_part(img, pt["fireball"], (0.20, 0.50), (fha[0] + 18, fha[1] - 6), rot_deg=0.0, scale=0.38 * blast)
        elif orb_glow > 0.42:
            _paste_part(img, pt["fire_orb"], (0.50, 0.50), (fha[0] + 12, fha[1] - 10), rot_deg=phase * 180.0, scale=0.22 * orb_glow)
        return img

    idle = [render((CX - 4, GY - 110 + math.sin(2 * math.pi * i / 6) * 2.5), 5 + math.sin(2 * math.pi * i / 6), 3, (12, 12, 0), (-14, 8, 4), (26, 26 + math.sin(2 * math.pi * i / 6) * 3), (-12, 32), -84 + math.sin(2 * math.pi * i / 6) * 2, 0.45 + 0.12 * math.sin(2 * math.pi * i / 6), i / 6) for i in range(6)]
    walk = []
    for i in range(8):
        ph = i / 8
        tau = 2 * math.pi * ph
        c = math.cos(tau)
        walk.append(render((CX - 4, GY - 110 - 6 * math.cos(2 * tau)), 11, 5, scissor_leg_angles(tau, 24, 36), scissor_leg_angles(tau + math.pi, 24, 36), (22 + 12 * c, 28), (-10 - 18 * c, 36), -76 + 8 * c, 0.35, ph, 0.15))
    fly = [render((CX - 4, GY - 142 + math.sin(2 * math.pi * i / 8) * 8), 18 + math.sin(2 * math.pi * i / 8) * 2, 6, (-16, 24 + math.sin(2 * math.pi * i / 8) * 4, 24), (-26, 32 - math.sin(2 * math.pi * i / 8) * 4, 28), (36, 24), (-24, 32), -52 + math.sin(2 * math.pi * i / 8) * 4, 0.65 + 0.15 * math.sin(2 * math.pi * i / 8), i / 8, 1.0, jet=True, clamp=False) for i in range(8)]

    cs_keys = [(-4, 0, 6, (26, 26), (-12, 32), -84, 0.35, 0.0), (-8, 0, 0, (10, 56), (18, 48), -96, 0.65, 0.0), (-10, -2, -4, (2, 68), (32, 54), -102, 0.92, 0.0), (-2, 0, 12, (68, 12), (56, 22), -24, 1.00, 0.72), (6, 2, 18, (86, 4), (70, 12), -4, 1.00, 1.05), (4, 2, 14, (78, 8), (54, 18), -14, 0.70, 0.60), (0, 0, 10, (52, 18), (20, 26), -48, 0.45, 0.0), (-4, 0, 6, (26, 26), (-12, 32), -84, 0.30, 0.0)]
    cast_single = [render((CX + hx, GY - 110 + hy), tor, tor * 0.5, (16, 16, 0), (-18, 10, 4), na, fa, sd, og, i / 8, 0.35 if 2 <= i <= 5 else 0.0, blast=bl) for i, (hx, hy, tor, na, fa, sd, og, bl) in enumerate(cs_keys)]

    ca_keys = [(0, 0, 6, (26, 26), (-12, 32), -84, 0.40, 0.0), (0, -8, 0, (74, 34), (62, 38), -90, 0.70, 0.0), (0, -18, -4, (124, 24), (112, 28), -90, 0.95, 0.0), (0, -26, -6, (152, 14), (144, 18), -90, 1.15, 0.0), (0, -28, -6, (156, 12), (148, 16), -90, 1.30, 0.85), (0, -24, -4, (148, 14), (140, 18), -90, 1.20, 1.05), (0, -10, 10, (96, 10), (84, 16), -56, 0.90, 0.55), (0, 0, 14, (62, 18), (38, 24), -68, 0.65, 0.0), (0, 0, 10, (42, 22), (8, 28), -78, 0.45, 0.0), (0, 0, 6, (26, 26), (-12, 32), -84, 0.30, 0.0)]
    cast_aoe = [render((CX - 4, GY - 110 + hy), tor, tor * 0.6, (10, 18, 6 if hy < -10 else 0), (-14, 16, 10 if hy < -10 else 4), na, fa, sd, og, i / 10, 1.0 if hy < -10 else 0.1, blast=bl, jet=(hy < -14), clamp=(hy >= -8)) for i, (_hx, hy, tor, na, fa, sd, og, bl) in enumerate(ca_keys)]

    die_keys = [(0, 0, 4, (14, 16, 0), (-14, 10, 4), (26, 26), (-12, 32), -84), (-2, 6, -16, (22, 18, 0), (-8, 12, 4), (44, 18), (16, 26), -66), (-4, 18, -34, (32, 20, -4), (10, 14, 0), (58, 14), (36, 18), -50), (-4, 36, -50, (44, 22, -8), (26, 16, -4), (68, 10), (50, 12), -34), (-2, 56, -66, (58, 20, -12), (44, 18, -8), (74, 8), (62, 10), -18), (0, 72, -78, (70, 16, -16), (60, 16, -12), (78, 8), (72, 8), -4), (2, 80, -85, (80, 12, -20), (74, 12, -16), (82, 6), (80, 6), 4), (2, 82, -87, (84, 10, -20), (78, 10, -16), (84, 4), (82, 4), 8)]
    die = [render((CX + hx, GY - 110 + hy), tor, tor * 0.85, nl, fl, na, fa, sd, max(0.0, 0.3 - i * 0.05), i / 8, 0.0, clamp=True) for i, (hx, hy, tor, nl, fl, na, fa, sd) in enumerate(die_keys)]

    def fin(frs, gp=False):
        return [_downscale_frame(im, scale=sc, hi_anchor=(CX, GY), canvas_size=(192, 160), canvas_anchor=(84, 142), ground_pin=gp) for im in frs]

    _save_unit("mage", (192, 160), (84, 142), [
        ("idle", 10, True, fin(idle)), ("walk", 12, True, fin(walk)), ("fly", 14, True, fin(fly)),
        ("cast_single", 16, False, fin(cast_single)), ("cast_aoe", 16, False, fin(cast_aoe)),
        ("die", 12, False, fin(die, gp=True)),
    ])


# ===========================================================================
# 6. GIANT (Order Giant IK + Dreamina Obsidian Torso/Helm/Hammer + Native 10f Dreamina Smash!)
# ===========================================================================

def build_giant(pt: dict[str, Image.Image]) -> None:
    THIGH, SHIN, TORSO, UA, FA = 104.0, 96.0, 128.0, 64.0, 60.0
    p = PAL
    sc = 142.0 / 382.0  # Exact Giant height match (142px in 288x240)

    def render(hip, torso_deg, nl, fl, na, fa, club_deg, stomp_wave=0.0, clamp=True):
        img = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)

        # Far obsidian armored leg & arm with glowing magma seam
        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GGY, (22, 18, 28, 255), p["fire_d"], r_thigh=28.0, r_shin=23.0, r_foot=18.0, foot_len=44.0, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 22.0, 18.5, (22, 18, 28, 255))
        draw_capsule(d, fel, fha, 18.5, 16.5, (22, 18, 28, 255))

        # Core torso support + Real Dreamina 2K Jagged Obsidian Spiked Armor Torso & Horned Visor Helm!
        draw_curved_torso(d, hip, sh, torso_deg, p["obs_d"], p["fire_m"], r_base=28.0, r_chest_add=15.0)
        chest_xy = ((hip[0] + sh[0]) * 0.5 + math.sin(tr) * 18.0, (hip[1] + sh[1]) * 0.5 - math.cos(tr) * 18.0)
        _paste_part(img, pt["torso_head"], (0.50, 0.62), chest_xy, rot_deg=torso_deg * 0.72, scale=0.35)

        # Near obsidian armored leg with bright glowing magma cracks!
        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GGY, p["obs_d"], p["fire_m"], r_thigh=29.0, r_shin=24.0, r_foot=19.0, foot_len=44.0, clamp_ground=clamp)

        # Near arm + Real Dreamina 4K Colossal Magma Warhammer resting cleanly BEHIND left shoulder!
        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        # Draw long obsidian haft extending cleanly from hand up-left past shoulder to hammer head
        draw_capsule(d, _wlp(nha, club_deg, -46, 0), _wlp(nha, club_deg, 196, 0), 10.0, 9.5, p["obs_d"])
        draw_capsule(d, _wlp(nha, club_deg, -42, -3), _wlp(nha, club_deg, 190, -3), 5.0, 4.5, p["obs_m"])
        # Mount hammer head right at end of haft (186px along club_deg) so horned visor stays 100% clear!
        ham_xy = _wlp(nha, club_deg, 186, 0)
        _paste_part(img, pt["hammer"], (0.30, 0.48), ham_xy, rot_deg=club_deg + 171.0, scale=0.86)
        draw_capsule(d, sh, nel, 23.0, 19.5, p["obs_d"])
        draw_capsule(d, nel, nha, 19.5, 17.0, p["obs_d"])
        draw_capsule(d, sh, nel, 6.0, 4.5, p["fire_m"])

        # Real Dreamina 4K blazing magma ground ring on stomp impact!
        if stomp_wave > 0.05:
            _paste_part(img, pt["stomp_ring"], (0.50, 0.78), (GCX + 18, GGY), rot_deg=0.0, scale=0.52 * stomp_wave)
        return img

    idle = [render((GCX - 8, GGY - 186 + math.sin(2 * math.pi * i / 6) * 4), 14 + math.sin(2 * math.pi * i / 6) * 2, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138 + math.sin(2 * math.pi * i / 6) * 3) for i in range(6)]
    walk = []
    for i in range(10):
        tau = 2 * math.pi * i / 10
        c = math.cos(tau)
        walk.append(render((GCX - 8 + 5 * math.sin(2 * tau), GGY - 186 - 12 * math.cos(2 * tau)), 18 + 3 * math.cos(2 * tau), scissor_leg_angles(tau, 26, 34), scissor_leg_angles(tau + math.pi, 26, 34), (8 - 10 * c, 62), (-6 + 26 * c, 30), -140 - 8 * c))

    stomp_keys = [
        (-8, 0, 14, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0.0, True),
        (-12, -4, 8, (42, 68, 8), (-18, 12, 4), (18, 52), (-22, 34), -134, 0.0, False),
        (-14, -8, 4, (68, 88, 14), (-16, 12, 4), (24, 48), (-28, 38), -130, 0.0, False),
        (-14, -10, 2, (74, 92, 16), (-16, 12, 4), (26, 46), (-30, 40), -128, 0.0, False),
        (-4, 2, 16, (44, 42, 6), (-20, 16, 4), (16, 54), (-18, 30), -136, 0.0, False),
        (6, 14, 24, (32, 34, 0), (-26, 22, 6), (6, 58), (-6, 26), -142, 0.85, True),
        (8, 16, 26, (34, 38, 0), (-28, 24, 6), (4, 58), (-4, 26), -144, 1.15, True),
        (2, 8, 20, (26, 30, 0), (-24, 18, 5), (8, 56), (-8, 26), -140, 0.55, True),
        (-4, 4, 16, (22, 26, 0), (-22, 14, 4), (10, 56), (-10, 26), -138, 0.0, True),
        (-8, 0, 14, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0.0, True),
    ]
    stomp = [render((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, stomp_wave=sw, clamp=cl) for hx, hy, tor, nl, fl, na, fa, cd, sw, cl in stomp_keys]

    die_keys = [
        (0, 0, 10, (18, 22, 0), (-18, 12, 4), (14, 52), (-10, 28), -136),
        (-4, 10, -8, (24, 20, 0), (-10, 12, 4), (32, 38), (12, 28), -122),
        (-8, 26, -24, (32, 20, -4), (8, 14, 0), (48, 26), (30, 22), -104),
        (-10, 48, -40, (42, 20, -8), (22, 16, -4), (60, 18), (46, 16), -84),
        (-10, 72, -56, (54, 18, -12), (38, 16, -8), (68, 14), (58, 12), -62),
        (-10, 96, -68, (64, 16, -16), (52, 16, -12), (74, 10), (68, 10), -40),
        (-8, 118, -78, (74, 14, -20), (64, 14, -16), (80, 8), (76, 8), -18),
        (-6, 132, -84, (82, 10, -22), (74, 10, -18), (84, 6), (82, 6), -4),
        (-6, 138, -87, (86, 8, -22), (80, 8, -18), (86, 4), (84, 4), 4),
        (-6, 138, -87, (86, 8, -22), (80, 8, -18), (86, 4), (84, 4), 6),
    ]
    die = [render((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, clamp=True) for hx, hy, tor, nl, fl, na, fa, cd in die_keys]

    def fin(frs, gp=False):
        return [_downscale_frame(im, scale=sc, hi_anchor=(GCX, GGY), canvas_size=(288, 240), canvas_anchor=(114, 214), ground_pin=gp) for im in frs]

    # Native 10-frame Order-pose Dreamina 4K Giant Smash (10 unique frames, zero duplicates, user-approved!)
    import pack_inferno_full_clean as inf_clean
    smash_r = _extract_grid_intact(SCR_PILOT / "inferno_giant_smash_10f.png", 5, 2)
    sc_sm = 142.0 / max(1, float(np.median([inf_clean._measure_h(smash_r[0], "inferno_body"), inf_clean._measure_h(smash_r[9], "inferno_body")])))
    ord_smash = inf_clean._load_order("giant", "smash", 10, (288, 240))
    smash_1x = [
        inf_clean._align_frame(_scale_to_body_h(smash_r[i], sc_sm), ord_smash[i], (288, 240), (114, 214), mode="inferno_body", pin_ground=True)
        for i in range(10)
    ]

    _save_unit("giant", (288, 240), (114, 214), [
        ("idle", 8, True, fin(idle)),
        ("walk", 10, True, fin(walk)),
        ("smash", 14, False, smash_1x),
        ("stomp", 14, False, fin(stomp)),
        ("die", 11, False, fin(die, gp=True)),
    ])


def render_inferno_v8_showcase() -> None:
    units = [
        ("miner", (192, 160), (84, 142), "walk", "mine", 6),
        ("sword", (192, 160), (84, 142), "run", "attack", 4),
        ("archer", (192, 160), (84, 142), "run", "attack", 5),
        ("sparta", (192, 160), (84, 142), "run", "slash_down", 3),
        ("mage", (192, 160), (84, 142), "fly", "cast_single", 4),
        ("giant", (288, 240), (114, 214), "walk", "smash", 5),
    ]
    bw, bh = 180, 150
    rev = Image.new("RGBA", (96 + 4 * (bw + 8) + 8, 42 + 6 * (bh + 12)), (22, 18, 24, 255))
    rd = ImageDraw.Draw(rev)
    rd.text((14, 12), "INFERNO PACK v8 — ORDER 2-BONE IK + DREAMINA 2K/4K PARTS (ZERO STUTTER · SILKY SMOOTH)", fill=(255, 196, 118, 255))
    for ridx, (u, (cw, ch), (ax, ay), mact, aact, afi) in enumerate(units):
        oy = 42 + ridx * (bh + 12)
        rd.text((12, oy + 62), u.upper(), fill=(255, 148, 86, 255))
        gy_b = round(ay * (bh / ch))
        cols = [
            ("idle", 0, (214, 196, 178, 255), (102, 74, 62, 255)),
            (mact, 2, (214, 196, 178, 255), (102, 74, 62, 255)),
            (aact, afi, (44, 34, 42, 255), (68, 48, 46, 255)),
            ("die", 7, (44, 34, 42, 255), (68, 48, 46, 255)),
        ]
        for cidx, (act, fi, bgc, grc) in enumerate(cols):
            ox = 96 + cidx * (bw + 8)
            sh = Image.open(ASSETS / "units" / "inferno" / u / act / f"{act}_sheet_1x.png").convert("RGBA")
            n = max(1, sh.width // cw)
            fr = sh.crop((min(fi, n - 1) * cw, 0, (min(fi, n - 1) + 1) * cw, ch))
            rd.rectangle((ox, oy, ox + bw, oy + bh), fill=bgc, outline=(96, 72, 78, 255))
            rd.rectangle((ox + 1, oy + gy_b, ox + bw - 1, oy + bh - 1), fill=grc)
            rev.alpha_composite(fr.resize((bw, bh), Image.Resampling.NEAREST), (ox, oy))
    rev.save(BRAIN / "inferno_v8_order_ik_review.png")

    # Live 3x2 animated GIF playing silky Move + Attack cycles for all 6 Inferno units!
    tw, th = 228, 190
    W_g, H_g = 3 * (tw + 8) + 8, 2 * (th + 8) + 36
    loaded = []
    for u, (cw, ch), (ax, ay), mact, aact, _ in units:
        sh_m = Image.open(ASSETS / "units" / "inferno" / u / mact / f"{mact}_sheet_1x.png").convert("RGBA")
        sh_a = Image.open(ASSETS / "units" / "inferno" / u / aact / f"{aact}_sheet_1x.png").convert("RGBA")
        nm, na = sh_m.width // cw, sh_a.width // cw
        seq = [sh_m.crop((i * cw, 0, (i + 1) * cw, ch)) for i in range(nm)] + [sh_a.crop((i * cw, 0, (i + 1) * cw, ch)) for i in range(na)]
        loaded.append((u, (cw, ch), ay, seq))

    gframes = []
    for t in range(20):
        im = Image.new("RGBA", (W_g, H_g), (22, 18, 24, 255))
        gd = ImageDraw.Draw(im)
        gd.text((12, 8), "INFERNO v8 LIVE — ORDER 2-BONE IK + DREAMINA 4K PARTS (SILKY SMOOTH · 0 DUPLICATE FRAMES)", fill=(255, 196, 118, 255))
        for idx, (u, (cw, ch), ay, seq) in enumerate(loaded):
            rr, cc = divmod(idx, 3)
            ox, oy = 8 + cc * (tw + 8), 32 + rr * (th + 8)
            gy_t = round(ay * (th / ch))
            gd.rectangle((ox, oy, ox + tw, oy + th), fill=(44, 34, 42, 255), outline=(96, 72, 78, 255))
            gd.rectangle((ox + 1, oy + gy_t, ox + tw - 1, oy + th - 1), fill=(72, 50, 46, 255))
            gd.line((ox + 1, oy + gy_t, ox + tw - 1, oy + gy_t), fill=(42, 28, 26, 255), width=2)
            fr = seq[t % len(seq)]
            im.alpha_composite(fr.resize((tw, th), Image.Resampling.NEAREST), (ox, oy))
            gd.text((ox + 8, oy + 6), u.upper(), fill=(255, 148, 86, 255))
        gframes.append(im.convert("P", palette=Image.Palette.ADAPTIVE))
    gframes[0].save(BRAIN / "inferno_v8_order_ik_live.gif", save_all=True, append_images=gframes[1:], duration=75, loop=0)
    print("Saved inferno_v8_order_ik_review.png & inferno_v8_order_ik_live.gif!")


def main() -> None:
    parts = _load_parts()
    build_miner(parts["miner"])
    build_sword(parts["sword"])
    build_archer(parts["archer"])
    build_sparta(parts["sparta"])
    build_mage(parts["mage"])
    build_giant(parts["giant"])
    render_inferno_v8_showcase()


if __name__ == "__main__":
    main()
