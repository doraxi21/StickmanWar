"""Procedural 2D side-view Stickman Sparta animation & spear item generator (400x400)."""

import math
import os
from PIL import Image, ImageDraw

CELL = 400
SS = 2
W, H = CELL * SS, CELL * SS
GROUND_X = 185
GROUND_Y = 327

BLACK = (16, 16, 20, 255)
HELM_GRAY = (165, 168, 172, 255)
CREST_RED = (128, 66, 56, 255)
SHIELD_RED = (138, 16, 16, 255)
SHIELD_GRAY = (128, 130, 134, 255)
SHIELD_CENTER = (92, 94, 98, 255)
SPEAR_SHAFT = (110, 68, 28, 255)
SPEAR_TIP = (158, 162, 168, 255)
SPEAR_INNER = (225, 228, 232, 255)
SWORD_DARK = (28, 30, 36, 255)
WHITE = (245, 245, 248, 255)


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


def draw_foot(draw, ankle, dir_x=1.0, dir_y=0.0, length=10.0, width=7.0):
    ax, ay = ankle[0] * SS, ankle[1] * SS
    draw_limb(draw, (ax, ay), (ax + dir_x * length * SS, ay + dir_y * (length * 0.8) * SS), width)


def draw_spear(draw, cx, cy, angle):
    dx, dy = math.sin(angle), -math.cos(angle)
    px, py = -dy, dx
    bot = (cx - dx * 78 * SS, cy - dy * 78 * SS)
    tip_base = (cx + dx * 74 * SS, cy + dy * 74 * SS)
    tip_mid = (cx + dx * 84 * SS, cy + dy * 84 * SS)
    tip_end = (cx + dx * 102 * SS, cy + dy * 102 * SS)
    draw_limb(draw, bot, tip_base, 5.0, SPEAR_SHAFT)
    # Collar rings
    for off in (70, 73):
        c1 = (cx + dx * off * SS + px * 5.5 * SS, cy + dy * off * SS + py * 5.5 * SS)
        c2 = (cx + dx * off * SS - px * 5.5 * SS, cy + dy * off * SS - py * 5.5 * SS)
        draw_limb(draw, c1, c2, 2.6, HELM_GRAY)
    # Silver diamond spearhead
    draw.polygon(
        [
            pt(*tip_base),
            pt(tip_mid[0] + px * 9 * SS, tip_mid[1] + py * 9 * SS),
            pt(*tip_end),
            pt(tip_mid[0] - px * 9 * SS, tip_mid[1] - py * 9 * SS),
        ],
        fill=SPEAR_TIP,
    )
    draw.polygon(
        [
            pt(cx + dx * 77 * SS, cy + dy * 77 * SS),
            pt(tip_mid[0] + px * 4.5 * SS, tip_mid[1] + py * 4.5 * SS),
            pt(cx + dx * 96 * SS, cy + dy * 96 * SS),
            pt(tip_mid[0] - px * 4.5 * SS, tip_mid[1] - py * 4.5 * SS),
        ],
        fill=SPEAR_INNER,
    )


def draw_sword(draw, hx, hy, angle):
    dx, dy = math.sin(angle), -math.cos(angle)
    px, py = -dy, dx
    # Crossguard + curved knuckle-bow guard (Kopis style)
    guard1 = (hx + px * 7 * SS, hy + py * 7 * SS)
    guard2 = (hx - px * 8 * SS, hy - py * 8 * SS)
    draw_limb(draw, guard1, guard2, 3.0, BLACK)
    pommel = (hx - dx * 12 * SS, hy - dy * 12 * SS)
    draw_limb(draw, (hx, hy), pommel, 3.2, BLACK)
    bow_mid = (hx - dx * 6 * SS - px * 9 * SS, hy - dy * 6 * SS - py * 9 * SS)
    bow_end = (pommel[0] - px * 7 * SS, pommel[1] - py * 7 * SS)
    draw_limb(draw, guard2, bow_mid, 2.4, BLACK)
    draw_limb(draw, bow_mid, bow_end, 2.4, BLACK)
    draw_limb(draw, bow_end, pommel, 2.4, BLACK)
    # Larger curved Kopis blade
    blade = [
        pt(hx + px * 4.5 * SS, hy + py * 4.5 * SS),
        pt(hx - px * 4.5 * SS, hy - py * 4.5 * SS),
        pt(hx + dx * 32 * SS - px * 5.5 * SS, hy + dy * 32 * SS - py * 5.5 * SS),
        pt(hx + dx * 52 * SS - px * 9.5 * SS, hy + dy * 52 * SS - py * 9.5 * SS),
        pt(hx + dx * 68 * SS, hy + dy * 68 * SS),
        pt(hx + dx * 38 * SS + px * 6.5 * SS, hy + dy * 38 * SS + py * 6.5 * SS),
    ]
    draw.polygon(blade, fill=SWORD_DARK)


