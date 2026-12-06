"""v3 Hi-Bit Archer ("Archidon") animation generator: idle(8), run(10), attack(10), die(8) + arrow item.

Independent archer design: lean jet-black stickman scout with forest-emerald hooded cowl,
fluttering emerald-gold cloak tail, leather back quiver stuffed with feathered arrows,
curved wooden recurve longbow with bowstring & nocked arrow.
"""

from __future__ import annotations

import math
from PIL import Image, ImageDraw

from rig_math import (
    build_unit_hibit_set,
    draw_capsule,
    draw_curved_torso,
    draw_flowing_ribbon,
    draw_stick_leg,
    pt_from_angle,
    scissor_leg_angles,
)

W, H = 640, 640
GY = 520.0
CX = 280.0
THIGH, SHIN, TORSO, UA, FA, HR = 62.0, 58.0, 76.0, 36.0, 34.0, 25.5

# Self-contained Archer palette
INK = (14, 18, 24, 255)
INK_B = (34, 42, 52, 255)
RIM = (88, 112, 128, 255)
HOOD_D = (24, 72, 52, 255)
HOOD_M = (46, 126, 86, 255)
HOOD_L = (98, 184, 130, 255)
WOOD_D = (92, 54, 24, 255)
WOOD_M = (164, 108, 52, 255)
WOOD_L = (224, 174, 96, 255)
STRING = (242, 236, 214, 255)
STEEL = (226, 236, 246, 255)
FLETCH = (228, 86, 64, 255)


def draw_quiver(d: ImageDraw.ImageDraw, sh: tuple[float, float], hip: tuple[float, float], torso_deg: float) -> None:
    tr = math.radians(torso_deg)
    bx = (sh[0] + hip[0]) * 0.5 - math.cos(tr) * 18.0
    by = (sh[1] + hip[1]) * 0.5 - math.sin(tr) * 18.0
    # Diagonal leather quiver tube
    p0 = (bx - 14, by + 26)
    p1 = (bx + 4, by - 30)
    draw_capsule(d, p0, p1, 9.0, 10.5, WOOD_D)
    draw_capsule(d, (p0[0] + 2, p0[1]), (p1[0] + 2, p1[1]), 4.5, 5.5, WOOD_M)
    # Feathered arrow fletchings sticking out of quiver
    for dx, dy in [(-6, -12), (1, -15), (8, -10)]:
        d.polygon([(p1[0] + dx, p1[1] + dy), (p1[0] + dx - 5, p1[1] + dy - 14), (p1[0] + dx + 5, p1[1] + dy - 11)], fill=FLETCH)


def draw_hood_and_cloak(d: ImageDraw.ImageDraw, head: tuple[float, float], sh: tuple[float, float], phase: float, wind: float) -> None:
    hx, hy = head
    # Graceful tapered ranger scarf + lower secondary cloak tail with S-wave folds & sharp pointed ends
    draw_flowing_ribbon(
        d,
        (sh[0] - 8.0, sh[1] + 5.0),
        phase,
        length=48.0 + 44.0 * wind,
        width=9.5,
        wind=wind,
        drop=44.0,
        col_dark=HOOD_D,
        col_mid=HOOD_M,
        col_light=HOOD_L,
        ground_y=GY,
        phase_shift=0.55,
        swallowtail=True,
    )
    draw_flowing_ribbon(
        d,
        (sh[0] - 6.0, sh[1] - 1.0),
        phase,
        length=36.0 + 36.0 * wind,
        width=6.8,
        wind=wind,
        drop=32.0,
        col_dark=HOOD_D,
        col_mid=HOOD_M,
        col_light=HOOD_L,
        ground_y=GY,
        phase_shift=0.0,
        swallowtail=False,
    )

    # Pointed sculpted archer hood over head
    d.polygon([
        (hx - 30, hy - 2), (hx - 40, hy - 15), (hx - 14, hy - 31),
        (hx + 16, hy - 28), (hx + 28, hy - 12), (hx + 12, hy - 10), (hx - 12, hy - 4),
    ], fill=HOOD_M)
    d.polygon([(hx - 18, hy - 26), (hx + 14, hy - 26), (hx + 24, hy - 14), (hx + 4, hy - 16)], fill=HOOD_L)
    # Shoulder cowl collar wrapping neatly around neck
    d.polygon([(sh[0] - 20, sh[1] - 6), (sh[0] + 18, sh[1] - 4), (sh[0] + 13, sh[1] + 12), (sh[0] - 17, sh[1] + 10)], fill=HOOD_D)
    d.polygon([(sh[0] - 16, sh[1] - 6), (sh[0] + 14, sh[1] - 4), (sh[0] + 10, sh[1] + 4), (sh[0] - 12, sh[1] + 4)], fill=HOOD_M)


