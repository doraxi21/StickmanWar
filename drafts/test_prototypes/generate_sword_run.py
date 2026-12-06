"""Standalone generator for a brand-new 2D side-view sword unit run animation.

Outputs frames, horizontal spritesheet, looping GIF, contact sheet, metadata,
and an interactive HTML preview into animation/test/sword_run_new/.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "animation" / "test" / "v1_vector" / "sword_run_new"

CANVAS_W = 400
CANVAS_H = 400
SS = 4  # 4x supersampling for crisp vector-like edges
FRAME_COUNT = 12
FPS = 16
PIVOT = (200, 330)  # Foot-ground baseline center

# Self-contained palette for this sword run prototype
COL_BODY_FRONT = (12, 14, 18, 255)
COL_BODY_BACK = (36, 41, 50, 255)
COL_BODY_HIGHLIGHT = (58, 65, 78, 255)
COL_BLADE_DARK = (72, 81, 96, 255)
COL_BLADE_MID = (156, 168, 184, 255)
COL_BLADE_EDGE = (232, 238, 246, 255)
COL_BLADE_OUTLINE = (18, 21, 27, 255)
COL_GOLD_MAIN = (212, 158, 56, 255)
COL_GOLD_DARK = (138, 94, 26, 255)
COL_GOLD_SHINE = (247, 219, 134, 255)
COL_GRIP = (30, 24, 22, 255)
COL_SCARF = (196, 42, 42, 255)
COL_SCARF_DARK = (128, 22, 26, 255)


def spt(x: float, y: float) -> tuple[float, float]:
    return (x * SS, y * SS)


def solve_ik_2bone(
    root: tuple[float, float],
    target: tuple[float, float],
    l1: float,
    l2: float,
    bend_dir: float = 1.0,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Analytical 2-bone IK solver in 2D.

    bend_dir = +1 bends knee forward (+x for downward leg); -1 bends elbow backward.
    """
    rx, ry = root
    tx, ty = target
    dx = tx - rx
    dy = ty - ry
    dist = math.hypot(dx, dy)
    max_reach = (l1 + l2) * 0.995
    min_reach = abs(l1 - l2) + 1.0
    if dist < 1e-5:
        dx, dy, dist = 0.0, 1.0, 1.0
    clamped = max(min_reach, min(max_reach, dist))
    ux, uy = dx / dist, dy / dist
    tx = rx + ux * clamped
    ty = ry + uy * clamped

    cos_a = (l1 * l1 + clamped * clamped - l2 * l2) / (2.0 * l1 * clamped)
    cos_a = max(-1.0, min(1.0, cos_a))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))

    # Perpendicular vector pointing forward/right when limb points downward
    px, py = -uy * bend_dir, ux * bend_dir
    jx = rx + (ux * cos_a + px * sin_a) * l1
    jy = ry + (uy * cos_a + py * sin_a) * l1
    return (jx, jy), (tx, ty)


def draw_capsule(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    r0: float,
    r1: float,
    color: tuple[int, int, int, int],
) -> None:
    """Draw a smooth tapered capsule segment between two points."""
    x0, y0 = spt(*p0)
    x1, y1 = spt(*p1)
    sr0, sr1 = r0 * SS, r1 * SS
    dx = x1 - x0
    dy = y1 - y0
    dist = math.hypot(dx, dy)
    if dist < 1e-4:
        draw.ellipse((x0 - sr0, y0 - sr0, x0 + sr0, y0 + sr0), fill=color)
        return
    nx, ny = -dy / dist, dx / dist
    poly = [
        (x0 + nx * sr0, y0 + ny * sr0),
        (x1 + nx * sr1, y1 + ny * sr1),
        (x1 - nx * sr1, y1 - ny * sr1),
        (x0 - nx * sr0, y0 - ny * sr0),
    ]
    draw.polygon(poly, fill=color)
    draw.ellipse((x0 - sr0, y0 - sr0, x0 + sr0, y0 + sr0), fill=color)
    draw.ellipse((x1 - sr1, y1 - sr1, x1 + sr1, y1 + sr1), fill=color)


