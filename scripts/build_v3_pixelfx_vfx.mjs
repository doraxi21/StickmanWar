#!/usr/bin/env node
/**
 * Build v3 VFX sprite sheets and metadata directly from .beanfx/pixelfx (JS library).
 * Outputs transparent horizontal PNG strips + meta.json into animation/test/v3/vfx/<name>/.
 *
 * Effects built (distinct, zero reuse of Mage's old small-explosion):
 *  - mushroom_explosion: custom thick X-stem mushroom cloud built on pixelfx core/explosions/_lib
 *  - ice_spikes:         pixelfx ice/ice-spikes
 *  - lightning_strike:   pixelfx lightning/lightning-strike
 *  - statue_shield:      pixelfx holy/divine-shield (Player golden/cyan + Enemy crimson/violet)
 *  - chest_open:         pixelfx pickups/chest-open (Supply Drop capture burst)
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";

const ROOT = resolve(".");
const PIXELFX = join(ROOT, ".beanfx", "pixelfx");
const OUT_ROOT = join(ROOT, "animation", "test", "v3", "vfx");

const { loadEffect, renderFrames, save } = await import(
  pathToFileURL(join(PIXELFX, "tools", "lib", "fxlib.mjs")).href
);
const { encodePNG } = await import(
  pathToFileURL(join(PIXELFX, "tools", "lib", "png.mjs")).href
);
const core = await import(pathToFileURL(join(PIXELFX, "src", "core", "index.js")).href);
const lib = await import(pathToFileURL(join(PIXELFX, "src", "fx", "explosions", "_lib.js")).href);

const { Particles, Lights, P, PF, Rng, fit, band, clamp, smooth, ease, TAU, WHITE, hex, mix } = core;
const { fireRamp, drawPs, draft, cull, fadeEdges, pool, haze, Plume, Column, lobe } = lib;

class FlaredXColumn extends Column {
  draw(p, top, FR, SM, fire, glow) {
    const o = this.o, L = Math.max(10, -top);
    const list = [...this.lobes].sort((a, b) => a.y - b.y);
    for (const b of list) {
      const u = clamp(-b.y / L);
      const foot = Math.pow(1 - u, 2.1);
      const crown = Math.pow(u, 2.2);
      const w = o.w + o.foot * foot + (o.crown ?? 48) * crown;
      const x = b.x * w * 0.55 + Math.sin(this.t * 1.7 + b.ph + u * 3) * o.sway * u;
      const r = b.s * (0.85 + 0.55 * foot + 0.45 * crown) * Math.min(1, b.a * 1.5);
      const end = 1 - smooth(0.88, 1, u);
      lobe(
        p, x, b.y - r * 0.25 * foot, r, FR, SM,
        clamp(fire * (1.15 - u * 0.75)),
        glow * smooth(0.45, 1, u),
        Math.min(1, b.a) * end * 0.94,
        0, u > 0.55 ? 0 : 1, o.style
      );
    }
  }
}

function buildMushroomXEffect() {
  const CAP = ["#a8968f", "#827370", "#615458", "#41373f", "#271f27"].map(hex);
  const FLASH = 0.05, LIFT = 0.07;
  const meta = {
    name: "Mushroom X-Stem",
    size: [360, 280],
    origin: [180, 250],
    duration: 5.2,
    loop: false,
    fps: 30,
    bg: "none",
    options: {
      palette: ["#4a1712", "#c9281f", "#f2561d", "#ff8a2a", "#ffc23d", "#ffe26b", "#fff3a6", "#ffffff"],
      dust: "#8a7466",
      seed: 5,
    },
  };
  const create = (o) => {
    const F = fit(o.palette, 8), FR = fireRamp(F), R = new Rng(o.seed), floor = () => 0, dust = hex(o.dust);
    const DUST = [
      mix(dust, WHITE, 0.22), dust,
      mix(dust, hex("#3a3040"), 0.35),
      mix(dust, hex("#2a2330"), 0.6),
      mix(dust, hex("#1c1720"), 0.8),
    ];
    const [W, H] = meta.size, [OX, OY] = meta.origin;
    const X0 = -OX + 3, X1 = W - OX - 3, Y0 = -OY + 3, Y1 = H - OY - 3;
    const ps = new Particles({ rng: R, ground: floor, sparks: [F[6], F[5], F[3], F[2]] });
    const lights = new Lights();
    const plume = new Plume(R, {
      x: 0, y: -28, rise: 112, tau: 1.2, drift: 3, tube: [18, 31], ring: [8, 54], grow: 1.15, n: 56,
      size: [11, 16.5], swell: 0.45, spin: 2.6, spinTau: 2.0, heat: 1.35, cool: 0.56, under: 0.65,
      tilt: 0.16, squash: 0.52, fade: [3.6, 4.9], spread: 22, style: 1, inner: true, hollow: true, fray: [2.6, 1.5, 4.4],
    });
    const column = new FlaredXColumn(R, {
      w: 18, foot: 64, crown: 48, speed: 120, size: [8.5, 12.5], n: 120, sway: 1.6, style: 1,
    });
    const top = () => { const S = plume.shape(); return S.y + S.tube * 0.32; };
    let t = 0, boomed = false;
    const boom = () => {
      lights.add(0, -52, 155, F[4], 0.75, 1.35);
      for (let i = 0; i < 36; i++) {
        const a = R.range(-Math.PI, 0), d = R.range(6, 28), sp = R.range(45, 175);
        ps.spawn(P.FIRE, Math.cos(a) * d, -20 + Math.sin(a) * d, Math.cos(a) * sp, Math.sin(a) * sp * 0.7 - 30, R.range(0.55, 1.0), 0, R.range(8, 14), 0, R.chance(0.5) ? PF.SMOKES | PF.BIG : 0);
      }
      for (let i = 0; i < 95; i++) {
        const a = R.range(-Math.PI - 0.3, 0.3), sp = R.range(180, 390);
        ps.spawn(P.SPARK, Math.cos(a) * 18, -22 + Math.sin(a) * 18, Math.cos(a) * sp, Math.sin(a) * sp - 55, R.range(0.3, 0.75));
      }
      for (let i = 0; i < 120; i++) {
        const slow = i >= 85, a = R.range(0, TAU), c = Math.cos(a), s = Math.sin(a);
        const sp = slow ? R.range(85, 165) : R.range(195, 360);
        ps.spawn(P.SMOKE, c * 18, s * 16 * 0.16 - R.range(2, 6), c * sp, s * sp * (s > 0 ? 0.06 : 0.16) - R.range(0, slow ? 8 : 4), R.range(1.6, 2.7), dust, slow ? R.range(9, 13) : R.range(6, 10), R.range(0.05, 0.2));
      }
    };
    return {
      update(dt) {
        t += dt;
        if (!boomed && t >= LIFT) (boomed = true), boom();
        if (t >= LIFT) plume.update(dt);
        const S = plume.shape();
        column.update(dt, top(), t > 0.15 && t < 3.0 ? 1 : 0);
        draft(ps, dt, { x: 0, top: S.y + S.tube * 0.3, w: 18, up: 155, pull: 120, low: 18, reach: 165, k: 1 - smooth(2.7, 3.5, t) });
        ps.update(dt);
        cull(ps, X0, Y0, X1, Y1);
        fadeEdges(ps, X0, X1, 28, Y1);
        lights.update(dt);
      },
      drawBack(p) {
        if (t < FLASH) return;
        const S = plume.shape();
        const k = (t - LIFT) / 0.7;
        if (k > 0 && k < 1) band(p, 0, 0.5, 175 * ease.outCubic(k), 0.16, Math.max(1, 5 * (1 - k)), 1.15 - k, [DUST[2], DUST[0], F[5], F[7]], (g) => Math.sin(g) < 0);
        drawPs(p, ps, "back", FR);
        plume.draw(p, FR, CAP);
        const E = plume.ember(), gone = smooth(plume.o.fade[0], plume.o.fade[1] - 0.5, t - LIFT);
        if (gone < 1) {
          const hy = S.y + S.tube * 0.42, rx = S.ring * 0.75 + 6, ry = S.tube * 0.3 + 2;
          haze(p, 0, hy, rx, ry, (d) => (d < 0.55 * E ? mix(CAP[4], FR[d < 0.3 * E ? 5 : 6], 0.78 * E) : CAP[4]), (d) => (d < 0.6 ? 0.8 : d < 0.85 ? 0.5 : 0.22) * (1 - gone));
        }
        column.draw(p, top(), FR, DUST, clamp(1 - t / 1.5), E * 0.85);
        pool(p, 0, 1, 140, 16, F[3], 0.35 * plume.hot());
      },
      draw(p) {
        if (t < FLASH) return p.circle(0, -34, 58, WHITE);
        const k = (t - LIFT) / 0.7;
        if (k > 0 && k < 1) band(p, 0, 0.5, 175 * ease.outCubic(k), 0.16, Math.max(1, 5 * (1 - k)), 1.15 - k, [DUST[2], DUST[0], F[5], F[7]], (g) => Math.sin(g) >= 0);
        drawPs(p, ps, "front", FR);
        lights.draw(p);
      },
    };
  };
  return { id: "custom/mushroom-x", meta, mod: { meta, create } };
}

/**
 * Sample N evenly distributed frames from rendered result `r` into a clean horizontal strip PNG + meta.json.
 * Optionally downscale by integer or exact target size via nearest-neighbor to stay crisp pixel-art.
 */
