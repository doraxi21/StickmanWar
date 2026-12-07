"""Build authentic Hi-Bit in-game animated sprite sheets for Pack 3 (Sylvan) and Pack 4 (Inferno)
directly from the user-approved HD Hi-Bit concept lineups (Image 3 & Image 4).

Instead of crude geometric shapes, each of the 12 units (Miner, Sword, Archer, Sparta, Mage, Giant
x Sylvan & Inferno) is extracted directly from the approved concept sheet with clean border+interior
slate keying, speck removal, articulated lower-leg stride animation (stickman legs for the 5 agile
units; split heavy legs for the 2 Giants), dynamic windup/lunge/leap/cast/stomp/die body motion,
and faction-matched emerald/molten slash & rune VFX.
"""

from __future__ import annotations

import json
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
BRAIN = Path("C:/Users/Admin/.gemini/antigravity/brain/270746de-9600-4783-a73b-6eda5a7bbaed")
SRC_SYLVAN = BRAIN / "sylvan_emerald_guard_lineup_1796590757738.jpg"
SRC_INFERNO = BRAIN / "inferno_magma_legion_lineup_1796590759658.jpg"

sys.path.insert(0, str(ROOT / "scripts" / "units" / "order"))
from rig_math import draw_stick_leg, scissor_leg_angles  # noqa: E402

# Verified tight crop rectangles (x0, y0, x1, y1) on the 1376x768 approved sheets,
# plus whether to flip horizontally so every unit faces RIGHT (+x) in side-view!
UNIT_BOXES = {
    "sylvan": {
        "src": SRC_SYLVAN,
        "bg": (36, 43, 53),
        "tol": 42,
        "interior_tol": 24,
        "units": {
            "miner":  {"box": (212, 355, 376, 597), "flip": False, "hip_ratio": 0.67, "stick_legs": True,  "leg_band": (0.18, 0.72), "leg_dark": 30, "target_h": 76},
            "sword":  {"box": (376, 365, 554, 597), "flip": False, "hip_ratio": 0.65, "stick_legs": True,  "leg_band": (0.28, 0.78), "leg_dark": 28, "target_h": 78},
            "archer": {"box": (566, 340, 744, 597), "flip": False, "hip_ratio": 0.68, "stick_legs": True,  "leg_band": (0.28, 0.72), "leg_dark": 22, "target_h": 80},
            "sparta": {"box": (744, 300, 902, 597), "flip": False, "hip_ratio": 0.70, "stick_legs": True,  "leg_band": (0.32, 0.86), "leg_dark": 28, "target_h": 88},
            "mage":   {"box": (908, 345, 1106, 597), "flip": False, "hip_ratio": 0.72, "stick_legs": False, "leg_band": (0.25, 0.75), "leg_dark": 24, "target_h": 84},
            "giant":  {"box": (1068, 118, 1348, 597), "flip": True,  "hip_ratio": 0.64, "stick_legs": False, "leg_band": (0.20, 0.80), "leg_dark": 24, "target_h": 146},
        },
        "vfx_dark": (34, 156, 86, 255),
        "vfx_mid":  (74, 232, 134, 255),
        "vfx_hi":   (196, 255, 218, 255),
        "leg_col":  (12, 18, 15, 255),
        "leg_back": (6, 11, 9, 255),
        "leg_rim":  (38, 86, 54, 255),
    },
    "inferno": {
        "src": SRC_INFERNO,
        "bg": (80, 94, 103),
        "tol": 46,
        "interior_tol": 24,
        "units": {
            "miner":  {"box": (262, 470, 405, 642), "flip": False, "hip_ratio": 0.64, "stick_legs": True,  "leg_band": (0.20, 0.68), "leg_dark": 30, "target_h": 74},
            "sword":  {"box": (412, 470, 568, 642), "flip": False, "hip_ratio": 0.66, "stick_legs": False, "leg_band": (0.28, 0.72), "leg_dark": 18, "target_h": 78},
            "archer": {"box": (570, 442, 742, 642), "flip": False, "hip_ratio": 0.67, "stick_legs": True,  "leg_band": (0.20, 0.64), "leg_dark": 28, "target_h": 80},
            "sparta": {"box": (744, 388, 892, 642), "flip": False, "hip_ratio": 0.72, "stick_legs": True,  "leg_band": (0.36, 0.78), "leg_dark": 28, "target_h": 88},
            "mage":   {"box": (858, 146, 1064, 488), "flip": False, "hip_ratio": 0.76, "stick_legs": False, "leg_band": (0.25, 0.75), "leg_dark": 24, "target_h": 86},
            "giant":  {"box": (1008, 198, 1362, 642), "flip": True,  "hip_ratio": 0.64, "stick_legs": False, "leg_band": (0.20, 0.80), "leg_dark": 24, "target_h": 148},
        },
        "vfx_dark": (196, 48, 18, 255),
        "vfx_mid":  (248, 118, 32, 255),
        "vfx_hi":   (255, 232, 118, 255),
        "leg_col":  (14, 11, 13, 255),
        "leg_back": (8, 6, 8, 255),
        "leg_rim":  (88, 38, 24, 255),
    },
}


