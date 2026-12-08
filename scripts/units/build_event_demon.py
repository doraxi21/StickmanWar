"""Build original Chaos Abyssal Demon Fiend sprite pack for the mid-match Chaos Event.

Independent creature (NOT a zombie, NOT copied from any playable pack):
- Swept-back curved obsidian demon horns, glowing magenta-crimson eyes, fanged jaw
- Dynamic flapping tattered bat wings & whipping barbed abyssal tail
- Spiked dark-obsidian armor pauldrons, glowing crimson-violet chest core
- Jagged serrated Abyssal Demon Cleaver + blazing crimson-violet slash crescent
- Full Order 2-bone IK skeleton (idle 8f, run 10f, attack 10f, die 8f) at 192x160 anchor (84, 142).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"d:\Stickman war")
OUT_ROOT = ROOT / "assets" / "units" / "event_demon"
BRAIN = Path(r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed")

sys.path.insert(0, str(ROOT / "scripts" / "units" / "order"))
from rig_math import (  # noqa: E402
    draw_capsule,
    draw_curved_torso,
    draw_stick_leg,
    pt_from_angle,
    scissor_leg_angles,
)

W, H = 640, 560
CX, GY = 300.0, 488.0

PAL = {
    "ink": (18, 10, 22, 255),
    "ink_b": (12, 7, 16, 255),
    "body": (34, 18, 42, 255),
    "body_b": (24, 12, 30, 255),
    "rim": (118, 46, 146, 255),
    "horn_d": (46, 22, 42, 255),
    "horn_m": (92, 44, 72, 255),
    "horn_l": (152, 86, 114, 255),
    "wing_d": (42, 12, 34, 255),
    "wing_m": (104, 20, 52, 255),
    "wing_l": (162, 34, 74, 255),
    "eye": (255, 62, 126, 255),
    "eye_core": (255, 228, 240, 255),
    "rune": (228, 52, 142, 255),
    "blade_d": (44, 14, 34, 255),
    "blade_m": (164, 26, 72, 255),
    "blade_l": (255, 76, 122, 255),
    "blade_hot": (255, 222, 244, 255),
    "violet": (168, 64, 248, 255),
    "violet_d": (92, 28, 152, 255),
}


def _wlp(origin: tuple[float, float], ang_deg: float, lx: float, ly: float) -> tuple[float, float]:
    rad = math.radians(ang_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    return (origin[0] + lx * ca - ly * sa, origin[1] + lx * sa + ly * ca)


def _draw_bat_wing(
    d: ImageDraw.ImageDraw,
    sh: tuple[float, float],
    flap: float,
    torso_deg: float,
    *,
    is_far: bool = False,
) -> None:
    """Draw a sharp multi-fingered crimson-obsidian demon bat wing behind the shoulder."""
    ang0 = -148.0 + torso_deg * 0.45 + flap * 24.0 + (12.0 if is_far else 0.0)
    sc = 0.84 if is_far else 1.0
    base = (sh[0] - (4.0 if is_far else 10.0), sh[1] - 4.0)
    elbow = _wlp(base, ang0, 44.0 * sc, -10.0 * sc)
    tip1 = _wlp(elbow, ang0 - 18.0 - flap * 10.0, 74.0 * sc, -6.0 * sc)
    tip2 = _wlp(elbow, ang0 - 52.0 - flap * 8.0, 62.0 * sc, 12.0 * sc)
    tip3 = _wlp(elbow, ang0 - 86.0, 44.0 * sc, 18.0 * sc)
    hip_tuck = (base[0] - 18.0 * sc, base[1] + 42.0 * sc)

    mem_col = PAL["wing_d"] if is_far else PAL["wing_m"]
    rim_col = PAL["wing_m"] if is_far else PAL["wing_l"]
    bone_col = PAL["ink_b"] if is_far else PAL["horn_d"]

    # Scalloped bat membrane polygon
    mid12 = ((tip1[0] + tip2[0]) * 0.5 + 8 * sc, (tip1[1] + tip2[1]) * 0.5 + 10 * sc)
    mid23 = ((tip2[0] + tip3[0]) * 0.5 + 8 * sc, (tip2[1] + tip3[1]) * 0.5 + 8 * sc)
    mid3h = ((tip3[0] + hip_tuck[0]) * 0.5 + 6 * sc, (tip3[1] + hip_tuck[1]) * 0.5 + 4 * sc)
    poly = [base, elbow, tip1, mid12, tip2, mid23, tip3, mid3h, hip_tuck]
    d.polygon(poly, fill=mem_col, outline=PAL["ink"])
    # Inner glow vein highlight along top wing membrane
    d.polygon([base, elbow, tip1, mid12, (elbow[0] + 2, elbow[1] + 10)], fill=rim_col)
    # Wing bone struts + upper spur claw
    draw_capsule(d, base, elbow, 5.5 * sc, 4.5 * sc, bone_col)
    draw_capsule(d, elbow, tip1, 4.5 * sc, 2.2 * sc, bone_col)
    draw_capsule(d, elbow, tip2, 3.6 * sc, 1.8 * sc, bone_col)
    draw_capsule(d, elbow, tip3, 3.2 * sc, 1.6 * sc, bone_col)
    spur = _wlp(elbow, ang0 + 48.0, 14.0 * sc, 0.0)
    d.polygon([elbow, spur, _wlp(elbow, ang0 + 18.0, 6.0 * sc, 0.0)], fill=PAL["horn_l"], outline=PAL["ink"])


def _draw_demon_tail(d: ImageDraw.ImageDraw, hip: tuple[float, float], phase: float, whip: float = 1.0) -> None:
    """Draw a barbed S-curving abyssal demon tail behind the hips."""
    pts = []
    for k in range(8):
        t = k / 7.0
        tx = hip[0] - 12.0 - t * 68.0
        ty = hip[1] + 4.0 + math.sin(t * 3.8 + phase * 2 * math.pi) * (14.0 * whip) - t * 18.0
        pts.append((tx, ty))
    for k in range(len(pts) - 1):
        r0 = 5.5 * (1.0 - k / 10.0)
        r1 = 5.5 * (1.0 - (k + 1) / 10.0)
        draw_capsule(d, pts[k], pts[k + 1], r0, r1, PAL["body_b"])
        draw_capsule(d, pts[k], pts[k + 1], max(1.2, r0 * 0.45), max(1.0, r1 * 0.45), PAL["wing_m"])
    # Spade-shaped glowing crimson tail barb
    tip = pts[-1]
    prev = pts[-2]
    tang = math.degrees(math.atan2(tip[1] - prev[1], tip[0] - prev[0]))
    barb = [
        _wlp(tip, tang, 16.0, 0.0),
        _wlp(tip, tang, -4.0, -9.0),
        _wlp(tip, tang, 1.0, 0.0),
        _wlp(tip, tang, -4.0, 9.0),
    ]
    d.polygon(barb, fill=PAL["blade_l"], outline=PAL["ink"])


def _draw_demon_head(d: ImageDraw.ImageDraw, hd: tuple[float, float], tilt_deg: float) -> None:
    """Draw a fierce side-profile horned Chaos Demon skull facing RIGHT."""
    # Back horn (darker, sweeping high and back)
    bh0 = _wlp(hd, tilt_deg, -2.0, -18.0)
    bh1 = _wlp(hd, tilt_deg, -18.0, -40.0)
    bh2 = _wlp(hd, tilt_deg, -40.0, -48.0)
    bh3 = _wlp(hd, tilt_deg, -54.0, -34.0)
    draw_capsule(d, bh0, bh1, 7.5, 5.8, PAL["horn_d"])
    draw_capsule(d, bh1, bh2, 5.8, 3.8, PAL["horn_d"])
    draw_capsule(d, bh2, bh3, 3.6, 1.5, PAL["horn_m"])

    # Angular armored demon skull silhouette (facing RIGHT)
    skull = [
        _wlp(hd, tilt_deg, -22.0, -16.0),
        _wlp(hd, tilt_deg, 4.0, -24.0),
        _wlp(hd, tilt_deg, 24.0, -14.0),
        _wlp(hd, tilt_deg, 28.0, 0.0),
        _wlp(hd, tilt_deg, 22.0, 12.0),
        _wlp(hd, tilt_deg, 26.0, 20.0),  # jutting fanged lower jaw
        _wlp(hd, tilt_deg, 8.0, 24.0),
        _wlp(hd, tilt_deg, -14.0, 18.0),
        _wlp(hd, tilt_deg, -26.0, 4.0),
    ]
    d.polygon(skull, fill=PAL["body"], outline=PAL["ink"])
    # Brow ridge & cheekbone highlight
    brow = [
        _wlp(hd, tilt_deg, -12.0, -17.0),
        _wlp(hd, tilt_deg, 6.0, -21.0),
        _wlp(hd, tilt_deg, 23.0, -11.0),
        _wlp(hd, tilt_deg, 18.0, -3.0),
        _wlp(hd, tilt_deg, -4.0, -9.0),
    ]
    d.polygon(brow, fill=PAL["horn_d"])
    # Pointed demon ear swept back
    ear = [
        _wlp(hd, tilt_deg, -14.0, -4.0),
        _wlp(hd, tilt_deg, -34.0, -14.0),
        _wlp(hd, tilt_deg, -18.0, 8.0),
    ]
    d.polygon(ear, fill=PAL["horn_m"], outline=PAL["ink"])

    # Glowing fierce crimson-magenta demon eye (slanted forward-right)
    eye_poly = [
        _wlp(hd, tilt_deg, 4.0, -5.0),
        _wlp(hd, tilt_deg, 21.0, -2.0),
        _wlp(hd, tilt_deg, 16.0, 4.0),
        _wlp(hd, tilt_deg, 5.0, 2.0),
    ]
    d.polygon(eye_poly, fill=PAL["eye"])
    eye_core = [
        _wlp(hd, tilt_deg, 10.0, -3.0),
        _wlp(hd, tilt_deg, 19.0, -1.0),
        _wlp(hd, tilt_deg, 15.0, 2.5),
    ]
    d.polygon(eye_core, fill=PAL["eye_core"])

    # Snarling jaw fangs
    for fx in (14.0, 20.0):
        f_top = _wlp(hd, tilt_deg, fx, 11.0)
        f_tip = _wlp(hd, tilt_deg, fx + 2.0, 17.0)
        f_l = _wlp(hd, tilt_deg, fx - 2.5, 11.0)
        d.polygon([f_l, f_top, f_tip], fill=PAL["eye_core"])

    # Front curved obsidian-crimson horn (sweeps forward-up then curls sharply back!)
    fh0 = _wlp(hd, tilt_deg, 6.0, -16.0)
    fh1 = _wlp(hd, tilt_deg, -4.0, -42.0)
    fh2 = _wlp(hd, tilt_deg, -28.0, -58.0)
    fh3 = _wlp(hd, tilt_deg, -44.0, -48.0)
    draw_capsule(d, fh0, fh1, 9.0, 7.0, PAL["horn_m"])
    draw_capsule(d, fh1, fh2, 7.0, 4.6, PAL["horn_m"])
    draw_capsule(d, fh2, fh3, 4.4, 1.8, PAL["horn_l"])
    # Glowing crimson horn ridge highlight
    draw_capsule(d, _wlp(hd, tilt_deg, 4.0, -22.0), _wlp(hd, tilt_deg, -18.0, -52.0), 2.2, 1.4, PAL["rune"])


def _draw_demon_cleaver(d: ImageDraw.ImageDraw, hand: tuple[float, float], ang_deg: float) -> None:
    """Draw a jagged serrated Abyssal Demon Cleaver glowing crimson-violet."""
    # Pommel & grip
    draw_capsule(d, _wlp(hand, ang_deg, -24.0, 0.0), _wlp(hand, ang_deg, 14.0, 0.0), 5.0, 4.5, PAL["horn_d"])
    # Horned crossguard
    guard = [
        _wlp(hand, ang_deg, 10.0, -18.0),
        _wlp(hand, ang_deg, 20.0, -12.0),
        _wlp(hand, ang_deg, 18.0, 12.0),
        _wlp(hand, ang_deg, 8.0, 18.0),
        _wlp(hand, ang_deg, 12.0, 0.0),
    ]
    d.polygon(guard, fill=PAL["horn_m"], outline=PAL["ink"])
    # Broad jagged cleaver body
    blade_dark = [
        _wlp(hand, ang_deg, 16.0, -8.0),
        _wlp(hand, ang_deg, 54.0, -12.0),
        _wlp(hand, ang_deg, 68.0, -18.0),  # back notch tooth
        _wlp(hand, ang_deg, 96.0, -14.0),
        _wlp(hand, ang_deg, 118.0, -2.0),  # razor cleaver tip
        _wlp(hand, ang_deg, 104.0, 16.0),
        _wlp(hand, ang_deg, 78.0, 14.0),
        _wlp(hand, ang_deg, 64.0, 19.0),   # serrated belly tooth
        _wlp(hand, ang_deg, 46.0, 12.0),
        _wlp(hand, ang_deg, 16.0, 9.0),
    ]
    d.polygon(blade_dark, fill=PAL["blade_d"], outline=PAL["ink"])
    # Glowing crimson-magenta cutting edge
    edge = [
        _wlp(hand, ang_deg, 20.0, 6.0),
        _wlp(hand, ang_deg, 46.0, 11.0),
        _wlp(hand, ang_deg, 64.0, 18.0),
        _wlp(hand, ang_deg, 78.0, 13.0),
        _wlp(hand, ang_deg, 104.0, 15.0),
        _wlp(hand, ang_deg, 117.0, -2.0),
        _wlp(hand, ang_deg, 98.0, 5.0),
        _wlp(hand, ang_deg, 62.0, 8.0),
        _wlp(hand, ang_deg, 20.0, 2.0),
    ]
    d.polygon(edge, fill=PAL["blade_l"])
    # Hot white-pink core rune along fuller
    draw_capsule(d, _wlp(hand, ang_deg, 24.0, 0.0), _wlp(hand, ang_deg, 92.0, 1.0), 3.0, 1.8, PAL["violet"])
    draw_capsule(d, _wlp(hand, ang_deg, 48.0, 10.0), _wlp(hand, ang_deg, 112.0, 2.0), 2.2, 1.4, PAL["blade_hot"])


def _draw_abyssal_slash(img: Image.Image, center: tuple[float, float], radius: float, intensity: float) -> None:
    """Draw a blazing crimson-violet abyssal cleave crescent VFX."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    cx, cy = center
    # Outer violet-crimson crescent
    outer = []
    inner = []
    for k in range(19):
        t = k / 18.0
        ang = math.radians(-115.0 + t * 185.0)
        r_out = radius * (0.94 + 0.14 * math.sin(t * math.pi))
        thick = (12.0 + 34.0 * math.sin(t * math.pi)) * intensity
        outer.append((cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out))
        inner.append((cx + math.cos(ang) * (r_out - thick), cy + math.sin(ang) * (r_out - thick)))
    od.polygon(outer + list(reversed(inner)), fill=(168, 42, 238, int(195 * min(1.0, intensity))))

    # Inner bright crimson-hot core
    outer2 = []
    inner2 = []
    for k in range(17):
        t = k / 16.0
        ang = math.radians(-105.0 + t * 165.0)
        r_out = radius * (0.92 + 0.12 * math.sin(t * math.pi))
        thick = (6.0 + 18.0 * math.sin(t * math.pi)) * intensity
        outer2.append((cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out))
        inner2.append((cx + math.cos(ang) * (r_out - thick), cy + math.sin(ang) * (r_out - thick)))
    od.polygon(outer2 + list(reversed(inner2)), fill=(255, 76, 128, int(235 * min(1.0, intensity))))

    # White-pink spark core arc
    for k in range(4, 13):
        t = k / 16.0
        ang = math.radians(-105.0 + t * 165.0)
        r_out = radius * (0.91 + 0.10 * math.sin(t * math.pi))
        p0 = (cx + math.cos(ang) * (r_out - 4), cy + math.sin(ang) * (r_out - 4))
        od.ellipse((p0[0] - 4, p0[1] - 4, p0[0] + 4, p0[1] + 4), fill=(255, 232, 245, int(230 * min(1.0, intensity))))

    img.alpha_composite(ov)


