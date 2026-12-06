"""Upgraded v3 Hi-Bit Pixel Art 6-action animation set for Stickman Swordwrath.

Builds all 6 target animations matching the action roster of assets/ổn/black/sword:
  - idle        (8 frames,  10 FPS, loop)
  - run         (10 frames, 15 FPS, loop)  -- natural upright-athletic open scissor stride
  - attack      (10 frames, 18 FPS, oneshot)
  - block       (6 frames,  12 FPS, oneshot/hold)
  - leap_attack (12 frames, 16 FPS, oneshot)
  - die         (8 frames,  12 FPS, oneshot)

Preserves the approved v2 Hi-Bit Swordwrath visual design (jet-black rim-lit stickman,
Corinthian steel helmet crest, crimson headband & waist sash, steel shoulder pauldron
& shin greaves, gleaming silver broadsword with gold winged crossguard) while fixing
the run kinematics using natural athletic forward-stride proportions.

All 6 clips are processed through video2dsprite/scripts/finish_frames.py hibit using
ONE shared locked palette (derived from idle/run) and consistent scale & foot baseline
into animation/test/v3/sword/<action>/.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "drafts" / "test_prototypes" / "v3_units"))
from rig_math import draw_flowing_ribbon  # noqa: E402
SCRATCH_ROOT = ROOT / "drafts" / "test_prototypes" / "out" / "v3_sword_raw"
OUT_ROOT = ROOT / "animation" / "test" / "v3" / "sword"
FINISH_SCRIPT = ROOT / ".agents" / "skills" / "video2dsprite" / "scripts" / "finish_frames.py"

SRC_W = 640
SRC_H = 640
GROUND_Y = 520.0
CENTER_X = 280.0

# Approved Hi-Bit Swordwrath flat-lineless 3-tone studio palette
INK_DARK = (15, 19, 26, 255)
INK_BACK = (34, 41, 54, 255)
INK_RIM = (92, 110, 134, 255)

STEEL_DARK = (54, 66, 82, 255)
STEEL_MID = (114, 132, 154, 255)
STEEL_LIGHT = (206, 220, 236, 255)
STEEL_BRIGHT = (242, 248, 255, 255)

GOLD_DARK = (146, 94, 20, 255)
GOLD_MID = (224, 166, 44, 255)
GOLD_LIGHT = (252, 224, 124, 255)

CRIMSON_DARK = (116, 20, 26, 255)
CRIMSON_MID = (196, 36, 42, 255)
CRIMSON_LIGHT = (238, 86, 74, 255)

# Limb proportions (athletic, long clean legs like black/sword — NOT squat!)
THIGH_L = 62.0
SHIN_L = 60.0
TORSO_L = 78.0
UPPER_ARM_L = 37.0
FOREARM_L = 35.0
HEAD_R = 26.5


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def pt_from_angle(origin: tuple[float, float], length: float, angle_deg: float) -> tuple[float, float]:
    """Angle 0° = straight down (+y), positive = forward (+x), negative = backward (-x)."""
    rad = math.radians(angle_deg)
    return (origin[0] + math.sin(rad) * length, origin[1] + math.cos(rad) * length)


def solve_ik_2bone(
    root: tuple[float, float],
    target: tuple[float, float],
    l1: float,
    l2: float,
    bend_dir: float = 1.0,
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


def draw_leg_fk(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    thigh_deg: float,
    knee_bend_deg: float,
    foot_deg: float,
    is_front: bool,
    clamp_ground: bool = True,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """FK athletic leg: thigh_deg relative to straight-down (+ = forward), knee_bend_deg >= 0 bends shin backward."""
    knee = pt_from_angle(hip, THIGH_L, thigh_deg)
    ankle = pt_from_angle(knee, SHIN_L, thigh_deg - knee_bend_deg)
    if clamp_ground and ankle[1] > GROUND_Y - 7.0:
        # Soft IK snap when foot plants on ground so feet never sink below baseline
        ankle = (ankle[0], GROUND_Y - 7.0)
        knee, ankle = solve_ik_2bone(hip, ankle, THIGH_L, SHIN_L, bend_dir=-1.0)

    body_col = INK_DARK if is_front else INK_BACK
    greave_main = STEEL_MID if is_front else STEEL_DARK
    greave_hi = STEEL_LIGHT if is_front else STEEL_MID

    draw_capsule(draw, hip, knee, 11.0, 8.8, body_col)
    if is_front:
        draw_capsule(draw, (hip[0] + 3.5, hip[1]), (knee[0] + 3.5, knee[1]), 3.2, 2.5, INK_RIM)
    draw_capsule(draw, knee, ankle, 8.6, 6.8, body_col)

    # Angular steel shin greave
    dx, dy = ankle[0] - knee[0], ankle[1] - knee[1]
    d = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / d, dy / d
    nx, ny = uy, -ux
    p_top = (knee[0] + ux * 4.0, knee[1] + uy * 4.0)
    p_bot = (ankle[0] - ux * 5.0, ankle[1] - uy * 5.0)
    draw.polygon(
        [
            (p_top[0] + nx * 10.2, p_top[1] + ny * 10.2),
            (p_bot[0] + nx * 8.2, p_bot[1] + ny * 8.2),
            (p_bot[0] - nx * 4.0, p_bot[1] - ny * 4.0),
            (p_top[0] - nx * 3.5, p_top[1] - ny * 3.5),
        ],
        fill=greave_main,
    )
    draw.polygon(
        [
            (p_top[0] + nx * 10.2, p_top[1] + ny * 10.2),
            (p_bot[0] + nx * 8.2, p_bot[1] + ny * 8.2),
            (p_bot[0] + nx * 3.0, p_bot[1] + ny * 3.0),
            (p_top[0] + nx * 4.2, p_top[1] + ny * 4.2),
        ],
        fill=greave_hi,
    )

    # Boot / foot
    f_rad = math.radians(foot_deg)
    toe = (ankle[0] + math.cos(f_rad) * 21.0, ankle[1] + math.sin(f_rad) * 21.0 + 2.0)
    if clamp_ground:
        toe = (toe[0], min(GROUND_Y - 4.5, toe[1]))
    draw_capsule(draw, ankle, toe, 7.2, 5.8, body_col)
    return knee, ankle


def draw_sash(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    phase: float,
    wind: float = 1.0,
    drop_y: float = 18.0,
) -> None:
    """Sharp swallowtail crimson waist sash with S-wave crease folds (no blunt sausage ends)."""
    draw_flowing_ribbon(
        draw,
        (hip[0] - 8.0, hip[1] + 5.0),
        phase,
        length=48.0 + 56.0 * wind,
        width=11.0,
        wind=wind,
        drop=drop_y + 22.0,
        col_dark=CRIMSON_DARK,
        col_mid=CRIMSON_MID,
        col_light=CRIMSON_LIGHT,
        ground_y=GROUND_Y,
        phase_shift=0.35,
        swallowtail=True,
    )


def draw_ribbon(
    draw: ImageDraw.ImageDraw,
    anchor: tuple[float, float],
    phase: float,
    wind: float = 1.0,
) -> None:
    """Twin razor-tapered crimson headband/scarf tails with crisp traveling S-wave folds."""
    draw_flowing_ribbon(
        draw,
        (anchor[0], anchor[1] + 3.0),
        phase,
        length=42.0 + 44.0 * wind,
        width=6.2,
        wind=wind,
        drop=34.0,
        col_dark=CRIMSON_DARK,
        col_mid=CRIMSON_MID,
        col_light=None,
        ground_y=GROUND_Y,
        phase_shift=0.0,
        swallowtail=False,
    )
    draw_flowing_ribbon(
        draw,
        (anchor[0], anchor[1] - 2.0),
        phase,
        length=52.0 + 52.0 * wind,
        width=7.4,
        wind=wind,
        drop=26.0,
        col_dark=CRIMSON_DARK,
        col_mid=CRIMSON_MID,
        col_light=CRIMSON_LIGHT,
        ground_y=GROUND_Y,
        phase_shift=1.05,
        swallowtail=False,
    )


def draw_helmet(draw: ImageDraw.ImageDraw, head: tuple[float, float], tilt_deg: float) -> None:
    hx, hy = head
    rad = math.radians(tilt_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hx + lx * ca - ly * sa, hy + lx * sa + ly * ca)

    # Corinthian steel crest
    draw.polygon([lp(-24, -22), lp(-9, -45), lp(19, -45), lp(30, -30), lp(17, -20), lp(-17, -17)], fill=STEEL_DARK)
    draw.polygon([lp(-20, -24), lp(-7, -41), lp(17, -41), lp(24, -32), lp(11, -24), lp(-15, -20)], fill=STEEL_MID)
    draw.polygon([lp(-9, -41), lp(17, -41), lp(20, -36), lp(-5, -35)], fill=STEEL_LIGHT)
    # Dome
    draw.polygon([lp(-29, 4), lp(-26, -17), lp(-11, -28), lp(13, -27), lp(28, -13), lp(26, 2), lp(9, -5), lp(-13, -2)], fill=STEEL_MID)
    draw.polygon([lp(-15, -24), lp(11, -25), lp(24, -14), lp(11, -13), lp(-11, -15)], fill=STEEL_LIGHT)
    # Cheek guard & visor
    draw.polygon([lp(-13, -4), lp(2, -9), lp(13, 4), lp(5, 22), lp(-7, 15)], fill=STEEL_DARK)
    draw.polygon([lp(-5, -4), lp(3, -7), lp(9, 4), lp(4, 17), lp(-2, 11)], fill=STEEL_MID)
    draw.polygon([lp(19, -15), lp(32, -7), lp(26, 7), lp(17, -2)], fill=STEEL_LIGHT)


def draw_sword(
    draw: ImageDraw.ImageDraw,
    hand: tuple[float, float],
    angle_deg: float,
    smear_deg: float = 0.0,
) -> None:
    """angle_deg: 0° = pointing right (+x), -90° = straight up, +90° = straight down."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)

    # Optional crisp pixel slash smear arc on fast attack frames
    if abs(smear_deg) > 1.0:
        steps = 8
        outer_arc, inner_arc = [], []
        for i in range(steps + 1):
            a = math.radians(angle_deg - smear_deg * (i / steps))
            outer_arc.append((hand[0] + math.cos(a) * 144.0, hand[1] + math.sin(a) * 144.0))
            inner_arc.append((hand[0] + math.cos(a) * 78.0, hand[1] + math.sin(a) * 78.0))
        draw.polygon(outer_arc + list(reversed(inner_arc)), fill=STEEL_LIGHT)
        # Hot leading smear edge
        mid_arc = []
        for i in range(steps + 1):
            a = math.radians(angle_deg - smear_deg * 0.45 * (i / steps))
            mid_arc.append((hand[0] + math.cos(a) * 108.0, hand[1] + math.sin(a) * 108.0))
        draw.polygon(outer_arc[:5] + list(reversed(mid_arc[:5])), fill=STEEL_BRIGHT)

    # Steel broadsword blade
    draw.polygon([lp(6, 0), lp(142, 0), lp(108, 8.0), lp(6, 9.8)], fill=STEEL_MID)
    draw.polygon([lp(6, -9.8), lp(108, -8.0), lp(142, 0), lp(6, 0)], fill=STEEL_BRIGHT)
    draw.polygon([lp(10, -2.2), lp(92, -1.4), lp(92, 2.2), lp(10, 2.6)], fill=STEEL_DARK)

    # Grip & pommel
    draw.polygon([lp(-26, -4.6), lp(5, -4.6), lp(5, 4.6), lp(-26, 4.6)], fill=CRIMSON_DARK)
    draw.polygon([lp(-36, 0), lp(-28, -8.0), lp(-20, -5.0), lp(-20, 5.0), lp(-28, 8.0)], fill=GOLD_MID)
    draw.polygon([lp(-34, 0), lp(-28, -5.5), lp(-23, -2.8), lp(-23, 0)], fill=GOLD_LIGHT)

    # Winged golden crossguard
    draw.polygon(
        [lp(2, -22), lp(13, -17), lp(9, 0), lp(13, 17), lp(2, 22), lp(-4, 15), lp(-2, 0), lp(-4, -15)],
        fill=GOLD_DARK,
    )
    draw.polygon(
        [lp(3, -19), lp(10, -15), lp(7, 0), lp(10, 15), lp(3, 19), lp(-1, 13), lp(0, 0), lp(-1, -13)],
        fill=GOLD_MID,
    )
    draw.polygon([lp(4, -16), lp(8.5, -12), lp(6.5, -2), lp(2, -4)], fill=GOLD_LIGHT)


