"""Clean 0-credit post-processor for Sylvan Swordsman's 6 Dreamina 4K sprite sheets:
  - Fixes 6x2 leap_attack seam clipping by grabbing the intact emerald crescent via connected components
    and recovering cleanly into idle stance (zero shield-hand flip!).
  - Uses the 100%-hand-consistent 4x2 Dreamina Attack sheet (shield ALWAYS front-right, sword ALWAYS
    right hand, single clean overhead-to-forward emerald crescent slash) with dark-body horizontal
    registration (zero teleporting during big slash VFX!).
  - Grounds every single frame of idle, run, attack, block, die, and grounded leap_attack frames
    strictly onto ay=142 (zero floating in the air!).
  - Renders full uncropped 192x160 review board + 6-action live GIF.
"""

from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
BRAIN = Path(r"C:\Users\Admin\.gemini\antigravity\brain\270746de-9600-4783-a73b-6eda5a7bbaed")
SCR_FULL = BRAIN / "scratch" / "pilot_sylvan_sword_full"
SCR_PILOT = BRAIN / "scratch" / "pilot_sylvan_sword"
SCR_PACKS = BRAIN / "scratch" / "dreamina_packs" / "sylvan" / "sword"

sys.path.insert(0, str(ROOT / "scripts" / "units"))
from dreamina_pack_pipeline import _wipe_ai_badge, key_magenta_despill  # noqa: E402

CW, CH = 192, 160
AX, AY = 84, 142