def draw_curved_torso(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    mid: tuple[float, float],
    shoulder: tuple[float, float],
    color: tuple[int, int, int, int],
) -> None:
    """Draw an athletic slightly arched stickman torso from hip -> mid -> shoulder."""
    steps = 10
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        inv = 1.0 - t
        x = inv * inv * hip[0] + 2 * inv * t * mid[0] + t * t * shoulder[0]
        y = inv * inv * hip[1] + 2 * inv * t * mid[1] + t * t * shoulder[1]
        pts.append((x, y))
    for i in range(steps):
        t0 = i / steps
        t1 = (i + 1) / steps
        # Slightly wider at upper chest, trim at waist
        r0 = 8.2 + 2.6 * math.sin(t0 * math.pi * 0.85) + 1.2 * t0
        r1 = 8.2 + 2.6 * math.sin(t1 * math.pi * 0.85) + 1.2 * t1
        draw_capsule(draw, pts[i], pts[i + 1], r0, r1, color)


def foot_trajectory(phase: float) -> tuple[float, float, float]:
    """Compute (foot_x_offset, foot_y_from_ground, foot_angle_rad) for a sprint cycle.

    phase in [0, 1):
      0.00 - 0.44: stance phase (foot contacts ground ahead, sweeps back under hip, pushes off)
      0.44 - 1.00: swing phase (heel flicks up behind, knee drives forward, extends to strike)
    """
    p = phase % 1.0
    stride_half = 58.0
    if p < 0.44:
        u = p / 0.44
        # Smooth ground sweep from front strike (+stride) to rear push-off (-stride)
        fx = stride_half * (1.0 - 2.0 * u)
        # Clean planted foot through stance; subtle heel-strike and toe push-off
        if u < 0.14:
            fy = -2.0 * (1.0 - u / 0.14)
            ang = -0.26 * (1.0 - u / 0.14)
        elif u > 0.80:
            v = (u - 0.80) / 0.20
            fy = -4.0 * (v * v)
            ang = 0.58 * v
        else:
            fy = 0.0
            ang = 0.0
    else:
        u = (p - 0.44) / 0.56
        ease = 0.5 - 0.5 * math.cos(math.pi * u)
        fx = -stride_half + 2.0 * stride_half * ease
        lift = math.sin(math.pi * (u ** 0.82))
        fy = -48.0 * lift - 4.0 * (1.0 - u)
        ang = 0.58 * (1.0 - u) - 0.26 * u + 0.34 * math.sin(math.pi * u)
    return fx, fy, ang


def draw_leg(
    draw: ImageDraw.ImageDraw,
    hip: tuple[float, float],
    phase: float,
    color: tuple[int, int, int, int],
) -> None:
    ground_y = float(PIVOT[1])
    fx_off, fy_off, foot_ang = foot_trajectory(phase)
    ankle_target = (PIVOT[0] + fx_off, ground_y - 7.0 + fy_off)
    # Thigh = 43, shin = 43, knee bends forward (+1)
    knee, ankle = solve_ik_2bone(hip, ankle_target, 43.0, 43.0, bend_dir=-1.0)
    draw_capsule(draw, hip, knee, 7.6, 6.2, color)
    draw_capsule(draw, knee, ankle, 6.0, 4.9, color)

    # Articulated foot pointing forward along foot_ang
    foot_len = 16.5
    toe = (
        ankle[0] + math.cos(foot_ang) * foot_len,
        min(ground_y - 3.5, ankle[1] + math.sin(foot_ang) * foot_len + 2.0),
    )
    draw_capsule(draw, ankle, toe, 5.2, 4.4, color)


