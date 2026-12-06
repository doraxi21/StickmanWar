//! Burn overlay — 48×80 px, 8 frames, 12 fps, loop.
//! Compact pixel fire: sin-driven, stable every frame, 3 tongues.

use beanfx::dr::{self, Canvas, Effect, Layer, Spec, hex, hash01};
use beanfx::lt;
use beanfx::mo;
use std::f64::consts::TAU;
use std::process::ExitCode;

// ── Palette ──────────────────────────────────────────────────────────────────
const DEEP:   &str = "#200400";
const BODY:   &str = "#7a0f00";
const MID:    &str = "#cc3800";
const BRIGHT: &str = "#f06000";
const GOLD:   &str = "#ffaa00";
const HOT:    &str = "#ffee80";

const FPS:  f64   = 12.0;
const N:    usize = 8;
const W:    usize = 48;
const H:    usize = 80;
const SEED: u64   = 7;

fn fire_ramp() -> [beanfx::dr::Rgb; 6] {
    [hex(DEEP), hex(BODY), hex(MID), hex(BRIGHT), hex(GOLD), hex(HOT)]
}

struct Fx;

impl Effect for Fx {
    fn spec(&self) -> Spec {
        let mut sp = Spec::new("burn_md", W, H, N, FPS);
        sp.looped     = true;
        sp.seed       = SEED;
        sp.view       = "side".into();
        sp.glow       = "medium".into();
        sp.clarity    = "clear".into();
        sp.steps      = Some(lt::Steps { levels: 4.0, floor: 0.05, phase: (0, 0) });
        sp.light_ramp = vec![MID.into(), BRIGHT.into(), GOLD.into(), HOT.into()];
        sp.trim       = Some(2.0);
        sp.edge_fade  = 4.0;
        sp
    }

    fn draw(&self, cv: &mut Canvas, f: usize, seed: u64, layer: Layer) -> Result<(), String> {
        if layer != Layer::Effect { return Ok(()); }
        draw_fire(cv, f, seed)
    }
}

fn draw_fire(cv: &mut Canvas, f: usize, _seed: u64) -> Result<(), String> {
    let phase = f as f64 / N as f64; // 0..1 loop
    let fire  = fire_ramp();

    // ── Tongues: (cx, root_y, r_max, ph_off, rise) all in fracs of W/H ──────
    let tongues: &[(f64, f64, f64, f64, f64)] = &[
        (0.42, 0.84, 10.0, 0.00, 0.40),  // main centre
        (0.66, 0.80,  6.0, 0.40, 0.25),  // right
        (0.28, 0.79,  5.0, 0.65, 0.20),  // left wisp
    ];

    for &(cx_frac, ry_frac, r_max, ph_off, rise_frac) in tongues {
        let cx     = W as f64 * cx_frac;
        let root_y = H as f64 * ry_frac;
        let rise   = H as f64 * rise_frac;

        // 4 overlapping puff positions along the tongue
        // → dense overlap = solid blob shape, not necklace
        for s in 0usize..4 {
            let sr  = s as f64 / 3.0; // 0=root, 1=tip

            // Triangle wave per step — makes the tongue pulse up/down
            let p    = (phase + ph_off + sr * 0.20) % 1.0;
            let wave = if p < 0.5 { p * 2.0 } else { (1.0 - p) * 2.0 };

            // age: hotter at root (age=0), cooler at tip (age→1)
            // wave slightly shifts the transition
            let age = (sr * 0.82 + wave * 0.12 * (1.0 - sr * 0.5)).clamp(0.0, 0.90);

            // y position: root to tip, nudged by wave (tip breathes)
            let y_nudge = if s == 3 { wave * rise * 0.18 } else { 0.0 };
            let y = root_y - rise * sr - y_nudge;

            // gentle sway — only on upper puffs
            let sway_seed = hash01(SEED + (cx_frac * 100.0) as u64, s as u64);
            let sway = (TAU * phase + ph_off * TAU + sway_seed).sin()
                       * r_max * 0.10 * sr;
            let x = cx + sway;

            // radius barely shrinks → big overlap → solid mass
            let r = r_max * (1.0 - sr * 0.52);

            if r > 0.8 && y > 3.0 && y < H as f64 - 3.0 {
                mo::flame(cv, x, y, r, age, &fire, 1.0, 0.15);
            }
        }
    }

    // ── Glow pool at root ─────────────────────────────────────────────────────
    let pulse = 0.72 + 0.28 * (TAU * phase).cos();
    cv.glow(W as f64 * 0.44, H as f64 * 0.84, 14.0, 0.25 * pulse);
    cv.glow(W as f64 * 0.60, H as f64 * 0.80, 8.0,  0.14 * pulse);

    Ok(())
}

fn main() -> ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
