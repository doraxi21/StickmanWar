"""Dedicated Chaos / Blood-Iron ENEMY Faction Hi-Bit Asset Generator -> animation/test/v3/enemy/

Completely independent enemy units & Chaos obsidian war-statue (zero runtime tint hacks!):
  - enemy/miner   (192x160, 4 actions): horned iron cap, crimson bandana, ember headlamp, jagged pickaxe
  - enemy/sword   (192x160, 6 actions): twin-horned Viking obsidian helm, amber eyes, serrated cleaver
  - enemy/archer  (192x160, 4 actions + arrow): spiked burgundy war-hood, dark bone recurve bow, fiery arrows
  - enemy/sparta  (192x160, 10 actions + spear): horned dread-helm, octagonal spiked fang-shield, barbed pike & falchion
  - enemy/mage    (192x160, 6 actions): twisted horned warlock hat, tattered dark-crimson cloak, shadow-fire orb staff
  - enemy/giant   (288x240, 5 actions): spiked iron crown & shoulder spikes, iron-banded war-club
  - enemy/props/statue_enemy.png (144x156): obsidian-basalt horned war-statue with glowing ember fissures
"""

from __future__ import annotations

import math
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "drafts" / "test_prototypes" / "v3_units"))

from rig_math import (  # noqa: E402
    FINISH_SCRIPT,
    OUT_BASE,
    SCRATCH_BASE,
    build_unit_hibit_set,
    draw_capsule,
    draw_curved_torso,
    draw_flowing_ribbon,
    draw_heroic_cape,
    draw_pleated_robe,
    draw_stick_leg,
    pt_from_angle,
    scissor_leg_angles,
)

# Chaos / Blood-Iron shared faction tokens (each unit uses its own isolated subset <= 16 colors)
E_BODY = (52, 14, 20, 255)
E_BODY_B = (32, 10, 16, 255)
E_RIM = (138, 52, 56, 255)

OBSIDIAN_D = (36, 30, 38, 255)
OBSIDIAN_M = (78, 66, 78, 255)
OBSIDIAN_L = (136, 122, 134, 255)

HORN_D = (156, 128, 92, 255)
HORN_L = (242, 224, 184, 255)

CRIMSON_D = (118, 16, 24, 255)
CRIMSON_M = (204, 34, 38, 255)
EMBER_M = (246, 118, 36, 255)
EMBER_HI = (255, 224, 112, 255)

BRONZE_D = (112, 68, 24, 255)
BRONZE_M = (188, 126, 44, 255)
BRONZE_L = (240, 194, 96, 255)

SHADOW_P = (146, 36, 168, 255)
SHADOW_L = (224, 92, 232, 255)

W, H = 640, 640
GY = 520.0
CX = 280.0


def _lp(origin: tuple[float, float], tilt: float, lx: float, ly: float) -> tuple[float, float]:
    rad = math.radians(tilt)
    ca, sa = math.cos(rad), math.sin(rad)
    return (origin[0] + lx * ca - ly * sa, origin[1] + lx * sa + ly * ca)


# ===========================================================================
# 1. ENEMY MINER — Chaos Blood-Miner (horned iron cap, red bandana, jagged pick)
# ===========================================================================
def _render_e_miner(hip, tor, ht, nl, fl, na, fa, pk, clamp=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 74, hip[1] - math.cos(tr) * 74)
    hd = (sh[0] + math.sin(tr) * 26, sh[1] - math.cos(tr) * 26)
    # Scorched iron-strapped ore pack on back
    sx, sy = (hip[0] + sh[0]) * 0.5 - math.cos(tr) * 26, (hip[1] + sh[1]) * 0.5 - math.sin(tr) * 26
    d.ellipse((sx - 23, sy - 20, sx + 23, sy + 24), fill=OBSIDIAN_D)
    d.ellipse((sx - 18, sy - 16, sx + 18, sy + 18), fill=BRONZE_D)
    d.polygon([(sx - 10, sy - 16), (sx, sy - 27), (sx + 12, sy - 15)], fill=EMBER_HI)

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 58, 56, GY, E_BODY_B, None, clamp_ground=clamp)
    fel = pt_from_angle(sh, 35, fa[0]); fha = pt_from_angle(fel, 33, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 7.8, 6.6, E_BODY_B); draw_capsule(d, fel, fha, 6.6, 6.0, E_BODY_B)

    draw_curved_torso(d, hip, sh, tor, E_BODY, E_RIM, r_base=10.2, r_chest_add=3.6)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 8.2, 7.2, E_BODY)
    d.ellipse((hd[0] - 25.5, hd[1] - 25.5, hd[0] + 25.5, hd[1] + 25.5), fill=E_BODY)

    # Crimson bandana + spiked dark-iron miner cap + glowing ember headlamp
    d.polygon([_lp(hd, ht, -27, -2), _lp(hd, ht, 27, -2), _lp(hd, ht, 26, 7), _lp(hd, ht, -26, 7)], fill=CRIMSON_M)
    d.polygon([_lp(hd, ht, -28, -4), _lp(hd, ht, -22, -26), _lp(hd, ht, 0, -32), _lp(hd, ht, 22, -24), _lp(hd, ht, 29, -4)], fill=OBSIDIAN_M)
    d.polygon([_lp(hd, ht, -14, -28), _lp(hd, ht, -24, -44), _lp(hd, ht, -6, -30)], fill=HORN_L)
    d.polygon([_lp(hd, ht, 6, -28), _lp(hd, ht, 16, -42), _lp(hd, ht, 16, -26)], fill=HORN_L)
    d.ellipse((_lp(hd, ht, 18, -14)[0] - 7, _lp(hd, ht, 18, -14)[1] - 7, _lp(hd, ht, 18, -14)[0] + 7, _lp(hd, ht, 18, -14)[1] + 7), fill=EMBER_M)
    d.ellipse((_lp(hd, ht, 19, -14)[0] - 4, _lp(hd, ht, 19, -14)[1] - 4, _lp(hd, ht, 19, -14)[0] + 4, _lp(hd, ht, 19, -14)[1] + 4), fill=EMBER_HI)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 58, 56, GY, E_BODY, E_RIM, clamp_ground=clamp)
    nel = pt_from_angle(sh, 35, na[0]); nha = pt_from_angle(nel, 33, na[0] + na[1])
    # Jagged Chaos Iron Pickaxe
    pr = math.radians(pk); ca, sa = math.cos(pr), math.sin(pr); nx, ny = -sa, ca
    def pp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa + ly * ny)
    d.polygon([pp(-26, -4.5), pp(84, -4.5), pp(84, 4.5), pp(-26, 4.5)], fill=BRONZE_D)
    d.polygon([pp(68, -42), pp(88, -12), pp(96, 0), pp(88, 12), pp(66, 44), pp(75, 16), pp(75, -16)], fill=OBSIDIAN_L)
    d.polygon([pp(68, -42), pp(96, 0), pp(78, 0), pp(75, -16)], fill=HORN_L)
    draw_capsule(d, sh, nel, 8.2, 7.0, E_BODY); draw_capsule(d, nel, nha, 7.0, 6.4, E_BODY)
    return img


def build_enemy_miner():
    def idle(n):
        return [_render_e_miner((CX - 4, GY - 108 + math.sin(2 * math.pi * i / n) * 2.2), 8 + math.sin(2 * math.pi * i / n), 4, (16, 18, 0), (-16, 8, 4), (24, 34), (-14, 32), -54) for i in range(n)]
    def walk(n):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n; c = math.cos(tau)
            out.append(_render_e_miner((CX - 4 + 2.5 * math.sin(2 * tau), GY - 108 - 9 * math.cos(2 * tau)), 15 + 2 * math.cos(2 * tau), 6, scissor_leg_angles(tau, 32, 50), scissor_leg_angles(tau + math.pi, 32, 50), (-10 - 20 * c, 44), (10 + 28 * c, 50), -34 - 22 * c))
        return out
    def mine(n):
        keys = [(-4,0,12,4,(22,26,0),(-20,10,4),(20,38),(16,40),-56),(-8,2,4,-2,(18,24,0),(-24,14,6),(88,42),(78,46),-110),(-12,4,-6,-6,(14,22,0),(-28,16,8),(144,34),(132,38),-150),(-12,4,-8,-8,(14,22,0),(-28,16,8),(152,30),(140,34),-158),(0,2,16,8,(28,30,0),(-22,12,6),(92,16),(84,20),-42),(12,8,36,16,(36,42,0),(-26,16,8),(38,12),(32,16),34),(14,10,38,18,(38,44,0),(-28,18,8),(32,16),(26,20),40),(8,6,28,12,(30,36,0),(-24,14,6),(28,26),(24,28),14),(2,2,18,8,(25,30,0),(-22,12,5),(24,32),(20,34),-22),(-4,0,12,4,(22,26,0),(-20,10,4),(20,38),(16,40),-56)]
        return [_render_e_miner((CX + hx, GY - 108 + hy), tor, ht, nl, fl, na, fa, pk) for hx, hy, tor, ht, nl, fl, na, fa, pk in keys[:n]]
    def die(n):
        keys = [(0,0,4,(16,18,0),(-16,10,4),(24,32),(-10,30),-54),(-2,6,-16,(22,18,0),(-8,12,4),(44,22),(18,24),-62),(-4,18,-34,(32,20,-4),(10,14,0),(58,14),(36,18),-56),(-6,36,-50,(44,22,-8),(26,16,-4),(66,10),(48,14),-40),(-8,56,-66,(58,20,-12),(44,18,-8),(72,8),(60,10),-20),(-10,72,-78,(70,16,-16),(60,16,-12),(76,8),(70,8),0),(-10,82,-85,(80,12,-20),(74,12,-16),(82,6),(78,6),10),(-10,84,-87,(84,10,-20),(78,10,-16),(84,4),(82,4),14)]
        return [_render_e_miner((CX + hx, GY - 108 + hy), tor, tor * 0.85, nl, fl, na, fa, pk, clamp=True) for hx, hy, tor, nl, fl, na, fa, pk in keys[:n]]
    build_unit_hibit_set(unit="miner", out_subdir="enemy", actions=[("idle",6,10,"cycle",idle),("walk",10,14,"cycle",walk),("mine",10,14,"cycle",mine),("die",8,12,"oneshot",die)], ref_action="walk", target_height=72, colors=15, canvas="192x160", canvas_anchor="84,142")


