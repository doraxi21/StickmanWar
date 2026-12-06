//! 2D side-view small fireball impact explosion for Stickman War (Mage).
//! 64x64 px, 6 frames @ 16 fps (0.375s), one-shot, crisp fire burst + sparks, medium glow.

use beanfx::dr::{self, ease_out, hex, span, Canvas, Effect, Layer, Spec};
use beanfx::mo;
use beanfx::rng::default_rng;

const W: usize = 64;
const H: usize = 64;
const N: usize = 6;
const FPS: f64 = 16.0;
const CX: f64 = 32.0;
const CY: f64 = 32.0;

struct Fx;

impl Effect for Fx {
    fn spec(&self) -> Spec {
        let mut sp = Spec::new("fireball_impact", W, H, N, FPS);
        sp.pivot = [CX, CY];
        sp.view = "side".into();
        sp.glow = "medium".into();
        sp.clarity = "clear".into();
        sp.light_ramp = vec![
            "#240a04".into(),
            "#8c2408".into(),
            "#f06818".into(),
            "#ffc448".into(),
            "#fff8e0".into(),
        ];
        sp.ramp = vec![
            "#362624".into(),
            "#b83812".into(),
            "#f06818".into(),
            "#ffae34".into(),
            "#fff4c8".into(),
        ];
        sp.trim = None;
        sp
    }

    fn draw(&self, cv: &mut Canvas, f: usize, seed: u64, layer: Layer) -> Result<(), String> {
        if layer != Layer::Effect {
            return Ok(());
        }

        let ft = f as f64;
        let t = ft / FPS;

        let smoke_dark = hex("#362624");
        let fire_red = hex("#c83c14");
        let fire_orange = hex("#f4741c");
        let fire_gold = hex("#ffbe3c");
        let core_white = hex("#fff6d6");

        let end_fade = 1.0 - span(ft, 3.2, 5.2);

        // 1. Frame 0..1: Bright impact flash + expanding ring
        if f <= 2 {
            let k = 1.0 - span(ft, 0.2, 2.2);
            cv.ellipse(CX, CY, 11.0 * k + 3.0, 11.0 * k + 3.0, fire_gold, 0.85 * k);
            cv.ellipse(CX, CY, 6.5 * k + 2.0, 6.5 * k + 2.0, core_white, 0.95 * k);
            cv.glow(CX, CY, 14.0, 0.7 * k);
        }

        // 2. Small fire puffs bursting outward from impact center
        let mut r = default_rng(seed + 41);
        for i in 0..8 {
            let ang = (i as f64 / 8.0) * std::f64::consts::TAU + r.uniform(-0.2, 0.2);
            let dist = (4.0 + 11.0 * ease_out(span(ft, 0.0, 3.5))) * r.uniform(0.8, 1.15);
            let px = CX + ang.cos() * dist;
            let py = CY + ang.sin() * dist;
            let rad = r.uniform(4.5, 7.5) * (0.7 + 0.4 * span(ft, 0.0, 2.0)) * (1.0 - 0.35 * span(ft, 3.0, 5.0));

            let col = if f <= 1 {
                fire_gold
            } else if f <= 3 {
                if i % 2 == 0 { fire_orange } else { fire_red }
            } else {
                smoke_dark
            };

            let alpha = if f == 5 {
                if i == 0 { 0.14 } else { 0.0 }
            } else {
                (0.82 - 0.08 * ft) * end_fade
            };
            let rad = if f == 5 { rad * 0.4 } else { rad };

            if alpha > 0.02 && rad > 1.0 {
                cv.ellipse(px, py, rad, rad * 0.9, col, alpha.max(0.0));
            }
        }

        // 3. Fast radial sparks
        let mut sr = default_rng(seed + 83);
        for i in 0..10 {
            let ang = (i as f64 / 10.0) * std::f64::consts::TAU + sr.uniform(-0.25, 0.25);
            let spd = sr.uniform(55.0, 95.0);
            let v0 = [ang.cos() * spd, ang.sin() * spd];
            let (p, v) = mo::fly([CX, CY], v0, 40.0, 2.5, t);
            let spark_a = (0.9 * (1.0 - span(ft, 2.5, 4.8))).max(0.0);
            if spark_a > 0.05 && p[0] > 3.0 && p[0] < (W as f64 - 3.0) && p[1] > 3.0 && p[1] < (H as f64 - 3.0) {
                mo::spark(cv, p, v, 2.2, 5.5, core_white, fire_gold, spark_a, 0.25);
            }
        }

        Ok(())
    }
}

fn main() -> std::process::ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
