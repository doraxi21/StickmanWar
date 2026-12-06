"""Upgraded Hi-Bit Pixel Art generator for Stickman Swordwrath (run animation only).

References the jet-black stickman silhouette of animation/black/sword and elevates it
with flat-lineless cel-shaded Swordwrath warrior gear (Corinthian steel helmet crest,
flowing crimson headband & battle sash, steel shoulder pauldron & shin greaves,
slate rim light, and ornate gold-winged broadsword), then pipes the 12 registered
frames through video2dsprite/scripts/finish_frames.py hibit to produce true crisp
Hi-Bit Pixel High Graphics frames, spritesheets, GIFs, contact sheet, and preview.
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
SCRATCH_RAW = ROOT / "drafts" / "test_prototypes" / "out" / "hibit_sword_run_raw"
OUT_DIR = ROOT / "animation" / "test" / "v2_hibit" / "hibit_sword_run"
FINISH_SCRIPT = ROOT / ".agents" / "skills" / "video2dsprite" / "scripts" / "finish_frames.py"

SRC_W = 512
SRC_H = 512
FRAME_COUNT = 12
FPS = 16
PIVOT = (256, 424)

# Flat-lineless 3-tone studio palette (designed for finish_frames.py hibit quantization)
INK_DARK = (15, 19, 26, 255)
INK_BACK = (33, 40, 52, 255)
INK_RIM = (92, 110, 134, 255)

STEEL_DARK = (54, 66, 82, 255)
STEEL_MID = (114, 132, 154, 255)
STEEL_LIGHT = (206, 220, 236, 255)
STEEL_BRIGHT = (240, 246, 252, 255)

GOLD_DARK = (146, 94, 20, 255)
GOLD_MID = (224, 166, 44, 255)
GOLD_LIGHT = (252, 224, 124, 255)

CRIMSON_DARK = (116, 20, 26, 255)
CRIMSON_MID = (196, 36, 42, 255)
CRIMSON_LIGHT = (232, 74, 68, 255)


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
    max_r = (l1 + l2) * 0.995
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
    poly = [
        (x0 + nx * r0, y0 + ny * r0),
        (x1 + nx * r1, y1 + ny * r1),
        (x1 - nx * r1, y1 - ny * r1),
        (x0 - nx * r0, y0 - ny * r0),
    ]
    draw.polygon(poly, fill=color)
    draw.ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=color)
    draw.ellipse((x1 - r1, y1 - r1, x1 + r1, y1 + r1), fill=color)


def foot_trajectory(phase: float) -> tuple[float, float, float]:
    p = phase % 1.0
    stride = 78.0
    if p < 0.44:
        u = p / 0.44
        fx = stride * (1.0 - 2.0 * u)
        if u < 0.14:
            fy = -2.0 * (1.0 - u / 0.14)
            ang = -0.25 * (1.0 - u / 0.14)
        elif u > 0.80:
            v = (u - 0.80) / 0.20
            fy = -5.0 * (v * v)
            ang = 0.56 * v
        else:
            fy = 0.0
            ang = 0.0
    else:
        u = (p - 0.44) / 0.56
        ease = 0.5 - 0.5 * math.cos(math.pi * u)
        fx = -stride + 2.0 * stride * ease
        lift = math.sin(math.pi * (u ** 0.82))
        fy = -64.0 * lift - 5.0 * (1.0 - u)
        ang = 0.56 * (1.0 - u) - 0.25 * u + 0.34 * math.sin(math.pi * u)
    return fx, fy, ang


def draw_leg_armored(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    phase: float,
    is_front: bool,
) -> None:
    ground_y = float(PIVOT[1])
    fx_off, fy_off, foot_ang = foot_trajectory(phase)
    ankle_target = (PIVOT[0] + fx_off, ground_y - 10.0 + fy_off)
    knee, ankle = solve_ik_2bone(hip, ankle_target, 58.0, 58.0, bend_dir=-1.0)

    body_col = INK_DARK if is_front else INK_BACK
    greave_main = STEEL_MID if is_front else STEEL_DARK
    greave_hi = STEEL_LIGHT if is_front else STEEL_MID

    # Thigh & rim
    draw_capsule(draw, hip, knee, 12.0, 9.5, body_col)
    if is_front:
        draw_capsule(draw, (hip[0] + 4, hip[1] - 2), (knee[0] + 4, knee[1] - 2), 3.6, 2.8, INK_RIM)

    # Shin base
    draw_capsule(draw, knee, ankle, 9.2, 7.2, body_col)

    # Angular steel shin greave plate along front of shin
    dx, dy = ankle[0] - knee[0], ankle[1] - knee[1]
    d = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / d, dy / d
    nx, ny = uy, -ux  # points forward (+x for downward shin)
    p_top = (knee[0] + ux * 4, knee[1] + uy * 4)
    p_bot = (ankle[0] - ux * 6, ankle[1] - uy * 6)
    greave_poly = [
        (p_top[0] + nx * 11.5, p_top[1] + ny * 11.5),
        (p_bot[0] + nx * 9.0, p_bot[1] + ny * 9.0),
        (p_bot[0] - nx * 4.5, p_bot[1] - ny * 4.5),
        (p_top[0] - nx * 4.0, p_top[1] - ny * 4.0),
    ]
    draw.polygon(greave_poly, fill=greave_main)
    greave_edge = [
        (p_top[0] + nx * 11.5, p_top[1] + ny * 11.5),
        (p_bot[0] + nx * 9.0, p_bot[1] + ny * 9.0),
        (p_bot[0] + nx * 3.5, p_bot[1] + ny * 3.5),
        (p_top[0] + nx * 5.0, p_top[1] + ny * 5.0),
    ]
    draw.polygon(greave_edge, fill=greave_hi)

    # Articulated warrior boot
    toe = (
        ankle[0] + math.cos(foot_ang) * 23.0,
        min(ground_y - 5.0, ankle[1] + math.sin(foot_ang) * 23.0 + 3.0),
    )
    draw_capsule(draw, ankle, toe, 7.8, 6.2, body_col)


def draw_flowing_sash(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    phase: float,
) -> None:
    """Flowing crimson battle waist sash trailing dynamically behind the hips."""
    tau = 2.0 * math.pi * phase
    segs = 10
    top_pts: list[tuple[float, float]] = []
    bot_pts: list[tuple[float, float]] = []
    for i in range(segs + 1):
        u = i / segs
        x = hip[0] - 8.0 - u * 102.0
        wave = math.sin(tau * 2.0 - u * 4.2) * (6.0 + 13.0 * u)
        y_center = hip[1] + 6.0 + 18.0 * u + wave
        half_h = 10.5 + 7.0 * math.sin(u * math.pi * 0.85) - 6.0 * (u ** 1.6)
        top_pts.append((x, y_center - half_h))
        bot_pts.append((x, y_center + half_h))
    draw.polygon(top_pts + list(reversed(bot_pts)), fill=CRIMSON_DARK)
    # Lit upper crimson fold
    mid_pts = [((t[0] + b[0]) * 0.5, (t[1] + b[1]) * 0.5 + 2.0) for t, b in zip(top_pts, bot_pts)]
    draw.polygon(top_pts + list(reversed(mid_pts)), fill=CRIMSON_MID)


def draw_ribbon(
    draw: ImageDraw.ImageDraw,
    anchor: tuple[float, float],
    phase: float,
) -> None:
    tau = 2.0 * math.pi * phase
    for length, y_off, shift, col, w0 in [
        (68.0, 5.0, 0.0, CRIMSON_DARK, 5.6),
        (86.0, -3.0, 1.0, CRIMSON_MID, 6.4),
    ]:
        segs = 9
        pts = []
        for i in range(segs + 1):
            u = i / segs
            x = anchor[0] - u * length
            wave = math.sin(tau * 2.0 - u * 4.5 + shift) * (5.0 + 11.0 * u)
            y = anchor[1] + y_off - 8.0 * u + wave
            pts.append((x, y))
        for i in range(segs):
            u0, u1 = i / segs, (i + 1) / segs
            draw_capsule(draw, pts[i], pts[i + 1], w0 * (1.0 - 0.65 * u0), w0 * (1.0 - 0.65 * u1), col)


def draw_corinthian_helmet(draw: ImageDraw.ImageDraw, head: tuple[float, float], tilt: float) -> None:
    """Crisp flat-cel Corinthian steel helmet & crest matching our Swordwrath Master."""
    hx, hy = head
    ca, sa = math.cos(tilt), math.sin(tilt)

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hx + lx * ca - ly * sa, hy + lx * sa + ly * ca)

    # Helmet plume / angular metal crest on top
    crest_dark = [lp(-26, -24), lp(-10, -48), lp(20, -48), lp(32, -32), lp(18, -22), lp(-18, -18)]
    draw.polygon(crest_dark, fill=STEEL_DARK)
    crest_mid = [lp(-22, -26), lp(-8, -44), lp(18, -44), lp(26, -34), lp(12, -26), lp(-16, -22)]
    draw.polygon(crest_mid, fill=STEEL_MID)
    crest_hi = [lp(-10, -44), lp(18, -44), lp(22, -39), lp(-6, -38)]
    draw.polygon(crest_hi, fill=STEEL_LIGHT)

    # Helmet dome
    dome = [lp(-31, 4), lp(-28, -18), lp(-12, -30), lp(14, -29), lp(30, -14), lp(28, 2), lp(10, -6), lp(-14, -2)]
    draw.polygon(dome, fill=STEEL_MID)
    dome_hi = [lp(-16, -26), lp(12, -27), lp(26, -15), lp(12, -14), lp(-12, -16)]
    draw.polygon(dome_hi, fill=STEEL_LIGHT)

    # Angular cheek guard framing jet-black face silhouette
    cheek = [lp(-14, -4), lp(2, -10), lp(14, 4), lp(6, 24), lp(-8, 16)]
    draw.polygon(cheek, fill=STEEL_DARK)
    cheek_hi = [lp(-6, -4), lp(3, -8), lp(10, 4), lp(5, 19), lp(-2, 12)]
    draw.polygon(cheek_hi, fill=STEEL_MID)

    # Forward visor nose beak
    visor = [lp(20, -16), lp(34, -8), lp(28, 8), lp(18, -2)]
    draw.polygon(visor, fill=STEEL_LIGHT)


def draw_sword(draw: ImageDraw.ImageDraw, hand: tuple[float, float], angle_rad: float) -> None:
    """Gleaming flat-cel broadsword with ornate gold winged crossguard."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    nx, ny = -sa, ca

    def lp(lx: float, ly: float) -> tuple[float, float]:
        return (hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)

    # Steel blade (lower shadow + upper bright bevel)
    draw.polygon([lp(6, 0), lp(146, 0), lp(112, 8.5), lp(6, 10.5)], fill=STEEL_MID)
    draw.polygon([lp(6, -10.5), lp(112, -8.5), lp(146, 0), lp(6, 0)], fill=STEEL_BRIGHT)
    draw.polygon([lp(10, -2.5), lp(96, -1.5), lp(96, 2.5), lp(10, 3.0)], fill=STEEL_DARK)

    # Handle & pommel
    draw.polygon([lp(-28, -5.0), lp(5, -5.0), lp(5, 5.0), lp(-28, 5.0)], fill=CRIMSON_DARK)
    draw.polygon([lp(-38, 0), lp(-30, -8.5), lp(-22, -5.5), lp(-22, 5.5), lp(-30, 8.5)], fill=GOLD_MID)
    draw.polygon([lp(-36, 0), lp(-30, -6.0), lp(-25, -3.0), lp(-25, 0)], fill=GOLD_LIGHT)

    # Winged golden crossguard
    draw.polygon(
        [lp(2, -24), lp(14, -19), lp(10, 0), lp(14, 19), lp(2, 24), lp(-4, 16), lp(-2, 0), lp(-4, -16)],
        fill=GOLD_DARK,
    )
    draw.polygon(
        [lp(3, -21), lp(11, -17), lp(8, 0), lp(11, 17), lp(3, 21), lp(-1, 14), lp(0, 0), lp(-1, -14)],
        fill=GOLD_MID,
    )
    draw.polygon([lp(4, -18), lp(9, -14), lp(7, -2), lp(2, -4)], fill=GOLD_LIGHT)