# ===========================================================================
# 2. ENEMY SWORD — Blood-Iron Raider (twin-horned obsidian helm + serrated cleaver)
# ===========================================================================
def _render_e_sword(hip, tor, ht, nl, fl, na, fa, sw_deg, phase, wind=0.6, smear=0.0, clamp=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 78, hip[1] - math.cos(tr) * 78)
    hd = (sh[0] + math.sin(tr) * 28, sh[1] - math.cos(tr) * 28)

    # Torn amber-crimson waist sash
    draw_flowing_ribbon(d, (hip[0] - 8, hip[1] + 5), phase, length=46 + 52 * wind, width=10.5, wind=wind, drop=42, col_dark=CRIMSON_D, col_mid=EMBER_M, col_light=EMBER_HI, ground_y=GY, phase_shift=0.4, swallowtail=True)
    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 62, 60, GY, E_BODY_B, None, clamp_ground=clamp, greave=(OBSIDIAN_D, OBSIDIAN_M))
    fel = pt_from_angle(sh, 37, fa[0]); fha = pt_from_angle(fel, 35, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 8.2, 6.8, E_BODY_B); draw_capsule(d, fel, fha, 6.8, 6.2, E_BODY_B)

    # Dark horned helm scarf ribbon
    draw_flowing_ribbon(d, (hd[0] - 20, hd[1] - 2), phase, length=46 + 44 * wind, width=6.8, wind=wind, drop=28, col_dark=CRIMSON_D, col_mid=CRIMSON_M, col_light=EMBER_M, ground_y=GY, phase_shift=1.0)

    draw_curved_torso(d, hip, sh, tor, E_BODY, E_RIM, r_base=11.0, r_chest_add=4.0)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 10, hd[1] + math.cos(tr) * 10), 8.6, 7.6, E_BODY)
    d.ellipse((hd[0] - 26.5, hd[1] - 26.5, hd[0] + 26.5, hd[1] + 26.5), fill=E_BODY)

    # Twin-horned Obsidian Barbarian Raider Helm + glowing amber eye!
    d.polygon([_lp(hd, ht, -28, 6), _lp(hd, ht, -26, -18), _lp(hd, ht, -10, -29), _lp(hd, ht, 14, -28), _lp(hd, ht, 28, -12), _lp(hd, ht, 26, 8), _lp(hd, ht, 8, 2), _lp(hd, ht, -14, 4)], fill=OBSIDIAN_M)
    d.polygon([_lp(hd, ht, -14, -26), _lp(hd, ht, 14, -26), _lp(hd, ht, 25, -13), _lp(hd, ht, 8, -12)], fill=OBSIDIAN_L)
    # Curved ivory-steel Viking horns!
    d.polygon([_lp(hd, ht, -18, -20), _lp(hd, ht, -36, -42), _lp(hd, ht, -24, -56), _lp(hd, ht, -22, -40), _lp(hd, ht, -8, -24)], fill=HORN_D)
    d.polygon([_lp(hd, ht, -16, -22), _lp(hd, ht, -32, -42), _lp(hd, ht, -24, -54), _lp(hd, ht, -20, -40)], fill=HORN_L)
    d.polygon([_lp(hd, ht, 12, -22), _lp(hd, ht, 30, -42), _lp(hd, ht, 20, -56), _lp(hd, ht, 16, -38), _lp(hd, ht, 4, -24)], fill=HORN_L)
    # Glowing amber warrior eye
    d.polygon([_lp(hd, ht, 10, -6), _lp(hd, ht, 22, -8), _lp(hd, ht, 21, -1), _lp(hd, ht, 12, 0)], fill=EMBER_HI)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 62, 60, GY, E_BODY, E_RIM, clamp_ground=clamp, greave=(OBSIDIAN_M, OBSIDIAN_L))
    nel = pt_from_angle(sh, 37, na[0]); nha = pt_from_angle(nel, 35, na[0] + na[1])

    # Wicked Serrated Chaos Cleaver-Sword
    rad = math.radians(sw_deg); ca, sa = math.cos(rad), math.sin(rad); nx, ny = -sa, ca
    def sp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa + ly * ny)
    if abs(smear) > 1.0:
        oa, ia = [], []
        for k in range(8):
            a = math.radians(sw_deg - smear * (k / 7.0))
            oa.append((nha[0] + math.cos(a) * 144, nha[1] + math.sin(a) * 144))
            ia.append((nha[0] + math.cos(a) * 76, nha[1] + math.sin(a) * 76))
        d.polygon(oa + list(reversed(ia)), fill=EMBER_M)
        d.polygon(oa[:4] + list(reversed(ia[:4])), fill=EMBER_HI)
    d.polygon([sp(6, 0), sp(138, -2), sp(114, 14), sp(86, 8), sp(64, 14), sp(6, 11)], fill=OBSIDIAN_M)
    d.polygon([sp(6, -10), sp(112, -10), sp(138, -2), sp(6, 0)], fill=OBSIDIAN_L)
    d.polygon([sp(6, -10), sp(138, -2), sp(110, -4), sp(10, -4)], fill=HORN_L)
    d.polygon([sp(-24, -5), sp(6, -5), sp(6, 5), sp(-24, 5)], fill=CRIMSON_D)
    d.polygon([sp(0, -22), sp(12, -16), sp(8, 0), sp(12, 16), sp(0, 22), sp(-4, 0)], fill=BRONZE_M)

    draw_capsule(d, sh, nel, 8.6, 7.4, E_BODY); draw_capsule(d, nel, nha, 7.4, 6.8, E_BODY)
    # Spiked shoulder pauldron
    d.polygon([_lp(sh, tor * 0.4, -18, -4), _lp(sh, tor * 0.4, -6, -24), _lp(sh, tor * 0.4, 8, -14), _lp(sh, tor * 0.4, 16, -4), _lp(sh, tor * 0.4, 10, 10), _lp(sh, tor * 0.4, -12, 8)], fill=OBSIDIAN_M)
    d.polygon([_lp(sh, tor * 0.4, -12, -10), _lp(sh, tor * 0.4, -6, -24), _lp(sh, tor * 0.4, 4, -12)], fill=HORN_L)
    return img


def build_enemy_sword():
    def idle(n):
        return [_render_e_sword((CX - 4, GY - 115 + math.sin(2 * math.pi * i / n) * 2.5), 9 + math.sin(2 * math.pi * i / n), 4, (22, 24, 0), (-22, 8, 4), (24, 28), (-16, 34), -34, i / n, 0.38) for i in range(n)]
    def run(n):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n; c = math.cos(tau)
            out.append(_render_e_sword((CX - 4 + 3 * math.sin(2 * tau), GY - 114 - 11 * math.cos(2 * tau)), 18.5 + 2.5 * math.cos(2 * tau), 8, scissor_leg_angles(tau, 36, 58), scissor_leg_angles(tau + math.pi, 36, 58), (-12 - 24 * c, 42 + 18 * max(0, -c)), (8 + 36 * c, 58), -18 - 34 * math.cos(tau - 0.35), i / n, 1.0))
        return out
    def attack(n):
        keys = [(-4,0,10,4,(22,24,0),(-22,8,4),(24,28),(-16,34),-34,0),(-10,2,2,-2,(18,22,0),(-26,12,6),(96,38),(-28,36),-95,0),(-16,4,-6,-6,(14,20,0),(-30,16,8),(148,32),(-36,40),-138,0),(-6,0,12,4,(28,26,0),(-24,10,6),(118,12),(-32,32),-72,42),(14,4,28,12,(42,38,0),(-34,12,14),(62,4),(-38,28),8,72),(18,6,30,14,(44,42,0),(-36,14,16),(36,8),(-34,30),32,34),(14,5,24,10,(38,36,0),(-32,12,12),(28,16),(-26,32),24,0),(6,3,17,7,(30,30,0),(-26,10,8),(26,22),(-20,34),2,0),(0,1,12,5,(25,26,0),(-24,9,6),(25,26),(-18,34),-20,0),(-4,0,10,4,(22,24,0),(-22,8,4),(24,28),(-16,34),-34,0)]
        return [_render_e_sword((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, 0.85 if 3 <= i <= 5 else 0.45, sm) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, sm) in enumerate(keys[:n])]
    def block(n):
        keys = [(-4,0,10,4,(22,24,0),(-22,8,4),(24,28),(-16,34),-34),(-8,4,6,2,(26,32,0),(-26,12,6),(48,52),(20,56),-68),(-12,7,4,1,(30,38,0),(-30,16,8),(58,66),(38,64),-88),(-13,8,3,1,(31,40,0),(-31,17,8),(56,68),(36,66),-90),(-11,6,5,2,(29,36,0),(-29,15,7),(54,62),(32,60),-84),(-6,2,8,3,(24,28,0),(-24,10,5),(34,40),(2,44),-50)]
        return [_render_e_sword((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, 0.45) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw) in enumerate(keys[:n])]
    def leap(n):
        keys = [(-6,6,22,10,(32,44,0),(-24,28,10),(14,34),(-22,40),-28,0,True),(-10,16,32,14,(42,66,0),(-20,50,14),(-12,46),(20,50),-52,0,True),(-4,-22,14,4,(48,52,12),(-32,22,28),(115,36),(-26,42),-108,0,False),(4,-56,2,-4,(56,72,16),(-38,42,34),(152,28),(-34,46),-148,0,False),(12,-68,-4,-6,(50,68,14),(-44,54,36),(165,22),(-36,48),-162,0,False),(18,-52,12,4,(44,56,12),(-46,58,34),(138,14),(-34,40),-110,48,False),(22,-20,28,12,(42,44,8),(-42,52,26),(86,6),(-38,34),-34,78,False),(24,10,40,18,(48,66,0),(-38,46,22),(44,6),(-40,32),22,58,True),(22,18,46,20,(52,78,0),(-42,56,26),(30,10),(-36,36),34,0,True),(14,12,34,14,(42,58,0),(-34,38,18),(24,18),(-28,36),18,0,True),(4,4,20,8,(30,36,0),(-26,18,10),(24,24),(-20,34),-12,0,True),(-4,0,10,4,(22,24,0),(-22,8,4),(24,28),(-16,34),-34,0,True)]
        return [_render_e_sword((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, 1.1 if 2 <= i <= 7 else 0.5, sm, cg) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw, sm, cg) in enumerate(keys[:n])]
    def die(n):
        keys = [(0,0,2,0,(16,18,0),(-16,10,4),(30,30),(-12,34),-42),(-8,4,-18,-14,(24,16,0),(-6,8,4),(48,22),(20,26),-58),(-16,14,-36,-28,(36,14,-4),(14,10,0),(62,14),(38,18),-66),(-20,34,-52,-44,(50,12,-8),(32,12,-4),(70,10),(52,12),-60),(-22,58,-68,-60,(66,12,-14),(52,14,-10),(74,8),(64,10),-44),(-22,78,-80,-72,(78,10,-20),(68,12,-16),(78,8),(74,8),-22),(-22,88,-86,-78,(86,6,-26),(82,8,-22),(84,6),(82,6),8),(-22,90,-88,-80,(88,4,-28),(86,6,-24),(86,4),(84,4),16)]
        return [_render_e_sword((CX + hx, GY - 115 + hy), tor, ht, nl, fl, na, fa, sw, i / n, 0.2, 0.0, True) for i, (hx, hy, tor, ht, nl, fl, na, fa, sw) in enumerate(keys[:n])]
    build_unit_hibit_set(unit="sword", out_subdir="enemy", actions=[("idle",8,10,"cycle",idle),("run",10,15,"cycle",run),("attack",10,18,"oneshot",attack),("block",6,12,"oneshot",block),("leap_attack",12,16,"oneshot",leap),("die",8,12,"oneshot",die)], ref_action="run", target_height=78, colors=16, canvas="192x160", canvas_anchor="84,142")


