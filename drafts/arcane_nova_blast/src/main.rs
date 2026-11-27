//! 2D side-view Arcane Nova ground-impact explosion for Stickman War (Mage).
//! 96x96 px, 12 frames @ 16 fps (0.75s), one-shot, cyan/violet energy pillars + shards, medium glow.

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
        let mut sp = Spec::new("arcane_nova_blast", W, H, N, FPS);
        sp.pivot = [CX, GROUND];
        sp.view = "side".into();
        sp.glow = "medium".into();
        sp.clarity = "clear".into();
        sp.light_ramp = vec![
            "#0b0a24".into(),
            "#2a1c6e".into(),
            "#3878e8".into(),
            "#64e2ff".into(),
            "#f0fcff".into(),
        ];
        sp.ramp = vec![
            "#1c1438".into(),
            "#3c2278".into(),
            "#2b5cd6".into(),
            "#38b6ff".into(),
            "#8ef2ff".into(),
            "#f4feff".into(),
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

        let void_violet = hex("#2d1b5c");
        let arcane_blue = hex("#2e6ef0");
        let mana_cyan = hex("#4ce0ff");
        let core_white = hex("#f2feff");

        let end_fade = 1.0 - span(ft, 8.0, 11.2);

        // 1. Frame 0..1: Implosion pinch -> sudden ground flash
        if f <= 2 {
            let k = 1.0 - span(ft, 0.5, 2.2);
            cv.ellipse(CX, GROUND - 4.0, 18.0 * k + 4.0, 5.0 * k + 2.0, mana_cyan, 0.85 * k);
            cv.ellipse(CX, GROUND - 4.0, 10.0 * k + 2.0, 3.0 * k + 1.0, core_white, 0.95 * k);
            cv.glow(CX, GROUND - 4.0, 14.0, 0.75 * k);
        }

        // 2. Side-view twin ground shockwaves (flat ellipses racing outward)
        if f >= 1 && f <= 8 {
            let st = span(ft, 1.0, 8.0);
            let rx = 8.0 + 34.0 * ease_out(st);
            let ry = (5.0 - 2.5 * st).max(1.5);
            let sa = 0.78 * (1.0 - st);
            cv.ellipse(CX, GROUND - 1.5, rx, ry, arcane_blue, sa * 0.65);
            cv.ellipse(CX, GROUND - 1.5, rx * 0.72, ry * 0.65, mana_cyan, sa * 0.85);
            cv.glow_flat(CX, GROUND - 2.0, rx * 0.8, 0.35 * (1.0 - st), 0.3);
        }

        // 3. Sharp upward arcane energy spikes/blades erupting in a fan (2D side-view)
        let mut r = default_rng(seed + 31);
        for i in 0..7 {
            let spread = (i as f64 - 3.0) / 3.0; // -1.0 .. +1.0
            let tilt = spread * 0.62 + r.uniform(-0.08, 0.08);
            let max_len = (58.0 - 16.0 * spread.abs()) * r.uniform(0.85, 1.1);
            let grow = ease_out(span(ft, 0.5, 4.0));
            let shrink = 1.0 - span(ft, 5.5, 10.8);
            let len = max_len * grow * (0.4 + 0.6 * shrink);
            let base_w = (5.5 - 1.5 * spread.abs()) * shrink.max(0.15);

            let bx = CX + spread * 8.0;
            let by = GROUND - 2.0;
            let tx = bx + tilt.sin() * len;
            let ty = by - tilt.cos() * len;

            let col = if f <= 2 {
                core_white
            } else if f <= 5 {
                if i % 2 == 0 { mana_cyan } else { arcane_blue }
            } else if f <= 8 {
                if i % 2 == 0 { arcane_blue } else { void_violet }
            } else {
                void_violet
            };

            let alpha = if f == 11 {
                if i == 3 { 0.14 } else { 0.0 }
            } else {
                (0.85 * shrink) * end_fade
            };

            if alpha > 0.02 && len > 2.0 {
                let spike = [
                    [bx - base_w, by],
                    [bx + base_w, by],
                    [tx, ty],
                ];
                cv.poly(&spike, col, alpha.max(0.0));
                if f <= 5 {
                    let inner = [
                        [bx - base_w * 0.4, by],
                        [bx + base_w * 0.4, by],
                        [bx + tilt.sin() * len * 0.72, by - tilt.cos() * len * 0.72],
                    ];
                    cv.poly(&inner, core_white, (alpha * 0.85).max(0.0));
                }
            }
        }

        // 4. Floating arcane motes & sparks bouncing on GROUND
        let mut sr = default_rng(seed + 73);
        let ground = Ground {
            y: GROUND,
            bounce: 0.45,
            slide: 0.7,
            rest: 8.0,
        };
        for i in 0..16 {
            let side = if i % 2 == 0 { -1.0 } else { 1.0 };
            let ang = -std::f64::consts::FRAC_PI_2 + side * sr.uniform(0.25, 0.95);
            let spd = sr.uniform(60.0, 125.0);
            let v0 = [ang.cos() * spd, ang.sin() * spd];
            let p0 = [CX + side * sr.uniform(1.0, 5.0), GROUND - 4.0];
            let (p, v, _) = mo::fly_ground(p0, v0, 200.0, 1.5, t, ground);
            let spark_a = (0.9 * (1.0 - span(ft, 6.0, 10.8))).max(0.0);
            if spark_a > 0.05 && p[0] > 3.0 && p[0] < (W as f64 - 3.0) {
                mo::spark(cv, p, v, 2.5, 6.5, core_white, mana_cyan, spark_a, 0.3);
            }
        }

        Ok(())
    }
}

fn main() -> std::process::ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
