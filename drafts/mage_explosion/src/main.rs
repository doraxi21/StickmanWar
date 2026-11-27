//! 2D side-view mushroom-cloud explosion matching reference silhouette.
//! 96x96 px, 12 frames @ 16 fps (0.75s), one-shot, soft translucent fire & smoke, medium glow.

use beanfx::dr::{self, ease_out, hex, span, Canvas, Effect, Layer, Spec};
use beanfx::mo::{self, Ground};
use beanfx::rng::default_rng;

const W: usize = 96;
const H: usize = 96;
const N: usize = 12;
const FPS: f64 = 16.0;
const CX: f64 = 48.0;
const GROUND: f64 = 83.0;

struct Fx;

impl Effect for Fx {
    fn spec(&self) -> Spec {
        let mut sp = Spec::new("mage_explosion", W, H, N, FPS);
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
        let rise_t = ease_out(span(ft, 0.0, 5.5));
        let cap_y = GROUND - 12.0 - 38.0 * rise_t;

        // 1. Wide ground fire/dust base (flat along GROUND)
        if f <= 9 {
            let base_t = ease_out(span(ft, 0.0, 3.5));
            let base_fade = 1.0 - span(ft, 5.5, 9.2);
            let rx = 12.0 + 22.0 * base_t;
            let ry = 4.2;
            let col_outer = if f <= 4 { fire_orange } else if f <= 7 { fire_red } else { smoke_warm };
            cv.ellipse(CX, GROUND - 2.0, rx, ry, col_outer, 0.55 * base_fade);
            if f <= 6 {
                cv.ellipse(CX, GROUND - 2.0, rx * 0.65, ry * 0.7, fire_gold, 0.75 * base_fade);
                cv.ellipse(CX, GROUND - 2.0, rx * 0.35, ry * 0.5, core_white, 0.85 * base_fade);
                cv.glow_flat(CX, GROUND - 2.5, rx * 0.85, 0.35 * base_fade, 0.35);
            }
        }

        // 2. Smooth flared stem (wide flared base tapering to waist, no stacked-circle bumps)
        if f >= 1 && f <= 10 {
            let stem_a = (0.82 * (1.0 - span(ft, 6.5, 10.2))).max(0.0);
            let stem_col = if f <= 3 { fire_gold } else if f <= 6 { fire_orange } else { smoke_warm };
            let top_y = cap_y + 6.0;
            let bot_y = GROUND - 2.0;
            let mid_y = top_y + (bot_y - top_y) * 0.45;
            let flare = 1.0 + 0.25 * span(ft, 2.0, 8.0);
            let w_top = 8.5 * flare;
            let w_mid = 5.5 * flare;
            let w_bot = 19.0 * flare;

            let stem_poly = [
                [CX - w_top, top_y],
                [CX + w_top, top_y],
                [CX + w_mid, mid_y],
                [CX + w_bot, bot_y],
                [CX - w_bot, bot_y],
                [CX - w_mid, mid_y],
            ];
            cv.poly(&stem_poly, stem_col, stem_a * 0.9);
        }

        // 3. Mushroom cap (broad dome with ruffled outer edge and bright inner core)
        let mut r = default_rng(seed + 19);
        let cap_grow = 0.45 + 0.65 * ease_out(span(ft, 0.0, 4.5));
        for i in 0..18 {
            let ang = (i as f64 / 18.0) * std::f64::consts::TAU;
            let dx = ang.cos() * r.uniform(4.0, 16.0) * cap_grow;
            let dy = ang.sin() * r.uniform(2.5, 8.5) * cap_grow - 2.0;
            let rad_x = r.uniform(6.5, 10.5) * cap_grow;
            let rad_y = rad_x * 0.72;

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
            let rx = if f == 11 { rad_x * 0.35 } else { rad_x };
            let ry = if f == 11 { rad_y * 0.35 } else { rad_y };

            if alpha > 0.02 {
                cv.ellipse(CX + dx, cap_y + dy, rx, ry, col, alpha.max(0.0));
            }
        }

        // 4. Bright incandescent core in the mushroom cap
        if f <= 5 {
            let core_k = 1.0 - span(ft, 1.5, 5.2);
            let rx = 11.0 + 7.0 * cap_grow;
            let ry = 7.0 + 4.0 * cap_grow;
            cv.ellipse(CX, cap_y - 1.0, rx, ry, fire_gold, 0.7 * core_k);
            cv.ellipse(CX, cap_y - 1.0, rx * 0.65, ry * 0.65, core_white, 0.9 * core_k);
            cv.glow(CX, cap_y - 1.0, 26.0, 0.75 * core_k);
        }

        // 5. Arcing sparks spraying outward from the stem/base (kept inside 96x96 bounds)
        let mut sr = default_rng(seed + 47);
        let ground = Ground {
            y: GROUND,
            bounce: 0.35,
            slide: 0.65,
            rest: 8.0,
        };
        for i in 0..14 {
            let side = if i % 2 == 0 { -1.0 } else { 1.0 };
            let ang = -std::f64::consts::FRAC_PI_2 + side * sr.uniform(0.45, 0.95);
            let spd = sr.uniform(55.0, 110.0);
            let v0 = [ang.cos() * spd, ang.sin() * spd];
            let p0 = [CX + side * sr.uniform(2.0, 6.0), GROUND - 6.0];
            let (p, v, _) = mo::fly_ground(p0, v0, 210.0, 1.6, t, ground);
            let spark_a = (0.85 * (1.0 - span(ft, 6.0, 10.5))).max(0.0);
            if spark_a > 0.05 && p[0] > 3.0 && p[0] < (W as f64 - 3.0) {
                mo::spark(cv, p, v, 2.4, 6.0, core_white, fire_gold, spark_a, 0.25);
            }
        }

        Ok(())
    }
}

fn main() -> std::process::ExitCode {
    dr::main(&Fx, env!("CARGO_MANIFEST_DIR"))
}