# ===========================================================================
# 3. ENEMY ARCHER — Ashwood Shadow Archer (spiked burgundy hood + bone warbow)
# ===========================================================================
def _render_e_archer(hip, tor, nl, fl, fa, na, bow_deg, pull, has_arrow, phase, wind=0.6, clamp=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 76, hip[1] - math.cos(tr) * 76)
    hd = (sh[0] + math.sin(tr) * 27, sh[1] - math.cos(tr) * 27)

    # Spiked dark-iron quiver
    bx = (sh[0] + hip[0]) * 0.5 - math.cos(tr) * 18; by = (sh[1] + hip[1]) * 0.5 - math.sin(tr) * 18
    draw_capsule(d, (bx - 14, by + 26), (bx + 4, by - 30), 9.0, 10.5, OBSIDIAN_D)
    draw_capsule(d, (bx - 12, by + 26), (bx + 6, by - 30), 4.5, 5.5, OBSIDIAN_M)
    for dx, dy in [(-6, -12), (1, -15), (8, -10)]:
        d.polygon([(bx + 4 + dx, by - 30 + dy), (bx + 4 + dx - 5, by - 30 + dy - 14), (bx + 4 + dx + 5, by - 30 + dy - 11)], fill=EMBER_M)

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 62, 58, GY, E_BODY_B, None, clamp_ground=clamp)
    fel = pt_from_angle(sh, 36, fa[0]); fha = pt_from_angle(fel, 34, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 7.6, 6.2, E_BODY_B); draw_capsule(d, fel, fha, 6.2, 5.8, E_BODY_B)

    draw_curved_torso(d, hip, sh, tor, E_BODY, E_RIM, r_base=9.6, r_chest_add=3.4)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, E_BODY)
    d.ellipse((hd[0] - 25.5, hd[1] - 25.5, hd[0] + 25.5, hd[1] + 25.5), fill=E_BODY)

    # Jagged crimson shadow scarf + spiked dark-burgundy war-hood + glowing amber eye
    draw_flowing_ribbon(d, (sh[0] - 8, sh[1] + 5), phase, length=48 + 44 * wind, width=9.2, wind=wind, drop=44, col_dark=CRIMSON_D, col_mid=CRIMSON_M, col_light=EMBER_M, ground_y=GY, phase_shift=0.5, swallowtail=True)
    d.polygon([(hd[0] - 34, hd[1] - 2), (hd[0] - 44, hd[1] - 18), (hd[0] - 14, hd[1] - 32), (hd[0] + 18, hd[1] - 28), (hd[0] + 30, hd[1] - 12), (hd[0] + 10, hd[1] - 10), (hd[0] - 12, hd[1] - 4)], fill=CRIMSON_D)
    d.polygon([(hd[0] - 20, hd[1] - 26), (hd[0] + 16, hd[1] - 26), (hd[0] + 26, hd[1] - 14), (hd[0] + 4, hd[1] - 16)], fill=CRIMSON_M)
    # Bone horn-crest spikes on hood brow
    d.polygon([(hd[0] - 8, hd[1] - 28), (hd[0] - 16, hd[1] - 42), (hd[0] + 2, hd[1] - 28)], fill=HORN_L)
    d.polygon([(hd[0] + 10, hd[1] - 5), (hd[0] + 21, hd[1] - 7), (hd[0] + 20, hd[1] - 1)], fill=EMBER_HI)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 62, 58, GY, E_BODY, E_RIM, clamp_ground=clamp)
    nel = pt_from_angle(sh, 36, na[0]); nha = pt_from_angle(nel, 34, na[0] + na[1])

    # Dark Horned-Bone Warbow + Ember-tipped Arrow
    rad = math.radians(bow_deg); ca, sa = math.cos(rad), math.sin(rad); nx, ny = -sa, ca
    def bp(lx, ly): return (fha[0] + lx * ca + ly * nx, fha[1] + lx * sa + ly * ny)
    bend = 10 * pull
    tt, bt, tm, bm, gr = bp(-12 - bend, -60), bp(-12 - bend, 60), bp(14 - bend * 0.3, -30), bp(14 - bend * 0.3, 30), bp(8, 0)
    nock = nha if pull > 0.05 else bp(-12 - bend, 0)
    draw_capsule(d, tt, nock, 2.4, 2.4, HORN_L); draw_capsule(d, nock, bt, 2.4, 2.4, HORN_L)
    for p0, p1, r0, r1 in [(tt, tm, 4.4, 6.4), (tm, gr, 6.4, 7.0), (gr, bm, 7.0, 6.4), (bm, bt, 6.4, 4.4)]:
        draw_capsule(d, p0, p1, r0, r1, OBSIDIAN_D)
        draw_capsule(d, (p0[0] + 2, p0[1]), (p1[0] + 2, p1[1]), r0 * 0.55, r1 * 0.55, HORN_D)
    if has_arrow:
        tip = bp(44 + (1 - pull) * 26, 0)
        draw_capsule(d, nock, tip, 3.0, 2.8, OBSIDIAN_L)
        d.polygon([(tip[0] + ca * 15, tip[1] + sa * 15), (tip[0] - ca * 2 + nx * 7, tip[1] - sa * 2 + ny * 7), (tip[0] - ca * 2 - nx * 7, tip[1] - sa * 2 - ny * 7)], fill=EMBER_HI)
        d.polygon([(nock[0] + ca * 14, nock[1] + sa * 14), (nock[0] + nx * 7, nock[1] + ny * 7), (nock[0] - nx * 7, nock[1] - ny * 7)], fill=EMBER_M)
    draw_capsule(d, sh, nel, 7.8, 6.6, E_BODY); draw_capsule(d, nel, nha, 6.6, 6.2, E_BODY)
    return img


