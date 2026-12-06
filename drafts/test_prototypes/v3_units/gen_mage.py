"""v3 Hi-Bit Mage ("Magikill") animation generator:
  idle(6), walk(8), fly(8), cast_single(8), cast_aoe(10), die(8).

Independent mage design: robed jet-black stickman sorcerer with tall pointed royal-indigo
wizard hat trimmed in gold, flowing violet-crimson layered arcane robes, and gnarled dark
wood staff crowned with a blazing floating golden-amber fire orb.
"""

from __future__ import annotations

import math
from PIL import Image, ImageDraw

from rig_math import (
    build_unit_hibit_set,
    draw_capsule,
    draw_curved_torso,
    draw_stick_leg,
    pt_from_angle,
    scissor_leg_angles,
)

W, H = 512, 512
GY = 418.0
CX = 256.0
THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 76.0, 35.0, 33.0, 25.5

# Self-contained Mage palette
INK = (14, 16, 26, 255)
INK_B = (32, 34, 50, 255)
ROBE_D = (44, 24, 72, 255)
ROBE_M = (86, 44, 134, 255)
ROBE_L = (138, 82, 186, 255)
GOLD_D = (158, 102, 24, 255)
GOLD_M = (238, 182, 54, 255)
STAFF_D = (64, 42, 28, 255)
STAFF_M = (118, 78, 48, 255)
FIRE_OUT = (232, 76, 24, 255)
FIRE_MID = (255, 168, 36, 255)
FIRE_CORE = (255, 248, 198, 255)


def draw_wizard_hat(d: ImageDraw.ImageDraw, head: tuple[float, float], tilt: float) -> None:
    hx, hy = head
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hx + lx * ca - ly * sa, hy + lx * sa + ly * ca)
    # Wide angled brim
    d.polygon([lp(-44, -10), lp(42, -14), lp(34, -4), lp(-36, -2)], fill=ROBE_D)
    # Tall crooked spire cone
    d.polygon([lp(-24, -12), lp(22, -14), lp(2, -62), lp(-30, -82), lp(-16, -42)], fill=ROBE_M)
    d.polygon([lp(-8, -14), lp(22, -14), lp(2, -62), lp(-18, -74), lp(-4, -42)], fill=ROBE_L)
    # Gold band around crown
    d.polygon([lp(-24, -12), lp(22, -14), lp(20, -22), lp(-22, -20)], fill=GOLD_M)


def draw_robe_skirt(d: ImageDraw.ImageDraw, hip: tuple[float, float], sh: tuple[float, float], phase: float, float_amt: float) -> None:
    tau = 2 * math.pi * phase
    sway = math.sin(tau) * (8.0 + 10.0 * float_amt)
    hem_y = min(GY - 4.0, hip[1] + 92.0 - 12.0 * float_amt)
    sh_y = min(GY - 10.0, sh[1] + 6.0)
    # Layered flowing wizard mantle behind body
    d.polygon([
        (sh[0] - 18, sh_y),
        (sh[0] + 14, sh_y + 2),
        (hip[0] + 24 + sway * 0.4, hem_y),
        (hip[0] - 48 + sway, min(GY - 2.0, hem_y + 4)),
    ], fill=ROBE_D)
    d.polygon([
        (sh[0] - 12, sh_y + 2),
        (sh[0] + 10, sh_y + 2),
        (hip[0] + 16 + sway * 0.4, min(GY - 4.0, hem_y - 4)),
        (hip[0] - 28 + sway, hem_y),
    ], fill=ROBE_M)
    # Gold trim along hem
    d.polygon([
        (hip[0] - 46 + sway, min(GY - 6.0, hem_y - 4)),
        (hip[0] + 22 + sway * 0.4, min(GY - 6.0, hem_y - 6)),
        (hip[0] + 24 + sway * 0.4, min(GY - 2.0, hem_y + 2)),
        (hip[0] - 48 + sway, min(GY - 2.0, hem_y + 4)),
    ], fill=GOLD_M)


def draw_staff(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float, orb_glow: float) -> None:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)
    # Long wizard staff extending both ways from hand
    d.polygon([lp(-82, -5.0), lp(88, -5.0), lp(88, 5.0), lp(-82, 5.0)], fill=STAFF_D)
    d.polygon([lp(-80, -5.0), lp(88, -5.0), lp(88, -1.0), lp(-80, -1.0)], fill=STAFF_M)
    # Gold cradle prongs at staff head
    d.polygon([lp(78, -12), lp(104, -18), lp(98, -6), lp(98, 6), lp(104, 18), lp(78, 12)], fill=GOLD_D)
    d.polygon([lp(82, -9), lp(100, -14), lp(94, -4), lp(94, 4), lp(100, 14), lp(82, 9)], fill=GOLD_M)
    # Blazing floating fire orb
    orb = lp(102, 0)
    r_o = 15.0 + 14.0 * orb_glow
    d.ellipse((orb[0] - r_o, orb[1] - r_o, orb[0] + r_o, orb[1] + r_o), fill=FIRE_OUT)
    r_m = r_o * 0.72
    d.ellipse((orb[0] - r_m, orb[1] - r_m, orb[0] + r_m, orb[1] + r_m), fill=FIRE_MID)
    r_c = r_o * 0.42
    d.ellipse((orb[0] - r_c, orb[1] - r_c, orb[0] + r_c, orb[1] + r_c), fill=FIRE_CORE)


