"""Shared 2D kinematics math, flat-cel drawing primitives, and Hi-Bit finish runner
for v3 Stickman War unit animation generators.

Each unit supplies its own independent anatomy, gear, palette, and action curves.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
FINISH_SCRIPT = ROOT / ".agents" / "skills" / "video2dsprite" / "scripts" / "finish_frames.py"
SCRATCH_BASE = ROOT / "drafts" / "test_prototypes" / "out" / "v3_units_raw"
OUT_BASE = ROOT / "animation" / "test" / "v3"


def pt_from_angle(origin: tuple[float, float], length: float, angle_deg: float) -> tuple[float, float]:
    """Angle 0° = straight down (+y), positive = forward (+x), negative = backward (-x)."""
    rad = math.radians(angle_deg)
    return (origin[0] + math.sin(rad) * length, origin[1] + math.cos(rad) * length)


def solve_ik_2bone(
    root: tuple[float, float],
    target: tuple[float, float],
    l1: float,
    l2: float,
    bend_dir: float = -1.0,
) -> tuple[tuple[float, float], tuple[float, float]]:
    rx, ry = root
    tx, ty = target
    dx, dy = tx - rx, ty - ry
    dist = math.hypot(dx, dy)
    max_r = (l1 + l2) * 0.996
    min_r = abs(l1 - l2) + 1.0
    if dist < 1e-5:
        dx, dy, dist = 0.0, 1.0, 1.0
    clamped = max(min_r, min(max_r, dist))
    ux, uy = dx / dist, dy / dist
    tx, ty = rx + ux * clamped, ry + uy * clamped
    cos_a = max(-1.0, min(1.0, (l1 * l1 + clamped * clamped - l2 * l2) / (2.0 * l1 * clamped)))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    px, py = -uy * bend_dir, ux * bend_dir
    return (rx + (ux * cos_a + px * sin_a) * l1, ry + (uy * cos_a + py * sin_a) * l1), (tx, ty)


def draw_capsule(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    r0: float,
    r1: float,
    color: tuple[int, int, int, int],
) -> None:
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 1e-4:
        draw.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=color)
        return
    nx, ny = -dy / dist, dx / dist
    draw.polygon(
        [
            (x0 + nx * r0, y0 + ny * r0),
            (x1 + nx * r1, y1 + ny * r1),
            (x1 - nx * r1, y1 - ny * r1),
            (x0 - nx * r0, y0 - ny * r0),
        ],
        fill=color,
    )
    draw.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=color)
    draw.ellipse((x1 - r1, y1 - r1, x1 + r1, y1 + r1), fill=color)


def scissor_leg_angles(phi: float, stride_deg: float = 34.0, knee_lift: float = 54.0) -> tuple[float, float, float]:
    """Natural athletic scissor-stride leg kinematics (zero crouched stomp)."""
    s = math.cos(phi)
    v = math.sin(phi)
    thigh = stride_deg * s + 4.0
    swing = max(0.0, -v)
    kick = max(0.0, -s)
    knee = 11.0 + knee_lift * (swing ** 0.85) + 16.0 * (kick ** 1.4)
    foot = -11.0 * max(0.0, s) + 24.0 * max(0.0, -s) + 10.0 * swing
    return (thigh, knee, foot)


def draw_stick_leg(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    thigh_deg: float,
    knee_bend_deg: float,
    foot_deg: float,
    thigh_l: float,
    shin_l: float,
    ground_y: float,
    body_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int] | None,
    r_thigh: float = 10.8,
    r_shin: float = 8.4,
    r_foot: float = 7.0,
    foot_len: float = 20.0,
    clamp_ground: bool = True,
    greave: tuple[tuple[int, int, int, int], tuple[int, int, int, int]] | None = None,
) -> tuple[tuple[float, float], tuple[float, float]]:
    knee = pt_from_angle(hip, thigh_l, thigh_deg)
    ankle = pt_from_angle(knee, shin_l, thigh_deg - knee_bend_deg)
    if clamp_ground and ankle[1] > ground_y - r_foot:
        ankle = (ankle[0], ground_y - r_foot)
        knee, ankle = solve_ik_2bone(hip, ankle, thigh_l, shin_l, bend_dir=-1.0)

    draw_capsule(draw, hip, knee, r_thigh, r_shin + 0.4, body_col)
    if rim_col is not None:
        draw_capsule(draw, (hip[0] + 3.2, hip[1]), (knee[0] + 3.2, knee[1]), r_thigh * 0.28, r_shin * 0.28, rim_col)
    draw_capsule(draw, knee, ankle, r_shin, r_foot * 0.92, body_col)

    if greave is not None:
        g_main, g_hi = greave
        dx, dy = ankle[0] - knee[0], ankle[1] - knee[1]
        d = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / d, dy / d
        nx, ny = uy, -ux
        p_top = (knee[0] + ux * 4.0, knee[1] + uy * 4.0)
        p_bot = (ankle[0] - ux * 5.0, ankle[1] - uy * 5.0)
        draw.polygon(
            [
                (p_top[0] + nx * 10.0, p_top[1] + ny * 10.0),
                (p_bot[0] + nx * 8.0, p_bot[1] + ny * 8.0),
                (p_bot[0] - nx * 4.0, p_bot[1] - ny * 4.0),
                (p_top[0] - nx * 3.5, p_top[1] - ny * 3.5),
            ],
            fill=g_main,
        )
        draw.polygon(
            [
                (p_top[0] + nx * 10.0, p_top[1] + ny * 10.0),
                (p_bot[0] + nx * 8.0, p_bot[1] + ny * 8.0),
                (p_bot[0] + nx * 3.0, p_bot[1] + ny * 3.0),
                (p_top[0] + nx * 4.0, p_top[1] + ny * 4.0),
            ],
            fill=g_hi,
        )

    fr = math.radians(foot_deg)
    toe = (ankle[0] + math.cos(fr) * foot_len, ankle[1] + math.sin(fr) * foot_len + 2.0)
    if clamp_ground:
        toe = (toe[0], min(ground_y - r_foot * 0.65, toe[1]))
    draw_capsule(draw, ankle, toe, r_foot, r_foot * 0.8, body_col)
    return knee, ankle


def draw_flowing_ribbon(
    draw: ImageDraw.ImageDraw,
    anchor: tuple[float, float],
    phase: float,
    *,
    length: float,
    width: float,
    wind: float,
    drop: float,
    col_dark: tuple[int, int, int, int],
    col_mid: tuple[int, int, int, int],
    col_light: tuple[int, int, int, int] | None = None,
    ground_y: float = 418.0,
    phase_shift: float = 0.0,
    swallowtail: bool = False,
    segs: int = 14,
) -> None:
    """Crisp tapered S-wave scarf/sash/ribbon with crease folds and sharp pointed or forked tip."""
    tau = 2.0 * math.pi * phase + phase_shift
    top_pts: list[tuple[float, float]] = []
    bot_pts: list[tuple[float, float]] = []
    mid_pts: list[tuple[float, float]] = []
    hi_top: list[tuple[float, float]] = []
    hi_bot: list[tuple[float, float]] = []

    for i in range(segs + 1):
        u = i / segs
        # Natural cloth foreshortening on folds
        wave1 = math.sin(tau * 2.0 - u * 4.8) * (3.5 + 11.5 * (u ** 1.15) * max(0.25, wind))
        wave2 = math.sin(tau * 2.0 - u * 8.6 + 1.1) * (1.5 + 3.5 * u * wind)
        x = anchor[0] - u * length
        # Gravity droop curves downward naturally when wind is low, sweeps taut when wind is high
        grav = drop * (1.0 - 0.58 * min(1.0, wind)) * (u ** 1.45)
        yc = min(ground_y - 4.0, anchor[1] + grav + wave1 + wave2)
        # Graceful taper: slight billow at u=0.28 then razor-sharp point at u=1.0
        profile = (1.0 - 0.92 * (u ** 1.45)) * (0.85 + 0.35 * math.sin(u * math.pi * 0.85))
        hh = max(0.8, width * profile)
        ty = min(ground_y - 3.0, yc - hh)
        by = min(ground_y - 2.0, yc + hh)
        top_pts.append((x, ty))
        bot_pts.append((x, by))
        # Crease split shifts smoothly with wave slope so cloth folds read in 3D
        fold_bias = 0.52 + 0.16 * math.cos(tau * 2.0 - u * 4.8)
        mid_pts.append((x, ty + (by - ty) * fold_bias))
        hi_top.append((x, ty))
        hi_bot.append((x, ty + max(1.2, (by - ty) * 0.28)))

    if swallowtail and len(top_pts) >= 4:
        # Sharp V-forked heroic tail (never a blunt vertical cut!)
        tail_x, tail_y = (top_pts[-1][0] + bot_pts[-1][0]) * 0.5, (top_pts[-1][1] + bot_pts[-1][1]) * 0.5
        notch = (top_pts[-3][0], (top_pts[-3][1] + bot_pts[-3][1]) * 0.5)
        upper_tip = (tail_x - 8.0, top_pts[-2][1] - 3.0)
        lower_tip = (tail_x - 5.0, min(ground_y - 2.0, bot_pts[-2][1] + 4.0))
        poly = top_pts[:-1] + [upper_tip, notch, lower_tip] + list(reversed(bot_pts[:-1]))
        draw.polygon(poly, fill=col_dark)
        poly_mid = top_pts[:-1] + [upper_tip, notch] + list(reversed(mid_pts[:-2]))
        draw.polygon(poly_mid, fill=col_mid)
    else:
        # Sharp pointed pennant tip
        tip_x = top_pts[-1][0] - 6.0
        tip_y = (top_pts[-1][1] + bot_pts[-1][1]) * 0.5
        draw.polygon(top_pts[:-1] + [(tip_x, tip_y)] + list(reversed(bot_pts[:-1])), fill=col_dark)
        draw.polygon(top_pts[:-1] + [(tip_x, tip_y)] + list(reversed(mid_pts[:-1])), fill=col_mid)

    if col_light is not None:
        draw.polygon(hi_top[:-1] + list(reversed(hi_bot[:-1])), fill=col_light)


def draw_heroic_cape(
    draw: ImageDraw.ImageDraw,
    shoulder: tuple[float, float],
    hip: tuple[float, float],
    phase: float,
    *,
    wind: float,
    col_dark: tuple[int, int, int, int],
    col_mid: tuple[int, int, int, int],
    col_light: tuple[int, int, int, int],
    ground_y: float = 418.0,
    length_base: float = 74.0,
    length_wind: float = 76.0,
) -> None:
    """Full-length sweeping Spartan battle cape with deep S-wave folds and jagged heroic tail."""
    tau = 2.0 * math.pi * phase
    segs = 14
    length = length_base + length_wind * wind
    w_clamped = max(0.0, min(1.2, wind))

    top_pts: list[tuple[float, float]] = []
    bot_pts: list[tuple[float, float]] = []
    fold1_pts: list[tuple[float, float]] = []
    fold2_pts: list[tuple[float, float]] = []
    hi_pts: list[tuple[float, float]] = []

    for i in range(segs + 1):
        u = i / segs
        # Upper edge sweeps cleanly from shoulder clasp with crisp S-billow
        x_top = shoulder[0] - 10.0 - u * length
        wave_t = math.sin(tau * 2.0 - u * 4.6) * (3.5 + 11.0 * (u ** 1.1) * max(0.25, w_clamped))
        wave_t2 = math.sin(tau * 2.0 - u * 8.2 + 0.9) * (1.2 + 3.2 * u * w_clamped)
        drop_top = (68.0 * (1.0 - 0.72 * min(1.0, w_clamped))) * (u ** 1.25)
        y_top = min(ground_y - 10.0, shoulder[1] + 2.0 + drop_top + wave_t + wave_t2)

        # Lower edge drapes deeper from under-arm/back toward knees/calves
        x_bot = (shoulder[0] - 10.0) * (1.0 - u) + (shoulder[0] - 10.0 - length * (0.86 + 0.10 * min(1.0, w_clamped))) * u
        wave_b = math.sin(tau * 2.0 - u * 4.4 - 0.55) * (4.0 + 12.0 * (u ** 1.15) * max(0.25, w_clamped))
        drape_h = 20.0 + 68.0 * (u ** 0.78) * (1.0 - 0.28 * min(1.0, w_clamped))
        y_bot = min(ground_y - 3.0, y_top + drape_h + wave_b * 0.35)
        if y_bot < y_top + 6.0:
            y_bot = min(ground_y - 2.0, y_top + 6.0)

        top_pts.append((x_top, y_top))
        bot_pts.append((x_bot, y_bot))

        # Interior wave-driven shadow/highlight cloth folds
        f1_r = 0.64 + 0.14 * math.sin(tau * 2.0 - u * 5.0)
        f2_r = 0.34 + 0.10 * math.cos(tau * 2.0 - u * 4.8)
        fold1_pts.append((x_top + (x_bot - x_top) * f1_r, y_top + (y_bot - y_top) * f1_r))
        fold2_pts.append((x_top + (x_bot - x_top) * f2_r, y_top + (y_bot - y_top) * f2_r))
        hi_pts.append((x_top, min(y_bot - 2.0, y_top + 4.0 + 5.0 * u)))

    # Heroic 3-point tattered/pointed trailing hem (never a flat cut!)
    t_end = top_pts[-1]
    b_end = bot_pts[-1]
    span_y = max(10.0, b_end[1] - t_end[1])
    w_tip = math.sin(tau * 2.0 - 5.2) * (6.0 * max(0.3, w_clamped))
    p1 = (t_end[0] - 14.0 - 6.0 * w_clamped, min(ground_y - 5.0, t_end[1] + span_y * 0.08 + w_tip * 0.4))
    n1 = (t_end[0] + 10.0, min(ground_y - 4.0, t_end[1] + span_y * 0.34))
    p2 = (t_end[0] - 18.0 - 8.0 * w_clamped, min(ground_y - 3.0, t_end[1] + span_y * 0.56 - w_tip * 0.3))
    n2 = (b_end[0] + 12.0, min(ground_y - 3.0, t_end[1] + span_y * 0.78))
    p3 = (b_end[0] - 10.0 - 4.0 * w_clamped, min(ground_y - 2.0, b_end[1] + 2.0))

    # Full shadow silhouette
    draw.polygon(top_pts + [p1, n1, p2, n2, p3] + list(reversed(bot_pts)), fill=col_dark)
    # Main mid-crimson billowing body (leaving deep dark underside & lower fold)
    draw.polygon(top_pts + [p1, n1, p2] + list(reversed(fold1_pts)), fill=col_mid)
    # Secondary inner dark crease streak along mid-fold
    crease_top = [((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5) for a, b in zip(fold2_pts[2:], fold1_pts[2:])]
    draw.polygon(crease_top + list(reversed(fold1_pts[2:])), fill=col_dark)
    # Crisp bright scarlet rim light along the wind-catching upper crest
    draw.polygon(top_pts + [p1] + list(reversed(hi_pts)), fill=col_light)


def draw_pleated_robe(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    shoulder: tuple[float, float],
    phase: float,
    *,
    float_amt: float,
    col_dark: tuple[int, int, int, int],
    col_mid: tuple[int, int, int, int],
    col_light: tuple[int, int, int, int],
    col_trim: tuple[int, int, int, int],
    ground_y: float = 418.0,
) -> None:
    """Flowing arcane robe with curved silhouette, undulating multi-pleat hem, and gold trim."""
    tau = 2.0 * math.pi * phase
    sway = math.sin(tau * 2.0) * (7.0 + 9.0 * float_amt)
    hem_y = min(ground_y - 6.0, hip[1] + 94.0 - 12.0 * float_amt)
    sh_y = min(ground_y - 16.0, shoulder[1] + 4.0)
    hip_y = min(ground_y - 12.0, hip[1])

    # Curved left & right side profiles (flares gracefully past waist with fabric drape)
    left_edge = [
        (shoulder[0] - 16, sh_y),
        (hip[0] - 24 + sway * 0.35, (sh_y + hip_y) * 0.55),
        (hip[0] - 36 + sway * 0.75, (hip_y + hem_y) * 0.52),
        (hip[0] - 54 + sway * 1.15, min(ground_y - 3.0, hem_y + 2.0)),
    ]
    right_edge = [
        (shoulder[0] + 13, sh_y + 2.0),
        (hip[0] + 15 + sway * 0.15, (sh_y + hip_y) * 0.55),
        (hip[0] + 22 + sway * 0.35, (hip_y + hem_y) * 0.52),
        (hip[0] + 26 + sway * 0.50, min(ground_y - 4.0, hem_y - 2.0)),
    ]

    # Undulating 5-point pleated bottom hem
    hem_pts = []
    for i in range(6):
        u = i / 5.0
        hx = left_edge[-1][0] * (1.0 - u) + right_edge[-1][0] * u
        ripple = math.sin(u * math.pi * 3.0 - tau * 2.0) * (3.5 + 3.0 * float_amt)
        hy = min(ground_y - 2.0, left_edge[-1][1] * (1.0 - u) + right_edge[-1][1] * u + ripple)
        hem_pts.append((hx, hy))

    # Base deep purple shadow mantle
    draw.polygon(left_edge + hem_pts + list(reversed(right_edge)), fill=col_dark)

    # Central lit cloth panel with curving pleat
    pleat_l = [
        (shoulder[0] - 9, sh_y + 2.0),
        (hip[0] - 14 + sway * 0.3, (sh_y + hip_y) * 0.55),
        (hip[0] - 22 + sway * 0.65, (hip_y + hem_y) * 0.52),
        (hem_pts[1][0], hem_pts[1][1] - 2.0),
    ]
    pleat_r = [
        (shoulder[0] + 9, sh_y + 2.0),
        (hip[0] + 11 + sway * 0.15, (sh_y + hip_y) * 0.55),
        (hip[0] + 16 + sway * 0.3, (hip_y + hem_y) * 0.52),
        (hem_pts[4][0], hem_pts[4][1] - 2.0),
    ]
    draw.polygon(pleat_l + hem_pts[1:5] + list(reversed(pleat_r)), fill=col_mid)

    # Crisp lavender highlight ridge on leading cloth fold
    hi_l = [
        (shoulder[0] - 2, sh_y + 6.0),
        (hip[0] - 3 + sway * 0.25, (sh_y + hip_y) * 0.56),
        (hip[0] - 6 + sway * 0.48, (hip_y + hem_y) * 0.54),
        (hem_pts[2][0], hem_pts[2][1] - 5.0),
    ]
    hi_r = [
        (shoulder[0] + 6, sh_y + 6.0),
        (hip[0] + 6 + sway * 0.18, (sh_y + hip_y) * 0.56),
        (hip[0] + 8 + sway * 0.35, (hip_y + hem_y) * 0.54),
        (hem_pts[3][0], hem_pts[3][1] - 5.0),
    ]
    draw.polygon(hi_l + [hem_pts[3]] + list(reversed(hi_r)), fill=col_light)

    # Gold embroidery trim hugging the wavy pleated hem
    trim_top = [(x, max(sh_y + 8.0, y - 7.5)) for (x, y) in hem_pts]
    draw.polygon(trim_top + list(reversed(hem_pts)), fill=col_trim)


def draw_curved_torso(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    shoulder: tuple[float, float],
    torso_deg: float,
    body_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int] | None,
    r_base: float = 10.5,
    r_chest_add: float = 4.0,
) -> None:
    t_rad = math.radians(torso_deg)
    mid = (
        (hip[0] + shoulder[0]) * 0.5 + math.cos(t_rad) * 4.0,
        (hip[1] + shoulder[1]) * 0.5 + math.sin(t_rad) * 4.0,
    )
    for i in range(10):
        t0, t1 = i / 10, (i + 1) / 10
        def bpt(t: float) -> tuple[float, float]:
            iv = 1.0 - t
            return (
                iv * iv * hip[0] + 2 * iv * t * mid[0] + t * t * shoulder[0],
                iv * iv * hip[1] + 2 * iv * t * mid[1] + t * t * shoulder[1],
            )
        p0, p1 = bpt(t0), bpt(t1)
        r0 = r_base + r_chest_add * math.sin(t0 * math.pi * 0.85) + 1.8 * t0
        r1 = r_base + r_chest_add * math.sin(t1 * math.pi * 0.85) + 1.8 * t1
        draw_capsule(draw, p0, p1, r0, r1, body_col)
        if rim_col is not None:
            draw_capsule(
                draw,
                (p0[0] - math.cos(t_rad) * r0 * 0.52, p0[1] - math.sin(t_rad) * r0 * 0.52),
                (p1[0] - math.cos(t_rad) * r1 * 0.52, p1[1] - math.sin(t_rad) * r1 * 0.52),
                r_base * 0.26,
                r_base * 0.24,
                rim_col,
            )


def build_unit_hibit_set(
    *,
    unit: str,
    actions: list[tuple[str, int, int, str, object]],
    ref_action: str,
    target_height: int = 76,
    colors: int = 16,
    canvas: str = "128x128",
    canvas_anchor: str = "58,116",
    outline: str = "#0b0f17",
    role: str = "hero",
    extra_items: dict[str, Image.Image] | None = None,
) -> Path:
    """Render raw frames for all actions, finish via finish_frames.py hibit with ONE shared palette
    and unified cell/anchor, export 1x sheets, 2x GIFs, master contact sheet, manifest.json, and preview.html.
    """
    scratch_root = SCRATCH_BASE / unit
    out_root = OUT_BASE / unit
    if scratch_root.exists():
        shutil.rmtree(scratch_root)
    if out_root.exists():
        shutil.rmtree(out_root)
    scratch_root.mkdir(parents=True, exist_ok=True)
    out_root.mkdir(parents=True, exist_ok=True)

    action_map = {a[0]: a for a in actions}
    for name, count, _fps, _pol, fn in actions:
        raw_dir = scratch_root / name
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
        # For fallen horizontal die pose, shift canvas anchor slightly right so backward fall never triggers downscale
        eff_anchor = canvas_anchor
        if name == "die":
            ax_s, ay_s = canvas_anchor.split(",")
            eff_anchor = f"{int(ax_s) + 18},{ay_s}"
        cmd = [
            sys.executable,
            str(FINISH_SCRIPT),
            "hibit",
            "--frames",
            str(scratch_root / name),
            "--output-dir",
            str(act_dir),
            "--loop-policy",
            policy,
            "--character",
            f"{unit}_v3",
            "--clip",
            name,
            "--role",
            role,
            "--outline",
            outline,
            "--canvas",
            canvas,
            "--canvas-anchor",
            eff_anchor,
        ]
        if idx == 0:
            cmd += ["--target-height", str(target_height), "--colors", str(colors)]
        else:
            cmd += ["--scale-ref", str(ref_dir), "--no-area-norm", "--palette", str(palette_path)]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        print(f"[{unit}/{name}] rc={res.returncode}")
        if res.returncode not in (0, 4):
            print(res.stderr, file=sys.stderr)
            sys.exit(res.returncode)

        frames_1x = sorted((act_dir / "frames").glob("*.png"))
        imgs_1x = [Image.open(p).convert("RGBA") for p in frames_1x]
        w1, h1 = imgs_1x[0].size
        sheet = Image.new("RGBA", (w1 * len(imgs_1x), h1), (0, 0, 0, 0))
        for i, im in enumerate(imgs_1x):
            sheet.paste(im, (i * w1, 0))
        sheet.save(act_dir / f"{name}_sheet_1x.png")

        gif_frames = []
        for im in imgs_1x:
            up = im.resize((w1 * 2, h1 * 2), Image.Resampling.NEAREST)
            alpha = up.getchannel("A")
            p_im = up.convert("RGB").quantize(colors=32, method=Image.Quantize.MEDIANCUT)
            mask = Image.eval(alpha, lambda a: 255 if a < 128 else 0)
            p_im.paste(255, mask)
            gif_frames.append(p_im)
        if policy != "cycle":
            gif_frames = gif_frames + [gif_frames[-1]] * 4
        gif_frames[0].save(
            act_dir / f"{name}_2x.gif",
            save_all=True,
            append_images=gif_frames[1:],
            duration=int(round(1000 / fps)),
            loop=0,
            transparency=255,
            disposal=2,
        )
        fin = json.loads((act_dir / "finish.json").read_text(encoding="utf-8"))
        results[name] = {
            "action": name,
            "frames": len(imgs_1x),
            "fps": fps,
            "loop": policy == "cycle",
            "frameSize": [w1, h1],
            "anchor": fin["anchor"],
            "sheet": f"{name}/{name}_sheet_1x.png",
            "gif": f"{name}/{name}_2x.gif",
        }

    saved_items: dict[str, str] = {}
    if extra_items:
        items_dir = out_root / "items"
        items_dir.mkdir(parents=True, exist_ok=True)
        for item_name, item_img in extra_items.items():
            item_img.save(items_dir / f"{item_name}.png")
            saved_items[item_name] = f"items/{item_name}.png"

    cw_str, ch_str = canvas.split("x")
    cw_i, ch_i = int(cw_str), int(ch_str)
    # Save ONE clean shared palette.json at unit root, then build contact sheet before purging intermediates
    root_palette = out_root / "palette.json"
    if palette_path.exists():
        shutil.copy2(palette_path, root_palette)
    manifest = {
        "unit": unit,
        "version": "v3_hibit",
        "canvas": [cw_i, ch_i],
        "palette": "palette.json",
        "items": saved_items,
        "actions": [results[a[0]] for a in actions],
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _make_contact(out_root, manifest)
    _write_preview(out_root, manifest)

    # Keep v3 clean: remove per-action intermediate frames/, review-contact.png, finish.json, and dup palette.json
    for name, _, _, _, _ in actions:
        act_dir = out_root / name
        frames_dir = act_dir / "frames"
        if frames_dir.exists():
            shutil.rmtree(frames_dir)
        for clutter in ("review-contact.png", "finish.json", "palette.json"):
            cp = act_dir / clutter
            if cp.exists():
                cp.unlink()

    print(f"Finished v3 {unit} ({len(actions)} actions) -> {out_root}")
    return out_root


def _make_contact(out_root: Path, manifest: dict) -> None:
    cw, ch = manifest["canvas"]
    cell_w, cell_h = cw + 8, ch + 8
    rows = len(manifest["actions"])
    max_cols = max(a["frames"] for a in manifest["actions"])
    pad = 12
    img = Image.new("RGBA", (max_cols * cell_w + pad * 2 + 124, rows * cell_h + pad * 2 + 38), (16, 25, 34, 255))
    d = ImageDraw.Draw(img)
    d.text((pad, 10), f"V3 {manifest['unit'].upper()} HI-BIT SET — {rows} ACTIONS ({cw}x{ch} unified cell)", fill=(242, 232, 198, 255))

    for r, act in enumerate(manifest["actions"]):
        oy = pad + 38 + r * cell_h
        d.text((pad, oy + cell_h // 2 - 12), f"{act['action'].upper()}\n{act['frames']}f @ {act['fps']}fps", fill=(129, 200, 203, 255))
        frames = sorted((out_root / act["action"] / "frames").glob("*.png"))
        ax, ay = act["anchor"]
        for c, fp in enumerate(frames):
            ox = pad + 124 + c * cell_w
            d.rectangle((ox + 2, oy + 2, ox + cell_w - 2, oy + cell_h - 2), fill=(214, 245, 250, 255), outline=(42, 58, 72, 255))
            fr = Image.open(fp).convert("RGBA")
            px = ox + (cell_w - fr.width) // 2
            py = oy + (cell_h - fr.height) // 2
            d.line((ox + 6, py + ay, ox + cell_w - 6, py + ay), fill=(196, 42, 42, 95), width=1)
            img.alpha_composite(fr, (px, py))
            d.text((ox + 6, oy + 5), f"f{c:02d}", fill=(36, 48, 60, 255))
    img.save(out_root / "all_actions_contact.png")


def _write_preview(out_root: Path, manifest: dict) -> None:
    unit = manifest["unit"]
    actions_json = json.dumps(manifest["actions"], ensure_ascii=False)
    default_act = "run" if any(a["action"] == "run" for a in manifest["actions"]) else (
        "walk" if any(a["action"] == "walk" for a in manifest["actions"]) else manifest["actions"][0]["action"]
    )
    html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>v3 {unit.upper()} Hi-Bit — All Actions Showcase</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:#0e151d; color:#eef3f8; display:grid; place-items:center; min-height:100vh; padding:18px; }}
  .wrap {{ width:min(1060px, 96vw); background:#16202a; border:2px solid #2e3e4f; border-radius:10px; padding:18px; }}
  h1 {{ margin:0 0 6px; font-size:21px; }}
  p {{ margin:0 0 12px; color:#9bb0c4; font-size:13px; }}
  canvas {{ display:block; width:100%; aspect-ratio:16 / 8; image-rendering:pixelated; border:2px solid #2e3e4f; border-radius:6px; }}
  .tabs {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; }}
  .tab {{ background:#22303e; color:#dfe8f2; border:1px solid #3c5166; padding:6px 12px; border-radius:6px; cursor:pointer; font-weight:700; font-size:12.5px; }}
  .tab[aria-pressed="true"] {{ background:#81c8cb; color:#0b1218; border-color:#d8f5f7; }}
  .bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:12px; font-size:13px; }}
  button, select {{ background:#22303e; color:#fff; border:1px solid #3c5166; padding:6px 12px; border-radius:5px; cursor:pointer; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>v3 {unit.upper()} Hi-Bit — Trọn Bộ {len(manifest['actions'])} Hoạt Ảnh</h1>
  <p>Unified cell {manifest['canvas'][0]}×{manifest['canvas'][1]} · Shared locked Hi-Bit palette · Crisp nearest-neighbor rendering.</p>
  <div class="tabs" id="tabs"></div>
  <canvas id="cv" width="640" height="320"></canvas>
  <div class="bar">
    <button id="play">Tạm dừng</button>
    <button id="prev">◀ Frame</button>
    <button id="next">Frame ▶</button>
    <label>Zoom: <select id="zoom"><option value="1">1×</option><option value="2" selected>2×</option><option value="3">3×</option></select></label>
    <label><input id="flip" type="checkbox"> flipX</label>
    <span id="info" style="margin-left:auto;color:#e8ba66"></span>
    <a href="../units_gallery.html" style="color:#e8ba66">Tất cả 6 Unit</a>
    <a href="../index.html" style="color:#81c8cb">← Battlefield v3</a>
  </div>
</div>
<script>
const ACTIONS = {actions_json};
const sheets = {{}};
ACTIONS.forEach(a => {{ const im = new Image(); im.src = a.sheet; sheets[a.action] = im; }});
const bgImg = new Image(); bgImg.src = '../map_frost_wide/plate_frost_1920.png';
const tabs = document.getElementById('tabs');
let cur = ACTIONS.find(a => a.action === '{default_act}') || ACTIONS[0];
let playing = true, frame = 0, acc = 0, last = performance.now(), gx = 0;

function renderTabs() {{
  tabs.replaceChildren();
  for (const a of ACTIONS) {{
    const b = document.createElement('button');
    b.className = 'tab';
    b.textContent = `${{a.action.toUpperCase()}} (${{a.frames}}f)`;
    b.setAttribute('aria-pressed', String(a.action === cur.action));
    b.onclick = () => {{ cur = a; frame = 0; acc = 0; playing = true; renderTabs(); }};
    tabs.append(b);
  }}
}}
renderTabs();

document.getElementById('play').onclick = e => {{ playing = !playing; e.target.textContent = playing ? 'Tạm dừng' : 'Phát'; }};
document.getElementById('prev').onclick = () => {{ playing = false; frame = (frame - 1 + cur.frames) % cur.frames; }};
document.getElementById('next').onclick = () => {{ playing = false; frame = (frame + 1) % cur.frames; }};
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const zoomSel = document.getElementById('zoom'), flipCb = document.getElementById('flip'), info = document.getElementById('info');

function loop(now) {{
  const dt = Math.min((now - last) / 1000, 0.1); last = now;
  if (playing) {{
    acc += dt;
    while (acc >= 1 / cur.fps) {{ acc -= 1 / cur.fps; frame = (frame + 1) % cur.frames; }}
    if (['run', 'walk', 'fly'].includes(cur.action)) gx = (gx + (flipCb.checked ? -95 : 95) * dt + 1280) % 1280;
  }}
  ctx.imageSmoothingEnabled = false;
  if (bgImg.complete && bgImg.naturalWidth) ctx.drawImage(bgImg, Math.round(gx), 20, 640, 320, 0, 0, 640, 320);
  else {{ ctx.fillStyle = '#182433'; ctx.fillRect(0, 0, 640, 320); ctx.fillStyle = '#d4f4fa'; ctx.fillRect(0, 175, 640, 145); }}
  const z = Number(zoomSel.value);
  const im = sheets[cur.action];
  const [fw, fh] = cur.frameSize;
  const [ax, ay] = cur.anchor;
  const baseY = 274;
  ctx.fillStyle = 'rgba(0,0,0,0.28)';
  ctx.fillRect(320 - 16 * z, baseY - 2, 32 * z, 4 * z);
  if (im && im.complete && im.naturalWidth) {{
    ctx.save();
    ctx.translate(320, baseY);
    if (flipCb.checked) ctx.scale(-1, 1);
    ctx.drawImage(im, frame * fw, 0, fw, fh, Math.round(-ax * z), Math.round(-ay * z), fw * z, fh * z);
    ctx.restore();
  }}
  info.textContent = `${{cur.action}} · f${{String(frame).padStart(2,'0')}} / ${{cur.frames}} @ ${{cur.fps}}fps`;
  requestAnimationFrame(loop);
}}
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    (out_root / "preview.html").write_text(html, encoding="utf-8")