def render_raw_frame(idx: int) -> Image.Image:
    phase = idx / FRAME_COUNT
    tau = 2.0 * math.pi * phase
    img = Image.new("RGBA", (SRC_W, SRC_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    bob = -15.0 * math.cos(2.0 * tau - 0.75)
    hip = (PIVOT[0] - 6.0 + 4.5 * math.sin(2.0 * tau), 314.0 + bob)

    lean = math.radians(32.0 + 3.5 * math.sin(2.0 * tau - 0.4))
    torso_len = 82.0
    shoulder = (hip[0] + math.sin(lean) * torso_len, hip[1] - math.cos(lean) * torso_len)
    mid = ((hip[0] + shoulder[0]) * 0.5 + 6.0, (hip[1] + shoulder[1]) * 0.5 - 3.0)

    head_r = 28.0
    head = (
        shoulder[0] + math.sin(lean) * 30.0 + 4.0,
        shoulder[1] - math.cos(lean) * 30.0 + 2.5 * math.sin(2.0 * tau - 1.3),
    )

    # 1. Back sash & far leg & far arm
    draw_flowing_sash(draw, hip, phase)
    draw_leg_armored(draw, hip, phase + 0.5, is_front=False)

    arm_sw = math.cos(tau)
    far_target = (
        shoulder[0] + 34.0 + 30.0 * arm_sw,
        shoulder[1] + 24.0 - 16.0 * arm_sw + 5.0 * math.sin(2.0 * tau),
    )
    far_el, far_ha = solve_ik_2bone(shoulder, far_target, 38.0, 36.0, bend_dir=1.0)
    draw_capsule(draw, shoulder, far_el, 8.6, 7.2, INK_BACK)
    draw_capsule(draw, far_el, far_ha, 7.2, 6.8, INK_BACK)

    # 2. Trailing crimson helmet ribbon
    draw_ribbon(draw, (head[0] - 24.0, head[1] - 4.0), phase)

    # 3. Athletic torso with rim-light & crimson waist belt
    for i in range(10):
        t0, t1 = i / 10, (i + 1) / 10
        def bpt(t: float) -> tuple[float, float]:
            iv = 1.0 - t
            return (
                iv * iv * hip[0] + 2 * iv * t * mid[0] + t * t * shoulder[0],
                iv * iv * hip[1] + 2 * iv * t * mid[1] + t * t * shoulder[1],
            )
        p0, p1 = bpt(t0), bpt(t1)
        r0 = 11.5 + 4.5 * math.sin(t0 * math.pi * 0.85) + 2.0 * t0
        r1 = 11.5 + 4.5 * math.sin(t1 * math.pi * 0.85) + 2.0 * t1
        draw_capsule(draw, p0, p1, r0, r1, INK_DARK)
        # Cool slate rim highlight along back/upper spine
        draw_capsule(draw, (p0[0] - r0 * 0.55, p0[1] - 2), (p1[0] - r1 * 0.55, p1[1] - 2), 3.0, 2.8, INK_RIM)

    # Crimson belt wrap at waist
    draw_capsule(draw, (hip[0] - 10, hip[1] - 6), (hip[0] + 13, hip[1] - 2), 6.2, 5.8, CRIMSON_MID)

    # Neck & head + Corinthian steel helmet
    draw_capsule(draw, shoulder, (head[0] - 4, head[1] + 12), 9.0, 8.0, INK_DARK)
    draw.ellipse((head[0] - head_r, head[1] - head_r, head[0] + head_r, head[1] + head_r), fill=INK_DARK)
    draw_corinthian_helmet(draw, head, math.radians(10.0 + 2.5 * math.sin(2.0 * tau)))

    # 4. Near armored leg
    draw_leg_armored(draw, hip, phase, is_front=True)

    # 5. Near sword arm + broadsword (heroic forward-angled low combat carry like Swordwrath Master!)
    sw_p = -math.cos(tau)
    near_target = (
        shoulder[0] - 32.0 + 15.0 * sw_p,
        shoulder[1] + 40.0 + 6.0 * math.sin(tau),
    )
    near_el, near_ha = solve_ik_2bone(shoulder, near_target, 38.0, 36.0, bend_dir=1.0)

    # Broadsword points forward-down cleanly past the front thigh (matching Master Concept & dynamic sprint!)
    sword_ang = math.radians(16.0 + 7.5 * math.sin(tau - 0.5))
    draw_sword(draw, near_ha, sword_ang)

    draw_capsule(draw, shoulder, near_el, 9.2, 7.8, INK_DARK)
    draw_capsule(draw, near_el, near_ha, 7.8, 7.2, INK_DARK)
    draw_capsule(draw, (shoulder[0] - 4, shoulder[1] - 2), (near_el[0] - 4, near_el[1] - 2), 2.8, 2.2, INK_RIM)

    # Angular steel shoulder pauldron
    sx, sy = shoulder
    pauldron = [(sx - 20, sy - 6), (sx - 4, sy - 18), (sx + 16, sy - 8), (sx + 10, sy + 10), (sx - 12, sy + 8)]
    draw.polygon(pauldron, fill=STEEL_DARK)
    pauldron_hi = [(sx - 15, sy - 6), (sx - 3, sy - 15), (sx + 12, sy - 7), (sx + 4, sy + 1), (sx - 8, sy + 0)]
    draw.polygon(pauldron_hi, fill=STEEL_MID)
    draw.polygon([(sx - 10, sy - 10), (sx - 3, sy - 15), (sx + 8, sy - 8), (sx - 2, sy - 6)], fill=STEEL_LIGHT)

    return img


def make_contact_and_gif(hibit_dir: Path) -> None:
    frames_1x = sorted((hibit_dir / "frames").glob("*.png"))
    frames_2x = sorted((hibit_dir / "frames-2x").glob("*.png"))
    imgs_1x = [Image.open(p).convert("RGBA") for p in frames_1x]
    imgs_2x = [Image.open(p).convert("RGBA") for p in frames_2x] if frames_2x else imgs_1x

    # Horizontal sheets (1x and 2x nearest)
    w1, h1 = imgs_1x[0].size
    sheet_1x = Image.new("RGBA", (w1 * len(imgs_1x), h1), (0, 0, 0, 0))
    for i, im in enumerate(imgs_1x):
        sheet_1x.paste(im, (i * w1, 0))
    sheet_1x.save(hibit_dir / "run_sheet_1x.png")

    w2, h2 = imgs_2x[0].size
    sheet_2x = Image.new("RGBA", (w2 * len(imgs_2x), h2), (0, 0, 0, 0))
    for i, im in enumerate(imgs_2x):
        sheet_2x.paste(im, (i * w2, 0))
    sheet_2x.save(hibit_dir / "run_sheet_2x.png")

    # Crisp 3x nearest-neighbor GIF for easy viewing
    gif_frames = []
    for im in imgs_1x:
        up = im.resize((w1 * 3, h1 * 3), Image.Resampling.NEAREST)
        alpha = up.getchannel("A")
        p_im = up.convert("RGB").quantize(colors=32, method=Image.Quantize.MEDIANCUT)
        mask = Image.eval(alpha, lambda a: 255 if a < 128 else 0)
        p_im.paste(255, mask)
        gif_frames.append(p_im)
    gif_frames[0].save(
        hibit_dir / "run_3x.gif",
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000 / FPS)),
        loop=0,
        transparency=255,
        disposal=2,
    )

    # Contact sheet at 2x nearest on both light & dark grass/night cards
    cols, rows = 4, 3
    cw, ch = max(180, w2 + 24), max(180, h2 + 24)
    pad = 12
    contact = Image.new("RGBA", (cols * cw + pad * 2, rows * ch + pad * 2 + 34), (20, 26, 36, 255))
    d = ImageDraw.Draw(contact)
    d.text((pad, 9), f"HI-BIT SWORDWRATH RUN (12 frames @ {FPS} FPS | 1x={w1}x{h1} | 2x={w2}x{h2} | nearest-neighbor)", fill=(242, 232, 200, 255))
    for i, im in enumerate(imgs_2x):
        r, c = divmod(i, cols)
        ox, oy = pad + c * cw, pad + 34 + r * ch
        bg = (74, 152, 86, 255) if r == 0 else (218, 174, 96, 255) if r == 1 else (190, 234, 240, 255)
        d.rectangle((ox + 2, oy + 2, ox + cw - 2, oy + ch - 2), fill=bg, outline=(18, 22, 30, 255))
        contact.alpha_composite(im, (ox + (cw - w2) // 2, oy + ch - h2 - 10))
        d.text((ox + 8, oy + 6), f"f{i:02d}", fill=(14, 18, 24, 255))
    contact.save(hibit_dir / "contact.png")

    html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Hi-Bit Swordwrath Run — Preview</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:#11161f; color:#edf2f8; display:grid; place-items:center; min-height:100vh; }}
  .wrap {{ width:min(960px, 95vw); background:#19212e; border:2px solid #303d52; border-radius:10px; padding:18px; }}
  h1 {{ margin:0 0 6px; font-size:20px; }}
  p {{ margin:0 0 12px; color:#9eb0c7; font-size:13px; }}
  canvas {{ display:block; width:100%; height:420px; image-rendering:pixelated; border:2px solid #2e3b4e; border-radius:6px; }}
  .bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:12px; font-size:13px; }}
  button, select {{ background:#263246; color:#fff; border:1px solid #435675; padding:6px 12px; border-radius:5px; cursor:pointer; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Swordwrath Run — 2D Hi-Bit Pixel High Graphics (12 frames)</h1>
  <p>1x native: {w1}×{h1} px · 2x: {w2}×{h2} px · Palette-locked + temporal hysteresis (finish_frames.py hibit) · Nearest-neighbor rendering</p>
  <canvas id="cv" width="640" height="300"></canvas>
  <div class="bar">
    <button id="play">Tạm dừng</button>
    <button id="prev">◀</button>
    <button id="next">▶</button>
    <label>FPS: <input id="fps" type="range" min="4" max="24" value="{FPS}"><span id="fv">{FPS}</span></label>
    <label>Zoom:
      <select id="zoom"><option value="1">1× (Game size)</option><option value="2" selected>2× (Hi-Bit crisp)</option><option value="3">3× (Inspect)</option></select>
    </label>
    <label>Map:
      <select id="mapSel">
        <option value="../hibit_maps/01_moonlit_meadow/plate.png">01 Moonlit Meadow</option>
        <option value="../hibit_maps/02_sunset_desert/plate.png">02 Sunset Desert</option>
        <option value="../hibit_maps/03_frost_night/plate.png">03 Frost Night</option>
        <option value="../hibit_maps/04_pale_bastion/plate.png">04 Pale Bastion</option>
      </select>
    </label>
    <label><input id="flip" type="checkbox"> flipX</label>
    <span id="fi" style="margin-left:auto;color:#f5c542">f00 / 12</span>
  </div>
</div>
<script>
const W1 = {w1}, H1 = {h1}, N = {FRAME_COUNT};
const sheet = new Image(); sheet.src = 'run_sheet_1x.png';
const mapImg = new Image(); mapImg.src = '../hibit_maps/01_moonlit_meadow/plate.png';
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
ctx.imageSmoothingEnabled = false;
let playing = true, fps = {FPS}, frame = 0, acc = 0, last = performance.now(), x = 180;
document.getElementById('play').onclick = e => {{ playing = !playing; e.target.textContent = playing ? 'Tạm dừng' : 'Phát'; }};
document.getElementById('prev').onclick = () => {{ playing = false; frame = (frame - 1 + N) % N; }};
document.getElementById('next').onclick = () => {{ playing = false; frame = (frame + 1) % N; }};
document.getElementById('fps').oninput = e => {{ fps = Number(e.target.value); document.getElementById('fv').textContent = fps; }};
document.getElementById('mapSel').onchange = e => {{ mapImg.src = e.target.value; }};
const zoomSel = document.getElementById('zoom'), flipCb = document.getElementById('flip'), fi = document.getElementById('fi');

function loop(now) {{
  const dt = Math.min((now - last)/1000, 0.1); last = now;
  if (playing) {{
    acc += dt;
    while (acc >= 1/fps) {{ acc -= 1/fps; frame = (frame + 1) % N; }}
    x += (flipCb.checked ? -130 : 130) * dt;
    if (x > 700) x = -60;
    if (x < -60) x = 700;
  }}
  ctx.imageSmoothingEnabled = false;
  if (mapImg.complete && mapImg.naturalWidth) ctx.drawImage(mapImg, 0, 0, 640, 360, 0, -40, 640, 360);
  else {{ ctx.fillStyle = '#203040'; ctx.fillRect(0, 0, 640, 300); }}
  const z = Number(zoomSel.value);
  if (sheet.complete && sheet.naturalWidth) {{
    const gy = 252;
    ctx.fillStyle = 'rgba(0,0,0,0.32)';
    ctx.beginPath(); ctx.ellipse(Math.round(x), gy, 18*z, 4*z, 0, 0, Math.PI*2); ctx.fill();
    ctx.save();
    ctx.translate(Math.round(x), gy);
    if (flipCb.checked) ctx.scale(-1, 1);
    ctx.drawImage(sheet, frame * W1, 0, W1, H1, Math.round(-W1 * z / 2), Math.round(-H1 * z + 4 * z), W1 * z, H1 * z);
    ctx.restore();
  }}
  fi.textContent = `f${{String(frame).padStart(2,'0')}} / ${{N}}`;
  requestAnimationFrame(loop);
}}
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    (hibit_dir / "preview.html").write_text(html, encoding="utf-8")


def main() -> None:
    if SCRATCH_RAW.exists():
        shutil.rmtree(SCRATCH_RAW)
    SCRATCH_RAW.mkdir(parents=True, exist_ok=True)
    for i in range(FRAME_COUNT):
        render_raw_frame(i).save(SCRATCH_RAW / f"run_{i:02d}.png")

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)

    cmd = [
        sys.executable,
        str(FINISH_SCRIPT),
        "hibit",
        "--frames",
        str(SCRATCH_RAW),
        "--output-dir",
        str(OUT_DIR),
        "--target-height",
        "80",
        "--colors",
        "16",
        "--outline",
        "#0b0f17",
        "--loop-policy",
        "cycle",
        "--display-sizes",
        "1x,2x",
        "--character",
        "swordwrath",
        "--clip",
        "run",
        "--role",
        "hero",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    print(res.stdout.strip())
    if res.returncode not in (0, 4):
        print(res.stderr, file=sys.stderr)
        sys.exit(res.returncode)

    make_contact_and_gif(OUT_DIR)
    print(f"Finished Hi-Bit Swordwrath run -> {OUT_DIR}")


if __name__ == "__main__":
    main()
