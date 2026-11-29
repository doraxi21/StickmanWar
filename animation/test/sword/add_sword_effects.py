import os
import glob
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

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


def _thin(mask: np.ndarray) -> np.ndarray:
    """Zhang-Suen thinning: rút khối đen xuống xương 1px để tìm khớp nối."""
    img = mask.astype(np.uint8).copy()
    for _ in range(200):
        changed = False
        for step in (0, 1):
            p = np.pad(img, 1)
            q = [p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:],
                 p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2]]
            b = sum(q)
            a = sum(((q[i] == 0) & (q[(i + 1) % 8] == 1)).astype(np.uint8) for i in range(8))
            if step == 0:
                c = (img == 1) & (b >= 2) & (b <= 6) & (a == 1) & (q[0] * q[2] * q[4] == 0) & (q[2] * q[4] * q[6] == 0)
            else:
                c = (img == 1) & (b >= 2) & (b <= 6) & (a == 1) & (q[0] * q[2] * q[6] == 0) & (q[0] * q[4] * q[6] == 0)
            if c.any():
                img[c] = 0
                changed = True
        if not changed:
            break
    return img.astype(bool)


def _cluster(points: list[tuple[float, float]], radius: float = 12.0) -> list[tuple[float, float]]:
    """Gom pixel khớp nối gần nhau thành một tâm khớp."""
    clusters: list[list[float]] = []
    for x, y in points:
        for c in clusters:
            if (x - c[0]) ** 2 + (y - c[1]) ** 2 <= radius ** 2:
                c[0] = (c[0] * c[2] + x) / (c[2] + 1)
                c[1] = (c[1] * c[2] + y) / (c[2] + 1)
                c[2] += 1
                break
        else:
            clusters.append([float(x), float(y), 1.0])
    return [(c[0], c[1]) for c in clusters]


def find_body_parts(img: Image.Image) -> dict | None:
    """Đọc cấu trúc stickman: 1 đầu, 1 thân, 2 chân, 1 tay cầm kiếm.

    Trả về các khớp thật lấy từ xương ảnh thay vì heuristic top_y + 42.
    """
    arr = np.array(img)
    alpha = arr[:, :, 3] > 20
    mask = alpha & (arr[:, :, 0] < 40) & (arr[:, :, 1] < 40) & (arr[:, :, 2] < 40)
    if not mask.any():
        return None

    skeleton = _thin(mask)
    neighbours = ndi.convolve(skeleton.astype(int), np.ones((3, 3), int), mode="constant") - skeleton.astype(int)
    end_y, end_x = np.where(skeleton & (neighbours == 1))
    joint_y, joint_x = np.where(skeleton & (neighbours >= 3))
    ends = [(float(x), float(y)) for x, y in zip(end_x, end_y)]
    joints = _cluster([(float(x), float(y)) for x, y in zip(joint_x, joint_y)])

    dist_map = ndi.distance_transform_edt(mask)
    head_y, head_x = np.unravel_index(int(np.argmax(dist_map)), dist_map.shape)
    head = (float(head_x), float(head_y))
    hilt = find_sword_hilt(img)

    near_head = [j for j in joints if math.hypot(j[0] - head[0], j[1] - head[1]) >= 4.0]
    shoulder = min(near_head, key=lambda j: math.hypot(j[0] - head[0], j[1] - head[1])) if near_head else head
    below = [j for j in joints if j[1] > shoulder[1] + 10.0]
    hip = min(below, key=lambda j: math.hypot(j[0] - shoulder[0], j[1] - shoulder[1])) if below else shoulder
    feet = [p for p in ends if p[1] > hip[1] + 40.0]
    others = [p for p in ends if p not in feet and math.hypot(p[0] - head[0], p[1] - head[1]) > 8.0]
    tip = max(others, key=lambda p: math.hypot(p[0] - hilt[0], p[1] - hilt[1])) if (hilt and others) else None

    # Khuỷu của tay có sẵn: khớp nằm giữa vai và hilt, lệch nhiều nhất khỏi
    # đường thẳng nối hai điểm đó. Tay thêm sẽ gập về phía ngược lại.
    arm_elbow = None
    if hilt is not None:
        ux, uy = hilt[0] - shoulder[0], hilt[1] - shoulder[1]
        length_sq = ux * ux + uy * uy
        if length_sq > 1.0:
            best_off = -1.0
            for j in joints:
                d_hilt = math.hypot(j[0] - hilt[0], j[1] - hilt[1])
                d_shoulder = math.hypot(j[0] - shoulder[0], j[1] - shoulder[1])
                d_hip = math.hypot(j[0] - hip[0], j[1] - hip[1])
                if not (10.0 <= d_hilt <= 75.0 and d_shoulder >= 12.0 and d_hip >= 8.0):
                    continue
                t = ((j[0] - shoulder[0]) * ux + (j[1] - shoulder[1]) * uy) / length_sq
                if not (0.15 <= t <= 0.90):
                    continue
                off = abs((j[0] - shoulder[0]) * uy - (j[1] - shoulder[1]) * ux) / math.sqrt(length_sq)
                if off > best_off:
                    best_off = off
                    arm_elbow = j

    return {
        "head": head,
        "shoulder": shoulder,
        "hip": hip,
        "feet": feet,
        "sword_tip": tip,
        "hilt": hilt,
        "arm_elbow": arm_elbow,
        "joints": joints,
    }