def draw_sword(
    draw: ImageDraw.ImageDraw,
    hand: tuple[float, float],
    angle_rad: float,
) -> None:
    """Draw a crisp stylized tapered steel sword with gold crossguard & pommel."""
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    nx, ny = -sa, ca  # perpendicular

    def local(lx: float, ly: float) -> tuple[float, float]:
        return spt(hand[0] + lx * ca + ly * nx, hand[1] + lx * sa + ly * ny)

    # Blade length = 104, grip extends back -24
    # Outer dark outline for blade crispness on bright skies
    blade_outer = [
        local(4, -5.8),
        local(78, -4.4),
        local(106, 0.0),
        local(78, 4.4),
        local(4, 5.8),
    ]
    draw.polygon(blade_outer, fill=COL_BLADE_OUTLINE)

    # Upper steel bevel (bright)
    blade_top = [
        local(5, -4.0),
        local(77, -2.8),
        local(102, 0.0),
        local(5, 0.0),
    ]
    draw.polygon(blade_top, fill=COL_BLADE_EDGE)

    # Lower steel bevel (shaded)
    blade_bot = [
        local(5, 0.0),
        local(102, 0.0),
        local(77, 2.8),
        local(5, 4.0),
    ]
    draw.polygon(blade_bot, fill=COL_BLADE_MID)

    # Central fuller groove
    fuller = [local(9, -0.9), local(68, -0.5), local(68, 0.9), local(9, 1.1)]
    draw.polygon(fuller, fill=COL_BLADE_DARK)

    # Handle / grip
    grip_poly = [
        local(-20, -3.4),
        local(3, -3.4),
        local(3, 3.4),
        local(-20, 3.4),
    ]
    draw.polygon(grip_poly, fill=COL_GRIP)

    # Pommel
    pommel_poly = [
        local(-27, 0.0),
        local(-22, -5.8),
        local(-16, -4.2),
        local(-16, 4.2),
        local(-22, 5.8),
    ]
    draw.polygon(pommel_poly, fill=COL_GOLD_DARK)
    pommel_in = [
        local(-25, 0.0),
        local(-21.5, -4.0),
        local(-17.5, -2.8),
        local(-17.5, 2.8),
        local(-21.5, 4.0),
    ]
    draw.polygon(pommel_in, fill=COL_GOLD_MAIN)

    # Crossguard (winged classic sword guard)
    guard_dark = [
        local(1, -15.5),
        local(8.5, -13.0),
        local(7.0, 0.0),
        local(8.5, 13.0),
        local(1, 15.5),
        local(-2.5, 11.5),
        local(-1.5, 0.0),
        local(-2.5, -11.5),
    ]
    draw.polygon(guard_dark, fill=COL_GOLD_DARK)
    guard_main = [
        local(2, -13.5),
        local(6.8, -11.5),
        local(5.5, 0.0),
        local(6.8, 11.5),
        local(2, 13.5),
        local(-0.8, 10.0),
        local(0.0, 0.0),
        local(-0.8, -10.0),
    ]
    draw.polygon(guard_main, fill=COL_GOLD_MAIN)
    guard_shine = [local(2.5, -11.0), local(5.3, -9.5), local(4.2, -1.5), local(1.8, -2.5)]
    draw.polygon(guard_shine, fill=COL_GOLD_SHINE)


def draw_headband_tails(
    draw: ImageDraw.ImageDraw,
    anchor: tuple[float, float],
    phase: float,
) -> None:
    """Draw a sleek dynamic crimson warrior headband ribbon trailing in the wind."""
    tau = 2.0 * math.pi * phase
    for idx, (length, y_off, phase_shift, col, w0) in enumerate(
        [
            (38.0, 1.5, 0.0, COL_SCARF_DARK, 3.6),
            (46.0, -1.5, 0.9, COL_SCARF, 4.2),
        ]
    ):
        segs = 8
        pts: list[tuple[float, float]] = []
        for i in range(segs + 1):
            u = i / segs
            x = anchor[0] - u * length
            wave = math.sin(tau * 2.0 - u * 4.2 + phase_shift) * (3.0 + 7.5 * u)
            y = anchor[1] + y_off - 4.0 * u + wave
            pts.append((x, y))
        for i in range(segs):
            u0 = i / segs
            u1 = (i + 1) / segs
            r0 = w0 * (1.0 - 0.65 * u0)
            r1 = w0 * (1.0 - 0.65 * u1)
            draw_capsule(draw, pts[i], pts[i + 1], r0, r1, col)