def draw_sparta(
    hip,
    torso_angle=0.04,
    torso_bend=0.0,
    l_leg=(GROUND_X - 14, GROUND_Y),
    r_leg=(GROUND_X + 14, GROUND_Y),
    l_knee=None,
    r_knee=None,
    weapon="spear",
    weapon_angle=0.0,
    weapon_offset=(46, 40),
    show_arm=True,
    shield_offset=(-6, 22),
    shield_rx=24,
    shield_ry=32,
):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    hx, hy = hip[0] * SS, hip[1] * SS
    wx_mid = hx + math.sin(torso_angle) * 26 * SS
    wy_mid = hy - math.cos(torso_angle) * 26 * SS
    upper_ang = torso_angle + torso_bend
    sh_x = wx_mid + math.sin(upper_ang) * 30 * SS
    sh_y = wy_mid - math.cos(upper_ang) * 30 * SS

    # Back & front legs (with explicit knee support for dynamic running)
    for leg, knee in ((l_leg, l_knee), (r_leg, r_knee)):
        k = knee if knee else ((hip[0] + leg[0]) * 0.5 + 5, (hip[1] + leg[1]) * 0.5 - 2)
        draw_limb(d, (hx, hy), (k[0] * SS, k[1] * SS), 10.0)
        draw_limb(d, (k[0] * SS, k[1] * SS), (leg[0] * SS, leg[1] * SS), 8.5)
        lifted = leg[1] < GROUND_Y - 4
        draw_foot(d, leg, -0.65 if lifted else 1.0, 0.75 if lifted else 0.0, 13.0 if lifted else 10.0, 8.0 if lifted else 7.0)

    # 2-segment Torso (hip -> waist -> shoulder for natural crouch/hunch bend)
    draw_limb(d, (hx, hy), (wx_mid, wy_mid), 11.5)
    draw_limb(d, (wx_mid, wy_mid), (sh_x, sh_y), 11.5)

    # Weapon & weapon arm
    wx = sh_x + weapon_offset[0] * SS
    wy = sh_y + weapon_offset[1] * SS
    if weapon == "spear":
        draw_spear(d, wx, wy, weapon_angle)
    elif weapon == "sword":
        draw_sword(d, wx, wy, weapon_angle)

    if weapon != "none" or show_arm:
        if weapon_offset[0] < 0:
            elbow = (sh_x + weapon_offset[0] * 0.95 * SS, sh_y - 2 * SS)
        else:
            elbow = ((sh_x + wx) * 0.5 - 6 * SS, (sh_y + wy) * 0.5 + 8 * SS)
        draw_limb(d, (sh_x, sh_y), elbow, 8.0)
        draw_limb(d, elbow, (wx, wy), 7.6)

    # Head & Corinthian Spartan helmet (follows upper torso angle)
    ang = upper_ang
    hcx = sh_x + math.sin(ang) * 23 * SS
    hcy = sh_y - math.cos(ang) * 23 * SS

    # Red-brown crest
    crest = [
        (hcx - 24 * SS, hcy + 8 * SS),
        (hcx - 26 * SS, hcy - 14 * SS),
        (hcx - 14 * SS, hcy - 34 * SS),
        (hcx + 10 * SS, hcy - 34 * SS),
        (hcx + 26 * SS, hcy - 16 * SS),
        (hcx + 12 * SS, hcy - 16 * SS),
        (hcx - 12 * SS, hcy - 14 * SS),
        (hcx - 18 * SS, hcy - 2 * SS),
    ]
    d.polygon([pt(*rot(x, y, hcx, hcy, ang)) for x, y in crest], fill=CREST_RED, outline=BLACK, width=int(2.2 * SS))

    # Helmet body (Corinthian profile)
    helm = [
        (hcx - 22 * SS, hcy + 18 * SS),
        (hcx - 16 * SS, hcy - 10 * SS),
        (hcx - 4 * SS, hcy - 19 * SS),
        (hcx + 12 * SS, hcy - 15 * SS),
        (hcx + 22 * SS, hcy + 10 * SS),
        (hcx + 22 * SS, hcy + 20 * SS),
        (hcx + 4 * SS, hcy + 10 * SS),
        (hcx - 10 * SS, hcy + 12 * SS),
    ]
    d.polygon([pt(*rot(x, y, hcx, hcy, ang)) for x, y in helm], fill=HELM_GRAY, outline=BLACK, width=int(2.2 * SS))

    # Helmet visor & eye
    visor = [
        (hcx + 2 * SS, hcy - 6 * SS),
        (hcx + 15 * SS, hcy - 4 * SS),
        (hcx + 19 * SS, hcy + 6 * SS),
        (hcx + 14 * SS, hcy + 1 * SS),
        (hcx + 4 * SS, hcy + 0 * SS),
    ]
    d.polygon([pt(*rot(x, y, hcx, hcy, ang)) for x, y in visor], fill=BLACK)
    eye = rot(hcx + 9 * SS, hcy - 3 * SS, hcx, hcy, ang)
    d.ellipse([eye[0] - 3 * SS, eye[1] - 2 * SS, eye[0] + 3 * SS, eye[1] + 2 * SS], fill=WHITE)

    # Hoplon Shield (front layer; changes view/aspect when blocking)
    scx = sh_x + shield_offset[0] * SS
    scy = sh_y + shield_offset[1] * SS
    srx, sry = shield_rx * SS, shield_ry * SS
    d.ellipse([scx - srx, scy - sry, scx + srx, scy + sry], fill=SHIELD_RED)
    d.ellipse([scx - srx * 0.8, scy - sry * 0.8, scx + srx * 0.8, scy + sry * 0.8], fill=SHIELD_GRAY)
    for sa in (0.4, 2.0, 3.5, 5.1):
        d.line([pt(scx, scy), pt(scx + math.cos(sa) * srx * 0.8, scy + math.sin(sa) * sry * 0.8)], fill=SHIELD_RED, width=int(2.0 * SS))
    d.ellipse([scx - srx * 0.36, scy - sry * 0.36, scx + srx * 0.36, scy + sry * 0.36], fill=SHIELD_CENTER, outline=SHIELD_RED, width=int(2.4 * SS))
    d.ellipse([scx - srx * 0.08, scy - sry * 0.08, scx + srx * 0.08, scy + sry * 0.08], fill=BLACK)

    return img.resize((CELL, CELL), Image.Resampling.LANCZOS)


