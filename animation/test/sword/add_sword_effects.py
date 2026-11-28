import os
import math
import glob
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "..", ".."))
SRC_DIR = os.path.join(ROOT_DIR, "animation", "black", "sword")
OUT_DIR = os.path.join(ROOT_DIR, "animation", "test", "sword")


def find_sword_anchor_and_tip(img: Image.Image):
    """Tìm vị trí chuôi kiếm (màu vàng nâu) và mũi kiếm (pixel xa nhất phía trước/trên)."""
    arr = np.array(img)
    alpha = arr[:, :, 3] > 20
    # Chuôi kiếm có màu vàng nâu: R > 120, G > 60, B < 60
    hilt_mask = alpha & (arr[:, :, 0] > 120) & (arr[:, :, 1] > 60) & (arr[:, :, 2] < 60)
    ys, xs = np.where(hilt_mask)
    if len(xs) == 0:
        return None, None
    hx, hy = float(np.mean(xs)), float(np.mean(ys))

    # Tìm các pixel không trong suốt cách chuôi > 25px (để lấy lưỡi kiếm)
    bys, bxs = np.where(alpha)
    dists = np.hypot(bxs - hx, bys - hy)
    # Lưỡi kiếm thường dài ~60-95px tính từ chuôi, nằm phía bên phải hoặc phía trên
    blade_mask = (dists > 25) & (dists < 110)
    if not np.any(blade_mask):
        return (hx, hy), None
    idx = np.argmax(dists[blade_mask])
    tx = float(bxs[blade_mask][idx])
    ty = float(bys[blade_mask][idx])
    return (hx, hy), (tx, ty)


def draw_crescent_trail(
    base_img: Image.Image,
    pivot: tuple[float, float],
    angle_start: float,
    angle_end: float,
    radius_outer: float,
    thickness: float,
    color_outer: tuple[int, int, int],
    color_inner: tuple[int, int, int],
    alpha_scale: float = 1.0,
    steps: int = 48,
) -> Image.Image:
    """Vẽ vệt chém hình lưỡi liềm nhọn 2 đầu, chuyển sắc từ ngoài vào lõi."""
    w, h = base_img.size
    # Vẽ trên canvas 2x để chống răng cưa mượt
    scale = 2
    overlay = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    cx, cy = pivot[0] * scale, pivot[1] * scale
    r_out = radius_outer * scale
    thick = thickness * scale

    # Tạo polygon lưỡi liềm
    outer_pts = []
    inner_pts = []
    for i in range(steps + 1):
        t = i / steps
        ang = angle_start + (angle_end - angle_start) * t
        # Độ dày: nhọn ở đuôi (t=0), phình ở gần đầu (t=0.75), nhọn ở mũi (t=1)
        profile = math.sin(math.pi * (t ** 0.7))
        ro = r_out
        ri = r_out - thick * profile
        outer_pts.append((cx + math.cos(ang) * ro, cy + math.sin(ang) * ro))
        inner_pts.append((cx + math.cos(ang) * ri, cy + math.sin(ang) * ri))

    poly_outer = outer_pts + list(reversed(inner_pts))
    a_out = int(200 * alpha_scale)
    draw.polygon(poly_outer, fill=(color_outer[0], color_outer[1], color_outer[2], a_out))

    # Lõi sáng bên trong
    core_outer = []
    core_inner = []
    for i in range(steps + 1):
        t = i / steps
        ang = angle_start + (angle_end - angle_start) * t
        profile = math.sin(math.pi * (t ** 0.7))
        ro = r_out - thick * 0.15 * profile
        ri = r_out - thick * 0.65 * profile
        core_outer.append((cx + math.cos(ang) * ro, cy + math.sin(ang) * ro))
        core_inner.append((cx + math.cos(ang) * ri, cy + math.sin(ang) * ri))

    poly_core = core_outer + list(reversed(core_inner))
    a_in = int(245 * alpha_scale)
    draw.polygon(poly_core, fill=(color_inner[0], color_inner[1], color_inner[2], a_in))

    overlay = overlay.resize((w, h), Image.Resampling.LANCZOS)
    # Đặt trail nằm dưới nhân vật hoặc đè nhẹ: ở đây đặt đè lên để thấy rõ vệt kiếm
    return Image.alpha_composite(base_img.convert("RGBA"), overlay)


