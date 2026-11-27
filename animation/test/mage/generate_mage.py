"""Procedural 2D side-view Stickman Mage animation generator (supersampled 2x for smooth lines)."""

import math
import os
from PIL import Image, ImageDraw

CELL = 128
SS = 2  # 2x supersampling for smooth anti-aliased lines
W, H = CELL * SS, CELL * SS
GROUND_Y = int(108 * SS)
CX = int(56 * SS)

BLACK = (18, 18, 22, 255)
HAT_BROWN = (126, 76, 44, 255)
HAT_DARK = (88, 52, 28, 255)
BEARD_GRAY = (215, 220, 228, 255)
STAFF_WOOD = (110, 72, 38, 255)
GOLD = (242, 188, 56, 255)
GOLD_GLOW = (255, 232, 130, 200)


def pt(x, y):
    return (int(round(x)), int(round(y)))


def draw_limb(draw, p1, p2, width, color=BLACK):
    draw.line([pt(*p1), pt(*p2)], fill=color, width=int(width * SS))
    r = (width * SS) / 2
    for p in (p1, p2):
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


def draw_mage(
    hip,
    torso_angle=0.0,
    l_leg=(-10, 28),
    r_leg=(10, 28),
    l_knee=None,
    r_knee=None,
    arm_angle=-0.2,
    staff_angle=0.1,
    staff_offset=(18, -6),
    head_tilt=0.0,
    hat_drop=(0, 0),
    orb_glow=0.0,
):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    hx, hy = hip[0] * SS, hip[1] * SS
    sh_x = hx + math.sin(torso_angle) * 26 * SS
    sh_y = hy - math.cos(torso_angle) * 26 * SS

    # Back leg
    lk = l_knee if l_knee else ((hip[0] + l_leg[0]) * 0.5 + 3, (hip[1] + l_leg[1]) * 0.5)
    draw_limb(d, (hx, hy), (lk[0] * SS, lk[1] * SS), 4.2)
    draw_limb(d, (lk[0] * SS, lk[1] * SS), (l_leg[0] * SS, l_leg[1] * SS), 3.8)

    # Front leg
    rk = r_knee if r_knee else ((hip[0] + r_leg[0]) * 0.5 + 3, (hip[1] + r_leg[1]) * 0.5)
    draw_limb(d, (hx, hy), (rk[0] * SS, rk[1] * SS), 4.2)
    draw_limb(d, (rk[0] * SS, rk[1] * SS), (r_leg[0] * SS, r_leg[1] * SS), 3.8)

    # Torso
    draw_limb(d, (hx, hy), (sh_x, sh_y), 5.0)

    # Head
    head_r = 9.5 * SS
    head_cx = sh_x + math.sin(torso_angle + head_tilt) * 11 * SS
    head_cy = sh_y - math.cos(torso_angle + head_tilt) * 11 * SS
    d.ellipse(
        [head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r],
        fill=BLACK,
    )

    # Small pale-gray chin beard
    bx = head_cx + 7 * SS
    by = head_cy + 5 * SS
    d.polygon(
        [
            pt(bx - 3 * SS, by - 2 * SS),
            pt(bx + 5 * SS, by + 1 * SS),
            pt(bx + 1 * SS, by + 8 * SS),
        ],
        fill=BEARD_GRAY,
    )

    # Pointed brown wizard hat
    hat_cx = head_cx + hat_drop[0] * SS
    hat_cy = head_cy - 5 * SS + hat_drop[1] * SS
    brim = [
        pt(hat_cx - 15 * SS, hat_cy + 2 * SS),
        pt(hat_cx + 16 * SS, hat_cy + 1 * SS),
        pt(hat_cx + 12 * SS, hat_cy - 2 * SS),
        pt(hat_cx - 12 * SS, hat_cy - 1 * SS),
    ]
    d.polygon(brim, fill=HAT_DARK)
    cone = [
        pt(hat_cx - 10 * SS, hat_cy - 1 * SS),
        pt(hat_cx + 10 * SS, hat_cy - 1 * SS),
        pt(hat_cx - 3 * SS, hat_cy - 22 * SS),
    ]
    d.polygon(cone, fill=HAT_BROWN)

    # Staff (held in front)
    st_cx = sh_x + staff_offset[0] * SS
    st_cy = sh_y + staff_offset[1] * SS
    dx = math.sin(staff_angle)
    dy = -math.cos(staff_angle)
    bot = (st_cx - dx * 26 * SS, st_cy - dy * 26 * SS)
    top = (st_cx + dx * 32 * SS, st_cy + dy * 32 * SS)
    draw_limb(d, bot, top, 3.2, STAFF_WOOD)

    # Golden ring at top of staff
    ring_r = 6.5 * SS
    d.ellipse(
        [top[0] - ring_r, top[1] - ring_r, top[0] + ring_r, top[1] + ring_r],
        outline=GOLD,
        width=int(2.6 * SS),
    )
    if orb_glow > 0.05:
        gr = (4.0 + 4.0 * orb_glow) * SS
        d.ellipse([top[0] - gr, top[1] - gr, top[0] + gr, top[1] + gr], fill=GOLD_GLOW)

    # Arm reaching to staff
    elbow_x = sh_x + math.cos(arm_angle) * 10 * SS
    elbow_y = sh_y + math.sin(arm_angle) * 10 * SS + 4 * SS
    draw_limb(d, (sh_x, sh_y), (elbow_x, elbow_y), 3.6)
    draw_limb(d, (elbow_x, elbow_y), (st_cx, st_cy), 3.4)

    return img.resize((CELL, CELL), Image.Resampling.LANCZOS)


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
    frames[0].save(
        os.path.join(out_dir, f"{name}.gif"),
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        disposal=2,
    )


