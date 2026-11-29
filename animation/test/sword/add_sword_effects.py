import os
import glob
import math
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "..", ".."))
SRC_DIR = os.path.join(ROOT_DIR, "animation", "black", "sword")
OUT_DIR = os.path.join(ROOT_DIR, "animation", "test", "sword")
SLASH_SHEET = os.path.join(OUT_DIR, "slash_sword", "slash_sword_strip.png")


def find_sword_hilt(img: Image.Image):
    """Tìm vị trí chuôi kiếm (màu vàng nâu)."""
    arr = np.array(img)
    alpha = arr[:, :, 3] > 20
    hilt_mask = alpha & (arr[:, :, 0] > 120) & (arr[:, :, 1] > 60) & (arr[:, :, 2] < 60)
    ys, xs = np.where(hilt_mask)
    if len(xs) == 0:
        return None
    return float(np.mean(xs)), float(np.mean(ys))


def find_shoulder(img: Image.Image, hilt: tuple[float, float] | None = None):
    """Ước lượng vai. Fallback theo hilt cho các pose nhảy/cúi."""
    arr = np.array(img)
    alpha = arr[:, :, 3] > 20
    black_mask = alpha & (arr[:, :, 0] < 30) & (arr[:, :, 1] < 30) & (arr[:, :, 2] < 30)
    ys, xs = np.where(black_mask)
    if len(xs) == 0:
        return None
    top_y = float(np.min(ys))
    shoulder_y = top_y + 42.0
    band = black_mask & (np.arange(arr.shape[0])[:, None] >= shoulder_y - 4) & (
        np.arange(arr.shape[0])[:, None] <= shoulder_y + 4
    )
    bys, bxs = np.where(band)
    sx = float(np.mean(bxs)) if len(bxs) else float(np.mean(xs))
    shoulder = (sx, shoulder_y)

    if hilt is not None:
        dist = math.hypot(shoulder[0] - hilt[0], shoulder[1] - hilt[1])
        if dist < 25.0 or shoulder[1] > hilt[1] + 10.0:
            # top_y + 42 hỏng khi nhân vật nhảy/cúi: kéo vai về phía thân từ hilt.
            target_x, target_y = hilt[0] - 38.0, hilt[1] - 28.0
            yy, xx = np.indices(arr.shape[:2])
            radius = np.hypot(xx - hilt[0], yy - hilt[1])
            candidates = black_mask & (radius >= 20.0) & (radius <= 75.0)
            if candidates.any():
                score = np.hypot(xx[candidates] - target_x, yy[candidates] - target_y)
                idx = int(np.argmin(score))
                shoulder = (float(xx[candidates][idx]), float(yy[candidates][idx]))
    return shoulder


def add_legacy_second_hand(img: Image.Image, hilt: tuple[float, float], shoulder: tuple[float, float]) -> Image.Image:
    """Nét tay cũ, chỉ dùng cho leap_attack (đã duyệt)."""
    out = img.copy()
    draw = ImageDraw.Draw(out)
    sx, sy = shoulder
    hx, hy = hilt
    ex, ey = hx - 3.0, hy + 3.0
    mx = (sx + ex) * 0.5 - 8.0
    my = (sy + ey) * 0.5 + 12.0
    draw.line([(sx, sy), (mx, my), (ex, ey)], fill=(0, 0, 0, 255), width=7, joint="curve")
    r = 3.5
    draw.ellipse([mx - r, my - r, mx + r, my + r], fill=(0, 0, 0, 255))
    draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(0, 0, 0, 255))
    return out