def build_enemy_archer():
    def idle(n):
        return [_render_e_archer((CX - 4, GY - 114 + math.sin(2 * math.pi * i / n) * 2.2), 7 + math.sin(2 * math.pi * i / n), (18, 18, 0), (-20, 8, 4), (46, 12), (-8, 44), 12, 0.0, True, i / n, 0.35) for i in range(n)]
    def run(n):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n; c = math.cos(tau)
            out.append(_render_e_archer((CX - 4 + 3 * math.sin(2 * tau), GY - 114 - 10 * math.cos(2 * tau)), 17 + 2 * math.cos(2 * tau), scissor_leg_angles(tau, 35, 54), scissor_leg_angles(tau + math.pi, 35, 54), (34 + 16 * c, 24), (-16 - 24 * c, 54), 18 - 10 * c, 0.0, False, i / n, 1.0))
        return out
    def attack(n):
        keys = [(-4,8,(54,10),(12,44),8,0.0,True),(-6,5,(82,4),(48,26),-4,0.15,True),(-8,3,(88,2),(22,68),-6,0.45,True),(-9,1,(90,0),(2,96),-6,0.78,True),(-10,0,(90,0),(-12,114),-6,1.0,True),(-10,0,(90,0),(-14,116),-6,1.0,True),(-6,4,(94,0),(-34,92),-8,0.0,False),(-5,6,(88,4),(-28,72),-4,0.0,False),(-4,7,(68,8),(-16,56),4,0.0,False),(-4,8,(50,12),(-10,46),10,0.0,True)]
        return [_render_e_archer((CX + hx, GY - 114), tor, (22, 22, 0), (-24, 10, 4), fa, na, bd, pl, ha, i / n, 0.5) for i, (hx, tor, fa, na, bd, pl, ha) in enumerate(keys[:n])]
    def die(n):
        keys = [(0,0,4,(16,18,0),(-16,10,4),(44,14),(-10,40),12),(-2,6,-16,(22,18,0),(-8,12,4),(60,10),(16,28),-10),(-4,18,-34,(32,20,-4),(10,14,0),(72,8),(36,18),-28),(-6,36,-50,(44,22,-8),(26,16,-4),(78,6),(50,14),-44),(-8,56,-66,(58,20,-12),(44,18,-8),(82,6),(62,10),-58),(-10,74,-78,(70,16,-16),(60,16,-12),(84,6),(72,8),-70),(-10,84,-85,(80,12,-20),(74,12,-16),(86,4),(80,6),-78),(-10,86,-87,(84,10,-20),(78,10,-16),(88,4),(84,4),-82)]
        return [_render_e_archer((CX + hx, GY - 114 + hy), tor, nl, fl, fa, na, bd, 0.0, False, i / n, 0.15, True) for i, (hx, hy, tor, nl, fl, fa, na, bd) in enumerate(keys[:n])]
    arrow = Image.new("RGBA", (32, 12), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arrow)
    ad.rectangle((4, 5, 24, 6), fill=OBSIDIAN_L)
    ad.polygon([(30, 5), (22, 2), (22, 9)], fill=EMBER_HI)
    ad.polygon([(8, 5), (2, 2), (4, 5), (2, 9)], fill=CRIMSON_M)
    build_unit_hibit_set(unit="archer", out_subdir="enemy", actions=[("idle",8,10,"cycle",idle),("run",10,15,"cycle",run),("attack",10,16,"oneshot",attack),("die",8,12,"oneshot",die)], ref_action="run", target_height=76, colors=15, canvas="192x160", canvas_anchor="84,142", extra_items={"arrow": arrow})


# ===========================================================================
# 4. ENEMY SPARTA — Chaos Dread-Hoplite (horned dread-helm, spiked fang-shield)
# ===========================================================================
def _render_e_sparta(hip, tor, ht, nl, fl, wa, sa, weapon, wd, phase, wind=0.55, shield_offset=(14.0, -4.0), shield_tilt=0.0, shield_rx=21.0, shield_fallen=0.0, weapon_over=True, grip_shift=0.0, thrust_smear=0.0, slash_smear=0.0, clamp=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 80, hip[1] - math.cos(tr) * 80)
    hd = (sh[0] + math.sin(tr) * 29, sh[1] - math.cos(tr) * 29)

    # Tattered dark-obsidian & ember-crested war cape
    draw_heroic_cape(d, sh, hip, phase, wind=wind, col_dark=OBSIDIAN_D, col_mid=CRIMSON_D, col_light=EMBER_M, ground_y=GY, length_base=74, length_wind=74)
    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 64, 60, GY, E_BODY_B, None, r_thigh=11.8, r_shin=9.2, r_foot=7.4, foot_len=22, clamp_ground=clamp, greave=(OBSIDIAN_D, BRONZE_D))

    wel = pt_from_angle(sh, 39, wa[0]); wha = pt_from_angle(wel, 37, wa[0] + wa[1])

    def draw_barbed_spear():
        rad = math.radians(wd); ca, sa_r = math.cos(rad), math.sin(rad); nx, ny = -sa_r, ca
        def lp(lx, ly): return (wha[0] + (lx + grip_shift) * ca + ly * nx, min(GY - 2, wha[1] + (lx + grip_shift) * sa_r + ly * ny))
        if thrust_smear > 0.1:
            d.polygon([lp(148 + 38 * thrust_smear, 0), lp(84, -12 * thrust_smear), lp(96, 0), lp(84, 12 * thrust_smear)], fill=EMBER_HI)
        d.polygon([lp(-106, -4.4), lp(116, -4.4), lp(116, 4.4), lp(-106, 4.4)], fill=OBSIDIAN_D)
        d.polygon([lp(-106, -4.4), lp(116, -4.4), lp(116, -1.0), lp(-106, -1.0)], fill=OBSIDIAN_L)
        d.polygon([lp(92, -6.5), lp(108, -6.5), lp(108, 6.5), lp(92, 6.5)], fill=BRONZE_M)
        # Barbed demonic pike head
        d.polygon([lp(104, -14), lp(162, 0), lp(104, 14), lp(114, 0)], fill=OBSIDIAN_L)
        d.polygon([lp(104, -14), lp(162, 0), lp(114, 0)], fill=EMBER_HI)
        d.polygon([lp(-122, 0), lp(-104, -6.5), lp(-104, 6.5)], fill=BRONZE_L)

    def draw_falchion():
        rad = math.radians(wd); ca, sa_r = math.cos(rad), math.sin(rad); nx, ny = -sa_r, ca
        def lp(lx, ly): return (wha[0] + lx * ca + ly * nx, min(GY - 2, wha[1] + lx * sa_r + ly * ny))
        if abs(slash_smear) > 1.0:
            oa, ia = [], []
            for k in range(8):
                a = math.radians(wd - slash_smear * (k / 7.0))
                oa.append((wha[0] + math.cos(a) * 124, min(GY - 2, wha[1] + math.sin(a) * 124)))
                ia.append((wha[0] + math.cos(a) * 62, min(GY - 2, wha[1] + math.sin(a) * 62)))
            d.polygon(oa + list(reversed(ia)), fill=EMBER_M)
            d.polygon(oa[:4] + list(reversed(ia[:4])), fill=EMBER_HI)
        d.polygon([lp(8, 0), lp(116, -4), lp(94, 13), lp(44, 10), lp(8, 10)], fill=OBSIDIAN_M)
        d.polygon([lp(8, -9), lp(116, -4), lp(8, 0)], fill=HORN_L)
        d.polygon([lp(-24, -5), lp(6, -5), lp(6, 5), lp(-24, 5)], fill=CRIMSON_D)
        d.polygon([lp(0, -18), lp(10, -14), lp(10, 14), lp(0, 18)], fill=BRONZE_M)

    if not weapon_over:
        if weapon == "spear": draw_barbed_spear()
        elif weapon == "sword": draw_falchion()
    draw_capsule(d, sh, wel, 9.2, 7.8, E_BODY_B); draw_capsule(d, wel, wha, 7.8, 7.0, E_BODY_B)

    draw_curved_torso(d, hip, sh, tor, E_BODY, E_RIM, r_base=11.8, r_chest_add=4.6)
    draw_capsule(d, (hip[0] - math.cos(tr) * 11, hip[1] - math.sin(tr) * 11 - 4), (hip[0] + math.cos(tr) * 12, hip[1] + math.sin(tr) * 12 - 2), 6.0, 5.8, BRONZE_M)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 9.0, 8.0, E_BODY)
    d.ellipse((hd[0] - 27.5, hd[1] - 27.5, hd[0] + 27.5, hd[1] + 27.5), fill=E_BODY)

    # Horned Obsidian Dread-Helm + jagged ember-gold crest + blazing ember eyes!
    d.polygon([_lp(hd, ht, -42, 6), _lp(hd, ht, -44, -18), _lp(hd, ht, -32, -44), _lp(hd, ht, -8, -62), _lp(hd, ht, 18, -58), _lp(hd, ht, 34, -38), _lp(hd, ht, 22, -24), _lp(hd, ht, -14, -30), _lp(hd, ht, -28, 10)], fill=OBSIDIAN_D)
    d.polygon([_lp(hd, ht, -26, -38), _lp(hd, ht, -10, -58), _lp(hd, ht, 16, -54), _lp(hd, ht, 30, -38), _lp(hd, ht, 14, -40), _lp(hd, ht, -12, -40)], fill=EMBER_M)
    d.polygon([_lp(hd, ht, -29, 8), _lp(hd, ht, -28, -16), _lp(hd, ht, -12, -30), _lp(hd, ht, 14, -29), _lp(hd, ht, 30, -14), _lp(hd, ht, 28, 16), _lp(hd, ht, 16, 26), _lp(hd, ht, -22, 16)], fill=OBSIDIAN_M)
    d.polygon([_lp(hd, ht, -12, -26), _lp(hd, ht, 14, -25), _lp(hd, ht, 25, -13), _lp(hd, ht, -8, -14)], fill=OBSIDIAN_L)
    # Huge curved ivory-steel dread-horns projecting from temples!
    d.polygon([_lp(hd, ht, -18, -16), _lp(hd, ht, -42, -36), _lp(hd, ht, -32, -56), _lp(hd, ht, -26, -36), _lp(hd, ht, -8, -20)], fill=HORN_L)
    d.polygon([_lp(hd, ht, 12, -18), _lp(hd, ht, 36, -38), _lp(hd, ht, 26, -56), _lp(hd, ht, 20, -34), _lp(hd, ht, 4, -20)], fill=HORN_L)
    d.polygon([_lp(hd, ht, 2, -10), _lp(hd, ht, 27, -10), _lp(hd, ht, 25, 14), _lp(hd, ht, 6, 8)], fill=E_BODY_B)
    d.polygon([_lp(hd, ht, 10, -5), _lp(hd, ht, 22, -7), _lp(hd, ht, 21, -1), _lp(hd, ht, 12, 0)], fill=EMBER_HI)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 64, 60, GY, E_BODY, E_RIM, r_thigh=12.0, r_shin=9.4, r_foot=7.6, foot_len=22, clamp_ground=clamp, greave=(BRONZE_D, BRONZE_L))

    sel = pt_from_angle(sh, 39, sa[0]); sha = pt_from_angle(sel, 37, sa[0] + sa[1])
    draw_capsule(d, sh, sel, 9.4, 8.0, E_BODY); draw_capsule(d, sel, sha, 8.0, 7.2, E_BODY)
    # Spiked obsidian pauldron
    d.polygon([_lp(sh, tor * 0.4, -20, -4), _lp(sh, tor * 0.4, -6, -24), _lp(sh, tor * 0.4, 18, -8), _lp(sh, tor * 0.4, 12, 11), _lp(sh, tor * 0.4, -12, 9)], fill=OBSIDIAN_M)
    d.polygon([_lp(sh, tor * 0.4, -12, -10), _lp(sh, tor * 0.4, -6, -24), _lp(sh, tor * 0.4, 4, -12)], fill=HORN_L)

    # Spiked Octagonal Chaos War-Shield (completely different silhouette from Player's round Aspis!)
    scx, scy = sha[0] + shield_offset[0], min(GY - max(14.0, 58.0 * (1 - 0.72 * shield_fallen)) - 2, sha[1] + shield_offset[1])
    erx, ery = shield_rx + 26 * shield_fallen, max(14.0, 58.0 * (1 - 0.72 * shield_fallen))
    srad = math.radians(shield_tilt * (1 - shield_fallen)); sca, ssa = math.cos(srad), math.sin(srad)
    def slp(lx, ly): return (scx + lx * sca - ly * ssa, min(GY - 2, scy + lx * ssa + ly * sca))
    # Pointed octagonal kite/hex war-shield with top & bottom iron spikes!
    oct_out = [slp(0, -ery - 8), slp(erx, -ery * 0.52), slp(erx, ery * 0.52), slp(0, ery + 8), slp(-erx, ery * 0.52), slp(-erx, -ery * 0.52)]
    oct_in = [slp(0, -ery * 0.82), slp(erx * 0.76, -ery * 0.42), slp(erx * 0.76, ery * 0.42), slp(0, ery * 0.82), slp(-erx * 0.76, ery * 0.42), slp(-erx * 0.76, -ery * 0.42)]
    d.polygon(oct_out, fill=BRONZE_M)
    d.polygon(oct_in, fill=OBSIDIAN_D)
    if shield_fallen < 0.65:
        # Jagged inverted Crimson Fang / V Chaos emblem!
        d.polygon([slp(-erx * 0.5, -ery * 0.38), slp(0, ery * 0.46), slp(erx * 0.5, -ery * 0.38), slp(erx * 0.22, -ery * 0.38), slp(0, ery * 0.10), slp(-erx * 0.22, -ery * 0.38)], fill=EMBER_M)

    if weapon_over:
        if weapon == "spear": draw_barbed_spear()
        elif weapon == "sword": draw_falchion()
        draw_capsule(d, wel, wha, 7.8, 7.2, E_BODY)
    return img


