// Shared Animated Menu Backdrop Controller (Home, Stage Select, Pack Select)
// Smooth GPU-accelerated horizontal camera pan + seamless crossfade alternation
// between Midnight Citadel and Golden Dawn Warfront, layered with 640x360 Hi-Bit FX.

export const MENU_SCENES = Object.freeze([
  Object.freeze({
    id: 'midnight',
    label: 'Midnight Citadel',
    src: './assets/ui/home_bg_midnight.png',
    panStart: -4.8,
    panEnd: 4.8,
    panYStart: -0.7,
    panYEnd: 0.9,
  }),
  Object.freeze({
    id: 'golden_dawn',
    label: 'Golden Dawn Warfront',
    src: './assets/ui/home_bg_golden_dawn.png',
    panStart: 4.8,
    panEnd: -4.8,
    panYStart: 0.8,
    panYEnd: -0.8,
  }),
]);

export const SCENE_CYCLE_SEC = 10.0;
export const SCENE_FADE_SEC = 1.8;
export const BASE_SCALE = 1.15;
export const ZOOM_DRIFT = 0.032;

function clamp01(v) {
  return v < 0 ? 0 : v > 1 ? 1 : v;
}

function smoothstep(t) {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
}

/**
 * Pure deterministic calculation of slide opacities and GPU transform values
 * for any elapsed menu time in seconds.
 */
export function computeBackdropState(elapsedSeconds, scenes = MENU_SCENES) {
  const count = scenes.length;
  const safeT = Number.isFinite(elapsedSeconds) && elapsedSeconds >= 0 ? elapsedSeconds : 0;
  const totalCycle = count * SCENE_CYCLE_SEC;
  const cyclePos = safeT % totalCycle;
  const activeIndex = Math.floor(cyclePos / SCENE_CYCLE_SEC) % count;
  const nextIndex = (activeIndex + 1) % count;
  const localT = cyclePos - activeIndex * SCENE_CYCLE_SEC;

  const holdDur = Math.max(0.001, SCENE_CYCLE_SEC - SCENE_FADE_SEC);
  const fadeRaw = localT > holdDur ? (localT - holdDur) / SCENE_FADE_SEC : 0;
  const fadeWeight = smoothstep(fadeRaw);

  const visibleSpan = SCENE_CYCLE_SEC + SCENE_FADE_SEC;
  const layers = scenes.map((scene, idx) => {
    let opacity = 0;
    let progress = 0;

    if (idx === activeIndex) {
      opacity = 1 - fadeWeight;
      // Active scene already traveled SCENE_FADE_SEC while fading in previously
      progress = clamp01((localT + SCENE_FADE_SEC) / visibleSpan);
    } else if (idx === nextIndex && fadeWeight > 0) {
      opacity = fadeWeight;
      // Incoming scene starts gliding right as it begins fading in
      progress = clamp01((localT - holdDur) / visibleSpan);
    }

    const panX = scene.panStart + (scene.panEnd - scene.panStart) * progress;
    const panY = scene.panYStart + (scene.panYEnd - scene.panYStart) * progress;
    const scale = BASE_SCALE + ZOOM_DRIFT * progress;

    return {
      id: scene.id,
      opacity,
      progress,
      panX,
      panY,
      scale,
    };
  });

  return {
    activeIndex,
    nextIndex,
    fadeWeight,
    layers,
  };
}

