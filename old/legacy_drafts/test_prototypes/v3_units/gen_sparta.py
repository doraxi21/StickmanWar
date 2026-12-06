"""v3 Hi-Bit Sparta ("Spearton") — Ground-up majestic heroic rebuild (10 actions + spear item):
  idle(6), run(8), block(8), jab(6), throw(8), draw_sword(8),
  slash_down(8), slash_jab(6), draw_spear(8), die(8).

Visual design anchored to iconic Stick War Spearton reference:
- Tall, sculpted burnished-steel Corinthian war helm with fierce downward cheek-guards,
  bold nasal bridge, glowing white warrior eye slit, and a massive sweeping jagged crimson
  horsehair plume curving boldly from brow down the back of the skull.
- Massive oval Spartan Aspis war shield with vivid crimson outer rim, dark brushed-iron face,
  and embossed silver-steel Spartan Lambda (Λ) chevron crest.
- Sleek dark-iron hoplite spear carried cleanly OVERHAND above the shield rim (or upright at
  heroic guard in idle) — never awkwardly piercing through the shield face!
- Full-length sweeping crimson battle cape with deep S-wave folds and jagged 3-point heroic hem.
"""

from __future__ import annotations

import math
from PIL import Image, ImageDraw

from rig_math import (
    build_unit_hibit_set,
    draw_capsule,
    draw_curved_torso,
    draw_heroic_cape,
    draw_stick_leg,
    pt_from_angle,
    scissor_leg_angles,
)

W, H = 640, 640
GY = 520.0
CX = 280.0
# Commanding athletic Spartan proportions (slightly taller & broader than Sword)
THIGH, SHIN, TORSO, UA, FA, HR = 64.0, 60.0, 80.0, 39.0, 37.0, 27.5

# Self-contained Heroic Spearton palette (burnished iron/steel + royal crimson + crisp highlights)
INK = (14, 17, 24, 255)
INK_B = (34, 40, 52, 255)
RIM = (98, 112, 134, 255)

STEEL_D = (56, 64, 78, 255)
STEEL_M = (118, 130, 150, 255)
STEEL_L = (196, 210, 228, 255)
STEEL_HI = (244, 250, 255, 255)

CAPE_D = (108, 14, 22, 255)
CAPE_M = (194, 28, 38, 255)
CAPE_L = (240, 74, 66, 255)

SHIELD_IN = (38, 44, 56, 255)
SHAFT_D = (36, 40, 48, 255)
SHAFT_L = (86, 94, 108, 255)
EYE_W = (248, 252, 255, 255)


def draw_spartan_helm(d: ImageDraw.ImageDraw, head: tuple[float, float], tilt: float) -> None:
    """Fierce sculpted burnished-steel Corinthian battle helm with towering jagged crimson plume."""
    hx, hy = head
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hx + lx * ca - ly * sa, hy + lx * sa + ly * ca)

    # 1. MASSIVE sweeping crimson horsehair plume/crest (tall arc from brow down nape)
    d.polygon([
        lp(-44, 8), lp(-46, -16), lp(-34, -44), lp(-10, -64), lp(18, -62),
        lp(36, -42), lp(40, -24), lp(24, -22), lp(14, -34), lp(-14, -34),
        lp(-26, -14), lp(-30, 12),
    ], fill=CAPE_D)
    d.polygon([
        lp(-40, 2), lp(-40, -18), lp(-28, -42), lp(-8, -58), lp(16, -56),
        lp(32, -38), lp(26, -26), lp(10, -34), lp(-14, -30), lp(-26, -10),
    ], fill=CAPE_M)
    # Jagged hair-tuft highlight crest along top arc
    d.polygon([
        lp(-26, -38), lp(-16, -54), lp(-4, -58), lp(12, -55), lp(26, -44),
        lp(20, -38), lp(8, -45), lp(-10, -45), lp(-20, -32),
    ], fill=CAPE_L)
    # Crest mount ridge
    d.polygon([lp(-24, -26), lp(22, -26), lp(24, -19), lp(-24, -19)], fill=STEEL_D)

    # 2. Burnished steel Corinthian dome + brow ridge
    d.polygon([
        lp(-29, 8), lp(-28, -16), lp(-12, -30), lp(14, -29),
        lp(30, -14), lp(28, 16), lp(16, 26), lp(6, 16), lp(-6, 22), lp(-22, 16),
    ], fill=STEEL_D)
    d.polygon([
        lp(-25, 4), lp(-24, -15), lp(-10, -27), lp(14, -26),
        lp(26, -13), lp(24, 14), lp(16, 22), lp(8, 10), lp(-6, 16), lp(-18, 12),
    ], fill=STEEL_M)
    # Gleaming top-front helmet highlight plane
    d.polygon([
        lp(-12, -26), lp(14, -25), lp(25, -13), lp(14, -10), lp(-8, -14),
    ], fill=STEEL_L)
    d.polygon([
        lp(-2, -24), lp(12, -23), lp(19, -15), lp(8, -15),
    ], fill=STEEL_HI)

    # 3. Dark inner visor shadow + fierce angular nasal guard & cheek guard
    d.polygon([lp(2, -10), lp(27, -10), lp(25, 14), lp(14, 16), lp(4, 6)], fill=INK)
    # Sharp steel cheek guard sweeping forward-down
    d.polygon([lp(-6, -2), lp(12, -2), lp(18, 22), lp(6, 26), lp(-8, 14)], fill=STEEL_M)
    d.polygon([lp(-2, -1), lp(9, -1), lp(14, 18), lp(8, 21)], fill=STEEL_L)
    # Nasal bar highlight
    d.polygon([lp(22, -10), lp(29, -8), lp(28, 10), lp(23, 8)], fill=STEEL_L)
    # Fierce narrowed glowing white warrior eye!
    d.polygon([lp(10, -5), lp(22, -7), lp(21, -1), lp(12, 0)], fill=EYE_W)


