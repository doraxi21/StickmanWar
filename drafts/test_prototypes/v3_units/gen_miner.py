"""v3 Hi-Bit Miner animation generator: idle(6), walk(10), mine(10), die(8).

Independent miner design: athletic jet-black stickman with sturdy brown leather helmet,
glowing brass headlamp gem, bulging gold-ore canvas sack slung on back, and steel-headed
wooden pickaxe.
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
THIGH, SHIN, TORSO, UA, FA, HR = 58.0, 56.0, 74.0, 35.0, 33.0, 25.5

# Self-contained Miner palette
INK = (16, 20, 26, 255)
INK_B = (36, 42, 52, 255)
RIM = (88, 102, 120, 255)
LEATHER_D = (74, 46, 26, 255)
LEATHER_M = (128, 84, 46, 255)
LEATHER_L = (176, 122, 72, 255)
SACK_D = (62, 52, 42, 255)
SACK_M = (104, 88, 68, 255)
GOLD_M = (232, 178, 38, 255)
GOLD_L = (255, 232, 122, 255)
WOOD_M = (138, 86, 40, 255)
STEEL_D = (72, 84, 98, 255)
STEEL_L = (212, 226, 240, 255)


def draw_helmet_miner(d: ImageDraw.ImageDraw, head: tuple[float, float], tilt: float) -> None:
    hx, hy = head
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hx + lx * ca - ly * sa, hy + lx * sa + ly * ca)
    # Rounded miner's hard-cap with brim
    d.polygon([lp(-28, -2), lp(-25, -20), lp(-10, -30), lp(14, -29), lp(28, -16), lp(32, -3), lp(12, -6), lp(-18, -4)], fill=LEATHER_M)
    d.polygon([lp(-16, -26), lp(12, -27), lp(24, -15), lp(8, -14), lp(-12, -16)], fill=LEATHER_L)
    d.polygon([lp(-28, -2), lp(32, -3), lp(28, 3), lp(-24, 3)], fill=LEATHER_D)
    # Glowing brass headlamp gem on brow
    l0 = lp(22, -14)
    d.ellipse((l0[0] - 8, l0[1] - 8, l0[0] + 8, l0[1] + 8), fill=GOLD_M)
    d.ellipse((l0[0] - 4, l0[1] - 4, l0[0] + 4, l0[1] + 4), fill=GOLD_L)


def draw_gold_sack(d: ImageDraw.ImageDraw, shoulder: tuple[float, float], hip: tuple[float, float], bounce: float) -> None:
    sx = (shoulder[0] + hip[0]) * 0.5 - 32.0
    sy = (shoulder[1] + hip[1]) * 0.5 + 4.0 + bounce
    d.ellipse((sx - 28, sy - 26, sx + 22, sy + 28), fill=SACK_D)
    d.ellipse((sx - 24, sy - 24, sx + 16, sy + 20), fill=SACK_M)
    # Gold nuggets peeking out top tie
    d.polygon([(sx - 12, sy - 20), (sx - 4, sy - 34), (sx + 6, sy - 24), (sx + 12, sy - 32), (sx + 16, sy - 18)], fill=GOLD_M)
    d.polygon([(sx - 6, sy - 22), (sx - 2, sy - 31), (sx + 4, sy - 22)], fill=GOLD_L)
    # Rope strap over shoulder
    draw_capsule(d, (sx + 10, sy - 18), (shoulder[0] + 4, shoulder[1] + 2), 4.0, 4.0, LEATHER_L)


def draw_pickaxe(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float) -> None:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)
    # Timber haft
    d.polygon([lp(-24, -4.5), lp(96, -4.5), lp(96, 4.5), lp(-24, 4.5)], fill=WOOD_M)
    d.polygon([lp(-24, -4.5), lp(96, -4.5), lp(96, -1.0), lp(-24, -1.0)], fill=LEATHER_L)
    # Curved forged double pick head at tip (lx ~ 84..96)
    head_dark = [lp(92, -6), lp(82, -38), lp(70, -48), lp(78, -22), lp(78, 22), lp(70, 48), lp(82, 38), lp(92, 6)]
    d.polygon(head_dark, fill=STEEL_D)
    head_hi = [lp(92, -5), lp(84, -34), lp(74, -44), lp(82, -18), lp(82, 18), lp(74, 44), lp(84, 34), lp(92, 5)]
    d.polygon(head_hi, fill=STEEL_L)


def render_miner(
    *,
    hip: tuple[float, float],
    torso_deg: float,
    head_tilt: float,
    nl: tuple[float, float, float],
    fl: tuple[float, float, float],
    na: tuple[float, float],
    fa: tuple[float, float],
    pick_deg: float,
    sack_b: float = 0.0,
    clamp: bool = True,
) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(torso_deg)
    sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
    hd = (sh[0] + math.sin(tr) * 26.0, sh[1] - math.cos(tr) * 26.0)

    draw_gold_sack(d, sh, hip, sack_b)
    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, INK_B, None, clamp_ground=clamp)

    fel = pt_from_angle(sh, UA, fa[0])
    fha = pt_from_angle(fel, FA, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 8.0, 6.6, INK_B)
    draw_capsule(d, fel, fha, 6.6, 6.0, INK_B)

    draw_curved_torso(d, hip, sh, torso_deg, INK, RIM)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.2, 7.2, INK)
    d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=INK)
    draw_helmet_miner(d, hd, head_tilt)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, INK, RIM, clamp_ground=clamp)

    nel = pt_from_angle(sh, UA, na[0])
    nha = pt_from_angle(nel, FA, na[0] + na[1])
    draw_pickaxe(d, nha, pick_deg)
    draw_capsule(d, sh, nel, 8.2, 7.0, INK)
    draw_capsule(d, nel, nha, 7.0, 6.4, INK)
    return img


def gen_idle(n: int = 6) -> list[Image.Image]:
    out = []
    for i in range(n):
        b = math.sin(2 * math.pi * i / n)
        out.append(render_miner(
            hip=(CX - 4, GY - 108 + b * 2.5), torso_deg=11 + b * 1.5, head_tilt=5 + b,
            nl=(18, 22 + b * 2, 0), fl=(-18, 10, 4),
            na=(18, 36 + b * 3), fa=(-12, 32), pick_deg=-62 + b * 3, sack_b=b * 2.0,
        ))
    return out


def gen_walk(n: int = 10) -> list[Image.Image]:
    out = []
    for i in range(n):
        tau = 2 * math.pi * i / n
        bob = -8.0 * math.cos(2 * tau)
        c = math.cos(tau)
        out.append(render_miner(
            hip=(CX - 4 + 2.5 * math.sin(2 * tau), GY - 108 + bob),
            torso_deg=17 + 2 * math.cos(2 * tau), head_tilt=7,
            nl=scissor_leg_angles(tau, stride_deg=30.0, knee_lift=46.0),
            fl=scissor_leg_angles(tau + math.pi, stride_deg=30.0, knee_lift=46.0),
            na=(-10 - 18 * c, 44), fa=(10 + 28 * c, 48),
            pick_deg=-72 - 14 * c, sack_b=-bob * 0.5,
        ))
    return out


def gen_mine(n: int = 10) -> list[Image.Image]:
    """Full overhead pickaxe windup -> downward strike into gold vein -> lift back."""
    keys = [
        ( -4,  0, 12,  4, ( 22, 26, 0), (-20, 10, 4), ( 20, 38), ( 16, 40),  -56),  # f00 ready
        ( -8,  2,  4, -2, ( 18, 24, 0), (-24, 14, 6), ( 88, 42), ( 78, 46), -110),  # f01 lift
        (-12,  4, -6, -6, ( 14, 22, 0), (-28, 16, 8), (144, 34), (132, 38), -150),  # f02 peak raise
        (-12,  4, -8, -8, ( 14, 22, 0), (-28, 16, 8), (152, 30), (140, 34), -158),  # f03 hold apex
        (  0,  2, 16,  8, ( 28, 30, 0), (-22, 12, 6), ( 92, 16), ( 84, 20),  -42),  # f04 swing down
        ( 12,  8, 36, 16, ( 36, 42, 0), (-26, 16, 8), ( 38, 12), ( 32, 16),   34),  # f05 STRIKE ORE!
        ( 14, 10, 38, 18, ( 38, 44, 0), (-28, 18, 8), ( 32, 16), ( 26, 20),   40),  # f06 impact settle
        (  8,  6, 28, 12, ( 30, 36, 0), (-24, 14, 6), ( 28, 26), ( 24, 28),   14),  # f07 pull out
        (  2,  2, 18,  8, ( 25, 30, 0), (-22, 12, 5), ( 24, 32), ( 20, 34),  -22),  # f08 lift
        ( -4,  0, 12,  4, ( 22, 26, 0), (-20, 10, 4), ( 20, 38), ( 16, 40),  -56),  # f09 reset
    ]
    return [
        render_miner(
            hip=(CX + hx, GY - 108 + hy), torso_deg=tor, head_tilt=ht,
            nl=nl, fl=fl, na=na, fa=fa, pick_deg=pk, sack_b=hy * 0.4,
        )
        for hx, hy, tor, ht, nl, fl, na, fa, pk in keys[:n]
    ]


def gen_die(n: int = 8) -> list[Image.Image]:
    keys = [
        (  0,  0,   4, (16, 18,  0), (-16, 10,  4), (24, 32), (-10, 30), -54),
        ( -2,  6, -16, (22, 18,  0), ( -8, 12,  4), (44, 22), ( 18, 24), -62),
        ( -4, 18, -34, (32, 20, -4), ( 10, 14,  0), (58, 14), ( 36, 18), -56),
        ( -6, 36, -50, (44, 22, -8), ( 26, 16, -4), (66, 10), ( 48, 14), -40),
        ( -8, 56, -66, (58, 20,-12), ( 44, 18, -8), (72,  8), ( 60, 10), -20),
        (-10, 72, -78, (70, 16,-16), ( 60, 16,-12), (76,  8), ( 70,  8),   0),
        (-10, 82, -85, (80, 12,-20), ( 74, 12,-16), (82,  6), ( 78,  6),  10),
        (-10, 84, -87, (84, 10,-20), ( 78, 10,-16), (84,  4), ( 82,  4),  14),
    ]
    return [
        render_miner(
            hip=(CX + hx, GY - 108 + hy), torso_deg=tor, head_tilt=tor * 0.85,
            nl=nl, fl=fl, na=na, fa=fa, pick_deg=pk, clamp=True,
        )
        for hx, hy, tor, nl, fl, na, fa, pk in keys[:n]
    ]


def main() -> None:
    build_unit_hibit_set(
        unit="miner",
        actions=[
            ("idle", 6,  10, "cycle",   gen_idle),
            ("walk", 10, 14, "cycle",   gen_walk),
            ("mine", 10, 14, "cycle",   gen_mine),
            ("die",  8,  12, "oneshot", gen_die),
        ],
        ref_action="walk",
        target_height=72,
        colors=15,
        canvas="128x128",
        canvas_anchor="58,116",
    )


if __name__ == "__main__":
    main()
