//! 2D side-view looping fireball projectile facing right for Stickman War (Mage).
//! 64x48 px, 8 frames @ 16 fps (0.5s loop), soft translucent fire & embers, medium glow.

use beanfx::dr::{self, hex, Canvas, Effect, Layer, Spec};
use beanfx::rng::default_rng;

const W: usize = 64;
const H: usize = 48;
const N: usize = 8;
const FPS: f64 = 16.0;
const HEAD_X: f64 = 42.0;
const CY: f64 = 24.0;

struct Fx;

impl Effect for Fx {
    fn spec(&self) -> Spec {
        let mut sp = Spec::new("mage_fireball", W, H, N, FPS);
        sp.pivot = [HEAD_X, CY];
        sp.looped = true;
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
            "#5c2a1c".into(),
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

        let phase = (f as f64 / N as f64) * std::f64::consts::TAU;

        let fire_red = hex("#c83c14");
        let fire_orange = hex("#f4741c");
        let fire_gold = hex("#ffbe3c");
        let core_white = hex("#fff6d6");

        // 1. Trailing flame puffs streaming backward (-x) in a seamless loop
        let mut r = default_rng(seed + 17);
        for i in 0..10 {
            let base_prog = i as f64 / 10.0;
            let prog = (base_prog + (f as f64 / N as f64)) % 1.0;
            let x = HEAD_X - prog * 28.0;
            let wave = (phase + i as f64 * 1.1).sin() * (2.5 + 3.0 * prog);
            let y = CY + wave + r.uniform(-1.5, 1.5);
            let rad = (7.5 - 4.8 * prog) * (0.9 + 0.1 * (phase * 2.0 + i as f64).cos());

            let col = if prog < 0.3 {
                fire_gold
            } else if prog < 0.65 {
                fire_orange
            } else {
                fire_red
            };
            let alpha = 0.8 * (1.0 - prog * 0.85);
            if alpha > 0.05 && rad > 1.0 {
                cv.ellipse(x, y, rad * 1.25, rad * 0.82, col, alpha);
            }
        }

        // 2. Main fireball head (facing right)
        let pulse = 1.0 + 0.08 * phase.sin();
        cv.ellipse(HEAD_X - 2.0, CY, 11.0 * pulse, 8.5 * pulse, fire_orange, 0.78);
        cv.ellipse(HEAD_X, CY, 8.5 * pulse, 6.8 * pulse, fire_gold, 0.88);
        cv.ellipse(HEAD_X + 1.5, CY, 5.2 * pulse, 4.2 * pulse, core_white, 0.95);
        cv.glow(HEAD_X, CY, 16.0, 0.65);

        // 3. Looping trailing embers
        let mut sr = default_rng(seed + 53);
        for i in 0..8 {
            let p = ((i as f64 / 8.0) + (f as f64 / N as f64)) % 1.0;
            let ex = HEAD_X - 4.0 - p * 30.0;
            let ey = CY + sr.uniform(-7.0, 7.0) + (phase + i as f64).sin() * 2.0;
            let ea = 0.85 * (1.0 - p);
            if ea > 0.08 && ex > 3.0 {
                cv.ellipse(ex, ey, 1.8, 1.0, core_white, ea);
            }
        }

        Ok(())
    }
}

fn main() -> std::process::ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