def render_frame(frame_idx: int) -> Image.Image:
    phase = frame_idx / FRAME_COUNT
    tau = 2.0 * math.pi * phase

    img = Image.new("RGBA", (CANVAS_W * SS, CANVAS_H * SS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Double-frequency vertical bobbing: lowest at down pose (phase 0.12 & 0.62),
    # highest at airborne push-off (phase 0.37 & 0.87).
    bob = -11.0 * math.cos(2.0 * tau - 0.75)
    hip_x = PIVOT[0] - 4.0 + 3.5 * math.sin(2.0 * tau)
    hip_y = 250.0 + bob
    hip = (hip_x, hip_y)

    # Dynamic forward combat lean (~31 deg) with slight stride pump
    lean_deg = 31.0 + 3.5 * math.sin(2.0 * tau - 0.4)
    lean = math.radians(lean_deg)
    torso_len = 62.0
    shoulder = (
        hip[0] + math.sin(lean) * torso_len,
        hip[1] - math.cos(lean) * torso_len,
    )
    mid_spine = (
        (hip[0] + shoulder[0]) * 0.5 + 4.5,
        (hip[1] + shoulder[1]) * 0.5 - 2.0,
    )

    # Head with subtle follow-through lag
    head_lag = 2.0 * math.sin(2.0 * tau - 1.3)
    head_r = 21.5
    head = (
        shoulder[0] + math.sin(lean) * 23.0 + 3.0,
        shoulder[1] - math.cos(lean) * 23.0 + head_lag,
    )

    # --- 1. FAR (BACK) LEG & FAR ARM (off-hand pumping for balance) ---
    # Far leg is 0.5 cycle out of phase with near leg
    draw_leg(draw, hip, phase + 0.5, COL_BODY_BACK)

    # Far arm pumps forward aggressively when near leg is back (counter-swing)
    arm_swing = math.cos(tau)
    far_hand_target = (
        shoulder[0] + 24.0 + 24.0 * arm_swing,
        shoulder[1] + 20.0 - 12.0 * arm_swing + 4.0 * math.sin(2.0 * tau),
    )
    far_elbow, far_hand = solve_ik_2bone(shoulder, far_hand_target, 28.0, 27.0, bend_dir=1.0)
    draw_capsule(draw, shoulder, far_elbow, 6.2, 5.2, COL_BODY_BACK)
    draw_capsule(draw, far_elbow, far_hand, 5.1, 4.6, COL_BODY_BACK)

    # --- 2. HEADBAND TRAILING RIBBON (behind head) ---
    ribbon_anchor = (head[0] - head_r * 0.72, head[1] - 3.0)
    draw_headband_tails(draw, ribbon_anchor, phase)

    # --- 3. TORSO & NECK & HEAD ---
    draw_curved_torso(draw, hip, mid_spine, shoulder, COL_BODY_FRONT)
    # Neck bridge
    draw_capsule(draw, shoulder, (head[0] - 4.0, head[1] + 10.0), 6.5, 5.8, COL_BODY_FRONT)

    # Head circle
    hx, hy = spt(*head)
    hr = head_r * SS
    draw.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=COL_BODY_FRONT)

    # Crimson headband wrap across brow (gives instant team/warrior read)
    band_y0 = head[1] - 7.5
    band_y1 = head[1] - 2.0
    draw_capsule(
        draw,
        (head[0] - head_r * 0.88, band_y0 + 2.5),
        (head[0] + head_r * 0.90, band_y1 + 1.0),
        3.2,
        2.9,
        COL_SCARF,
    )

    # --- 4. NEAR (FRONT) LEG ---
    draw_leg(draw, hip, phase, COL_BODY_FRONT)

    # --- 5. NEAR ARM + TRAILING COMBAT-SPRINT SWORD ---
    # Keep sword hand clearly behind the hip/torso silhouette while pumping
    # rhythmically with the stride so blade reads cleanly on every single frame.
    sw_phase = -math.cos(tau)
    near_hand_target = (
        shoulder[0] - 25.0 + 11.0 * sw_phase,
        shoulder[1] + 29.0 + 4.5 * math.sin(tau),
    )
    near_elbow, near_hand = solve_ik_2bone(shoulder, near_hand_target, 28.0, 27.0, bend_dir=1.0)

    # Blade trails backward cleanly at ~162°-175° with wrist follow-through lag
    sword_angle_deg = 164.0 + 8.5 * math.sin(tau - 0.55) + 2.5 * math.sin(2.0 * tau)
    draw_sword(draw, near_hand, math.radians(sword_angle_deg))

    # Draw near arm over grip so fist clearly holds the sword
    draw_capsule(draw, shoulder, near_elbow, 6.4, 5.4, COL_BODY_FRONT)
    draw_capsule(draw, near_elbow, near_hand, 5.3, 5.0, COL_BODY_FRONT)

    return img.resize((CANVAS_W, CANVAS_H), Image.Resampling.LANCZOS)


def make_contact_sheet(frames: list[Image.Image]) -> Image.Image:
    cols, rows = 4, 3
    cell_w, cell_h = 220, 220
    pad = 12
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2 + 36), (242, 236, 224, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 10), "SWORD RUN (NEW) - 12 frames @ 16 FPS | 400x400 | pivot (200, 330)", fill=(28, 32, 38, 255))

    for i, fr in enumerate(frames):
        r, c = divmod(i, cols)
        ox = pad + c * cell_w
        oy = pad + 36 + r * cell_h
        # Light subtle alternating card backdrop with ground line
        bg_col = (248, 245, 238, 255) if (r + c) % 2 == 0 else (232, 226, 214, 255)
        draw.rectangle((ox + 2, oy + 2, ox + cell_w - 2, oy + cell_h - 2), fill=bg_col, outline=(180, 172, 158, 255))
        thumb = fr.resize((cell_w - 8, cell_h - 8), Image.Resampling.LANCZOS)
        sheet.alpha_composite(thumb, (ox + 4, oy + 4))
        gy = oy + 4 + int((PIVOT[1] / CANVAS_H) * (cell_h - 8))
        draw.line((ox + 12, gy, ox + cell_w - 12, gy), fill=(196, 42, 42, 110), width=1)
        draw.text((ox + 8, oy + 6), f"f{i:02d}", fill=(85, 80, 72, 255))
    return sheet


