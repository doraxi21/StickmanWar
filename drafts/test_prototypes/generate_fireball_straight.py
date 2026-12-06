"""Standalone generator for a 2D side-view straight-flying fireball projectile VFX.

Self-contained procedural smooth stylized 2D flame projectile flying horizontally
to the right (+x), seamless 10-frame loop @ 18 FPS.
Outputs into animation/test/vfx_fireball_straight/.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "animation" / "test" / "v1_vector" / "vfx_fireball_straight"

CANVAS_W = 256
CANVAS_H = 128
SS = 2  # 2x supersampling for silky smooth flame contours
FRAME_COUNT = 10
FPS = 18
PIVOT = (196, 64)  # Impact center of leading fireball head


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def make_grid() -> tuple[np.ndarray, np.ndarray]:
    w, h = CANVAS_W * SS, CANVAS_H * SS
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    return xs / SS, ys / SS


def render_frame(frame_idx: int, xs: np.ndarray, ys: np.ndarray) -> Image.Image:
    phase = frame_idx / FRAME_COUNT
    tau = 2.0 * math.pi * phase

    cx = float(PIVOT[0])
    cy = float(PIVOT[1])

    # Local coords: lx > 0 is ahead of center (right), lx < 0 is trailing tail (left)
    lx = xs - cx
    ly = ys - cy

    # Normalized tail distance u in [0, 1] along leftward wake (length ~ 170 px)
    tail_len = 166.0
    u = np.clip(-lx / tail_len, 0.0, 1.0)

    # Traveling multi-frequency wave advection moving leftward as phase advances
    wave1 = np.sin(lx * 0.095 - tau * 1.0) * (1.5 + 8.5 * (u ** 0.9))
    wave2 = np.sin(lx * 0.19 - tau * 2.0 + 1.3) * (1.0 + 4.5 * u)
    wave3 = np.cos(lx * 0.31 - tau * 3.0 + ly * 0.08) * (0.8 + 2.8 * u)

    # Vertically displaced coordinate for undulating flame ribbons
    dy = ly - (wave1 * 0.55 + wave2 * 0.35)

    # Aerodynamic teardrop envelope: rounded blazing nose for lx > 0, tapering whip tail for lx < 0
    nose_r = 25.0 + 1.4 * math.sin(tau * 2.0)
    tail_half_h = (
        26.0 * ((1.0 - u) ** 0.72)
        + 4.5 * np.sin(lx * 0.14 - tau * 2.0 + np.sign(dy) * 0.9) * (u * (1.0 - u) * 4.0)
        + 2.8 * np.cos(lx * 0.27 - tau * 3.0) * np.sqrt(u)
    )
    tail_half_h = np.maximum(tail_half_h, 1.5)

    # Distance field for the main flame body
    dist_nose = np.sqrt((lx / (nose_r * 1.18)) ** 2 + (dy / nose_r) ** 2)
    dist_tail = np.abs(dy) / tail_half_h + (u ** 1.45) * 0.95
    # Blend smoothly across lx = 0
    blend_t = smoothstep(-10.0, 10.0, lx)
    body_field = dist_tail * (1.0 - blend_t) + dist_nose * blend_t

    # Add licking outer flame tongues peeling back from upper and lower shoulders
    tongue_top_y = -15.0 * ((1.0 - u) ** 0.6) - 6.0 * u + 4.2 * np.sin(lx * 0.16 - tau * 2.0)
    tongue_bot_y = 15.0 * ((1.0 - u) ** 0.6) + 6.0 * u + 4.2 * np.sin(lx * 0.16 - tau * 2.0 + 2.4)
    t_mask_x = smoothstep(-155.0, -90.0, lx) * smoothstep(16.0, -14.0, lx)
    tongue_top = np.exp(-((ly - tongue_top_y) / (6.8 * (1.0 - 0.55 * u))) ** 2) * t_mask_x
    tongue_bot = np.exp(-((ly - tongue_bot_y) / (6.8 * (1.0 - 0.55 * u))) ** 2) * t_mask_x
    tongue_ripple = 0.55 + 0.45 * np.sin(lx * 0.22 - tau * 2.0 + 0.5)
    tongue_val = np.maximum(tongue_top, tongue_bot) * tongue_ripple

    # Sharp stylized turbulence field
    turb = (
        0.55 * np.sin(lx * 0.15 - tau * 2.0 + ly * 0.14)
        + 0.30 * np.cos(lx * 0.28 - tau * 3.0 - ly * 0.19)
        + 0.15 * np.sin(lx * 0.45 - tau * 4.0 + ly * 0.25)
    )

    # Intensity scalar (1+ at blazing core, ~0 at edge)
    heat = (1.18 - body_field) + 0.34 * tongue_val + 0.13 * turb * (0.35 + 0.65 * u)

    # Leading bow-shock compression arc right at nose front
    bow_r = np.hypot((lx - 6.0) / 1.05, ly)
    bow_arc = (
        np.exp(-((bow_r - 24.5) / 2.6) ** 2)
        * smoothstep(0.0, 18.0, lx)
        * (0.75 + 0.25 * math.cos(tau * 2.0))
    )

    # Soft outer atmospheric halo glow (clamped cleanly inside canvas borders)
    halo_d = np.sqrt(((lx + 24.0) / 86.0) ** 2 + (ly / 42.0) ** 2)
    halo = np.exp(-(halo_d ** 2) * 2.3) * 0.42
    edge_fade = (
        smoothstep(4.0, 22.0, xs)
        * smoothstep(CANVAS_W - 4.0, CANVAS_W - 22.0, xs)
        * smoothstep(4.0, 20.0, ys)
        * smoothstep(CANVAS_H - 4.0, CANVAS_H - 20.0, ys)
    )
    halo *= edge_fade

    # Layered crisp color zones for high contrast on BOTH light and dark backgrounds:
    # 1) Subtle dark scorched crimson rim around outer flame silhouette
    rim_alpha = smoothstep(-0.04, 0.10, heat) * (1.0 - smoothstep(0.16, 0.34, heat)) * 0.65
    # 2) Outer vivid vermilion-red flame
    red_alpha = smoothstep(0.04, 0.22, heat)
    # 3) Mid roaring bright orange body
    org_alpha = smoothstep(0.28, 0.48, heat)
    # 4) Inner golden-yellow plasma
    yel_alpha = smoothstep(0.56, 0.76, heat)
    # 5) Incandescent white-hot core concentrated in nose + leading wake
    core_dist = np.sqrt(((lx + 4.0) / 26.0) ** 2 + ((dy * 0.85) / 14.5) ** 2)
    core_alpha = np.clip(smoothstep(0.92, 0.25, core_dist) + bow_arc * 0.85, 0.0, 1.0)

    # Composite layers in linear-ish float RGB [0..1]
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

    # Soft orange-crimson heat bloom
    over((0.98, 0.34, 0.06), halo)
    # Dark crimson-charcoal contour accent for light-map contrast
    over((0.46, 0.07, 0.05), rim_alpha * edge_fade)
    # Deep blazing vermilion flame
    over((0.92, 0.19, 0.05), red_alpha * edge_fade)
    # Vivid orange body
    over((1.00, 0.50, 0.08), org_alpha * edge_fade)
    # Bright golden-yellow inner flame
    over((1.00, 0.83, 0.22), yel_alpha * edge_fade)
    # White-hot incandescent head core + bow shock
    over((1.00, 0.99, 0.86), core_alpha * edge_fade)

    # Shed sparks & glowing embers streaming cleanly backward (seamless loop)
    spark_specs = [
        (0.04, -18.0, 125.0, 2.5, 1.0),
        (0.12, 16.0, 138.0, 2.2, -1.0),
        (0.21, -24.0, 148.0, 1.9, 1.0),
        (0.29, 22.0, 142.0, 2.3, -1.0),
        (0.37, -11.0, 160.0, 2.0, 1.0),
        (0.45, 13.0, 152.0, 2.4, -1.0),
        (0.53, -27.0, 130.0, 1.7, 1.0),
        (0.61, 25.0, 135.0, 1.8, -1.0),
        (0.69, -15.0, 156.0, 2.1, 1.0),
        (0.77, 19.0, 144.0, 2.2, -1.0),
        (0.85, -21.0, 150.0, 1.9, 1.0),
        (0.93, 9.0, 162.0, 2.0, -1.0),
        (0.18, -6.0, 172.0, 1.5, 1.0),
        (0.66, 6.0, 170.0, 1.6, -1.0),
    ]
    for p0, y_base, travel, radius, sign in spark_specs:
        s_t = (phase + p0) % 1.0
        sx = cx + 6.0 - s_t * travel
        sy = cy + y_base * (0.65 + 0.55 * s_t) + sign * 5.0 * math.sin(s_t * math.pi * 2.0)
        fade = math.sin(s_t * math.pi) ** 0.65
        # Elongated glowing spark streak
        dx_s = (xs - sx) / (radius * (2.2 + 1.4 * (1.0 - s_t)))
        dy_s = (ys - sy) / (radius * 0.95)
        sp_d = dx_s * dx_s + dy_s * dy_s
        sp_a = np.exp(-sp_d * 2.4) * fade
        col_s = (1.0, 0.96, 0.72) if s_t < 0.45 else (1.0, 0.58, 0.14)
        over(col_s, sp_a * edge_fade)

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
    cols, rows = 5, 2
    cw, ch = 256, 128
    pad = 10
    sheet = Image.new("RGBA", (cols * cw + pad * 2, rows * ch + pad * 2 + 34), (20, 23, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 9), "VFX FIREBALL STRAIGHT - 10 frames @ 18 FPS | 256x128 | pivot (196, 64) | facing right", fill=(242, 224, 196, 255))
    for i, fr in enumerate(frames):
        r, c = divmod(i, cols)
        ox = pad + c * cw
        oy = pad + 34 + r * ch
        # Top row dark slate, bottom row warm parchment so contrast is tested on both!
        bg = (24, 28, 36, 255) if r == 0 else (238, 228, 208, 255)
        draw.rectangle((ox + 1, oy + 1, ox + cw - 1, oy + ch - 1), fill=bg, outline=(72, 78, 92, 255))
        sheet.alpha_composite(fr, (ox, oy))
        draw.text((ox + 6, oy + 4), f"f{i:02d}", fill=(255, 206, 118, 255) if r == 0 else (60, 44, 30, 255))
    return sheet


def write_preview_html(out_dir: Path) -> None:
    html = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Fireball Straight VFX — Preview</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:#12151c; color:#f0f2f7; display:grid; place-items:center; min-height:100vh; }}
  .wrap {{ width:min(960px, 94vw); background:#1a1f29; border:1px solid #2e3748; border-radius:12px; padding:20px; }}
  h1 {{ margin:0 0 6px; font-size:20px; }}
  .sub {{ margin:0 0 14px; color:#9ba6b8; font-size:13px; }}
  canvas {{ display:block; width:100%; height:300px; border-radius:8px; border:1px solid #303a4b; }}
  .bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-top:12px; font-size:13px; }}
  button, select {{ background:#273040; color:#fff; border:1px solid #404e66; border-radius:6px; padding:6px 12px; cursor:pointer; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>VFX Cầu Lửa Bay Thẳng (Straight Fireball)</h1>
  <p class="sub">256×128 RGBA · 10 frames loop @ 18 FPS · Pivot (196, 64) · 2D Side-View</p>
  <canvas id="cv" width="900" height="300"></canvas>
  <div class="bar">
    <button id="playBtn">Tạm dừng</button>
    <label>FPS: <input id="fps" type="range" min="6" max="30" value="{FPS}"><span id="fpsVal">{FPS}</span></label>
    <label>Nền:
      <select id="bg">
        <option value="dusk">Hoàng hôn tối (Dusk)</option>
        <option value="parchment">Giấy sáng (Parchment)</option>
        <option value="dark">Tối thuần (Dark)</option>
      </select>
    </label>
    <label><input id="fly" type="checkbox" checked> Bay ngang màn hình</label>
    <label><input id="flip" type="checkbox"> Lật trái (flipX)</label>
    <span id="info" style="margin-left:auto;color:#ffbc63">f00 / {FRAME_COUNT}</span>
  </div>
</div>
<script>
const COUNT = {FRAME_COUNT};
const sheet = new Image(); sheet.src = 'fireball_sheet.png';
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
let playing = true, fps = {FPS}, frame = 0, acc = 0, last = performance.now(), px = 120;
document.getElementById('playBtn').onclick = e => {{ playing = !playing; e.target.textContent = playing ? 'Tạm dừng' : 'Phát'; }};
document.getElementById('fps').oninput = e => {{ fps = Number(e.target.value); document.getElementById('fpsVal').textContent = fps; }};
const bgSel = document.getElementById('bg'), flyCb = document.getElementById('fly'), flipCb = document.getElementById('flip'), info = document.getElementById('info');

function loop(now) {{
  const dt = Math.min((now - last)/1000, 0.1); last = now;
  if (playing) {{
    acc += dt;
    while (acc >= 1/fps) {{ acc -= 1/fps; frame = (frame + 1) % COUNT; }}
    if (flyCb.checked) {{
      px += (flipCb.checked ? -480 : 480) * dt;
      if (px > 1060) px = -140;
      if (px < -140) px = 1060;
    }} else px = 480;
  }}
  if (bgSel.value === 'parchment') {{
    ctx.fillStyle = '#efe5d0'; ctx.fillRect(0, 0, cv.width, cv.height);
  }} else if (bgSel.value === 'dusk') {{
    const g = ctx.createLinearGradient(0, 0, 0, cv.height);
    g.addColorStop(0, '#221c33'); g.addColorStop(0.75, '#763b47'); g.addColorStop(1, '#d68959');
    ctx.fillStyle = g; ctx.fillRect(0, 0, cv.width, cv.height);
  }} else {{
    ctx.fillStyle = '#14171f'; ctx.fillRect(0, 0, cv.width, cv.height);
  }}
  if (sheet.complete && sheet.naturalWidth) {{
    ctx.save();
    ctx.translate(px, 150);
    if (flipCb.checked) ctx.scale(-1, 1);
    ctx.drawImage(sheet, frame * {CANVAS_W}, 0, {CANVAS_W}, {CANVAS_H}, -{PIVOT[0]}, -{PIVOT[1]}, {CANVAS_W}, {CANVAS_H});
    ctx.restore();
  }}
  info.textContent = `f${{String(frame).padStart(2,'0')}} / ${{COUNT}}`;
  requestAnimationFrame(loop);
}}
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    (out_dir / "preview.html").write_text(html, encoding="utf-8")


def save_gif(frames: list[Image.Image], path: Path, fps: int, bg: tuple[int, int, int] | None = None) -> None:
    gif_frames: list[Image.Image] = []
    for fr in frames:
        if bg is not None:
            comp = Image.new("RGBA", fr.size, (*bg, 255))
            comp.alpha_composite(fr)
            gif_frames.append(comp.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT))
        else:
            alpha = fr.getchannel("A")
            p_im = fr.convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT)
            mask = Image.eval(alpha, lambda a: 255 if a < 28 else 0)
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


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    xs, ys = make_grid()
    frames = [render_frame(i, xs, ys) for i in range(FRAME_COUNT)]

    for i, fr in enumerate(frames):
        fr.save(OUT_DIR / f"fireball_{i:02d}.png")

    sheet = Image.new("RGBA", (CANVAS_W * FRAME_COUNT, CANVAS_H), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * CANVAS_W, 0))
    sheet.save(OUT_DIR / "fireball_sheet.png")

    save_gif(frames, OUT_DIR / "fireball.gif", FPS, bg=None)
    save_gif(frames, OUT_DIR / "fireball_preview_dark.gif", FPS, bg=(20, 24, 32))
    make_contact_sheet(frames).save(OUT_DIR / "contact.png")

    meta = {
        "effect": "vfx_fireball_straight",
        "kind": "projectile",
        "frames": FRAME_COUNT,
        "fps": FPS,
        "frame_ms": round(1000 / FPS, 2),
        "canvas": [CANVAS_W, CANVAS_H],
        "pivot": list(PIVOT),
        "facing": "right",
        "loop": True,
        "files": {
            "frames": [f"fireball_{i:02d}.png" for i in range(FRAME_COUNT)],
            "sheet": "fireball_sheet.png",
            "gif": "fireball.gif",
            "gif_dark": "fireball_preview_dark.gif",
            "contact": "contact.png",
            "preview": "preview.html",
        },
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_preview_html(OUT_DIR)
    print(f"Generated vfx_fireball_straight ({FRAME_COUNT} frames @ {FPS} fps) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
