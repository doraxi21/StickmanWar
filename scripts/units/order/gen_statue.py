"""v3 Hi-Bit Base Statue generator matching the iconic classic Stickman War pose (Hình 7):
Carved gray granite stickman standing proudly atop a rugged faceted stone boulder pedestal,
back arm lowered at side, front arm extended straight horizontally pointing forward across
the battlefield, with sculpted stone bevel shading and crisp chisel crack details.

Outputs clean Hi-Bit prop: animation/test/v3/props/statue_default.png
"""

from __future__ import annotations

import math
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from rig_math import FINISH_SCRIPT, OUT_BASE, SCRATCH_BASE, draw_capsule

W, H = 512, 560

# Locked carved granite stone palette (clean 3-tone stone + deep chisel shadow)
STONE_CRACK = (56, 62, 70, 255)
STONE_DARK = (92, 100, 110, 255)
STONE_MID = (146, 154, 164, 255)
STONE_LIGHT = (196, 204, 212, 255)
STONE_HI = (228, 234, 240, 255)


def draw_statue_skeleton_pass(
    d: ImageDraw.ImageDraw,
    *,
    hip: tuple[float, float],
    sh: tuple[float, float],
    hd: tuple[float, float],
    foot_l: tuple[float, float],
    foot_r: tuple[float, float],
    el_back: tuple[float, float],
    ha_back: tuple[float, float],
    ha_front: tuple[float, float],
    ox: float,
    oy: float,
    r_scale: float,
    col: tuple[int, int, int, int],
) -> None:
    def shf(p: tuple[float, float]) -> tuple[float, float]:
        return (p[0] + ox, p[1] + oy)

    # Legs, back arm, torso, neck, and continuous straight horizontal pointing front arm
    draw_capsule(d, shf(hip), shf(foot_l), 15.5 * r_scale, 13.5 * r_scale, col)
    draw_capsule(d, shf(hip), shf(foot_r), 16.0 * r_scale, 14.0 * r_scale, col)
    draw_capsule(d, shf((sh[0] - 8.0, sh[1] + 4.0)), shf(el_back), 14.0 * r_scale, 13.0 * r_scale, col)
    draw_capsule(d, shf(el_back), shf(ha_back), 13.0 * r_scale, 14.2 * r_scale, col)
    draw_capsule(d, shf(hip), shf(sh), 17.5 * r_scale, 18.5 * r_scale, col)
    draw_capsule(d, shf(sh), shf((hd[0] + 2.0, hd[1] + 24.0)), 12.5 * r_scale, 11.5 * r_scale, col)
    draw_capsule(d, shf((sh[0] + 4.0, sh[1] + 2.0)), shf(ha_front), 14.5 * r_scale, 13.0 * r_scale, col)


