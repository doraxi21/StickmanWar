"""v3 Hi-Bit Giant animation generator: idle(6), walk(10), smash(10), stomp(10), die(10).

Colossal titan design (unified 192x192 cell, ~1.75x taller than regular soldiers!):
massive hulking jet-black muscular stickman with iron wrist shackles, ragged leather loincloth,
craggy shoulder scars/rim highlights, wielding an uprooted gnarled pine tree trunk club.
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

W, H = 896, 800
GY = 660.0
CX = 380.0
THIGH, SHIN, TORSO, UA, FA, HR = 104.0, 96.0, 128.0, 64.0, 60.0, 40.0

# Self-contained Giant palette
INK = (14, 17, 22, 255)
INK_B = (34, 40, 48, 255)
RIM = (84, 96, 112, 255)
IRON_D = (56, 64, 74, 255)
IRON_M = (116, 128, 142, 255)
IRON_L = (188, 200, 212, 255)
CLOTH_D = (74, 48, 30, 255)
CLOTH_M = (122, 82, 48, 255)
BARK_D = (68, 42, 22, 255)
BARK_M = (114, 74, 40, 255)
BARK_L = (162, 114, 66, 255)
LEAF_D = (34, 72, 44, 255)
LEAF_M = (62, 118, 70, 255)
SHOCK = (224, 246, 255, 255)


def draw_tree_club(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float, smear: float = 0.0) -> None:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)

    if abs(smear) > 1.0:
        outer, inner = [], []
        for i in range(8):
            a = math.radians(ang_deg - smear * (i / 7))
            outer.append((hand[0] + math.cos(a) * 245, hand[1] + math.sin(a) * 245))
            inner.append((hand[0] + math.cos(a) * 140, hand[1] + math.sin(a) * 140))
        d.polygon(outer + list(reversed(inner)), fill=SHOCK)

    # Massive tapered gnarled tree trunk
    d.polygon([lp(-36, -13), lp(188, -28), lp(234, -18), lp(238, 18), lp(188, 28), lp(-36, 13)], fill=BARK_D)
    d.polygon([lp(-32, -10), lp(186, -22), lp(226, -12), lp(226, 6), lp(186, 12), lp(-32, 4)], fill=BARK_M)
    d.polygon([lp(-24, -10), lp(184, -22), lp(220, -14), lp(184, -8), lp(-24, -4)], fill=BARK_L)
    # Stubby broken branch & dark pine tuft near club head
    d.polygon([lp(134, -22), lp(158, -52), lp(174, -46), lp(154, -20)], fill=BARK_D)
    d.polygon([lp(152, -46), lp(176, -64), lp(192, -42), lp(166, -32)], fill=LEAF_D)
    d.polygon([lp(158, -46), lp(176, -60), lp(186, -44), lp(166, -38)], fill=LEAF_M)
    # Iron binding band near grip
    d.polygon([lp(-4, -15), lp(12, -16), lp(12, 16), lp(-4, 15)], fill=IRON_M)


def draw_shackle(d: ImageDraw.ImageDraw, pt: tuple[float, float]) -> None:
    d.ellipse((pt[0] - 15, pt[1] - 15, pt[0] + 15, pt[1] + 15), fill=IRON_D)
    d.ellipse((pt[0] - 11, pt[1] - 11, pt[0] + 11, pt[1] + 11), fill=IRON_M)
    d.ellipse((pt[0] - 6, pt[1] - 6, pt[0] + 4, pt[1] + 4), fill=IRON_L)


def render_giant(
    *,
    hip: tuple[float, float],
    torso_deg: float,
    nl: tuple[float, float, float],
    fl: tuple[float, float, float],
    na: tuple[float, float],
    fa: tuple[float, float],
    club_deg: float,
    smear: float = 0.0,
    stomp_wave: float = 0.0,
    clamp: bool = True,
) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(torso_deg)
    sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
    hd = (sh[0] + math.sin(tr) * 44.0 + 6.0, sh[1] - math.cos(tr) * 44.0)

    # Far thick leg & far arm
    draw_stick_leg(
        d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, INK_B, None,
        r_thigh=22.0, r_shin=18.0, r_foot=15.0, foot_len=36.0, clamp_ground=clamp,
    )
    fel = pt_from_angle(sh, UA, fa[0])
    fha = pt_from_angle(fel, FA, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 18.0, 15.0, INK_B)
    draw_capsule(d, fel, fha, 15.0, 14.0, INK_B)

    # Massive hulking torso + broad hunched shoulders
    draw_curved_torso(d, hip, sh, torso_deg, INK, RIM, r_base=22.0, r_chest_add=11.0)
    # Ragged leather loincloth over hip
    d.polygon([
        (hip[0] - 28, hip[1] - 12), (hip[0] + 28, hip[1] - 10),
        (hip[0] + 24, hip[1] + 42), (hip[0] + 4, hip[1] + 28),
        (hip[0] - 10, hip[1] + 46), (hip[0] - 26, hip[1] + 34),
    ], fill=CLOTH_D)
    d.polygon([(hip[0] - 26, hip[1] - 12), (hip[0] + 26, hip[1] - 10), (hip[0] + 24, hip[1] + 6), (hip[0] - 24, hip[1] + 6)], fill=CLOTH_M)

    # Thick neck + solid colossal stickman head with fierce brow glow
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 14, hd[1] + math.cos(tr) * 14), 17.0, 15.0, INK)
    d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=INK)
    d.arc((hd[0] - HR + 4, hd[1] - HR + 4, hd[0] + HR - 4, hd[1] + HR - 4), 195, 295, fill=RIM, width=5)

    # Near thick leg
    draw_stick_leg(
        d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, INK, RIM,
        r_thigh=22.0, r_shin=18.0, r_foot=15.0, foot_len=36.0, clamp_ground=clamp,
    )

    # Near arm + giant tree trunk club + iron shackle
    nel = pt_from_angle(sh, UA, na[0])
    nha = pt_from_angle(nel, FA, na[0] + na[1])
    draw_tree_club(d, nha, club_deg, smear=smear)
    draw_capsule(d, sh, nel, 19.0, 16.0, INK)
    draw_capsule(d, nel, nha, 16.0, 15.0, INK)
    draw_shackle(d, nha)

    # Ground shock crest on stomp impact frames
    if stomp_wave > 0.05:
        sw = 70.0 + 120.0 * stomp_wave
        sh_h = 26.0 * (1.0 - stomp_wave * 0.5)
        d.polygon([
            (CX + 20 - sw, GY), (CX + 20 - sw * 0.7, GY - sh_h), (CX + 20 - sw * 0.4, GY - 6),
            (CX + 20 + sw * 0.4, GY - 6), (CX + 20 + sw * 0.7, GY - sh_h), (CX + 20 + sw, GY),
        ], fill=SHOCK)
    return img


def gen_idle(n: int = 6) -> list[Image.Image]:
    return [
        render_giant(
            hip=(CX - 8, GY - 186 + math.sin(2 * math.pi * i / n) * 4),
            torso_deg=14 + math.sin(2 * math.pi * i / n) * 2,
            nl=(18, 22, 0), fl=(-20, 10, 4),
            na=(10, 56), fa=(-12, 26), club_deg=-138 + math.sin(2 * math.pi * i / n) * 3,
        )
        for i in range(n)
    ]


def gen_walk(n: int = 10) -> list[Image.Image]:
    """Heavy lumbering titan march with massive tree slung over shoulder."""
    out = []
    for i in range(n):
        tau = 2 * math.pi * i / n
        c = math.cos(tau)
        bob = -12.0 * math.cos(2 * tau)
        out.append(render_giant(
            hip=(CX - 8 + 5 * math.sin(2 * tau), GY - 186 + bob),
            torso_deg=18 + 3 * math.cos(2 * tau),
            nl=scissor_leg_angles(tau, stride_deg=26.0, knee_lift=34.0),
            fl=scissor_leg_angles(tau + math.pi, stride_deg=26.0, knee_lift=34.0),
            na=(8 - 10 * c, 62), fa=(-6 + 26 * c, 30),
            club_deg=-140 - 8 * c,
        ))
    return out


def gen_smash(n: int = 10) -> list[Image.Image]:
    """Two-handed colossal overhead tree-trunk earth slam!"""
    keys = [
        ( -8,  0, 14, (18, 22, 0), (-20, 10, 4), ( 10, 56), (-12, 26), -138,  0, 0.0),
        (-16,  6,  4, (14, 24, 0), (-24, 14, 6), ( 94, 48), ( 82, 52), -148,  0, 0.0),
        (-22,  8, -6, (10, 22, 0), (-28, 16, 8), (146, 32), (138, 36), -162,  0, 0.0),
        (-22,  6, -8, (10, 20, 0), (-28, 16, 8), (156, 26), (148, 30), -168,  0, 0.0),
        ( -4,  2, 16, (28, 26, 0), (-22, 12, 6), (112, 14), (104, 18),  -82, 56, 0.0),
        ( 18, 14, 38, (42, 44, 0), (-32, 18, 8), ( 54,  8), ( 48, 12),    8, 82, 0.35),  # MASSIVE SLAM!
        ( 22, 18, 42, (44, 48, 0), (-34, 20, 8), ( 36, 10), ( 32, 14),   26,  0, 0.85),  # EARTH SHOCK!
        ( 14, 12, 32, (34, 38, 0), (-28, 16, 6), ( 32, 20), ( 26, 22),   16,  0, 0.0),
        (  2,  4, 22, (24, 28, 0), (-24, 12, 5), ( 22, 38), (  6, 24),  -48,  0, 0.0),
        ( -8,  0, 14, (18, 22, 0), (-20, 10, 4), ( 10, 56), (-12, 26), -138,  0, 0.0),
    ]
    return [
        render_giant(
            hip=(CX + hx, GY - 186 + hy), torso_deg=tor, nl=nl, fl=fl,
            na=na, fa=fa, club_deg=cd, smear=sm, stomp_wave=sw,
        )
        for hx, hy, tor, nl, fl, na, fa, cd, sm, sw in keys[:n]
    ]


def gen_stomp(n: int = 10) -> list[Image.Image]:
    """Lift giant front leg high -> crush down into seismic ground shockwave!"""
    keys = [
        ( -8,  0, 14, (18, 22,  0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0.0, True),
        (-12, -4,  8, (42, 68,  8), (-18, 12, 4), (18, 52), (-22, 34), -134, 0.0, False),
        (-14, -8,  4, (68, 88, 14), (-16, 12, 4), (24, 48), (-28, 38), -130, 0.0, False),
        (-14,-10,  2, (74, 92, 16), (-16, 12, 4), (26, 46), (-30, 40), -128, 0.0, False),  # PEAK FOOT RAISE
        ( -4,  2, 16, (44, 42,  6), (-20, 16, 4), (16, 54), (-18, 30), -136, 0.0, False),
        (  6, 14, 24, (32, 34,  0), (-26, 22, 6), ( 6, 58), ( -6, 26), -142, 0.45, True),  # STOMP CRUSH!
        (  8, 16, 26, (34, 38,  0), (-28, 24, 6), ( 4, 58), ( -4, 26), -144, 0.90, True),  # SHOCKWAVE!
        (  2,  8, 20, (26, 30,  0), (-24, 18, 5), ( 8, 56), ( -8, 26), -140, 0.0, True),
        ( -4,  4, 16, (22, 26,  0), (-22, 14, 4), (10, 56), (-10, 26), -138, 0.0, True),
        ( -8,  0, 14, (18, 22,  0), (-20, 10, 4), (10, 56), (-12, 26), -138, 0.0, True),
    ]
    return [
        render_giant(
            hip=(CX + hx, GY - 186 + hy), torso_deg=tor, nl=nl, fl=fl,
            na=na, fa=fa, club_deg=cd, stomp_wave=sw, clamp=cl,
        )
        for hx, hy, tor, nl, fl, na, fa, cd, sw, cl in keys[:n]
    ]


def gen_die(n: int = 10) -> list[Image.Image]:
    keys = [
        (  0,   0,  10, (18, 22,  0), (-18, 12,  4), (14, 52), (-10, 28), -136),
        ( -4,  10,  -8, (24, 20,  0), (-10, 12,  4), (32, 38), ( 12, 28), -122),
        ( -8,  26, -24, (32, 20, -4), (  8, 14,  0), (48, 26), ( 30, 22), -104),
        (-10,  48, -40, (42, 20, -8), ( 22, 16, -4), (60, 18), ( 46, 16),  -84),
        (-10,  72, -56, (54, 18,-12), ( 38, 16, -8), (68, 14), ( 58, 12),  -62),
        (-10,  96, -68, (64, 16,-16), ( 52, 16,-12), (74, 10), ( 68, 10),  -40),
        ( -8, 118, -78, (74, 14,-20), ( 64, 14,-16), (80,  8), ( 76,  8),  -18),
        ( -6, 132, -84, (82, 10,-22), ( 74, 10,-18), (84,  6), ( 82,  6),   -4),
        ( -6, 138, -87, (86,  8,-22), ( 80,  8,-18), (86,  4), ( 84,  4),    4),
        ( -6, 138, -87, (86,  8,-22), ( 80,  8,-18), (86,  4), ( 84,  4),    6),
    ]
    return [
        render_giant(
            hip=(CX + hx, GY - 186 + hy), torso_deg=tor, nl=nl, fl=fl,
            na=na, fa=fa, club_deg=cd, clamp=True,
        )
        for hx, hy, tor, nl, fl, na, fa, cd in keys[:n]
    ]


def main() -> None:
    build_unit_hibit_set(
        unit="giant",
        actions=[
            ("idle",  6,  8,  "cycle",   gen_idle),
            ("walk",  10, 10, "cycle",   gen_walk),
            ("smash", 10, 14, "oneshot", gen_smash),
            ("stomp", 10, 14, "oneshot", gen_stomp),
            ("die",   10, 11, "oneshot", gen_die),
        ],
        ref_action="walk",
        target_height=136,
        colors=15,
        canvas="288x240",
        canvas_anchor="114,214",
        role="boss",
    )


if __name__ == "__main__":
    main()
