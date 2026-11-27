"""Procedural 2D side-view Stickman Mage animation generator (192x192, 2x supersampled)."""

import math
import os
from PIL import Image, ImageDraw

CELL = 192
SS = 2  # 2x supersampling for smooth anti-aliased PNGs
W, H = CELL * SS, CELL * SS
GROUND_X = 88
GROUND_Y = 160

BLACK = (16, 16, 20, 255)
HAT_BROWN = (168, 92, 22, 255)
HAT_DARK = (118, 58, 12, 255)
BEARD_GRAY = (205, 210, 218, 255)
GOLD_STAFF = (212, 182, 32, 255)
GOLD_RING = (238, 204, 48, 255)
GOLD_GLOW = (255, 232, 130, 190)


def rot(px, py, cx, cy, angle):
    ca, sa = math.cos(angle), math.sin(angle)
    dx, dy = px - cx, py - cy
    return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)


def pt(x, y):
    return (int(round(x)), int(round(y)))


def draw_limb(draw, p1, p2, width, color=BLACK):
    draw.line([pt(*p1), pt(*p2)], fill=color, width=int(width * SS))
    r = (width * SS) / 2
    for p in (p1, p2):
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def draw_foot(draw, ankle, dir_x=1.0, width=5.5):
    ax, ay = ankle[0] * SS, ankle[1] * SS
    toe = (ax + dir_x * 9 * SS, ay)
    draw_limb(draw, (ax, ay), toe, width)