def draw_pauldron(d: ImageDraw.ImageDraw, sh: tuple[float, float], tilt: float) -> None:
    sx, sy = sh
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (sx + lx * ca - ly * sa, sy + lx * sa + ly * ca)

    d.polygon([lp(-20, -4), lp(-4, -18), lp(18, -8), lp(12, 11), lp(-12, 9)], fill=STEEL_D)
    d.polygon([lp(-16, -4), lp(-3, -15), lp(14, -7), lp(7, 4), lp(-9, 3)], fill=STEEL_M)
    d.polygon([lp(-9, -10), lp(-2, -15), lp(10, -7), lp(0, -5)], fill=STEEL_L)
    # Crimson trim lip along pauldron lower edge
    d.polygon([lp(-12, 5), lp(11, 7), lp(12, 11), lp(-12, 9)], fill=CAPE_M)


def draw_aspis_shield(
    d: ImageDraw.ImageDraw,
    center: tuple[float, float],
    *,
    tilt_deg: float = 0.0,
    rx: float = 21.0,
    ry: float = 58.0,
    fallen: float = 0.0,
) -> None:
    """Massive iconic Spartan Aspis shield: vivid crimson rim, dark iron face, steel Lambda (Λ)."""
    eff_rx = rx + 26.0 * fallen
    eff_ry = max(14.0, ry * (1.0 - 0.72 * fallen))
    cx = center[0]
    cy = min(GY - eff_ry - 2.0, center[1])

    rad = math.radians(tilt_deg * (1.0 - fallen))
    ca, sa = math.cos(rad), math.sin(rad)

    def epoly(a: float, b: float, steps: int = 24) -> list[tuple[float, float]]:
        pts = []
        for i in range(steps):
            t = 2.0 * math.pi * i / steps
            lx, ly = math.cos(t) * a, math.sin(t) * b
            pts.append((cx + lx * ca - ly * sa, min(GY - 2.0, cy + lx * sa + ly * ca)))
        return pts

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (cx + lx * ca - ly * sa, min(GY - 2.0, cy + lx * sa + ly * ca))

    # Outer crimson war rim (matches Stick War Spearton reference!)
    d.polygon(epoly(eff_rx, eff_ry), fill=CAPE_D)
    d.polygon(epoly(eff_rx - 2.2, eff_ry - 2.2), fill=CAPE_M)
    # Bright crimson specular on upper-front rim
    d.polygon([lp(0, -eff_ry + 1), lp(eff_rx * 0.85, -eff_ry * 0.55), lp(eff_rx - 1, 0), lp(eff_rx * 0.65, -eff_ry * 0.1)], fill=CAPE_L)
    # Gleaming inner steel bevel ring
    d.polygon(epoly(eff_rx * 0.78, eff_ry * 0.84), fill=STEEL_M)
    # Dark brushed-iron recessed shield face
    d.polygon(epoly(eff_rx * 0.68, eff_ry * 0.76), fill=SHIELD_IN)
    # Subtle metallic inner sheen
    d.polygon(epoly(eff_rx * 0.52, eff_ry * 0.62), fill=STEEL_D)
    d.polygon(epoly(eff_rx * 0.44, eff_ry * 0.54), fill=SHIELD_IN)

    # Iconic embossed Spartan Lambda (Λ) chevron crest!
    if fallen < 0.65:
        lw = eff_rx * 0.50
        lh = eff_ry * 0.50
        d.polygon([
            lp(0, -lh), lp(lw, lh * 0.72), lp(lw * 0.52, lh * 0.72),
            lp(0, -lh * 0.36), lp(-lw * 0.52, lh * 0.72), lp(-lw, lh * 0.72),
        ], fill=STEEL_L)
        d.polygon([
            lp(0, -lh), lp(lw * 0.42, 0), lp(0, -lh * 0.36),
        ], fill=STEEL_HI)