function exportStrip(outName, fxObj, r, { sampleCount, playFps, loop = false, startRatio = 0, endRatio = 1, fileName = "sheet.png", extraMeta = {} }) {
  const dir = join(OUT_ROOT, outName);
  mkdirSync(dir, { recursive: true });
  const iStart = Math.max(0, Math.floor(r.n * startRatio));
  const iEnd = Math.min(r.n - 1, Math.floor(r.n * endRatio));
  const span = Math.max(1, iEnd - iStart);
  const indices = [];
  for (let i = 0; i < sampleCount; i++) {
    const t = sampleCount === 1 ? 0 : i / (sampleCount - 1);
    indices.push(Math.min(r.n - 1, iStart + Math.round(t * span)));
  }

  const fw = r.w, fh = r.h;
  const sw = fw * indices.length, sh = fh;
  const rgba = new Uint8Array(sw * sh * 4);
  for (let idx = 0; idx < indices.length; idx++) {
    const src = r.frames[indices[idx]].clear;
    const ox = idx * fw;
    for (let y = 0; y < fh; y++) {
      const srcRow = y * fw * 4;
      const dstRow = (y * sw + ox) * 4;
      rgba.set(src.subarray(srcRow, srcRow + fw * 4), dstRow);
    }
  }
  save(join(dir, fileName), encodePNG(sw, sh, rgba));
  const meta = {
    source: fxObj.id,
    frame_w: fw,
    frame_h: fh,
    frames: indices.length,
    fps: playFps,
    loop,
    origin: r.origin ?? fxObj.meta.origin ?? [Math.round(fw / 2), fh - 16],
    ...extraMeta,
  };
  if (fileName === "sheet.png") {
    writeFileSync(join(dir, "meta.json"), JSON.stringify(meta, null, 2) + "\n", "utf8");
  }
  console.log(`[OK] ${outName}/${fileName}: ${fw}x${fh} x ${indices.length} frames (${playFps} fps)`);
}