def draw_mage(
    hip,
    torso_angle=0.22,
    l_leg=(74, GROUND_Y),
    r_leg=(96, GROUND_Y),
    l_knee=None,
    r_knee=None,
    staff_angle=0.05,
    staff_offset=(26, 2),
    head_tilt=0.0,
    orb_glow=0.0,
):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    hx, hy = hip[0] * SS, hip[1] * SS
    sh_x = hx + math.sin(torso_angle) * 34 * SS
    sh_y = hy - math.cos(torso_angle) * 34 * SS

    # Back leg + foot
    lk = l_knee if l_knee else ((hip[0] + l_leg[0]) * 0.5 + 4, (hip[1] + l_leg[1]) * 0.5 - 2)
    draw_limb(d, (hx, hy), (lk[0] * SS, lk[1] * SS), 6.2)
    draw_limb(d, (lk[0] * SS, lk[1] * SS), (l_leg[0] * SS, l_leg[1] * SS), 5.6)
    draw_foot(d, l_leg, 1.0, 5.8)

    # Front leg + foot
    rk = r_knee if r_knee else ((hip[0] + r_leg[0]) * 0.5 + 4, (hip[1] + r_leg[1]) * 0.5 - 2)
    draw_limb(d, (hx, hy), (rk[0] * SS, rk[1] * SS), 6.2)
    draw_limb(d, (rk[0] * SS, rk[1] * SS), (r_leg[0] * SS, r_leg[1] * SS), 5.6)
    draw_foot(d, r_leg, 1.0, 5.8)

    # Torso
    draw_limb(d, (hx, hy), (sh_x, sh_y), 7.0)

    # Head & total head rotation
    ang = torso_angle + head_tilt
    head_r = 12.5 * SS
    head_cx = sh_x + math.sin(ang) * 14 * SS
    head_cy = sh_y - math.cos(ang) * 14 * SS
    d.ellipse(
        [head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r],
        fill=BLACK,
    )

    # Flowing pale-gray beard (rotated with head)
    beard_pts = [
        (head_cx + 4 * SS, head_cy + 5 * SS),
        (head_cx + 12 * SS, head_cy + 9 * SS),
        (head_cx + 9 * SS, head_cy + 24 * SS),
        (head_cx + 3 * SS, head_cy + 17 * SS),
    ]
    d.polygon([pt(*rot(x, y, head_cx, head_cy, ang)) for x, y in beard_pts], fill=BEARD_GRAY)

    # Curved pointed wizard hat (rotated with head!)
    brim_pts = [
        (head_cx - 24 * SS, head_cy - 3 * SS),
        (head_cx + 22 * SS, head_cy - 1 * SS),
        (head_cx + 15 * SS, head_cy - 8 * SS),
        (head_cx - 15 * SS, head_cy - 8 * SS),
    ]
    d.polygon([pt(*rot(x, y, head_cx, head_cy, ang)) for x, y in brim_pts], fill=HAT_DARK)

    cone_pts = [
        (head_cx - 13 * SS, head_cy - 7 * SS),
        (head_cx + 12 * SS, head_cy - 7 * SS),
        (head_cx + 4 * SS, head_cy - 22 * SS),
        (head_cx - 14 * SS, head_cy - 36 * SS),
        (head_cx - 6 * SS, head_cy - 20 * SS),
    ]
    d.polygon([pt(*rot(x, y, head_cx, head_cy, ang)) for x, y in cone_pts], fill=HAT_BROWN)

    # Staff (golden rod + ornate ring top)
    st_cx = sh_x + staff_offset[0] * SS
    st_cy = sh_y + staff_offset[1] * SS
    dx = math.sin(staff_angle)
    dy = -math.cos(staff_angle)
    bot = (st_cx - dx * 44 * SS, st_cy - dy * 44 * SS)
    top = (st_cx + dx * 38 * SS, st_cy + dy * 38 * SS)
    draw_limb(d, bot, top, 3.6, GOLD_STAFF)

    ring_r = 8.0 * SS
    d.ellipse(
        [top[0] - ring_r, top[1] - ring_r, top[0] + ring_r, top[1] + ring_r],
        outline=GOLD_RING,
        width=int(3.0 * SS),
    )
    if orb_glow > 0.05:
        gr = (5.0 + 5.0 * orb_glow) * SS
        d.ellipse([top[0] - gr, top[1] - gr, top[0] + gr, top[1] + gr], fill=GOLD_GLOW)

    # Two arms gripping the staff (upper hand + lower hand)
    grip_hi = (st_cx + dx * 22 * SS, st_cy + dy * 22 * SS)
    grip_lo = (st_cx + dx * 2 * SS, st_cy + dy * 2 * SS)

    elbow_hi = (sh_x + 14 * SS, sh_y + 6 * SS)
    draw_limb(d, (sh_x, sh_y), elbow_hi, 5.2)
    draw_limb(d, elbow_hi, grip_hi, 4.8)

    elbow_lo = (sh_x + 8 * SS, sh_y + 14 * SS)
    draw_limb(d, (sh_x, sh_y), elbow_lo, 5.2)
    draw_limb(d, elbow_lo, grip_lo, 4.8)

    return img.resize((CELL, CELL), Image.Resampling.LANCZOS)


def to_clean_gif_frame(rgba_img):
    """Quantize RGBA to palette with crisp binary alpha so GIFs have zero white fringe."""
    alpha = rgba_img.getchannel("A")
    mask = alpha.point(lambda a: 255 if a < 128 else 0, mode="1")
    rgb = rgba_img.convert("RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    rgb.paste(255, mask=mask)
    rgb.info["transparency"] = 255
    return rgb


def save_anim(name, frames, duration_ms=90):
    out_dir = os.path.join("animation", "test", "mage", name)
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, f))

    for i, fr in enumerate(frames):
        fr.save(os.path.join(out_dir, f"{name}_{i:02d}.png"))

    sheet = Image.new("RGBA", (CELL * len(frames), CELL), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * CELL, 0))
    sheet.save(os.path.join(out_dir, f"{name}_sheet.png"))

    gif_frames = [to_clean_gif_frame(fr) for fr in frames]
    gif_frames[0].save(
        os.path.join(out_dir, f"{name}.gif"),
        save_all=True,
        append_images=gif_frames[1:],
        duration=duration_ms,
        loop=0,
        disposal=2,
        transparency=255,
    )