def draw_spear(
    d: ImageDraw.ImageDraw,
    hand: tuple[float, float],
    ang_deg: float,
    *,
    grip_shift: float = 0.0,
    thrust_smear: float = 0.0,
) -> None:
    """Long sleek dark-iron Spartan hoplite pike with razor diamond steel head & crimson wrap."""
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca

    def lp(lx: float, ly: float) -> tuple[float, float]:
        lx2 = lx + grip_shift
        return (hand[0] + lx2 * ca + ly * nx, min(GY - 2.0, hand[1] + lx2 * sa + ly * ny))

    # Optional crisp thrust-streak highlight on jab impact
    if thrust_smear > 0.1:
        d.polygon([
            lp(148 + 38 * thrust_smear, 0),
            lp(84, -12 * thrust_smear),
            lp(96, 0),
            lp(84, 12 * thrust_smear),
        ], fill=STEEL_HI)

    # Long sleek charcoal-iron spear shaft
    d.polygon([lp(-106, -4.4), lp(116, -4.4), lp(116, 4.4), lp(-106, 4.4)], fill=SHAFT_D)
    d.polygon([lp(-106, -4.4), lp(116, -4.4), lp(116, -1.0), lp(-106, -1.0)], fill=SHAFT_L)
    # Crimson leather grip & socket collar wrap
    d.polygon([lp(-16, -5.6), lp(14, -5.6), lp(14, 5.6), lp(-16, 5.6)], fill=CAPE_M)
    d.polygon([lp(92, -6.4), lp(108, -6.4), lp(108, 6.4), lp(92, 6.4)], fill=CAPE_M)
    # Razor elongated diamond steel leaf-blade
    d.polygon([lp(106, -11.5), lp(162, 0), lp(106, 11.5), lp(98, 0)], fill=STEEL_M)
    d.polygon([lp(106, -11.5), lp(162, 0), lp(102, 0)], fill=STEEL_HI)
    d.polygon([lp(108, -2.0), lp(146, 0), lp(108, 2.0)], fill=STEEL_D)
    # Steel counterweight butt-spike (sauroter)
    d.polygon([lp(-122, 0), lp(-104, -6.5), lp(-104, 6.5)], fill=STEEL_L)


def draw_xiphos(
    d: ImageDraw.ImageDraw,
    hand: tuple[float, float],
    ang_deg: float,
    smear: float = 0.0,
) -> None:
    """Broad leaf-bladed Spartan Xiphos / Gladius short sword with crisp Hi-Bit slash arc."""
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa, ca

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, min(GY - 2.0, hand[1] + lx * sa + ly * ny))

    if abs(smear) > 1.0:
        outer, inner = [], []
        for i in range(8):
            a = math.radians(ang_deg - smear * (i / 7.0))
            outer.append((hand[0] + math.cos(a) * 124, min(GY - 2.0, hand[1] + math.sin(a) * 124)))
            inner.append((hand[0] + math.cos(a) * 62, min(GY - 2.0, hand[1] + math.sin(a) * 62)))
        d.polygon(outer + list(reversed(inner)), fill=STEEL_L)
        d.polygon(outer[:4] + list(reversed(inner[:4])), fill=STEEL_HI)

    # Leaf-shaped broad xiphos blade
    d.polygon([lp(8, 0), lp(116, 0), lp(88, 10.5), lp(42, 7.5), lp(8, 9.5)], fill=STEEL_M)
    d.polygon([lp(8, -9.5), lp(42, -7.5), lp(88, -10.5), lp(116, 0), lp(8, 0)], fill=STEEL_HI)
    d.polygon([lp(12, -2.0), lp(86, -1.5), lp(86, 1.5), lp(12, 2.0)], fill=STEEL_D)
    # Grip, pommel & iron crossguard
    d.polygon([lp(-24, -4.8), lp(6, -4.8), lp(6, 4.8), lp(-24, 4.8)], fill=CAPE_D)
    d.polygon([lp(-32, 0), lp(-24, -7.5), lp(-18, -5.0), lp(-18, 5.0), lp(-24, 7.5)], fill=STEEL_L)
    d.polygon([lp(2, -18), lp(10, -14), lp(10, 14), lp(2, 18), lp(-3, 10), lp(-3, -10)], fill=STEEL_M)
    d.polygon([lp(3, -15), lp(8, -12), lp(8, 0), lp(3, 0)], fill=STEEL_HI)