def render_default_statue() -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Key sculptural landmarks matching Hình 7 exactly
    hip = (232.0, 304.0)
    sh = (230.0, 198.0)
    hd = (224.0, 144.0)

    # Wide confident A-stance planted directly into rock pedestal
    foot_l = (162.0, 422.0)
    foot_r = (306.0, 424.0)

    # Back arm hanging bent smoothly at left side
    el_back = (166.0, 236.0)
    ha_back = (154.0, 298.0)

    # Front arm pointing STRAIGHT HORIZONTALLY forward (+x)
    ha_front = (394.0, 198.0)

    # 3 layered monolithic stone passes (zero joint seams!)
    for ox, oy, rs, col in [
        (0.0, 0.0, 1.00, STONE_DARK),
        (3.2, -2.2, 0.80, STONE_MID),
        (6.4, -4.6, 0.42, STONE_LIGHT),
    ]:
        draw_statue_skeleton_pass(
            d, hip=hip, sh=sh, hd=hd, foot_l=foot_l, foot_r=foot_r,
            el_back=el_back, ha_back=ha_back, ha_front=ha_front,
            ox=ox, oy=oy, r_scale=rs, col=col,
        )

    # 5. Sculpted round granite head
    hr = 40.0
    d.ellipse((hd[0] - hr, hd[1] - hr, hd[0] + hr, hd[1] + hr), fill=STONE_DARK)
    d.ellipse((hd[0] - hr + 5, hd[1] - hr + 3, hd[0] + hr - 1, hd[1] + hr - 5), fill=STONE_MID)
    d.ellipse((hd[0] - hr + 16, hd[1] - hr + 6, hd[0] + hr - 4, hd[1] + hr - 18), fill=STONE_LIGHT)
    d.ellipse((hd[0] + 4, hd[1] - hr + 10, hd[0] + hr - 10, hd[1] - 6), fill=STONE_HI)

    # 6. Carved stone chisel cracks (iconic Stick War statue wear details!)
    d.line([(238, 250), (222, 276), (230, 294)], fill=STONE_CRACK, width=4)
    d.line([(238, 250), (244, 272)], fill=STONE_CRACK, width=3)
    d.line([(194, 356), (206, 368), (190, 382)], fill=STONE_CRACK, width=4)
    d.line([(268, 344), (258, 364)], fill=STONE_CRACK, width=3)

    # 7. Rugged sculpted stone boulder pedestal at base (directly engulfing ankles!)
    # Base silhouette
    boulder = [
        (76, 514), (88, 464), (118, 426), (168, 408), (224, 396),
        (286, 404), (344, 422), (382, 464), (394, 514),
    ]
    d.polygon(boulder, fill=STONE_DARK)
    # Main lit upper-center rock body
    d.polygon([
        (100, 488), (124, 434), (172, 412), (224, 399),
        (284, 407), (336, 426), (362, 468), (334, 502), (144, 504),
    ], fill=STONE_MID)
    # Sunlit chiseled top rock planes
    d.polygon([(148, 426), (224, 400), (282, 408), (296, 432), (218, 444), (144, 442)], fill=STONE_LIGHT)
    d.polygon([(194, 412), (258, 408), (274, 424), (216, 428)], fill=STONE_HI)
    d.polygon([(294, 434), (340, 428), (366, 464), (320, 468)], fill=STONE_LIGHT)
    # Deep faceted rock shadow planes & cracks
    d.polygon([(82, 512), (96, 462), (144, 446), (162, 482), (148, 514)], fill=STONE_DARK)
    d.polygon([(216, 446), (254, 456), (272, 496), (224, 508), (192, 482)], fill=STONE_DARK)
    d.line([(164, 438), (186, 468), (172, 502)], fill=STONE_CRACK, width=5)
    d.line([(282, 436), (304, 474), (294, 508)], fill=STONE_CRACK, width=5)
    d.line([(228, 424), (242, 452)], fill=STONE_CRACK, width=4)

    return im


def main() -> None:
    raw_dir = SCRATCH_BASE / "statue_default"
    tmp_out = SCRATCH_BASE / "statue_default_finished"
    props_dir = OUT_BASE / "props"
    for d in (raw_dir, tmp_out):
        if d.exists():
            shutil.rmtree(d)
    raw_dir.mkdir(parents=True, exist_ok=True)
    props_dir.mkdir(parents=True, exist_ok=True)

    render_default_statue().save(raw_dir / "statue_00.png")

    cmd = [
        sys.executable,
        str(FINISH_SCRIPT),
        "hibit",
        "--frames",
        str(raw_dir),
        "--output-dir",
        str(tmp_out),
        "--loop-policy",
        "oneshot",
        "--character",
        "statue_default_v3",
        "--clip",
        "idle",
        "--role",
        "prop",
        "--target-height",
        "138",
        "--colors",
        "10",
        "--outline",
        "#0b0f17",
        "--canvas",
        "144x156",
        "--canvas-anchor",
        "68,148",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    print(f"[statue_default] rc={res.returncode}")
    if res.returncode not in (0, 4):
        print(res.stderr, file=sys.stderr)
        sys.exit(res.returncode)

    src_png = tmp_out / "frames" / "statue_00.png"
    dst_png = props_dir / "statue_default.png"
    shutil.copy2(src_png, dst_png)
    print(f"Finished v3 default statue -> {dst_png}")


if __name__ == "__main__":
    main()