def to_clean_gif_frame(rgba_img):
    alpha = rgba_img.getchannel("A")
    mask = alpha.point(lambda a: 255 if a < 128 else 0, mode="1")
    rgb = rgba_img.convert("RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    rgb.paste(255, mask=mask)
    rgb.info["transparency"] = 255
    return rgb


def save_anim(name, frames, duration_ms=85):
    out_dir = os.path.join("animation", "test", "sparta", name)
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


def save_spear_item():
    out_dir = os.path.join("animation", "test", "sparta", "items")
    os.makedirs(out_dir, exist_ok=True)
    img = Image.new("RGBA", (256 * SS, 64 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_spear(d, 128 * SS, 32 * SS, math.pi / 2)
    img.resize((256, 64), Image.Resampling.LANCZOS).save(os.path.join(out_dir, "spear.png"))


def main():
    # 1. idle
    save_anim("idle", [
        draw_sparta((GROUND_X, 250 - math.sin(i / 6.0 * math.tau) * 2.0))
        for i in range(6)
    ], 120)

    # 2. run (chân sau gập ngang ra sau không gãy khớp, chân trước đạp tới)
    run_frames = []
    for i in range(8):
        ph = (i / 8.0) * math.tau
        s = math.sin(ph)
        hip_y = 258 - abs(s) * 8.0
        # Leg 1
        if s >= 0:
            l_kn = (GROUND_X + 24 * s, hip_y + 32)
            l_foot = (GROUND_X + 28 * s, GROUND_Y)
        else:
            b = -s
            l_kn = (GROUND_X - 18 * b, hip_y + 34)
            l_foot = (GROUND_X - 56 * b, GROUND_Y - 34 * b)
        # Leg 2 (opposite phase)
        s2 = -s
        if s2 >= 0:
            r_kn = (GROUND_X + 24 * s2, hip_y + 32)
            r_foot = (GROUND_X + 28 * s2, GROUND_Y)
        else:
            b = -s2
            r_kn = (GROUND_X - 18 * b, hip_y + 34)
            r_foot = (GROUND_X - 56 * b, GROUND_Y - 34 * b)
        run_frames.append(
            draw_sparta(
                (GROUND_X, hip_y),
                torso_angle=0.30,
                torso_bend=0.08,
                l_leg=l_foot,
                r_leg=r_foot,
                l_knee=l_kn,
                r_knee=r_kn,
                weapon_angle=1.48,
                weapon_offset=(-32, 20),
                shield_offset=(26, 20),
                shield_rx=16,
                shield_ry=30,
            )
        )
    save_anim("run", run_frames, 75)

    # 3. jab (giáo nằm ngang, thân chồm mạnh, chân trước khuỵu sâu, chân sau duỗi trụ)
    # Tham khảo: giáo hoàn toàn ngang (angle=pi/2), tay vươn thẳng ra phải
    # weapon_angle = pi/2 → tip sang phải (horizontal)
    # Poses: [windup_back, mid_pull, start_thrust, full_thrust_reach, hold, recover]
    jab_poses = [
        # (hip_x, hip_y, torso_a, bend, l_leg, r_leg, l_knee, r_knee, w_ang, w_off, sh_off, sh_rx, sh_ry)
        # 0: chuẩn bị - giáo kéo về sau, thân thẳng
        (GROUND_X - 6, 276, 0.10, 0.18,
         (GROUND_X - 32, GROUND_Y), (GROUND_X + 20, GROUND_Y),
         (GROUND_X - 14, 302), (GROUND_X + 20, 298),
         math.pi / 2, (-34, 12), (22, 18), 15, 33),
        # 1: kéo đà - giáo thụt về sau hơn
        (GROUND_X - 8, 277, 0.06, 0.12,
         (GROUND_X - 34, GROUND_Y), (GROUND_X + 22, GROUND_Y),
         (GROUND_X - 16, 302), (GROUND_X + 22, 298),
         math.pi / 2, (-40, 10), (22, 16), 15, 33),
        # 2: đâm tới - thân chồm mạnh, giáo bắt đầu vươn ra
        (GROUND_X, 274, 0.28, 0.32,
         (GROUND_X - 30, GROUND_Y), (GROUND_X + 26, GROUND_Y),
         (GROUND_X - 10, 300), (GROUND_X + 20, 296),
         math.pi / 2, (10, 10), (22, 18), 15, 33),
        # 3: đỉnh đâm - giáo vươn ra xa nhất, thân chồm hết
        (GROUND_X + 4, 272, 0.36, 0.40,
         (GROUND_X - 28, GROUND_Y), (GROUND_X + 30, GROUND_Y),
         (GROUND_X - 8, 299), (GROUND_X + 22, 294),
         math.pi / 2, (38, 8), (20, 18), 15, 33),
        # 4: giữ - hold thrust
        (GROUND_X + 4, 272, 0.34, 0.38,
         (GROUND_X - 28, GROUND_Y), (GROUND_X + 28, GROUND_Y),
         (GROUND_X - 8, 299), (GROUND_X + 22, 295),
         math.pi / 2, (36, 9), (20, 18), 15, 33),
        # 5: thu về - giáo rút lại
        (GROUND_X - 2, 275, 0.14, 0.20,
         (GROUND_X - 30, GROUND_Y), (GROUND_X + 22, GROUND_Y),
         (GROUND_X - 12, 301), (GROUND_X + 20, 297),
         math.pi / 2, (-10, 12), (22, 18), 15, 33),
    ]
    save_anim("jab", [
        draw_sparta(
            (hx, hy),
            torso_angle=ta, torso_bend=tb,
            l_leg=ll, r_leg=rl,
            l_knee=lk, r_knee=rk,
            weapon="spear",
            weapon_angle=wa,
            weapon_offset=wo,
            shield_offset=so,
            shield_rx=srx,
            shield_ry=sry,
        )
        for hx, hy, ta, tb, ll, rl, lk, rk, wa, wo, so, srx, sry in jab_poses
    ], 70)

    # 4. throw (8 frames mượt: nhấc giáo -> kéo đà sau -> phóng giáo -> tay vươn theo đà -> thu về)
    throw_poses = [
        # (hip_x, hip_y, torso_a, bend, l_leg, r_leg, w_type, w_ang, w_off, sh_off, sh_rx, sh_ry)
        (GROUND_X, 252, 0.02, 0.0, (GROUND_X - 16, GROUND_Y), (GROUND_X + 14, GROUND_Y), "spear", 0.55, (28, -10), (10, 20), 18, 32),
        (GROUND_X - 2, 250, -0.08, 0.0, (GROUND_X - 20, GROUND_Y), (GROUND_X + 10, GROUND_Y - 10), "spear", 1.15, (0, -24), (16, 18), 16, 32),
        (GROUND_X - 4, 248, -0.14, 0.0, (GROUND_X - 22, GROUND_Y), (GROUND_X + 8, GROUND_Y - 14), "spear", 1.40, (-18, -26), (18, 18), 14, 32),
        (GROUND_X, 250, 0.12, 0.06, (GROUND_X - 24, GROUND_Y - 4), (GROUND_X + 20, GROUND_Y - 6), "spear", 1.52, (16, -20), (4, 18), 18, 28),
        (GROUND_X + 6, 254, 0.30, 0.10, (GROUND_X - 28, GROUND_Y - 8), (GROUND_X + 24, GROUND_Y), "none", 1.55, (44, -8), (-16, 16), 24, 14),
        (GROUND_X + 8, 256, 0.34, 0.12, (GROUND_X - 30, GROUND_Y - 10), (GROUND_X + 26, GROUND_Y), "none", 1.55, (48, 2), (-18, 14), 26, 12),
        (GROUND_X + 4, 254, 0.22, 0.06, (GROUND_X - 22, GROUND_Y), (GROUND_X + 20, GROUND_Y), "none", 1.55, (36, 8), (-8, 18), 22, 22),
        (GROUND_X, 252, 0.08, 0.0, (GROUND_X - 16, GROUND_Y), (GROUND_X + 14, GROUND_Y), "none", 1.55, (24, 14), (4, 20), 20, 30),
    ]
    save_anim("throw", [
        draw_sparta(
            (hx, hy), torso_angle=ta, torso_bend=tb, l_leg=ll, r_leg=rl,
            weapon=wt, weapon_angle=wa, weapon_offset=wo, show_arm=True,
            shield_offset=so, shield_rx=srx, shield_ry=sry,
        )
        for hx, hy, ta, tb, ll, rl, wt, wa, wo, so, srx, sry in throw_poses
    ], 75)

    # 5. draw_spear (8 frames: hạ thấp người, rút giáo từ trên vai xuống dựng thẳng)
    draw_spear_poses = [
        (0, "none", -0.6, (-8, -18)),
        (1, "spear", -0.55, (-4, -24)),
        (2, "spear", -0.35, (10, -16)),
        (3, "spear", -0.20, (24, -4)),
        (4, "spear", -0.08, (34, 14)),
        (5, "spear", 0.00, (42, 28)),
        (6, "spear", 0.00, (46, 38)),
        (7, "spear", 0.00, (46, 40)),
    ]
    save_anim("draw_spear", [
        draw_sparta(
            (GROUND_X - 4, 274),
            torso_angle=0.08,
            torso_bend=0.22,
            l_leg=(GROUND_X - 22, GROUND_Y),
            r_leg=(GROUND_X + 20, GROUND_Y),
            weapon=wt,
            weapon_angle=wa,
            weapon_offset=wo,
            show_arm=True,
        )
        for _, wt, wa, wo in draw_spear_poses
    ], 105)

    # 6. draw_sword (8 frames: hạ thấp người, rút kiếm từ dưới hông lên thế sẵn sàng)
    draw_sword_poses = [
        (0, "none", 1.8, (6, 34)),
        (1, "sword", 1.75, (10, 36)),
        (2, "sword", 1.50, (18, 30)),
        (3, "sword", 1.25, (26, 22)),
        (4, "sword", 1.00, (32, 16)),
        (5, "sword", 0.85, (34, 12)),
        (6, "sword", 0.78, (34, 10)),
        (7, "sword", 0.75, (34, 10)),
    ]
    save_anim("draw_sword", [
        draw_sparta(
            (GROUND_X - 4, 274),
            torso_angle=0.08,
            torso_bend=0.22,
            l_leg=(GROUND_X - 22, GROUND_Y),
            r_leg=(GROUND_X + 20, GROUND_Y),
            weapon=wt,
            weapon_angle=wa,
            weapon_offset=wo,
            show_arm=True,
            shield_offset=(8, 20),
            shield_rx=18,
            shield_ry=32,
        )
        for _, wt, wa, wo in draw_sword_poses
    ], 105)

    # 7. slash_down (8 frames chậm: giơ kiếm → bổ → impact khi kiếm nằm ngang song song sàn → thu)
    # angle: 0=tip up, pi/2=tip right/HORIZONTAL, pi=tip down
    # Khiên kéo về sau khi giơ tay (sh_off_x nhỏ hơn), trả lại khi hạ
    slash_down_poses = [
        # (hx, hy, torso_a, bend, l_leg, r_leg, w_ang, w_off, sh_off)
        # 0: thế đứng, kiếm chỉ chéo lên-phải
        (GROUND_X,     252, 0.08, 0.00,
         (GROUND_X - 20, GROUND_Y), (GROUND_X + 18, GROUND_Y),
         1.00, (28, 12),  (10, 20)),
        # 1: giơ tay lên, kiếm 45° lên — khiên kéo nhẹ ra sau
        (GROUND_X - 2, 250, -0.06, 0.00,
         (GROUND_X - 22, GROUND_Y), (GROUND_X + 16, GROUND_Y),
         0.45, (22, -16), (6, 20)),
        # 2: wind-up đỉnh, kiếm thẳng lên — khiên ra sau thêm
        (GROUND_X - 4, 248, -0.16, 0.00,
         (GROUND_X - 24, GROUND_Y), (GROUND_X + 14, GROUND_Y),
         0.00, (12, -30), (4, 18)),
        # 3: bắt đầu bổ, kiếm chéo 30° — khiên bắt đầu trả về
        (GROUND_X - 2, 250, 0.10, 0.04,
         (GROUND_X - 22, GROUND_Y), (GROUND_X + 18, GROUND_Y),
         0.60, (26, -12), (8, 18)),
        # 4: IMPACT — kiếm nằm ngang song song sàn (pi/2), thân chồm
        (GROUND_X + 4,  254, 0.28, 0.12,
         (GROUND_X - 22, GROUND_Y), (GROUND_X + 24, GROUND_Y),
         math.pi / 2, (44, 4), (4, 18)),
        # 5: follow-through nhẹ, kiếm hơi qua ngang
        (GROUND_X + 6,  256, 0.34, 0.14,
         (GROUND_X - 24, GROUND_Y), (GROUND_X + 26, GROUND_Y),
         1.95, (40, 22),  (2, 18)),
        # 6: hãm đà
        (GROUND_X + 4,  253, 0.22, 0.06,
         (GROUND_X - 20, GROUND_Y), (GROUND_X + 22, GROUND_Y),
         1.65, (34, 24),  (6, 20)),
        # 7: trở về thế đứng
        (GROUND_X,     251, 0.08, 0.00,
         (GROUND_X - 18, GROUND_Y), (GROUND_X + 18, GROUND_Y),
         1.00, (28, 12),  (10, 20)),
    ]
    save_anim("slash_down", [
        draw_sparta(
            (hx, hy), torso_angle=ta, torso_bend=tb, l_leg=ll, r_leg=rl,
            weapon="sword", weapon_angle=wa, weapon_offset=wo,
            shield_offset=so, shield_rx=18, shield_ry=32,
        )
        for hx, hy, ta, tb, ll, rl, wa, wo, so in slash_down_poses
    ], 80)

    # 7b. slash_jab (6 frames: chọc thẳng kiếm nằm ngang — kéo về → đẩy tới → thu)
    # Hạ trọng tâm, chân trước khuỵu, kiếm nằm ngang (angle=pi/2) khi impact
    slash_jab_poses = [
        # (hx, hy, torso_a, bend, l_leg, r_leg, l_knee, r_knee, w_ang, w_off, sh_off, sh_rx, sh_ry)
        # 0: thế tấn, kiếm chỉ trước-dưới
        (GROUND_X - 4, 274, 0.10, 0.18,
         (GROUND_X - 32, GROUND_Y), (GROUND_X + 20, GROUND_Y),
         (GROUND_X - 14, 302), (GROUND_X + 20, 298),
         1.40, (22, 10), (20, 18), 15, 33),
        # 1: kéo tay về, kiếm hơi chéo lên (wind-up)
        (GROUND_X - 6, 276, 0.06, 0.12,
         (GROUND_X - 34, GROUND_Y), (GROUND_X + 20, GROUND_Y),
         (GROUND_X - 16, 302), (GROUND_X + 20, 298),
         1.00, (-8, 8),  (22, 18), 15, 33),
        # 2: bắt đầu đẩy tới, kiếm 45°
        (GROUND_X, 273, 0.22, 0.30,
         (GROUND_X - 30, GROUND_Y), (GROUND_X + 24, GROUND_Y),
         (GROUND_X - 10, 300), (GROUND_X + 20, 296),
         1.20, (20, 6),  (18, 18), 15, 33),
        # 3: IMPACT — kiếm nằm ngang (pi/2), tay vươn hết
        (GROUND_X + 4, 271, 0.34, 0.40,
         (GROUND_X - 28, GROUND_Y), (GROUND_X + 28, GROUND_Y),
         (GROUND_X - 8, 299), (GROUND_X + 22, 294),
         math.pi / 2, (44, 4), (16, 18), 15, 33),
        # 4: giữ — hold
        (GROUND_X + 4, 271, 0.32, 0.38,
         (GROUND_X - 28, GROUND_Y), (GROUND_X + 28, GROUND_Y),
         (GROUND_X - 8, 299), (GROUND_X + 22, 294),
         math.pi / 2, (42, 5), (16, 18), 15, 33),
        # 5: thu về
        (GROUND_X - 2, 275, 0.10, 0.18,
         (GROUND_X - 30, GROUND_Y), (GROUND_X + 20, GROUND_Y),
         (GROUND_X - 12, 302), (GROUND_X + 20, 298),
         1.30, (8, 10),  (20, 18), 15, 33),
    ]
    save_anim("slash_jab", [
        draw_sparta(
            (hx, hy), torso_angle=ta, torso_bend=tb, l_leg=ll, r_leg=rl,
            l_knee=lk, r_knee=rk,
            weapon="sword", weapon_angle=wa, weapon_offset=wo,
            shield_offset=so, shield_rx=srx, shield_ry=sry,
        )
        for hx, hy, ta, tb, ll, rl, lk, rk, wa, wo, so, srx, sry in slash_jab_poses
    ], 70)

    # 8. block (hạ trọng tâm vừa phải, đầu nhô rõ trên mép khiên, chân tấn tự nhiên)
    save_anim("block", [
        draw_sparta(
            (GROUND_X - 6, 278 - abs(math.sin(i / 8.0 * math.tau)) * 2.0),
            torso_angle=0.16,
            torso_bend=0.32,
            l_leg=(GROUND_X - 24 - math.sin(i / 8.0 * math.tau) * 10, GROUND_Y - max(0, -math.cos(i / 8.0 * math.tau)) * 4),
            r_leg=(GROUND_X + 20 + math.sin(i / 8.0 * math.tau) * 10, GROUND_Y - max(0, math.cos(i / 8.0 * math.tau)) * 4),
            weapon_angle=math.pi / 2,
            weapon_offset=(-20, 14),
            shield_offset=(28, 22),
            shield_rx=13,
            shield_ry=32,
        )
        for i in range(8)
    ], 105)

    # 9. die (ngã gục)
    save_anim("die", [
        draw_sparta(
            (GROUND_X - 16 * (1 - (1 - i / 7.0) ** 2), 250 + 62 * (1 - (1 - i / 7.0) ** 2)),
            torso_angle=0.12 - 1.55 * (1 - (1 - i / 7.0) ** 2),
            l_leg=(GROUND_X - 12 + 42 * (1 - (1 - i / 7.0) ** 2), GROUND_Y),
            r_leg=(GROUND_X + 12 + 32 * (1 - (1 - i / 7.0) ** 2), GROUND_Y),
            weapon="none" if i > 3 else "spear",
            weapon_angle=0.05 + 1.4 * (i / 3.0) if i <= 3 else 1.5,
            shield_offset=(14 - 18 * (1 - (1 - i / 7.0) ** 2), 16 + 24 * (1 - (1 - i / 7.0) ** 2)),
        )
        for i in range(8)
    ], 95)

    save_spear_item()
    print("Generated all 9 Sparta animations + spear.png item cleanly.")


if __name__ == "__main__":
    main()