def render_sparta(
    *,
    hip: tuple[float, float],
    torso_deg: float,
    head_tilt: float,
    nl: tuple[float, float, float],
    fl: tuple[float, float, float],
    weapon_arm: tuple[float, float],  # rear/right arm (wields spear or xiphos)
    shield_arm: tuple[float, float],  # front/left arm (carries Aspis shield)
    weapon: str,                      # 'spear', 'sword', 'none'
    weapon_deg: float,
    phase: float,
    wind: float = 0.55,
    shield_offset: tuple[float, float] = (14.0, -4.0),
    shield_tilt: float = 0.0,
    shield_rx: float = 21.0,
    shield_fallen: float = 0.0,
    weapon_over_shield: bool = True,
    grip_shift: float = 0.0,
    thrust_smear: float = 0.0,
    slash_smear: float = 0.0,
    clamp: bool = True,
) -> Image.Image:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(torso_deg)
    sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
    hd = (sh[0] + math.sin(tr) * 29.0, sh[1] - math.cos(tr) * 29.0)

    # 1. Sweeping royal-crimson battle cape behind body
    draw_heroic_cape(
        d, sh, hip, phase,
        wind=wind,
        col_dark=CAPE_D, col_mid=CAPE_M, col_light=CAPE_L,
        ground_y=GY,
        length_base=72.0, length_wind=74.0,
    )

    # 2. Far leg with burnished steel greave
    draw_stick_leg(
        d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, INK_B, None,
        r_thigh=11.8, r_shin=9.2, r_foot=7.4, foot_len=22.0,
        clamp_ground=clamp, greave=(STEEL_D, STEEL_M),
    )

    # 3. Far arm (if weapon is behind shield, draw weapon here)
    wel = pt_from_angle(sh, UA, weapon_arm[0])
    wha = pt_from_angle(wel, FA, weapon_arm[0] + weapon_arm[1])
    if not weapon_over_shield:
        if weapon == "spear":
            draw_spear(d, wha, weapon_deg, grip_shift=grip_shift, thrust_smear=thrust_smear)
        elif weapon == "sword":
            draw_xiphos(d, wha, weapon_deg, smear=slash_smear)
    draw_capsule(d, sh, wel, 9.2, 7.8, INK_B)
    draw_capsule(d, wel, wha, 7.8, 7.0, INK_B)

    # 4. Heroic broad torso + crimson war-belt + sculpted Corinthian helm
    draw_curved_torso(d, hip, sh, torso_deg, INK, RIM, r_base=11.8, r_chest_add=4.6)
    draw_capsule(
        d,
        (hip[0] - math.cos(tr) * 11, hip[1] - math.sin(tr) * 11 - 4),
        (hip[0] + math.cos(tr) * 12, hip[1] + math.sin(tr) * 12 - 2),
        6.0, 5.8, CAPE_M,
    )
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 9.0, 8.0, INK)
    d.ellipse((hd[0] - HR, hd[1] - HR, hd[0] + HR, hd[1] + HR), fill=INK)
    draw_spartan_helm(d, hd, head_tilt)

    # 5. Near leg with gleaming steel greave
    draw_stick_leg(
        d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, INK, RIM,
        r_thigh=12.0, r_shin=9.4, r_foot=7.6, foot_len=22.0,
        clamp_ground=clamp, greave=(STEEL_M, STEEL_L),
    )

    # 6. Shield arm + massive iconic Spartan Aspis shield
    sel = pt_from_angle(sh, UA, shield_arm[0])
    sha = pt_from_angle(sel, FA, shield_arm[0] + shield_arm[1])
    draw_capsule(d, sh, sel, 9.4, 8.0, INK)
    draw_capsule(d, sel, sha, 8.0, 7.2, INK)
    draw_pauldron(d, sh, torso_deg * 0.4)

    shield_center = (sha[0] + shield_offset[0], sha[1] + shield_offset[1])
    draw_aspis_shield(
        d, shield_center,
        tilt_deg=shield_tilt, rx=shield_rx, ry=58.0, fallen=shield_fallen,
    )

    # 7. Overhand spear / sword drawn cleanly ABOVE/OVER the shield (never piercing shield face!)
    if weapon_over_shield:
        if weapon == "spear":
            draw_spear(d, wha, weapon_deg, grip_shift=grip_shift, thrust_smear=thrust_smear)
        elif weapon == "sword":
            draw_xiphos(d, wha, weapon_deg, smear=slash_smear)
        # Draw weapon forearm knuckle wrap on top of shaft grip for solid tactile hold
        draw_capsule(d, wel, wha, 7.8, 7.2, INK)

    return img