function createInitialParticles() {
  const midnightSparks = [];
  const brazierAnchors = [168, 192, 464, 488];
  for (let i = 0; i < 28; i++) {
    const anchor = brazierAnchors[i % brazierAnchors.length];
    midnightSparks.push({
      anchor,
      x: anchor + ((i * 19) % 24) - 12,
      y: 256 - ((i * 13) % 88),
      vx: ((i % 5) - 2) * 3.6,
      vy: 14 + (i % 6) * 4.2,
      phase: i * 0.73,
      size: i % 4 === 0 ? 2 : 1,
    });
  }

  const dawnEmbers = [];
  for (let i = 0; i < 42; i++) {
    dawnEmbers.push({
      x: (i * 47) % 640,
      y: (i * 31) % 360,
      vx: 34 + (i % 7) * 9,
      vy: -(16 + (i % 5) * 6),
      size: i % 5 === 0 ? 2 : 1,
      bright: i % 3 !== 0,
    });
  }

  const mistBands = [
    { x: 0, y: 274, w: 220, h: 16, speed: 12, alpha: 0.11 },
    { x: 260, y: 298, w: 260, h: 18, speed: 17, alpha: 0.13 },
    { x: 470, y: 262, w: 190, h: 12, speed: 9, alpha: 0.09 },
  ];

  return { midnightSparks, dawnEmbers, mistBands };
}

export const PAGE_SCENES = Object.freeze([
  Object.freeze({ id: 'frost', label: 'Frost Moon Bastion', src: './assets/ui/page_bg_01_frost.png' }),
  Object.freeze({ id: 'volcanic', label: 'Volcanic Magma Citadel', src: './assets/ui/page_bg_02_volcanic.png' }),
  Object.freeze({ id: 'sylvan', label: 'Sylvan Emerald Sanctuary', src: './assets/ui/page_bg_03_sylvan.png' }),
  Object.freeze({ id: 'dusk', label: 'Crimson Dusk Warfront', src: './assets/ui/page_bg_04_dusk.png' }),
]);

export const PAGE_CYCLE_SEC = 10.0;
export const PAGE_FADE_SEC = 1.8;

/**
 * Pure deterministic calculation for the full-viewport outer page backdrop:
 * holds each scene cleanly while crossfading smoothly every 10 seconds with a gentle
 * breathing scale (1.01 -> 1.045) so outer framing landmarks stay pinned to the edges.
 */
export function computePageBackdropState(elapsedSeconds, scenes = PAGE_SCENES) {
  const count = scenes.length;
  const safeT = Number.isFinite(elapsedSeconds) && elapsedSeconds >= 0 ? elapsedSeconds : 0;
  const totalCycle = count * PAGE_CYCLE_SEC;
  const cyclePos = safeT % totalCycle;
  const activeIndex = Math.floor(cyclePos / PAGE_CYCLE_SEC) % count;
  const nextIndex = (activeIndex + 1) % count;
  const localT = cyclePos - activeIndex * PAGE_CYCLE_SEC;

  const holdDur = Math.max(0.001, PAGE_CYCLE_SEC - PAGE_FADE_SEC);
  const fadeRaw = localT > holdDur ? (localT - holdDur) / PAGE_FADE_SEC : 0;
  const fadeWeight = smoothstep(fadeRaw);
  const visibleSpan = PAGE_CYCLE_SEC + PAGE_FADE_SEC;

  const layers = scenes.map((scene, idx) => {
    let opacity = 0;
    let progress = 0;
    if (idx === activeIndex) {
      opacity = 1 - fadeWeight;
      progress = clamp01((localT + PAGE_FADE_SEC) / visibleSpan);
    } else if (idx === nextIndex && fadeWeight > 0) {
      opacity = fadeWeight;
      progress = clamp01((localT - holdDur) / visibleSpan);
    }
    const scale = 1.01 + 0.035 * progress;
    return { id: scene.id, opacity, progress, scale };
  });

  return { activeIndex, nextIndex, fadeWeight, layers };
}

export function createPageBackdrop({ rootEl }) {
  const slideEls = rootEl ? Array.from(rootEl.querySelectorAll('[data-page-scene]')) : [];
  let elapsed = 0;

  function apply(state) {
    for (let i = 0; i < slideEls.length; i++) {
      const el = slideEls[i];
      const layer = state.layers[i];
      if (!layer) continue;
      el.style.opacity = layer.opacity.toFixed(4);
      el.style.transform = `scale(${layer.scale.toFixed(4)})`;
    }
  }

  function update(dt = 0) {
    elapsed += Math.max(0, Math.min(dt, 0.1));
    const state = computePageBackdropState(elapsed);
    apply(state);
    return state;
  }

  apply(computePageBackdropState(0));
  return {
    update,
    get elapsed() { return elapsed; },
  };
}