def _downscale_demon(hi: Image.Image, *, scale: float, ground_pin: bool = False) -> Image.Image:
    cw, ch = 192, 160
    ax, ay = 84, 142
    tw = max(1, round(hi.width * scale))
    th = max(1, round(hi.height * scale))
    sm = hi.resize((tw, th), Image.Resampling.LANCZOS)
    arr = np.array(sm)
    a = arr[:, :, 3]
    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    is_glow = (r > 155) | ((b > 135) & (r > 95))
    arr[(~is_glow) & (a < 105), 3] = 0
    arr[(~is_glow) & (a >= 105), 3] = 255
    arr[is_glow & (a < 38), 3] = 0
    sm = Image.fromarray(arr, "RGBA")
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    px = round(ax - CX * scale)
    py = round(ay - GY * scale)
    canvas.alpha_composite(sm, (px, py))
    if ground_pin:
        bb = canvas.getbbox()
        if bb and bb[3] != ay:
            sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            sh.alpha_composite(canvas, (0, ay - bb[3]))
            canvas = sh
    # Crisp 1px dark abyssal outline around non-glow body silhouette
    ca = np.array(canvas)
    solid = ca[:, :, 3] >= 180
    pad = np.pad(solid, 1, mode="constant", constant_values=False)
    nbr = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    edge = nbr & (ca[:, :, 3] < 40)
    ca[edge] = [14, 7, 18, 255]
    return Image.fromarray(ca, "RGBA")