def build_enemy_sparta():
    def idle(n):
        return [_render_e_sparta((CX - 4, GY - 117 + math.sin(2 * math.pi * i / n) * 2), 6 + math.sin(2 * math.pi * i / n), 2, (22, 18, 0), (-22, 8, 4), (58, 62), (26, 46), "spear", -74, i / n, 0.35, (12, -4), -4, 22, 0.0, False, -16) for i in range(n)]
    def run(n):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n; c = math.cos(tau)
            out.append(_render_e_sparta((CX - 4 + 3 * math.sin(2 * tau), GY - 116 - 10.5 * math.cos(2 * tau)), 18 + 2.5 * math.cos(2 * tau), 7, scissor_leg_angles(tau, 35, 54), scissor_leg_angles(tau + math.pi, 35, 54), (-18 - 10 * c, 128 + 8 * c), (32 + 10 * c, 44 - 6 * c), "spear", 4 + 4 * c, i / n, 1.05, (15, -4), 8, 21, 0.0, True, 10))
        return out
    def block(n):
        keys = [(-4,0,8,(24,22,0),(-22,8,4),(54,66),(28,46),-66,14,22,-2),(-8,8,12,(34,42,0),(-30,18,8),(18,110),(48,36),-14,20,25,4),(-12,14,15,(40,56,0),(-34,24,12),(4,126),(56,28),-4,24,27,6),(-13,15,16,(42,58,0),(-36,26,12),(2,128),(58,26),-2,25,27,7),(-12,15,16,(42,58,0),(-35,25,12),(4,126),(57,28),-3,24,27,6),(-10,12,14,(38,50,0),(-32,22,10),(14,118),(50,34),-12,21,25,4),(-6,5,10,(30,34,0),(-26,14,6),(36,92),(38,42),-40,16,23,0),(-4,0,8,(24,22,0),(-22,8,4),(54,66),(28,46),-66,14,22,-2)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.4, nl, fl, wa, sa, "spear", wd, i / n, 0.45, (sx, -6), st, srx, 0.0, True, 8) for i, (hx, hy, tor, nl, fl, wa, sa, wd, sx, srx, st) in enumerate(keys[:n])]
    def jab(n):
        keys = [(-4,0,8,(24,22,0),(-24,10,4),(8,122),(38,40),-4,4,0.0,4),(-12,3,4,(22,26,0),(-30,14,8),(-34,138),(46,36),-6,-24,0.0,6),(12,4,22,(40,40,0),(-36,12,12),(98,8),(34,46),2,34,1.0,10),(16,4,24,(42,42,0),(-38,14,14),(104,4),(30,48),3,38,0.6,10),(6,2,16,(32,32,0),(-30,12,8),(52,68),(36,44),0,14,0.0,6),(-4,0,8,(24,22,0),(-24,10,4),(8,122),(38,40),-4,4,0.0,4)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.4, nl, fl, wa, sa, "spear", wd, i / n, 0.85 if 2 <= i <= 3 else 0.5, (16, -4), st, 22, 0.0, True, gs, sm) for i, (hx, hy, tor, nl, fl, wa, sa, wd, gs, sm, st) in enumerate(keys[:n])]
    def throw(n):
        keys = [(-4,0,6,(24,22,0),(-24,10,4),(6,124),(36,42),True,-10,4,2),(-14,3,-10,(20,20,0),(-32,16,8),(-42,168),(52,26),True,-24,-14,-10),(-16,4,-14,(18,20,0),(-34,18,10),(-50,178),(58,20),True,-20,-20,-14),(6,2,14,(36,34,0),(-32,12,12),(128,18),(24,48),True,-4,24,6),(18,5,28,(44,44,0),(-38,16,16),(92,6),(6,56),False,0,0,14),(16,5,26,(42,42,0),(-36,14,14),(78,12),(14,52),False,0,0,12),(6,2,16,(32,30,0),(-28,12,8),(42,34),(26,46),False,0,0,6),(-2,0,8,(24,22,0),(-24,10,4),(20,40),(32,44),False,0,0,2)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.45, nl, fl, wa, sa, "spear" if hs else "none", wd, i / n, 1.05 if 3 <= i <= 5 else 0.55, (14, -4), st, 21, 0.0, True, gs) for i, (hx, hy, tor, nl, fl, wa, sa, hs, wd, gs, st) in enumerate(keys[:n])]
    def draw_sword(n):
        keys = [(-4,0,8,(18,36),(32,42),"none",0),(-6,1,10,(-12,62),(34,40),"none",0),(-6,2,12,(-18,72),(36,38),"sword",52),(-4,1,10,(10,62),(34,40),"sword",18),(0,0,8,(44,42),(30,44),"sword",-38),(2,0,10,(62,28),(28,46),"sword",-58),(0,0,10,(42,32),(30,44),"sword",-36),(-4,0,8,(28,34),(32,42),"sword",-26)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.4, (22, 20, 0), (-22, 8, 4), wa, sa, wp, wd, i / n, 0.45, (13, -4), 2, 21, 0.0, True) for i, (hx, hy, tor, wa, sa, wp, wd) in enumerate(keys[:n])]
    def draw_spear(n):
        keys = [(-4,0,8,(28,34),(32,42),"sword",-26),(-6,1,10,(-10,64),(34,40),"sword",38),(-6,1,8,(-18,56),(34,40),"none",0),(-4,0,6,(12,86),(32,42),"spear",-112),(-2,0,6,(34,82),(30,44),"spear",-94),(0,0,6,(52,70),(28,46),"spear",-80),(-2,0,6,(56,66),(27,46),"spear",-76),(-4,0,6,(58,62),(26,46),"spear",-74)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.4, (22, 20, 0), (-22, 8, 4), wa, sa, wp, wd, i / n, 0.45, (13, -4), -2, 21, 0.0, wp != "spear", -14) for i, (hx, hy, tor, wa, sa, wp, wd) in enumerate(keys[:n])]
    def slash_down(n):
        keys = [(-4,0,8,(24,22,0),(-24,10,4),(28,34),(32,42),-26,0,2),(-10,3,-2,(20,22,0),(-30,14,8),(134,34),(20,46),-128,0,-8),(-6,1,10,(30,28,0),(-26,12,6),(116,12),(16,48),-68,48,0),(14,5,26,(44,44,0),(-38,14,14),(66,4),(10,52),12,74,10),(18,6,28,(46,46,0),(-40,16,16),(38,8),(12,50),36,32,12),(10,3,20,(36,36,0),(-32,12,10),(30,18),(22,46),18,0,8),(2,1,12,(28,26,0),(-26,10,6),(28,28),(28,44),-12,0,4),(-4,0,8,(24,22,0),(-24,10,4),(28,34),(32,42),-26,0,2)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.45, nl, fl, wa, sa, "sword", wd, i / n, 0.95 if 2 <= i <= 4 else 0.5, (12, -4), st, 20, 0.0, True, 0.0, 0.0, sm) for i, (hx, hy, tor, nl, fl, wa, sa, wd, sm, st) in enumerate(keys[:n])]
    def slash_jab(n):
        keys = [(-4,0,8,(24,22,0),(-24,10,4),(26,36),(32,42),-24,14,2),(-10,3,6,(26,28,0),(-30,14,8),(-10,72),(50,34),-8,24,10),(14,4,22,(42,40,0),(-36,14,12),(90,4),(44,38),2,22,12),(16,4,24,(44,42,0),(-38,16,14),(94,2),(38,40),6,18,10),(4,1,14,(32,28,0),(-28,12,8),(48,24),(34,42),-14,15,4),(-4,0,8,(24,22,0),(-24,10,4),(26,36),(32,42),-24,14,2)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.4, nl, fl, wa, sa, "sword", wd, i / n, 0.85 if 1 <= i <= 3 else 0.45, (sx, -4), st, 23, 0.0, True) for i, (hx, hy, tor, nl, fl, wa, sa, wd, sx, st) in enumerate(keys[:n])]
    def die(n):
        keys = [(0,0,4,(18,18,0),(-18,10,4),(24,44),(30,38),-16),(-2,6,-16,(24,18,0),(-8,12,4),(44,26),(36,32),-32),(-4,18,-34,(34,20,-4),(10,14,0),(58,16),(48,22),-44),(-4,36,-50,(44,22,-8),(26,16,-4),(66,10),(58,14),-32),(-2,56,-66,(58,20,-12),(44,18,-8),(72,8),(68,10),-14),(0,74,-78,(70,16,-16),(60,16,-12),(78,8),(74,8),2),(2,84,-85,(80,12,-20),(74,12,-16),(82,6),(80,6),10),(2,86,-87,(84,10,-20),(78,10,-16),(84,4),(82,4),14)]
        return [_render_e_sparta((CX + hx, GY - 117 + hy), tor, tor * 0.82, nl, fl, wa, sa, "sword", wd, i / n, 0.18, (12, -2), 0, 21, max(0.0, (i - 2) / 5.0), True, clamp=True) for i, (hx, hy, tor, nl, fl, wa, sa, wd) in enumerate(keys[:n])]

    spear = Image.new("RGBA", (68, 16), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spear)
    sd.rectangle((7, 7, 50, 9), fill=OBSIDIAN_D)
    sd.rectangle((42, 6, 48, 10), fill=BRONZE_M)
    sd.polygon([(66, 8), (46, 2), (51, 8), (46, 14)], fill=EMBER_HI)
    sd.polygon([(2, 8), (8, 5), (8, 11)], fill=BRONZE_L)
    build_unit_hibit_set(unit="sparta", out_subdir="enemy", actions=[("idle",6,10,"cycle",idle),("run",8,14,"cycle",run),("block",8,12,"oneshot",block),("jab",6,16,"oneshot",jab),("throw",8,16,"oneshot",throw),("draw_sword",8,14,"oneshot",draw_sword),("slash_down",8,18,"oneshot",slash_down),("slash_jab",6,16,"oneshot",slash_jab),("draw_spear",8,14,"oneshot",draw_spear),("die",8,12,"oneshot",die)], ref_action="run", target_height=84, colors=16, canvas="192x160", canvas_anchor="84,142", extra_items={"spear": spear})


