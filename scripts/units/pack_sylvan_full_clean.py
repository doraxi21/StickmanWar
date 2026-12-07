"""Clean 0-credit Dreamina 4K Intact-Component & Order-Trajectory Packager for the ENTIRE
Pack 3: SYLVAN EMERALD GUARD (all 6 units: miner, sword, archer, sparta, mage, giant — 35 actions).

Key guarantees across all 6 Sylvan units:
  1. Connected-component intact extraction per row -> ZERO clipped slash arcs, blasts, or clubs.
  2. VFX-excluding body core registration -> aligns every frame's torso/head X directly onto
     Order's exact reference trajectory (ZERO horizontal teleporting during wide attacks/casts/smashes!).
  3. Strict ground baseline pinning (AY=142 normal, AY=214 Giant) on all grounded actions including
     all 8/10 frames of `die` (ZERO floating in the sky!), while following Order's airborne arc on
     `sword/leap_attack`, `mage/fly`, and `mage/cast_aoe`.
  4. Upright body-height scaling per unit -> rock-solid consistent size across every action.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
BRAIN = Path(r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed")
SCR_SYLVAN = BRAIN / "scratch" / "dreamina_packs" / "sylvan"

sys.path.insert(0, str(ROOT / "scripts" / "units"))
import pack_sylvan_sword_clean as sw_clean  # noqa: E402
from pack_sylvan_sword_clean import (  # noqa: E402
    _despill_1x,
    _extract_grid_intact,
    _rotate_grounded,
    _scale_to_body_h,
)


def _body_mask(im: Image.Image, mode: str) -> np.ndarray:
    arr = np.array(im.convert("RGBA"))
    fg = arr[:, :, 3] > 100
    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    if mode == "dark":
        m = fg & (r < 58) & (g < 58) & (b < 64)
        return m if np.any(m) else fg
    # sylvan_body: exclude bright glowing emerald energy arcs & white-green flash cores
    is_vfx = (g > 168) & ((g - r > 42) | ((r > 155) & (b > 155)))
    m = fg & (~is_vfx)
    return m if np.any(m) else fg


def _measure_h(im: Image.Image, mode: str) -> int:
    m = _body_mask(im, mode)
    ys = np.where(m)[0]
    return int(np.max(ys) - np.min(ys) + 1) if len(ys) > 0 else im.height


def _anchor_xy(im: Image.Image, mode: str) -> tuple[int, int]:
    m = _body_mask(im, mode)
    ys, xs = np.where(m)
    if len(xs) == 0:
        return im.width // 2, im.height
    y0, y1 = int(np.min(ys)), int(np.max(ys))
    upper = m.copy()
    upper[y0 + max(8, int((y1 - y0) * 0.52)):, :] = False
    uxs = np.where(upper)[1]
    cx = int(np.median(uxs)) if len(uxs) > 0 else int(np.median(xs))
    fy = y1 + 1
    return cx, fy


def _align_frame(
    down: Image.Image,
    order_fr: Image.Image,
    cell: tuple[int, int],
    anchor: tuple[int, int],
    *,
    mode: str,
    pin_ground: bool = True,
    y_bias: int = 0,
) -> Image.Image:
    cw, ch = cell
    ax, ay = anchor
    # Order reference is always dark stickman body
    ord_cx, ord_fy = _anchor_xy(order_fr, "dark")
    src_cx, src_fy = _anchor_xy(down, mode)
    ox = ord_cx - src_cx
    oy = (ay - src_fy + y_bias) if pin_ground else (ord_fy - src_fy + y_bias)
    ox = max(2, min(cw - down.width - 2, ox))
    oy = max(2, min(ch - down.height - 2, oy))
    fr = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fr.alpha_composite(down, (ox, oy))
    return fr


def _load_order(unit: str, act: str, n: int, cell: tuple[int, int]) -> list[Image.Image]:
    cw, ch = cell
    sh = Image.open(ASSETS / "units" / "order" / unit / act / f"{act}_sheet_1x.png").convert("RGBA")
    return [sh.crop((i * cw, 0, (i + 1) * cw, ch)) for i in range(n)]


def _build_grounded_die(
    die4_raw: list[Image.Image],
    scale: float,
    order_die: list[Image.Image],
    cell: tuple[int, int],
    anchor: tuple[int, int],
    mode: str,
    target_n: int,
) -> list[Image.Image]:
    cw, ch = cell
    _, ay = anchor
    d0 = _scale_to_body_h(die4_raw[0], scale)
    d1 = _scale_to_body_h(die4_raw[1], scale)
    d2 = _scale_to_body_h(die4_raw[2], scale)
    d3 = _scale_to_body_h(die4_raw[3], scale)
    if target_n == 10:
        seq = [d0, _rotate_grounded(d0, 12), d1, _rotate_grounded(d1, 14), d2, _rotate_grounded(d2, 10), d3, d3, d3, d3]
    else:
        seq = [d0, _rotate_grounded(d0, 14), d1, _rotate_grounded(d1, 16), d2, _rotate_grounded(d2, 10), d3, d3]
    out: list[Image.Image] = []
    for i, dim in enumerate(seq[:target_n]):
        bb = dim.getbbox()
        crop = dim.crop(bb) if bb else dim
        ord_cx, _ = _anchor_xy(order_die[i], "dark")
        src_cx, _ = _anchor_xy(crop, mode)
        ox = max(2, min(cw - crop.width - 2, ord_cx - src_cx))
        oy = max(2, min(ch - crop.height - 2, ay - crop.height))
        fr = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        fr.alpha_composite(crop, (ox, oy))
        out.append(fr)
    return out


def _save_unit(
    unit: str,
    cell: tuple[int, int],
    anchor: tuple[int, int],
    actions: list[tuple[str, int, bool, list[Image.Image]]],
) -> None:
    cw, ch = cell
    ax, ay = anchor
    out_root = ASSETS / "units" / "sylvan" / unit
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
        "pack": "sylvan",
        "unit": unit,
        "version": "v7_dreamina_order_pose",
        "art_source": "dreamina_seedream_5.5_order_pose",
        "canvas": [cw, ch],
        "actions": m_acts,
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[sylvan/{unit}] Cleanly packed {len(actions)} intact Order-locked Dreamina actions!")


def pack_miner() -> None:
    cell, anchor, mode, th = (192, 160), (84, 142), "dark", 72
    walk_r = _extract_grid_intact(SCR_SYLVAN / "miner" / "walk_sheet_raw.png", 4, 2)
    mine_r = _extract_grid_intact(SCR_SYLVAN / "miner" / "mine_sheet_raw.png", 4, 2)
    id_r = _extract_grid_intact(SCR_SYLVAN / "miner" / "idle_die_sheet_raw.png", 4, 2)
    sc_w = th / max(1, float(np.median([_measure_h(im, mode) for im in walk_r])))
    sc_m = th / max(1, _measure_h(mine_r[0], mode))
    sc_i = th / max(1, _measure_h(id_r[0], mode))

    ord_idle = _load_order("miner", "idle", 6, cell)
    ord_walk = _load_order("miner", "walk", 10, cell)
    ord_mine = _load_order("miner", "mine", 10, cell)
    ord_die = _load_order("miner", "die", 8, cell)

    idle = [_align_frame(_scale_to_body_h(id_r[idx], sc_i), ord_idle[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 2, 3, 2, 1])]
    walk = [_align_frame(_scale_to_body_h(walk_r[idx], sc_w), ord_walk[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 2, 3, 3, 4, 5, 6, 7, 7])]
    mine = [_align_frame(_scale_to_body_h(mine_r[idx], sc_m), ord_mine[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 2, 2, 3, 4, 4, 5, 6, 7])]
    die = _build_grounded_die(id_r[4:8], sc_i, ord_die, cell, anchor, mode, 8)
    _save_unit("miner", cell, anchor, [("idle", 10, True, idle), ("walk", 14, True, walk), ("mine", 14, True, mine), ("die", 12, False, die)])


def pack_archer() -> None:
    cell, anchor, mode, th = (192, 160), (84, 142), "dark", 75
    run_r = _extract_grid_intact(SCR_SYLVAN / "archer" / "run_sheet_raw.png", 4, 2)
    atk_r = _extract_grid_intact(SCR_SYLVAN / "archer" / "attack_sheet_raw.png", 4, 2)
    id_r = _extract_grid_intact(SCR_SYLVAN / "archer" / "idle_die_sheet_raw.png", 4, 2)
    sc_r = th / max(1, float(np.median([_measure_h(im, mode) for im in run_r])))
    sc_a = th / max(1, _measure_h(atk_r[0], mode))
    sc_i = th / max(1, _measure_h(id_r[0], mode))

    ord_idle = _load_order("archer", "idle", 8, cell)
    ord_run = _load_order("archer", "run", 10, cell)
    ord_atk = _load_order("archer", "attack", 10, cell)
    ord_die = _load_order("archer", "die", 8, cell)

    idle = [_align_frame(_scale_to_body_h(id_r[idx], sc_i), ord_idle[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 2, 3, 3, 2, 1, 0])]
    run = [_align_frame(_scale_to_body_h(run_r[idx], sc_r), ord_run[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 2, 3, 3, 4, 5, 6, 7, 7])]
    atk = [_align_frame(_scale_to_body_h(atk_r[idx], sc_a), ord_atk[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 2, 3, 4, 4, 5, 5, 6, 7])]
    die = _build_grounded_die(id_r[4:8], sc_i, ord_die, cell, anchor, mode, 8)
    _save_unit("archer", cell, anchor, [("idle", 10, True, idle), ("run", 15, True, run), ("attack", 16, False, atk), ("die", 12, False, die)])


def pack_sparta() -> None:
    cell, anchor, mode, th = (192, 160), (84, 142), "dark", 78
    run_r = _extract_grid_intact(SCR_SYLVAN / "sparta" / "run_sheet_raw.png", 4, 2)
    jb_r = _extract_grid_intact(SCR_SYLVAN / "sparta" / "jab_block_sheet_raw.png", 4, 2)
    sd_r = _extract_grid_intact(SCR_SYLVAN / "sparta" / "slash_die_sheet_raw.png", 4, 2)
    sc_r = th / max(1, float(np.median([_measure_h(im, mode) for im in run_r])))
    sc_j = th / max(1, _measure_h(jb_r[0], mode))
    sc_s = th / max(1, _measure_h(sd_r[0], mode))

    ord_idle = _load_order("sparta", "idle", 6, cell)
    ord_run = _load_order("sparta", "run", 8, cell)
    ord_blk = _load_order("sparta", "block", 8, cell)
    ord_jab = _load_order("sparta", "jab", 6, cell)
    ord_thr = _load_order("sparta", "throw", 8, cell)
    ord_dsw = _load_order("sparta", "draw_sword", 8, cell)
    ord_sld = _load_order("sparta", "slash_down", 8, cell)
    ord_slj = _load_order("sparta", "slash_jab", 6, cell)
    ord_dsp = _load_order("sparta", "draw_spear", 8, cell)
    ord_die = _load_order("sparta", "die", 8, cell)

    guard0 = _scale_to_body_h(sd_r[0], sc_s)
    guard1 = _scale_to_body_h(run_r[0], sc_r)
    idle = [_align_frame(guard0 if i in (0, 1, 4, 5) else guard1, ord_idle[i], cell, anchor, mode=mode) for i in range(6)]
    run = [_align_frame(_scale_to_body_h(run_r[i], sc_r), ord_run[i], cell, anchor, mode=mode) for i in range(8)]
    blk_src = [guard0, _scale_to_body_h(jb_r[6], sc_j), _scale_to_body_h(jb_r[6], sc_j), _scale_to_body_h(jb_r[7], sc_j), _scale_to_body_h(jb_r[7], sc_j), _scale_to_body_h(jb_r[7], sc_j), _scale_to_body_h(jb_r[6], sc_j), guard0]
    blk = [_align_frame(blk_src[i], ord_blk[i], cell, anchor, mode=mode) for i in range(8)]
    jab = [_align_frame(_scale_to_body_h(jb_r[idx], sc_j), ord_jab[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 0, 1, 1, 2, 3])]
    thr_src = [_scale_to_body_h(jb_r[0], sc_j), _scale_to_body_h(jb_r[4], sc_j), _scale_to_body_h(jb_r[4], sc_j), _scale_to_body_h(jb_r[5], sc_j), _scale_to_body_h(jb_r[5], sc_j), _scale_to_body_h(jb_r[5], sc_j), _scale_to_body_h(jb_r[3], sc_j), guard0]
    thr = [_align_frame(thr_src[i], ord_thr[i], cell, anchor, mode=mode) for i in range(8)]
    dsw = [_align_frame(_scale_to_body_h(sd_r[idx], sc_s), ord_dsw[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 0, 1, 1, 1, 0, 0, 0])]
    sld = [_align_frame(_scale_to_body_h(sd_r[idx], sc_s), ord_sld[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 1, 2, 2, 3, 3, 0])]
    slj = [_align_frame(_scale_to_body_h(jb_r[idx], sc_j), ord_slj[i], cell, anchor, mode=mode) for i, idx in enumerate([0, 1, 1, 2, 3, 0])]
    dsp = [_align_frame(_scale_to_body_h(jb_r[idx], sc_j), ord_dsp[i], cell, anchor, mode=mode) for i, idx in enumerate([3, 3, 0, 0, 0, 0, 0, 0])]
    die = _build_grounded_die(sd_r[4:8], sc_s, ord_die, cell, anchor, mode, 8)
    _save_unit("sparta", cell, anchor, [
        ("idle", 10, True, idle), ("run", 14, True, run), ("block", 12, False, blk),
        ("jab", 16, False, jab), ("throw", 16, False, thr), ("draw_sword", 14, False, dsw),
        ("slash_down", 18, False, sld), ("slash_jab", 16, False, slj), ("draw_spear", 14, False, dsp), ("die", 12, False, die),
    ])


def pack_mage() -> None:
    cell, anchor, mode, th = (192, 160), (84, 142), "sylvan_body", 80
    wf_r = _extract_grid_intact(SCR_SYLVAN / "mage" / "walk_fly_sheet_raw.png", 4, 2)
    cast_r = _extract_grid_intact(SCR_SYLVAN / "mage" / "cast_sheet_raw.png", 4, 2)
    id_r = _extract_grid_intact(SCR_SYLVAN / "mage" / "idle_die_sheet_raw.png", 4, 2)
    sc_w = th / max(1, float(np.median([_measure_h(im, mode) for im in wf_r[:4]])))
    sc_c = th / max(1, _measure_h(cast_r[0], mode))
    sc_i = th / max(1, _measure_h(id_r[0], mode))

    ord_idle = _load_order("mage", "idle", 6, cell)
    ord_walk = _load_order("mage", "walk", 8, cell)
    ord_fly = _load_order("mage", "fly", 8, cell)
    ord_cs = _load_order("mage", "cast_single", 8, cell)
    ord_ca = _load_order("mage", "cast_aoe", 10, cell)
    ord_die = _load_order("mage", "die", 8, cell)

    idle = [_align_frame(_scale_to_body_h(id_r[idx], sc_i), ord_idle[i], cell, anchor, mode=mode, pin_ground=True) for i, idx in enumerate([0, 1, 2, 3, 2, 1])]
    walk = [_align_frame(_scale_to_body_h(wf_r[idx], sc_w), ord_walk[i], cell, anchor, mode=mode, pin_ground=True) for i, idx in enumerate([0, 1, 2, 3, 0, 1, 2, 3])]
    fly = [_align_frame(_scale_to_body_h(wf_r[idx], sc_w), ord_fly[i], cell, anchor, mode=mode, pin_ground=False) for i, idx in enumerate([4, 5, 6, 7, 6, 5, 4, 5])]
    cs = [_align_frame(_scale_to_body_h(cast_r[i], sc_c), ord_cs[i], cell, anchor, mode=mode, pin_ground=True) for i in range(8)]
    ca_map = [0, 1, 2, 3, 3, 4, 5, 5, 6, 7]
    ca = [_align_frame(_scale_to_body_h(cast_r[idx], sc_c), ord_ca[i], cell, anchor, mode=mode, pin_ground=(i in (0, 1, 8, 9))) for i, idx in enumerate(ca_map)]
    die = _build_grounded_die(id_r[4:8], sc_i, ord_die, cell, anchor, mode, 8)
    _save_unit("mage", cell, anchor, [
        ("idle", 10, True, idle), ("walk", 12, True, walk), ("fly", 14, True, fly),
        ("cast_single", 16, False, cs), ("cast_aoe", 16, False, ca), ("die", 12, False, die),
    ])


def pack_giant() -> None:
    cell, anchor, mode, th = (288, 240), (114, 214), "sylvan_body", 142
    walk_r = _extract_grid_intact(SCR_SYLVAN / "giant" / "walk_sheet_raw.png", 4, 2)
    smash_r = _extract_grid_intact(SCR_SYLVAN / "giant" / "smash_sheet_raw.png", 4, 2)
    sd_r = _extract_grid_intact(SCR_SYLVAN / "giant" / "stomp_die_sheet_raw.png", 4, 2)
    sc_w = th / max(1, float(np.median([_measure_h(im, mode) for im in walk_r])))
    sc_sm = th / max(1, _measure_h(smash_r[0], mode))
    sc_sd = th / max(1, _measure_h(sd_r[0], mode))

    ord_idle = _load_order("giant", "idle", 6, cell)
    ord_walk = _load_order("giant", "walk", 10, cell)
    ord_smash = _load_order("giant", "smash", 10, cell)
    ord_stomp = _load_order("giant", "stomp", 10, cell)
    ord_die = _load_order("giant", "die", 10, cell)

    g_a = _scale_to_body_h(sd_r[0], sc_sd)
    g_b = _scale_to_body_h(smash_r[0], sc_sm)
    idle = [_align_frame(g_a if i in (0, 1, 4, 5) else g_b, ord_idle[i], cell, anchor, mode=mode, pin_ground=True) for i in range(6)]
    walk = [_align_frame(_scale_to_body_h(walk_r[idx], sc_w), ord_walk[i], cell, anchor, mode=mode, pin_ground=True) for i, idx in enumerate([0, 1, 2, 3, 3, 4, 5, 6, 7, 7])]
    smash = [_align_frame(_scale_to_body_h(smash_r[idx], sc_sm), ord_smash[i], cell, anchor, mode=mode, pin_ground=True) for i, idx in enumerate([0, 1, 2, 2, 3, 4, 4, 5, 6, 7])]
    stomp = [_align_frame(_scale_to_body_h(sd_r[idx], sc_sd), ord_stomp[i], cell, anchor, mode=mode, pin_ground=True) for i, idx in enumerate([0, 1, 1, 1, 2, 2, 2, 3, 3, 0])]
    die = _build_grounded_die(sd_r[4:8], sc_sd, ord_die, cell, anchor, mode, 10)
    _save_unit("giant", cell, anchor, [
        ("idle", 8, True, idle), ("walk", 10, True, walk), ("smash", 14, False, smash),
        ("stomp", 14, False, stomp), ("die", 11, False, die),
    ])


def render_sylvan_showcase() -> None:
    units = [
        ("miner", (192, 160), (84, 142), "walk", "mine", 5),
        ("sword", (192, 160), (84, 142), "run", "attack", 5),
        ("archer", (192, 160), (84, 142), "run", "attack", 6),
        ("sparta", (192, 160), (84, 142), "run", "slash_down", 3),
        ("mage", (192, 160), (84, 142), "fly", "cast_single", 5),
        ("giant", (288, 240), (114, 214), "walk", "smash", 5),
    ]
    # 1. Full uncropped 6x4 contact board (IDLE / MOVE / PEAK ATTACK / GROUNDED DIE)
    bw, bh = 180, 150
    rev = Image.new("RGBA", (96 + 4 * (bw + 8) + 8, 42 + 6 * (bh + 12)), (18, 26, 36, 255))
    rd = ImageDraw.Draw(rev)
    rd.text((14, 12), "SYLVAN PACK — ALL 6 UNITS CLEAN DREAMINA 4K (UNCROPPED · ORDER-LOCKED · GROUNDED DIE)", fill=(238, 198, 112, 255))
    for ridx, (u, (cw, ch), (ax, ay), mact, aact, afi) in enumerate(units):
        oy = 42 + ridx * (bh + 12)
        rd.text((12, oy + 62), u.upper(), fill=(140, 226, 174, 255))
        gy_b = round(ay * (bh / ch))
        cols = [("idle", 0, (188, 220, 234, 255), (92, 136, 76, 255)), (mact, 2, (188, 220, 234, 255), (92, 136, 76, 255)), (aact, afi, (38, 46, 62, 255), (56, 68, 86, 255)), ("die", 6, (38, 46, 62, 255), (56, 68, 86, 255))]
        for cidx, (act, fi, bgc, grc) in enumerate(cols):
            ox = 96 + cidx * (bw + 8)
            sh = Image.open(ASSETS / "units" / "sylvan" / u / act / f"{act}_sheet_1x.png").convert("RGBA")
            n = max(1, sh.width // cw)
            fr = sh.crop((min(fi, n - 1) * cw, 0, (min(fi, n - 1) + 1) * cw, ch))
            rd.rectangle((ox, oy, ox + bw, oy + bh), fill=bgc, outline=(72, 92, 116, 255))
            rd.rectangle((ox + 1, oy + gy_b, ox + bw - 1, oy + bh - 1), fill=grc)
            rev.alpha_composite(fr.resize((bw, bh), Image.Resampling.NEAREST), (ox, oy))
    rev.save(BRAIN / "sylvan_all6_clean_review.png")

    # 2. Combined 3x2 live animated GIF showing ALL 6 Sylvan units attacking in real-time!
    tw, th = 228, 190
    W_g, H_g = 3 * (tw + 8) + 8, 2 * (th + 8) + 36
    loaded = []
    for u, (cw, ch), (ax, ay), mact, aact, _ in units:
        sh_m = Image.open(ASSETS / "units" / "sylvan" / u / mact / f"{mact}_sheet_1x.png").convert("RGBA")
        sh_a = Image.open(ASSETS / "units" / "sylvan" / u / aact / f"{aact}_sheet_1x.png").convert("RGBA")
        nm, na = sh_m.width // cw, sh_a.width // cw
        seq = [sh_m.crop((i * cw, 0, (i + 1) * cw, ch)) for i in range(nm)] + [sh_a.crop((i * cw, 0, (i + 1) * cw, ch)) for i in range(na)]
        loaded.append((u, (cw, ch), ay, seq))

    gframes = []
    for t in range(20):
        im = Image.new("RGBA", (W_g, H_g), (18, 26, 36, 255))
        gd = ImageDraw.Draw(im)
        gd.text((12, 8), "SYLVAN EMERALD GUARD — ALL 6 UNITS LIVE (MOVE + ATTACK · CLEAN DREAMINA 4K)", fill=(238, 198, 112, 255))
        for idx, (u, (cw, ch), ay, seq) in enumerate(loaded):
            rr, cc = divmod(idx, 3)
            ox, oy = 8 + cc * (tw + 8), 32 + rr * (th + 8)
            gy_t = round(ay * (th / ch))
            gd.rectangle((ox, oy, ox + tw, oy + th), fill=(36, 46, 60, 255), outline=(72, 92, 116, 255))
            gd.rectangle((ox + 1, oy + gy_t, ox + tw - 1, oy + th - 1), fill=(52, 76, 62, 255))
            gd.line((ox + 1, oy + gy_t, ox + tw - 1, oy + gy_t), fill=(30, 44, 38, 255), width=2)
            fr = seq[t % len(seq)]
            im.alpha_composite(fr.resize((tw, th), Image.Resampling.NEAREST), (ox, oy))
            gd.text((ox + 8, oy + 6), u.upper(), fill=(140, 226, 174, 255))
        gframes.append(im.convert("P", palette=Image.Palette.ADAPTIVE))
    gframes[0].save(BRAIN / "sylvan_all6_live.gif", save_all=True, append_images=gframes[1:], duration=80, loop=0)
    print("Saved sylvan_all6_clean_review.png & sylvan_all6_live.gif!")


def main() -> None:
    pack_miner()
    sw_clean.main()
    pack_archer()
    pack_sparta()
    pack_mage()
    pack_giant()
    render_sylvan_showcase()


if __name__ == "__main__":
    main()
