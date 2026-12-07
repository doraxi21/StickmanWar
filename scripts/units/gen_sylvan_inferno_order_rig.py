"""Order-Skeleton Hi-Bit Generator for Pack 3 (Sylvan Emerald Guard) & Pack 4 (Inferno Magma Legion).

Combines:
  1. 100% of Order's exact mathematical 2-bone IK skeletons, continuous keyframe curves, and
     `finish_frames.py hibit` temporal-hysteresis Hi-Bit pipeline (silky-smooth, zero jitter!).
  2. Faithful Sylvan Emerald Guard & Inferno Magma Legion outfits, armor, headgear, capes,
     shields, weapons, and Giant silhouettes modeled after the 12 approved Dreamina 2K Master Stills.

Outputs all 12 units (70 animated sprite sheets + arrows/spears + manifests) directly to
`assets/units/sylvan/` and `assets/units/inferno/`.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
BRAIN = Path("C:/Users/Admin/.gemini/antigravity/brain/270746de-9600-4783-a73b-6eda5a7bbaed")
SCRATCH_ROOT = BRAIN / "scratch" / "order_rig_sylvan_inferno"

sys.path.insert(0, str(ROOT / "scripts" / "units" / "order"))
from rig_math import (  # noqa: E402
    FINISH_SCRIPT,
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

GW, GH = 896, 800
GGY = 660.0
GCX = 380.0


def _lp(origin: tuple[float, float], tilt: float, lx: float, ly: float) -> tuple[float, float]:
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)
    return (origin[0] + lx * ca - ly * sa, origin[1] + lx * sa + ly * ca)


def _wlp(origin: tuple[float, float], ang_deg: float, lx: float, ly: float) -> tuple[float, float]:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    return (origin[0] + lx * ca + ly * nx, origin[1] + lx * sa + ly * ny)


# ===========================================================================
# SHARED HI-BIT FINISHER (exact same `finish_frames.py hibit` as Order!)
# ===========================================================================

def build_pack_unit_hibit(
    *,
    pack: str,
    unit: str,
    actions: list[tuple[str, int, int, str, Callable[[int], list[Image.Image]]]],
    ref_action: str,
    target_height: int,
    colors: int = 16,
    canvas: str = "192x160",
    canvas_anchor: str = "84,142",
    outline: str = "#0b0f17",
    role: str = "hero",
    extra_items: dict[str, Image.Image] | None = None,
) -> Path:
    scratch_unit = SCRATCH_ROOT / pack / unit
    out_root = ASSETS / "units" / pack / unit
    if scratch_unit.exists():
        shutil.rmtree(scratch_unit)
    scratch_unit.mkdir(parents=True, exist_ok=True)
    out_root.mkdir(parents=True, exist_ok=True)

    action_map = {a[0]: a for a in actions}
    for name, count, _fps, _pol, fn in actions:
        raw_dir = scratch_unit / name
        raw_dir.mkdir(parents=True, exist_ok=True)
        for i, im in enumerate(fn(count)):
            im.save(raw_dir / f"{name}_{i:02d}.png")

    order = [ref_action] + [a[0] for a in actions if a[0] != ref_action]
    ref_dir = out_root / ref_action
    palette_path = ref_dir / "palette.json"

    results: dict[str, dict] = {}
    for idx, name in enumerate(order):
        _, count, fps, policy, _ = action_map[name]
        act_dir = out_root / name
        if act_dir.exists():
            shutil.rmtree(act_dir)
        cmd = [
            sys.executable,
            str(FINISH_SCRIPT),
            "hibit",
            "--frames", str(scratch_unit / name),
            "--output-dir", str(act_dir),
            "--loop-policy", policy,
            "--character", f"{pack}_{unit}",
            "--clip", name,
            "--role", role,
            "--outline", outline,
            "--canvas", canvas,
            "--canvas-anchor", canvas_anchor,
        ]
        if idx == 0:
            cmd += ["--target-height", str(target_height), "--colors", str(colors)]
        else:
            cmd += ["--scale-ref", str(ref_dir), "--no-area-norm", "--palette", str(palette_path)]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode not in (0, 4):
            print(res.stdout, file=sys.stderr)
            print(res.stderr, file=sys.stderr)
            raise RuntimeError(f"finish_frames hibit failed on {pack}/{unit}/{name} (rc={res.returncode})")

        frames_1x = sorted((act_dir / "frames").glob("*.png"))
        imgs_1x = [Image.open(p).convert("RGBA") for p in frames_1x]
        w1, h1 = imgs_1x[0].size
        sheet = Image.new("RGBA", (w1 * len(imgs_1x), h1), (0, 0, 0, 0))
        for i, im in enumerate(imgs_1x):
            sheet.paste(im, (i * w1, 0))
        sheet.save(act_dir / f"{name}_sheet_1x.png")

        fin = json.loads((act_dir / "finish.json").read_text(encoding="utf-8"))
        results[name] = {
            "action": name,
            "frames": len(imgs_1x),
            "fps": fps,
            "loop": policy == "cycle",
            "frameSize": [w1, h1],
            "anchor": fin["anchor"],
            "sheet": f"{name}/{name}_sheet_1x.png",
        }

    saved_items: dict[str, str] = {}
    if extra_items:
        items_dir = out_root / "items"
        items_dir.mkdir(parents=True, exist_ok=True)
        for item_name, item_img in extra_items.items():
            item_img.save(items_dir / f"{item_name}.png")
            saved_items[item_name] = f"items/{item_name}.png"

    cw_i, ch_i = (int(v) for v in canvas.split("x"))
    if palette_path.exists():
        shutil.copy2(palette_path, out_root / "palette.json")

    # Purge per-action intermediate folders/files to keep runtime assets clean
    for name, _, _, _, _ in actions:
        act_dir = out_root / name
        frames_dir = act_dir / "frames"
        if frames_dir.exists():
            shutil.rmtree(frames_dir)
        for clutter in ("review-contact.png", "finish.json", "palette.json"):
            cp = act_dir / clutter
            if cp.exists():
                cp.unlink()

    manifest = {
        "pack": pack,
        "unit": unit,
        "version": "v6_order_rig_hibit",
        "art_source": "order_skeleton_hibit_from_dreamina_masters",
        "canvas": [cw_i, ch_i],
        "palette": "palette.json",
        "items": saved_items,
        "actions": [results[a[0]] for a in actions],
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[{pack}/{unit}] Built {len(actions)} silky Order-rig Hi-Bit actions -> {out_root}")
    return out_root


# ===========================================================================
# PALETTES (strictly <= 15-16 colors per unit, matching Dreamina 2K Masters!)
# ===========================================================================

SYLVAN_PAL = {
    "ink": (12, 16, 16, 255),
    "ink_b": (26, 36, 34, 255),
    "rim": (56, 98, 74, 255),
    "leaf_d": (24, 72, 42, 255),
    "leaf_m": (48, 134, 72, 255),
    "leaf_l": (96, 194, 112, 255),
    "gem_d": (24, 152, 84, 255),
    "gem_m": (62, 232, 134, 255),
    "gem_hi": (196, 255, 220, 255),
    "wood_d": (74, 46, 26, 255),
    "wood_m": (128, 86, 48, 255),
    "wood_l": (176, 130, 82, 255),
    "stone_d": (78, 86, 84, 255),
    "stone_m": (132, 144, 138, 255),
    "stone_l": (184, 196, 188, 255),
    "antler_d": (118, 92, 62, 255),
    "antler_l": (194, 164, 120, 255),
    "steel_d": (76, 90, 96, 255),
    "steel_l": (198, 214, 220, 255),
    "cyan_hi": (88, 244, 206, 255),
}

INFERNO_PAL = {
    "ink": (12, 12, 15, 255),
    "ink_b": (28, 26, 32, 255),
    "rim": (88, 54, 46, 255),
    "obs_d": (36, 34, 42, 255),
    "obs_m": (68, 66, 78, 255),
    "obs_l": (118, 116, 130, 255),
    "ash_d": (56, 52, 56, 255),
    "ash_m": (98, 90, 94, 255),
    "ash_l": (146, 138, 140, 255),
    "fire_d": (192, 46, 16, 255),
    "fire_m": (246, 118, 24, 255),
    "fire_l": (255, 198, 56, 255),
    "fire_hi": (255, 244, 164, 255),
    "cape_d": (40, 32, 36, 255),
    "cape_m": (72, 58, 62, 255),
    "steel_d": (70, 74, 84, 255),
    "steel_l": (152, 158, 170, 255),
}


# ===========================================================================
# SHARED MODULAR GEAR RENDERERS (matching 12 Dreamina 2K Master Stills!)
# ===========================================================================

def _draw_sylvan_hood(d: ImageDraw.ImageDraw, hd: tuple[float, float], tilt: float, plume: bool = False) -> None:
    p = SYLVAN_PAL
    # Pointed forest ranger hood wrapping black stickman head
    d.polygon([
        _lp(hd, tilt, -38, 12), _lp(hd, tilt, -30, -18), _lp(hd, tilt, -8, -36),
        _lp(hd, tilt, 16, -30), _lp(hd, tilt, 28, -10), _lp(hd, tilt, 24, 14),
        _lp(hd, tilt, 10, 18), _lp(hd, tilt, -24, 20),
    ], fill=p["leaf_d"])
    d.polygon([
        _lp(hd, tilt, -32, 6), _lp(hd, tilt, -24, -18), _lp(hd, tilt, -6, -32),
        _lp(hd, tilt, 14, -26), _lp(hd, tilt, 24, -8), _lp(hd, tilt, 12, -16),
        _lp(hd, tilt, -10, -18), _lp(hd, tilt, -22, 4),
    ], fill=p["leaf_m"])
    d.polygon([
        _lp(hd, tilt, -14, -28), _lp(hd, tilt, 10, -26), _lp(hd, tilt, 18, -14), _lp(hd, tilt, -6, -18),
    ], fill=p["leaf_l"])
    # Deep shadow hood opening preserving iconic black stickman head inside
    d.ellipse((hd[0] - 13, hd[1] - 16, hd[0] + 22, hd[1] + 18), fill=p["ink"])
    if plume:
        # Glowing cyan-emerald archer feather plume!
        d.polygon([
            _lp(hd, tilt, -16, -24), _lp(hd, tilt, -46, -50), _lp(hd, tilt, -32, -56),
            _lp(hd, tilt, -6, -28),
        ], fill=p["gem_d"])
        d.polygon([
            _lp(hd, tilt, -16, -26), _lp(hd, tilt, -42, -48), _lp(hd, tilt, -32, -52),
            _lp(hd, tilt, -10, -28),
        ], fill=p["cyan_hi"])


def _draw_deer_antlers(d: ImageDraw.ImageDraw, hd: tuple[float, float], tilt: float, scale: float = 1.0) -> None:
    p = SYLVAN_PAL
    for side in (-1.0, 1.0):
        s = side * scale
        bx = -8 * scale if side < 0 else 8 * scale
        pts = [
            (_lp(hd, tilt, bx, -20 * scale), _lp(hd, tilt, bx + s * 14, -44 * scale), 5.0 * scale, 3.6 * scale),
            (_lp(hd, tilt, bx + s * 14, -44 * scale), _lp(hd, tilt, bx + s * 28, -68 * scale), 3.6 * scale, 2.2 * scale),
            (_lp(hd, tilt, bx + s * 14, -44 * scale), _lp(hd, tilt, bx + s * 2, -62 * scale), 3.2 * scale, 2.0 * scale),
            (_lp(hd, tilt, bx + s * 22, -56 * scale), _lp(hd, tilt, bx + s * 36, -54 * scale), 2.8 * scale, 1.8 * scale),
        ]
        for a, b, r0, r1 in pts:
            draw_capsule(d, a, b, r0, r1, p["antler_d"])
            draw_capsule(d, (a[0] + 1.5, a[1] - 1.5), (b[0] + 1.5, b[1] - 1.5), r0 * 0.55, r1 * 0.55, p["antler_l"])


def _draw_wood_kite_shield(
    d: ImageDraw.ImageDraw,
    center: tuple[float, float],
    tilt_deg: float,
    rx: float = 24.0,
    ry: float = 54.0,
    with_gem: bool = True,
    fallen: float = 0.0,
) -> None:
    p = SYLVAN_PAL
    cx, cy = center
    ang = tilt_deg + fallen * 78.0
    poly = [
        _lp((cx, cy), ang, -rx, -ry * 0.72),
        _lp((cx, cy), ang, 0, -ry),
        _lp((cx, cy), ang, rx, -ry * 0.72),
        _lp((cx, cy), ang, rx * 0.88, ry * 0.25),
        _lp((cx, cy), ang, 0, ry),
        _lp((cx, cy), ang, -rx * 0.88, ry * 0.25),
    ]
    d.polygon(poly, fill=p["wood_d"])
    inner = [
        _lp((cx, cy), ang, -rx * 0.78, -ry * 0.62),
        _lp((cx, cy), ang, 0, -ry * 0.84),
        _lp((cx, cy), ang, rx * 0.78, -ry * 0.62),
        _lp((cx, cy), ang, rx * 0.68, ry * 0.20),
        _lp((cx, cy), ang, 0, ry * 0.82),
        _lp((cx, cy), ang, -rx * 0.68, ry * 0.20),
    ]
    d.polygon(inner, fill=p["wood_m"])
    hi = [
        _lp((cx, cy), ang, -rx * 0.62, -ry * 0.56),
        _lp((cx, cy), ang, 0, -ry * 0.76),
        _lp((cx, cy), ang, rx * 0.28, -ry * 0.58),
        _lp((cx, cy), ang, rx * 0.14, ry * 0.48),
        _lp((cx, cy), ang, -rx * 0.48, ry * 0.14),
    ]
    d.polygon(hi, fill=p["wood_l"])
    if with_gem:
        gem = [
            _lp((cx, cy), ang, 0, -16),
            _lp((cx, cy), ang, 10, 0),
            _lp((cx, cy), ang, 0, 16),
            _lp((cx, cy), ang, -10, 0),
        ]
        d.polygon(gem, fill=p["gem_d"])
        d.polygon([
            _lp((cx, cy), ang, 0, -11), _lp((cx, cy), ang, 6, 0),
            _lp((cx, cy), ang, 0, 11), _lp((cx, cy), ang, -6, 0),
        ], fill=p["gem_m"])
        d.polygon([
            _lp((cx, cy), ang, 0, -6), _lp((cx, cy), ang, 3, -1),
            _lp((cx, cy), ang, 0, 4), _lp((cx, cy), ang, -3, -1),
        ], fill=p["gem_hi"])
    else:
        # Carved dark oak-leaf crest (Sylvan Swordsman)
        d.polygon([
            _lp((cx, cy), ang, 0, -18), _lp((cx, cy), ang, 10, -2),
            _lp((cx, cy), ang, 0, 18), _lp((cx, cy), ang, -10, -2),
        ], fill=p["wood_d"])


def _draw_obsidian_tower_shield(
    d: ImageDraw.ImageDraw,
    center: tuple[float, float],
    tilt_deg: float,
    rx: float = 25.0,
    ry: float = 58.0,
    fallen: float = 0.0,
) -> None:
    p = INFERNO_PAL
    cx, cy = center
    ang = tilt_deg + fallen * 78.0
    poly = [
        _lp((cx, cy), ang, -rx, -ry * 0.86),
        _lp((cx, cy), ang, -rx * 0.35, -ry),
        _lp((cx, cy), ang, rx * 0.45, -ry * 0.96),
        _lp((cx, cy), ang, rx, -ry * 0.72),
        _lp((cx, cy), ang, rx * 0.92, ry * 0.62),
        _lp((cx, cy), ang, 0, ry),
        _lp((cx, cy), ang, -rx * 0.92, ry * 0.62),
    ]
    d.polygon(poly, fill=p["obs_d"])
    inner = [
        _lp((cx, cy), ang, -rx * 0.78, -ry * 0.74),
        _lp((cx, cy), ang, rx * 0.72, -ry * 0.66),
        _lp((cx, cy), ang, rx * 0.72, ry * 0.50),
        _lp((cx, cy), ang, 0, ry * 0.82),
        _lp((cx, cy), ang, -rx * 0.72, ry * 0.50),
    ]
    d.polygon(inner, fill=p["obs_m"])
    # Cracked molten lava veins + blazing central core
    for dx, dy in ((-rx * 0.62, -ry * 0.46), (rx * 0.58, -ry * 0.38), (-rx * 0.56, ry * 0.44), (rx * 0.54, ry * 0.42)):
        draw_capsule(d, (cx, cy), _lp((cx, cy), ang, dx, dy), 3.4, 1.8, p["fire_d"])
        draw_capsule(d, (cx, cy), _lp((cx, cy), ang, dx * 0.75, dy * 0.75), 2.2, 1.2, p["fire_m"])
    d.ellipse((cx - 11, cy - 13, cx + 11, cy + 13), fill=p["fire_m"])
    d.ellipse((cx - 6, cy - 8, cx + 6, cy + 8), fill=p["fire_hi"])


def _draw_smear(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float, smear_deg: float, r_out: float, r_in: float, col_outer, col_inner) -> None:
    if abs(smear_deg) < 1.0:
        return
    outer, inner = [], []
    mid = []
    for i in range(9):
        a = math.radians(ang_deg - smear_deg * (i / 8.0))
        outer.append((hand[0] + math.cos(a) * r_out, hand[1] + math.sin(a) * r_out))
        mid.append((hand[0] + math.cos(a) * (r_in + (r_out - r_in) * 0.55), hand[1] + math.sin(a) * (r_in + (r_out - r_in) * 0.55)))
        inner.append((hand[0] + math.cos(a) * r_in, hand[1] + math.sin(a) * r_in))
    d.polygon(outer + list(reversed(inner)), fill=col_outer)
    d.polygon(outer + list(reversed(mid)), fill=col_inner)


def _draw_emerald_scimitar(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float, smear_deg: float = 0.0) -> None:
    p = SYLVAN_PAL
    _draw_smear(d, hand, ang_deg, smear_deg, 134, 58, p["gem_m"], p["gem_hi"])
    # Grip + brass-wood crossguard
    d.polygon([_wlp(hand, ang_deg, -24, -4), _wlp(hand, ang_deg, 8, -4), _wlp(hand, ang_deg, 8, 4), _wlp(hand, ang_deg, -24, 4)], fill=p["wood_m"])
    d.polygon([_wlp(hand, ang_deg, 6, -15), _wlp(hand, ang_deg, 14, -15), _wlp(hand, ang_deg, 14, 15), _wlp(hand, ang_deg, 6, 15)], fill=p["wood_l"])
    # Curved glowing emerald crystal scimitar blade
    d.polygon([
        _wlp(hand, ang_deg, 14, -7), _wlp(hand, ang_deg, 68, -11), _wlp(hand, ang_deg, 114, -18),
        _wlp(hand, ang_deg, 134, -8), _wlp(hand, ang_deg, 108, 4), _wlp(hand, ang_deg, 58, 7), _wlp(hand, ang_deg, 14, 7),
    ], fill=p["gem_d"])
    d.polygon([
        _wlp(hand, ang_deg, 16, -4), _wlp(hand, ang_deg, 68, -8), _wlp(hand, ang_deg, 112, -14),
        _wlp(hand, ang_deg, 128, -8), _wlp(hand, ang_deg, 100, 1), _wlp(hand, ang_deg, 56, 3), _wlp(hand, ang_deg, 16, 3),
    ], fill=p["gem_m"])
    d.polygon([
        _wlp(hand, ang_deg, 24, -4), _wlp(hand, ang_deg, 74, -8), _wlp(hand, ang_deg, 118, -12),
        _wlp(hand, ang_deg, 112, -6), _wlp(hand, ang_deg, 66, -2),
    ], fill=p["gem_hi"])


def _draw_molten_sword(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float, smear_deg: float = 0.0) -> None:
    p = INFERNO_PAL
    _draw_smear(d, hand, ang_deg, smear_deg, 138, 60, p["fire_m"], p["fire_hi"])
    # Dark obsidian grip + guard
    d.polygon([_wlp(hand, ang_deg, -24, -4), _wlp(hand, ang_deg, 8, -4), _wlp(hand, ang_deg, 8, 4), _wlp(hand, ang_deg, -24, 4)], fill=p["obs_d"])
    d.polygon([_wlp(hand, ang_deg, 6, -16), _wlp(hand, ang_deg, 15, -14), _wlp(hand, ang_deg, 15, 14), _wlp(hand, ang_deg, 6, 16)], fill=p["obs_m"])
    # Blazing molten broadsword blade
    d.polygon([
        _wlp(hand, ang_deg, 14, -9), _wlp(hand, ang_deg, 82, -13), _wlp(hand, ang_deg, 124, -10),
        _wlp(hand, ang_deg, 138, 0), _wlp(hand, ang_deg, 114, 10), _wlp(hand, ang_deg, 64, 9), _wlp(hand, ang_deg, 14, 8),
    ], fill=p["fire_d"])
    d.polygon([
        _wlp(hand, ang_deg, 18, -6), _wlp(hand, ang_deg, 82, -9), _wlp(hand, ang_deg, 128, -2),
        _wlp(hand, ang_deg, 108, 6), _wlp(hand, ang_deg, 18, 5),
    ], fill=p["fire_m"])
    d.polygon([
        _wlp(hand, ang_deg, 24, -3), _wlp(hand, ang_deg, 88, -5), _wlp(hand, ang_deg, 120, -1),
        _wlp(hand, ang_deg, 88, 2), _wlp(hand, ang_deg, 24, 2),
    ], fill=p["fire_hi"])


# ===========================================================================
# 1. MINER (Exact Order Miner IK skeleton + Sylvan / Inferno Master Gear)
# ===========================================================================

def build_miner(pack: str) -> None:
    is_syl = (pack == "sylvan")
    p = SYLVAN_PAL if is_syl else INFERNO_PAL
    THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 74.0, 35.0, 33.0, 25.5

    def render(hip, torso_deg, head_tilt, nl, fl, na, fa, pick_deg, sack_b=0.0, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        # Signature faction backpack / ore sack
        sx = (sh[0] + hip[0]) * 0.5 - 32.0
        sy = (sh[1] + hip[1]) * 0.5 + 4.0 + sack_b
        if is_syl:
            d.ellipse((sx - 28, sy - 26, sx + 22, sy + 28), fill=p["leaf_d"])
            d.ellipse((sx - 24, sy - 24, sx + 16, sy + 20), fill=p["leaf_m"])
            d.polygon([(sx - 10, sy - 20), (sx - 2, sy - 35), (sx + 8, sy - 20)], fill=p["gem_m"])
            d.polygon([(sx - 5, sy - 22), (sx - 1, sy - 31), (sx + 4, sy - 22)], fill=p["gem_hi"])
            draw_capsule(d, (sx + 10, sy - 18), (sh[0] + 4, sh[1] + 2), 4.0, 4.0, p["wood_l"])
        else:
            d.ellipse((sx - 30, sy - 26, sx + 22, sy + 28), fill=p["obs_d"])
            d.ellipse((sx - 25, sy - 22, sx + 16, sy + 22), fill=p["cape_m"])
            # Glowing molten ore spilling out top + crack
            d.polygon([(sx - 16, sy - 18), (sx - 6, sy - 34), (sx + 6, sy - 24), (sx + 14, sy - 32), (sx + 16, sy - 16)], fill=p["fire_m"])
            d.polygon([(sx - 10, sy - 20), (sx - 4, sy - 30), (sx + 8, sy - 20)], fill=p["fire_hi"])
            draw_capsule(d, (sx - 14, sy + 4), (sx + 2, sy - 6), 2.5, 2.0, p["fire_m"])

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 8.0, 6.6, p["ink_b"])
        draw_capsule(d, fel, fha, 6.6, 6.0, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"])
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.2, 7.2, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])

        if is_syl:
            _draw_sylvan_hood(d, hd, head_tilt, plume=False)
        else:
            # Forged iron mining helmet with glowing lava visor slit!
            d.polygon([
                _lp(hd, head_tilt, -28, 10), _lp(hd, head_tilt, -28, -16), _lp(hd, head_tilt, -10, -30),
                _lp(hd, head_tilt, 16, -28), _lp(hd, head_tilt, 30, -12), _lp(hd, head_tilt, 28, 14),
                _lp(hd, head_tilt, -20, 14),
            ], fill=p["obs_d"])
            d.polygon([
                _lp(hd, head_tilt, -22, -16), _lp(hd, head_tilt, -6, -26),
                _lp(hd, head_tilt, 14, -24), _lp(hd, head_tilt, 24, -10), _lp(hd, head_tilt, -16, -8),
            ], fill=p["obs_m"])
            # Glowing horizontal orange lava visor grate
            d.polygon([
                _lp(hd, head_tilt, 4, -8), _lp(hd, head_tilt, 27, -7),
                _lp(hd, head_tilt, 26, 2), _lp(hd, head_tilt, 4, 1),
            ], fill=p["fire_m"])
            d.polygon([
                _lp(hd, head_tilt, 8, -5), _lp(hd, head_tilt, 24, -4),
                _lp(hd, head_tilt, 24, -1), _lp(hd, head_tilt, 8, -1),
            ], fill=p["fire_hi"])

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], clamp_ground=clamp)
        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        # Pickaxe
        haft_c = p["wood_m"] if is_syl else p["obs_m"]
        head_d = p["steel_d"]
        head_l = p["steel_l"]
        d.polygon([_wlp(nha, pick_deg, -24, -4.5), _wlp(nha, pick_deg, 96, -4.5), _wlp(nha, pick_deg, 96, 4.5), _wlp(nha, pick_deg, -24, 4.5)], fill=haft_c)
        d.polygon([_wlp(nha, pick_deg, 92, -6), _wlp(nha, pick_deg, 82, -38), _wlp(nha, pick_deg, 70, -48), _wlp(nha, pick_deg, 78, -22), _wlp(nha, pick_deg, 78, 22), _wlp(nha, pick_deg, 70, 48), _wlp(nha, pick_deg, 82, 38), _wlp(nha, pick_deg, 92, 6)], fill=head_d)
        d.polygon([_wlp(nha, pick_deg, 92, -5), _wlp(nha, pick_deg, 84, -34), _wlp(nha, pick_deg, 74, -44), _wlp(nha, pick_deg, 82, -18), _wlp(nha, pick_deg, 82, 18), _wlp(nha, pick_deg, 74, 44), _wlp(nha, pick_deg, 84, 34), _wlp(nha, pick_deg, 92, 5)], fill=head_l)
        draw_capsule(d, sh, nel, 8.2, 7.0, p["ink"])
        draw_capsule(d, nel, nha, 7.0, 6.4, p["ink"])
        return img

    def gen_idle(n=6):
        return [
            render((CX - 4, GY - 108 + math.sin(2 * math.pi * i / n) * 2.5),
                   11 + math.sin(2 * math.pi * i / n) * 1.5, 5 + math.sin(2 * math.pi * i / n),
                   (18, 22 + math.sin(2 * math.pi * i / n) * 2, 0), (-18, 10, 4),
                   (18, 36 + math.sin(2 * math.pi * i / n) * 3), (-12, 32),
                   -62 + math.sin(2 * math.pi * i / n) * 3, math.sin(2 * math.pi * i / n) * 2.0)
            for i in range(n)
        ]

    def gen_walk(n=10):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n
            bob = -8.0 * math.cos(2 * tau)
            c = math.cos(tau)
            out.append(render(
                (CX - 4 + 2.5 * math.sin(2 * tau), GY - 108 + bob),
                17 + 2 * math.cos(2 * tau), 7,
                scissor_leg_angles(tau, 30.0, 46.0), scissor_leg_angles(tau + math.pi, 30.0, 46.0),
                (-10 - 18 * c, 44), (10 + 28 * c, 48), -72 - 14 * c, -bob * 0.5,
            ))
        return out

    def gen_mine(n=10):
        keys = [
            (-4, 0, 12, 4, (22, 26, 0), (-20, 10, 4), (20, 38), (16, 40), -56),
            (-8, 2, 4, -2, (18, 24, 0), (-24, 14, 6), (88, 42), (78, 46), -110),
            (-12, 4, -6, -6, (14, 22, 0), (-28, 16, 8), (144, 34), (132, 38), -150),
            (-12, 4, -8, -8, (14, 22, 0), (-28, 16, 8), (152, 30), (140, 34), -158),
            (0, 2, 16, 8, (28, 30, 0), (-22, 12, 6), (92, 16), (84, 20), -42),
            (12, 8, 36, 16, (36, 42, 0), (-26, 16, 8), (38, 12), (32, 16), 34),
            (14, 10, 38, 18, (38, 44, 0), (-28, 18, 8), (32, 16), (26, 20), 40),
            (8, 6, 28, 12, (30, 36, 0), (-24, 14, 6), (28, 26), (24, 28), 14),
            (2, 2, 18, 8, (25, 30, 0), (-22, 12, 5), (24, 32), (20, 34), -22),
            (-4, 0, 12, 4, (22, 26, 0), (-20, 10, 4), (20, 38), (16, 40), -56),
        ]
        return [render((CX + hx, GY - 108 + hy), tor, ht, nl, fl, na, fa, pk, hy * 0.4) for hx, hy, tor, ht, nl, fl, na, fa, pk in keys[:n]]

    def gen_die(n=8):
        keys = [
            (0, 0, 4, (16, 18, 0), (-16, 10, 4), (24, 32), (-10, 30), -54),
            (-2, 6, -16, (22, 18, 0), (-8, 12, 4), (44, 22), (18, 24), -62),
            (-4, 18, -34, (32, 20, -4), (10, 14, 0), (58, 14), (36, 18), -56),
            (-6, 36, -50, (44, 22, -8), (26, 16, -4), (66, 10), (48, 14), -40),
            (-8, 56, -66, (58, 20, -12), (44, 18, -8), (72, 8), (60, 10), -20),
            (-10, 72, -78, (70, 16, -16), (60, 16, -12), (76, 8), (70, 8), 0),
            (-10, 82, -85, (80, 12, -20), (74, 12, -16), (82, 6), (78, 6), 10),
            (-10, 84, -87, (84, 10, -20), (78, 10, -16), (84, 4), (82, 4), 14),
        ]
        return [render((CX + hx, GY - 108 + hy), tor, tor * 0.85, nl, fl, na, fa, pk, clamp=True) for hx, hy, tor, nl, fl, na, fa, pk in keys[:n]]

    build_pack_unit_hibit(
        pack=pack, unit="miner",
        actions=[("idle", 6, 10, "cycle", gen_idle), ("walk", 10, 14, "cycle", gen_walk), ("mine", 10, 14, "cycle", gen_mine), ("die", 8, 12, "oneshot", gen_die)],
        ref_action="walk", target_height=74, colors=15, canvas="192x160", canvas_anchor="84,142",
    )


# ===========================================================================
# 2. SWORD (Exact Order Swordwrath IK skeleton + Sylvan / Inferno Master Gear)
# ===========================================================================

def build_sword(pack: str) -> None:
    is_syl = (pack == "sylvan")
    p = SYLVAN_PAL if is_syl else INFERNO_PAL
    THIGH, SHIN, TORSO, UA, FA, HR = 60.0, 58.0, 76.0, 36.0, 34.0, 26.0

    def render(hip, torso_deg, head_tilt, nl, fl, na, fa, sword_deg, phase, wind=0.5, smear_deg=0.0, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        # Signature trailing scarf (Sylvan) or dramatic obsidian-fire cape (Inferno)
        if is_syl:
            neck = (sh[0] - math.sin(tr) * 4, sh[1] - 4)
            draw_flowing_ribbon(d, neck, phase, length=82 + wind * 24, width=10.5, wind=wind, drop=18, col_dark=p["leaf_d"], col_mid=p["leaf_m"], col_light=p["leaf_l"], ground_y=GY, swallowtail=True)
        else:
            draw_heroic_cape(d, sh, hip, phase, wind=wind, col_dark=p["cape_d"], col_mid=p["cape_m"], col_light=p["fire_m"], ground_y=GY)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)

        # Far arm (Sylvan carries carved wooden kite shield; Inferno balances free)
        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 8.2, 7.0, p["ink_b"])
        draw_capsule(d, fel, fha, 7.0, 6.4, p["ink_b"])
        if is_syl:
            _draw_wood_kite_shield(d, (fha[0] + 10, fha[1] - 4), tilt_deg=torso_deg * 0.4, rx=18, ry=38, with_gem=False)

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"])
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.4, 7.4, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])
        if is_syl:
            # Emerald neck scarf collar wrap
            draw_capsule(d, (sh[0] - 12, sh[1] - 6), (sh[0] + 13, sh[1] - 2), 9.0, 8.5, p["leaf_m"])
            draw_capsule(d, (sh[0] - 8, sh[1] - 8), (sh[0] + 10, sh[1] - 5), 5.0, 4.5, p["leaf_l"])
        else:
            # Fiery gold cloak clasp at collar
            draw_capsule(d, (sh[0] - 11, sh[1] - 5), (sh[0] + 12, sh[1] - 1), 8.5, 8.0, p["cape_m"])
            d.ellipse((sh[0] + 3, sh[1] - 8, sh[0] + 13, sh[1] + 2), fill=p["fire_l"])

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], clamp_ground=clamp)

        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        if is_syl:
            _draw_emerald_scimitar(d, nha, sword_deg, smear_deg=smear_deg)
        else:
            _draw_molten_sword(d, nha, sword_deg, smear_deg=smear_deg)
        draw_capsule(d, sh, nel, 8.6, 7.4, p["ink"])
        draw_capsule(d, nel, nha, 7.4, 6.8, p["ink"])
        return img

    def gen_idle(n=8):
        out = []
        for i in range(n):
            ph = i / n
            b = math.sin(2 * math.pi * ph)
            out.append(render((CX - 4, GY - 115 + b * 2.5), 9 + b * 1.5, 4 + b, (22, 24 + b * 2, 0), (-22, 8 - b * 1.5, 4), (24 + b * 2, 28), (28, 34), -34 + b * 2.5, ph, wind=0.45))
        return out

    def gen_run(n=10):
        out = []
        for i in range(n):
            ph = i / n
            tau = 2 * math.pi * ph
            c = math.cos(tau)
            bob = -11.0 * math.cos(2 * tau)
            out.append(render(
                (CX - 4 + 3 * math.sin(2 * tau), GY - 114 + bob),
                18.5 + 2.5 * math.cos(2 * tau), 8 + 2 * math.sin(2 * tau - 0.5),
                scissor_leg_angles(tau, 36.0, 56.0), scissor_leg_angles(tau + math.pi, 36.0, 56.0),
                (-12 - 24 * c, 42 + 18 * max(0.0, -c)), (24 + 14 * c, 44),
                -18 - 34 * math.cos(tau - 0.35), ph, wind=1.05,
            ))
        return out

    def gen_attack(n=10):
        keys = [
            (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34, 0),
            (-10, 2, 2, -2, (18, 22, 0), (-26, 12, 6), (96, 38), (34, 34), -95, 0),
            (-16, 4, -6, -6, (14, 20, 0), (-30, 16, 8), (148, 32), (38, 32), -138, 0),
            (-6, 0, 12, 4, (28, 26, 0), (-24, 10, 6), (118, 12), (24, 38), -72, 44),
            (14, 4, 28, 12, (42, 38, 0), (-34, 12, 14), (62, 4), (16, 42), 8, 76),
            (18, 6, 30, 14, (44, 42, 0), (-36, 14, 16), (36, 8), (18, 40), 32, 36),
            (14, 5, 24, 10, (38, 36, 0), (-32, 12, 12), (28, 16), (22, 38), 24, 0),
            (6, 3, 17, 7, (30, 30, 0), (-26, 10, 8), (26, 22), (24, 36), 2, 0),
            (0, 1, 12, 5, (25, 26, 0), (-24, 9, 6), (25, 26), (26, 36), -20, 0),
            (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34, 0),
        ]
        return [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, wind=0.9 if 3 <= i <= 5 else 0.45, smear_deg=sm) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, sm) in enumerate(keys[:n])]

    def gen_block(n=6):
        keys = [
            (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34),
            (-8, 4, 6, 2, (26, 32, 0), (-26, 12, 6), (48, 52), (44, 36), -68),
            (-12, 7, 4, 1, (30, 38, 0), (-30, 16, 8), (58, 66), (54, 32), -88),
            (-13, 8, 3, 1, (31, 40, 0), (-31, 17, 8), (56, 68), (54, 32), -90),
            (-11, 6, 5, 2, (29, 36, 0), (-29, 15, 7), (54, 62), (48, 34), -84),
            (-6, 2, 8, 3, (24, 28, 0), (-24, 10, 5), (34, 40), (34, 36), -50),
        ]
        return [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, wind=0.45) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw) in enumerate(keys[:n])]

    def gen_leap_attack(n=12):
        keys = [
            (-6, 6, 22, 10, (32, 44, 0), (-24, 28, 10), (14, 34), (24, 38), -28, 0, True),
            (-10, 16, 32, 14, (42, 66, 0), (-20, 50, 14), (-12, 46), (34, 38), -52, 0, True),
            (-4, -22, 14, 4, (48, 52, 12), (-32, 22, 28), (115, 36), (32, 34), -108, 0, False),
            (4, -56, 2, -4, (56, 72, 16), (-38, 42, 34), (152, 28), (28, 34), -148, 0, False),
            (12, -68, -4, -6, (50, 68, 14), (-44, 54, 36), (165, 22), (24, 36), -162, 0, False),
            (18, -52, 12, 4, (44, 56, 12), (-46, 58, 34), (138, 14), (20, 38), -110, 50, False),
            (22, -20, 28, 12, (42, 44, 8), (-42, 52, 26), (86, 6), (16, 40), -34, 80, False),
            (24, 10, 40, 18, (48, 66, 0), (-38, 46, 22), (44, 6), (14, 42), 22, 60, True),
            (22, 18, 46, 20, (52, 78, 0), (-42, 56, 26), (30, 10), (16, 40), 34, 0, True),
            (14, 12, 34, 14, (42, 58, 0), (-34, 38, 18), (24, 18), (20, 38), 18, 0, True),
            (4, 4, 20, 8, (30, 36, 0), (-26, 18, 10), (24, 24), (24, 36), -12, 0, True),
            (-4, 0, 10, 4, (22, 24, 0), (-22, 8, 4), (24, 28), (26, 36), -34, 0, True),
        ]
        return [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, wind=1.1 if 2 <= i <= 7 else 0.5, smear_deg=sm, clamp=cg) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, sm, cg) in enumerate(keys[:n])]

    def gen_die(n=8):
        keys = [
            (0, 0, 2, 0, (16, 18, 0), (-16, 10, 4), (30, 30), (20, 34), -42, True),
            (-8, 4, -18, -14, (24, 16, 0), (-6, 8, 4), (48, 22), (30, 26), -58, True),
            (-16, 14, -36, -28, (36, 14, -4), (14, 10, 0), (62, 14), (42, 18), -66, True),
            (-24, 34, -52, -44, (50, 12, -8), (32, 12, -4), (70, 10), (54, 12), -60, False),
            (-30, 62, -68, -60, (66, 12, -14), (52, 14, -10), (74, 8), (64, 10), -46, False),
            (-34, 84, -80, -72, (78, 10, -20), (68, 12, -16), (78, 8), (74, 8), -26, False),
            (-36, 94, -86, -78, (86, 6, -26), (82, 8, -22), (84, 6), (82, 6), 8, False),
            (-36, 96, -88, -80, (88, 4, -28), (86, 6, -24), (86, 4), (84, 4), 16, False),
        ]
        return [render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, wind=0.18, clamp=cg) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, cg) in enumerate(keys[:n])]

    build_pack_unit_hibit(
        pack=pack, unit="sword",
        actions=[("idle", 8, 10, "cycle", gen_idle), ("run", 10, 15, "cycle", gen_run), ("attack", 10, 18, "oneshot", gen_attack), ("block", 6, 12, "oneshot", gen_block), ("leap_attack", 12, 16, "oneshot", gen_leap_attack), ("die", 8, 12, "oneshot", gen_die)],
        ref_action="run", target_height=76, colors=15, canvas="192x160", canvas_anchor="84,142",
    )


# ===========================================================================
# 3. ARCHER (Exact Order Archer IK skeleton + Sylvan / Inferno Master Gear)
# ===========================================================================

def build_archer(pack: str) -> None:
    is_syl = (pack == "sylvan")
    p = SYLVAN_PAL if is_syl else INFERNO_PAL
    THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 74.0, 35.0, 33.0, 25.0

    def render(hip, torso_deg, nl, fl, far_arm, near_arm, bow_deg, pull, has_arrow, phase, wind=0.6, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 27.0, sh[1] - math.cos(tr) * 27.0)

        # Quiver of emerald / flame arrows on back
        qx, qy = sh[0] - 20, sh[1] + 6
        d.polygon([(qx - 10, qy - 20), (qx + 8, qy - 16), (qx + 2, qy + 32), (qx - 14, qy + 26)], fill=p["wood_d"] if is_syl else p["obs_d"])
        fletch_c = p["gem_m"] if is_syl else p["fire_m"]
        for k in (-6, 0, 6):
            d.polygon([(qx + k, qy - 34), (qx + k - 5, qy - 18), (qx + k + 5, qy - 18)], fill=fletch_c)

        # Cloak (Sylvan) or tattered fiery scarf (Inferno)
        if is_syl:
            draw_heroic_cape(d, sh, hip, phase, wind=wind, col_dark=p["leaf_d"], col_mid=p["leaf_m"], col_light=p["leaf_l"], ground_y=GY)
        else:
            draw_flowing_ribbon(d, (sh[0] - 4, sh[1] - 4), phase, length=84 + wind * 24, width=11.0, wind=wind, drop=22, col_dark=p["fire_d"], col_mid=p["fire_m"], col_light=p["fire_l"], ground_y=GY, swallowtail=True)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, far_arm[0])
        fha = pt_from_angle(fel, FA, far_arm[0] + far_arm[1])
        draw_capsule(d, sh, fel, 7.6, 6.2, p["ink_b"])
        draw_capsule(d, fel, fha, 6.2, 5.8, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"], r_base=9.6, r_chest_add=3.4)
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])
        if is_syl:
            _draw_sylvan_hood(d, hd, torso_deg * 0.4, plume=True)
        else:
            # Flame scarf wrap around neck
            draw_capsule(d, (sh[0] - 12, sh[1] - 6), (sh[0] + 12, sh[1] - 2), 9.0, 8.5, p["fire_d"])
            draw_capsule(d, (sh[0] - 8, sh[1] - 7), (sh[0] + 9, sh[1] - 4), 5.0, 4.5, p["fire_m"])

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], clamp_ground=clamp)
        nel = pt_from_angle(sh, UA, near_arm[0])
        nha = pt_from_angle(nel, FA, near_arm[0] + near_arm[1])

        # Bow + glowing faction arrow
        bend = pull * 16.0
        top_tip = _wlp(fha, bow_deg, -10 - bend, -58)
        bot_tip = _wlp(fha, bow_deg, -10 - bend, 58)
        top_mid = _wlp(fha, bow_deg, 14 - bend * 0.3, -30)
        bot_mid = _wlp(fha, bow_deg, 14 - bend * 0.3, 30)
        grip = _wlp(fha, bow_deg, 8, 0)
        nock = nha if pull > 0.05 else _wlp(fha, bow_deg, -10 - bend, 0)
        str_c = p["stone_l"] if is_syl else p["obs_l"]
        draw_capsule(d, top_tip, nock, 2.4, 2.4, str_c)
        draw_capsule(d, nock, bot_tip, 2.4, 2.4, str_c)
        bd_c = p["wood_d"] if is_syl else p["obs_d"]
        bm_c = p["wood_m"] if is_syl else p["obs_m"]
        for a, b, r0, r1 in [(top_tip, top_mid, 4.2, 6.2), (top_mid, grip, 6.2, 6.8), (grip, bot_mid, 6.8, 6.2), (bot_mid, bot_tip, 6.2, 4.2)]:
            draw_capsule(d, a, b, r0, r1, bd_c)
            draw_capsule(d, (a[0] + 2, a[1]), (b[0] + 2, b[1]), r0 * 0.6, r1 * 0.6, bm_c)

        if has_arrow:
            rad = math.radians(bow_deg)
            ca, sa = math.cos(rad), math.sin(rad)
            nx, ny = -sa, ca
            tip = _wlp(fha, bow_deg, 42 + (1.0 - pull) * 26, 0)
            draw_capsule(d, nock, tip, 3.0, 2.8, p["wood_l"] if is_syl else p["obs_l"])
            tip_out = p["gem_m"] if is_syl else p["fire_m"]
            tip_in = p["gem_hi"] if is_syl else p["fire_hi"]
            d.polygon([(tip[0] + ca * 16, tip[1] + sa * 16), (tip[0] - ca * 2 + nx * 8, tip[1] - sa * 2 + ny * 8), (tip[0] - ca * 2 - nx * 8, tip[1] - sa * 2 - ny * 8)], fill=tip_out)
            d.ellipse((tip[0] - 4, tip[1] - 4, tip[0] + 4, tip[1] + 4), fill=tip_in)
            d.polygon([(nock[0] + ca * 14, nock[1] + sa * 14), (nock[0] + nx * 7, nock[1] + ny * 7), (nock[0] - nx * 7, nock[1] - ny * 7)], fill=fletch_c)

        draw_capsule(d, sh, nel, 7.8, 6.6, p["ink"])
        draw_capsule(d, nel, nha, 6.6, 6.2, p["ink"])
        return img

    def gen_idle(n=8):
        return [render((CX - 4, GY - 114 + math.sin(2 * math.pi * i / n) * 2.2), 7 + math.sin(2 * math.pi * i / n) * 1.2, (18, 18 + math.sin(2 * math.pi * i / n) * 2, 0), (-20, 8, 4), (46, 12), (-8, 44), 12 + math.sin(2 * math.pi * i / n) * 2, 0.0, True, i / n, 0.35) for i in range(n)]

    def gen_run(n=10):
        out = []
        for i in range(n):
            ph = i / n
            tau = 2 * math.pi * ph
            c = math.cos(tau)
            out.append(render((CX - 4 + 3 * math.sin(2 * tau), GY - 114 - 10 * math.cos(2 * tau)), 17 + 2 * math.cos(2 * tau), scissor_leg_angles(tau, 35, 54), scissor_leg_angles(tau + math.pi, 35, 54), (34 + 16 * c, 24), (-16 - 24 * c, 54), 18 - 10 * c, 0.0, False, ph, 1.0))
        return out

    def gen_attack(n=10):
        keys = [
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
        return [render((CX + hx, GY - 114), tor, (22, 22, 0), (-24, 10, 4), fa, na, bd, pl, ha, i / n, 0.5) for i, (hx, tor, fa, na, bd, pl, ha) in enumerate(keys[:n])]

    def gen_die(n=8):
        keys = [
            (0, 0, 4, (16, 18, 0), (-16, 10, 4), (44, 14), (-10, 40), 12),
            (-2, 6, -16, (22, 18, 0), (-8, 12, 4), (60, 10), (16, 28), -10),
            (-4, 18, -34, (32, 20, -4), (10, 14, 0), (72, 8), (36, 18), -28),
            (-6, 36, -50, (44, 22, -8), (26, 16, -4), (78, 6), (50, 14), -44),
            (-8, 56, -66, (58, 20, -12), (44, 18, -8), (82, 6), (62, 10), -58),
            (-10, 74, -78, (70, 16, -16), (60, 16, -12), (84, 6), (72, 8), -70),
            (-10, 84, -85, (80, 12, -20), (74, 12, -16), (86, 4), (80, 6), -78),
            (-10, 86, -87, (84, 10, -20), (78, 10, -16), (88, 4), (84, 4), -82),
        ]
        return [render((CX + hx, GY - 114 + hy), tor, nl, fl, fa, na, bd, 0.0, False, i / n, 0.15, True) for i, (hx, hy, tor, nl, fl, fa, na, bd) in enumerate(keys[:n])]

    # Faction projectile arrow sprite
    arrow_im = Image.new("RGBA", (32, 12), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arrow_im)
    ad.rectangle((4, 5, 24, 6), fill=p["wood_l"] if is_syl else p["obs_l"])
    ad.polygon([(30, 5), (22, 2), (22, 9)], fill=p["gem_m"] if is_syl else p["fire_m"])
    ad.polygon([(28, 5), (24, 4), (24, 7)], fill=p["gem_hi"] if is_syl else p["fire_hi"])
    ad.polygon([(8, 5), (2, 2), (4, 5), (2, 9)], fill=p["gem_d"] if is_syl else p["fire_d"])

    build_pack_unit_hibit(
        pack=pack, unit="archer",
        actions=[("idle", 8, 10, "cycle", gen_idle), ("run", 10, 15, "cycle", gen_run), ("attack", 10, 16, "oneshot", gen_attack), ("die", 8, 12, "oneshot", gen_die)],
        ref_action="run", target_height=76, colors=15, canvas="192x160", canvas_anchor="84,142",
        extra_items={"arrow": arrow_im},
    )


# ===========================================================================
# 4. SPARTA (Exact Order Spartan 10-Action IK skeleton + Sylvan / Inferno Gear)
# ===========================================================================

def build_sparta(pack: str) -> None:
    is_syl = (pack == "sylvan")
    p = SYLVAN_PAL if is_syl else INFERNO_PAL
    THIGH, SHIN, TORSO, UA, FA, HR = 60.0, 58.0, 78.0, 38.0, 34.0, 26.5

    def draw_polearm(d, hand, ang_deg, grip_shift=0.0, thrust_smear=0.0):
        sh_d = p["wood_d"] if is_syl else p["obs_d"]
        sh_l = p["wood_m"] if is_syl else p["obs_m"]
        b0 = -96.0 + grip_shift
        b1 = 132.0 + grip_shift
        if thrust_smear > 0.05:
            d.polygon([_wlp(hand, ang_deg, b1 + 8, -11), _wlp(hand, ang_deg, b1 + 66 * thrust_smear, 0), _wlp(hand, ang_deg, b1 + 8, 11)], fill=p["gem_m"] if is_syl else p["fire_m"])
            d.polygon([_wlp(hand, ang_deg, b1 + 12, -5), _wlp(hand, ang_deg, b1 + 52 * thrust_smear, 0), _wlp(hand, ang_deg, b1 + 12, 5)], fill=p["gem_hi"] if is_syl else p["fire_hi"])
        d.polygon([_wlp(hand, ang_deg, b0, -4.2), _wlp(hand, ang_deg, b1, -4.2), _wlp(hand, ang_deg, b1, 4.2), _wlp(hand, ang_deg, b0, 4.2)], fill=sh_d)
        d.polygon([_wlp(hand, ang_deg, b0, -4.0), _wlp(hand, ang_deg, b1, -4.0), _wlp(hand, ang_deg, b1, -0.5), _wlp(hand, ang_deg, b0, -0.5)], fill=sh_l)
        if is_syl:
            # Glowing emerald leaf crystal spearhead
            d.polygon([_wlp(hand, ang_deg, b1 - 4, -13), _wlp(hand, ang_deg, b1 + 38, 0), _wlp(hand, ang_deg, b1 - 4, 13), _wlp(hand, ang_deg, b1 - 12, 0)], fill=p["gem_d"])
            d.polygon([_wlp(hand, ang_deg, b1 - 2, -8), _wlp(hand, ang_deg, b1 + 32, 0), _wlp(hand, ang_deg, b1 - 2, 8)], fill=p["gem_m"])
            d.polygon([_wlp(hand, ang_deg, b1 + 2, -4), _wlp(hand, ang_deg, b1 + 24, 0), _wlp(hand, ang_deg, b1 + 2, 4)], fill=p["gem_hi"])
        else:
            # Blazing flaming fire-halberd head!
            d.polygon([_wlp(hand, ang_deg, b1 - 14, -4), _wlp(hand, ang_deg, b1 + 42, 0), _wlp(hand, ang_deg, b1 - 14, 6)], fill=p["fire_d"])
            d.polygon([_wlp(hand, ang_deg, b1 - 12, -26), _wlp(hand, ang_deg, b1 + 18, -22), _wlp(hand, ang_deg, b1 + 26, -4), _wlp(hand, ang_deg, b1 - 14, -4)], fill=p["fire_d"])
            d.polygon([_wlp(hand, ang_deg, b1 - 6, -20), _wlp(hand, ang_deg, b1 + 14, -16), _wlp(hand, ang_deg, b1 + 34, 0), _wlp(hand, ang_deg, b1 - 6, 2)], fill=p["fire_m"])
            d.polygon([_wlp(hand, ang_deg, b1 + 2, -10), _wlp(hand, ang_deg, b1 + 26, 0), _wlp(hand, ang_deg, b1 + 2, 2)], fill=p["fire_hi"])

    def render(hip, torso_deg, head_tilt, nl, fl, weapon_arm, shield_arm, weapon="spear", weapon_deg=-74.0, grip_shift=0.0, thrust_smear=0.0, slash_smear=0.0, shield_offset=(14.0, -4.0), shield_tilt=0.0, shield_rx=22.0, shield_fallen=0.0, weapon_over_shield=True, phase=0.0, wind=0.5, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, r_thigh=11.5, r_shin=9.0, clamp_ground=clamp)
        wel = pt_from_angle(sh, UA, weapon_arm[0])
        wha = pt_from_angle(wel, FA, weapon_arm[0] + weapon_arm[1])
        if not weapon_over_shield:
            if weapon == "spear":
                draw_polearm(d, wha, weapon_deg, grip_shift=grip_shift, thrust_smear=thrust_smear)
            elif weapon == "sword":
                (_draw_emerald_scimitar if is_syl else _draw_molten_sword)(d, wha, weapon_deg, smear_deg=slash_smear)
        draw_capsule(d, sh, wel, 9.0, 7.8, p["ink_b"])
        draw_capsule(d, wel, wha, 7.8, 7.0, p["ink_b"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["rim"], r_base=11.4, r_chest_add=4.2)
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 9.0, 8.0, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])
        if is_syl:
            _draw_deer_antlers(d, hd, head_tilt, scale=1.0)

        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], p["rim"], r_thigh=11.8, r_shin=9.2, clamp_ground=clamp)

        sel = pt_from_angle(sh, UA, shield_arm[0])
        sha = pt_from_angle(sel, FA, shield_arm[0] + shield_arm[1])
        draw_capsule(d, sh, sel, 9.2, 8.0, p["ink"])
        draw_capsule(d, sel, sha, 8.0, 7.2, p["ink"])
        sc = (sha[0] + shield_offset[0], sha[1] + shield_offset[1])
        if is_syl:
            _draw_wood_kite_shield(d, sc, tilt_deg=shield_tilt, rx=shield_rx, ry=56.0, with_gem=True, fallen=shield_fallen)
        else:
            _draw_obsidian_tower_shield(d, sc, tilt_deg=shield_tilt, rx=shield_rx + 2, ry=60.0, fallen=shield_fallen)

        if weapon_over_shield:
            if weapon == "spear":
                draw_polearm(d, wha, weapon_deg, grip_shift=grip_shift, thrust_smear=thrust_smear)
            elif weapon == "sword":
                (_draw_emerald_scimitar if is_syl else _draw_molten_sword)(d, wha, weapon_deg, smear_deg=slash_smear)
            draw_capsule(d, wel, wha, 7.8, 7.2, p["ink"])
        return img

    def gen_idle(n=6):
        return [render((CX - 4, GY - 117 + math.sin(2 * math.pi * i / n) * 2), 6 + math.sin(2 * math.pi * i / n) * 1.2, 2 + math.sin(2 * math.pi * i / n) * 0.8, (22, 18 + math.sin(2 * math.pi * i / n) * 1.5, 0), (-22, 8, 4), (58 + math.sin(2 * math.pi * i / n) * 2, 62), (26, 46 + math.sin(2 * math.pi * i / n) * 2), "spear", -74 + math.sin(2 * math.pi * i / n) * 1.5, -16, shield_offset=(12, -4), shield_tilt=-4, shield_rx=22, weapon_over_shield=False, phase=i / n, wind=0.35) for i in range(n)]

    def gen_run(n=8):
        out = []
        for i in range(n):
            ph = i / n
            tau = 2 * math.pi * ph
            c = math.cos(tau)
            out.append(render((CX - 4 + 3 * math.sin(2 * tau), GY - 116 - 10.5 * math.cos(2 * tau)), 18 + 2.5 * math.cos(2 * tau), 7 + 1.5 * math.sin(2 * tau), scissor_leg_angles(tau, 35, 54), scissor_leg_angles(tau + math.pi, 35, 54), (-18 - 10 * c, 128 + 8 * c), (32 + 10 * c, 44 - 6 * c), "spear", 4 + 4 * c, 10, shield_offset=(15, -4), shield_tilt=8, shield_rx=21, weapon_over_shield=True, phase=ph, wind=1.05))
        return out

    def gen_block(n=8):
        keys = [(-4, 0, 8, (24, 22, 0), (-22, 8, 4), (54, 66), (28, 46), -66, 14, 22, -2), (-8, 8, 12, (34, 42, 0), (-30, 18, 8), (18, 110), (48, 36), -14, 20, 25, 4), (-12, 14, 15, (40, 56, 0), (-34, 24, 12), (4, 126), (56, 28), -4, 24, 27, 6), (-13, 15, 16, (42, 58, 0), (-36, 26, 12), (2, 128), (58, 26), -2, 25, 27, 7), (-12, 15, 16, (42, 58, 0), (-35, 25, 12), (4, 126), (57, 28), -3, 24, 27, 6), (-10, 12, 14, (38, 50, 0), (-32, 22, 10), (14, 118), (50, 34), -12, 21, 25, 4), (-6, 5, 10, (30, 34, 0), (-26, 14, 6), (36, 92), (38, 42), -40, 16, 23, 0), (-4, 0, 8, (24, 22, 0), (-22, 8, 4), (54, 66), (28, 46), -66, 14, 22, -2)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.4, nl, fl, wa, sa, "spear", wd, 8, shield_offset=(sx, -6), shield_tilt=st, shield_rx=srx, weapon_over_shield=True, phase=i / n, wind=0.45) for i, (hx, hy, tor, nl, fl, wa, sa, wd, sx, srx, st) in enumerate(keys[:n])]

    def gen_jab(n=6):
        keys = [(-4, 0, 8, (24, 22, 0), (-24, 10, 4), (8, 122), (38, 40), -4, 4, 0.0, 4), (-12, 3, 4, (22, 26, 0), (-30, 14, 8), (-34, 138), (46, 36), -6, -24, 0.0, 6), (12, 4, 22, (40, 40, 0), (-36, 12, 12), (98, 8), (34, 46), 2, 34, 1.0, 10), (16, 4, 24, (42, 42, 0), (-38, 14, 14), (104, 4), (30, 48), 3, 38, 0.6, 10), (6, 2, 16, (32, 32, 0), (-30, 12, 8), (52, 68), (36, 44), 0, 14, 0.0, 6), (-4, 0, 8, (24, 22, 0), (-24, 10, 4), (8, 122), (38, 40), -4, 4, 0.0, 4)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.4, nl, fl, wa, sa, "spear", wd, gs, sm, shield_offset=(16, -4), shield_tilt=st, shield_rx=22, weapon_over_shield=True, phase=i / n, wind=0.85 if 2 <= i <= 3 else 0.5) for i, (hx, hy, tor, nl, fl, wa, sa, wd, gs, sm, st) in enumerate(keys[:n])]

    def gen_throw(n=8):
        keys = [(-4, 0, 6, (24, 22, 0), (-24, 10, 4), (6, 124), (36, 42), True, -10, 4, 2), (-14, 3, -10, (20, 20, 0), (-32, 16, 8), (-42, 168), (52, 26), True, -24, -14, -10), (-16, 4, -14, (18, 20, 0), (-34, 18, 10), (-50, 178), (58, 20), True, -20, -20, -14), (6, 2, 14, (36, 34, 0), (-32, 12, 12), (128, 18), (24, 48), True, -4, 24, 6), (18, 5, 28, (44, 44, 0), (-38, 16, 16), (92, 6), (6, 56), False, 0, 0, 14), (16, 5, 26, (42, 42, 0), (-36, 14, 14), (78, 12), (14, 52), False, 0, 0, 12), (6, 2, 16, (32, 30, 0), (-28, 12, 8), (42, 34), (26, 46), False, 0, 0, 6), (-2, 0, 8, (24, 22, 0), (-24, 10, 4), (20, 40), (32, 44), False, 0, 0, 2)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.45, nl, fl, wa, sa, "spear" if hs else "none", wd, gs, shield_offset=(14, -4), shield_tilt=st, shield_rx=21, weapon_over_shield=True, phase=i / n, wind=1.05 if 3 <= i <= 5 else 0.55) for i, (hx, hy, tor, nl, fl, wa, sa, hs, wd, gs, st) in enumerate(keys[:n])]

    def gen_draw_sword(n=8):
        keys = [(-4, 0, 8, (18, 36), (32, 42), "none", 0), (-6, 1, 10, (-12, 62), (34, 40), "none", 0), (-6, 2, 12, (-18, 72), (36, 38), "sword", 52), (-4, 1, 10, (10, 62), (34, 40), "sword", 18), (0, 0, 8, (44, 42), (30, 44), "sword", -38), (2, 0, 10, (62, 28), (28, 46), "sword", -58), (0, 0, 10, (42, 32), (30, 44), "sword", -36), (-4, 0, 8, (28, 34), (32, 42), "sword", -26)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.4, (22, 20, 0), (-22, 8, 4), wa, sa, wp, wd, shield_offset=(13, -4), shield_tilt=2, weapon_over_shield=True, phase=i / n, wind=0.45) for i, (hx, hy, tor, wa, sa, wp, wd) in enumerate(keys[:n])]

    def gen_draw_spear(n=8):
        keys = [(-4, 0, 8, (28, 34), (32, 42), "sword", -26), (-6, 1, 10, (-10, 64), (34, 40), "sword", 38), (-6, 1, 8, (-18, 56), (34, 40), "none", 0), (-4, 0, 6, (12, 86), (32, 42), "spear", -112), (-2, 0, 6, (34, 82), (30, 44), "spear", -94), (0, 0, 6, (52, 70), (28, 46), "spear", -80), (-2, 0, 6, (56, 66), (27, 46), "spear", -76), (-4, 0, 6, (58, 62), (26, 46), "spear", -74)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.4, (22, 20, 0), (-22, 8, 4), wa, sa, wp, wd, -14, shield_offset=(13, -4), shield_tilt=-2, weapon_over_shield=(wp != "spear"), phase=i / n, wind=0.45) for i, (hx, hy, tor, wa, sa, wp, wd) in enumerate(keys[:n])]

    def gen_slash_down(n=8):
        keys = [(-4, 0, 8, (24, 22, 0), (-24, 10, 4), (28, 34), (32, 42), -26, 0, 2), (-10, 3, -2, (20, 22, 0), (-30, 14, 8), (134, 34), (20, 46), -128, 0, -8), (-6, 1, 10, (30, 28, 0), (-26, 12, 6), (116, 12), (16, 48), -68, 48, 0), (14, 5, 26, (44, 44, 0), (-38, 14, 14), (66, 4), (10, 52), 12, 74, 10), (18, 6, 28, (46, 46, 0), (-40, 16, 16), (38, 8), (12, 50), 36, 32, 12), (10, 3, 20, (36, 36, 0), (-32, 12, 10), (30, 18), (22, 46), 18, 0, 8), (2, 1, 12, (28, 26, 0), (-26, 10, 6), (28, 28), (28, 44), -12, 0, 4), (-4, 0, 8, (24, 22, 0), (-24, 10, 4), (28, 34), (32, 42), -26, 0, 2)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.45, nl, fl, wa, sa, "sword", wd, slash_smear=sm, shield_offset=(12, -4), shield_tilt=st, shield_rx=20, weapon_over_shield=True, phase=i / n, wind=0.95 if 2 <= i <= 4 else 0.5) for i, (hx, hy, tor, nl, fl, wa, sa, wd, sm, st) in enumerate(keys[:n])]

    def gen_slash_jab(n=6):
        keys = [(-4, 0, 8, (24, 22, 0), (-24, 10, 4), (26, 36), (32, 42), -24, 14, 2), (-10, 3, 6, (26, 28, 0), (-30, 14, 8), (-10, 72), (50, 34), -8, 24, 10), (14, 4, 22, (42, 40, 0), (-36, 14, 12), (90, 4), (44, 38), 2, 22, 12), (16, 4, 24, (44, 42, 0), (-38, 16, 14), (94, 2), (38, 40), 6, 18, 10), (4, 1, 14, (32, 28, 0), (-28, 12, 8), (48, 24), (34, 42), -14, 15, 4), (-4, 0, 8, (24, 22, 0), (-24, 10, 4), (26, 36), (32, 42), -24, 14, 2)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.4, nl, fl, wa, sa, "sword", wd, shield_offset=(sx, -4), shield_tilt=st, shield_rx=23, weapon_over_shield=True, phase=i / n, wind=0.85 if 1 <= i <= 3 else 0.45) for i, (hx, hy, tor, nl, fl, wa, sa, wd, sx, st) in enumerate(keys[:n])]

    def gen_die(n=8):
        keys = [(0, 0, 4, (18, 18, 0), (-18, 10, 4), (24, 44), (30, 38), -16), (-2, 6, -16, (24, 18, 0), (-8, 12, 4), (44, 26), (36, 32), -32), (-4, 18, -34, (34, 20, -4), (10, 14, 0), (58, 16), (48, 22), -44), (-4, 36, -50, (44, 22, -8), (26, 16, -4), (66, 10), (58, 14), -32), (-2, 56, -66, (58, 20, -12), (44, 18, -8), (72, 8), (68, 10), -14), (0, 74, -78, (70, 16, -16), (60, 16, -12), (78, 8), (74, 8), 2), (2, 84, -85, (80, 12, -20), (74, 12, -16), (82, 6), (80, 6), 10), (2, 86, -87, (84, 10, -20), (78, 10, -16), (84, 4), (82, 4), 14)]
        return [render((CX + hx, GY - 117 + hy), tor, tor * 0.82, nl, fl, wa, sa, "sword", wd, shield_offset=(12, -2), shield_tilt=0, shield_rx=21, shield_fallen=max(0.0, (i - 2) / 5.0), weapon_over_shield=True, phase=i / n, wind=0.18, clamp=True) for i, (hx, hy, tor, nl, fl, wa, sa, wd) in enumerate(keys[:n])]

    # Thrown faction spear projectile
    spear_im = Image.new("RGBA", (68, 16), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spear_im)
    sd.rectangle((7, 7, 48, 9), fill=p["wood_d"] if is_syl else p["obs_d"])
    sd.rectangle((7, 7, 48, 7), fill=p["wood_m"] if is_syl else p["obs_m"])
    sd.polygon([(66, 8), (46, 3), (46, 13)], fill=p["gem_m"] if is_syl else p["fire_m"])
    sd.polygon([(64, 8), (48, 5), (48, 10)], fill=p["gem_hi"] if is_syl else p["fire_hi"])

    build_pack_unit_hibit(
        pack=pack, unit="sparta",
        actions=[("idle", 6, 10, "cycle", gen_idle), ("run", 8, 14, "cycle", gen_run), ("block", 8, 12, "oneshot", gen_block), ("jab", 6, 16, "oneshot", gen_jab), ("throw", 8, 16, "oneshot", gen_throw), ("draw_sword", 8, 14, "oneshot", gen_draw_sword), ("slash_down", 8, 18, "oneshot", gen_slash_down), ("slash_jab", 6, 16, "oneshot", gen_slash_jab), ("draw_spear", 8, 14, "oneshot", gen_draw_spear), ("die", 8, 12, "oneshot", gen_die)],
        ref_action="run", target_height=84, colors=16, canvas="192x160", canvas_anchor="84,142",
        extra_items={"spear": spear_im},
    )


# ===========================================================================
# 5. MAGE (Exact Order Mage IK skeleton + Sylvan Druid / Inferno Pyromancer)
# ===========================================================================

def build_mage(pack: str) -> None:
    is_syl = (pack == "sylvan")
    p = SYLVAN_PAL if is_syl else INFERNO_PAL
    THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 76.0, 35.0, 33.0, 25.5

    def draw_staff(d, hand, ang_deg, orb_glow):
        st_d = p["wood_d"] if is_syl else p["obs_d"]
        st_m = p["wood_m"] if is_syl else p["obs_m"]
        d.polygon([_wlp(hand, ang_deg, -82, -5), _wlp(hand, ang_deg, 88, -5), _wlp(hand, ang_deg, 88, 5), _wlp(hand, ang_deg, -82, 5)], fill=st_d)
        d.polygon([_wlp(hand, ang_deg, -80, -5), _wlp(hand, ang_deg, 88, -5), _wlp(hand, ang_deg, 88, -1), _wlp(hand, ang_deg, -80, -1)], fill=st_m)
        orb = _wlp(hand, ang_deg, 102, 0)
        if is_syl:
            # Gnarled wood prongs cradling bright glowing emerald crystal!
            d.polygon([_wlp(hand, ang_deg, 78, -12), _wlp(hand, ang_deg, 102, -18), _wlp(hand, ang_deg, 96, -5), _wlp(hand, ang_deg, 96, 5), _wlp(hand, ang_deg, 102, 18), _wlp(hand, ang_deg, 78, 12)], fill=p["wood_m"])
            r_o = 17 + 15 * orb_glow
            d.polygon([(orb[0], orb[1] - r_o * 1.25), (orb[0] + r_o * 0.78, orb[1]), (orb[0], orb[1] + r_o * 1.25), (orb[0] - r_o * 0.78, orb[1])], fill=p["gem_d"])
            d.polygon([(orb[0], orb[1] - r_o * 0.92), (orb[0] + r_o * 0.54, orb[1]), (orb[0], orb[1] + r_o * 0.92), (orb[0] - r_o * 0.54, orb[1])], fill=p["gem_m"])
            d.polygon([(orb[0], orb[1] - r_o * 0.50), (orb[0] + r_o * 0.28, orb[1]), (orb[0], orb[1] + r_o * 0.50), (orb[0] - r_o * 0.28, orb[1])], fill=p["gem_hi"])
        else:
            # Iron fire brazier torch head blazing with fire!
            d.polygon([_wlp(hand, ang_deg, 76, -13), _wlp(hand, ang_deg, 98, -16), _wlp(hand, ang_deg, 98, 16), _wlp(hand, ang_deg, 76, 13)], fill=p["obs_m"])
            r_o = 17 + 16 * orb_glow
            d.ellipse((orb[0] - r_o, orb[1] - r_o, orb[0] + r_o, orb[1] + r_o), fill=p["fire_d"])
            d.ellipse((orb[0] - r_o * 0.72, orb[1] - r_o * 0.72, orb[0] + r_o * 0.72, orb[1] + r_o * 0.72), fill=p["fire_m"])
            d.ellipse((orb[0] - r_o * 0.42, orb[1] - r_o * 0.42, orb[0] + r_o * 0.42, orb[1] + r_o * 0.42), fill=p["fire_hi"])

    def render(hip, torso_deg, head_tilt, nl, fl, na, fa, staff_deg, orb_glow, phase, float_amt=0.0, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, p["ink_b"], None, clamp_ground=clamp)
        if is_syl:
            draw_pleated_robe(d, hip, sh, phase, float_amt=float_amt, col_dark=p["leaf_d"], col_mid=p["leaf_m"], col_light=p["leaf_l"], col_trim=p["gem_m"], ground_y=GY)
        else:
            draw_pleated_robe(d, hip, sh, phase, float_amt=float_amt, col_dark=p["ash_d"], col_mid=p["ash_m"], col_light=p["ash_l"], col_trim=p["fire_m"], ground_y=GY)
        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, p["ink"], None, clamp_ground=clamp)

        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 8.2, 7.6, p["leaf_d"] if is_syl else p["ash_d"])
        draw_capsule(d, fel, fha, 7.6, 6.4, p["ink_b"])
        # Floating magic wisp in off-hand palm!
        if orb_glow > 0.2:
            rw = 8 + 10 * orb_glow
            d.ellipse((fha[0] - rw, fha[1] - rw - 10, fha[0] + rw, fha[1] + rw - 10), fill=p["gem_m"] if is_syl else p["fire_m"])
            d.ellipse((fha[0] - rw * 0.5, fha[1] - rw * 0.5 - 10, fha[0] + rw * 0.5, fha[1] + rw * 0.5 - 10), fill=p["gem_hi"] if is_syl else p["fire_hi"])

        draw_curved_torso(d, hip, sh, torso_deg, p["ink"], p["leaf_l"] if is_syl else p["ash_l"], r_base=10.0, r_chest_add=3.2)
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, p["ink"])
        d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=p["ink"])
        # Hooded Druid (Sylvan) or Hooded Ash Pyromancer (Inferno)
        if is_syl:
            _draw_sylvan_hood(d, hd, head_tilt, plume=False)
        else:
            d.polygon([_lp(hd, head_tilt, -38, 12), _lp(hd, head_tilt, -30, -18), _lp(hd, head_tilt, -8, -36), _lp(hd, head_tilt, 18, -28), _lp(hd, head_tilt, 28, -8), _lp(hd, head_tilt, 24, 14), _lp(hd, head_tilt, -22, 20)], fill=p["ash_d"])
            d.polygon([_lp(hd, head_tilt, -32, 6), _lp(hd, head_tilt, -24, -18), _lp(hd, head_tilt, -6, -32), _lp(hd, head_tilt, 16, -24), _lp(hd, head_tilt, 24, -8), _lp(hd, head_tilt, -10, -16)], fill=p["ash_m"])
            d.ellipse((hd[0] - 12, hd[1] - 16, hd[0] + 22, hd[1] + 18), fill=p["ink"])

        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        draw_staff(d, nha, staff_deg, orb_glow)
        draw_capsule(d, sh, nel, 8.6, 8.0, p["leaf_m"] if is_syl else p["ash_m"])
        draw_capsule(d, nel, nha, 7.6, 6.4, p["ink"])
        return img

    def gen_idle(n=6):
        return [render((CX - 4, GY - 110 + math.sin(2 * math.pi * i / n) * 2.5), 5 + math.sin(2 * math.pi * i / n), 3, (12, 12, 0), (-14, 8, 4), (26, 26 + math.sin(2 * math.pi * i / n) * 3), (-12, 32), -84 + math.sin(2 * math.pi * i / n) * 2, 0.25 + 0.15 * math.sin(2 * math.pi * i / n), i / n) for i in range(n)]

    def gen_walk(n=8):
        out = []
        for i in range(n):
            ph = i / n
            tau = 2 * math.pi * ph
            c = math.cos(tau)
            out.append(render((CX - 4, GY - 110 - 6 * math.cos(2 * tau)), 11, 5, scissor_leg_angles(tau, 24, 36), scissor_leg_angles(tau + math.pi, 24, 36), (22 + 12 * c, 28), (-10 - 18 * c, 36), -76 + 8 * c, 0.3, ph, 0.15))
        return out

    def gen_fly(n=8):
        return [render((CX - 4, GY - 142 + math.sin(2 * math.pi * i / n) * 8), 18 + math.sin(2 * math.pi * i / n) * 2, 6, (-16, 24 + math.sin(2 * math.pi * i / n) * 4, 24), (-26, 32 - math.sin(2 * math.pi * i / n) * 4, 28), (36, 24), (-24, 32), -52 + math.sin(2 * math.pi * i / n) * 4, 0.65 + 0.2 * math.sin(2 * math.pi * i / n), i / n, 1.0, False) for i in range(n)]

    def gen_cast_single(n=8):
        keys = [(-4, 0, 6, (26, 26), (-12, 32), -84, 0.30), (-8, 0, 0, (10, 56), (18, 48), -96, 0.55), (-10, -2, -4, (2, 68), (32, 54), -102, 0.85), (-2, 0, 12, (68, 12), (56, 22), -24, 1.00), (6, 2, 18, (86, 4), (70, 12), -4, 1.00), (4, 2, 14, (78, 8), (54, 18), -14, 0.70), (0, 0, 10, (52, 18), (20, 26), -48, 0.45), (-4, 0, 6, (26, 26), (-12, 32), -84, 0.30)]
        return [render((CX + hx, GY - 110 + hy), tor, tor * 0.5, (16, 16, 0), (-18, 10, 4), na, fa, sd, og, i / n, 0.35 if 2 <= i <= 5 else 0.0) for i, (hx, hy, tor, na, fa, sd, og) in enumerate(keys[:n])]

    def gen_cast_aoe(n=10):
        keys = [(0, 0, 6, (26, 26), (-12, 32), -84, 0.35), (0, -8, 0, (74, 34), (62, 38), -90, 0.65), (0, -18, -4, (124, 24), (112, 28), -90, 0.90), (0, -26, -6, (152, 14), (144, 18), -90, 1.15), (0, -28, -6, (156, 12), (148, 16), -90, 1.35), (0, -24, -4, (148, 14), (140, 18), -90, 1.25), (0, -10, 10, (96, 10), (84, 16), -56, 0.95), (0, 0, 14, (62, 18), (38, 24), -68, 0.65), (0, 0, 10, (42, 22), (8, 28), -78, 0.45), (0, 0, 6, (26, 26), (-12, 32), -84, 0.30)]
        return [render((CX - 4, GY - 110 + hy), tor, tor * 0.6, (10, 18, 6 if hy < -10 else 0), (-14, 16, 10 if hy < -10 else 4), na, fa, sd, og, i / n, 1.0 if hy < -10 else 0.1, hy >= -8) for i, (_hx, hy, tor, na, fa, sd, og) in enumerate(keys[:n])]

    def gen_die(n=8):
        keys = [(0, 0, 4, (14, 16, 0), (-14, 10, 4), (26, 26), (-12, 32), -84), (-2, 6, -16, (22, 18, 0), (-8, 12, 4), (44, 18), (16, 26), -66), (-4, 18, -34, (32, 20, -4), (10, 14, 0), (58, 14), (36, 18), -50), (-4, 36, -50, (44, 22, -8), (26, 16, -4), (68, 10), (50, 12), -34), (-2, 56, -66, (58, 20, -12), (44, 18, -8), (74, 8), (62, 10), -18), (0, 72, -78, (70, 16, -16), (60, 16, -12), (78, 8), (72, 8), -4), (2, 80, -85, (80, 12, -20), (74, 12, -16), (82, 6), (80, 6), 4), (2, 82, -87, (84, 10, -20), (78, 10, -16), (84, 4), (82, 4), 8)]
        return [render((CX + hx, GY - 110 + hy), tor, tor * 0.85, nl, fl, na, fa, sd, max(0.0, 0.3 - i * 0.05), i / n, 0.0, True) for i, (hx, hy, tor, nl, fl, na, fa, sd) in enumerate(keys[:n])]

    build_pack_unit_hibit(
        pack=pack, unit="mage",
        actions=[("idle", 6, 10, "cycle", gen_idle), ("walk", 8, 12, "cycle", gen_walk), ("fly", 8, 14, "cycle", gen_fly), ("cast_single", 8, 16, "oneshot", gen_cast_single), ("cast_aoe", 10, 16, "oneshot", gen_cast_aoe), ("die", 8, 12, "oneshot", gen_die)],
        ref_action="walk", target_height=82, colors=15, canvas="192x160", canvas_anchor="84,142",
    )


# ===========================================================================
# 6. GIANT (Exact Order Giant IK skeleton + Sylvan Forest Colossus / Inferno Magma Juggernaut!)
# ===========================================================================

def build_giant(pack: str) -> None:
    is_syl = (pack == "sylvan")
    p = SYLVAN_PAL if is_syl else INFERNO_PAL
    THIGH, SHIN, TORSO, UA, FA, HR = 104.0, 96.0, 128.0, 64.0, 60.0, 42.0

    body_col = (56, 72, 46, 255) if is_syl else p["obs_d"]
    body_back = (36, 48, 32, 255) if is_syl else (24, 22, 30, 255)
    body_rim = p["leaf_m"] if is_syl else p["fire_m"]
    shock_col = p["gem_m"] if is_syl else p["fire_m"]
    shock_hi = p["gem_hi"] if is_syl else p["fire_hi"]

    def draw_giant_weapon(d, hand, ang_deg, smear=0.0):
        _draw_smear(d, hand, ang_deg, smear, 255, 130, shock_col, shock_hi)
        if is_syl:
            # Massive stone-boulder lashed timber war club!
            d.polygon([_wlp(hand, ang_deg, -42, -12), _wlp(hand, ang_deg, 178, -22), _wlp(hand, ang_deg, 178, 22), _wlp(hand, ang_deg, -42, 12)], fill=p["wood_d"])
            d.polygon([_wlp(hand, ang_deg, -36, -9), _wlp(hand, ang_deg, 174, -16), _wlp(hand, ang_deg, 174, 4), _wlp(hand, ang_deg, -36, 4)], fill=p["wood_m"])
            # Huge lashed grey boulder head!
            boulder = [
                _wlp(hand, ang_deg, 152, -38), _wlp(hand, ang_deg, 206, -46), _wlp(hand, ang_deg, 246, -24),
                _wlp(hand, ang_deg, 248, 24), _wlp(hand, ang_deg, 204, 44), _wlp(hand, ang_deg, 152, 36),
            ]
            d.polygon(boulder, fill=p["stone_d"])
            d.polygon([_wlp(hand, ang_deg, 162, -32), _wlp(hand, ang_deg, 204, -38), _wlp(hand, ang_deg, 236, -18), _wlp(hand, ang_deg, 230, 8), _wlp(hand, ang_deg, 162, 10)], fill=p["stone_m"])
            d.polygon([_wlp(hand, ang_deg, 172, -30), _wlp(hand, ang_deg, 206, -34), _wlp(hand, ang_deg, 226, -18), _wlp(hand, ang_deg, 180, -14)], fill=p["stone_l"])
            # Vine/rope binding lashings
            d.polygon([_wlp(hand, ang_deg, 146, -30), _wlp(hand, ang_deg, 164, -34), _wlp(hand, ang_deg, 164, 34), _wlp(hand, ang_deg, 146, 30)], fill=p["wood_l"])
        else:
            # Colossal blazing molten obsidian warhammer!
            d.polygon([_wlp(hand, ang_deg, -54, -10), _wlp(hand, ang_deg, 198, -10), _wlp(hand, ang_deg, 198, 10), _wlp(hand, ang_deg, -54, 10)], fill=p["obs_d"])
            d.polygon([_wlp(hand, ang_deg, -50, -8), _wlp(hand, ang_deg, 196, -8), _wlp(hand, ang_deg, 196, -2), _wlp(hand, ang_deg, -50, -2)], fill=p["obs_m"])
            # Massive hammer head glowing with lava veins
            d.polygon([_wlp(hand, ang_deg, 164, -56), _wlp(hand, ang_deg, 236, -52), _wlp(hand, ang_deg, 240, 52), _wlp(hand, ang_deg, 164, 56)], fill=p["obs_d"])
            d.polygon([_wlp(hand, ang_deg, 174, -46), _wlp(hand, ang_deg, 226, -42), _wlp(hand, ang_deg, 228, 42), _wlp(hand, ang_deg, 174, 46)], fill=p["obs_m"])
            # Glowing molten hammer faces & lava cracks
            d.polygon([_wlp(hand, ang_deg, 168, -56), _wlp(hand, ang_deg, 232, -52), _wlp(hand, ang_deg, 226, -36), _wlp(hand, ang_deg, 174, -38)], fill=p["fire_m"])
            d.polygon([_wlp(hand, ang_deg, 174, 38), _wlp(hand, ang_deg, 226, 36), _wlp(hand, ang_deg, 232, 52), _wlp(hand, ang_deg, 168, 56)], fill=p["fire_m"])
            d.polygon([_wlp(hand, ang_deg, 182, -48), _wlp(hand, ang_deg, 220, -45), _wlp(hand, ang_deg, 218, -38), _wlp(hand, ang_deg, 184, -40)], fill=p["fire_hi"])
            draw_capsule(d, _wlp(hand, ang_deg, 184, -36), _wlp(hand, ang_deg, 214, 36), 5.0, 4.0, p["fire_l"])
            draw_capsule(d, _wlp(hand, ang_deg, 214, -24), _wlp(hand, ang_deg, 188, 28), 4.0, 3.5, p["fire_m"])

    def render(hip, torso_deg, nl, fl, na, fa, club_deg, smear=0.0, stomp_wave=0.0, clamp=True):
        img = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 44.0 + 6.0, sh[1] - math.cos(tr) * 44.0)

        # Far armored leg & arm
        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GGY, body_back, None, r_thigh=23.0, r_shin=19.0, r_foot=15.0, foot_len=38.0, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 19.0, 16.0, body_back)
        draw_capsule(d, fel, fha, 16.0, 15.0, body_back)

        # Massive hulking armored torso
        draw_curved_torso(d, hip, sh, torso_deg, body_col, body_rim, r_base=24.0, r_chest_add=13.0)
        chest = ((hip[0] + sh[0]) * 0.5 + 8, (hip[1] + sh[1]) * 0.5 - 8)
        if is_syl:
            # Mossy shoulder growth + glowing emerald crystal chest core!
            d.ellipse((sh[0] - 32, sh[1] - 24, sh[0] + 24, sh[1] + 22), fill=p["leaf_d"])
            d.ellipse((sh[0] - 24, sh[1] - 20, sh[0] + 18, sh[1] + 12), fill=p["leaf_m"])
            d.polygon([(chest[0], chest[1] - 24), (chest[0] + 16, chest[1]), (chest[0], chest[1] + 24), (chest[0] - 16, chest[1])], fill=p["gem_d"])
            d.polygon([(chest[0], chest[1] - 16), (chest[0] + 10, chest[1]), (chest[0], chest[1] + 16), (chest[0] - 10, chest[1])], fill=p["gem_m"])
            d.polygon([(chest[0], chest[1] - 8), (chest[0] + 5, chest[1]), (chest[0], chest[1] + 8), (chest[0] - 5, chest[1])], fill=p["gem_hi"])
        else:
            # Spiked obsidian pauldrons + blazing molten lava chest fissures!
            d.polygon([(sh[0] - 42, sh[1] - 6), (sh[0] - 34, sh[1] - 42), (sh[0] - 8, sh[1] - 26), (sh[0] + 22, sh[1] - 34), (sh[0] + 28, sh[1] + 14), (sh[0] - 32, sh[1] + 18)], fill=p["obs_m"])
            draw_capsule(d, (chest[0] - 16, chest[1] - 22), (chest[0] + 14, chest[1] + 22), 5.0, 3.5, p["fire_m"])
            draw_capsule(d, (chest[0] + 14, chest[1] - 16), (chest[0] - 12, chest[1] + 16), 4.5, 3.0, p["fire_l"])
            d.ellipse((chest[0] - 10, chest[1] - 10, chest[0] + 10, chest[1] + 10), fill=p["fire_hi"])

        # Head / Helm (Sylvan Antlered Moss-Stone Guardian vs Inferno Horned Lava-Visor Juggernaut)
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 14, hd[1] + math.cos(tr) * 14), 18.0, 16.0, body_col)
        if is_syl:
            d.polygon([_lp(hd, torso_deg * 0.4, -34, -24), _lp(hd, torso_deg * 0.4, 24, -28), _lp(hd, torso_deg * 0.4, 38, 12), _lp(hd, torso_deg * 0.4, 18, 34), _lp(hd, torso_deg * 0.4, -28, 30)], fill=p["stone_d"])
            d.polygon([_lp(hd, torso_deg * 0.4, -26, -20), _lp(hd, torso_deg * 0.4, 20, -24), _lp(hd, torso_deg * 0.4, 32, 8), _lp(hd, torso_deg * 0.4, 14, 24), _lp(hd, torso_deg * 0.4, -20, 20)], fill=p["stone_m"])
            # Glowing emerald eye visor
            d.ellipse((hd[0] + 4, hd[1] - 10, hd[0] + 24, hd[1] + 4), fill=p["gem_m"])
            d.ellipse((hd[0] + 10, hd[1] - 7, hd[0] + 20, hd[1] + 1), fill=p["gem_hi"])
            _draw_deer_antlers(d, hd, torso_deg * 0.4, scale=1.45)
        else:
            d.polygon([_lp(hd, torso_deg * 0.4, -34, -18), _lp(hd, torso_deg * 0.4, -22, -46), _lp(hd, torso_deg * 0.4, 4, -32), _lp(hd, torso_deg * 0.4, 26, -42), _lp(hd, torso_deg * 0.4, 38, 10), _lp(hd, torso_deg * 0.4, 20, 34), _lp(hd, torso_deg * 0.4, -28, 30)], fill=p["obs_d"])
            d.polygon([_lp(hd, torso_deg * 0.4, -24, -18), _lp(hd, torso_deg * 0.4, 20, -26), _lp(hd, torso_deg * 0.4, 30, 8), _lp(hd, torso_deg * 0.4, -18, 16)], fill=p["obs_m"])
            # Iconic T-shaped glowing molten lava helmet visor!
            d.polygon([_lp(hd, torso_deg * 0.4, 2, -10), _lp(hd, torso_deg * 0.4, 32, -8), _lp(hd, torso_deg * 0.4, 30, 2), _lp(hd, torso_deg * 0.4, 2, 0)], fill=p["fire_m"])
            d.polygon([_lp(hd, torso_deg * 0.4, 14, -4), _lp(hd, torso_deg * 0.4, 24, -4), _lp(hd, torso_deg * 0.4, 22, 24), _lp(hd, torso_deg * 0.4, 14, 24)], fill=p["fire_m"])
            d.ellipse((hd[0] + 12, hd[1] - 8, hd[0] + 26, hd[1] + 2), fill=p["fire_hi"])

        # Near armored leg (with mossy knee or molten lava crack highlight!)
        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GGY, body_col, body_rim, r_thigh=24.0, r_shin=19.5, r_foot=16.0, foot_len=38.0, clamp_ground=clamp)

        # Near arm + colossal weapon
        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        draw_giant_weapon(d, nha, club_deg, smear=smear)
        draw_capsule(d, sh, nel, 20.0, 17.0, body_col)
        draw_capsule(d, nel, nha, 17.0, 15.5, body_col)
        draw_capsule(d, sh, nel, 8.0, 6.0, body_rim)

        # Ground shockwave on smash & stomp impact!
        if stomp_wave > 0.05:
            sw = 76.0 + 135.0 * stomp_wave
            sh_h = 34.0 * (1.0 - stomp_wave * 0.4)
            d.polygon([(GCX + 24 - sw, GGY), (GCX + 24 - sw * 0.68, GGY - sh_h), (GCX + 24 - sw * 0.35, GGY - 8), (GCX + 24 + sw * 0.35, GGY - 8), (GCX + 24 + sw * 0.68, GGY - sh_h), (GCX + 24 + sw, GGY)], fill=shock_col)
            d.polygon([(GCX + 24 - sw * 0.72, GGY), (GCX + 24 - sw * 0.48, GGY - sh_h * 0.65), (GCX + 24 + sw * 0.48, GGY - sh_h * 0.65), (GCX + 24 + sw * 0.72, GGY)], fill=shock_hi)
        return img

    def gen_idle(n=6):
        return [render((GCX - 8, GGY - 186 + math.sin(2 * math.pi * i / n) * 4), 14 + math.sin(2 * math.pi * i / n) * 2, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138 + math.sin(2 * math.pi * i / n) * 3) for i in range(n)]

    def gen_walk(n=10):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n
            c = math.cos(tau)
            out.append(render((GCX - 8 + 5 * math.sin(2 * tau), GGY - 186 - 12 * math.cos(2 * tau)), 18 + 3 * math.cos(2 * tau), scissor_leg_angles(tau, 26, 34), scissor_leg_angles(tau + math.pi, 26, 34), (8 - 10 * c, 62), (-6 + 26 * c, 30), -140 - 8 * c))
        return out

    def gen_smash(n=10):
        keys = [(-8, 0, 14, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0, 0.0), (-16, 6, 4, (14, 24, 0), (-24, 14, 6), (94, 48), (82, 52), -148, 0, 0.0), (-22, 8, -6, (10, 22, 0), (-28, 16, 8), (146, 32), (138, 36), -162, 0, 0.0), (-22, 6, -8, (10, 20, 0), (-28, 16, 8), (156, 26), (148, 30), -168, 0, 0.0), (-4, 2, 16, (28, 26, 0), (-22, 12, 6), (112, 14), (104, 18), -82, 58, 0.0), (18, 14, 38, (42, 44, 0), (-32, 18, 8), (54, 8), (48, 12), 8, 86, 0.45), (22, 18, 42, (44, 48, 0), (-34, 20, 8), (36, 10), (32, 14), 26, 0, 0.90), (14, 12, 32, (34, 38, 0), (-28, 16, 6), (32, 20), (26, 22), 16, 0, 0.0), (2, 4, 22, (24, 28, 0), (-24, 12, 5), (22, 38), (6, 24), -48, 0, 0.0), (-8, 0, 14, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0, 0.0)]
        return [render((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, smear=sm, stomp_wave=sw) for hx, hy, tor, nl, fl, na, fa, cd, sm, sw in keys[:n]]

    def gen_stomp(n=10):
        keys = [(-8, 0, 14, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0.0, True), (-12, -4, 8, (42, 68, 8), (-18, 12, 4), (18, 52), (-22, 34), -134, 0.0, False), (-14, -8, 4, (68, 88, 14), (-16, 12, 4), (24, 48), (-28, 38), -130, 0.0, False), (-14, -10, 2, (74, 92, 16), (-16, 12, 4), (26, 46), (-30, 40), -128, 0.0, False), (-4, 2, 16, (44, 42, 6), (-20, 16, 4), (16, 54), (-18, 30), -136, 0.0, False), (6, 14, 24, (32, 34, 0), (-26, 22, 6), (6, 58), (-6, 26), -142, 0.45, True), (8, 16, 26, (34, 38, 0), (-28, 24, 6), (4, 58), (-4, 26), -144, 0.90, True), (2, 8, 20, (26, 30, 0), (-24, 18, 5), (8, 56), (-8, 26), -140, 0.0, True), (-4, 4, 16, (22, 26, 0), (-22, 14, 4), (10, 56), (-10, 26), -138, 0.0, True), (-8, 0, 14, (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0.0, True)]
        return [render((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, stomp_wave=sw, clamp=cl) for hx, hy, tor, nl, fl, na, fa, cd, sw, cl in keys[:n]]

    def gen_die(n=10):
        keys = [(0, 0, 10, (18, 22, 0), (-18, 12, 4), (14, 52), (-10, 28), -136), (-4, 10, -8, (24, 20, 0), (-10, 12, 4), (32, 38), (12, 28), -122), (-8, 26, -24, (32, 20, -4), (8, 14, 0), (48, 26), (30, 22), -104), (-10, 48, -40, (42, 20, -8), (22, 16, -4), (60, 18), (46, 16), -84), (-10, 72, -56, (54, 18, -12), (38, 16, -8), (68, 14), (58, 12), -62), (-10, 96, -68, (64, 16, -16), (52, 16, -12), (74, 10), (68, 10), -40), (-8, 118, -78, (74, 14, -20), (64, 14, -16), (80, 8), (76, 8), -18), (-6, 132, -84, (82, 10, -22), (74, 10, -18), (84, 6), (82, 6), -4), (-6, 138, -87, (86, 8, -22), (80, 8, -18), (86, 4), (84, 4), 4), (-6, 138, -87, (86, 8, -22), (80, 8, -18), (86, 4), (84, 4), 6)]
        return [render((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, clamp=True) for hx, hy, tor, nl, fl, na, fa, cd in keys[:n]]

    build_pack_unit_hibit(
        pack=pack, unit="giant",
        actions=[("idle", 6, 8, "cycle", gen_idle), ("walk", 10, 10, "cycle", gen_walk), ("smash", 10, 14, "oneshot", gen_smash), ("stomp", 10, 14, "oneshot", gen_stomp), ("die", 10, 11, "oneshot", gen_die)],
        ref_action="walk", target_height=142, colors=16, canvas="288x240", canvas_anchor="114,214", role="boss",
    )


def render_review_boards() -> None:
    for pack in ("sylvan", "inferno"):
        units = ["miner", "sword", "archer", "sparta", "mage", "giant"]
        move_act = {"miner": "walk", "sword": "run", "archer": "run", "sparta": "run", "mage": "fly", "giant": "walk"}
        atk_act = {"miner": ("mine", 5), "sword": ("attack", 4), "archer": ("attack", 5), "sparta": ("jab", 2), "mage": ("cast_single", 4), "giant": ("smash", 5)}
        rev = Image.new("RGBA", (860, 1020), (20, 28, 40, 255))
        d = ImageDraw.Draw(rev)
        d.text((16, 12), f"{pack.upper()} PACK — ORDER-SKELETON HI-BIT RIG (IDLE · MOVE · ATTACK · DIE)", fill=(238, 198, 112, 255))
        for ridx, u in enumerate(units):
            cw, ch = (288, 240) if u == "giant" else (192, 160)
            sc = 0.62 if u == "giant" else 0.90
            oy = 40 + ridx * 162
            d.text((16, oy), u.upper(), fill=(140, 226, 174, 255))
            cols = [
                ("idle", 0, (188, 220, 234, 255)),
                (move_act[u], 2, (188, 220, 234, 255)),
                (atk_act[u][0], atk_act[u][1], (38, 48, 64, 255)),
                ("die", 6, (38, 48, 64, 255)),
            ]
            for cidx, (aname, fidx, bgc) in enumerate(cols):
                ox = 92 + cidx * 188
                p = ASSETS / "units" / pack / u / aname / f"{aname}_sheet_1x.png"
                sh = Image.open(p).convert("RGBA")
                fi = min(fidx, max(1, sh.width // cw) - 1)
                fr = sh.crop((fi * cw, 0, (fi + 1) * cw, ch))
                fr_sm = fr.resize((round(cw * sc), round(ch * sc)), Image.Resampling.NEAREST)
                d.rectangle((ox, oy + 14, ox + 180, oy + 156), fill=bgc, outline=(72, 92, 116, 255))
                rev.alpha_composite(fr_sm, (ox + (180 - fr_sm.width) // 2, oy + 154 - fr_sm.height))
        out = BRAIN / f"order_rig_{pack}_review.png"
        rev.save(out)
        print(f"Saved {pack} Order-rig review -> {out}")


def main() -> None:
    for pack in ("sylvan", "inferno"):
        build_miner(pack)
        build_sword(pack)
        build_archer(pack)
        build_sparta(pack)
        build_mage(pack)
        build_giant(pack)
    render_review_boards()


if __name__ == "__main__":
    main()