# ===========================================================================
# 5. ENEMY MAGE — Crimson Warlock (horned dark hat + shadow-fire orb staff)
# ===========================================================================
def _render_e_mage(hip, tor, ht, nl, fl, na, fa, sd, og, phase, float_amt=0.0, clamp=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 76, hip[1] - math.cos(tr) * 76)
    hd = (sh[0] + math.sin(tr) * 26, sh[1] - math.cos(tr) * 26)
    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 58, 56, GY, E_BODY_B, None, clamp_ground=clamp)
    draw_pleated_robe(d, hip, sh, phase, float_amt=float_amt, col_dark=OBSIDIAN_D, col_mid=CRIMSON_D, col_light=CRIMSON_M, col_trim=BRONZE_L, ground_y=GY)
    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 58, 56, GY, E_BODY, None, clamp_ground=clamp)
    fel = pt_from_angle(sh, 35, fa[0]); fha = pt_from_angle(fel, 33, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 8.2, 7.6, OBSIDIAN_D); draw_capsule(d, fel, fha, 7.6, 6.4, E_BODY_B)

    draw_curved_torso(d, hip, sh, tor, E_BODY, CRIMSON_M, r_base=10.0, r_chest_add=3.2)
    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 9, hd[1] + math.cos(tr) * 9), 7.8, 7.0, E_BODY)
    d.ellipse((hd[0] - 25.5, hd[1] - 25.5, hd[0] + 25.5, hd[1] + 25.5), fill=E_BODY)
    d.ellipse((hd[0] + 6, hd[1] - 4, hd[0] + 15, hd[1] + 3), fill=EMBER_HI)

    # Horned Warlock Hat (curved dark crown + jagged bone horns + crimson band)
    d.polygon([_lp(hd, ht, -46, -10), _lp(hd, ht, 44, -14), _lp(hd, ht, 34, -4), _lp(hd, ht, -36, -2)], fill=OBSIDIAN_D)
    d.polygon([_lp(hd, ht, -24, -12), _lp(hd, ht, 22, -14), _lp(hd, ht, 6, -62), _lp(hd, ht, -26, -84), _lp(hd, ht, -14, -42)], fill=CRIMSON_D)
    d.polygon([_lp(hd, ht, -8, -14), _lp(hd, ht, 22, -14), _lp(hd, ht, 6, -62), _lp(hd, ht, -14, -74)], fill=CRIMSON_M)
    d.polygon([_lp(hd, ht, -24, -12), _lp(hd, ht, 22, -14), _lp(hd, ht, 20, -22), _lp(hd, ht, -22, -20)], fill=BRONZE_L)
    # Warlock horns erupting from brim
    d.polygon([_lp(hd, ht, -20, -16), _lp(hd, ht, -38, -42), _lp(hd, ht, -10, -22)], fill=HORN_L)
    d.polygon([_lp(hd, ht, 16, -16), _lp(hd, ht, 34, -40), _lp(hd, ht, 8, -22)], fill=HORN_L)

    nel = pt_from_angle(sh, 35, na[0]); nha = pt_from_angle(nel, 33, na[0] + na[1])
    # Horned bone-iron staff + crackling shadow-crimson orb
    rad = math.radians(sd); ca, sa_r = math.cos(rad), math.sin(rad); nx, ny = -sa_r, ca
    def sp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa_r + ly * ny)
    d.polygon([sp(-82, -5), sp(88, -5), sp(88, 5), sp(-82, 5)], fill=OBSIDIAN_D)
    d.polygon([sp(76, -18), sp(108, -24), sp(98, -6), sp(98, 6), sp(108, 24), sp(76, 18)], fill=HORN_L)
    orb = sp(102, 0); ro = 15 + 14 * og
    d.ellipse((orb[0] - ro, orb[1] - ro, orb[0] + ro, orb[1] + ro), fill=SHADOW_P)
    d.ellipse((orb[0] - ro * 0.7, orb[1] - ro * 0.7, orb[0] + ro * 0.7, orb[1] + ro * 0.7), fill=SHADOW_L)
    d.ellipse((orb[0] - ro * 0.4, orb[1] - ro * 0.4, orb[0] + ro * 0.4, orb[1] + ro * 0.4), fill=EMBER_HI)
    draw_capsule(d, sh, nel, 8.6, 8.0, CRIMSON_D); draw_capsule(d, nel, nha, 7.6, 6.4, E_BODY)
    return img