def build_event_demon() -> None:
    THIGH, SHIN, TORSO, UA, FA = 60.0, 58.0, 76.0, 36.0, 34.0
    sc = 78.0 / 222.0

    def render(hip, torso_deg, head_tilt, nl, fl, na, fa, cleaver_deg, phase, flap=0.0, slash=0.0, clamp=True):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        tr = math.radians(torso_deg)
        sh = (hip[0] + math.sin(tr) * TORSO, hip[1] - math.cos(tr) * TORSO)
        hd = (sh[0] + math.sin(tr) * 27.0, sh[1] - math.cos(tr) * 27.0)

        # Far wing + whipping barbed tail behind body
        _draw_bat_wing(d, sh, flap, torso_deg, is_far=True)
        _draw_demon_tail(d, hip, phase, whip=1.0 if clamp else 0.4)
        _draw_bat_wing(d, sh, flap, torso_deg, is_far=False)

        # Far leg & far clawed arm
        draw_stick_leg(d, hip, fl[0], fl[1], fl[2], THIGH, SHIN, GY, PAL["body_b"], None, clamp_ground=clamp)
        fel = pt_from_angle(sh, UA, fa[0])
        fha = pt_from_angle(fel, FA, fa[0] + fa[1])
        draw_capsule(d, sh, fel, 8.8, 7.6, PAL["body_b"])
        draw_capsule(d, fel, fha, 7.6, 6.2, PAL["body_b"])
        # Claws on off-hand
        for ca_off in (-16, 0, 16):
            ctip = _wlp(fha, fa[0] + fa[1] + ca_off, 14.0, 0.0)
            draw_capsule(d, fha, ctip, 2.8, 1.0, PAL["blade_l"])

        # Torso with glowing crimson-violet chest core + spiked obsidian pauldrons
        draw_curved_torso(d, hip, sh, torso_deg, PAL["body"], PAL["rim"], r_base=11.0, r_chest_add=4.0)
        chest = ((hip[0] + sh[0] * 2.0) / 3.0 + 3.0, (hip[1] + sh[1] * 2.0) / 3.0)
        d.polygon([
            (chest[0], chest[1] - 11), (chest[0] + 8, chest[1]),
            (chest[0], chest[1] + 11), (chest[0] - 7, chest[1]),
        ], fill=PAL["rune"], outline=PAL["ink"])
        d.ellipse((chest[0] - 3, chest[1] - 4, chest[0] + 3, chest[1] + 4), fill=PAL["blade_hot"])

        # Spiked obsidian pauldron
        pauld = [
            (sh[0] - 18, sh[1] + 4), (sh[0] - 26, sh[1] - 14), (sh[0] - 10, sh[1] - 10),
            (sh[0] - 2, sh[1] - 20), (sh[0] + 8, sh[1] - 8), (sh[0] + 16, sh[1] + 2),
            (sh[0] + 4, sh[1] + 12), (sh[0] - 12, sh[1] + 10),
        ]
        d.polygon(pauld, fill=PAL["horn_d"], outline=PAL["ink"])

        # Neck & horned Chaos Demon head
        draw_capsule(d, sh, (hd[0] - math.sin(tr) * 8, hd[1] + math.cos(tr) * 8), 8.6, 7.6, PAL["body"])
        _draw_demon_head(d, hd, head_tilt)

        # Near leg with crimson shin highlight
        draw_stick_leg(d, hip, nl[0], nl[1], nl[2], THIGH, SHIN, GY, PAL["body"], PAL["wing_l"], clamp_ground=clamp)

        # Near arm & jagged Abyssal Demon Cleaver
        nel = pt_from_angle(sh, UA, na[0])
        nha = pt_from_angle(nel, FA, na[0] + na[1])
        _draw_demon_cleaver(d, nha, cleaver_deg)
        draw_capsule(d, sh, nel, 9.4, 8.0, PAL["body"])
        draw_capsule(d, nel, nha, 8.0, 6.8, PAL["body"])
        draw_capsule(d, nel, nha, 3.0, 2.2, PAL["wing_l"])

        if slash > 0.1:
            _draw_abyssal_slash(img, (sh[0] + 58.0, sh[1] + 10.0), 118.0, slash)
        return img

    # 1. IDLE (8f — menacing breathing & wing hover)
    idle = []
    for i in range(8):
        ph = i / 8.0
        b = math.sin(2 * math.pi * ph)
        idle.append(render(
            (CX - 4, GY - 115 + b * 2.8), 11 + b * 1.8, 5 + b,
            (22, 24 + b * 2, 0), (-22, 10 - b * 1.5, 4),
            (26 + b * 2, 26), (34, 34), -32 + b * 3.0, ph, flap=b * 0.45,
        ))

    # 2. RUN (10f — aggressive predatory demon sprint + wing beat)
    run = []
    for i in range(10):
        ph = i / 10.0
        tau = 2 * math.pi * ph
        c = math.cos(tau)
        s = math.sin(tau)
        bob = -11.5 * math.cos(2 * tau)
        run.append(render(
            (CX - 4 + 3 * math.sin(2 * tau), GY - 114 + bob),
            21.0 + 3.0 * math.cos(2 * tau), 9 + 2.5 * math.sin(2 * tau - 0.5),
            scissor_leg_angles(tau, 38.0, 56.0), scissor_leg_angles(tau + math.pi, 38.0, 56.0),
            (-14 - 24 * c, 40 + 18 * max(0.0, -c)), (28 + 18 * c, 40),
            -22 - 32 * math.cos(tau - 0.35), ph, flap=s * 0.85,
        ))

    # 3. ATTACK (10f — ferocious overhead demonic cleave with blazing abyssal arc!)
    atk_keys = [
        (-4, 0, 12, 4, (22, 24, 0), (-22, 10, 4), (26, 26), (32, 34), -32, 0.0, 0.0),
        (-10, 2, 3, -2, (18, 22, 0), (-26, 12, 6), (98, 36), (40, 32), -98, 0.45, 0.0),
        (-16, 4, -6, -6, (14, 20, 0), (-30, 16, 8), (152, 28), (44, 30), -142, 0.85, 0.0),
        (-6, 0, 14, 4, (28, 26, 0), (-24, 10, 6), (116, 12), (26, 38), -68, 0.25, 0.78),
        (14, 4, 30, 12, (42, 38, 0), (-34, 12, 14), (60, 4), (16, 42), 10, -0.55, 1.10),
        (18, 6, 32, 14, (44, 42, 0), (-36, 14, 16), (34, 8), (18, 40), 34, -0.70, 0.65),
        (14, 5, 25, 10, (38, 36, 0), (-32, 12, 12), (28, 16), (22, 38), 24, -0.35, 0.0),
        (6, 3, 18, 7, (30, 30, 0), (-26, 10, 8), (26, 22), (26, 36), 2, -0.10, 0.0),
        (0, 1, 14, 5, (25, 26, 0), (-24, 10, 6), (26, 25), (30, 35), -18, 0.0, 0.0),
        (-4, 0, 12, 4, (22, 24, 0), (-22, 10, 4), (26, 26), (32, 34), -32, 0.0, 0.0),
    ]
    attack = [
        render((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, cdg, i / 10.0, flap=flp, slash=sl)
        for i, (hx, hy, tor, ht, nl, fl, na, fa, cdg, flp, sl) in enumerate(atk_keys)
    ]

    # 4. DIE (8f — grounded collapse)
    die_keys = [
        (0, 0, 6, (18, 20, 0), (-18, 12, 4), (24, 28), (24, 32), -30, 0.0),
        (-4, 8, -16, (24, 20, 0), (-10, 14, 4), (48, 22), (34, 26), -58, -0.2),
        (-8, 20, -34, (34, 22, -4), (8, 16, 0), (66, 16), (48, 20), -42, -0.4),
        (-10, 38, -52, (46, 24, -8), (26, 18, -4), (76, 12), (60, 14), -22, -0.6),
        (-10, 58, -68, (60, 20, -12), (46, 18, -8), (82, 10), (70, 10), -6, -0.75),
        (-8, 74, -80, (72, 16, -16), (62, 16, -12), (86, 8), (78, 8), 8, -0.85),
        (-6, 82, -86, (82, 12, -20), (76, 12, -16), (90, 6), (84, 6), 14, -0.9),
        (-6, 84, -88, (86, 10, -20), (80, 10, -16), (92, 4), (86, 4), 16, -0.9),
    ]
    die = [
        render((CX + hx, GY - 115 + hy), tor, tor * 0.85, nl, fl, na, fa, cdg, i / 8.0, flap=flp, clamp=True)
        for i, (hx, hy, tor, nl, fl, na, fa, cdg, flp) in enumerate(die_keys)
    ]

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    m_acts = []
    specs = [
        ("idle", 10, True, idle, False),
        ("run", 15, True, run, False),
        ("attack", 18, False, attack, False),
        ("die", 12, False, die, True),
    ]
    sheets_1x: dict[str, list[Image.Image]] = {}
    for act, fps, loop, frs_hi, gp in specs:
        frs = [_downscale_demon(im, scale=sc, ground_pin=gp) for im in frs_hi]
        sheets_1x[act] = frs
        adir = OUT_ROOT / act
        adir.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGBA", (192 * len(frs), 160), (0, 0, 0, 0))
        for idx, fr in enumerate(frs):
            sheet.alpha_composite(fr, (idx * 192, 0))
        sheet.save(adir / f"{act}_sheet_1x.png")
        m_acts.append({
            "action": act,
            "frames": len(frs),
            "fps": fps,
            "loop": loop,
            "frameSize": [192, 160],
            "anchor": [84, 142],
            "sheet": f"{act}/{act}_sheet_1x.png",
        })

    manifest = {
        "pack": "event",
        "unit": "demon",
        "version": "v8_event_demon_ik",
        "art_source": "procedural_order_ik_abyssal_demon",
        "canvas": [192, 160],
        "actions": m_acts,
    }
    (OUT_ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Render review strip + live GIF for visual verification
    bw, bh = 220, 184
    rev = Image.new("RGBA", (4 * (bw + 8) + 8, bh + 38), (18, 14, 24, 255))
    rd = ImageDraw.Draw(rev)
    rd.text((12, 10), "CHAOS EVENT DEMON — IDLE · RUN · ATTACK · DIE (ORIGINAL ABYSSAL FIEND)", fill=(255, 118, 178, 255))
    picks = [("idle", 0), ("run", 2), ("attack", 4), ("die", 7)]
    gy_b = round(142 * (bh / 160))
    for col, (act, fi) in enumerate(picks):
        ox, oy = 8 + col * (bw + 8), 32
        rd.rectangle((ox, oy, ox + bw, oy + bh), fill=(32, 24, 42, 255), outline=(120, 56, 136, 255))
        rd.rectangle((ox + 1, oy + gy_b, ox + bw - 1, oy + bh - 1), fill=(52, 34, 58, 255))
        rev.alpha_composite(sheets_1x[act][fi].resize((bw, bh), Image.Resampling.NEAREST), (ox, oy))
        rd.text((ox + 8, oy + 6), f"{act.upper()} f{fi}", fill=(255, 168, 212, 255))
    rev.save(BRAIN / "event_demon_review.png")

    gframes = []
    seq = sheets_1x["run"] + sheets_1x["attack"]
    for fr in seq:
        im = Image.new("RGBA", (240, 200), (24, 18, 32, 255))
        gd = ImageDraw.Draw(im)
        gd.rectangle((4, 24, 236, 196), fill=(34, 24, 46, 255), outline=(146, 56, 152, 255))
        gd.rectangle((5, 174, 235, 195), fill=(54, 34, 62, 255))
        im.alpha_composite(fr.resize((220, 184), Image.Resampling.NEAREST), (10, 12))
        gd.text((10, 6), "CHAOS DEMON LIVE (RUN + CLEAVE)", fill=(255, 118, 178, 255))
        gframes.append(im.convert("P", palette=Image.ADAPTIVE, colors=256))
    gframes[0].save(BRAIN / "event_demon_live.gif", save_all=True, append_images=gframes[1:], duration=72, loop=0)
    print("[event_demon] Built 4 actions (idle/run/attack/die) + event_demon_review.png + event_demon_live.gif!")


if __name__ == "__main__":
    build_event_demon()