def draw_two_segment_arm(
    img: Image.Image,
    hilt: tuple[float, float],
    shoulder: tuple[float, float],
    hip: tuple[float, float],
    offset: float = 26.0,
    width: int = 6,
) -> Image.Image:
    """Tay thứ 2: bắp tay + cẳng tay, đi từ vai bên kia của thân tới hilt."""
    out = img.copy()
    draw = ImageDraw.Draw(out)
    arr = np.array(img)
    occupied = (arr[:, :, 3] > 20) & (arr[:, :, 0] < 40) & (arr[:, :, 1] < 40) & (arr[:, :, 2] < 40)

    # Vai thứ 2 nằm lệ 10px theo pháp tuyến của thân, chọn phía xa kiếm hơn
    # để hai tay không trùng nét khi kiếm đưa sát đầu.
    body_x, body_y = shoulder[0] - hip[0], shoulder[1] - hip[1]
    body_len = math.hypot(body_x, body_y)
    if body_len < 1.0:
        return out
    wx, wy = -body_y / body_len, body_x / body_len
    starts = [
        (shoulder[0] + wx * 10.0, shoulder[1] + wy * 10.0),
        (shoulder[0] - wx * 10.0, shoulder[1] - wy * 10.0),
    ]
    start = max(starts, key=lambda p: math.hypot(p[0] - hilt[0], p[1] - hilt[1]))

    ux, uy = hilt[0] - start[0], hilt[1] - start[1]
    length = math.hypot(ux, uy)
    if length < 1.0:
        return out
    vx, vy = -uy / length, ux / length
    base_x = start[0] + ux * 0.55
    base_y = start[1] + uy * 0.55
    a = (base_x + vx * offset, base_y + vy * offset)
    b = (base_x - vx * offset, base_y - vy * offset)

    def overlap(candidate: tuple[float, float]) -> int:
        total = 0
        for begin, end in ((start, candidate), (candidate, hilt)):
            steps = max(1, int(math.hypot(end[0] - begin[0], end[1] - begin[1])))
            for k in range(steps + 1):
                t = k / steps
                x = int(round(begin[0] + (end[0] - begin[0]) * t))
                y = int(round(begin[1] + (end[1] - begin[1]) * t))
                if 0 <= y < occupied.shape[0] and 0 <= x < occupied.shape[1] and occupied[y, x]:
                    total += 1
        return total

    elbow = a if overlap(a) <= overlap(b) else b
    draw.line([start, elbow, hilt], fill=(0, 0, 0, 255), width=width, joint="curve")
    r = width / 2.0
    draw.ellipse([elbow[0] - r, elbow[1] - r, elbow[0] + r, elbow[1] + r], fill=(0, 0, 0, 255))
    return out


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
        parts = find_body_parts(img) if arm_style == "region" else None
        hilt = parts["hilt"] if parts else find_sword_hilt(img)
        shoulder = parts["shoulder"] if parts else find_shoulder(img, hilt)
        if hilt is not None and shoulder is not None:
            if parts is not None:
                img = draw_two_segment_arm(img, hilt, shoulder, parts["hip"])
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