def process_animation(anim_name: str, trail_specs: dict[int, dict], duration_ms: int = 75):
    src_anim = os.path.join(SRC_DIR, anim_name)
    out_anim = os.path.join(OUT_DIR, anim_name)
    os.makedirs(out_anim, exist_ok=True)

    frame_paths = sorted(glob.glob(os.path.join(src_anim, f"{anim_name}_*.png")))
    frame_paths = [p for p in frame_paths if not p.endswith("_sheet.png")]

    out_frames = []
    for idx, fpath in enumerate(frame_paths):
        img = Image.open(fpath).convert("RGBA")
        if idx in trail_specs:
            spec = trail_specs[idx]
            hilt, tip = find_sword_anchor_and_tip(img)
            if hilt is not None:
                pivot = (hilt[0] + spec.get("dx", 0), hilt[1] + spec.get("dy", 0))
                img = draw_crescent_trail(
                    img,
                    pivot=pivot,
                    angle_start=spec["a0"],
                    angle_end=spec["a1"],
                    radius_outer=spec["r"],
                    thickness=spec["thick"],
                    color_outer=spec.get("c_out", (180, 220, 255)),
                    color_inner=spec.get("c_in", (255, 255, 255)),
                    alpha_scale=spec.get("alpha", 1.0),
                )
        out_path = os.path.join(out_anim, os.path.basename(fpath))
        img.save(out_path)
        out_frames.append(img)

    # Tạo sheet
    if out_frames:
        w, h = out_frames[0].size
        sheet = Image.new("RGBA", (w * len(out_frames), h), (0, 0, 0, 0))
        for i, fr in enumerate(out_frames):
            sheet.paste(fr, (i * w, 0))
        sheet.save(os.path.join(out_anim, f"{anim_name}_sheet.png"))

        # Tạo GIF
        gif_frames = []
        for fr in out_frames:
            bg = Image.new("RGBA", fr.size, (255, 255, 255, 255))
            bg.paste(fr, (0, 0), fr)
            gif_frames.append(bg.convert("RGB"))
        gif_frames[0].save(
            os.path.join(out_anim, f"{anim_name}.gif"),
            save_all=True,
            append_images=gif_frames[1:],
            duration=duration_ms,
            loop=0,
        )
    print(f"Processed {anim_name}: {len(out_frames)} frames -> {out_anim}")


def main():
    # attack: chém từ trên xuống (frame 04, 05, 06)
    attack_trails = {
        4: {"a0": -1.35, "a1": -0.05, "r": 86, "thick": 22, "alpha": 0.90, "dx": -4, "dy": 4},
        5: {"a0": -0.85, "a1": 0.45, "r": 88, "thick": 24, "alpha": 0.95, "dx": -6, "dy": 2},
        6: {"a0": -0.25, "a1": 0.55, "r": 84, "thick": 14, "alpha": 0.45, "dx": -4, "dy": 2},
    }
    process_animation("attack", attack_trails, duration_ms=75)

    # leap_attack: nhảy bổ kiếm từ trên đầu xuống sát đất (frame 06, 07, 08)
    leap_trails = {
        6: {"a0": -1.65, "a1": -0.25, "r": 92, "thick": 26, "alpha": 0.90, "dx": -6, "dy": 4},
        7: {"a0": -1.10, "a1": 0.15, "r": 94, "thick": 28, "alpha": 0.95, "dx": -6, "dy": 2},
        8: {"a0": -0.40, "a1": 0.55, "r": 90, "thick": 16, "alpha": 0.50, "dx": -4, "dy": 0},
    }
    process_animation("leap_attack", leap_trails, duration_ms=75)


if __name__ == "__main__":
    main()