def _despill_1x(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGBA"), dtype=np.int16)
    arr[:, :, 3] = np.where(arr[:, :, 3] >= 115, 255, 0)
    fg = arr[:, :, 3] > 0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    mag = ((r + b) // 2) - g
    pink = fg & (mag > 12) & (b > g + 10) & (r > g + 10)
    if np.any(pink):
        cap = np.clip(g + 6, 0, 255)
        arr[pink, 0] = np.minimum(arr[pink, 0], cap[pink])
        arr[pink, 2] = np.minimum(arr[pink, 2], cap[pink])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def _dark_body_mask(im: Image.Image) -> np.ndarray:
    arr = np.array(im.convert("RGBA"))
    a = arr[:, :, 3] > 100
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    return (a & (r < 58) & (g < 58) & (b < 64)).astype(np.float32)


def _body_anchor_1x(im: Image.Image, *, grounded: bool = True) -> tuple[int, int]:
    """Return (cx_body, foot_y) using ONLY dark stickman body pixels (ignores wide green slash arcs!)."""
    arr = np.array(im.convert("RGBA"))
    fg = arr[:, :, 3] > 100
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    dark = fg & (r < 58) & (g < 58) & (b < 64)
    mask = dark if np.any(dark) else fg
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return im.width // 2, im.height
    # Use upper 55% of dark body (head + torso) for rock-steady X center (zero leg/slash jitter!)
    y_min, y_max = int(np.min(ys)), int(np.max(ys))
    upper = mask.copy()
    upper[y_min + max(8, int((y_max - y_min) * 0.55)):, :] = False
    uxs = np.where(upper)[1]
    cx = int(np.median(uxs)) if len(uxs) > 0 else int(np.median(xs))
    foot_y = int(np.max(ys)) + 1 if grounded else (y_max + 1)
    return cx, foot_y


def _align_to_order_x_and_ground(
    down: Image.Image,
    order_fr: Image.Image,
    *,
    pin_ground: bool = True,
    y_override: int | None = None,
) -> Image.Image:
    """Align Dreamina 1x sprite so its dark head/torso X matches Order's dark head/torso X
    and its feet sit strictly on AY (or follow Order's airborne foot_y when airborne!)."""
    ord_cx, ord_fy = _body_anchor_1x(order_fr, grounded=True)
    src_cx, src_fy = _body_anchor_1x(down, grounded=True)
    ox = ord_cx - src_cx
    if y_override is not None:
        oy = y_override - src_fy
    elif pin_ground:
        oy = AY - src_fy
    else:
        oy = ord_fy - src_fy
    # Clamp safely so sprite never clips outside 192x160!
    ox = max(2, min(CW - down.width - 2, ox))
    oy = max(2, min(CH - down.height - 2, oy))
    fr = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    fr.alpha_composite(down, (ox, oy))
    return fr


def _extract_row_components(row_keyed: Image.Image, expected_cols: int) -> list[Image.Image]:
    """Segment a single row of a sprite sheet by connected components (grouping pieces by column center)
    so wide emerald crescent slashes that cross the nominal grid line stay 100% intact with their character!"""
    arr = np.array(row_keyed.convert("RGBA"))
    h, w = arr.shape[:2]
    # Downsample mask 4x for ultra-fast connected component labeling
    small_a = np.array(row_keyed.getchannel("A").resize((w // 4, h // 4), Image.Resampling.NEAREST)) > 20
    sh, sw = small_a.shape
    seen = np.zeros((sh, sw), dtype=bool)
    comps: list[tuple[int, int, int, int, int, list[tuple[int, int]]]] = []
    for y in range(sh):
        for x in range(sw):
            if small_a[y, x] and not seen[y, x]:
                dq: deque[tuple[int, int]] = deque([(y, x)])
                seen[y, x] = True
                pts = [(y, x)]
                mnx = mxx = x
                mny = mxy = y
                while dq:
                    cy, cx = dq.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < sh and 0 <= nx < sw and small_a[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            dq.append((ny, nx))
                            pts.append((ny, nx))
                            if nx < mnx: mnx = nx
                            if nx > mxx: mxx = nx
                            if ny < mny: mny = ny
                            if ny > mxy: mxy = ny
                if len(pts) >= 4:
                    comps.append((len(pts), mnx, mny, mxx, mxy, pts))

    # Find the `expected_cols` largest main body components sorted left-to-right!
    main_comps = sorted(sorted(comps, key=lambda c: c[0], reverse=True)[:expected_cols], key=lambda c: (c[1] + c[3]) * 0.5)
    centers = [((c[1] + c[3]) * 0.5) for c in main_comps]
    # Assign every component to its nearest main body (or by horizontal distance to main body bbox)
    buckets: list[np.ndarray] = [np.zeros((sh, sw), dtype=bool) for _ in range(expected_cols)]
    for comp in comps:
        area, mnx, mny, mxx, mxy, pts = comp
        # Skip tiny isolated noise far from any character
        best_i = 0
        best_d = 1e9
        for i, mc in enumerate(main_comps):
            # Horizontal distance to main component bbox (prefer owner on the LEFT for trailing/front slash arcs)
            dx = 0.0 if (mnx <= mc[3] and mxx >= mc[1]) else min(abs(mnx - mc[3]), abs(mxx - mc[1]))
            if dx < best_d:
                best_d = dx
                best_i = i
        if best_d < sw / (expected_cols * 1.15):
            for py, px in pts:
                buckets[best_i][py, px] = True

    out: list[Image.Image] = []
    for i in range(expected_cols):
        # Upscale mask cleanly back to full row resolution with small dilation
        m_img = Image.fromarray((buckets[i].astype(np.uint8) * 255), "L").resize((w, h), Image.Resampling.NEAREST)
        m_arr = np.array(m_img) > 0
        ys, xs = np.where(m_arr)
        if len(xs) == 0:
            out.append(Image.new("RGBA", (64, 64), (0, 0, 0, 0)))
            continue
        x0, x1 = max(0, int(np.min(xs)) - 6), min(w, int(np.max(xs)) + 7)
        y0, y1 = max(0, int(np.min(ys)) - 6), min(h, int(np.max(ys)) + 7)
        sub = arr[y0:y1, x0:x1].copy()
        sub[~m_arr[y0:y1, x0:x1], 3] = 0
        out.append(Image.fromarray(sub, "RGBA"))
    return out


def _extract_grid_intact(raw_path: Path, cols: int, rows: int) -> list[Image.Image]:
    raw = _wipe_ai_badge(Image.open(raw_path).convert("RGBA"))
    W, H = raw.size
    rh = H // rows
    out: list[Image.Image] = []
    for r in range(rows):
        row_im = key_magenta_despill(raw.crop((0, r * rh, W, (r + 1) * rh)))
        out.extend(_extract_row_components(row_im, cols))
    return out


def _scale_to_body_h(im: Image.Image, scale: float) -> Image.Image:
    nw = max(4, round(im.width * scale))
    nh = max(4, round(im.height * scale))
    return _despill_1x(im.resize((nw, nh), Image.Resampling.BOX))


def _measure_body_h(im: Image.Image) -> int:
    arr = np.array(im.convert("RGBA"))
    fg = arr[:, :, 3] > 100
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    dark = fg & (r < 58) & (g < 58) & (b < 64)
    ys = np.where(dark if np.any(dark) else fg)[0]
    return int(np.max(ys) - np.min(ys) + 1) if len(ys) > 0 else im.height


def _rotate_grounded(im: Image.Image, deg: float) -> Image.Image:
    """Rotate sprite backward around bottom-center foot pivot and keep feet on ground."""
    w, h = im.size
    pad = max(w, h) + 16
    piv = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
    piv.alpha_composite(im, (pad - w // 2, pad - h))
    rot = piv.rotate(deg, resample=Image.Resampling.NEAREST, center=(pad, pad))
    bb = rot.getbbox()
    return rot.crop(bb) if bb else im


def main() -> None:
    TARGET_BODY_H = 74  # Matches Order Sword body height cleanly!
    unit_out = ASSETS / "units" / "sylvan" / "sword"

    def load_order_frames(act: str, n: int) -> list[Image.Image]:
        sh = Image.open(ASSETS / "units" / "order" / "sword" / act / f"{act}_sheet_1x.png").convert("RGBA")
        return [sh.crop((i * CW, 0, (i + 1) * CW, CH)) for i in range(n)]

    # 1. IDLE (8f) — grounded, steady feet, smooth loop (f7 mirrors f1 cleanly)
    idle_raw = _extract_grid_intact(SCR_FULL / "sylvan_sword_idle_raw.png", 4, 2)
    idle_sc = TARGET_BODY_H / max(1, _measure_body_h(idle_raw[0]))
    ord_idle = load_order_frames("idle", 8)
    idle_src = [idle_raw[i] for i in [0, 1, 2, 3, 4, 5, 6, 1]]
    idle_frs = [_align_to_order_x_and_ground(_scale_to_body_h(im, idle_sc), ord_idle[i], pin_ground=True) for i, im in enumerate(idle_src)]

    # 2. RUN (10f) — crisp 10-frame Order-pose run with near-leg emerald highlight, grounded feet!
    run_raw = _extract_grid_intact(SCR_FULL / "sylvan_sword_run_raw.png", 5, 2)
    run_sc = TARGET_BODY_H / max(1, float(np.median([_measure_body_h(im) for im in run_raw])))
    ord_run = load_order_frames("run", 10)
    run_frs = [_align_to_order_x_and_ground(_scale_to_body_h(im, run_sc), ord_run[i], pin_ground=True) for i, im in enumerate(run_raw)]

    # 3. ATTACK (10f) — 100% hand-consistent 4x2 Dreamina Attack sheet (shield ALWAYS front-right, sword ALWAYS right hand!)
    atk_raw = _extract_grid_intact(SCR_PILOT / "attack_sheet_raw.png", 4, 2)
    atk_sc = TARGET_BODY_H / max(1, _measure_body_h(atk_raw[0]))
    ord_atk = load_order_frames("attack", 10)
    # 8 clean poses -> 10 frames with natural 2-frame hold at overhead peak (2) and emerald crescent slash impact (4)!
    atk_map = [0, 1, 2, 2, 3, 4, 4, 5, 6, 7]
    atk_frs = [_align_to_order_x_and_ground(_scale_to_body_h(atk_raw[idx], atk_sc), ord_atk[i], pin_ground=True) for i, idx in enumerate(atk_map)]

    # 4. BLOCK (6f) — grounded, zero wobble, carved shield + vertical emerald sword
    blk_raw = _extract_grid_intact(SCR_FULL / "sylvan_sword_block_raw.png", 3, 2)
    blk_sc = TARGET_BODY_H / max(1, _measure_body_h(blk_raw[0]))
    ord_blk = load_order_frames("block", 6)
    blk_frs = [_align_to_order_x_and_ground(_scale_to_body_h(im, blk_sc), ord_blk[i], pin_ground=True) for i, im in enumerate(blk_raw)]

    # 5. LEAP_ATTACK (12f) — INTACT unclipped emerald crescent via component segmentation!
    #    Measure scale from upright recovery pose (leap_raw[10]), NOT crouched f0, so height matches idle/run 1:1!
    leap_raw = _extract_grid_intact(SCR_FULL / "sylvan_sword_leap_attack_raw.png", 6, 2)
    leap_sc = TARGET_BODY_H / max(1, _measure_body_h(leap_raw[10]))
    ord_leap = load_order_frames("leap_attack", 12)
    leap_order = [0, 1, 2, 3, 4, 6, 5, 7, 8, 9]
    leap_frs: list[Image.Image] = []
    for i, ridx in enumerate(leap_order):
        is_air = (2 <= i <= 5)
        down = _scale_to_body_h(leap_raw[ridx], leap_sc)
        leap_frs.append(_align_to_order_x_and_ground(down, ord_leap[i], pin_ground=(not is_air)))
    # Smooth recovery frames f10 & f11 back into exact combat idle guard (consistent shield on front!)
    leap_frs.append(idle_frs[1])
    leap_frs.append(idle_frs[0])

    # 6. DIE (8f) — 100% GROUNDED (ZERO floating in the sky!), smooth 8-frame knockback collapse!
    die_src_full = _extract_grid_intact(SCR_PACKS / "idle_block_die_sheet_raw.png", 4, 2)
    die4 = die_src_full[4:8]
    die_sc = TARGET_BODY_H / max(1, _measure_body_h(die4[0]))
    d0 = _scale_to_body_h(die4[0], die_sc)  # upright stagger
    d1 = _scale_to_body_h(die4[1], die_sc)  # leaning back
    d2 = _scale_to_body_h(die4[2], die_sc)  # kneeling collapse
    d3 = _scale_to_body_h(die4[3], die_sc)  # lying flat defeated
    die_seq = [
        d0,
        _rotate_grounded(d0, 14),
        d1,
        _rotate_grounded(d1, 18),
        d2,
        _rotate_grounded(d2, 10),
        d3,
        d3,
    ]
    ord_die = load_order_frames("die", 8)
    die_frs = []
    for i, d_im in enumerate(die_seq):
        # Pin lowest opaque pixel STRICTLY on ground line AY=142 so character NEVER floats!
        bb = d_im.getbbox()
        crop = d_im.crop(bb) if bb else d_im
        ord_cx, _ = _body_anchor_1x(ord_die[i], grounded=True)
        src_cx, _ = _body_anchor_1x(crop, grounded=True)
        ox = max(2, min(CW - crop.width - 2, ord_cx - src_cx))
        oy = max(2, min(CH - crop.height - 2, AY - crop.height))
        fr = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        fr.alpha_composite(crop, (ox, oy))
        die_frs.append(fr)

    all_actions = [
        ("idle", 10, True, idle_frs, (188, 220, 234, 255), (92, 136, 76, 255)),
        ("run", 15, True, run_frs, (188, 220, 234, 255), (92, 136, 76, 255)),
        ("attack", 18, False, atk_frs, (38, 46, 62, 255), (56, 68, 86, 255)),
        ("block", 12, False, blk_frs, (188, 220, 234, 255), (92, 136, 76, 255)),
        ("leap_attack", 16, False, leap_frs, (38, 46, 62, 255), (56, 68, 86, 255)),
        ("die", 12, False, die_frs, (38, 46, 62, 255), (56, 68, 86, 255)),
    ]

    manifest_actions = []
    for act, fps, loop, flist, bgc, grc in all_actions:
        act_dir = unit_out / act
        act_dir.mkdir(parents=True, exist_ok=True)
        strip = Image.new("RGBA", (CW * len(flist), CH), (0, 0, 0, 0))
        for i, fr in enumerate(flist):
            strip.paste(fr, (i * CW, 0))
        strip.save(act_dir / f"{act}_sheet_1x.png")
        manifest_actions.append({
            "action": act, "frames": len(flist), "fps": fps, "loop": loop,
            "frameSize": [CW, CH], "anchor": [AX, AY], "sheet": f"{act}/{act}_sheet_1x.png",
        })

        # Individual 2x uncropped GIF showing FULL 192x160 cell!
        gw, gh = CW * 2, CH * 2
        gframes = []
        for fr in flist:
            bg = Image.new("RGBA", (gw, gh), bgc)
            gd = ImageDraw.Draw(bg)
            gd.rectangle((0, AY * 2, gw, gh), fill=grc)
            gd.line((0, AY * 2, gw, AY * 2), fill=(32, 42, 46, 255), width=2)
            bg.alpha_composite(fr.resize((gw, gh), Image.Resampling.NEAREST), (0, 0))
            gframes.append(bg.convert("P", palette=Image.Palette.ADAPTIVE))
        if not loop:
            gframes = gframes + [gframes[-1]] * 4
        gframes[0].save(BRAIN / f"pilot_sylvan_sword_{act}.gif", save_all=True, append_images=gframes[1:], duration=round(1000 / fps), loop=0)

    # Full uncropped 192x160 6-action contact review board (scaled cleanly 0.72x so ZERO pixels clipped!)
    bw, bh = 140, 118
    rev = Image.new("RGBA", (102 + 12 * (bw + 4) + 16, 40 + 6 * (bh + 10)), (20, 28, 40, 255))
    rd = ImageDraw.Draw(rev)
    rd.text((16, 12), "SYLVAN SWORDSMAN — CLEAN 6-ACTION SET (FULL UNCROPPED 192x160 · GROUNDED DIE · CONSISTENT SHIELD ATTACK)", fill=(238, 198, 112, 255))
    for ridx, (act, _, _, flist, bgc, grc) in enumerate(all_actions):
        oy = 40 + ridx * (bh + 10)
        rd.text((10, oy + 42), f"{act.upper()}\n({len(flist)}f)", fill=(140, 226, 174, 255))
        gy_b = round(AY * (bh / CH))
        for i, fr in enumerate(flist):
            ox = 102 + i * (bw + 4)
            rd.rectangle((ox, oy, ox + bw, oy + bh), fill=bgc, outline=(72, 92, 116, 255))
            rd.rectangle((ox + 1, oy + gy_b, ox + bw - 1, oy + bh - 1), fill=grc)
            rev.alpha_composite(fr.resize((bw, bh), Image.Resampling.NEAREST), (ox, oy))
    rev.save(BRAIN / "sylvan_sword_full6_review.png")

    # Full uncropped 3x2 live animated GIF showing ALL 6 actions with ZERO clipping!
    tile_w, tile_h = 240, 200  # 1.25x of full 192x160 cell!
    combo_w, combo_h = 3 * (tile_w + 8) + 8, 2 * (tile_h + 8) + 36
    gy_t = round(AY * (tile_h / CH))
    cframes = []
    for t in range(24):
        im = Image.new("RGBA", (combo_w, combo_h), (18, 26, 36, 255))
        cd = ImageDraw.Draw(im)
        cd.text((12, 8), "SYLVAN SWORDSMAN — ALL 6 ACTIONS LIVE (FULL UNCROPPED CELL · ZERO FLOATING · CONSISTENT SHIELD)", fill=(238, 198, 112, 255))
        for idx, (act, _, _, flist, bgc, grc) in enumerate(all_actions):
            rr, cc = divmod(idx, 3)
            ox, oy = 8 + cc * (tile_w + 8), 32 + rr * (tile_h + 8)
            cd.rectangle((ox, oy, ox + tile_w, oy + tile_h), fill=bgc, outline=(72, 92, 116, 255))
            cd.rectangle((ox + 1, oy + gy_t, ox + tile_w - 1, oy + tile_h - 1), fill=grc)
            cd.line((ox + 1, oy + gy_t, ox + tile_w - 1, oy + gy_t), fill=(30, 40, 44, 255), width=2)
            fr = flist[t % len(flist)]
            im.alpha_composite(fr.resize((tile_w, tile_h), Image.Resampling.NEAREST), (ox, oy))
            cd.text((ox + 8, oy + 6), f"{act.upper()} ({len(flist)}f)", fill=(20, 30, 40, 255) if bgc[0] > 100 else (238, 198, 112, 255))
        cframes.append(im.convert("P", palette=Image.Palette.ADAPTIVE))
    cframes[0].save(BRAIN / "sylvan_sword_all6_live.gif", save_all=True, append_images=cframes[1:], duration=72, loop=0)

    manifest = {
        "pack": "sylvan", "unit": "sword",
        "version": "v7_dreamina_order_pose",
        "art_source": "dreamina_seedream_5.5_order_pose",
        "canvas": [CW, CH],
        "actions": manifest_actions,
    }
    (unit_out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Cleanly packed all 6 Sylvan Swordsman actions (0 credits) ->", unit_out)


if __name__ == "__main__":
    main()