async function main() {
  mkdirSync(OUT_ROOT, { recursive: true });

  // 1. Custom X-Stem Mushroom Explosion (trim final blank tail so impact feels punchy)
  const mushFx = buildMushroomXEffect();
  const mushR = renderFrames(mushFx, { bg: "none", actor: false });
  exportStrip("mushroom_explosion", mushFx, mushR, {
    sampleCount: 24,
    playFps: 14,
    startRatio: 0.0,
    endRatio: 0.90,
  });

  // 2. Ice Spikes (pixelfx ice/ice-spikes)
  const iceFx = await loadEffect("ice/ice-spikes");
  const iceR = renderFrames(iceFx, { bg: "none", actor: false });
  exportStrip("ice_spikes", iceFx, iceR, {
    sampleCount: 20,
    playFps: 15,
    startRatio: 0.05,
    endRatio: 0.85,
  });

  // 3. Sky Lightning Strike (pixelfx lightning/lightning-strike)
  const boltFx = await loadEffect("lightning/lightning-strike");
  const boltR = renderFrames(boltFx, { bg: "none", actor: false });
  exportStrip("lightning_strike", boltFx, boltR, {
    sampleCount: 20,
    playFps: 16,
    startRatio: 0.04,
    endRatio: 0.88,
  });

  // 4. Statue Shield 360° Dome (pixelfx holy/divine-shield) — Player cyan-blue + Enemy crimson
  const shieldFx = await loadEffect("holy/divine-shield");
  const shieldPlayerR = renderFrames(shieldFx, {
    bg: "none",
    actor: false,
    options: { palette: ["#1d4ed8", "#0284c7", "#38bdf8", "#bae6fd", "#ffffff"], radius: 33 },
  });
  exportStrip("statue_shield", shieldFx, shieldPlayerR, {
    sampleCount: 16,
    playFps: 12,
    loop: true,
    startRatio: 0.0,
    endRatio: 0.96,
    fileName: "sheet.png",
    extraMeta: { enemy_sheet: "sheet_enemy.png" },
  });
  const shieldEnemyR = renderFrames(shieldFx, {
    bg: "none",
    actor: false,
    options: { palette: ["#7f1d1d", "#dc2626", "#f87171", "#fecaca", "#ffffff"], radius: 33 },
  });
  exportStrip("statue_shield", shieldFx, shieldEnemyR, {
    sampleCount: 16,
    playFps: 12,
    loop: true,
    startRatio: 0.0,
    endRatio: 0.96,
    fileName: "sheet_enemy.png",
  });

  // 5. Supply Crate Capture Burst (pixelfx pickups/chest-open)
  const chestFx = await loadEffect("pickups/chest-open");
  const chestR = renderFrames(chestFx, { bg: "none", actor: false });
  exportStrip("chest_open", chestFx, chestR, {
    sampleCount: 18,
    playFps: 14,
    startRatio: 0.14,
    endRatio: 0.82,
  });
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
