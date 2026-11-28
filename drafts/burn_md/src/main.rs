//! Burn overlay — 80×160 px, 8 frames, 12 fps, loop.
//! Retro pixel fire: mo::flame puffs cycling up 4 columns, ember sparks, hot base glow.

use beanfx::dr::{self, Canvas, Effect, Layer, Spec, hex, hash01};
use beanfx::lt;
use beanfx::mo;
use std::f64::consts::TAU;
use std::process::ExitCode;

// ── Palette (dark → white-hot) ───────────────────────────────────────────────
const DEEP:   &str = "#200600";
const BODY:   &str = "#7a1200";
const MID:    &str = "#d44000";
const BRIGHT: &str = "#ff8c00";
const GOLD:   &str = "#ffcc30";
const HOT:    &str = "#ffee90";

// ── Timing ───────────────────────────────────────────────────────────────────
const FPS:  f64   = 12.0;
const N:    usize = 8;
const W:    usize = 80;
const H:    usize = 160;
const SEED: u64   = 7;

// ── Fire ramp (passed to mo::flame: index 0 = coolest rim, last = white-hot core) ──
fn fire_ramp() -> [beanfx::dr::Rgb; 6] {
    [hex(DEEP), hex(BODY), hex(MID), hex(BRIGHT), hex(GOLD), hex(HOT)]
}

// ── Puff columns: (cx_frac, base_y_frac, r, every_s, life_s, seed_off) ──────
// 5 staggered columns so they overlap densely like pixel fire
const COLS: &[(f64, f64, f64, f64, f64, u64)] = &[
    (0.18, 0.84, 10.0, 0.30, 0.65, 0),   // far-left
    (0.37, 0.86, 13.0, 0.26, 0.72, 10),  // left-centre
    (0.55, 0.88, 15.0, 0.22, 0.80, 20),  // centre (biggest, tallest)
    (0.72, 0.85, 12.0, 0.28, 0.68, 30),  // right-centre
    (0.86, 0.82, 9.0,  0.32, 0.60, 40),  // far-right
];

// Extra wide base puffs that seed the fire from the bottom
const BASE: &[(f64, f64, f64, f64, f64, u64)] = &[
    (0.28, 0.87, 11.0, 0.35, 0.42, 50),
    (0.50, 0.89, 13.0, 0.30, 0.45, 60),
    (0.72, 0.86, 10.0, 0.38, 0.40, 70),
];

struct Fx;

impl Effect for Fx {
    fn spec(&self) -> Spec {
        let mut sp = Spec::new("burn_md", W, H, N, FPS);
        sp.looped = true;
        sp.seed   = SEED;
        sp.view   = "side".into();
        sp.glow   = "medium".into();
        sp.clarity = "clear".into();
        sp.steps  = Some(lt::Steps { levels: 4.0, floor: 0.05, phase: (0, 0) });
        sp.light_ramp = vec![MID.into(), BRIGHT.into(), GOLD.into(), HOT.into()];
        sp.trim = Some(2.0); // allow framing check to trim top empty space
        sp.edge_fade = 3.0; // 3px fade at all edges so colour/light never touch the border
        sp
    }

    fn draw(&self, cv: &mut Canvas, f: usize, seed: u64, layer: Layer) -> Result<(), String> {
        if layer != Layer::Effect { return Ok(()); }
        draw_fire(cv, f, seed)
    }
}

