"""v3 Hi-Bit Sparta ("Spearton") animation generator — ALL 10 actions + spear item:
  idle(6), run(8), block(8), jab(6), throw(8), draw_sword(8),
  slash_down(8), slash_jab(6), draw_spear(8), die(8).

Independent Spearton design: iconic bronze-and-gold crested Spartan hoplite helm with tall
crimson horsehair plume, billowing royal-crimson battle cape, massive round bronze-rimmed
hoplite shield, long steel-tipped Spartan spear, secondary gladius short sword, and bronze greaves.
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
THIGH, SHIN, TORSO, UA, FA, HR = 62.0, 58.0, 78.0, 37.0, 35.0, 26.5

# Self-contained Sparta palette
INK = (14, 18, 24, 255)
INK_B = (34, 40, 52, 255)
RIM = (96, 108, 126, 255)
BRONZE_D = (120, 74, 20, 255)
BRONZE_M = (206, 146, 44, 255)
BRONZE_L = (250, 214, 114, 255)
CAPE_D = (112, 18, 26, 255)
CAPE_M = (196, 32, 42, 255)
CAPE_L = (232, 74, 68, 255)
SHIELD_IN = (38, 44, 56, 255)
WOOD = (122, 76, 36, 255)
STEEL_M = (164, 178, 196, 255)
STEEL_L = (238, 246, 255, 255)


def draw_cape(d: ImageDraw.ImageDraw, sh: tuple[float, float], hip: tuple[float, float], phase: float, wind: float) -> None:
    tau = 2 * math.pi * phase
    segs = 9
    length = 46.0 + 56.0 * wind
    top_p, bot_p = [], []
    for i in range(segs + 1):
        u = i / segs
        x = sh[0] - 12.0 - u * length
        wave = math.sin(tau * 2 - u * 4.0) * (4.0 + 10.0 * u * wind)
        yc = sh[1] + 18.0 + (72.0 * (1.0 - wind * 0.65)) * u + wave
        hh = 14.0 + 14.0 * u
        top_p.append((x, min(GY - 8.0, yc - hh)))
        bot_p.append((x, min(GY - 2.0, yc + hh)))
    d.polygon(top_p + list(reversed(bot_p)), fill=CAPE_D)
    mid_p = [((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5) for a, b in zip(top_p, bot_p)]
    d.polygon(top_p + list(reversed(mid_p)), fill=CAPE_M)


def draw_spartan_helm(d: ImageDraw.ImageDraw, head: tuple[float, float], tilt: float) -> None:
    hx, hy = head
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hx + lx * ca - ly * sa, hy + lx * sa + ly * ca)
    # Tall sweeping crimson Spartan horsehair plume
    d.polygon([lp(-34, -18), lp(-24, -46), lp(4, -56), lp(26, -44), lp(32, -26), lp(14, -22), lp(-18, -16)], fill=CAPE_D)
    d.polygon([lp(-28, -22), lp(-18, -44), lp(6, -52), lp(24, -40), lp(18, -26), lp(-14, -20)], fill=CAPE_M)
    d.polygon([lp(-14, -42), lp(8, -50), lp(20, -40), lp(4, -36)], fill=CAPE_L)
    # Bronze Corinthian helmet shell
    d.polygon([lp(-28, 6), lp(-26, -18), lp(-10, -29), lp(16, -28), lp(29, -12), lp(27, 14), lp(12, 22), lp(-14, 16)], fill=BRONZE_M)
    d.polygon([lp(-14, -26), lp(14, -26), lp(26, -12), lp(10, -10), lp(-10, -14)], fill=BRONZE_L)
    # Dark T-visor eye slit
    d.polygon([lp(6, -6), lp(26, -6), lp(24, 14), lp(14, 14), lp(14, 2), lp(6, 2)], fill=INK)


def draw_shield(d: ImageDraw.ImageDraw, hand: tuple[float, float], tilt_deg: float, raise_x: float = 0.0, fallen: float = 0.0) -> None:
    """Heavy round Spartan hoplite shield seen in 2D side-3/4 profile."""
    rx = 18.0 + 20.0 * fallen
    ry = 48.0 - 30.0 * fallen
    sx = hand[0] + 10.0 + raise_x
    sy = min(GY - ry - 1.0, hand[1])
    # Outer bronze rim
    d.ellipse((sx - rx, sy - ry, sx + rx, sy + ry), fill=BRONZE_D)
    d.ellipse((sx - rx + 3, sy - ry + 3, sx + rx - 2, sy + ry - 3), fill=BRONZE_M)
    # Inner dark iron boss face + bright bronze highlight
    d.ellipse((sx - rx + 7, sy - ry + 9, sx + rx - 6, sy + ry - 9), fill=SHIELD_IN)
    d.ellipse((sx - rx + 11, sy - min(10.0, ry * 0.4), sx + rx - 8, sy + min(10.0, ry * 0.4)), fill=BRONZE_L)


def draw_spear(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float) -> None:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)
    # Long timber shaft
    d.polygon([lp(-96, -4.2), lp(108, -4.2), lp(108, 4.2), lp(-96, 4.2)], fill=WOOD)
    d.polygon([lp(-96, -4.2), lp(108, -4.2), lp(108, -1.0), lp(-96, -1.0)], fill=BRONZE_M)
    # Leaf-shaped steel spearhead
    d.polygon([lp(102, -10), lp(148, 0), lp(102, 10), lp(96, 0)], fill=STEEL_M)
    d.polygon([lp(102, -10), lp(148, 0), lp(100, 0)], fill=STEEL_L)
    # Bronze butt cap
    d.polygon([lp(-106, 0), lp(-94, -6), lp(-94, 6)], fill=BRONZE_M)


def draw_gladius(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float, smear: float = 0.0) -> None:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca
    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)
    if abs(smear) > 1.0:
        outer, inner = [], []
        for i in range(7):
            a = math.radians(ang_deg - smear * (i / 6))
            outer.append((hand[0] + math.cos(a) * 108, hand[1] + math.sin(a) * 108))
            inner.append((hand[0] + math.cos(a) * 56, hand[1] + math.sin(a) * 56))
        d.polygon(outer + list(reversed(inner)), fill=STEEL_L)
    d.polygon([lp(5, 0), lp(104, 0), lp(82, 8), lp(5, 9)], fill=STEEL_M)
    d.polygon([lp(5, -9), lp(82, -8), lp(104, 0), lp(5, 0)], fill=STEEL_L)
    d.polygon([lp(-20, -4.5), lp(4, -4.5), lp(4, 4.5), lp(-20, 4.5)], fill=CAPE_D)
    d.polygon([lp(1, -15), lp(8, -12), lp(8, 12), lp(1, 15)], fill=BRONZE_M)


def render_sparta(
    *,
    hip: tuple[float, float],
    torso_deg: float,
    head_tilt: float,
    nl: tuple[float, float, float],
    fl: tuple[float, float, float],
    weapon_arm: tuple[float, float],
    shield_arm: tuple[float, float],
    weapon: str,  # 'spear', 'sword', 'none'
    weapon_deg: float,
    phase: float,
    wind: float = 0.55,
    shield_push: float = 0.0,
    smear: float = 0.0,
    clamp: bool = True,
    shield_fallen: float = 0.0,
) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(torso_deg)
    sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
    hd = (sh[0] + math.sin(tr) * 28.0, sh[1] - math.cos(tr) * 28.0)

    draw_cape(d, sh, hip, phase, wind)
    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, INK_B, None, clamp_ground=clamp, greave=(BRONZE_D, BRONZE_M))

    # Weapon arm (far-side or spear shoulder)
    wel = pt_from_angle(sh, UA, weapon_arm[0])
    wha = pt_from_angle(wel, FA, weapon_arm[0] + weapon_arm[1])
    if weapon == "spear":
        draw_spear(d, wha, weapon_deg)
    elif weapon == "sword":
        draw_gladius(d, wha, weapon_deg, smear=smear)
    draw_capsule(d, sh, wel, 8.6, 7.2, INK_B)
    draw_capsule(d, wel, wha, 7.2, 6.6, INK_B)

    draw_curved_torso(d, hip, sh, torso_deg, INK, RIM, r_base=11.0, r_chest_add=4.2)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.6, 7.6, INK)
    d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=INK)
    draw_spartan_helm(d, hd, head_tilt)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, INK, RIM, clamp_ground=clamp, greave=(BRONZE_M, BRONZE_L))

    # Near arm + giant Spartan hoplite shield
    sel = pt_from_angle(sh, UA, shield_arm[0])
    sha = pt_from_angle(sel, FA, shield_arm[0] + shield_arm[1])
    draw_capsule(d, sh, sel, 8.8, 7.6, INK)
    draw_capsule(d, sel, sha, 7.6, 7.0, INK)
    draw_shield(d, sha, 0.0, raise_x=shield_push, fallen=shield_fallen)
    return img


def gen_idle(n: int = 6) -> list[Image.Image]:
    return [
        render_sparta(
            hip=(CX - 4, GY - 114 + math.sin(2 * math.pi * i / n) * 2.2),
            torso_deg=8 + math.sin(2 * math.pi * i / n), head_tilt=3,
            nl=(20, 20, 0), fl=(-22, 8, 4),
            weapon_arm=(18, 48), shield_arm=(24, 34),
            weapon="spear", weapon_deg=-12 + math.sin(2 * math.pi * i / n) * 2,
            phase=i / n, wind=0.35,
        )
        for i in range(n)
    ]


def gen_run(n: int = 8) -> list[Image.Image]:
    out = []
    for i in range(n):
        p = i / n
        tau = 2 * math.pi * p
        c = math.cos(tau)
        out.append(render_sparta(
            hip=(CX - 4 + 3 * math.sin(2 * tau), GY - 114 - 10 * math.cos(2 * tau)),
            torso_deg=18 + 2 * math.cos(2 * tau), head_tilt=7,
            nl=scissor_leg_angles(tau, stride_deg=34.0, knee_lift=52.0),
            fl=scissor_leg_angles(tau + math.pi, stride_deg=34.0, knee_lift=52.0),
            weapon_arm=(8 - 18 * c, 52), shield_arm=(28 + 12 * c, 38),
            weapon="spear", weapon_deg=-6 - 8 * c, phase=p, wind=1.0,
        ))
    return out


def gen_block(n: int = 8) -> list[Image.Image]:
    """Hoplite phalanx crouch lock behind raised shield."""
    out = []
    for i in range(n):
        t = min(1.0, i / 2.0) if i < 6 else max(0.0, (7 - i) / 2.0)
        out.append(render_sparta(
            hip=(CX - 8, GY - 114 + 14 * t), torso_deg=10 + 12 * t, head_tilt=8 * t,
            nl=(24 + 10 * t, 24 + 22 * t, 0), fl=(-26 - 8 * t, 10 + 18 * t, 6),
            weapon_arm=(22 - 12 * t, 44 + 14 * t), shield_arm=(32 + 22 * t, 40 + 22 * t),
            weapon="spear", weapon_deg=-18 - 14 * t, phase=i / n, wind=0.4, shield_push=12.0 * t,
        ))
    return out


def gen_jab(n: int = 6) -> list[Image.Image]:
    """Quick lethal Spartan spear thrust past shield."""
    keys = [
        ( -4,  0,  8, ( 18, 48), (26, 34), -10,  0),
        (-10,  2,  4, (-22, 74), (24, 38),  -6,  0),  # pull back
        (  8,  2, 18, ( 76,  8), (22, 34),   0,  4),  # THRUST!
        ( 12,  3, 20, ( 88,  2), (20, 34),   2,  4),  # max extension
        (  4,  1, 14, ( 48, 28), (24, 34),  -4,  2),  # retract
        ( -4,  0,  8, ( 18, 48), (26, 34), -10,  0),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 114 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=(26, 26, 0), fl=(-26, 12, 6), weapon_arm=wa, shield_arm=sa,
            weapon="spear", weapon_deg=wd, phase=i / n, wind=0.6, shield_push=sp,
        )
        for i, (hx, hy, tor, wa, sa, wd, sp) in enumerate(keys[:n])
    ]


def gen_throw(n: int = 8) -> list[Image.Image]:
    """Overhead war-spear throw (spear leaves hand on frame 4!)."""
    keys = [
        ( -4,  0,  8, ( 18, 48), (24, 34), "spear",  -12),
        (-10,  2, -4, (112, 48), (34, 34), "spear",  -28),
        (-14,  4,-12, (148, 36), (44, 28), "spear",  -18),  # cocked back
        ( -4,  2,  8, (116, 16), (36, 32), "spear",   -6),  # whip forward
        ( 12,  4, 24, ( 76,  4), (18, 34), "none",     0),  # RELEASED!
        ( 14,  5, 26, ( 56,  8), (16, 34), "none",     0),  # follow-through
        (  6,  2, 16, ( 32, 24), (20, 34), "none",     0),
        ( -2,  0, 10, ( 20, 34), (24, 34), "none",     0),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 114 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=(28, 28, 0), fl=(-28, 12, 8), weapon_arm=wa, shield_arm=sa,
            weapon=wp, weapon_deg=wd, phase=i / n, wind=0.85,
        )
        for i, (hx, hy, tor, wa, sa, wp, wd) in enumerate(keys[:n])
    ]


def gen_draw_sword(n: int = 8) -> list[Image.Image]:
    out = []
    for i in range(n):
        wp = "none" if i < 3 else "sword"
        wa = (-22 + i * 7, 56 - i * 3) if i < 4 else (24, 32)
        wd = -45 + (i - 3) * 6 if wp == "sword" else 0
        out.append(render_sparta(
            hip=(CX - 4, GY - 114), torso_deg=9, head_tilt=4,
            nl=(20, 20, 0), fl=(-22, 8, 4), weapon_arm=wa, shield_arm=(26, 36),
            weapon=wp, weapon_deg=wd, phase=i / n, wind=0.4,
        ))
    return out


def gen_draw_spear(n: int = 8) -> list[Image.Image]:
    out = []
    for i in range(n):
        wp = "none" if i < 3 else "spear"
        wa = (-30 + i * 8, 60 - i * 2) if i < 4 else (18, 48)
        wd = -50 + (i - 3) * 10 if wp == "spear" else 0
        out.append(render_sparta(
            hip=(CX - 4, GY - 114), torso_deg=9, head_tilt=4,
            nl=(20, 20, 0), fl=(-22, 8, 4), weapon_arm=wa, shield_arm=(26, 36),
            weapon=wp, weapon_deg=wd, phase=i / n, wind=0.4,
        ))
    return out


def gen_slash_down(n: int = 8) -> list[Image.Image]:
    keys = [
        ( -4, 0,  8, ( 24, 32), (26, 36),  -34,  0),
        ( -8, 2,  0, (124, 34), (24, 38), -120,  0),
        ( -6, 1, 10, (108, 12), (24, 36),  -64, 42),
        ( 12, 4, 24, ( 62,  6), (18, 34),   12, 68),
        ( 16, 5, 26, ( 38, 10), (16, 34),   34, 30),
        ( 10, 3, 20, ( 30, 18), (20, 34),   18,  0),
        (  2, 1, 12, ( 26, 26), (24, 36),  -12,  0),
        ( -4, 0,  8, ( 24, 32), (26, 36),  -34,  0),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 114 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=(28, 28, 0), fl=(-26, 12, 6), weapon_arm=wa, shield_arm=sa,
            weapon="sword", weapon_deg=wd, phase=i / n, wind=0.75, smear=sm,
        )
        for i, (hx, hy, tor, wa, sa, wd, sm) in enumerate(keys[:n])
    ]


def gen_slash_jab(n: int = 6) -> list[Image.Image]:
    keys = [
        ( -4, 0,  8, ( 24, 32), (26, 36), -28,  0),
        ( -8, 2,  6, ( -8, 62), (34, 42), -10,  8),  # shield check
        ( 12, 3, 20, ( 84,  4), (42, 32),   2, 12),  # gladius stab + shield bash!
        ( 14, 3, 22, ( 88,  2), (38, 34),   6, 10),
        (  4, 1, 14, ( 48, 22), (30, 36), -12,  4),
        ( -4, 0,  8, ( 24, 32), (26, 36), -28,  0),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 114 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=(26, 26, 0), fl=(-26, 12, 6), weapon_arm=wa, shield_arm=sa,
            weapon="sword", weapon_deg=wd, phase=i / n, wind=0.65, shield_push=sp,
        )
        for i, (hx, hy, tor, wa, sa, wd, sp) in enumerate(keys[:n])
    ]


def gen_die(n: int = 8) -> list[Image.Image]:
    keys = [
        (  0,  0,   4, (16, 18,  0), (-16, 10,  4), (20, 44), (26, 34), -12),
        ( -2,  6, -16, (22, 18,  0), ( -8, 12,  4), (42, 26), (34, 28), -28),
        ( -4, 18, -34, (32, 20, -4), ( 10, 14,  0), (58, 14), (46, 20), -40),
        ( -4, 36, -50, (44, 22, -8), ( 26, 16, -4), (66, 10), (56, 14), -32),
        ( -2, 56, -66, (58, 20,-12), ( 44, 18, -8), (72,  8), (66, 10), -16),
        (  0, 74, -78, (70, 16,-16), ( 60, 16,-12), (76,  8), (74,  8),   0),
        (  2, 84, -85, (80, 12,-20), ( 74, 12,-16), (82,  6), (80,  6),   8),
        (  2, 86, -87, (84, 10,-20), ( 78, 10,-16), (84,  4), (82,  4),  12),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 114 + hy), torso_deg=tor, head_tilt=tor * 0.85,
            nl=nl, fl=fl, weapon_arm=wa, shield_arm=sa, weapon="sword", weapon_deg=wd,
            phase=i / n, wind=0.15, clamp=True, shield_fallen=max(0.0, (i - 2) / 5.0),
        )
        for i, (hx, hy, tor, nl, fl, wa, sa, wd) in enumerate(keys[:n])
    ]


def make_spear_sprite() -> Image.Image:
    im = Image.new("RGBA", (64, 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, 48, 8), fill=WOOD)
    d.rectangle((6, 6, 48, 7), fill=BRONZE_M)
    d.polygon([(62, 7), (46, 3), (46, 11)], fill=STEEL_L)
    d.polygon([(2, 7), (8, 4), (8, 10)], fill=BRONZE_M)
    return im


def main() -> None:
    build_unit_hibit_set(
        unit="sparta",
        actions=[
            ("idle",       6, 10, "cycle",   gen_idle),
            ("run",        8, 14, "cycle",   gen_run),
            ("block",      8, 12, "oneshot", gen_block),
            ("jab",        6, 16, "oneshot", gen_jab),
            ("throw",      8, 16, "oneshot", gen_throw),
            ("draw_sword", 8, 14, "oneshot", gen_draw_sword),
            ("slash_down", 8, 18, "oneshot", gen_slash_down),
            ("slash_jab",  6, 16, "oneshot", gen_slash_jab),
            ("draw_spear", 8, 14, "oneshot", gen_draw_spear),
            ("die",        8, 12, "oneshot", gen_die),
        ],
        ref_action="run",
        target_height=80,
        colors=16,
        canvas="128x128",
        canvas_anchor="58,116",
        extra_items={"spear": make_spear_sprite()},
    )


if __name__ == "__main__":
    main()