def render_mage(
    *,
    hip: tuple[float, float],
    torso_deg: float,
    head_tilt: float,
    nl: tuple[float, float, float],
    fl: tuple[float, float, float],
    na: tuple[float, float],
    fa: tuple[float, float],
    staff_deg: float,
    orb_glow: float,
    phase: float,
    float_amt: float = 0.0,
    clamp: bool = True,
) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(torso_deg)
    sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
    hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, INK_B, None, clamp_ground=clamp)
    draw_robe_skirt(d, hip, sh, phase, float_amt)
    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, INK, None, clamp_ground=clamp)

    fel = pt_from_angle(sh, UA, fa[0])
    fha = pt_from_angle(fel, FA, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 8.2, 7.6, ROBE_D)
    draw_capsule(d, fel, fha, 7.6, 6.4, INK_B)

    draw_curved_torso(d, hip, sh, torso_deg, INK, ROBE_L, r_base=10.0, r_chest_add=3.2)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, INK)
    d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=INK)
    # Glowing mystic eyes inside hood shadow
    d.ellipse((hd[0] + 6, hd[1] - 4, hd[0] + 14, hd[1] + 3), fill=FIRE_CORE)
    draw_wizard_hat(d, hd, head_tilt)

    nel = pt_from_angle(sh, UA, na[0])
    nha = pt_from_angle(nel, FA, na[0] + na[1])
    draw_staff(d, nha, staff_deg, orb_glow)
    draw_capsule(d, sh, nel, 8.6, 8.0, ROBE_M)
    draw_capsule(d, nel, nha, 7.6, 6.4, INK)
    return img


def gen_idle(n: int = 6) -> list[Image.Image]:
    out = []
    for i in range(n):
        p = i / n
        b = math.sin(2 * math.pi * p)
        out.append(render_mage(
            hip=(CX - 4, GY - 110 + b * 2.5), torso_deg=5 + b, head_tilt=3,
            nl=(12, 12, 0), fl=(-14, 8, 4),
            na=(26, 26 + b * 3), fa=(-12, 32),
            staff_deg=-84 + b * 2, orb_glow=0.25 + 0.15 * b, phase=p,
        ))
    return out


def gen_walk(n: int = 8) -> list[Image.Image]:
    out = []
    for i in range(n):
        p = i / n
        tau = 2 * math.pi * p
        c = math.cos(tau)
        out.append(render_mage(
            hip=(CX - 4, GY - 110 - 6 * math.cos(2 * tau)), torso_deg=11, head_tilt=5,
            nl=scissor_leg_angles(tau, stride_deg=24.0, knee_lift=36.0),
            fl=scissor_leg_angles(tau + math.pi, stride_deg=24.0, knee_lift=36.0),
            na=(22 + 12 * c, 28), fa=(-10 - 18 * c, 36),
            staff_deg=-76 + 8 * c, orb_glow=0.3, phase=p, float_amt=0.15,
        ))
    return out


def gen_fly(n: int = 8) -> list[Image.Image]:
    """Levitating hover glide with trailing legs and glowing orb."""
    out = []
    for i in range(n):
        p = i / n
        b = math.sin(2 * math.pi * p)
        out.append(render_mage(
            hip=(CX - 4, GY - 142 + b * 8.0), torso_deg=18 + b * 2, head_tilt=6,
            nl=(-16, 24 + b * 4, 24), fl=(-26, 32 - b * 4, 28),
            na=(36, 24), fa=(-24, 32),
            staff_deg=-52 + b * 4, orb_glow=0.65 + 0.2 * b, phase=p, float_amt=1.0, clamp=False,
        ))
    return out