fn draw_fire(cv: &mut Canvas, f: usize, seed: u64) -> Result<(), String> {
    let t  = f as f64 / FPS;
    let ft = f as f64;
    let fire = fire_ramp();

    // ── 1. Base solid mass (bottom 30% of canvas) ───────────────────────────
    // Dark red base so there's always visible colour at the bottom
    let base_top = H as f64 * 0.70;
    let base_bot = H as f64 * 0.93;  // keep 5+ px from bottom
    for yi in (base_top as usize)..(base_bot as usize) {
        let yr = (yi as f64 - base_top) / (base_bot - base_top); // 0 at top, 1 at bottom
        let heat = 1.0 - yr;
        let col = if heat > 0.65 { fire[3] }
                  else if heat > 0.35 { fire[2] }
                  else { fire[1] };
        // Lumpy width: narrower at top, stay away from both edges (min 3px inset)
        let w_frac = 0.50 + 0.40 * yr;
        let lx = ((W as f64 * (0.5 - w_frac * 0.5)) as usize).max(3);
        let rx = ((W as f64 * (0.5 + w_frac * 0.5)) as usize).min(W - 3);
        // Add slight noise flicker (but keep at least 3px from left)
        let nx = (hash01(seed + yi as u64, f as u64) * 2.0) as usize;
        let start = (lx + nx).max(3);
        for xi in start..rx {
            cv.put(xi as f64, yi as f64, col, 1.0);
        }
    }

    // Hot bright line at the base centre
    let core_y = H as f64 * 0.88;
    for xi in 10usize..70usize {
        let xr = (xi as f64 - 40.0) / 30.0; // -1..1
        let a = (1.0 - xr * xr).max(0.0).sqrt();
        if a > 0.3 {
            cv.put(xi as f64, core_y, fire[4], 1.0);
            cv.put(xi as f64, core_y - 1.0, fire[5], a);
        }
    }

    // ── 2. Cycling flame puffs – rise from base, fade and shrink ─────────────
    // Using mo::flame: each puff born at base_y, rises by r * age, cools with age
    let draw_col = |cv: &mut Canvas,
                    cx_frac: f64, base_y_frac: f64, r: f64,
                    every: f64, life: f64, seed_off: u64| {
        let cx    = W as f64 * cx_frac;
        let base_y = H as f64 * base_y_frac;
        let rise  = r * 4.5; // how far a puff travels upward over its lifetime

        // Always draw a young puff at the base (age driven by frame, ensures coverage at f=0)
        {
            let base_age = (ft / N as f64 * 0.5 + hash01(seed + seed_off, 99) * 0.3) % 0.4;
            let puff_r = r * (1.0 - base_age * 0.4);
            mo::flame(cv, cx, base_y - rise * base_age * base_age, puff_r, base_age, &fire, 1.0, 0.20);
        }

        for i in 0u64..8 {
            if let Some(age) = mo::cycle(seed + seed_off + i * 7, i, t, every, life) {
                // Rise: start at base_y, move up by `rise * age`
                let y = base_y - rise * age * age; // ease-in upward
                // Slight left sway (fire leans)
                let sway = (TAU * age + (i as f64) * 1.1).sin() * r * 0.18;
                let x = cx + sway;
                // Size shrinks as it rises
                let puff_r = r * (1.0 - age * 0.65);
                if puff_r > 0.5 && y > 1.0 {
                    mo::flame(cv, x, y, puff_r, age, &fire, 1.0, 0.20);
                }
            }
        }
    };

    // Draw base puffs first (under main puffs)
    for &(cx_frac, by_frac, r, every, life, s_off) in BASE {
        draw_col(cv, cx_frac, by_frac, r, every, life, s_off);
    }
    // Main columns
    for &(cx_frac, by_frac, r, every, life, s_off) in COLS {
        draw_col(cv, cx_frac, by_frac, r, every, life, s_off);
    }

    // ── 3. Ember sparks – rise fast, fade ────────────────────────────────────
    for i in 0u64..10 {
        let so = seed + 200 + i * 13;
        // Born at a random x in the base, rise fast and drift
        let birth_x = W as f64 * (0.15 + hash01(so, 0) * 0.70);
        let rise_speed = 25.0 + hash01(so, 1) * 35.0; // px/s
        let drift_x    = (hash01(so, 2) - 0.5) * 18.0; // px drift over lifetime
        let life = 0.4 + hash01(so, 3) * 0.4;

        if let Some(age) = mo::cycle(so, i, t, 0.22, life) {
            let sx = birth_x + drift_x * age;
            let sy = H as f64 * 0.85 - rise_speed * age;
            let alpha = (1.0 - age * 1.6).max(0.0);
            if alpha > 0.05 && sy > 0.5 && sx > 0.5 && sx < W as f64 - 0.5 {
                // 1-2 px ember dot, bright orange/gold
                let col = if age < 0.4 { fire[4] } else { fire[3] };
                cv.put(sx, sy, col, alpha);
                cv.put(sx, sy - 1.0, fire[5], alpha * 0.6);
                cv.glow(sx, sy, 2.5, 0.18 * alpha);
            }
        }
    }

    // ── 4. Additive glow pool at base ────────────────────────────────────────
    let pulse = 0.72 + 0.28 * (TAU * ft / N as f64).cos();
    cv.glow(W as f64 * 0.5, H as f64 * 0.87, 28.0, 0.32 * pulse);
    cv.glow(W as f64 * 0.5, H as f64 * 0.78, 18.0, 0.18 * pulse);

    Ok(())
}

fn main() -> ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