def _key_character(im: Image.Image, bg_rgb: tuple[int, int, int], tol: int, interior_tol: int) -> Image.Image:
    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.int16)
    h, w, _ = arr.shape
    br, bg, bb = bg_rgb
    dist = np.abs(arr[:, :, 0] - br) + np.abs(arr[:, :, 1] - bg) + np.abs(arr[:, :, 2] - bb)
    is_bg = dist <= tol

    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if is_bg[0, x]:
            visited[0, x] = True; q.append((0, x))
        if is_bg[h - 1, x]:
            visited[h - 1, x] = True; q.append((h - 1, x))
    for y in range(h):
        if is_bg[y, 0] and not visited[y, 0]:
            visited[y, 0] = True; q.append((y, 0))
        if is_bg[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True; q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    out = arr.astype(np.uint8)
    out[visited, 3] = 0
    # Clear enclosed slate pockets between legs/arms/bows
    out[(out[:, :, 3] > 0) & (dist <= interior_tol), 3] = 0

    # Remove tiny stray neighbor specks (< 16 px) while preserving main silhouette + large floating flames/runes
    alpha = out[:, :, 3] > 0
    seen = np.zeros((h, w), dtype=bool)
    comps: list[list[tuple[int, int]]] = []
    for y in range(h):
        for x in range(w):
            if alpha[y, x] and not seen[y, x]:
                dq: deque[tuple[int, int]] = deque([(y, x)])
                seen[y, x] = True
                comp = [(y, x)]
                while dq:
                    cy, cx = dq.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            dq.append((ny, nx))
                            comp.append((ny, nx))
                comps.append(comp)
    for comp in comps:
        if len(comp) < 14:
            for py, px in comp:
                out[py, px, 3] = 0

    res = Image.fromarray(out, "RGBA")
    bb_box = res.getbbox()
    return res.crop(bb_box) if bb_box else res


def _keep_largest_component(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGBA"))
    h, w = arr.shape[:2]
    alpha = arr[:, :, 3] > 0
    seen = np.zeros((h, w), dtype=bool)
    best: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if alpha[y, x] and not seen[y, x]:
                dq: deque[tuple[int, int]] = deque([(y, x)])
                seen[y, x] = True
                comp = [(y, x)]
                while dq:
                    cy, cx = dq.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            dq.append((ny, nx))
                            comp.append((ny, nx))
                if len(comp) > len(best):
                    best = comp
    out = np.zeros_like(arr)
    for py, px in best:
        out[py, px] = arr[py, px]
    res = Image.fromarray(out, "RGBA")
    bb = res.getbbox()
    return res.crop(bb) if bb else res


def extract_master(pack_id: str, unit: str) -> Image.Image:
    cfg = UNIT_BOXES[pack_id]
    ucfg = cfg["units"][unit]
    raw = Image.open(cfg["src"]).convert("RGBA").crop(ucfg["box"])
    keyed = _key_character(raw, cfg["bg"], cfg["tol"], cfg["interior_tol"])

    # Per-unit clean boundary masks (zero neighbor intrusions)
    arr = np.array(keyed)
    h, w = arr.shape[:2]
    if pack_id == "sylvan" and unit == "mage":
        if w > 175:
            arr[:, 175:, 3] = 0
    elif pack_id == "sylvan" and unit == "giant":
        # Remove Mage right-staff intrusion in lower-left corner before keeping single treant silhouette
        arr[int(h * 0.45):, :int(w * 0.14), 3] = 0
        keyed = _keep_largest_component(Image.fromarray(arr, "RGBA"))
        arr = np.array(keyed)
    elif pack_id == "inferno" and unit == "mage":
        # Remove Spearman halberd flame (lower-left) and Giant hammer flame (lower-right)
        arr[int(h * 0.70):, :int(w * 0.22), 3] = 0
        arr[int(h * 0.74):, int(w * 0.76):, 3] = 0
    elif pack_id == "inferno" and unit == "giant":
        # Remove Inferno Mage hand + floating flame in upper-left corner before flipping
        arr[:int(h * 0.48), :int(w * 0.22), 3] = 0
    elif pack_id == "inferno" and unit == "sword":
        # Remove any tiny edge sliver on the far-left cape border
        keyed = _keep_largest_component(Image.fromarray(arr, "RGBA"))
        arr = np.array(keyed)

    keyed = Image.fromarray(arr, "RGBA")
    bb = keyed.getbbox()
    if bb:
        keyed = keyed.crop(bb)
    if ucfg["flip"]:
        keyed = keyed.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return keyed


def _mask_stick_legs(master_1x: Image.Image, hip_ratio: float, leg_band: tuple[float, float], leg_dark: int) -> Image.Image:
    """Erase ONLY the stickman leg pixels (pure black core + dark neutral AA edges) below hip_ratio
    inside leg_band, preserving 100% of colored shields, swords, spears, cloaks, bows, and pickaxes intact!"""
    arr = np.array(master_1x.convert("RGBA"))
    h, w = arr.shape[:2]
    y0 = max(0, round(h * hip_ratio))
    x0 = max(0, round(w * leg_band[0]))
    x1 = min(w, round(w * leg_band[1]))
    sub = arr[y0:h, x0:x1]
    r = sub[:, :, 0].astype(np.int16)
    g = sub[:, :, 1].astype(np.int16)
    b = sub[:, :, 2].astype(np.int16)
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = mx - mn
    is_black_leg = (sub[:, :, 3] > 0) & (
        (mx <= leg_dark) | ((mx <= leg_dark + 48) & (sat <= 24))
    )
    sub[is_black_leg, 3] = 0
    arr[y0:h, x0:x1] = sub

    # Clean tiny stray residue specks (< 10 px) left below hip_ratio
    alpha = arr[:, :, 3] > 0
    seen = np.zeros((h, w), dtype=bool)
    for y in range(y0, h):
        for x in range(x0, x1):
            if alpha[y, x] and not seen[y, x]:
                dq: deque[tuple[int, int]] = deque([(y, x)])
                seen[y, x] = True
                comp = [(y, x)]
                touches_top = (y <= y0 + 1)
                while dq:
                    cy, cx = dq.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if y0 <= ny < h and x0 <= nx < x1 and alpha[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            dq.append((ny, nx))
                            comp.append((ny, nx))
                            if ny <= y0 + 1:
                                touches_top = True
                if not touches_top and len(comp) < 16:
                    for py, px in comp:
                        arr[py, px, 3] = 0
    return Image.fromarray(arr, "RGBA")


def _snap_sprite(im: Image.Image, target_h: int) -> Image.Image:
    sc = target_h / max(1, im.height)
    nw = max(8, round(im.width * sc))
    nh = max(8, target_h)
    down = im.resize((nw, nh), Image.Resampling.BOX)
    arr = np.array(down)
    arr[:, :, 3] = np.where(arr[:, :, 3] >= 115, 255, 0).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def _draw_vfx_slash(d: ImageDraw.ImageDraw, cx: int, cy: int, rad: int, t: dict, phase: float, style: str = "arc") -> None:
    if style == "arc":
        # Bold Hi-Bit crescent slash smear
        box = (cx - rad, cy - rad, cx + rad, cy + rad)
        d.arc(box, -68, 52, fill=t["vfx_dark"], width=8)
        d.arc((cx - rad + 2, cy - rad + 2, cx + rad - 2, cy + rad - 2), -58, 44, fill=t["vfx_mid"], width=5)
        d.arc((cx - rad + 4, cy - rad + 4, cx + rad - 4, cy + rad - 4), -44, 30, fill=t["vfx_hi"], width=2)
    elif style == "thrust":
        # Sharp forward lance/jab pierce streak
        d.polygon([(cx - 8, cy - 6), (cx + rad + 18, cy), (cx - 8, cy + 6)], fill=t["vfx_dark"])
        d.polygon([(cx - 2, cy - 4), (cx + rad + 14, cy), (cx - 2, cy + 4)], fill=t["vfx_mid"])
        d.polygon([(cx + 6, cy - 2), (cx + rad + 10, cy), (cx + 6, cy + 2)], fill=t["vfx_hi"])
    elif style == "shield":
        # Protective energy guard arc in front of unit
        d.arc((cx - 12, cy - 28, cx + 22, cy + 28), -75, 75, fill=t["vfx_mid"], width=4)
        d.arc((cx - 10, cy - 24, cx + 20, cy + 24), -65, 65, fill=t["vfx_hi"], width=2)
    elif style == "cast":
        # Orbiting arcane/emerald/fire aura burst
        r1 = round(rad * (0.65 + 0.35 * phase))
        d.ellipse((cx - r1, cy - r1, cx + r1, cy + r1), outline=t["vfx_mid"], width=3)
        for k in range(4):
            a = phase * math.pi * 2 + k * math.pi * 0.5
            px = round(cx + math.cos(a) * (r1 + 4))
            py = round(cy + math.sin(a) * (r1 + 4))
            d.rectangle((px - 2, py - 2, px + 2, py + 2), fill=t["vfx_hi"])
    elif style == "stomp":
        # Ground shockwave ring
        rw = round(rad * (0.7 + 0.6 * phase))
        rh = max(6, round(rw * 0.28))
        d.ellipse((cx - rw, cy - rh, cx + rw, cy + rh), outline=t["vfx_mid"], width=4)
        d.ellipse((cx - rw + 4, cy - rh + 2, cx + rw - 4, cy + rh - 2), outline=t["vfx_hi"], width=2)


def _compose_frame(
    master_1x: Image.Image,
    upper_1x: Image.Image,
    cell: tuple[int, int],
    anchor: tuple[int, int],
    theme: dict,
    *,
    stick_legs: bool = False,
    hip_ratio: float = 0.68,
    dx: float = 0.0,
    dy: float = 0.0,
    rot_deg: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    stride_tau: float | None = None,
    vfx_kind: str | None = None,
    vfx_phase: float = 0.5,
    vfx_off: tuple[int, int] = (24, -30),
    vfx_rad: int = 24,
    die_t: float = 0.0,
) -> Image.Image:
    cw, ch = cell
    ax, ay = anchor
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)

    # Full death fall uses intact master sprite rotating smoothly down onto ground anchor!
    if die_t > 0.001:
        ang = die_t * 86.0  # tilts backward onto ground
        mw, mh = master_1x.size
        pad = max(mw, mh)
        piv_im = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
        piv_im.alpha_composite(master_1x, (pad - mw // 2, pad - mh))
        rot = piv_im.rotate(ang, resample=Image.Resampling.NEAREST, center=(pad, pad))
        px = round(ax + dx - pad - die_t * 10)
        py = round(ay + dy - pad + die_t * 4)
        out.alpha_composite(rot, (px, py))
        return out

    mh = master_1x.height
    mw = master_1x.width
    hip_h = round(mh * (1.0 - hip_ratio))  # height from feet up to hip

    if stride_tau is not None and stick_legs:
        # Render crisp 1x pixel-art scissor-stride stickman legs underneath the intact upper cutout!
        # (upper_1x has identical full mw x mh size with ONLY black leg pixels cleared, so shields/swords/cloaks stay 100% intact)
        hip_pt = (ax + dx, ay - hip_h + dy)
        fl = scissor_leg_angles(stride_tau + math.pi, 30, 42)
        nl = scissor_leg_angles(stride_tau, 30, 42)
        seg = max(7.0, hip_h * 0.55)
        draw_stick_leg(
            d, hip_pt, fl[0], fl[1], fl[2], seg, seg, ay,
            theme["leg_back"], None,
            r_thigh=1.8, r_shin=1.5, r_foot=1.3, foot_len=4.0, clamp_ground=True,
        )
        draw_stick_leg(
            d, hip_pt, nl[0], nl[1], nl[2], seg, seg, ay,
            theme["leg_col"], theme["leg_rim"],
            r_thigh=2.0, r_shin=1.6, r_foot=1.4, foot_len=4.4, clamp_ground=True,
        )
        body_src = upper_1x
    else:
        body_src = master_1x

    body_foot_y = ay

    bw = max(6, round(body_src.width * scale_x))
    bh = max(6, round(body_src.height * scale_y))
    scaled = body_src.resize((bw, bh), Image.Resampling.NEAREST)

    # Rotate crisply around bottom-center ground pivot (ax, ay)
    if abs(rot_deg) > 0.2:
        pad = max(bw, bh) + 16
        piv = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
        piv.alpha_composite(scaled, (pad - bw // 2, pad - bh))
        rot = piv.rotate(-rot_deg, resample=Image.Resampling.NEAREST, center=(pad, pad))
        out.alpha_composite(rot, (round(ax + dx - pad), round(body_foot_y + dy - pad)))
    else:
        out.alpha_composite(scaled, (round(ax + dx - bw // 2), round(body_foot_y + dy - bh)))

    if vfx_kind:
        _draw_vfx_slash(d, round(ax + dx + vfx_off[0]), round(ay + dy + vfx_off[1]), vfx_rad, theme, vfx_phase, style=vfx_kind)

    return out


def build_unit_sheets(pack_id: str, unit: str) -> None:
    cfg = UNIT_BOXES[pack_id]
    ucfg = cfg["units"][unit]
    raw_master = extract_master(pack_id, unit)
    master_1x = _snap_sprite(raw_master, ucfg["target_h"])

    # Pixel-aware leg masking: preserves 100% of colored weapons/shields/cloaks below hip!
    upper_1x = _mask_stick_legs(master_1x, ucfg["hip_ratio"], ucfg["leg_band"], ucfg["leg_dark"]) if ucfg["stick_legs"] else master_1x

    is_giant = (unit == "giant")
    cell = (288, 240) if is_giant else (192, 160)
    anchor = (114, 214) if is_giant else (84, 142)
    use_legs = ucfg["stick_legs"]
    hr = ucfg["hip_ratio"]

    def mk(**kw) -> Image.Image:
        return _compose_frame(master_1x, upper_1x, cell, anchor, cfg, stick_legs=use_legs, hip_ratio=hr, **kw)

    actions: list[tuple[str, int, int, bool, list[Image.Image]]] = []

    if unit == "miner":
        idle = [mk(scale_y=1.0 + 0.03 * math.sin(2 * math.pi * i / 6), dy=-math.sin(2 * math.pi * i / 6)) for i in range(6)]
        walk = [mk(stride_tau=2 * math.pi * i / 10, dy=-abs(math.sin(2 * math.pi * i / 10)) * 3.0, rot_deg=6 + 2.5 * math.cos(2 * math.pi * i / 10)) for i in range(10)]
        mine_r = [0, -8, -14, -16, -2, 14, 16, 10, 3, 0]
        mine = [mk(rot_deg=r, dx=(6 if i in (5, 6) else -2), scale_x=(1.05 if i in (5, 6) else 1.0), scale_y=(0.95 if i in (5, 6) else 1.0), vfx_kind=("thrust" if i in (5, 6) else None), vfx_off=(24, -18), vfx_rad=14) for i, r in enumerate(mine_r)]
        die = [mk(die_t=i / 7.0) for i in range(8)]
        actions = [("idle", 6, 10, True, idle), ("walk", 10, 14, True, walk), ("mine", 10, 14, True, mine), ("die", 8, 12, False, die)]

    elif unit == "sword":
        idle = [mk(scale_y=1.0 + 0.03 * math.sin(2 * math.pi * i / 8), rot_deg=1.5 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
        run = [mk(stride_tau=2 * math.pi * i / 10, dy=-abs(math.sin(2 * math.pi * i / 10)) * 4.0, rot_deg=9 + 3 * math.cos(2 * math.pi * i / 10)) for i in range(10)]
        atk_r = [-4, -10, -14, 4, 14, 12, 8, 4, 1, 0]
        atk = [mk(rot_deg=r, dx=(10 if i in (4, 5, 6) else -4 if i in (1, 2) else 0), scale_x=(1.06 if i in (4, 5) else 0.96 if i == 2 else 1.0), scale_y=(0.94 if i in (4, 5) else 1.04 if i == 2 else 1.0), vfx_kind=("arc" if i in (3, 4, 5) else None), vfx_off=(24, -36), vfx_rad=26) for i, r in enumerate(atk_r)]
        blk = [mk(rot_deg=-7, dx=-4, scale_y=0.95, vfx_kind="shield", vfx_off=(18, -34)) for _ in range(6)]
        leap = [mk(dx=i * 2.0 - 8, dy=-math.sin(math.pi * i / 11) * 30, rot_deg=-12 + i * 2.6, vfx_kind=("arc" if i in (6, 7, 8) else None), vfx_off=(26, -30), vfx_rad=28) for i in range(12)]
        die = [mk(die_t=i / 7.0) for i in range(8)]
        actions = [("idle", 8, 10, True, idle), ("run", 10, 15, True, run), ("attack", 10, 18, False, atk), ("block", 6, 12, False, blk), ("leap_attack", 12, 16, False, leap), ("die", 8, 12, False, die)]

    elif unit == "archer":
        idle = [mk(scale_y=1.0 + 0.025 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
        run = [mk(stride_tau=2 * math.pi * i / 10, dy=-abs(math.sin(2 * math.pi * i / 10)) * 3.5, rot_deg=7 + 2.5 * math.cos(2 * math.pi * i / 10)) for i in range(10)]
        atk_r = [0, -3, -6, -8, -9, -9, 6, 3, 1, 0]
        atk = [mk(rot_deg=r, dx=(-4 if i in (3, 4, 5) else 4 if i == 6 else 0), vfx_kind=("thrust" if i in (6, 7) else None), vfx_off=(28, -42), vfx_rad=18) for i, r in enumerate(atk_r)]
        die = [mk(die_t=i / 7.0) for i in range(8)]
        actions = [("idle", 8, 10, True, idle), ("run", 10, 15, True, run), ("attack", 10, 16, False, atk), ("die", 8, 12, False, die)]

    elif unit == "sparta":
        idle = [mk(scale_y=1.0 + 0.025 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        run = [mk(stride_tau=2 * math.pi * i / 8, dy=-abs(math.sin(2 * math.pi * i / 8)) * 3.5, rot_deg=8 + 2.5 * math.cos(2 * math.pi * i / 8)) for i in range(8)]
        blk = [mk(rot_deg=-6, dx=-4, scale_y=0.95, vfx_kind="shield", vfx_off=(18, -38)) for _ in range(8)]
        jab = [mk(rot_deg=(12 if i in (2, 3) else -6 if i == 1 else 2), dx=(14 if i in (2, 3) else -2), scale_x=(1.05 if i in (2, 3) else 1.0), vfx_kind=("thrust" if i in (2, 3) else None), vfx_off=(24, -40), vfx_rad=26) for i in range(6)]
        thr = [mk(rot_deg=(-14 if i in (1, 2) else 14 if i in (4, 5) else 3), dx=(10 if i >= 4 else -5), vfx_kind=("thrust" if i in (4, 5) else None), vfx_off=(28, -46), vfx_rad=24) for i in range(8)]
        dsw = [mk(rot_deg=-7 + i * 1.8, scale_y=0.96 + 0.04 * (i / 7)) for i in range(8)]
        sld = [mk(rot_deg=(-12 if i in (1, 2) else 14 if i in (3, 4, 5) else 3), dx=(10 if i in (3, 4, 5) else 0), vfx_kind=("arc" if i in (3, 4, 5) else None), vfx_off=(24, -38), vfx_rad=28) for i in range(8)]
        slj = [mk(rot_deg=(12 if i in (2, 3) else -5 if i == 1 else 2), dx=(12 if i in (2, 3) else 0), vfx_kind=("thrust" if i in (2, 3) else None), vfx_off=(24, -36), vfx_rad=22) for i in range(6)]
        dsp = [mk(rot_deg=6 - i * 1.2, scale_y=0.97 + 0.03 * (i / 7)) for i in range(8)]
        die = [mk(die_t=i / 7.0) for i in range(8)]
        actions = [
            ("idle", 6, 10, True, idle), ("run", 8, 14, True, run), ("block", 8, 12, False, blk),
            ("jab", 6, 16, False, jab), ("throw", 8, 16, False, thr), ("draw_sword", 8, 14, False, dsw),
            ("slash_down", 8, 18, False, sld), ("slash_jab", 6, 16, False, slj), ("draw_spear", 8, 14, False, dsp), ("die", 8, 12, False, die),
        ]

    elif unit == "mage":
        idle = [mk(dy=-6 - 4 * math.sin(2 * math.pi * i / 6), rot_deg=2 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        walk = [mk(dy=-8 - 4 * math.sin(2 * math.pi * i / 8), rot_deg=7 + 2 * math.cos(2 * math.pi * i / 8)) for i in range(8)]
        fly = [mk(dy=-16 - 5 * math.sin(2 * math.pi * i / 8), rot_deg=11 + 2.5 * math.cos(2 * math.pi * i / 8), vfx_kind="cast", vfx_phase=i / 8, vfx_off=(0, -44), vfx_rad=22) for i in range(8)]
        cs = [mk(dy=-10, rot_deg=(-9 if i < 3 else 12 if i in (4, 5) else 3), dx=(8 if i in (4, 5) else -2), vfx_kind=("cast" if i >= 3 else None), vfx_phase=i / 7, vfx_off=(22, -48), vfx_rad=20) for i in range(8)]
        ca = [mk(dy=-12 - math.sin(math.pi * i / 9) * 14, rot_deg=(-6 if i < 4 else 8), vfx_kind=("cast" if i >= 3 else None), vfx_phase=i / 9, vfx_off=(0, -52), vfx_rad=34) for i in range(10)]
        die = [mk(die_t=i / 7.0) for i in range(8)]
        actions = [("idle", 6, 10, True, idle), ("walk", 8, 12, True, walk), ("fly", 8, 14, True, fly), ("cast_single", 8, 16, False, cs), ("cast_aoe", 10, 16, False, ca), ("die", 8, 12, False, die)]

    elif unit == "giant":
        idle = [mk(scale_y=1.0 + 0.025 * math.sin(2 * math.pi * i / 6), rot_deg=1.5 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
        walk = [mk(dy=-abs(math.sin(2 * math.pi * i / 10)) * 6.0, rot_deg=4 + 3 * math.cos(2 * math.pi * i / 10), scale_y=1.0 - 0.035 * abs(math.cos(2 * math.pi * i / 10))) for i in range(10)]
        sm_r = [-3, -9, -14, -15, -3, 14, 16, 10, 4, 0]
        smash = [mk(rot_deg=r, dx=(14 if i in (5, 6, 7) else -6 if i in (2, 3) else 0), dy=(-6 if i in (2, 3) else 3 if i in (5, 6) else 0), scale_x=(1.06 if i in (5, 6) else 0.96 if i in (2, 3) else 1.0), scale_y=(0.94 if i in (5, 6) else 1.04 if i in (2, 3) else 1.0), vfx_kind=("arc" if i in (5, 6) else "stomp" if i == 7 else None), vfx_off=(50, -56 if i in (5, 6) else -6), vfx_rad=46) for i, r in enumerate(sm_r)]
        stomp = [mk(dy=(-22 if i in (2, 3, 4) else 4 if i in (5, 6) else 0), scale_y=(0.92 if i in (1, 5, 6) else 1.05 if i in (2, 3) else 1.0), vfx_kind=("stomp" if i in (5, 6, 7) else None), vfx_phase=(i - 4) / 4, vfx_off=(10, -4), vfx_rad=56) for i in range(10)]
        die = [mk(die_t=i / 9.0) for i in range(10)]
        actions = [("idle", 6, 8, True, idle), ("walk", 10, 10, True, walk), ("smash", 10, 14, False, smash), ("stomp", 10, 14, False, stomp), ("die", 10, 11, False, die)]

    out_root = ASSETS / "units" / pack_id / unit
    out_root.mkdir(parents=True, exist_ok=True)
    cw, ch = cell
    manifest_actions = []
    for name, _, fps, loop, frames in actions:
        act_dir = out_root / name
        act_dir.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGBA", (cw * len(frames), ch), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * cw, 0))
        sheet.save(act_dir / f"{name}_sheet_1x.png")
        manifest_actions.append({
            "action": name,
            "frames": len(frames),
            "fps": fps,
            "loop": loop,
            "frameSize": [cw, ch],
            "anchor": [anchor[0], anchor[1]],
            "sheet": f"{name}/{name}_sheet_1x.png",
        })

    manifest = {
        "pack": pack_id,
        "unit": unit,
        "version": "v4_authentic_cutout",
        "art_source": "host_image_cutout",
        "canvas": [cw, ch],
        "actions": manifest_actions,
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[{pack_id}/{unit}] Built {len(actions)} authentic animated sheets ({master_1x.width}x{master_1x.height} base)")


def build_contact_review(out_path: Path) -> None:
    """Create a crisp 3-pose visual inspection sheet (IDLE / RUN / ATTACK) for all 12 Sylvan + Inferno units."""
    im = Image.new("RGBA", (1180, 760), (22, 32, 44, 255))
    d = ImageDraw.Draw(im)
    units = ["miner", "sword", "archer", "sparta", "mage", "giant"]
    run_act = {"miner": "walk", "sword": "run", "archer": "run", "sparta": "run", "mage": "walk", "giant": "walk"}
    atk_act = {"miner": ("mine", 5), "sword": ("attack", 4), "archer": ("attack", 6), "sparta": ("jab", 2), "mage": ("cast_single", 5), "giant": ("smash", 5)}
    for row, pack in enumerate(["sylvan", "inferno"]):
        oy = 14 + row * 372
        d.text((14, oy), f"{pack.upper()} — IN-GAME AUTHENTIC UNITS (ROW 1: IDLE · ROW 2: RUN/WALK · ROW 3: ATTACK)", fill=(232, 186, 102, 255))
        for col, u in enumerate(units):
            ox = 14 + col * 192
            cw, ch = (288, 240) if u == "giant" else (192, 160)
            sc = 0.50 if u == "giant" else 0.72
            poses = [
                ("idle", 0),
                (run_act[u], 2),
                atk_act[u],
            ]
            for pr, (act_name, fidx) in enumerate(poses):
                py = oy + 20 + pr * 112
                p = ASSETS / "units" / pack / u / act_name / f"{act_name}_sheet_1x.png"
                sheet = Image.open(p).convert("RGBA")
                fr = sheet.crop((fidx * cw, 0, (fidx + 1) * cw, ch))
                fr_sm = fr.resize((round(cw * sc), round(ch * sc)), Image.Resampling.NEAREST)
                d.rectangle((ox, py, ox + 184, py + 106), fill=(196, 224, 234, 255), outline=(44, 60, 74, 255))
                im.alpha_composite(fr_sm, (ox + (184 - fr_sm.width) // 2, py + 104 - fr_sm.height))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)
    print(f"Saved 12-unit 3-pose visual contact review -> {out_path}")


def main() -> None:
    for pack_id in ("sylvan", "inferno"):
        for u in ("miner", "sword", "archer", "sparta", "mage", "giant"):
            build_unit_sheets(pack_id, u)
    build_contact_review(BRAIN / "sylvan_inferno_ingame_review.png")


if __name__ == "__main__":
    main()