def draw_two_arm_region(
    img: Image.Image,
    hilt: tuple[float, float],
    shoulder: tuple[float, float],
    width: float = 9.0,
    elbow: float = 0.45,
) -> Image.Image:
    """Miền hai tay cho attack: biên trên một đoạn, biên dưới gập tại khủy.

    Trục u đi từ vai tới hilt (world y-up); v là pháp tuyến ảnh, dương ở dưới
    miền tay. Hai biên hội tụ về hilt, khủy nằm ở elbow*L. Góc của kiếm chính
    là hướng u, nên sau này chỉ cần xoay u/v theo góc mới.
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)
    sx, sy = shoulder
    hx, hy = hilt
    ux, uy = hx - sx, hy - sy
    length = math.hypot(ux, uy)
    if length < 1.0:
        return out
    vx, vy = -uy / length, ux / length

    def at(t: float, v: float) -> tuple[float, float]:
        return (sx + ux * t + vx * v, sy + uy * t + vy * v)

    steps = 14
    upper = [at(t, -width * (1.0 - t)) for t in np.linspace(0.0, 1.0, steps)]
    lower = []
    for t in np.linspace(0.0, 1.0, steps):
        if t <= elbow:
            v = width * (1.0 - 0.35 * t / elbow)
        else:
            v = width * 0.65 * (1.0 - t) / (1.0 - elbow)
        lower.append(at(t, v))
    draw.polygon(upper + lower[::-1], fill=(0, 0, 0, 255))
    kx, ky = at(elbow, width * 0.65)
    r = 3.0
    draw.ellipse([kx - r, ky - r, kx + r, ky + r], fill=(0, 0, 0, 255))
    return out


def load_slash_frames() -> list[Image.Image]:
    """Đọc 8 frame trong suốt từ slash_sword_strip.png (960x120, 8 frame × 120px)."""
    sheet = Image.open(SLASH_SHEET).convert("RGBA")
    w, h = sheet.size
    frame_w = h  # each frame is h×h (square)
    n = w // frame_w
    return [sheet.crop((i * frame_w, 0, (i + 1) * frame_w, h)) for i in range(n)]


def save_transparent_gif(frames: list[Image.Image], out_path: str, duration_ms: int = 75):
    """Lưu GIF nền trong suốt (alpha=0 -> transparent, disposal=2)."""
    pal_frames = []
    for fr in frames:
        rgba = fr.convert("RGBA")
        alpha = rgba.getchannel("A")
        p_img = rgba.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE, colors=255)
        mask = Image.eval(alpha, lambda a: 255 if a <= 128 else 0)
        p_img.paste(255, mask)
        p_img.info["transparency"] = 255
        pal_frames.append(p_img)

    pal_frames[0].save(
        out_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=duration_ms,
        loop=0,
        disposal=2,
        transparency=255,
    )


def clamp_placement(
    hilt: tuple[float, float],
    slash_img: Image.Image,
    canvas_w: int,
    canvas_h: int,
    ox: int,
    oy: int,
    margin: int = 2,
) -> tuple[int, int]:
    """Giữ toàn bộ vệt chém trong khung frame, lùi effect khi đầu kiếm quá sát lề."""
    arr = np.array(slash_img)
    ys, xs = np.where(arr[:, :, 3] > 20)
    px = int(round(hilt[0] - slash_img.width * 0.42 + ox))
    py = int(round(hilt[1] - slash_img.height * 0.48 + oy))
    if len(xs) == 0 or len(ys) == 0:
        return px, py
    px = max(margin - int(xs.min()), min(px, canvas_w - 1 - margin - int(xs.max())))
    py = max(margin - int(ys.min()), min(py, canvas_h - 1 - margin - int(ys.max())))
    return px, py


def process_animation(
    anim_name: str,
    slash_map: dict[int, tuple[int, float, int, int]],
    duration_ms: int = 75,
    src_dir: str = SRC_DIR,
    out_dir: str = OUT_DIR,
    slash_frames: list[Image.Image] | None = None,
    arm_style: str = "legacy",
):
    src_anim = os.path.join(src_dir, anim_name)
    out_anim = os.path.join(out_dir, anim_name)
    os.makedirs(out_anim, exist_ok=True)

    if slash_frames is None:
        slash_frames = load_slash_frames()
    frame_paths = sorted(glob.glob(os.path.join(src_anim, f"{anim_name}_*.png")))
    frame_paths = [p for p in frame_paths if not p.endswith("_sheet.png")]

    out_frames = []
    for idx, fpath in enumerate(frame_paths):
        img = Image.open(fpath).convert("RGBA")
        original = img.copy()
        hilt = find_sword_hilt(img)
        shoulder = find_shoulder(img, hilt)
        if hilt is not None and shoulder is not None:
            if arm_style == "region":
                img = draw_two_arm_region(img, hilt, shoulder)
            else:
                img = add_legacy_second_hand(img, hilt, shoulder)
            # Tay mới chỉ được phủ lên nền/đường đen cũ; giữ nguyên vàng, lưỡi kiếm, phụ tùng.
            src_arr = np.array(original)
            hand_arr = np.array(img)
            dark = (src_arr[:, :, 3] > 20) & (src_arr[:, :, 0] < 30) & (src_arr[:, :, 1] < 30) & (src_arr[:, :, 2] < 30)
            colored = (src_arr[:, :, 3] > 20) & ~dark
            hand_arr[colored] = src_arr[colored]
            img = Image.fromarray(hand_arr, "RGBA")

        if idx in slash_map and hilt is not None:
            s_idx, scale, ox, oy = slash_map[idx]
            if 0 <= s_idx < len(slash_frames):
                s_fr = slash_frames[s_idx]
                if scale != 1.0:
                    nw, nh = int(s_fr.width * scale), int(s_fr.height * scale)
                    s_fr = s_fr.resize((nw, nh), Image.Resampling.LANCZOS)
                px, py = clamp_placement(hilt, s_fr, img.width, img.height, ox, oy)
                # Composite slash BEHIND character (draw underneath, then paste char on top)
                bg = Image.new("RGBA", img.size, (0, 0, 0, 0))
                bg.paste(s_fr, (px, py), s_fr)
                img = Image.alpha_composite(bg, img)

        img.save(os.path.join(out_anim, os.path.basename(fpath)))
        out_frames.append(img)

    if out_frames:
        w, h = out_frames[0].size
        sheet = Image.new("RGBA", (w * len(out_frames), h), (0, 0, 0, 0))
        for i, fr in enumerate(out_frames):
            sheet.paste(fr, (i * w, 0))
        sheet.save(os.path.join(out_anim, f"{anim_name}_sheet.png"))
        save_transparent_gif(out_frames, os.path.join(out_anim, f"{anim_name}.gif"), duration_ms)

    print(f"Processed {anim_name}: {len(out_frames)} frames (2-hand + clamped effect) -> {out_anim}")


def main():
    # attack: slash frames ghép vào lúc kiếm chém ra phía trước.
    # Pivot của crescent ~ (0.42, 0.48); ox/oy căn theo đầu lưỡi kiếm,
    # clamp_placement lùi effect lại nếu bbox vượt quá 398px.
    attack_map = {
        4: (2, 1.2, 90, -12),
        5: (4, 1.2, 100, -5),
        6: (6, 1.2, 108, 2),
    }
    process_animation("attack", attack_map, duration_ms=75, arm_style="region")

    # leap_attack: kiếm vung từ trên xuống dưới, đầu kiếm sát lề phải hơn.
    leap_map = {
        6: (2, 1.2, 85, -18),
        7: (4, 1.2, 95, -8),
        8: (6, 1.2, 105, 2),
    }
    process_animation("leap_attack", leap_map, duration_ms=75)


if __name__ == "__main__":
    main()