def draw_bow(
    d: ImageDraw.ImageDraw,
    bow_hand: tuple[float, float],
    draw_hand: tuple[float, float] | None,
    bow_ang_deg: float,
    pull: float,
    has_arrow: bool,
) -> None:
    """Curved recurve bow held by bow_hand; string pulls back smoothly with pull in [0..1]."""
    rad = math.radians(bow_ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (bow_hand[0] + lx * ca + ly * nx, bow_hand[1] + lx * sa + ly * ny)

    bend = 10.0 * pull
    top_tip = lp(-10.0 - bend, -58.0)
    bot_tip = lp(-10.0 - bend, 58.0)
    top_mid = lp(12.0 - bend * 0.3, -30.0)
    bot_mid = lp(12.0 - bend * 0.3, 30.0)
    grip = lp(8.0, 0.0)

    # Bowstring
    nock = draw_hand if (draw_hand is not None and pull > 0.05) else lp(-10.0 - bend, 0.0)
    draw_capsule(d, top_tip, nock, 2.4, 2.4, STRING)
    draw_capsule(d, nock, bot_tip, 2.4, 2.4, STRING)

    # Curved wooden limbs
    for p0, p1, r0, r1 in [
        (top_tip, top_mid, 4.2, 6.2),
        (top_mid, grip, 6.2, 6.8),
        (grip, bot_mid, 6.8, 6.2),
        (bot_mid, bot_tip, 6.2, 4.2),
    ]:
        draw_capsule(d, p0, p1, r0, r1, WOOD_D)
        draw_capsule(d, (p0[0] + 2, p0[1]), (p1[0] + 2, p1[1]), r0 * 0.6, r1 * 0.6, WOOD_M)
    draw_capsule(d, lp(8, -10), lp(8, 10), 6.5, 6.5, WOOD_L)

    # Nocked arrow
    if has_arrow:
        tip = lp(42.0 + (1.0 - pull) * 26.0, 0.0)
        draw_capsule(d, nock, tip, 3.0, 2.8, WOOD_L)
        # Steel arrowhead
        d.polygon([
            (tip[0] + ca * 14, tip[1] + sa * 14),
            (tip[0] - ca * 2 + nx * 7, tip[1] - sa * 2 + ny * 7),
            (tip[0] - ca * 2 - nx * 7, tip[1] - sa * 2 - ny * 7),
        ], fill=STEEL)
        # Fletching
        d.polygon([
            (nock[0] + ca * 14, nock[1] + sa * 14),
            (nock[0] + nx * 7, nock[1] + ny * 7),
            (nock[0] - nx * 7, nock[1] - ny * 7),
        ], fill=FLETCH)


def render_archer(
    *,
    hip: tuple[float, float],
    torso_deg: float,
    nl: tuple[float, float, float],
    fl: tuple[float, float, float],
    far_arm: tuple[float, float],  # holds bow
    near_arm: tuple[float, float], # draws string
    bow_deg: float,
    pull: float,
    has_arrow: bool,
    phase: float,
    wind: float = 0.6,
    clamp: bool = True,
) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(torso_deg)
    sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
    hd = (sh[0] + math.sin(tr) * 27.0, sh[1] - math.cos(tr) * 27.0)

    draw_quiver(d, sh, hip, torso_deg)
    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, INK_B, None, clamp_ground=clamp)

    # Bow arm (far arm extended forward)
    fel = pt_from_angle(sh, UA, far_arm[0])
    fha = pt_from_angle(fel, FA, far_arm[0] + far_arm[1])
    draw_capsule(d, sh, fel, 7.6, 6.2, INK_B)
    draw_capsule(d, fel, fha, 6.2, 5.8, INK_B)

    draw_curved_torso(d, hip, sh, torso_deg, INK, RIM, r_base=9.6, r_chest_add=3.4)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, INK)
    d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=INK)
    draw_hood_and_cloak(d, hd, sh, phase, wind)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, INK, RIM, clamp_ground=clamp)

    nel = pt_from_angle(sh, UA, near_arm[0])
    nha = pt_from_angle(nel, FA, near_arm[0] + near_arm[1])
    draw_bow(d, fha, nha if pull > 0.05 else None, bow_deg, pull, has_arrow)
    draw_capsule(d, sh, nel, 7.8, 6.6, INK)
    draw_capsule(d, nel, nha, 6.6, 6.2, INK)
    return img


def gen_idle(n: int = 8) -> list[Image.Image]:
    out = []
    for i in range(n):
        p = i / n
        b = math.sin(2 * math.pi * p)
        out.append(render_archer(
            hip=(CX - 4, GY - 114 + b * 2.2), torso_deg=7 + b * 1.2,
            nl=(18, 18 + b * 2, 0), fl=(-20, 8, 4),
            far_arm=(46, 12), near_arm=(-8, 44),
            bow_deg=12 + b * 2, pull=0.0, has_arrow=True, phase=p, wind=0.35,
        ))
    return out