# ---------------------------------------------------------------------------
# 10 REBUILT HEROIC SPARTAN ANIMATIONS
# ---------------------------------------------------------------------------

def gen_idle(n: int = 6) -> list[Image.Image]:
    """Commanding upright Spartan sentinel stance (tall grounded spear + braced Λ-shield)."""
    out = []
    for i in range(n):
        p = i / n
        b = math.sin(2.0 * math.pi * p)
        out.append(render_sparta(
            hip=(CX - 4, GY - 117 + b * 2.0),
            torso_deg=6.0 + b * 1.2,
            head_tilt=2.0 + b * 0.8,
            nl=(22, 18 + b * 1.5, 0),
            fl=(-22, 8, 4),
            # Rear hand grips upright-angled spear proudly beside helmet (like Stick War art!)
            weapon_arm=(58 + b * 2.0, 62),
            shield_arm=(26, 46 + b * 2.0),
            weapon="spear",
            weapon_deg=-74.0 + b * 1.5,
            grip_shift=-16.0,
            shield_offset=(12.0, -4.0),
            shield_tilt=-4.0,
            shield_rx=22.0,
            weapon_over_shield=False,
            phase=p,
            wind=0.35,
        ))
    return out


def gen_run(n: int = 8) -> list[Image.Image]:
    """Powerful forward-driving Spartan phalanx charge: open stride, wedge shield, overhand spear."""
    out = []
    for i in range(n):
        p = i / n
        tau = 2.0 * math.pi * p
        bob = -10.5 * math.cos(2.0 * tau)
        c = math.cos(tau)
        out.append(render_sparta(
            hip=(CX - 4 + 3.0 * math.sin(2.0 * tau), GY - 116 + bob),
            torso_deg=18.0 + 2.5 * math.cos(2.0 * tau),
            head_tilt=7.0 + 1.5 * math.sin(2.0 * tau),
            nl=scissor_leg_angles(tau, stride_deg=35.0, knee_lift=54.0),
            fl=scissor_leg_angles(tau + math.pi, stride_deg=35.0, knee_lift=54.0),
            # Overhand spear carried high at shoulder/crest level, driving forward cleanly above shield!
            weapon_arm=(-18 - 10 * c, 128 + 8 * c),
            shield_arm=(32 + 10 * c, 44 - 6 * c),
            weapon="spear",
            weapon_deg=4.0 + 4.0 * c,
            grip_shift=10.0,
            shield_offset=(15.0, -4.0),
            shield_tilt=8.0,
            shield_rx=21.0,
            weapon_over_shield=True,
            phase=p,
            wind=1.05,
        ))
    return out


def gen_block(n: int = 8) -> list[Image.Image]:
    """Impenetrable Spartan phalanx shield-wall crouch (huge braced shield + ready overhand spear)."""
    keys = [
        ( -4,  0,  8, (24, 22, 0), (-22,  8,  4), ( 54,  66), (28, 46), -66, 14, 22,  -2),
        ( -8,  8, 12, (34, 42, 0), (-30, 18,  8), ( 18, 110), (48, 36), -14, 20, 25,   4),
        (-12, 14, 15, (40, 56, 0), (-34, 24, 12), (  4, 126), (56, 28),  -4, 24, 27,   6),
        (-13, 15, 16, (42, 58, 0), (-36, 26, 12), (  2, 128), (58, 26),  -2, 25, 27,   7),
        (-12, 15, 16, (42, 58, 0), (-35, 25, 12), (  4, 126), (57, 28),  -3, 24, 27,   6),
        (-10, 12, 14, (38, 50, 0), (-32, 22, 10), ( 14, 118), (50, 34), -12, 21, 25,   4),
        ( -6,  5, 10, (30, 34, 0), (-26, 14,  6), ( 36,  92), (38, 42), -40, 16, 23,   0),
        ( -4,  0,  8, (24, 22, 0), (-22,  8,  4), ( 54,  66), (28, 46), -66, 14, 22,  -2),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=nl, fl=fl, weapon_arm=wa, shield_arm=sa,
            weapon="spear", weapon_deg=wd, grip_shift=8.0,
            shield_offset=(sx, -6.0), shield_tilt=st, shield_rx=srx,
            weapon_over_shield=True, phase=i / n, wind=0.45,
        )
        for i, (hx, hy, tor, nl, fl, wa, sa, wd, sx, srx, st) in enumerate(keys[:n])
    ]


