"""Standalone generator for a 2D side-view fireball explosion burst VFX.

Self-contained procedural stylized 2D detonation (one-shot, 14 frames @ 18 FPS):
  - f00: impact pinch flash & star spikes
  - f01-f02: blinding ignition blast & radial shockwave ring
  - f03-f05: peak billowing upward/sideways fire plume + ground shock dust
  - f06-f09: fire-to-smoke billowing roll with glowing magma pockets & arcing sparks
  - f10-f13: curling charcoal smoke dissipation to clean alpha = 0

Outputs into animation/test/vfx_explosion_burst/.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "animation" / "test" / "v1_vector" / "vfx_explosion_burst"

CANVAS_W = 320
CANVAS_H = 256
SS = 2
FRAME_COUNT = 14
FPS = 18
PIVOT = (160, 206)  # Ground-center detonation origin (2D side-view)


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def make_grid() -> tuple[np.ndarray, np.ndarray]:
    w, h = CANVAS_W * SS, CANVAS_H * SS
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    return xs / SS, ys / SS


def render_frame(frame_idx: int, xs: np.ndarray, ys: np.ndarray) -> Image.Image:
    t = frame_idx / (FRAME_COUNT - 1)  # 0.0 .. 1.0
    cx, cy = float(PIVOT[0]), float(PIVOT[1])
    dx = xs - cx
    dy = ys - cy  # negative is upward

    edge_fade = (
        smoothstep(3.0, 16.0, xs)
        * smoothstep(CANVAS_W - 3.0, CANVAS_W - 16.0, xs)
        * smoothstep(3.0, 16.0, ys)
        * smoothstep(CANVAS_H - 3.0, CANVAS_H - 16.0, ys)
    )
    # Side-view ground clip: subtle bounce at y > cy + 16 so detonation erupts UP & OUT
    ground_clip = smoothstep(cy + 24.0, cy + 4.0, ys)

    h_px, w_px = xs.shape
    r = np.zeros((h_px, w_px), dtype=np.float32)
    g = np.zeros((h_px, w_px), dtype=np.float32)
    b = np.zeros((h_px, w_px), dtype=np.float32)
    a = np.zeros((h_px, w_px), dtype=np.float32)

    def over(col: tuple[float, float, float], alpha_map: np.ndarray) -> None:
        nonlocal r, g, b, a
        al = np.clip(alpha_map, 0.0, 1.0)
        out_a = al + a * (1.0 - al)
        safe = np.maximum(out_a, 1e-6)
        r = (col[0] * al + r * a * (1.0 - al)) / safe
        g = (col[1] * al + g * a * (1.0 - al)) / safe
        b = (col[2] * al + b * a * (1.0 - al)) / safe
        a = out_a

    # 1. Soft atmospheric explosion glow (peaks early, cools off smoothly)
    glow_str = math.exp(-((t - 0.16) / 0.24) ** 2) * 0.58 * (1.0 - t * 0.6)
    glow_rad = 45.0 + 95.0 * (t ** 0.55)
    glow_d = np.hypot(dx / 1.15, (dy + 30.0 * t) / 0.95) / glow_rad
    over((1.00, 0.42, 0.08), np.exp(-(glow_d ** 2) * 2.1) * glow_str * edge_fade)

    # 2. Fast expanding semi-circular air shockwave ring (frames 1..4)
    if 0.04 < t < 0.42:
        sw_u = (t - 0.04) / 0.38
        sw_rad = 24.0 + 112.0 * (sw_u ** 0.62)
        sw_thick = 7.5 * (1.0 - 0.72 * sw_u)
        sw_dist = np.hypot(dx, (dy + 8.0) * 1.08)
        sw_ring = np.exp(-((sw_dist - sw_rad) / max(sw_thick, 1.2)) ** 2) * ((1.0 - sw_u) ** 1.25)
        over((1.00, 0.90, 0.65), sw_ring * 0.85 * ground_clip * edge_fade)

    # 3. Ground dust/fire surge sweeping horizontally left & right along ground plane
    if 0.07 <= t <= 0.86:
        gu = (t - 0.07) / 0.79
        spread = 32.0 + 108.0 * (gu ** 0.55)
        g_puff_h = 16.0 + 14.0 * math.sin(gu * math.pi)
        g_alpha = (math.sin(gu * math.pi) ** 0.85) * (1.0 - gu * 0.55)
        # Left and right billowing ground rollers
        g_field = np.zeros_like(xs)
        for sign in (-1.0, 1.0):
            for k, (sx_m, sy_m, sr) in enumerate([(0.62, -6.0, 1.0), (0.88, -3.0, 0.82), (0.42, -9.0, 0.72)]):
                px = cx + sign * spread * sx_m
                py = cy + sy_m - 6.0 * gu
                d = np.hypot((xs - px) / (sr * (22.0 + 16.0 * gu)), (ys - py) / (sr * g_puff_h))
                g_field = np.maximum(g_field, 1.0 - d)
        g_smoke_mask = smoothstep(0.0, 0.32, g_field) * g_alpha * ground_clip * edge_fade
        # Transitions from fiery orange dust to warm dark smoke
        smoke_cool = min(1.0, gu * 1.45)
        g_col = (
            0.82 * (1.0 - smoke_cool) + 0.28 * smoke_cool,
            0.38 * (1.0 - smoke_cool) + 0.24 * smoke_cool,
            0.14 * (1.0 - smoke_cool) + 0.23 * smoke_cool,
        )
        over(g_col, g_smoke_mask * 0.86)

    # 4. Billowing multi-lobed explosion cloud (core upward plume + side lobes)
    # Each puff: (vx, vy, base_r, grow_r, start_t, heat_bias, phase_seed)
    puffs = [
        # Central rising mushroom head
        (0.0, -96.0, 25.0, 38.0, 0.00, 0.20, 0.4),
        (-28.0, -84.0, 21.0, 32.0, 0.02, 0.12, 1.7),
        (30.0, -82.0, 22.0, 33.0, 0.02, 0.12, 2.9),
        # Upper crown puffs
        (-12.0, -114.0, 16.0, 28.0, 0.06, 0.06, 4.1),
        (16.0, -112.0, 17.0, 27.0, 0.07, 0.05, 5.2),
        # Wide mid-side eruption lobes
        (-68.0, -58.0, 20.0, 30.0, 0.04, 0.04, 0.9),
        (70.0, -55.0, 21.0, 31.0, 0.04, 0.04, 2.2),
        (-94.0, -28.0, 16.0, 24.0, 0.08, -0.05, 3.5),
        (96.0, -30.0, 16.0, 24.0, 0.08, -0.05, 4.8),
        # Lower stem / inner fiery core
        (-18.0, -42.0, 23.0, 24.0, 0.00, 0.24, 1.1),
        (20.0, -40.0, 23.0, 24.0, 0.00, 0.24, 2.6),
        (0.0, -22.0, 26.0, 18.0, 0.00, 0.30, 0.2),
    ]

    # Build combined signed density & temperature fields
    cloud_density = np.zeros_like(xs)
    cloud_heat = np.zeros_like(xs)
    cloud_shade = np.zeros_like(xs)

    # Smooth organic billow noise
    billow_noise = (
        0.11 * np.sin(dx * 0.09 + dy * 0.08 - t * 6.0)
        + 0.07 * np.cos(dx * 0.17 - dy * 0.15 + t * 8.0)
    )

    for vx, vy, r0, rg, st, h_bias, seed in puffs:
        if t < st:
            continue
        lt = (t - st) / max(1e-4, 1.0 - st)
        # Fast ballistic burst deceleration: explodes outward quickly, then drifts up slowly
        prog = 1.0 - (1.0 - lt) ** 2.65
        drift_up = -18.0 * (lt ** 1.4)
        px = cx + vx * prog
        py = cy - 12.0 + vy * prog + drift_up
        rad = r0 + rg * (prog ** 0.78)

        # Puff dissolves from the outside & splits into wisps after lt > 0.62
        dissolve = smoothstep(1.02, 0.56, lt)
        # Subtle directional curl distortion
        ang = np.arctan2(ys - py, xs - px)
        wobble = 1.0 + 0.12 * np.sin(ang * 3.0 + seed + lt * 3.5) + 0.07 * np.cos(ang * 5.0 - seed)
        d = np.hypot(xs - px, ys - py) / (rad * wobble)

        # Hollowing break-up in late dissipation frames so smoke breaks into organic rings/wisps
        breakup = 0.0
        if lt > 0.58:
            bu = (lt - 0.58) / 0.42
            breakup = bu * (0.48 + 0.32 * np.sin(xs * 0.11 + seed) * np.cos(ys * 0.11 - seed))

        dens = np.clip((1.0 - d + billow_noise - breakup) * dissolve, 0.0, 1.0)
        # Temperature cools from 1.0 (white-hot) -> 0.0 (charcoal smoke) as lt increases
        local_temp = np.clip((1.18 - lt * 1.48 + h_bias) * (1.0 - 0.58 * d), 0.0, 1.25)

        # Simple directional shading on smoke spheres (lit from lower core center)
        nx_s = (xs - px) / np.maximum(rad, 1.0)
        ny_s = (ys - py) / np.maximum(rad, 1.0)
        # Top-outer puffs darker, core-facing bottom brighter
        shade = np.clip(0.55 - 0.35 * ny_s - 0.15 * abs(vx) / 100.0 * np.sign(vx) * nx_s, 0.1, 1.0)

        better = dens > cloud_density
        cloud_density = np.maximum(cloud_density, dens)
        cloud_heat = np.maximum(cloud_heat, local_temp * smoothstep(0.02, 0.25, dens))
        cloud_shade = np.where(better, shade, cloud_shade)

    # Mask cloud cleanly above ground
    c_mask = smoothstep(0.05, 0.22, cloud_density) * ground_clip * edge_fade

    # Base smoke color (rich warm charcoal-umber with lit undersides, visible on light & dark maps)
    smoke_r = 0.18 + 0.22 * cloud_shade
    smoke_g = 0.14 + 0.17 * cloud_shade
    smoke_b = 0.15 + 0.15 * cloud_shade
    # Fade overall opacity cleanly on final frames
    end_fade = smoothstep(1.03, 0.72, t)
    smoke_alpha = c_mask * (0.94 * end_fade)

    # Composite smoke base first
    al = np.clip(smoke_alpha, 0.0, 1.0)
    out_a = al + a * (1.0 - al)
    safe = np.maximum(out_a, 1e-6)
    r = (smoke_r * al + r * a * (1.0 - al)) / safe
    g = (smoke_g * al + g * a * (1.0 - al)) / safe
    b = (smoke_b * al + b * a * (1.0 - al)) / safe
    a = out_a

    # Now overlay layered roaring fire zones inside the cloud according to cloud_heat
    fire_red = smoothstep(0.14, 0.34, cloud_heat) * c_mask
    fire_org = smoothstep(0.36, 0.58, cloud_heat) * c_mask
    fire_yel = smoothstep(0.60, 0.80, cloud_heat) * c_mask
    fire_wht = smoothstep(0.84, 1.02, cloud_heat) * c_mask

    over((0.88, 0.16, 0.04), fire_red)
    over((1.00, 0.49, 0.07), fire_org)
    over((1.00, 0.85, 0.24), fire_yel)
    over((1.00, 0.99, 0.88), fire_wht)

    # 5. Frame 0 & 1 crisp impact flash + star-burst kinetic spikes!
    if frame_idx <= 2:
        flash_s = [1.0, 0.82, 0.32][frame_idx]
        ang = np.arctan2(dy + 12.0, dx)
        dist = np.hypot(dx, dy + 12.0)
        spikes = (0.5 + 0.5 * np.cos(ang * 7.0 + 0.4)) ** 3.0 + (0.5 + 0.5 * np.cos(ang * 11.0 - 1.1)) ** 4.0
        star_r = (36.0 + 38.0 * frame_idx) * (0.45 + 0.72 * spikes)
        star_mask = smoothstep(star_r, star_r * 0.22, dist) * flash_s * ground_clip * edge_fade
        over((1.00, 0.97, 0.78), star_mask)
        core_d = np.hypot(dx, dy + 12.0) / (26.0 + 16.0 * frame_idx)
        over((1.00, 1.00, 0.96), np.exp(-(core_d ** 2) * 2.4) * flash_s * edge_fade)

    # 6. Ballistic sparks & hot debris streaks arcing outward + falling with gravity
    rng = np.random.default_rng(202612)
    n_sparks = 28
    angles = rng.uniform(-math.pi * 0.94, -math.pi * 0.06, size=n_sparks)
    speeds = rng.uniform(115.0, 265.0, size=n_sparks)
    sizes = rng.uniform(2.2, 4.2, size=n_sparks)
    lifetimes = rng.uniform(0.42, 0.95, size=n_sparks)
    grav = 260.0

    for i in range(n_sparks):
        if t <= 0.02 or t > lifetimes[i]:
            continue
        st = t / lifetimes[i]
        vx0 = math.cos(angles[i]) * speeds[i]
        vy0 = math.sin(angles[i]) * speeds[i]
        # Ballistic arc with light air drag
        tt = t * 0.82
        drag = 1.0 - 0.38 * tt
        sx = cx + vx0 * tt * drag
        sy = cy - 10.0 + vy0 * tt * drag + 0.5 * grav * tt * tt
        if sy > cy + 12.0:
            continue
        # Instantaneous velocity direction for motion-blur streak orientation
        cvx = vx0 * (1.0 - 0.76 * tt)
        cvy = vy0 * (1.0 - 0.76 * tt) + grav * tt
        vel = max(math.hypot(cvx, cvy), 1e-3)
        ux, uy = cvx / vel, cvy / vel
        rx = (xs - sx) * ux + (ys - sy) * uy
        ry = -(xs - sx) * uy + (ys - sy) * ux

        streak_len = sizes[i] * (3.6 * (1.0 - 0.65 * st))
        streak_w = sizes[i] * (0.95 - 0.35 * st)
        sd = (rx / max(streak_len, 1.2)) ** 2 + (ry / max(streak_w, 0.8)) ** 2
        sp_fade = (1.0 - st) ** 0.7
        sp_col = (1.00, 0.97, 0.74) if st < 0.38 else (1.00, 0.52, 0.12)
        over(sp_col, np.exp(-sd * 2.3) * sp_fade * edge_fade)

    rgba = np.stack(
        [
            np.clip(r * 255.0, 0, 255).astype(np.uint8),
            np.clip(g * 255.0, 0, 255).astype(np.uint8),
            np.clip(b * 255.0, 0, 255).astype(np.uint8),
            np.clip(a * 255.0, 0, 255).astype(np.uint8),
        ],
        axis=-1,
    )
    return Image.fromarray(rgba, mode="RGBA").resize((CANVAS_W, CANVAS_H), Image.Resampling.LANCZOS)


def make_contact_sheet(frames: list[Image.Image]) -> Image.Image:
    cols, rows = 7, 2
    cw, ch = 180, 144
    pad = 10
    sheet = Image.new("RGBA", (cols * cw + pad * 2, rows * ch + pad * 2 + 34), (18, 21, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 9), "VFX EXPLOSION BURST - 14 frames one-shot @ 18 FPS | 320x256 | pivot (160, 198)", fill=(246, 224, 190, 255))
    for i, fr in enumerate(frames):
        r, c = divmod(i, cols)
        ox = pad + c * cw
        oy = pad + 34 + r * ch
        bg = (24, 28, 36, 255) if r == 0 else (232, 222, 204, 255)
        draw.rectangle((ox + 1, oy + 1, ox + cw - 1, oy + ch - 1), fill=bg, outline=(74, 80, 94, 255))
        thumb = fr.resize((cw - 4, ch - 4), Image.Resampling.LANCZOS)
        sheet.alpha_composite(thumb, (ox + 2, oy + 2))
        gy = oy + 2 + int((PIVOT[1] / CANVAS_H) * (ch - 4))
        draw.line((ox + 6, gy, ox + cw - 6, gy), fill=(220, 70, 50, 90), width=1)
        draw.text((ox + 6, oy + 4), f"f{i:02d}", fill=(255, 210, 128, 255) if r == 0 else (58, 42, 30, 255))
    return sheet


def save_gif(frames: list[Image.Image], path: Path, fps: int, bg: tuple[int, int, int] | None = None) -> None:
    gif_frames: list[Image.Image] = []
    # Add 2 empty/hold tail frames on GIF preview so one-shot rhythm breathes clearly
    seq = list(frames) + [Image.new("RGBA", frames[0].size, (0, 0, 0, 0))] * 4
    for fr in seq:
        if bg is not None:
            comp = Image.new("RGBA", fr.size, (*bg, 255))
            comp.alpha_composite(fr)
            gif_frames.append(comp.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT))
        else:
            alpha = fr.getchannel("A")
            p_im = fr.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT)
            mask = Image.eval(alpha, lambda a: 255 if a < 24 else 0)
            p_im.paste(255, mask)
            gif_frames.append(p_im)
    kwargs: dict = {
        "save_all": True,
        "append_images": gif_frames[1:],
        "duration": int(round(1000 / fps)),
        "loop": 0,
        "disposal": 2,
    }
    if bg is None:
        kwargs["transparency"] = 255
    gif_frames[0].save(path, **kwargs)


def write_preview_html(out_dir: Path) -> None:
    html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Explosion Burst VFX — Preview</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:#12151c; color:#f0f2f7; display:grid; place-items:center; min-height:100vh; }}
  .wrap {{ width:min(960px, 94vw); background:#1a1f29; border:1px solid #2e3748; border-radius:12px; padding:20px; }}
  h1 {{ margin:0 0 6px; font-size:20px; }}
  .sub {{ margin:0 0 14px; color:#9ba6b8; font-size:13px; }}
  canvas {{ display:block; width:100%; height:360px; border-radius:8px; border:1px solid #303a4b; cursor:crosshair; }}
  .bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:12px; font-size:13px; }}
  button, select {{ background:#273040; color:#fff; border:1px solid #404e66; border-radius:6px; padding:6px 12px; cursor:pointer; }}
  button.fire {{ background:#b53818; border-color:#e06238; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>VFX Nổ Tung (Explosion Burst) + Test Combo Cầu Lửa → Nổ</h1>
  <p class="sub">320×256 RGBA · 14 frames one-shot @ 18 FPS · Pivot (160, 198) · Bấm bất kỳ điểm nào trên canvas để bắn cầu lửa & nổ!</p>
  <canvas id="cv" width="900" height="360"></canvas>
  <div class="bar">
    <button id="boomBtn" class="fire">Kích nổ giữa sân</button>
    <button id="comboBtn">Bắn Cầu Lửa → Nổ</button>
    <button id="loopBtn">Auto-loop: BẬT</button>
    <label>FPS: <input id="fps" type="range" min="6" max="30" value="{FPS}"><span id="fpsVal">{FPS}</span></label>
    <label>Nền:
      <select id="bg">
        <option value="dusk">Hoàng hôn (Dusk)</option>
        <option value="parchment">Giấy sáng (Parchment)</option>
        <option value="dark">Tối (Dark)</option>
      </select>
    </label>
    <span id="info" style="margin-left:auto;color:#ffbc63">Sẵn sàng</span>
  </div>
</div>
<script>
const EXP_N = {FRAME_COUNT}, FB_N = 10;
const expImg = new Image(); expImg.src = 'explosion_sheet.png';
const fbImg = new Image(); fbImg.src = '../vfx_fireball_straight/fireball_sheet.png';
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
let fps = {FPS}, autoLoop = true, last = performance.now(), autoTimer = 0.2;
const blasts = [];
const fireballs = [];
const bgSel = document.getElementById('bg'), info = document.getElementById('info');

function spawnBlast(x, y) {{ blasts.push({{ x, y, frame: 0, acc: 0 }}); }}
function spawnCombo(tx) {{ fireballs.push({{ x: 60, y: 235, tx: Math.max(220, tx), frame: 0, acc: 0 }}); }}

document.getElementById('boomBtn').onclick = () => spawnBlast(450, 275);
document.getElementById('comboBtn').onclick = () => spawnCombo(640);
document.getElementById('loopBtn').onclick = e => {{ autoLoop = !autoLoop; e.target.textContent = 'Auto-loop: ' + (autoLoop ? 'BẬT' : 'TẮT'); }};
document.getElementById('fps').oninput = e => {{ fps = Number(e.target.value); document.getElementById('fpsVal').textContent = fps; }};
cv.onclick = e => {{
  const r = cv.getBoundingClientRect();
  const x = (e.clientX - r.left) * cv.width / r.width;
  spawnCombo(x);
}};

function loop(now) {{
  const dt = Math.min((now - last)/1000, 0.1); last = now;
  if (autoLoop) {{
    autoTimer -= dt;
    if (autoTimer <= 0 && blasts.length === 0 && fireballs.length === 0) {{
      spawnBlast(450, 275);
      autoTimer = 0.45;
    }}
  }}
  if (bgSel.value === 'parchment') {{
    ctx.fillStyle = '#efe5d0'; ctx.fillRect(0, 0, cv.width, cv.height);
    ctx.fillStyle = '#c4b18c'; ctx.fillRect(0, 275, cv.width, 85);
  }} else if (bgSel.value === 'dusk') {{
    const g = ctx.createLinearGradient(0, 0, 0, cv.height);
    g.addColorStop(0, '#221c33'); g.addColorStop(0.76, '#9c4e52'); g.addColorStop(0.76, '#34262d'); g.addColorStop(1, '#1a1217');
    ctx.fillStyle = g; ctx.fillRect(0, 0, cv.width, cv.height);
  }} else {{
    ctx.fillStyle = '#14171f'; ctx.fillRect(0, 0, cv.width, cv.height);
    ctx.fillStyle = '#202632'; ctx.fillRect(0, 275, cv.width, 85);
  }}

  for (let i = fireballs.length - 1; i >= 0; i--) {{
    const f = fireballs[i];
    f.x += 580 * dt;
    f.acc += dt;
    while (f.acc >= 1/18) {{ f.acc -= 1/18; f.frame = (f.frame + 1) % FB_N; }}
    if (fbImg.complete && fbImg.naturalWidth) {{
      ctx.drawImage(fbImg, f.frame * 256, 0, 256, 128, f.x - 196, f.y - 64, 256, 128);
    }}
    if (f.x >= f.tx) {{
      spawnBlast(f.tx, 275);
      fireballs.splice(i, 1);
    }}
  }}

  for (let i = blasts.length - 1; i >= 0; i--) {{
    const b = blasts[i];
    if (expImg.complete && expImg.naturalWidth) {{
      ctx.drawImage(expImg, b.frame * {CANVAS_W}, 0, {CANVAS_W}, {CANVAS_H}, b.x - {PIVOT[0]}, b.y - {PIVOT[1]}, {CANVAS_W}, {CANVAS_H});
    }}
    b.acc += dt;
    while (b.acc >= 1/fps) {{ b.acc -= 1/fps; b.frame++; }}
    if (b.frame >= EXP_N) blasts.splice(i, 1);
  }}
  info.textContent = blasts.length ? `Exploding f${{String(blasts[0].frame).padStart(2,'0')}} / ${{EXP_N}}` : (fireballs.length ? 'Fireball flying...' : 'Bấm canvas để bắn!');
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
    xs, ys = make_grid()
    frames = [render_frame(i, xs, ys) for i in range(FRAME_COUNT)]

    for i, fr in enumerate(frames):
        fr.save(OUT_DIR / f"explosion_{i:02d}.png")

    sheet = Image.new("RGBA", (CANVAS_W * FRAME_COUNT, CANVAS_H), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * CANVAS_W, 0))
    sheet.save(OUT_DIR / "explosion_sheet.png")

    save_gif(frames, OUT_DIR / "explosion.gif", FPS, bg=None)
    save_gif(frames, OUT_DIR / "explosion_preview_dark.gif", FPS, bg=(20, 24, 32))
    make_contact_sheet(frames).save(OUT_DIR / "contact.png")

    meta = {
        "effect": "vfx_explosion_burst",
        "kind": "impact_explosion",
        "frames": FRAME_COUNT,
        "fps": FPS,
        "frame_ms": round(1000 / FPS, 2),
        "canvas": [CANVAS_W, CANVAS_H],
        "pivot": list(PIVOT),
        "view": "2d_side_view",
        "loop": False,
        "files": {
            "frames": [f"explosion_{i:02d}.png" for i in range(FRAME_COUNT)],
            "sheet": "explosion_sheet.png",
            "gif": "explosion.gif",
            "gif_dark": "explosion_preview_dark.gif",
            "contact": "contact.png",
            "preview": "preview.html",
        },
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_preview_html(OUT_DIR)
    print(f"Generated vfx_explosion_burst ({FRAME_COUNT} frames @ {FPS} fps) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