def build_enemy_mage():
    def idle(n): return [_render_e_mage((CX - 4, GY - 110 + math.sin(2 * math.pi * i / n) * 2.5), 5 + math.sin(2 * math.pi * i / n), 3, (12, 12, 0), (-14, 8, 4), (26, 26), (-12, 32), -84, 0.25 + 0.15 * math.sin(2 * math.pi * i / n), i / n) for i in range(n)]
    def walk(n):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n; c = math.cos(tau)
            out.append(_render_e_mage((CX - 4, GY - 110 - 6 * math.cos(2 * tau)), 10 + 1.5 * math.cos(2 * tau), 4, scissor_leg_angles(tau, 24, 34), scissor_leg_angles(tau + math.pi, 24, 34), (24 - 8 * c, 28), (-14 + 14 * c, 32), -76 + 6 * c, 0.3, i / n))
        return out
    def fly(n):
        return [_render_e_mage((CX - 4, GY - 134 + math.sin(2 * math.pi * i / n) * 9), 18 + 2 * math.sin(2 * math.pi * i / n), 8, (-16, 46, 26), (-26, 54, 30), (42, 22), (8, 38), -62, 0.55 + 0.2 * math.sin(2 * math.pi * i / n), i / n, 1.0, False) for i in range(n)]
    def cast_s(n):
        keys = [(-4,0,6,(26,26),(-12,32),-84,0.3),(-8,0,0,(10,56),(18,48),-96,0.55),(-10,-2,-4,(2,68),(32,54),-102,0.85),(-2,0,12,(68,12),(56,22),-24,1.0),(6,2,18,(86,4),(70,12),-4,1.0),(4,2,14,(78,8),(54,18),-14,0.7),(0,0,10,(52,18),(20,26),-48,0.45),(-4,0,6,(26,26),(-12,32),-84,0.3)]
        return [_render_e_mage((CX + hx, GY - 110 + hy), tor, tor * 0.5, (16, 16, 0), (-18, 10, 4), na, fa, sd, og, i / n, 0.35 if 2 <= i <= 5 else 0.0) for i, (hx, hy, tor, na, fa, sd, og) in enumerate(keys[:n])]
    def cast_a(n):
        keys = [(0,0,6,(26,26),(-12,32),-84,0.35),(0,-8,0,(74,34),(62,38),-90,0.65),(0,-18,-4,(124,24),(112,28),-90,0.9),(0,-26,-6,(152,14),(144,18),-90,1.15),(0,-28,-6,(156,12),(148,16),-90,1.35),(0,-24,-4,(148,14),(140,18),-90,1.25),(0,-10,10,(96,10),(84,16),-56,0.95),(0,0,14,(62,18),(38,24),-68,0.65),(0,0,10,(42,22),(8,28),-78,0.45),(0,0,6,(26,26),(-12,32),-84,0.3)]
        return [_render_e_mage((CX - 4, GY - 110 + hy), tor, tor * 0.6, (10, 18, 6 if hy < -10 else 0), (-14, 16, 10 if hy < -10 else 4), na, fa, sd, og, i / n, 1.0 if hy < -10 else 0.1, hy >= -8) for i, (_, hy, tor, na, fa, sd, og) in enumerate(keys[:n])]
    def die(n):
        keys = [(0,0,4,(14,16,0),(-14,10,4),(26,26),(-12,32),-84),(-2,6,-16,(22,18,0),(-8,12,4),(44,18),(16,26),-66),(-4,18,-34,(32,20,-4),(10,14,0),(58,14),(36,18),-50),(-4,36,-50,(44,22,-8),(26,16,-4),(68,10),(50,12),-34),(-2,56,-66,(58,20,-12),(44,18,-8),(74,8),(62,10),-18),(0,72,-78,(70,16,-16),(60,16,-12),(78,8),(72,8),-4),(2,80,-85,(80,12,-20),(74,12,-16),(82,6),(80,6),4),(2,82,-87,(84,10,-20),(78,10,-16),(84,4),(82,4),8)]
        return [_render_e_mage((CX + hx, GY - 110 + hy), tor, tor * 0.85, nl, fl, na, fa, sd, max(0.0, 0.3 - i * 0.05), i / n, 0.0, True) for i, (hx, hy, tor, nl, fl, na, fa, sd) in enumerate(keys[:n])]
    build_unit_hibit_set(unit="mage", out_subdir="enemy", actions=[("idle",6,10,"cycle",idle),("walk",8,12,"cycle",walk),("fly",8,14,"cycle",fly),("cast_single",8,16,"oneshot",cast_s),("cast_aoe",10,16,"oneshot",cast_a),("die",8,12,"oneshot",die)], ref_action="walk", target_height=82, colors=15, canvas="192x160", canvas_anchor="84,142")


# ===========================================================================
# 6. ENEMY GIANT — Chaos Ironclad Juggernaut (spiked crown + spiked iron club)
# ===========================================================================
def _render_e_giant(hip, tor, nl, fl, na, fa, club_deg, smear=0.0, stomp_wave=0.0, clamp=True):
    GW, GH, GGY = 896, 800, 660.0
    img = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tr = math.radians(tor)
    sh = (hip[0] + math.sin(tr) * 128, hip[1] - math.cos(tr) * 128)
    hd = (sh[0] + math.sin(tr) * 44, sh[1] - math.cos(tr) * 44)
    if stomp_wave > 0.05:
        rw = 140 * stomp_wave
        d.ellipse((hip[0] - rw, GGY - 20, hip[0] + rw + 60, GGY + 12), fill=EMBER_M)

    draw_stick_leg(d, hip, fl[0], fl[1], fl[2], 104, 96, GGY, E_BODY_B, None, r_thigh=18, r_shin=15, r_foot=12, foot_len=34, clamp_ground=clamp)
    fel = pt_from_angle(sh, 64, fa[0]); fha = pt_from_angle(fel, 60, fa[0] + fa[1])
    draw_capsule(d, sh, fel, 15, 13, E_BODY_B); draw_capsule(d, fel, fha, 13, 12, E_BODY_B)

    draw_curved_torso(d, hip, sh, tor, E_BODY, E_RIM, r_base=20, r_chest_add=10)
    # Crimson spiked war-loincloth
    d.polygon([(hip[0] - 24, hip[1] - 10), (hip[0] + 24, hip[1] - 8), (hip[0] + 18, hip[1] + 40), (hip[0] - 20, hip[1] + 38)], fill=CRIMSON_D)
    d.polygon([(hip[0] - 18, hip[1] - 8), (hip[0] + 18, hip[1] - 6), (hip[0] + 10, hip[1] + 24), (hip[0] - 12, hip[1] + 22)], fill=BRONZE_M)

    draw_capsule(d, sh, (hd[0] - math.sin(tr) * 16, hd[1] + math.cos(tr) * 16), 16, 14, E_BODY)
    d.ellipse((hd[0] - 40, hd[1] - 40, hd[0] + 40, hd[1] + 40), fill=E_BODY)
    # Glowing ember titan eyes + Spiked Iron War-Crown!
    d.polygon([(hd[0] + 12, hd[1] - 10), (hd[0] + 30, hd[1] - 14), (hd[0] + 28, hd[1] - 2), (hd[0] + 14, hd[1] - 1)], fill=EMBER_HI)
    d.polygon([(hd[0] - 36, hd[1] - 24), (hd[0] - 26, hd[1] - 62), (hd[0] - 10, hd[1] - 34), (hd[0] + 2, hd[1] - 70), (hd[0] + 14, hd[1] - 34), (hd[0] + 30, hd[1] - 60), (hd[0] + 36, hd[1] - 22)], fill=OBSIDIAN_L)
    d.polygon([(hd[0] - 36, hd[1] - 24), (hd[0] + 36, hd[1] - 22), (hd[0] + 34, hd[1] - 10), (hd[0] - 34, hd[1] - 12)], fill=CRIMSON_M)

    draw_stick_leg(d, hip, nl[0], nl[1], nl[2], 104, 96, GGY, E_BODY, E_RIM, r_thigh=18.5, r_shin=15.5, r_foot=12.5, foot_len=34, clamp_ground=clamp)

    nel = pt_from_angle(sh, 64, na[0]); nha = pt_from_angle(nel, 60, na[0] + na[1])
    # Spiked Iron-Banded Chaos War-Club!
    rad = math.radians(club_deg); ca, sa_r = math.cos(rad), math.sin(rad); nx, ny = -sa_r, ca
    def cp(lx, ly): return (nha[0] + lx * ca + ly * nx, nha[1] + lx * sa_r + ly * ny)
    if abs(smear) > 1.0:
        oa, ia = [], []
        for k in range(8):
            a = math.radians(club_deg - smear * (k / 7.0))
            oa.append((nha[0] + math.cos(a) * 238, nha[1] + math.sin(a) * 238))
            ia.append((nha[0] + math.cos(a) * 124, nha[1] + math.sin(a) * 124))
        d.polygon(oa + list(reversed(ia)), fill=EMBER_M)
    d.polygon([cp(-44, -10), cp(218, -28), cp(234, 0), cp(218, 28), cp(-44, 10)], fill=OBSIDIAN_D)
    d.polygon([cp(-38, -8), cp(214, -22), cp(214, -3), cp(-38, -1)], fill=OBSIDIAN_M)
    # Iron bands & jagged horn spikes along club head!
    for bx in (92, 146, 194):
        d.polygon([cp(bx - 8, -24), cp(bx + 8, -24), cp(bx + 8, 24), cp(bx - 8, 24)], fill=BRONZE_M)
        d.polygon([cp(bx - 6, -22), cp(bx, -42), cp(bx + 6, -22)], fill=HORN_L)
        d.polygon([cp(bx - 6, 22), cp(bx, 42), cp(bx + 6, 22)], fill=HORN_L)

    draw_capsule(d, sh, nel, 15.5, 13.5, E_BODY); draw_capsule(d, nel, nha, 13.5, 12.5, E_BODY)
    # Spiked shoulder iron plate
    d.polygon([(sh[0] - 24, sh[1] - 14), (sh[0] - 10, sh[1] - 40), (sh[0] + 18, sh[1] - 14), (sh[0] + 14, sh[1] + 12), (sh[0] - 20, sh[1] + 10)], fill=OBSIDIAN_M)
    d.polygon([(sh[0] - 18, sh[1] - 18), (sh[0] - 10, sh[1] - 42), (sh[0] + 2, sh[1] - 18)], fill=HORN_L)
    return img