def main():
    # 1. WALK (8 frames, smooth cycle)
    walk_frames = []
    for i in range(8):
        ph = (i / 8.0) * math.tau
        bob = abs(math.sin(ph)) * 3.0
        s = math.sin(ph) * 15
        walk_frames.append(
            draw_mage(
                hip=(GROUND_X, 114 - bob),
                torso_angle=0.22,
                l_leg=(GROUND_X - s, GROUND_Y - max(0, -math.cos(ph)) * 6),
                r_leg=(GROUND_X + s, GROUND_Y - max(0, math.cos(ph)) * 6),
                staff_angle=0.05 + math.sin(ph) * 0.05,
                staff_offset=(24, 4 + math.sin(ph) * 2),
            )
        )
    save_anim("walk", walk_frames, 85)

    # 2. FLY (8 frames, hovering mid-air with full headroom)
    fly_frames = []
    for i in range(8):
        ph = (i / 8.0) * math.tau
        bob = math.sin(ph) * 5.0
        fly_frames.append(
            draw_mage(
                hip=(GROUND_X, 100 + bob),
                torso_angle=0.30,
                l_leg=(GROUND_X - 16, 136 + bob),
                r_leg=(GROUND_X - 4, 138 + bob),
                l_knee=(GROUND_X - 6, 120 + bob),
                r_knee=(GROUND_X + 4, 122 + bob),
                staff_angle=0.28 + math.sin(ph) * 0.05,
                staff_offset=(26, 4),
                orb_glow=0.35 + 0.25 * math.sin(ph),
            )
        )
    save_anim("fly", fly_frames, 90)

    # 3. CAST_SINGLE (8 frames, thrust staff forward)
    cast_s = []
    for i in range(8):
        t = i / 7.0
        thrust = math.sin(min(1.0, t * 1.4) * math.pi)
        cast_s.append(
            draw_mage(
                hip=(GROUND_X - 2, 114),
                torso_angle=0.18 + 0.20 * thrust,
                l_leg=(GROUND_X - 14, GROUND_Y),
                r_leg=(GROUND_X + 14, GROUND_Y),
                staff_angle=0.05 + 0.65 * thrust,
                staff_offset=(24 + 12 * thrust, 2 - 6 * thrust),
                orb_glow=thrust,
            )
        )
    save_anim("cast_single", cast_s, 80)

    # 4. CAST_AOE (10 frames, raise staff high then slam down)
    cast_a = []
    for i in range(10):
        if i < 5:
            k = i / 4.0
            ang = -0.30 * k
            off = (22 - 4 * k, -4 - 16 * k)
            glow = k
        else:
            k = (i - 5) / 4.0
            ang = -0.30 + 0.85 * k
            off = (18 + 14 * k, -20 + 28 * k)
            glow = 1.0 - 0.7 * k
        cast_a.append(
            draw_mage(
                hip=(GROUND_X - 2, 114 - (5 * (1 - abs(i - 4.5) / 4.5))),
                torso_angle=0.20,
                l_leg=(GROUND_X - 14, GROUND_Y),
                r_leg=(GROUND_X + 14, GROUND_Y),
                staff_angle=ang,
                staff_offset=off,
                orb_glow=max(0.0, glow),
            )
        )
    save_anim("cast_aoe", cast_a, 85)

    # 5. DIE (8 frames, collapse backward with hat/beard rotating naturally with head)
    die_frames = []
    for i in range(8):
        k = i / 7.0
        e = 1 - (1 - k) ** 2
        die_frames.append(
            draw_mage(
                hip=(GROUND_X - 10 * e, 114 + 38 * e),
                torso_angle=0.22 - 1.65 * e,
                l_leg=(GROUND_X - 8 + 26 * e, GROUND_Y),
                r_leg=(GROUND_X + 8 + 20 * e, GROUND_Y),
                staff_angle=0.05 + 1.45 * e,
                staff_offset=(24 - 14 * e, 4 + 18 * e),
            )
        )
    save_anim("die", die_frames, 95)
    print("Generated all 5 Mage animations (192x192, 2 arms, rotating hat, clean GIF).")


if __name__ == "__main__":
    main()