def main():
    # 1. WALK (8 frames, smooth cycle)
    walk_frames = []
    for i in range(8):
        ph = (i / 8.0) * math.tau
        bob = abs(math.sin(ph)) * 2.5
        s = math.sin(ph) * 13
        walk_frames.append(
            draw_mage(
                hip=(56, 78 - bob),
                torso_angle=0.08,
                l_leg=(56 - s, 108 - max(0, -math.cos(ph)) * 5),
                r_leg=(56 + s, 108 - max(0, math.cos(ph)) * 5),
                staff_angle=0.12 + math.sin(ph) * 0.06,
                staff_offset=(18, -4 + math.sin(ph) * 2),
            )
        )
    save_anim("walk", walk_frames, 85)

    # 2. FLY (8 frames, hovering mid-air)
    fly_frames = []
    for i in range(8):
        ph = (i / 8.0) * math.tau
        bob = math.sin(ph) * 4.0
        fly_frames.append(
            draw_mage(
                hip=(56, 66 + bob),
                torso_angle=0.22,
                l_leg=(44, 92 + bob),
                r_leg=(54, 94 + bob),
                l_knee=(50, 80 + bob),
                r_knee=(58, 81 + bob),
                staff_angle=0.35 + math.sin(ph) * 0.05,
                staff_offset=(20, -2),
                orb_glow=0.3 + 0.2 * math.sin(ph),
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
                hip=(54, 78),
                torso_angle=0.05 + 0.18 * thrust,
                l_leg=(44, 108),
                r_leg=(64, 108),
                staff_angle=0.1 + 0.75 * thrust,
                staff_offset=(18 + 10 * thrust, -6 - 4 * thrust),
                orb_glow=thrust,
            )
        )
    save_anim("cast_single", cast_s, 80)

    # 4. CAST_AOE (10 frames, raise staff high then slam down)
    cast_a = []
    for i in range(10):
        if i < 5:
            k = i / 4.0
            ang = -0.35 * k
            off = (16 - 4 * k, -10 - 12 * k)
            glow = k
        else:
            k = (i - 5) / 4.0
            ang = -0.35 + 0.9 * k
            off = (12 + 12 * k, -22 + 24 * k)
            glow = 1.0 - 0.7 * k
        cast_a.append(
            draw_mage(
                hip=(54, 78 - (4 * (1 - abs(i - 4.5) / 4.5))),
                torso_angle=0.1,
                l_leg=(44, 108),
                r_leg=(64, 108),
                staff_angle=ang,
                staff_offset=off,
                orb_glow=max(0.0, glow),
            )
        )
    save_anim("cast_aoe", cast_a, 85)

    # 5. DIE (8 frames, collapse onto ground)
    die_frames = []
    for i in range(8):
        k = i / 7.0
        e = 1 - (1 - k) ** 2
        die_frames.append(
            draw_mage(
                hip=(56 - 10 * e, 78 + 26 * e),
                torso_angle=-1.45 * e,
                l_leg=(50 + 22 * e, 108),
                r_leg=(62 + 18 * e, 108),
                staff_angle=0.1 + 1.4 * e,
                staff_offset=(18 - 10 * e, -4 + 14 * e),
                hat_drop=(-8 * e, 6 * e),
            )
        )
    save_anim("die", die_frames, 95)
    print("Generated all 5 Mage animations cleanly.")


if __name__ == "__main__":
    main()