def gen_jab(n: int = 6) -> list[Image.Image]:
    """Explosive overhand hoplite spear-thrust over the top of the braced Λ-shield."""
    # (hx, hy, tor, nl, fl, wa, sa, wd, gshift, smear, stilt)
    keys = [
        ( -4, 0,  8, (24, 22, 0), (-24, 10,  4), (  8, 122), (38, 40),  -4,   4, 0.0,  4),  # f00 guard
        (-12, 3,  4, (22, 26, 0), (-30, 14,  8), (-34, 138), (46, 36),  -6, -24, 0.0,  6),  # f01 coil back
        ( 12, 4, 22, (40, 40, 0), (-36, 12, 12), ( 98,   8), (34, 46),   2,  34, 1.0, 10),  # f02 LIGHTNING THRUST!
        ( 16, 4, 24, (42, 42, 0), (-38, 14, 14), (104,   4), (30, 48),   3,  38, 0.6, 10),  # f03 full extension
        (  6, 2, 16, (32, 32, 0), (-30, 12,  8), ( 52,  68), (36, 44),   0,  14, 0.0,  6),  # f04 retract
        ( -4, 0,  8, (24, 22, 0), (-24, 10,  4), (  8, 122), (38, 40),  -4,   4, 0.0,  4),  # f05 guard
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=nl, fl=fl, weapon_arm=wa, shield_arm=sa,
            weapon="spear", weapon_deg=wd, grip_shift=gs, thrust_smear=sm,
            shield_offset=(16.0, -4.0), shield_tilt=st, shield_rx=22.0,
            weapon_over_shield=True, phase=i / n, wind=0.85 if 2 <= i <= 3 else 0.5,
        )
        for i, (hx, hy, tor, nl, fl, wa, sa, wd, gs, sm, st) in enumerate(keys[:n])
    ]


def gen_throw(n: int = 8) -> list[Image.Image]:
    """Heroic Leonidas javelin launch: arch back high -> whip release -> forward follow-through."""
    # (hx, hy, tor, nl, fl, wa, sa, has_spear, wd, gshift, stilt)
    keys = [
        ( -4, 0,   6, (24, 22, 0), (-24, 10,  4), (  6, 124), (36, 42), True,  -10,   4,   2),  # f00 brace
        (-14, 3, -10, (20, 20, 0), (-32, 16,  8), (-42, 168), (52, 26), True,  -24, -14, -10),  # f01 arch back high
        (-16, 4, -14, (18, 20, 0), (-34, 18, 10), (-50, 178), (58, 20), True,  -20, -20, -14),  # f02 PEAK WINDUP
        (  6, 2,  14, (36, 34, 0), (-32, 12, 12), (128,  18), (24, 48), True,   -4,  24,   6),  # f03 WHIP LAUNCH!
        ( 18, 5,  28, (44, 44, 0), (-38, 16, 16), ( 92,   6), ( 6, 56), False,   0,   0,  14),  # f04 RELEASED!
        ( 16, 5,  26, (42, 42, 0), (-36, 14, 14), ( 78,  12), (14, 52), False,   0,   0,  12),  # f05 follow-through
        (  6, 2,  16, (32, 30, 0), (-28, 12,  8), ( 42,  34), (26, 46), False,   0,   0,   6),  # f06 settle
        ( -2, 0,   8, (24, 22, 0), (-24, 10,  4), ( 20,  40), (32, 44), False,   0,   0,   2),  # f07 sword-ready
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.45,
            nl=nl, fl=fl, weapon_arm=wa, shield_arm=sa,
            weapon="spear" if hs else "none", weapon_deg=wd, grip_shift=gs,
            shield_offset=(14.0, -4.0), shield_tilt=st, shield_rx=21.0,
            weapon_over_shield=True, phase=i / n, wind=1.05 if 3 <= i <= 5 else 0.55,
        )
        for i, (hx, hy, tor, nl, fl, wa, sa, hs, wd, gs, st) in enumerate(keys[:n])
    ]


