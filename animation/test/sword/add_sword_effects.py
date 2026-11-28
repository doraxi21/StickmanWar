import os
import glob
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


def find_shoulder(img: Image.Image):
    """Ước lượng vị trí vai từ phần đầu (vùng đen trên cùng)."""
    arr = np.array(img)
    alpha = arr[:, :, 3] > 20
    # Pixel đen của stickman (R<30, G<30, B<30)
    black_mask = alpha & (arr[:, :, 0] < 30) & (arr[:, :, 1] < 30) & (arr[:, :, 2] < 30)
    ys, xs = np.where(black_mask)
    if len(xs) == 0:
        return None
    top_y = float(np.min(ys))
    # Đầu cao khoảng ~34px, vai nằm dưới đỉnh đầu khoảng ~42px
    shoulder_y = top_y + 42.0
    # Lấy trung bình X của các pixel đen quanh vùng vai
    band = black_mask & (np.arange(arr.shape[0])[:, None] >= shoulder_y - 4) & (
        np.arange(arr.shape[0])[:, None] <= shoulder_y + 4
    )
    bys, bxs = np.where(band)
    if len(bxs) == 0:
        return float(np.mean(xs)), shoulder_y
    return float(np.mean(bxs)), shoulder_y


def add_second_hand(img: Image.Image, hilt: tuple[float, float], shoulder: tuple[float, float]) -> Image.Image:
    """Vẽ thêm cánh tay thứ 2 từ vai tới chuôi kiếm để tạo dáng cầm kiếm 2 tay."""
    out = img.copy()
    draw = ImageDraw.Draw(out)
    sx, sy = shoulder
    hx, hy = hilt
    # Khuỷu tay hơi gập xuống/ra trước một chút để không trùng hoàn toàn với tay chính
    mx = (sx + hx) * 0.5 - 4.0
    my = (sy + hy) * 0.5 + 8.0
    # Vẽ tay đen (độ dày ~7px khớp với stickman 400x400)
    draw.line([(sx, sy), (mx, my), (hx, hy)], fill=(0, 0, 0, 255), width=7, joint="curve")
    # Bo tròn khớp khuỷu tay và bàn tay
    r = 3.5
    draw.ellipse([mx - r, my - r, mx + r, my + r], fill=(0, 0, 0, 255))
    draw.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(0, 0, 0, 255))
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
        # Chuyển sang palette có 1 màu làm transparent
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


def process_animation(anim_name: str, slash_map: dict[int, tuple[int, float, int, int]], duration_ms: int = 75):
    src_anim = os.path.join(SRC_DIR, anim_name)
    out_anim = os.path.join(OUT_DIR, anim_name)
    os.makedirs(out_anim, exist_ok=True)

    slash_frames = load_slash_frames()
    frame_paths = sorted(glob.glob(os.path.join(src_anim, f"{anim_name}_*.png")))
    frame_paths = [p for p in frame_paths if not p.endswith("_sheet.png")]

    out_frames = []
    for idx, fpath in enumerate(frame_paths):
        img = Image.open(fpath).convert("RGBA")
        hilt = find_sword_hilt(img)
        shoulder = find_shoulder(img)
        if hilt is not None and shoulder is not None:
            img = add_second_hand(img, hilt, shoulder)

        if idx in slash_map and hilt is not None:
            s_idx, scale, ox, oy = slash_map[idx]
            if 0 <= s_idx < len(slash_frames):
                s_fr = slash_frames[s_idx]
                if scale != 1.0:
                    nw, nh = int(s_fr.width * scale), int(s_fr.height * scale)
                    s_fr = s_fr.resize((nw, nh), Image.Resampling.LANCZOS)
                # Đặt tâm vệt chém: căn vào chuôi kiếm (hilt), offset thêm ox/oy
                # Pivot của crescent trong sheet ~ (cx=0.42, cy=0.48) của frame 120px
                px = int(hilt[0] - s_fr.width * 0.42 + ox)
                py = int(hilt[1] - s_fr.height * 0.48 + oy)
                # Composite slash BEHIND character (draw underneath, then paste char on top)
                bg = Image.new("RGBA", img.size, (0, 0, 0, 0))
                bg.paste(s_fr, (px, py), s_fr)
                # Merge: slash on bottom, character on top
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

    print(f"Processed {anim_name}: {len(out_frames)} frames (2-hand + transparent) -> {out_anim}")


def main():
    # attack: slash frames ghép vào lúc kiếm chém ra phía trước
    # Sword tip ở ~(343, 198) frame 4; hilt ~(253, 210)
    # Slash pivot (cx=0.42, cy=0.48) × scale 1.2 × 120 = 144px → (60, 69)
    # px = tip_x - pivot_x + extra_right_push
    # ox = tip_x - (hilt_x - pivot_x) = 343 - (253-60) = 150... but pivot IS used as:
    # px = int(hilt[0] - s_fr.width*0.42 + ox) = 253 - 60 + ox
    # We want px + 60 ≈ 343 → px ≈ 283 → 193 + ox = 283 → ox = 90
    # oy: py = 210 - 69 + oy; we want py + 69 ≈ 198 → py ≈ 129 → 141 + oy = 129 → oy = -12
    attack_map = {
        4: (2, 1.2, 90, -12),   # peak: slash bao quanh đầu lưỡi kiếm
        5: (4, 1.2, 100, -5),   # retract: dịch phải thêm chút (kiếm đẩy ra)
        6: (6, 1.2, 108,  2),   # wisp cuối
    }
    process_animation("attack", attack_map, duration_ms=75)

    # leap_attack: kiếm vung từ trên xuống dưới
    leap_map = {
        6: (2, 1.2,  85, -18),
        7: (4, 1.2,  95,  -8),
        8: (6, 1.2, 105,   2),
    }
    process_animation("leap_attack", leap_map, duration_ms=75)


if __name__ == "__main__":
    main()
