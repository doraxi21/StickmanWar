//! Sword slash trail — 120×120 px, 8 frames, 18 fps, one-shot.
//! Pixel-art crescent slash with wispy/torn tail streaks, silver-blue -> white.

use beanfx::dr::{self, Canvas, Effect, Layer, Spec, hex, hash01};
use beanfx::lt;
use std::f64::consts::PI;
use std::process::ExitCode;

// ── Palette (silver-blue -> white) ───────────────────────────────────────────
const SHADOW: &str = "#5a6878";
const MID:    &str = "#9eb0c4";
const LIGHT:  &str = "#dce6f2";
const HOT:    &str = "#ffffff";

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
    let cx = W as f64 * 0.36;
    let cy = H as f64 * 0.50;
    let r_outer = 48.0;

    // Frame progression:
    // 0..1: sweep in from top-left
    // 2: peak bright crescent (long thin top tail, wide belly at lower-right, sharp hooked bottom tip)
    // 3..6: tail retracts and splits into wispy streaks
    // 7: tiny final wisp (<= 5% of peak)
    let (a_start, a_end, max_thick, is_peak, split_amt) = match f {
        0 => (-1.75, -0.55,  9.0, false, 0.0),
        1 => (-1.75,  0.35, 16.0, false, 0.0),
        2 => (-1.70,  1.15, 20.0, true,  0.10),
        3 => (-1.35,  1.22, 17.0, false, 0.35),
        4 => (-0.85,  1.24, 13.0, false, 0.55),
        5 => (-0.30,  1.25,  9.0, false, 0.70),
        6 => ( 0.35,  1.25,  5.0, false, 0.85),
        _ => ( 0.85,  1.25,  2.2, false, 0.95),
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

            // Color selection
            let radial_norm = (r - r_inner) / local_thick.max(1.0);
            let col = if is_peak {
                if radial_norm > 0.25 && radial_norm < 0.85 { ramp[3] } else { ramp[2] }
            } else if f <= 1 {
                if radial_norm > 0.35 && radial_norm < 0.80 { ramp[2] } else { ramp[1] }
            } else if f <= 4 {
                if radial_norm > 0.40 && radial_norm < 0.75 && t > 0.45 { ramp[2] } else { ramp[1] }
            } else {
                ramp[1]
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