export function createMenuBackdrop({ rootEl, fxCanvas }) {
  const slideEls = rootEl ? Array.from(rootEl.querySelectorAll('[data-bg-scene]')) : [];
  const ctx = fxCanvas ? fxCanvas.getContext('2d') : null;
  const fxW = fxCanvas ? fxCanvas.width : 640;
  const fxH = fxCanvas ? fxCanvas.height : 360;

  let elapsed = 0;
  let visible = true;
  let dimmed = false;
  const particles = createInitialParticles();

  function applySlideTransforms(state) {
    for (let i = 0; i < slideEls.length; i++) {
      const el = slideEls[i];
      const layer = state.layers[i];
      if (!layer) continue;
      el.style.opacity = layer.opacity.toFixed(4);
      el.style.transform = `translate3d(${layer.panX.toFixed(3)}%, ${layer.panY.toFixed(3)}%, 0) scale(${layer.scale.toFixed(4)})`;
    }
  }

  function stepParticles(dt) {
    for (const s of particles.midnightSparks) {
      s.phase += dt * 2.4;
      s.x += (s.vx + Math.sin(s.phase) * 6) * dt;
      s.y -= s.vy * dt;
      if (s.y < 146) {
        s.y = 262 + (Math.sin(s.phase * 3) * 4);
        s.x = s.anchor + Math.cos(s.phase * 2.1) * 9;
      }
    }
    for (const e of particles.dawnEmbers) {
      e.x += e.vx * dt;
      e.y += e.vy * dt;
      if (e.x > fxW + 12) e.x -= fxW + 24;
      if (e.y < -12) {
        e.y += fxH + 24;
        e.x = (e.x + 113) % fxW;
      }
    }
    for (const m of particles.mistBands) {
      m.x = (m.x + m.speed * dt) % (fxW + m.w);
    }
  }

  function renderFx(state) {
    if (!ctx) return;
    ctx.clearRect(0, 0, fxW, fxH);
    ctx.imageSmoothingEnabled = false;

    const midLayer = state.layers[0];
    const dawnLayer = state.layers[1];
    const midAlpha = midLayer ? midLayer.opacity : 0;
    const dawnAlpha = dawnLayer ? dawnLayer.opacity : 0;

    // 1. Midnight Citadel FX: flickering brazier glow + embers + bridge mist
    if (midAlpha > 0.015) {
      const panShiftX = (midLayer.panX / 100) * fxW;
      const panShiftY = (midLayer.panY / 100) * fxH;
      const flicker = 0.86 + Math.sin(elapsed * 9.5) * 0.08 + Math.sin(elapsed * 15.2) * 0.06;

      // Cool moonlight valley mist drifting under bridge arches
      for (const m of particles.mistBands) {
        const mx = Math.round(m.x - m.w);
        ctx.fillStyle = `rgba(138, 178, 224, ${(m.alpha * midAlpha).toFixed(3)})`;
        ctx.fillRect(mx, Math.round(m.y + panShiftY), m.w, m.h);
        ctx.fillRect(mx + 22, Math.round(m.y + panShiftY - 4), m.w - 44, 4);
      }

      // 4 warm brazier halos locked to camera pan
      const braziers = [
        [167, 258],
        [185, 251],
        [466, 251],
        [485, 259],
      ];
      for (let i = 0; i < braziers.length; i++) {
        const [bx0, by0] = braziers[i];
        const bx = Math.round((bx0 - fxW / 2) * midLayer.scale + fxW / 2 + panShiftX);
        const by = Math.round((by0 - fxH / 2) * midLayer.scale + fxH / 2 + panShiftY);
        const localPulse = flicker + Math.sin(elapsed * 11 + i * 1.9) * 0.07;
        const r = Math.round(22 * localPulse);
        const g = ctx.createRadialGradient(bx, by, 2, bx, by, r);
        g.addColorStop(0, `rgba(255, 214, 118, ${(0.28 * midAlpha).toFixed(3)})`);
        g.addColorStop(0.55, `rgba(255, 134, 48, ${(0.12 * midAlpha).toFixed(3)})`);
        g.addColorStop(1, 'rgba(255, 120, 30, 0)');
        ctx.fillStyle = g;
        ctx.fillRect(bx - r, by - r, r * 2, r * 2);
      }

      // Rising brazier fire sparks
      for (const s of particles.midnightSparks) {
        const sx = Math.round((s.x - fxW / 2) * midLayer.scale + fxW / 2 + panShiftX);
        const sy = Math.round((s.y - fxH / 2) * midLayer.scale + fxH / 2 + panShiftY);
        const fade = clamp01((s.y - 146) / 110);
        const alpha = (0.85 * fade * midAlpha).toFixed(3);
        ctx.fillStyle = s.size > 1 ? `rgba(255, 224, 130, ${alpha})` : `rgba(255, 152, 68, ${alpha})`;
        ctx.fillRect(sx, sy, s.size, s.size);
      }
    }

    // 2. Golden Dawn Warfront FX: horizon sun pulse + wind-swept battle embers & warm smoke
    if (dawnAlpha > 0.015) {
      const panShiftX = (dawnLayer.panX / 100) * fxW;
      const panShiftY = (dawnLayer.panY / 100) * fxH;
      const sunPulse = 0.92 + Math.sin(elapsed * 2.1) * 0.08;
      const sunX = Math.round(fxW * 0.5 + panShiftX);
      const sunY = Math.round(fxH * 0.6 + panShiftY);
      const sunR = Math.round(118 * sunPulse);
      const sg = ctx.createRadialGradient(sunX, sunY, 10, sunX, sunY, sunR);
      sg.addColorStop(0, `rgba(255, 244, 186, ${(0.20 * dawnAlpha).toFixed(3)})`);
      sg.addColorStop(0.5, `rgba(255, 162, 62, ${(0.10 * dawnAlpha).toFixed(3)})`);
      sg.addColorStop(1, 'rgba(255, 120, 32, 0)');
      ctx.fillStyle = sg;
      ctx.fillRect(sunX - sunR, sunY - sunR, sunR * 2, sunR * 2);

      // Diagonal wind-swept golden embers & dark battle ash
      for (const e of particles.dawnEmbers) {
        const a = (e.bright ? 0.82 : 0.42) * dawnAlpha;
        ctx.fillStyle = e.bright
          ? `rgba(255, 214, 114, ${a.toFixed(3)})`
          : `rgba(54, 26, 16, ${a.toFixed(3)})`;
        ctx.fillRect(Math.round(e.x), Math.round(e.y), e.size, e.size);
        if (e.bright && e.size > 1) {
          ctx.fillStyle = `rgba(255, 138, 52, ${(a * 0.5).toFixed(3)})`;
          ctx.fillRect(Math.round(e.x) - 2, Math.round(e.y) + 1, 2, 1);
        }
      }
    }
  }

  function setScreen(screenName) {
    visible = screenName !== 'battle';
    dimmed = screenName === 'stages' || screenName === 'packs';
    if (rootEl) {
      rootEl.classList.toggle('hidden', !visible);
      rootEl.dataset.dim = dimmed ? 'true' : 'false';
      rootEl.dataset.screen = screenName;
    }
  }

  function update(dt = 0) {
    if (!visible) return null;
    elapsed += Math.max(0, Math.min(dt, 0.1));
    stepParticles(Math.max(0, Math.min(dt, 0.1)));
    const state = computeBackdropState(elapsed);
    applySlideTransforms(state);
    renderFx(state);
    return state;
  }

  // Initial paint on startup
  const initialState = computeBackdropState(0);
  applySlideTransforms(initialState);
  renderFx(initialState);

  return {
    setScreen,
    update,
    get isVisible() { return visible; },
    get isDimmed() { return dimmed; },
    get elapsed() { return elapsed; },
  };
}
