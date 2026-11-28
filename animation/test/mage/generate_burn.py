"""
Generate burn (thiêu đốt) overlay effect for Mage — Stickman War.

Output sizes (theo EFFECTS.md):
  burn_md  : 80×160 px  — Sparta, Mage, Sword, Archer, Miner
  burn_lg  : 100×200 px — Giant (trước khi scale in-engine)

8 frames, 80 ms/frame, loop vô hạn.
Lửa nhảy từ đáy lên, alpha fade ở rìa và đỉnh.
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

# ── Reproducible noise ───────────────────────────────────────────────────────
random.seed(42)

FRAME_COUNT = 8
DURATION_MS = 80
SS = 2  # supersampling

# Output sizes (before SS)
SIZES = {
    "md": (80, 160),   # most units
    "lg": (100, 200),  # giant
}

OUT_BASE = os.path.join("animation", "black", "mage", "burn")


# ── Color helpers ─────────────────────────────────────────────────────────────

def lerp(a, b, t):
    return a + (b - a) * t


def flame_color(height_ratio, flicker):
    """
    height_ratio: 0.0 = bottom (hottest), 1.0 = tip (coolest/transparent)
    flicker: 0..1 random noise per pixel
    Returns RGBA.
    """
    # Core color ramp: white-yellow → orange → red → transparent
    t = max(0.0, min(1.0, height_ratio + flicker * 0.15))

    if t < 0.25:
        # white-yellow core
        r = 255
        g = int(lerp(255, 200, t / 0.25))
        b = int(lerp(220, 60, t / 0.25))
    elif t < 0.55:
        # orange
        tt = (t - 0.25) / 0.30
        r = 255
        g = int(lerp(200, 100, tt))
        b = int(lerp(60, 10, tt))
    elif t < 0.80:
        # deep red
        tt = (t - 0.55) / 0.25
        r = int(lerp(255, 160, tt))
        g = int(lerp(100, 20, tt))
        b = 10
    else:
        # fade out at tip
        tt = (t - 0.80) / 0.20
        r = int(lerp(160, 80, tt))
        g = int(lerp(20, 0, tt))
        b = 0

    # Alpha: full at bottom, fade to 0 at tip
    alpha = int(255 * max(0.0, 1.0 - t * 1.1))
    # Edge fade (horizontal): handled by blur pass
    return (r, g, b, alpha)


# ── Flame tongue builder ──────────────────────────────────────────────────────

def build_flame_frame(W, H, frame_idx, num_tongues=5):
    """
    Draw flame tongues rising from the bottom.
    W, H are the HIGH-RES (after SS) dimensions.
    Returns RGBA Image.
    """
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Each tongue: a vertical column of pixels with sinusoidal sway
    phase = (frame_idx / FRAME_COUNT) * math.tau

    for tongue_i in range(num_tongues):
        # Tongue center X: distributed across width
        base_x = int(W * (tongue_i + 0.5) / num_tongues)
        # Height of this tongue (varies by frame + tongue index)
        tongue_phase = phase + tongue_i * (math.tau / num_tongues)
        height_frac = 0.55 + 0.30 * math.sin(tongue_phase) + 0.08 * math.sin(tongue_phase * 2.3 + 1.1)
        tongue_h = int(H * height_frac)

        width_base = max(8, W // num_tongues - 2)

        for y_off in range(tongue_h):
            # y_off=0 is base (bottom), increases upward
            yr = y_off / tongue_h  # 0=base, 1=tip

            # Sway: tongue leans left/right as it rises
            sway = math.sin(tongue_phase + yr * math.pi * 1.5) * width_base * 0.4 * yr
            cx = base_x + sway

            # Width narrows toward tip
            half_w = max(1, int(width_base * 0.5 * (1.0 - yr ** 1.4)))

            # Draw a horizontal sliver
            y_draw = H - 1 - y_off  # flip: 0 is bottom in image coords
            for dx in range(-half_w, half_w + 1):
                px = int(cx + dx)
                if 0 <= px < W and 0 <= y_draw < H:
                    # Edge fade within tongue
                    edge_t = abs(dx) / max(1, half_w)
                    flicker = random.uniform(0, 0.12)
                    base_height_ratio = yr
                    # Blend height with edge for color
                    color_ratio = base_height_ratio * (0.7 + 0.3 * edge_t)
                    r, g, b, a = flame_color(color_ratio, flicker)
                    # Edge alpha taper
                    a = int(a * (1.0 - edge_t ** 2))
                    if a > 0:
                        # Alpha-composite onto existing pixel
                        cur = img.getpixel((px, y_draw))
                        # Simple over blend
                        fa = a / 255.0
                        ba = cur[3] / 255.0
                        out_a = fa + ba * (1 - fa)
                        if out_a > 0:
                            nr = int((r * fa + cur[0] * ba * (1 - fa)) / out_a)
                            ng = int((g * fa + cur[1] * ba * (1 - fa)) / out_a)
                            nb = int((b * fa + cur[2] * ba * (1 - fa)) / out_a)
                            na = int(out_a * 255)
                            img.putpixel((px, y_draw), (nr, ng, nb, na))

    # Soft blur for organic feel
    img = img.filter(ImageFilter.GaussianBlur(radius=SS * 1.4))
    return img


# ── GIF helper ────────────────────────────────────────────────────────────────

def to_clean_gif_frame(rgba_img):
    alpha = rgba_img.getchannel("A")
    mask = alpha.point(lambda a: 255 if a < 20 else 0, mode="1")
    rgb = rgba_img.convert("RGB").quantize(colors=255)
    rgb.paste(255, mask=mask)
    rgb.info["transparency"] = 255
    return rgb


# ── Main ──────────────────────────────────────────────────────────────────────

def generate_burn(size_key):
    W_out, H_out = SIZES[size_key]
    W, H = W_out * SS, H_out * SS

    out_dir = os.path.join(OUT_BASE, f"burn_{size_key}")
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, f))

    frames_rgba = []
    random.seed(42)  # Reset per size for consistency
    for i in range(FRAME_COUNT):
        hi_res = build_flame_frame(W, H, i)
        frame = hi_res.resize((W_out, H_out), Image.Resampling.LANCZOS)
        frames_rgba.append(frame)
        frame.save(os.path.join(out_dir, f"burn_{size_key}_{i:02d}.png"))

    # Spritesheet
    sheet = Image.new("RGBA", (W_out * FRAME_COUNT, H_out), (0, 0, 0, 0))
    for i, fr in enumerate(frames_rgba):
        sheet.paste(fr, (i * W_out, 0))
    sheet.save(os.path.join(out_dir, f"burn_{size_key}_sheet.png"))

    # GIF
    gif_frames = [to_clean_gif_frame(fr) for fr in frames_rgba]
    gif_frames[0].save(
        os.path.join(out_dir, f"burn_{size_key}.gif"),
        save_all=True,
        append_images=gif_frames[1:],
        duration=DURATION_MS,
        loop=0,
        disposal=2,
        transparency=255,
    )
    print(f"  burn_{size_key}: {FRAME_COUNT} frames @ {W_out}x{H_out}px → {out_dir}")


def main():
    print("Generating burn effect...")
    for key in SIZES:
        generate_burn(key)
    print("Done.")


if __name__ == "__main__":
    main()