def gen_cast_single(n: int = 8) -> list[Image.Image]:
    """Channel fire orb & thrust staff forward to shoot straight fireball."""
    keys = [
        ( -4,  0,  6, ( 26, 26), (-12, 32), -84, 0.30),
        ( -8,  0,  0, ( 10, 56), ( 18, 48), -96, 0.55),
        (-10, -2, -4, (  2, 68), ( 32, 54), -102, 0.85),
        ( -2,  0, 12, ( 68, 12), ( 56, 22), -24, 1.00),  # THRUST FORWARD FIRE!
        (  6,  2, 18, ( 86,  4), ( 70, 12),  -4, 1.00),  # RELEASE!
        (  4,  2, 14, ( 78,  8), ( 54, 18), -14, 0.70),
        (  0,  0, 10, ( 52, 18), ( 20, 26), -48, 0.45),
        ( -4,  0,  6, ( 26, 26), (-12, 32), -84, 0.30),
    ]
    return [
        render_mage(
            hip=(CX + hx, GY - 110 + hy), torso_deg=tor, head_tilt=tor * 0.5,
            nl=(16, 16, 0), fl=(-18, 10, 4), na=na, fa=fa,
            staff_deg=sd, orb_glow=og, phase=i / n, float_amt=0.35 if 2 <= i <= 5 else 0.0,
        )
        for i, (hx, hy, tor, na, fa, sd, og) in enumerate(keys[:n])
    ]


def gen_cast_aoe(n: int = 10) -> list[Image.Image]:
    """Levitate slightly and raise staff skyward for roaring AOE spell blast."""
    keys = [
        (0,   0,  6, ( 26, 26), (-12, 32), -84, 0.35),
        (0,  -8,  0, ( 74, 34), ( 62, 38), -90, 0.65),
        (0, -18, -4, (124, 24), (112, 28), -90, 0.90),
        (0, -26, -6, (152, 14), (144, 18), -90, 1.15),  # SKY CHANNEL PEAK
        (0, -28, -6, (156, 12), (148, 16), -90, 1.35),  # MAX BLAZE
        (0, -24, -4, (148, 14), (140, 18), -90, 1.25),
        (0, -10, 10, ( 96, 10), ( 84, 16), -56, 0.95),  # SLAM RELEASE
        (0,   0, 14, ( 62, 18), ( 38, 24), -68, 0.65),
        (0,   0, 10, ( 42, 22), (  8, 28), -78, 0.45),
        (0,   0,  6, ( 26, 26), (-12, 32), -84, 0.30),
    ]
    return [
        render_mage(
            hip=(CX - 4, GY - 110 + hy), torso_deg=tor, head_tilt=tor * 0.6,
            nl=(10, 18, 6 if hy < -10 else 0), fl=(-14, 16, 10 if hy < -10 else 4),
            na=na, fa=fa, staff_deg=sd, orb_glow=og, phase=i / n,
            float_amt=1.0 if hy < -10 else 0.1, clamp=(hy >= -8),
        )
        for i, (_hx, hy, tor, na, fa, sd, og) in enumerate(keys[:n])
    ]


def gen_die(n: int = 8) -> list[Image.Image]:
    keys = [
        (  0,  0,   4, (14, 16,  0), (-14, 10,  4), (26, 26), (-12, 32), -84),
        ( -2,  6, -16, (22, 18,  0), ( -8, 12,  4), (44, 18), ( 16, 26), -66),
        ( -4, 18, -34, (32, 20, -4), ( 10, 14,  0), (58, 14), ( 36, 18), -50),
        ( -4, 36, -50, (44, 22, -8), ( 26, 16, -4), (68, 10), ( 50, 12), -34),
        ( -2, 56, -66, (58, 20,-12), ( 44, 18, -8), (74,  8), ( 62, 10), -18),
        (  0, 72, -78, (70, 16,-16), ( 60, 16,-12), (78,  8), ( 72,  8),  -4),
        (  2, 80, -85, (80, 12,-20), ( 74, 12,-16), (82,  6), ( 80,  6),   4),
        (  2, 82, -87, (84, 10,-20), ( 78, 10,-16), (84,  4), ( 82,  4),   8),
    ]
    return [
        render_mage(
            hip=(CX + hx, GY - 110 + hy), torso_deg=tor, head_tilt=tor * 0.85,
            nl=nl, fl=fl, na=na, fa=fa, staff_deg=sd, orb_glow=max(0.0, 0.3 - i * 0.05),
            phase=i / n, float_amt=0.0, clamp=True,
        )
        for i, (hx, hy, tor, nl, fl, na, fa, sd) in enumerate(keys[:n])
    ]


def main() -> None:
    build_unit_hibit_set(
        unit="mage",
        actions=[
            ("idle",        6,  10, "cycle",   gen_idle),
            ("walk",        8,  12, "cycle",   gen_walk),
            ("fly",         8,  14, "cycle",   gen_fly),
            ("cast_single", 8,  16, "oneshot", gen_cast_single),
            ("cast_aoe",    10, 16, "oneshot", gen_cast_aoe),
            ("die",         8,  12, "oneshot", gen_die),
        ],
        ref_action="walk",
        target_height=82,
        colors=15,
        canvas="128x128",
        canvas_anchor="58,116",
    )


if __name__ == "__main__":
    main()
