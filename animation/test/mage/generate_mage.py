"""Procedural 2D side-view Stickman Mage animation generator (400x400, matching user sketches)."""

import math
import os
from PIL import Image, ImageDraw

CELL = 400
SS = 2  # 2x supersampling for smooth anti-aliased PNGs
W, H = CELL * SS, CELL * SS
GROUND_X = 185
GROUND_Y = 327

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


def draw_foot(draw, ankle, dir_x=1.0, width=9.0):
    ax, ay = ankle[0] * SS, ankle[1] * SS
    toe = (ax + dir_x * 14 * SS, ay)
    draw_limb(draw, (ax, ay), toe, width)


def draw_mage(
    hip,
    torso_angle=0.06,
    l_leg=(GROUND_X - 18, GROUND_Y),
    r_leg=(GROUND_X + 16, GROUND_Y),
    l_knee=None,
    r_knee=None,
    staff_angle=0.04,
    staff_offset=(54, 14),
    head_tilt=0.0,
    orb_glow=0.0,
    hip_hand=True,
):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    hx, hy = hip[0] * SS, hip[1] * SS
    sh_x = hx + math.sin(torso_angle) * 56 * SS
    sh_y = hy - math.cos(torso_angle) * 56 * SS

    # Back arm resting on hip (chống nạnh)
    if hip_hand:
        elbow_back = (sh_x - 24 * SS, sh_y + 26 * SS)
        draw_limb(d, (sh_x, sh_y), elbow_back, 8.0)
        draw_limb(d, elbow_back, (hx - 2 * SS, hy - 4 * SS), 7.6)

    # Back leg + foot
    lk = l_knee if l_knee else ((hip[0] + l_leg[0]) * 0.5 + 4, (hip[1] + l_leg[1]) * 0.5 - 2)
    draw_limb(d, (hx, hy), (lk[0] * SS, lk[1] * SS), 10.0)
    draw_limb(d, (lk[0] * SS, lk[1] * SS), (l_leg[0] * SS, l_leg[1] * SS), 9.0)
    draw_foot(d, l_leg, 1.0, 9.5)

    # Front leg + foot
    rk = r_knee if r_knee else ((hip[0] + r_leg[0]) * 0.5 + 4, (hip[1] + r_leg[1]) * 0.5 - 2)
    draw_limb(d, (hx, hy), (rk[0] * SS, rk[1] * SS), 10.0)
    draw_limb(d, (rk[0] * SS, rk[1] * SS), (r_leg[0] * SS, r_leg[1] * SS), 9.0)
    draw_foot(d, r_leg, 1.0, 9.5)

    # Torso
    draw_limb(d, (hx, hy), (sh_x, sh_y), 11.5)

    # Head & total head rotation
    ang = torso_angle + head_tilt
    head_r = 20.0 * SS
    head_cx = sh_x + math.sin(ang) * 23 * SS
    head_cy = sh_y - math.cos(ang) * 23 * SS
    d.ellipse(
        [head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r],
        fill=BLACK,
    )

    # Flowing pale-gray beard (rotated with head)
    beard_pts = [
        (head_cx + 6 * SS, head_cy + 8 * SS),
        (head_cx + 19 * SS, head_cy + 14 * SS),
        (head_cx + 14 * SS, head_cy + 38 * SS),
        (head_cx + 5 * SS, head_cy + 27 * SS),
    ]
    d.polygon([pt(*rot(x, y, head_cx, head_cy, ang)) for x, y in beard_pts], fill=BEARD_GRAY)

    # Curved pointed wizard hat (rotated with head)
    brim_pts = [
        (head_cx - 38 * SS, head_cy - 5 * SS),
        (head_cx + 35 * SS, head_cy - 2 * SS),
        (head_cx + 24 * SS, head_cy - 13 * SS),
        (head_cx - 24 * SS, head_cy - 13 * SS),
    ]
    d.polygon([pt(*rot(x, y, head_cx, head_cy, ang)) for x, y in brim_pts], fill=HAT_DARK)

    cone_pts = [
        (head_cx - 21 * SS, head_cy - 11 * SS),
        (head_cx + 19 * SS, head_cy - 11 * SS),
        (head_cx + 6 * SS, head_cy - 35 * SS),
        (head_cx - 22 * SS, head_cy - 58 * SS),
        (head_cx - 10 * SS, head_cy - 32 * SS),
    ]
    d.polygon([pt(*rot(x, y, head_cx, head_cy, ang)) for x, y in cone_pts], fill=HAT_BROWN)

    # Staff (golden rod + ornate ring top)
    st_cx = sh_x + staff_offset[0] * SS
    st_cy = sh_y + staff_offset[1] * SS
    dx = math.sin(staff_angle)
    dy = -math.cos(staff_angle)
    bot = (st_cx - dx * 74 * SS, st_cy - dy * 74 * SS)
    top = (st_cx + dx * 62 * SS, st_cy + dy * 62 * SS)
    draw_limb(d, bot, top, 5.5, GOLD_STAFF)

    ring_r = 12.5 * SS
    d.ellipse(
        [top[0] - ring_r, top[1] - ring_r, top[0] + ring_r, top[1] + ring_r],
        outline=GOLD_RING,
        width=int(4.5 * SS),
    )
    if orb_glow > 0.05:
        gr = (8.0 + 8.0 * orb_glow) * SS
        d.ellipse([top[0] - gr, top[1] - gr, top[0] + gr, top[1] + gr], fill=GOLD_GLOW)

    # Front arm reaching forward to grip the staff cleanly
    grip_pt = (st_cx + dx * 6 * SS, st_cy + dy * 6 * SS)
    elbow_front = (sh_x + 24 * SS, sh_y + 18 * SS)
    draw_limb(d, (sh_x, sh_y), elbow_front, 8.2)
    draw_limb(d, elbow_front, grip_pt, 7.8)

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
    # 0. IDLE (6 frames, subtle breathing, hand on hip + staff in front)
    idle_frames = []
    for i in range(6):
        ph = (i / 6.0) * math.tau
        bob = math.sin(ph) * 2.0
        idle_frames.append(
            draw_mage(
                hip=(GROUND_X, 250 - bob),
                torso_angle=0.05,
                l_leg=(GROUND_X - 14, GROUND_Y),
                r_leg=(GROUND_X + 16, GROUND_Y),
                staff_angle=0.03,
                staff_offset=(54, 14 + bob * 0.5),
                orb_glow=0.15 + 0.1 * math.sin(ph),
            )
        )
    save_anim("idle", idle_frames, 120)

    # 1. WALK (8 frames, hand on hip + staff held forward)
    walk_frames = []
    for i in range(8):
        ph = (i / 8.0) * math.tau
        bob = abs(math.sin(ph)) * 5.0
        s = math.sin(ph) * 24
        walk_frames.append(
            draw_mage(
                hip=(GROUND_X, 250 - bob),
                torso_angle=0.08,
                l_leg=(GROUND_X - s, GROUND_Y - max(0, -math.cos(ph)) * 10),
                r_leg=(GROUND_X + s, GROUND_Y - max(0, math.cos(ph)) * 10),
                staff_angle=0.06 + math.sin(ph) * 0.04,
                staff_offset=(54, 14 + math.sin(ph) * 3),
            )
        )
    save_anim("walk", walk_frames, 85)

    # 2. FLY (8 frames, hovering with tucked back leg & angled staff per sketch 2)
    fly_frames = []
    for i in range(8):
        ph = (i / 8.0) * math.tau
        bob = math.sin(ph) * 8.0
        fly_frames.append(
            draw_mage(
                hip=(GROUND_X, 224 + bob),
                torso_angle=0.14,
                l_leg=(GROUND_X - 36, 274 + bob),
                r_leg=(GROUND_X - 18, 294 + bob),
                l_knee=(GROUND_X + 14, 256 + bob),
                r_knee=(GROUND_X - 2, 266 + bob),
                staff_angle=0.32 + math.sin(ph) * 0.04,
                staff_offset=(56, 12),
                orb_glow=0.35 + 0.25 * math.sin(ph),
            )
        )
    save_anim("fly", fly_frames, 90)

    # 3. CAST_SINGLE (8 frames, point staff straight forward horizontally)
    cast_s = []
    for i in range(8):
        t = i / 7.0
        thrust = math.sin(min(1.0, t * 1.35) * math.pi)
        cast_s.append(
            draw_mage(
                hip=(GROUND_X - 4, 250),
                torso_angle=0.08 + 0.16 * thrust,
                l_leg=(GROUND_X - 20, GROUND_Y),
                r_leg=(GROUND_X + 20, GROUND_Y),
                staff_angle=0.05 + 1.35 * thrust,
                staff_offset=(54 + 16 * thrust, 12 - 8 * thrust),
                orb_glow=thrust,
            )
        )
    save_anim("cast_single", cast_s, 80)

    # 4. CAST_AOE (10 frames, raise staff high then slam down)
    cast_a = []
    for i in range(10):
        if i < 5:
            k = i / 4.0
            ang = -0.32 * k
            off = (48 - 8 * k, 4 - 26 * k)
            glow = k
        else:
            k = (i - 5) / 4.0
            ang = -0.32 + 0.90 * k
            off = (40 + 22 * k, -22 + 44 * k)
            glow = 1.0 - 0.7 * k
        cast_a.append(
            draw_mage(
                hip=(GROUND_X - 4, 250 - (8 * (1 - abs(i - 4.5) / 4.5))),
                torso_angle=0.10,
                l_leg=(GROUND_X - 20, GROUND_Y),
                r_leg=(GROUND_X + 20, GROUND_Y),
                staff_angle=ang,
                staff_offset=off,
                orb_glow=max(0.0, glow),
            )
        )
    save_anim("cast_aoe", cast_a, 85)

    # 5. DIE (8 frames, collapse backward with hat/beard rotating with head)
    die_frames = []
    for i in range(8):
        k = i / 7.0
        e = 1 - (1 - k) ** 2
        die_frames.append(
            draw_mage(
                hip=(GROUND_X - 16 * e, 250 + 62 * e),
                torso_angle=0.10 - 1.55 * e,
                l_leg=(GROUND_X - 12 + 42 * e, GROUND_Y),
                r_leg=(GROUND_X + 12 + 32 * e, GROUND_Y),
                staff_angle=0.05 + 1.45 * e,
                staff_offset=(54 - 24 * e, 14 + 28 * e),
                hip_hand=(e < 0.5),
            )
        )
    save_anim("die", die_frames, 95)
    print("Generated all 6 Mage animations (idle, walk, fly, cast_single, cast_aoe, die).")


if __name__ == "__main__":
    main()