def draw_pauldron(draw: ImageDraw.ImageDraw, shoulder: tuple[float, float], tilt_deg: float = 0.0) -> None:
    sx, sy = shoulder
    rad = math.radians(tilt_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (sx + lx * ca - ly * sa, sy + lx * sa + ly * ca)

    draw.polygon([lp(-18, -5), lp(-3, -17), lp(15, -7), lp(9, 9), lp(-11, 7)], fill=STEEL_DARK)
    draw.polygon([lp(-14, -5), lp(-2, -14), lp(11, -6), lp(4, 1), lp(-7, 0)], fill=STEEL_MID)
    draw.polygon([lp(-9, -9), lp(-2, -14), lp(7, -7), lp(-2, -5)], fill=STEEL_LIGHT)


def draw_warrior_pose(
    *,
    hip: tuple[float, float],
    torso_deg: float,  # 0 = upright, + = leaning forward, - = leaning back
    head_tilt_deg: float,
    near_leg: tuple[float, float, float],  # (thigh_deg, knee_bend_deg, foot_deg)
    far_leg: tuple[float, float, float],
    near_arm: tuple[float, float],  # (upper_deg, forearm_bend_deg) relative to down (+ = forward)
    far_arm: tuple[float, float],
    sword_deg: float,
    phase: float,
    wind: float = 0.6,
    sash_drop: float = 24.0,
    smear_deg: float = 0.0,
    clamp_ground: bool = True,
    sword_behind_arm: bool = False,
) -> Image.Image:
    img = Image.new("RGBA", (SRC_W, SRC_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    t_rad = math.radians(torso_deg)
    shoulder = (hip[0] + math.sin(t_rad) * TORSO_L, hip[1] - math.cos(t_rad) * TORSO_L)
    mid = (
        (hip[0] + shoulder[0]) * 0.5 + math.cos(t_rad) * 4.0,
        (hip[1] + shoulder[1]) * 0.5 + math.sin(t_rad) * 4.0,
    )
    head = (
        shoulder[0] + math.sin(t_rad) * 28.0 + math.cos(t_rad) * 2.0,
        shoulder[1] - math.cos(t_rad) * 28.0 + math.sin(t_rad) * 2.0,
    )

    # 1. Back sash + far leg + far arm
    draw_sash(draw, hip, phase, wind=wind, drop_y=sash_drop)
    draw_leg_fk(draw, hip, far_leg[0], far_leg[1], far_leg[2], is_front=False, clamp_ground=clamp_ground)

    far_el = pt_from_angle(shoulder, UPPER_ARM_L, far_arm[0])
    far_ha = pt_from_angle(far_el, FOREARM_L, far_arm[0] + far_arm[1])
    draw_capsule(draw, shoulder, far_el, 8.2, 6.8, INK_BACK)
    draw_capsule(draw, far_el, far_ha, 6.8, 6.2, INK_BACK)

    # 2. Trailing helmet ribbon
    rib_anchor = (
        head[0] - math.cos(math.radians(head_tilt_deg)) * 22.0,
        head[1] - math.sin(math.radians(head_tilt_deg)) * 22.0 - 4.0,
    )
    draw_ribbon(draw, rib_anchor, phase, wind=wind)

    # 3. Athletic torso + rim + belt + head + helmet
    for i in range(10):
        t0, t1 = i / 10, (i + 1) / 10
        def bpt(t: float) -> tuple[float, float]:
            iv = 1.0 - t
            return (
                iv * iv * hip[0] + 2 * iv * t * mid[0] + t * t * shoulder[0],
                iv * iv * hip[1] + 2 * iv * t * mid[1] + t * t * shoulder[1],
            )
        p0, p1 = bpt(t0), bpt(t1)
        r0 = 10.5 + 4.0 * math.sin(t0 * math.pi * 0.85) + 1.8 * t0
        r1 = 10.5 + 4.0 * math.sin(t1 * math.pi * 0.85) + 1.8 * t1
        draw_capsule(draw, p0, p1, r0, r1, INK_DARK)
        # Cool slate rim along back spine
        draw_capsule(
            draw,
            (p0[0] - math.cos(t_rad) * r0 * 0.55, p0[1] - math.sin(t_rad) * r0 * 0.55),
            (p1[0] - math.cos(t_rad) * r1 * 0.55, p1[1] - math.sin(t_rad) * r1 * 0.55),
            2.8,
            2.5,
            INK_RIM,
        )

    # Crimson belt wrap
    draw_capsule(
        draw,
        (hip[0] - math.cos(t_rad) * 10.0, hip[1] - math.sin(t_rad) * 10.0 - 4.0),
        (hip[0] + math.cos(t_rad) * 11.0, hip[1] + math.sin(t_rad) * 11.0 - 2.0),
        5.8,
        5.5,
        CRIMSON_MID,
    )

    # Neck & head
    draw_capsule(draw, shoulder, (head[0] - math.sin(t_rad) * 10.0, head[1] + math.cos(t_rad) * 10.0), 8.5, 7.6, INK_DARK)
    draw.ellipse((head[0] - HEAD_R, head[1] - HEAD_R, head[0] + HEAD_R, head[1] + HEAD_R), fill=INK_DARK)
    draw_helmet(draw, head, head_tilt_deg)

    # 4. Near leg
    draw_leg_fk(draw, hip, near_leg[0], near_leg[1], near_leg[2], is_front=True, clamp_ground=clamp_ground)

    # 5. Near sword arm + broadsword + shoulder pauldron
    near_el = pt_from_angle(shoulder, UPPER_ARM_L, near_arm[0])
    near_ha = pt_from_angle(near_el, FOREARM_L, near_arm[0] + near_arm[1])

    if not sword_behind_arm:
        draw_sword(draw, near_ha, sword_deg, smear_deg=smear_deg)
    draw_capsule(draw, shoulder, near_el, 8.6, 7.4, INK_DARK)
    draw_capsule(draw, near_el, near_ha, 7.4, 6.8, INK_DARK)
    if sword_behind_arm:
        draw_sword(draw, near_ha, sword_deg, smear_deg=smear_deg)
    draw_pauldron(draw, shoulder, tilt_deg=torso_deg * 0.45)

    return img


# ---------------------------------------------------------------------------
# 6 ACTION GENERATORS (matching assets/ổn/black/sword action set)
# ---------------------------------------------------------------------------

def gen_idle(n: int = 8) -> list[Image.Image]:
    frames = []
    for i in range(n):
        p = i / n
        breath = math.sin(2.0 * math.pi * p)
        hip_y = GROUND_Y - 115.0 + breath * 2.5
        frames.append(
            draw_warrior_pose(
                hip=(CENTER_X - 4.0, hip_y),
                torso_deg=9.0 + breath * 1.5,
                head_tilt_deg=4.0 + breath * 1.0,
                near_leg=(22.0, 24.0 + breath * 2.0, 0.0),
                far_leg=(-22.0, 8.0 - breath * 1.5, 4.0),
                near_arm=(24.0 + breath * 2.0, 28.0),
                far_arm=(-16.0 - breath * 2.0, 34.0),
                sword_deg=-34.0 + breath * 2.5,
                phase=p,
                wind=0.38,
                sash_drop=46.0,
            )
        )
    return frames


def gen_run(n: int = 10) -> list[Image.Image]:
    """Natural upright-athletic open scissor-stride run inspired by assets/ổn/black/sword/run.

    Notice the key principles that make it look heroic & fluid (never squat/goofy):
      - Clean athletic 17-20 deg forward lean (not hunched over!)
      - Hip rides high at ~GROUND_Y - 114 (full leg extension on push-off & stride reach)
      - Open scissor extension at frames 0 & 5: front leg reaches cleanly forward-down,
        back leg sweeps behind hip with natural folded recovery knee!
      - Sword swings confidently between ready-forward-up (-52 deg) and driving-low (+12 deg)
        as the warrior charges!
    """
    frames = []
    for i in range(n):
        p = i / n
        tau = 2.0 * math.pi * p

        # Natural leg swing curve for one leg given phase phi in [0, 2pi)
        def leg_angles(phi: float) -> tuple[float, float, float]:
            s = math.cos(phi)       # +1 = max forward reach, -1 = max backward push
            v = math.sin(phi)       # +1 = driving backward (stance), -1 = recovering forward (swing)
            thigh = 36.0 * s + 5.0
            # During stance (v > 0): knee stays nearly straight (8-18 deg) supporting weight!
            # During swing recovery (v < 0): knee folds smoothly up to 68 deg behind/under hip!
            swing_amt = max(0.0, -v)
            kick_back = max(0.0, -s)
            knee = 12.0 + 58.0 * (swing_amt ** 0.85) + 18.0 * (kick_back ** 1.4)
            foot = -12.0 * max(0.0, s) + 28.0 * max(0.0, -s) + 12.0 * swing_amt
            return (thigh, knee, foot)

        # Double-frequency springy vertical bounce: highest on open scissor flight (0, pi),
        # lowest on mid-stance cushion (pi/2, 3pi/2)
        bob = -11.0 * math.cos(2.0 * tau)
        hip_y = GROUND_Y - 114.0 + bob
        hip_x = CENTER_X - 4.0 + 3.0 * math.sin(2.0 * tau)

        near_leg = leg_angles(tau)
        far_leg = leg_angles(tau + math.pi)

        # Counter-swinging athletic arms
        arm_c = math.cos(tau)
        # Sword arm swings smoothly from low-forward drive to raised combat ready
        near_arm = (-12.0 - 24.0 * arm_c, 42.0 + 18.0 * max(0.0, -arm_c))
        far_arm = (8.0 + 36.0 * arm_c, 58.0 + 14.0 * max(0.0, arm_c))

        # Dynamic confident sword carry (follows black/sword/run rhythm: sweeping cleanly from
        # forward-low charge +10° up to poised diagonal guard -54°!)
        sword_deg = -18.0 - 34.0 * math.cos(tau - 0.35)

        frames.append(
            draw_warrior_pose(
                hip=(hip_x, hip_y),
                torso_deg=18.5 + 2.5 * math.cos(2.0 * tau),
                head_tilt_deg=8.0 + 2.0 * math.sin(2.0 * tau - 0.5),
                near_leg=near_leg,
                far_leg=far_leg,
                near_arm=near_arm,
                far_arm=far_arm,
                sword_deg=sword_deg,
                phase=p,
                wind=1.0,
                sash_drop=20.0,
            )
        )
    return frames


def gen_attack(n: int = 10) -> list[Image.Image]:
    """Crisp 3-beat overhead diagonal warrior cleave (windup -> slash smear -> recovery)."""
    # Keyframe tuples per frame: (hip_dx, hip_dy, torso, head, near_leg, far_leg, near_arm, far_arm, sword, smear)
    keys = [
        ( -4,   0,  10,   4, ( 22, 24,  0), (-22,  8,  4), (  24, 28), (-16, 34),  -34,  0),  # f00 ready
        (-10,   2,   2,  -2, ( 18, 22,  0), (-26, 12,  6), (  96, 38), (-28, 36),  -95,  0),  # f01 raise
        (-16,   4,  -6,  -6, ( 14, 20,  0), (-30, 16,  8), ( 148, 32), (-36, 40), -138,  0),  # f02 peak windup
        ( -6,   0,  12,   4, ( 28, 26,  0), (-24, 10,  6), ( 118, 12), (-32, 32),  -72, 42),  # f03 snap down!
        ( 14,   4,  28,  12, ( 42, 38,  0), (-34, 12, 14), (  62,  4), (-38, 28),    8, 72),  # f04 IMPACT CLEAVE!
        ( 18,   6,  30,  14, ( 44, 42,  0), (-36, 14, 16), (  36,  8), (-34, 30),   32, 34),  # f05 follow-through
        ( 14,   5,  24,  10, ( 38, 36,  0), (-32, 12, 12), (  28, 16), (-26, 32),   24,  0),  # f06 settle low
        (  6,   3,  17,   7, ( 30, 30,  0), (-26, 10,  8), (  26, 22), (-20, 34),    2,  0),  # f07 recover 1
        (  0,   1,  12,   5, ( 25, 26,  0), (-24,  9,  6), (  25, 26), (-18, 34),  -20,  0),  # f08 recover 2
        ( -4,   0,  10,   4, ( 22, 24,  0), (-22,  8,  4), (  24, 28), (-16, 34),  -34,  0),  # f09 back to guard
    ]
    frames = []
    for i, (hdx, hdy, tor, hd, nl, fl, na, fa, sw, sm) in enumerate(keys[:n]):
        frames.append(
            draw_warrior_pose(
                hip=(CENTER_X + hdx, GROUND_Y - 115.0 + hdy),
                torso_deg=tor,
                head_tilt_deg=hd,
                near_leg=nl,
                far_leg=fl,
                near_arm=na,
                far_arm=fa,
                sword_deg=sw,
                phase=i / n,
                wind=0.85 if 3 <= i <= 5 else 0.45,
                sash_drop=30.0,
                smear_deg=sm,
            )
        )
    return frames


def gen_block(n: int = 6) -> list[Image.Image]:
    """Braced vertical broadsword guard parry (matching black/sword/block)."""
    keys = [
        ( -4,  0,  10,  4, ( 22, 24, 0), (-22,  8,  4), (24, 28), (-16, 34), -34),  # f00 start
        ( -8,  4,   6,  2, ( 26, 32, 0), (-26, 12,  6), (48, 52), ( 20, 56), -68),  # f01 raising guard
        (-12,  7,   4,  1, ( 30, 38, 0), (-30, 16,  8), (58, 66), ( 38, 64), -88),  # f02 LOCKED BLOCK
        (-13,  8,   3,  1, ( 31, 40, 0), (-31, 17,  8), (56, 68), ( 36, 66), -90),  # f03 braced impact
        (-11,  6,   5,  2, ( 29, 36, 0), (-29, 15,  7), (54, 62), ( 32, 60), -84),  # f04 hold
        ( -6,  2,   8,  3, ( 24, 28, 0), (-24, 10,  5), (34, 40), (  2, 44), -50),  # f05 release
    ]
    frames = []
    for i, (hdx, hdy, tor, hd, nl, fl, na, fa, sw) in enumerate(keys[:n]):
        frames.append(
            draw_warrior_pose(
                hip=(CENTER_X + hdx, GROUND_Y - 115.0 + hdy),
                torso_deg=tor,
                head_tilt_deg=hd,
                near_leg=nl,
                far_leg=fl,
                near_arm=na,
                far_arm=fa,
                sword_deg=sw,
                phase=i / n,
                wind=0.45,
                sash_drop=40.0,
            )
        )
    return frames


def gen_leap_attack(n: int = 12) -> list[Image.Image]:
    """Explosive airborne leaping overhead slam (matching black/sword/leap_attack)."""
    # (hip_dx, hip_dy, torso, head, near_leg, far_leg, near_arm, far_arm, sword, smear, clamp_ground)
    keys = [
        ( -6,   6,  22,  10, ( 32, 44,  0), (-24, 28, 10), (  14, 34), (-22, 40),  -28,  0, True),   # f00 crouch gather
        (-10,  16,  32,  14, ( 42, 66,  0), (-20, 50, 14), ( -12, 46), ( 20, 50),  -52,  0, True),   # f01 deep spring
        ( -4, -22,  14,   4, ( 48, 52, 12), (-32, 22, 28), ( 115, 36), (-26, 42), -108,  0, False),  # f02 launch up
        (  4, -56,   2,  -4, ( 56, 72, 16), (-38, 42, 34), ( 152, 28), (-34, 46), -148,  0, False),  # f03 apex rise
        ( 12, -68,  -4,  -6, ( 50, 68, 14), (-44, 54, 36), ( 165, 22), (-36, 48), -162,  0, False),  # f04 PEAK APEX
        ( 18, -52,  12,   4, ( 44, 56, 12), (-46, 58, 34), ( 138, 14), (-34, 40), -110, 48, False),  # f05 diving start
        ( 22, -20,  28,  12, ( 42, 44,  8), (-42, 52, 26), (  86,  6), (-38, 34),  -34, 78, False),  # f06 DIVING SLASH
        ( 24,  10,  40,  18, ( 48, 66,  0), (-38, 46, 22), (  44,  6), (-40, 32),   22, 58, True),   # f07 GROUND SLAM!
        ( 22,  18,  46,  20, ( 52, 78,  0), (-42, 56, 26), (  30, 10), (-36, 36),   34,  0, True),   # f08 heavy crouch
        ( 14,  12,  34,  14, ( 42, 58,  0), (-34, 38, 18), (  24, 18), (-28, 36),   18,  0, True),   # f09 rebound up
        (  4,   4,  20,   8, ( 30, 36,  0), (-26, 18, 10), (  24, 24), (-20, 34),  -12,  0, True),   # f10 stand
        ( -4,   0,  10,   4, ( 22, 24,  0), (-22,  8,  4), (  24, 28), (-16, 34),  -34,  0, True),   # f11 ready
    ]
    frames = []
    for i, (hdx, hdy, tor, hd, nl, fl, na, fa, sw, sm, cg) in enumerate(keys[:n]):
        frames.append(
            draw_warrior_pose(
                hip=(CENTER_X + hdx, GROUND_Y - 115.0 + hdy),
                torso_deg=tor,
                head_tilt_deg=hd,
                near_leg=nl,
                far_leg=fl,
                near_arm=na,
                far_arm=fa,
                sword_deg=sw,
                phase=i / n,
                wind=1.1 if 2 <= i <= 7 else 0.5,
                sash_drop=16.0 if 2 <= i <= 6 else 32.0,
                smear_deg=sm,
                clamp_ground=cg,
            )
        )
    return frames


def gen_die(n: int = 8) -> list[Image.Image]:
    """Dramatic knockback collapse onto ground (matching black/sword/die)."""
    # Falling backward: torso_deg goes negative (-18 -> -88 horizontal on ground)
    keys = [
        (  0,   0,   2,   0, ( 16, 18,  0), (-16, 10,  4), ( 30, 30), (-12, 34), -42, True),   # f00 hit stagger
        ( -8,   4, -18, -14, ( 24, 16,  0), ( -6,  8,  4), ( 48, 22), ( 20, 26), -58, True),   # f01 knocked back
        (-16,  14, -36, -28, ( 36, 14, -4), ( 14, 10,  0), ( 62, 14), ( 38, 18), -66, True),   # f02 tipping back
        (-24,  34, -52, -44, ( 50, 12, -8), ( 32, 12, -4), ( 70, 10), ( 52, 12), -60, False),  # f03 falling mid
        (-30,  62, -68, -60, ( 66, 12,-14), ( 52, 14,-10), ( 74,  8), ( 64, 10), -46, False),  # f04 nearing ground
        (-34,  84, -80, -72, ( 78, 10,-20), ( 68, 12,-16), ( 78,  8), ( 74,  8), -26, False),  # f05 back impact
        (-36,  94, -86, -78, ( 86,  6,-26), ( 82,  8,-22), ( 84,  6), ( 82,  6),   8, False),  # f06 bounce settle
        (-36,  96, -88, -80, ( 88,  4,-28), ( 86,  6,-24), ( 86,  4), ( 84,  4),  16, False),  # f07 fallen rest
    ]
    frames = []
    for i, (hdx, hdy, tor, hd, nl, fl, na, fa, sw, cg) in enumerate(keys[:n]):
        frames.append(
            draw_warrior_pose(
                hip=(CENTER_X + hdx, GROUND_Y - 115.0 + hdy),
                torso_deg=tor,
                head_tilt_deg=hd,
                near_leg=nl,
                far_leg=fl,
                near_arm=na,
                far_arm=fa,
                sword_deg=sw,
                phase=i / n,
                wind=0.18,
                sash_drop=12.0 if i >= 5 else 28.0,
                clamp_ground=cg,
            )
        )
    return frames


ACTIONS = [
    ("idle",        8,  10, "cycle",   gen_idle),
    ("run",         10, 15, "cycle",   gen_run),
    ("attack",      10, 18, "oneshot", gen_attack),
    ("block",       6,  12, "oneshot", gen_block),
    ("leap_attack", 12, 16, "oneshot", gen_leap_attack),
    ("die",         8,  12, "oneshot", gen_die),
]


def postprocess_clip(action_dir: Path, action: str, fps: int, loop: bool) -> dict:
    frames_1x = sorted((action_dir / "frames").glob("*.png"))
    imgs_1x = [Image.open(p).convert("RGBA") for p in frames_1x]
    w1, h1 = imgs_1x[0].size

    # Horizontal 1x spritesheet
    sheet = Image.new("RGBA", (w1 * len(imgs_1x), h1), (0, 0, 0, 0))
    for i, im in enumerate(imgs_1x):
        sheet.paste(im, (i * w1, 0))
    sheet.save(action_dir / f"{action}_sheet_1x.png")

    # Crisp 2x nearest GIF
    gif_frames = []
    for im in imgs_1x:
        up = im.resize((w1 * 2, h1 * 2), Image.Resampling.NEAREST)
        alpha = up.getchannel("A")
        p_im = up.convert("RGB").quantize(colors=32, method=Image.Quantize.MEDIANCUT)
        mask = Image.eval(alpha, lambda a: 255 if a < 128 else 0)
        p_im.paste(255, mask)
        gif_frames.append(p_im)
    if not loop:
        gif_frames = gif_frames + [gif_frames[-1]] * 4
    gif_frames[0].save(
        action_dir / f"{action}_2x.gif",
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000 / fps)),
        loop=0,
        transparency=255,
        disposal=2,
    )

    fin = json.loads((action_dir / "finish.json").read_text(encoding="utf-8"))
    return {
        "action": action,
        "frames": len(imgs_1x),
        "fps": fps,
        "loop": loop,
        "frameSize": [w1, h1],
        "anchor": fin["anchor"],
        "sheet": f"{action}/{action}_sheet_1x.png",
        "gif": f"{action}/{action}_2x.gif",
    }


def make_master_contact(manifest: dict) -> None:
    """Create a 6-row contact sheet (1 row per action) cleanly framed on Frost snow backdrop."""
    rows = len(manifest["actions"])
    max_cols = max(a["frames"] for a in manifest["actions"])
    fw, fh = manifest["canvas"]
    cell_w, cell_h = fw + 8, fh + 8
    pad = 12
    canvas = Image.new("RGBA", (max_cols * cell_w + pad * 2 + 116, rows * cell_h + pad * 2 + 38), (16, 25, 34, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), f"V3 SWORDWRATH HI-BIT SET — ALL 6 ACTIONS ({fw}x{fh} unified cell, shared foot anchor)", fill=(242, 232, 198, 255))

    for r, act in enumerate(manifest["actions"]):
        oy = pad + 38 + r * cell_h
        draw.text((pad, oy + 52), f"{act['action'].upper()}\n{act['frames']}f @ {act['fps']}fps", fill=(129, 200, 203, 255))
        frames = sorted((OUT_ROOT / act["action"] / "frames").glob("*.png"))
        ax, ay = act["anchor"]
        for c, fp in enumerate(frames):
            ox = pad + 116 + c * cell_w
            draw.rectangle((ox + 2, oy + 2, ox + cell_w - 2, oy + cell_h - 2), fill=(214, 245, 250, 255), outline=(42, 58, 72, 255))
            im = Image.open(fp).convert("RGBA")
            px = ox + (cell_w - im.width) // 2
            py = oy + (cell_h - im.height) // 2
            draw.line((ox + 6, py + ay, ox + cell_w - 6, py + ay), fill=(196, 42, 42, 95), width=1)
            canvas.alpha_composite(im, (px, py))
            draw.text((ox + 6, oy + 5), f"f{c:02d}", fill=(36, 48, 60, 255))

    canvas.save(OUT_ROOT / "all_actions_contact.png")


def write_preview_html(manifest: dict) -> None:
    actions_json = json.dumps(manifest["actions"], ensure_ascii=False)
    html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>v3 Swordwrath Hi-Bit — Full 6-Action Showcase</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:#0e151d; color:#eef3f8; display:grid; place-items:center; min-height:100vh; padding:18px; }}
  .wrap {{ width:min(1060px, 96vw); background:#16202a; border:2px solid #2e3e4f; border-radius:10px; padding:18px; }}
  h1 {{ margin:0 0 6px; font-size:21px; }}
  p {{ margin:0 0 12px; color:#9bb0c4; font-size:13px; }}
  canvas {{ display:block; width:100%; aspect-ratio:16 / 8; image-rendering:pixelated; border:2px solid #2e3e4f; border-radius:6px; }}
  .tabs {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; }}
  .tab {{ background:#22303e; color:#dfe8f2; border:1px solid #3c5166; padding:7px 14px; border-radius:6px; cursor:pointer; font-weight:700; font-size:13px; }}
  .tab[aria-pressed="true"] {{ background:#81c8cb; color:#0b1218; border-color:#d8f5f7; }}
  .bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:12px; font-size:13px; }}
  button, select {{ background:#22303e; color:#fff; border:1px solid #3c5166; padding:6px 12px; border-radius:5px; cursor:pointer; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>v3 Swordwrath Hi-Bit — Trọn Bộ 6 Hoạt Ảnh (<code>idle · run · attack · block · leap_attack · die</code>)</h1>
  <p>Nâng cấp dáng chạy tự nhiên hơn (tham khảo nhịp sải chân <code>assets/ổn/black/sword</code>), giữ nguyên phong cách giáp thép + khăn/đai đỏ Hi-Bit, dùng chung 1 palette khóa.</p>
  <div class="tabs" id="tabs"></div>
  <canvas id="cv" width="640" height="320"></canvas>
  <div class="bar">
    <button id="play">Tạm dừng</button>
    <button id="prev">◀ Frame</button>
    <button id="next">Frame ▶</button>
    <label>Zoom: <select id="zoom"><option value="1">1× (Game size)</option><option value="2" selected>2× (Hi-Bit crisp)</option><option value="3">3× (Inspect)</option></select></label>
    <label><input id="flip" type="checkbox"> flipX</label>
    <label><input id="scroll" type="checkbox" checked> Chạy mặt đất khi Run</label>
    <span id="info" style="margin-left:auto;color:#e8ba66">run · f00 / 10</span>
    <a href="../units_gallery.html" style="color:#e8ba66">Tất cả 6 Unit</a>
    <a href="../index.html" style="color:#81c8cb">← Mở Battlefield v3</a>
  </div>
</div>
<script>
const ACTIONS = {actions_json};
const sheets = {{}};
ACTIONS.forEach(a => {{ const im = new Image(); im.src = a.sheet; sheets[a.action] = im; }});
const bgImg = new Image(); bgImg.src = '../map_frost_wide/plate_frost_1920.png';

const tabs = document.getElementById('tabs');
let cur = ACTIONS.find(a => a.action === 'run') || ACTIONS[0];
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
const zoomSel = document.getElementById('zoom'), flipCb = document.getElementById('flip'), scrollCb = document.getElementById('scroll'), info = document.getElementById('info');

function loop(now) {{
  const dt = Math.min((now - last) / 1000, 0.1); last = now;
  if (playing) {{
    acc += dt;
    while (acc >= 1 / cur.fps) {{ acc -= 1 / cur.fps; frame = (frame + 1) % cur.frames; }}
    if (scrollCb.checked && cur.action === 'run') {{
      gx = (gx + (flipCb.checked ? -110 : 110) * dt + 1280) % 1280;
    }}
  }}
  ctx.imageSmoothingEnabled = false;
  if (bgImg.complete && bgImg.naturalWidth) {{
    ctx.drawImage(bgImg, Math.round(gx), 20, 640, 320, 0, 0, 640, 320);
  }} else {{
    ctx.fillStyle = '#182433'; ctx.fillRect(0, 0, 640, 320);
    ctx.fillStyle = '#d4f4fa'; ctx.fillRect(0, 175, 640, 145);
  }}
  const z = Number(zoomSel.value);
  const im = sheets[cur.action];
  const [fw, fh] = cur.frameSize;
  const [ax, ay] = cur.anchor;
  const baseY = 264;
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
    (OUT_ROOT / "preview.html").write_text(html, encoding="utf-8")


def main() -> None:
    if SCRATCH_ROOT.exists():
        shutil.rmtree(SCRATCH_ROOT)
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    SCRATCH_ROOT.mkdir(parents=True, exist_ok=True)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    # 1. Render raw flat-lineless 512x512 frames for all 6 actions
    for name, count, _fps, _pol, fn in ACTIONS:
        raw_dir = SCRATCH_ROOT / name
        raw_dir.mkdir(parents=True, exist_ok=True)
        for i, im in enumerate(fn(count)):
            im.save(raw_dir / f"{name}_{i:02d}.png")

    # 2. Finish 'run' first to establish master Hi-Bit palette & hero target-height scale,
    #    then finish the remaining 5 actions sharing the exact same palette & --scale-ref!
    order = ["run", "idle", "attack", "block", "leap_attack", "die"]
    action_map = {a[0]: a for a in ACTIONS}
    ref_dir = OUT_ROOT / "run"
    palette_path = ref_dir / "palette.json"

    results: dict[str, dict] = {}
    for idx, name in enumerate(order):
        _, count, fps, policy, _ = action_map[name]
        out_dir = OUT_ROOT / name
        cmd = [
            sys.executable,
            str(FINISH_SCRIPT),
            "hibit",
            "--frames",
            str(SCRATCH_ROOT / name),
            "--output-dir",
            str(out_dir),
            "--loop-policy",
            policy,
            "--character",
            "swordwrath_v3",
            "--clip",
            name,
            "--role",
            "hero",
            "--outline",
            "#0b0f17",
            "--canvas",
            "192x160",
            "--canvas-anchor",
            "84,142",
        ]
        if idx == 0:
            cmd += ["--target-height", "76", "--colors", "15"]
        else:
            cmd += ["--scale-ref", str(ref_dir), "--no-area-norm", "--palette", str(palette_path)]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        print(f"[{name}] rc={res.returncode} {res.stdout.strip()[:160]}")
        if res.returncode not in (0, 4):
            print(res.stderr, file=sys.stderr)
            sys.exit(res.returncode)
        results[name] = postprocess_clip(out_dir, name, fps, policy == "cycle")

    if palette_path.exists():
        shutil.copy2(palette_path, OUT_ROOT / "palette.json")

    manifest = {
        "unit": "sword",
        "version": "v3_hibit",
        "canvas": [192, 160],
        "palette": "palette.json",
        "actions": [results[name] for name, *_ in ACTIONS],
    }
    (OUT_ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    make_master_contact(manifest)
    write_preview_html(manifest)

    # Keep v3 clean: remove per-action intermediate frames/, review-contact.png, finish.json, and dup palette.json
    for name, *_ in ACTIONS:
        act_dir = OUT_ROOT / name
        frames_dir = act_dir / "frames"
        if frames_dir.exists():
            shutil.rmtree(frames_dir)
        for clutter in ("review-contact.png", "finish.json", "palette.json"):
            cp = act_dir / clutter
            if cp.exists():
                cp.unlink()
    print(f"Finished v3 Swordwrath 6-action Hi-Bit set -> {OUT_ROOT}")


if __name__ == "__main__":
    main()