def build_enemy_giant():
    GCX, GGY = 380.0, 660.0
    def idle(n): return [_render_e_giant((GCX - 8, GGY - 186 + math.sin(2 * math.pi * i / n) * 4), 14 + math.sin(2 * math.pi * i / n), (18, 22, 0), (-20, 10, 4), (10, 56), (-12, 26), -138) for i in range(n)]
    def walk(n):
        out = []
        for i in range(n):
            tau = 2 * math.pi * i / n; c = math.cos(tau)
            out.append(_render_e_giant((GCX - 8, GGY - 186 - 14 * math.cos(2 * tau)), 18 + 3 * math.cos(2 * tau), scissor_leg_angles(tau, 30, 44), scissor_leg_angles(tau + math.pi, 30, 44), (8 - 10 * c, 54), (-8 + 24 * c, 32), -136 - 8 * c))
        return out
    def smash(n):
        keys = [(-8,0,14,(18,22,0),(-20,10,4),(10,56),(-12,26),-138,0,0),(-14,4,4,(16,20,0),(-24,14,6),(110,42),(96,46),-152,0,0),(-18,6,-4,(14,20,0),(-28,16,8),(146,32),(134,36),-164,0,0),(-18,6,-6,(14,20,0),(-28,16,8),(154,28),(142,32),-170,0,0),(-6,2,10,(24,26,0),(-24,12,6),(132,12),(122,16),-86,48,0),(14,14,34,(40,46,0),(-34,16,12),(52,6),(46,10),6,72,0.55),(18,18,38,(44,52,0),(-36,18,14),(34,10),(28,14),24,0,0.95),(10,12,28,(34,40,0),(-30,14,10),(26,22),(18,26),16,0,0),(0,6,20,(26,30,0),(-24,12,6),(18,40),(0,28),-56,0,0),(-8,0,14,(18,22,0),(-20,10,4),(10,56),(-12,26),-138,0,0)]
        return [_render_e_giant((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, sm, sw) for hx, hy, tor, nl, fl, na, fa, cd, sm, sw in keys[:n]]
    def stomp(n):
        keys = [(-8,0,14,(18,22,0),(-20,10,4),(10,56),(-12,26),-138,0,True),(-12,-4,8,(42,68,8),(-18,12,4),(18,52),(-22,34),-134,0,False),(-14,-8,4,(68,88,14),(-16,12,4),(24,48),(-28,38),-130,0,False),(-14,-10,2,(74,92,16),(-16,12,4),(26,46),(-30,40),-128,0,False),(-4,2,16,(44,42,6),(-20,16,4),(16,54),(-18,30),-136,0,False),(6,14,24,(32,34,0),(-26,22,6),(6,58),(-6,26),-142,0.45,True),(8,16,26,(34,38,0),(-28,24,6),(4,58),(-4,26),-144,0.9,True),(2,8,20,(26,30,0),(-24,18,5),(8,56),(-8,26),-140,0,True),(-4,4,16,(22,26,0),(-22,14,4),(10,56),(-10,26),-138,0,True),(-8,0,14,(18,22,0),(-20,10,4),(10,56),(-12,26),-138,0,True)]
        return [_render_e_giant((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, 0, sw, cl) for hx, hy, tor, nl, fl, na, fa, cd, sw, cl in keys[:n]]
    def die(n):
        keys = [(0,0,10,(18,22,0),(-18,12,4),(14,52),(-10,28),-136),(-4,10,-8,(24,20,0),(-10,12,4),(32,38),(12,28),-122),(-8,26,-24,(32,20,-4),(8,14,0),(48,26),(30,22),-104),(-10,48,-40,(42,20,-8),(22,16,-4),(60,18),(46,16),-84),(-10,72,-56,(54,18,-12),(38,16,-8),(68,14),(58,12),-62),(-10,96,-68,(64,16,-16),(52,16,-12),(74,10),(68,10),-40),(-8,118,-78,(74,14,-20),(64,14,-16),(80,8),(76,8),-18),(-6,132,-84,(82,10,-22),(74,10,-18),(84,6),(82,6),-4),(-6,138,-87,(86,8,-22),(80,8,-18),(86,4),(84,4),4),(-6,138,-87,(86,8,-22),(80,8,-18),(86,4),(84,4),6)]
        return [_render_e_giant((GCX + hx, GGY - 186 + hy), tor, nl, fl, na, fa, cd, clamp=True) for hx, hy, tor, nl, fl, na, fa, cd in keys[:n]]
    build_unit_hibit_set(unit="giant", out_subdir="enemy", actions=[("idle",6,8,"cycle",idle),("walk",10,10,"cycle",walk),("smash",10,14,"oneshot",smash),("stomp",10,14,"oneshot",stomp),("die",10,11,"oneshot",die)], ref_action="walk", target_height=136, colors=15, canvas="288x240", canvas_anchor="114,214", role="boss")


# ===========================================================================
# 7. ENEMY STATUE — Chaos Obsidian Horned War-Statue -> v3/enemy/props/statue_enemy.png
# ===========================================================================
def build_enemy_statue():
    SW, SH = 512, 560
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hip, sh, hd = (232.0, 304.0), (230.0, 198.0), (224.0, 144.0)
    foot_l, foot_r = (162.0, 422.0), (306.0, 424.0)
    el_back, ha_back, ha_front = (166.0, 236.0), (154.0, 298.0), (394.0, 198.0)

    # Monolithic dark volcanic obsidian statue (3 layered shading passes)
    for ox, oy, rs, col in [(0, 0, 1.0, (44, 34, 42, 255)), (3.2, -2.2, 0.80, (78, 56, 64, 255)), (6.4, -4.6, 0.42, (124, 92, 98, 255))]:
        def sf(p): return (p[0] + ox, p[1] + oy)
        draw_capsule(d, sf(hip), sf(foot_l), 15.5 * rs, 13.5 * rs, col)
        draw_capsule(d, sf(hip), sf(foot_r), 16.0 * rs, 14.0 * rs, col)
        draw_capsule(d, sf((sh[0] - 8, sh[1] + 4)), sf(el_back), 14 * rs, 13 * rs, col)
        draw_capsule(d, sf(el_back), sf(ha_back), 13 * rs, 14.2 * rs, col)
        draw_capsule(d, sf(hip), sf(sh), 17.5 * rs, 18.5 * rs, col)
        draw_capsule(d, sf(sh), sf((hd[0] + 2, hd[1] + 24)), 12.5 * rs, 11.5 * rs, col)
        draw_capsule(d, sf((sh[0] + 4, sh[1] + 2)), sf(ha_front), 14.5 * rs, 13 * rs, col)

    # Obsidian head + jagged spiked Chaos War-Crown!
    hr = 40.0
    d.ellipse((hd[0] - hr, hd[1] - hr, hd[0] + hr, hd[1] + hr), fill=(44, 34, 42, 255))
    d.ellipse((hd[0] - hr + 5, hd[1] - hr + 3, hd[0] + hr - 1, hd[1] + hr - 5), fill=(78, 56, 64, 255))
    d.ellipse((hd[0] - hr + 16, hd[1] - hr + 6, hd[0] + hr - 4, hd[1] + hr - 18), fill=(124, 92, 98, 255))
    # Iron-crimson horned war-crown atop statue head!
    d.polygon([(hd[0] - 36, hd[1] - 24), (hd[0] - 30, hd[1] - 72), (hd[0] - 12, hd[1] - 42), (hd[0] + 2, hd[1] - 80), (hd[0] + 16, hd[1] - 42), (hd[0] + 34, hd[1] - 70), (hd[0] + 38, hd[1] - 24)], fill=BRONZE_M)
    d.polygon([(hd[0] - 36, hd[1] - 24), (hd[0] + 38, hd[1] - 24), (hd[0] + 35, hd[1] - 12), (hd[0] - 34, hd[1] - 12)], fill=CRIMSON_M)
    # Glowing crimson-ember fissure cracks!
    d.line([(238, 248), (220, 276), (230, 294)], fill=EMBER_M, width=5)
    d.line([(194, 356), (206, 368), (190, 382)], fill=EMBER_M, width=4)
    d.line([(268, 344), (258, 364)], fill=EMBER_M, width=4)

    # Jagged volcanic basalt boulder pedestal with ember crevices
    d.polygon([(72, 514), (82, 458), (114, 420), (168, 404), (224, 392), (288, 402), (350, 420), (386, 462), (398, 514)], fill=(44, 34, 42, 255))
    d.polygon([(98, 490), (124, 430), (172, 410), (224, 396), (284, 406), (340, 424), (366, 468), (336, 502), (144, 504)], fill=(78, 56, 64, 255))
    d.polygon([(148, 426), (224, 398), (282, 408), (296, 432), (218, 444), (144, 442)], fill=(124, 92, 98, 255))
    d.line([(164, 438), (186, 468), (172, 502)], fill=EMBER_M, width=5)
    d.line([(282, 436), (304, 474), (294, 508)], fill=EMBER_M, width=5)

    raw_dir = SCRATCH_BASE / "enemy" / "statue_enemy"
    tmp_out = SCRATCH_BASE / "enemy" / "statue_enemy_fin"
    props_dir = OUT_BASE / "enemy" / "props"
    for p in (raw_dir, tmp_out):
        if p.exists(): shutil.rmtree(p)
    raw_dir.mkdir(parents=True, exist_ok=True)
    props_dir.mkdir(parents=True, exist_ok=True)
    im.save(raw_dir / "statue_00.png")
    cmd = [sys.executable, str(FINISH_SCRIPT), "hibit", "--frames", str(raw_dir), "--output-dir", str(tmp_out), "--loop-policy", "oneshot", "--character", "statue_enemy_v3", "--clip", "idle", "--role", "prop", "--target-height", "138", "--colors", "12", "--outline", "#0b0f17", "--canvas", "144x156", "--canvas-anchor", "68,148"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    print(f"[enemy/statue] rc={res.returncode}")
    if res.returncode not in (0, 4):
        print(res.stderr, file=sys.stderr); sys.exit(res.returncode)
    shutil.copy2(tmp_out / "frames" / "statue_00.png", props_dir / "statue_enemy.png")


def main() -> None:
    targets = set(sys.argv[1:]) or {"miner", "sword", "archer", "sparta", "mage", "giant", "statue"}
    if "miner" in targets: build_enemy_miner()
    if "sword" in targets: build_enemy_sword()
    if "archer" in targets: build_enemy_archer()
    if "sparta" in targets: build_enemy_sparta()
    if "mage" in targets: build_enemy_mage()
    if "giant" in targets: build_enemy_giant()
    if "statue" in targets: build_enemy_statue()


if __name__ == "__main__":
    main()