def gen_draw_sword(n: int = 8) -> list[Image.Image]:
    """Reach across waist to scabbard and flourish broad Spartan Xiphos into ready guard."""
    keys = [
        (-4, 0,  8, ( 18, 36), (32, 42), "none",   0),
        (-6, 1, 10, (-12, 62), (34, 40), "none",   0),  # reach to hip scabbard
        (-6, 2, 12, (-18, 72), (36, 38), "sword", 52),  # grip hilt
        (-4, 1, 10, ( 10, 62), (34, 40), "sword", 18),  # unsheathe sweep
        ( 0, 0,  8, ( 44, 42), (30, 44), "sword", -38), # upward flourish
        ( 2, 0, 10, ( 62, 28), (28, 46), "sword", -58), # crisp crest display
        ( 0, 0, 10, ( 42, 32), (30, 44), "sword", -36), # settle
        (-4, 0,  8, ( 28, 34), (32, 42), "sword", -26), # combat guard
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=(22, 20, 0), fl=(-22, 8, 4), weapon_arm=wa, shield_arm=sa,
            weapon=wp, weapon_deg=wd, shield_offset=(13.0, -4.0), shield_tilt=2.0,
            weapon_over_shield=True, phase=i / n, wind=0.45,
        )
        for i, (hx, hy, tor, wa, sa, wp, wd) in enumerate(keys[:n])
    ]


def gen_draw_spear(n: int = 8) -> list[Image.Image]:
    """Sheath Xiphos and heave fresh hoplite pike cleanly up into iconic upright guard."""
    keys = [
        (-4, 0,  8, ( 28, 34), (32, 42), "sword", -26),
        (-6, 1, 10, (-10, 64), (34, 40), "sword",  38),
        (-6, 1,  8, (-18, 56), (34, 40), "none",    0),
        (-4, 0,  6, ( 12, 86), (32, 42), "spear", -112),
        (-2, 0,  6, ( 34, 82), (30, 44), "spear",  -94),
        ( 0, 0,  6, ( 52, 70), (28, 46), "spear",  -80),
        (-2, 0,  6, ( 56, 66), (27, 46), "spear",  -76),
        (-4, 0,  6, ( 58, 62), (26, 46), "spear",  -74),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=(22, 20, 0), fl=(-22, 8, 4), weapon_arm=wa, shield_arm=sa,
            weapon=wp, weapon_deg=wd, grip_shift=-14.0,
            shield_offset=(13.0, -4.0), shield_tilt=-2.0,
            weapon_over_shield=(wp != "spear"), phase=i / n, wind=0.45,
        )
        for i, (hx, hy, tor, wa, sa, wp, wd) in enumerate(keys[:n])
    ]


def gen_slash_down(n: int = 8) -> list[Image.Image]:
    """Thunderous overhead Xiphos cleave with counterweight shield sweep & crisp steel smear."""
    # (hx, hy, tor, nl, fl, wa, sa, wd, smear, stilt)
    keys = [
        ( -4, 0,  8, (24, 22, 0), (-24, 10,  4), ( 28, 34), (32, 42),  -26,  0,   2),
        (-10, 3, -2, (20, 22, 0), (-30, 14,  8), (134, 34), (20, 46), -128,  0,  -8),  # high raise
        ( -6, 1, 10, (30, 28, 0), (-26, 12,  6), (116, 12), (16, 48),  -68, 48,   0),  # snap down
        ( 14, 5, 26, (44, 44, 0), (-38, 14, 14), ( 66,  4), (10, 52),   12, 74,  10),  # CLEAVE IMPACT!
        ( 18, 6, 28, (46, 46, 0), (-40, 16, 16), ( 38,  8), (12, 50),   36, 32,  12),  # follow-through
        ( 10, 3, 20, (36, 36, 0), (-32, 12, 10), ( 30, 18), (22, 46),   18,  0,   8),  # recover
        (  2, 1, 12, (28, 26, 0), (-26, 10,  6), ( 28, 28), (28, 44),  -12,  0,   4),
        ( -4, 0,  8, (24, 22, 0), (-24, 10,  4), ( 28, 34), (32, 42),  -26,  0,   2),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.45,
            nl=nl, fl=fl, weapon_arm=wa, shield_arm=sa,
            weapon="sword", weapon_deg=wd, slash_smear=sm,
            shield_offset=(12.0, -4.0), shield_tilt=st, shield_rx=20.0,
            weapon_over_shield=True, phase=i / n, wind=0.95 if 2 <= i <= 4 else 0.5,
        )
        for i, (hx, hy, tor, nl, fl, wa, sa, wd, sm, st) in enumerate(keys[:n])
    ]


