//! 2D side-view classic booming fireball explosion for Stickman War (Mage).
//! 96x96 px, 12 frames @ 16 fps (0.75s), one-shot, soft billowing fire & smoke, medium glow.

use beanfx::dr::{self, ease_out, hex, span, Canvas, Effect, Layer, Spec};
use beanfx::mo::{self, Ground};
use beanfx::rng::default_rng;

const W: usize = 96;
const H: usize = 96;
const N: usize = 12;
const FPS: f64 = 16.0;
const CX: f64 = 48.0;
const GROUND: f64 = 82.0;

struct Fx;

impl Effect for Fx {
    fn spec(&self) -> Spec {
        let mut sp = Spec::new("fire_nova_blast", W, H, N, FPS);
        sp.pivot = [CX, GROUND];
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
            "#2a1c1a".into(),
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

        let ft = f as f64;
        let t = ft / FPS;

        let smoke_dark = hex("#362624");
        let smoke_warm = hex("#6b3220");
        let fire_red = hex("#c83c14");
        let fire_orange = hex("#f4741c");
        let fire_gold = hex("#ffbe3c");
        let core_white = hex("#fff6d6");

        let end_fade = 1.0 - span(ft, 8.0, 11.2);

        // 1. Frame 0..2: Bright impact flash at GROUND
        if f <= 2 {
            let k = 1.0 - span(ft, 0.5, 2.2);
            cv.ellipse(CX, GROUND - 5.0, 16.0 * k + 4.0, 6.0 * k + 2.0, fire_gold, 0.85 * k);
            cv.ellipse(CX, GROUND - 5.0, 9.0 * k + 2.0, 4.0 * k + 1.0, core_white, 0.95 * k);
            cv.glow(CX, GROUND - 5.0, 14.0, 0.75 * k);
        }

        // 2. Side-view ground shockwave
        if f >= 1 && f <= 7 {
            let st = span(ft, 1.0, 7.0);
            let rx = 10.0 + 32.0 * ease_out(st);
            let ry = (4.5 - 2.0 * st).max(1.5);
            let sa = 0.72 * (1.0 - st);
            cv.ellipse(CX, GROUND - 1.5, rx, ry, fire_red, sa * 0.6);
            cv.ellipse(CX, GROUND - 1.5, rx * 0.68, ry * 0.65, fire_orange, sa * 0.8);
            cv.glow_flat(CX, GROUND - 2.0, rx * 0.8, 0.35 * (1.0 - st), 0.3);
        }

        // 3. Booming fireball & rising smoke puffs (2D side-view)
        let mut r = default_rng(seed + 29);
        for i in 0..16 {
            let ang = -std::f64::consts::FRAC_PI_2 + r.uniform(-1.05, 1.05);
            let speed = r.uniform(40.0, 115.0);
            let vx = ang.cos() * speed;
            let vy = ang.sin() * speed - r.uniform(8.0, 28.0);
            let rad_base = r.uniform(7.5, 13.5);
            let delay = r.uniform(0.0, 0.05);
            let local_t = (t - delay).max(0.0);

            let (p, _) = mo::fly(
                [CX + r.uniform(-6.0, 6.0), GROUND - 5.0],
                [vx, vy],
                35.0,
                3.4,
                local_t,
            );
            let grow = ease_out((local_t * 4.5).min(1.0));
            let rad = rad_base * (0.5 + 0.8 * grow) * (1.0 - 0.35 * span(ft, 7.5, 11.0));

            let col = if f <= 2 {
                if i % 3 == 0 { core_white } else { fire_gold }
            } else if f <= 5 {
                if i % 3 == 0 { fire_gold } else if i % 3 == 1 { fire_orange } else { fire_red }
            } else if f <= 8 {
                if i % 2 == 0 { smoke_warm } else { fire_red }
            } else {
                smoke_dark
            };

            let alpha = if f == 11 {
                if i == 0 { 0.14 } else { 0.0 }
            } else {
                (0.78 - 0.04 * ft) * end_fade
            };
            let rad = if f == 11 { rad * 0.35 } else { rad };

            if alpha > 0.02 && rad > 1.0 && p[0] > rad && p[0] < (W as f64 - rad) {
                cv.ellipse(p[0], p[1], rad, rad * 0.88, col, alpha.max(0.0));
            }
        }

        // 4. Hot booming core (frames 1..4)
        if f >= 1 && f <= 4 {
            let core_k = 1.0 - span(ft, 1.5, 4.2);
            let rx = 11.0 + 9.0 * ease_out(span(ft, 1.0, 3.0));
            let ry = 12.0 + 10.0 * ease_out(span(ft, 1.0, 3.0));
            let cy = GROUND - 10.0 - 12.0 * span(ft, 1.0, 4.0);
            cv.ellipse(CX, cy, rx, ry, fire_orange, 0.65 * core_k);
            cv.ellipse(CX, cy, rx * 0.6, ry * 0.62, core_white, 0.9 * core_k);
            cv.glow(CX, cy, 24.0, 0.7 * core_k);
        }

        // 5. Embers & fire sparks bouncing on GROUND
        let mut sr = default_rng(seed + 73);
        let ground = Ground {
            y: GROUND,
            bounce: 0.45,
            slide: 0.7,
            rest: 8.0,
        };
        for i in 0..14 {
            let side = if i % 2 == 0 { -1.0 } else { 1.0 };
            let ang = -std::f64::consts::FRAC_PI_2 + side * sr.uniform(0.25, 0.95);
            let spd = sr.uniform(60.0, 120.0);
            let v0 = [ang.cos() * spd, ang.sin() * spd];
            let p0 = [CX + side * sr.uniform(1.0, 5.0), GROUND - 4.0];
            let (p, v, _) = mo::fly_ground(p0, v0, 200.0, 1.5, t, ground);
            let spark_a = (0.9 * (1.0 - span(ft, 6.0, 10.8))).max(0.0);
            if spark_a > 0.05 && p[0] > 3.0 && p[0] < (W as f64 - 3.0) {
                mo::spark(cv, p, v, 2.5, 6.5, core_white, fire_gold, spark_a, 0.3);
            }
        }

        Ok(())
    }
}

fn main() -> std::process::ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