def write_preview_html(out_dir: Path) -> None:
    html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Sword Run (New) — Preview</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:#14181f; color:#edf0f5; display:grid; place-items:center; min-height:100vh; }}
  .wrap {{ width:min(960px, 94vw); background:#1d232d; border:1px solid #303a49; border-radius:12px; padding:20px; }}
  h1 {{ margin:0 0 6px; font-size:20px; }}
  .sub {{ margin:0 0 16px; color:#9ba7b8; font-size:13px; }}
  .stage {{ position:relative; border-radius:8px; overflow:hidden; border:1px solid #333e4e; }}
  canvas {{ display:block; width:100%; height:420px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:14px; font-size:13px; }}
  button, select {{ background:#2a3342; color:#fff; border:1px solid #414f64; border-radius:6px; padding:6px 12px; cursor:pointer; }}
  button:hover {{ background:#374357; }}
  label {{ display:flex; align-items:center; gap:6px; color:#c8d1de; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Sword — Run Animation (Bản mới 12 frames)</h1>
  <p class="sub">400×400 RGBA · 16 FPS mặc định · Pivot (200, 330) · Hướng phải (facing right)</p>
  <div class="stage"><canvas id="cv" width="900" height="420"></canvas></div>
  <div class="controls">
    <button id="playBtn">Tạm dừng</button>
    <button id="prevBtn">◀ Frame</button>
    <button id="nextBtn">Frame ▶</button>
    <label>FPS: <input id="fps" type="range" min="4" max="30" value="{FPS}"><span id="fpsVal">{FPS}</span></label>
    <label>Nền:
      <select id="bg">
        <option value="parchment">Giấy sáng (Parchment)</option>
        <option value="dusk">Hoàng hôn (Dusk)</option>
        <option value="dark">Tối (Dark Slate)</option>
        <option value="grid">Checkerboard</option>
      </select>
    </label>
    <label><input id="scroll" type="checkbox" checked> Chạy mặt đất</label>
    <label><input id="flip" type="checkbox"> Lật ngang (flipX)</label>
    <label><input id="guide" type="checkbox" checked> Đường baseline/pivot</label>
    <span id="frameInfo" style="margin-left:auto;color:#f0c46c">f00 / 12</span>
  </div>
</div>
<script>
const COUNT = {FRAME_COUNT};
const sheet = new Image();
sheet.src = 'run_sheet.png';
const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');
let playing = true, fps = {FPS}, frame = 0, acc = 0, last = performance.now(), groundOff = 0;

const playBtn = document.getElementById('playBtn');
const fpsIn = document.getElementById('fps');
const fpsVal = document.getElementById('fpsVal');
const bgSel = document.getElementById('bg');
const scrollCb = document.getElementById('scroll');
const flipCb = document.getElementById('flip');
const guideCb = document.getElementById('guide');
const info = document.getElementById('frameInfo');

playBtn.onclick = () => {{ playing = !playing; playBtn.textContent = playing ? 'Tạm dừng' : 'Phát'; }};
document.getElementById('prevBtn').onclick = () => {{ playing = false; playBtn.textContent = 'Phát'; frame = (frame - 1 + COUNT) % COUNT; }};
document.getElementById('nextBtn').onclick = () => {{ playing = false; playBtn.textContent = 'Phát'; frame = (frame + 1) % COUNT; }};
fpsIn.oninput = () => {{ fps = Number(fpsIn.value); fpsVal.textContent = fps; }};

function drawBg() {{
  const mode = bgSel.value;
  if (mode === 'parchment') {{
    const g = ctx.createLinearGradient(0, 0, 0, cv.height);
    g.addColorStop(0, '#efe5d0'); g.addColorStop(0.78, '#dfd0b4'); g.addColorStop(0.78, '#c5b28f'); g.addColorStop(1, '#a9936d');
    ctx.fillStyle = g; ctx.fillRect(0, 0, cv.width, cv.height);
  }} else if (mode === 'dusk') {{
    const g = ctx.createLinearGradient(0, 0, 0, cv.height);
    g.addColorStop(0, '#2a223b'); g.addColorStop(0.55, '#9d4f52'); g.addColorStop(0.78, '#f0ba7a'); g.addColorStop(0.78, '#36272e'); g.addColorStop(1, '#1d151b');
    ctx.fillStyle = g; ctx.fillRect(0, 0, cv.width, cv.height);
  }} else if (mode === 'dark') {{
    ctx.fillStyle = '#1b2028'; ctx.fillRect(0, 0, cv.width, cv.height);
    ctx.fillStyle = '#252c36'; ctx.fillRect(0, 330, cv.width, 90);
  }} else {{
    const s = 20;
    for (let y = 0; y < cv.height; y += s) for (let x = 0; x < cv.width; x += s) {{
      ctx.fillStyle = ((x/s + y/s) % 2 === 0) ? '#cdd3dc' : '#b2bac6';
      ctx.fillRect(x, y, s, s);
    }}
  }}
  // Ground ticks
  ctx.strokeStyle = mode === 'dusk' || mode === 'dark' ? 'rgba(255,220,170,0.28)' : 'rgba(40,32,20,0.25)';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(0, 330); ctx.lineTo(cv.width, 330); ctx.stroke();
  for (let x = -40; x < cv.width + 40; x += 48) {{
    const gx = x - (groundOff % 48);
    ctx.beginPath(); ctx.moveTo(gx, 330); ctx.lineTo(gx - 10, 344); ctx.stroke();
  }}
}}

function loop(now) {{
  const dt = Math.min((now - last) / 1000, 0.1); last = now;
  if (playing) {{
    acc += dt;
    while (acc >= 1 / fps) {{ acc -= 1 / fps; frame = (frame + 1) % COUNT; }}
    if (scrollCb.checked) groundOff += (flipCb.checked ? -1 : 1) * dt * fps * 18;
  }}
  drawBg();
  if (sheet.complete && sheet.naturalWidth > 0) {{
    // Ground contact shadow
    ctx.fillStyle = 'rgba(0,0,0,0.22)';
    ctx.beginPath(); ctx.ellipse(450, 332, 34, 7, 0, 0, Math.PI * 2); ctx.fill();

    ctx.save();
    ctx.translate(450, 330);
    if (flipCb.checked) ctx.scale(-1, 1);
    ctx.drawImage(sheet, frame * 400, 0, 400, 400, -200, -330, 400, 400);
    ctx.restore();
  }}
  if (guideCb.checked) {{
    ctx.strokeStyle = 'rgba(220, 50, 50, 0.7)';
    ctx.beginPath(); ctx.moveTo(435, 330); ctx.lineTo(465, 330); ctx.moveTo(450, 315); ctx.lineTo(450, 345); ctx.stroke();
  }}
  info.textContent = `f${{String(frame).padStart(2, '0')}} / ${{COUNT}}`;
  requestAnimationFrame(loop);
}}
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    (out_dir / "preview.html").write_text(html, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frames = [render_frame(i) for i in range(FRAME_COUNT)]

    for i, fr in enumerate(frames):
        fr.save(OUT_DIR / f"run_{i:02d}.png")

    sheet = Image.new("RGBA", (CANVAS_W * FRAME_COUNT, CANVAS_H), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * CANVAS_W, 0))
    sheet.save(OUT_DIR / "run_sheet.png")

    # Save transparent GIF with crisp binary alpha
    gif_frames: list[Image.Image] = []
    for fr in frames:
        alpha = fr.getchannel("A")
        p_im = fr.convert("RGB").quantize(colors=64, method=Image.Quantize.MEDIANCUT)
        mask = Image.eval(alpha, lambda a: 255 if a < 96 else 0)
        p_im.paste(255, mask)
        gif_frames.append(p_im)
    gif_frames[0].save(
        OUT_DIR / "run.gif",
        save_all=True,
        append_images=gif_frames[1:],
        duration=int(round(1000 / FPS)),
        loop=0,
        transparency=255,
        disposal=2,
    )

    make_contact_sheet(frames).save(OUT_DIR / "contact.png")

    meta = {
        "unit": "sword",
        "action": "run",
        "variant": "sword_run_new",
        "frames": FRAME_COUNT,
        "fps": FPS,
        "frame_ms": round(1000 / FPS, 2),
        "canvas": [CANVAS_W, CANVAS_H],
        "pivot": list(PIVOT),
        "facing": "right",
        "loop": True,
        "files": {
            "frames": [f"run_{i:02d}.png" for i in range(FRAME_COUNT)],
            "sheet": "run_sheet.png",
            "gif": "run.gif",
            "contact": "contact.png",
            "preview": "preview.html",
        },
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_preview_html(OUT_DIR)
    print(f"Generated sword_run_new ({FRAME_COUNT} frames @ {FPS} fps) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
