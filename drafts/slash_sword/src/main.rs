//! Sword slash trail — 120×120 px, 8 frames, 18 fps, one-shot.
//! Pixel-art crescent slash: dark indigo outline → cobalt → sky → white core.
//! Readable on both dark and white backgrounds (no pure-white fill).

use beanfx::dr::{self, Canvas, Effect, Layer, Spec, hex, hash01};
use beanfx::lt;
use std::f64::consts::PI;
use std::process::ExitCode;

// ── Palette (dark indigo → cobalt → sky → white core) ────────────────────────
const SHADOW: &str = "#1a2860";   // dark indigo outline
const MID:    &str = "#2a5aaa";   // cobalt body
const LIGHT:  &str = "#6aaae8";   // sky blue highlight
const HOT:    &str = "#c8e8ff";   // near-white cool core (not pure white)

const FPS:  f64   = 18.0;
const N:    usize = 8;
const W:    usize = 120;
const H:    usize = 120;
const SEED: u64   = 11;

struct Fx;

impl Effect for Fx {
    fn spec(&self) -> Spec {
        let mut sp = Spec::new("slash_sword", W, H, N, FPS);
        sp.looped     = false;
        sp.seed       = SEED;
        sp.view       = "side".into();
        sp.glow       = "medium".into();
        sp.clarity    = "clear".into();
        sp.steps      = Some(lt::Steps { levels: 4.0, floor: 0.05, phase: (0, 0) });
        sp.light_ramp = vec![SHADOW.into(), MID.into(), LIGHT.into(), HOT.into()];
        sp.trim       = Some(2.0);
        sp.edge_fade  = 3.0;
        sp
    }

    fn draw(&self, cv: &mut Canvas, f: usize, seed: u64, layer: Layer) -> Result<(), String> {
        if layer != Layer::Effect { return Ok(()); }
        draw_slash(cv, f, seed)
    }
}

fn draw_slash(cv: &mut Canvas, f: usize, seed: u64) -> Result<(), String> {
    let ramp = [hex(SHADOW), hex(MID), hex(LIGHT), hex(HOT)];

    // Center: slightly left+up so the crescent sweeps into the right half
    let cx = W as f64 * 0.42;
    let cy = H as f64 * 0.48;
    let r_outer = 50.0;

    // Frame progression: crescent sweeps top-left → bottom-right (sword downstroke)
    // angles in atan2 convention (right=0, down=PI/2, left=PI, up=-PI/2)
    // We draw the arc from a_start to a_end (CCW = increasing angle)
    // 0: very thin top nub (anticipation)
    // 1: quarter arc sweeping in
    // 2: peak — full crescent, wide belly, thick
    // 3-6: tail dissolves into wispy streaks
    // 7: last wisp (<= 5% of peak pixels)
    let (a_start, a_end, max_thick, is_peak, split_amt) = match f {
        0 => (-1.60, -0.70,  7.0, false, 0.0),
        1 => (-1.60,  0.10, 14.0, false, 0.0),
        2 => (-1.55,  1.05, 22.0, true,  0.08),
        3 => (-1.20,  1.12, 18.0, false, 0.32),
        4 => (-0.70,  1.15, 14.0, false, 0.52),
        5 => (-0.15,  1.18, 10.0, false, 0.68),
        6 => ( 0.40,  1.20,  5.5, false, 0.82),
        _ => ( 0.85,  1.20,  2.0, false, 0.94),
    };

    let arc_len = a_end - a_start;
    if arc_len <= 0.01 { return Ok(()); }

    let min_x = 3.0;
    let max_x = W as f64 - 4.0;
    let min_y = 3.0;
    let max_y = H as f64 - 4.0;

    // Sample pixel-by-pixel in bounding box for crisp pixel-art crescent & torn tail
    for yi in (min_y as usize)..(max_y as usize) {
        for xi in (min_x as usize)..(max_x as usize) {
            let dx = xi as f64 - cx;
            let dy = yi as f64 - cy;
            let r = (dx * dx + dy * dy).sqrt();
            if r > r_outer + 1.0 || r < r_outer - max_thick - 2.0 { continue; }

            let ang = dy.atan2(dx);
            if ang < a_start || ang > a_end { continue; }

            let t = (ang - a_start) / arc_len; // 0 = tail (top), 1 = tip (bottom)

            // Asymmetric crescent profile: long thin top tail, wide belly at lower-right (t≈0.72), sharp bottom tip
            let profile = (PI * t.powf(1.55)).sin();
            let local_thick = max_thick * profile;
            let r_inner = r_outer - local_thick;

            if r < r_inner || r > r_outer { continue; }

            // Torn/wispy tail effect on the trailing half (t < 0.55)
            if split_amt > 0.0 && t < 0.60 {
                let tail_t = 1.0 - t / 0.60; // 1 at very tail, 0 at mid
                let radial_norm = (r - r_inner) / local_thick.max(1.0); // 0..1 across thickness
                // Create 3 bands/streaks by carving gaps between them
                let band = (radial_norm * 3.2 * PI).sin();
                let noise = hash01(seed + xi as u64 * 31 + yi as u64 * 17, f as u64);
                if band < -0.15 * split_amt * tail_t && noise < 0.85 * split_amt {
                    continue;
                }
            }

            // Color selection: outer rim = SHADOW (dark), body = MID, inner core = LIGHT/HOT
            // This gives good contrast on both light and dark backgrounds.
            let radial_norm = (r - r_inner) / local_thick.max(1.0);
            let col = if is_peak {
                // peak: dark rim → cobalt body → sky highlight → near-white core
                if radial_norm < 0.12 || radial_norm > 0.90 { ramp[0] }       // dark outline
                else if radial_norm > 0.30 && radial_norm < 0.78 { ramp[3] }  // bright core
                else { ramp[2] }                                                // sky highlight
            } else if f <= 1 {
                // build-up: dark outline + cobalt body
                if radial_norm < 0.15 || radial_norm > 0.88 { ramp[0] }
                else if radial_norm > 0.40 && radial_norm < 0.72 { ramp[2] }
                else { ramp[1] }
            } else if f <= 4 {
                // fade: dark outline fades, body cobalt
                if radial_norm < 0.18 || radial_norm > 0.85 { ramp[0] }
                else { ramp[1] }
            } else {
                ramp[1]  // wispy cobalt streaks
            };

            cv.put(xi as f64, yi as f64, col, 1.0);
        }
    }

    // Subtle light along the slash arc
    let glow_k = if is_peak { 0.22 } else if f <= 4 { 0.14 } else { 0.06 };
    let mid_a = (a_start + a_end) * 0.5;
    let gx = (cx + mid_a.cos() * (r_outer - max_thick * 0.4)).clamp(4.0, W as f64 - 4.0);
    let gy = (cy + mid_a.sin() * (r_outer - max_thick * 0.4)).clamp(4.0, H as f64 - 4.0);
    cv.glow(gx, gy, max_thick * 1.4, glow_k);

    Ok(())
}

fn main() -> ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