def gen_slash_jab(n: int = 6) -> list[Image.Image]:
    """Brutal Spartan shield-bash into lightning Xiphos gut-lunge."""
    keys = [
        ( -4, 0,  8, (24, 22, 0), (-24, 10,  4), ( 26, 36), (32, 42), -24, 14,  2),
        (-10, 3,  6, (26, 28, 0), (-30, 14,  8), (-10, 72), (50, 34),  -8, 24, 10),  # SHIELD BASH!
        ( 14, 4, 22, (42, 40, 0), (-36, 14, 12), ( 90,  4), (44, 38),   2, 22, 12),  # XIPHOS LUNGE!
        ( 16, 4, 24, (44, 42, 0), (-38, 16, 14), ( 94,  2), (38, 40),   6, 18, 10),  # full drive
        (  4, 1, 14, (32, 28, 0), (-28, 12,  8), ( 48, 24), (34, 42), -14, 15,  4),
        ( -4, 0,  8, (24, 22, 0), (-24, 10,  4), ( 26, 36), (32, 42), -24, 14,  2),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.4,
            nl=nl, fl=fl, weapon_arm=wa, shield_arm=sa,
            weapon="sword", weapon_deg=wd,
            shield_offset=(sx, -4.0), shield_tilt=st, shield_rx=23.0,
            weapon_over_shield=True, phase=i / n, wind=0.85 if 1 <= i <= 3 else 0.45,
        )
        for i, (hx, hy, tor, nl, fl, wa, sa, wd, sx, st) in enumerate(keys[:n])
    ]


def gen_die(n: int = 8) -> list[Image.Image]:
    """Weighty heroic collapse: knees buckle, Λ-shield falls flat, cape pools cleanly on snow."""
    keys = [
        (  0,  0,   4, (18, 18,  0), (-18, 10,  4), (24, 44), (30, 38), -16),
        ( -2,  6, -16, (24, 18,  0), ( -8, 12,  4), (44, 26), (36, 32), -32),
        ( -4, 18, -34, (34, 20, -4), ( 10, 14,  0), (58, 16), (48, 22), -44),
        ( -4, 36, -50, (44, 22, -8), ( 26, 16, -4), (66, 10), (58, 14), -32),
        ( -2, 56, -66, (58, 20,-12), ( 44, 18, -8), (72,  8), (68, 10), -14),
        (  0, 74, -78, (70, 16,-16), ( 60, 16,-12), (78,  8), (74,  8),   2),
        (  2, 84, -85, (80, 12,-20), ( 74, 12,-16), (82,  6), (80,  6),  10),
        (  2, 86, -87, (84, 10,-20), ( 78, 10,-16), (84,  4), (82,  4),  14),
    ]
    return [
        render_sparta(
            hip=(CX + hx, GY - 117 + hy), torso_deg=tor, head_tilt=tor * 0.82,
            nl=nl, fl=fl, weapon_arm=wa, shield_arm=sa,
            weapon="sword", weapon_deg=wd,
            shield_offset=(12.0, -2.0), shield_tilt=0.0, shield_rx=21.0,
            shield_fallen=max(0.0, (i - 2) / 5.0),
            weapon_over_shield=True, phase=i / n, wind=0.18, clamp=True,
        )
        for i, (hx, hy, tor, nl, fl, wa, sa, wd) in enumerate(keys[:n])
    ]


def make_spear_sprite() -> Image.Image:
    """Crisp pixel-art thrown Spartan pike matching dark iron shaft + crimson wrap + steel leaf blade."""
    im = Image.new("RGBA", (68, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((7, 7, 50, 9), fill=SHAFT_D)
    d.rectangle((7, 7, 50, 7), fill=SHAFT_L)
    d.rectangle((42, 6, 48, 10), fill=CAPE_M)
    d.polygon([(66, 8), (48, 3), (48, 13)], fill=STEEL_M)
    d.polygon([(66, 8), (48, 3), (48, 8)], fill=STEEL_HI)
    d.polygon([(2, 8), (8, 5), (8, 11)], fill=STEEL_L)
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
        target_height=84,
        colors=16,
        canvas="192x160",
        canvas_anchor="84,142",
        extra_items={"spear": make_spear_sprite()},
    )


if __name__ == "__main__":
    main()