def gen_run(n: int = 10) -> list[Image.Image]:
    out = []
    for i in range(n):
        p = i / n
        tau = 2 * math.pi * p
        bob = -10.0 * math.cos(2 * tau)
        c = math.cos(tau)
        out.append(render_archer(
            hip=(CX - 4 + 3 * math.sin(2 * tau), GY - 114 + bob),
            torso_deg=17 + 2 * math.cos(2 * tau),
            nl=scissor_leg_angles(tau, stride_deg=35.0, knee_lift=54.0),
            fl=scissor_leg_angles(tau + math.pi, stride_deg=35.0, knee_lift=54.0),
            far_arm=(34 + 16 * c, 24),
            near_arm=(-16 - 24 * c, 54),
            bow_deg=18 - 10 * c, pull=0.0, has_arrow=False, phase=p, wind=1.0,
        ))
    return out


def gen_attack(n: int = 10) -> list[Image.Image]:
    """Raise bow -> reach & nock -> full tense draw -> crisp release recoil -> settle."""
    # (hip_dx, torso, far_arm, near_arm, bow_deg, pull, has_arrow)
    keys = [
        (-4,  8, (54, 10), ( 12,  44),   8, 0.00, True),   # f00 aim raise
        (-6,  5, (82,  4), ( 48,  26),  -4, 0.15, True),   # f01 nock arrow
        (-8,  3, (88,  2), ( 22,  68),  -6, 0.45, True),   # f02 drawing 1
        (-9,  1, (90,  0), (  2,  96),  -6, 0.78, True),   # f03 drawing 2
        (-10, 0, (90,  0), (-12, 114),  -6, 1.00, True),   # f04 FULL DRAW HOLD
        (-10, 0, (90,  0), (-14, 116),  -6, 1.00, True),   # f05 aim tension
        (-6,  4, (94,  0), (-34,  92),  -8, 0.00, False),  # f06 LOOSE! arrow fires
        (-5,  6, (88,  4), (-28,  72),  -4, 0.00, False),  # f07 string snap recoil
        (-4,  7, (68,  8), (-16,  56),   4, 0.00, False),  # f08 lower bow
        (-4,  8, (50, 12), (-10,  46),  10, 0.00, True),   # f09 re-nock ready
    ]
    return [
        render_archer(
            hip=(CX + hx, GY - 114), torso_deg=tor,
            nl=(22, 22, 0), fl=(-24, 10, 4),
            far_arm=fa, near_arm=na, bow_deg=bd, pull=pl, has_arrow=ha,
            phase=i / n, wind=0.5,
        )
        for i, (hx, tor, fa, na, bd, pl, ha) in enumerate(keys[:n])
    ]


def gen_die(n: int = 8) -> list[Image.Image]:
    keys = [
        (  0,  0,   4, (16, 18,  0), (-16, 10,  4), (44, 14), (-10, 40),  12),
        ( -2,  6, -16, (22, 18,  0), ( -8, 12,  4), (60, 10), ( 16, 28), -10),
        ( -4, 18, -34, (32, 20, -4), ( 10, 14,  0), (72,  8), ( 36, 18), -28),
        ( -6, 36, -50, (44, 22, -8), ( 26, 16, -4), (78,  6), ( 50, 14), -44),
        ( -8, 56, -66, (58, 20,-12), ( 44, 18, -8), (82,  6), ( 62, 10), -58),
        (-10, 74, -78, (70, 16,-16), ( 60, 16,-12), (84,  6), ( 72,  8), -70),
        (-10, 84, -85, (80, 12,-20), ( 74, 12,-16), (86,  4), ( 80,  6), -78),
        (-10, 86, -87, (84, 10,-20), ( 78, 10,-16), (88,  4), ( 84,  4), -82),
    ]
    return [
        render_archer(
            hip=(CX + hx, GY - 114 + hy), torso_deg=tor, nl=nl, fl=fl,
            far_arm=fa, near_arm=na, bow_deg=bd, pull=0.0, has_arrow=False,
            phase=i / n, wind=0.15, clamp=True,
        )
        for i, (hx, hy, tor, nl, fl, fa, na, bd) in enumerate(keys[:n])
    ]


def make_arrow_sprite() -> Image.Image:
    im = Image.new("RGBA", (32, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 5, 24, 6), fill=WOOD_L)
    d.polygon([(30, 5), (23, 2), (23, 9)], fill=STEEL)
    d.polygon([(8, 5), (2, 2), (4, 5), (2, 9)], fill=FLETCH)
    return im


def main() -> None:
    build_unit_hibit_set(
        unit="archer",
        actions=[
            ("idle",   8,  10, "cycle",   gen_idle),
            ("run",    10, 15, "cycle",   gen_run),
            ("attack", 10, 16, "oneshot", gen_attack),
            ("die",    8,  12, "oneshot", gen_die),
        ],
        ref_action="run",
        target_height=76,
        colors=15,
        canvas="192x160",
        canvas_anchor="84,142",
        extra_items={"arrow": make_arrow_sprite()},
    )


if __name__ == "__main__":
    main()
