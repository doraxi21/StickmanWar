import test from 'node:test';
import assert from 'node:assert/strict';

import {
  MENU_SCENES,
  PAGE_SCENES,
  PAGE_CYCLE_SEC,
  PAGE_FADE_SEC,
  SCENE_CYCLE_SEC,
  SCENE_FADE_SEC,
  computeBackdropState,
  computePageBackdropState,
  createMenuBackdrop,
  createPageBackdrop,
} from '../src/ui/menu_backdrop.js';

test('computeBackdropState cycles cleanly between Midnight Citadel and Golden Dawn with constant total opacity', () => {
  const total = MENU_SCENES.length * SCENE_CYCLE_SEC;
  for (let t = 0; t <= total * 2; t += 0.25) {
    const st = computeBackdropState(t);
    const opacitySum = st.layers.reduce((acc, l) => acc + l.opacity, 0);
    assert.ok(Math.abs(opacitySum - 1) < 1e-6, `opacity sum at t=${t} was ${opacitySum}`);
    for (const layer of st.layers) {
      assert.ok(layer.opacity >= 0 && layer.opacity <= 1);
      // Scale must always cover the pan shift so no blank border is ever exposed
      const maxEdgeMarginPct = ((layer.scale - 1) / 2) * 100;
      assert.ok(
        Math.abs(layer.panX) < maxEdgeMarginPct,
        `panX ${layer.panX}% exceeded overscan margin ${maxEdgeMarginPct}% at t=${t}`
      );
      assert.ok(
        Math.abs(layer.panY) < maxEdgeMarginPct,
        `panY ${layer.panY}% exceeded overscan margin ${maxEdgeMarginPct}% at t=${t}`
      );
    }
  }
});

test('computeBackdropState holds scene 0, crossfades smoothly, then holds scene 1', () => {
  const s0 = computeBackdropState(2.0);
  assert.equal(s0.activeIndex, 0);
  assert.equal(s0.fadeWeight, 0);
  assert.equal(s0.layers[0].opacity, 1);
  assert.equal(s0.layers[1].opacity, 0);

  const midFade = computeBackdropState(SCENE_CYCLE_SEC - SCENE_FADE_SEC / 2);
  assert.equal(midFade.activeIndex, 0);
  assert.equal(midFade.nextIndex, 1);
  assert.ok(Math.abs(midFade.fadeWeight - 0.5) < 1e-6);
  assert.ok(Math.abs(midFade.layers[0].opacity - 0.5) < 1e-6);
  assert.ok(Math.abs(midFade.layers[1].opacity - 0.5) < 1e-6);

  const s1 = computeBackdropState(SCENE_CYCLE_SEC + 2.0);
  assert.equal(s1.activeIndex, 1);
  assert.equal(s1.fadeWeight, 0);
  assert.equal(s1.layers[0].opacity, 0);
  assert.equal(s1.layers[1].opacity, 1);
});

test('createMenuBackdrop toggles visibility and dimming across Home, Stages, Packs, and Battle', () => {
  const slide0 = { style: {} };
  const slide1 = { style: {} };
  const classes = new Set();
  const rootEl = {
    dataset: {},
    classList: {
      toggle(cls, force) {
        if (force) classes.add(cls);
        else classes.delete(cls);
      },
    },
    querySelectorAll() {
      return [slide0, slide1];
    },
  };

  const backdrop = createMenuBackdrop({ rootEl, fxCanvas: null });
  backdrop.setScreen('home');
  assert.equal(backdrop.isVisible, true);
  assert.equal(backdrop.isDimmed, false);
  assert.equal(rootEl.dataset.dim, 'false');
  assert.equal(classes.has('hidden'), false);

  backdrop.setScreen('stages');
  assert.equal(backdrop.isVisible, true);
  assert.equal(backdrop.isDimmed, true);
  assert.equal(rootEl.dataset.dim, 'true');
  assert.equal(classes.has('hidden'), false);

  backdrop.setScreen('packs');
  assert.equal(backdrop.isVisible, true);
  assert.equal(backdrop.isDimmed, true);
  assert.equal(rootEl.dataset.dim, 'true');

  const stBeforeBattle = backdrop.update(0.5);
  assert.ok(stBeforeBattle !== null);
  assert.match(slide0.style.transform, /^translate3d\(/);

  backdrop.setScreen('battle');
  assert.equal(backdrop.isVisible, false);
  assert.equal(classes.has('hidden'), true);
  assert.equal(backdrop.update(0.5), null);
});

test('computePageBackdropState cycles smoothly across all 4 outer realms every 10 seconds with unit total opacity', () => {
  assert.equal(PAGE_SCENES.length, 4);
  assert.equal(PAGE_CYCLE_SEC, 10.0);
  const total = PAGE_SCENES.length * PAGE_CYCLE_SEC;
  for (let t = 0; t <= total * 1.5; t += 0.5) {
    const st = computePageBackdropState(t);
    const sum = st.layers.reduce((a, l) => a + l.opacity, 0);
    assert.ok(Math.abs(sum - 1) < 1e-6, `page backdrop opacity sum at t=${t} was ${sum}`);
    for (const layer of st.layers) {
      assert.ok(layer.scale >= 1.01 && layer.scale <= 1.05);
    }
  }
  const midFade = computePageBackdropState(PAGE_CYCLE_SEC - PAGE_FADE_SEC / 2);
  assert.equal(midFade.activeIndex, 0);
  assert.equal(midFade.nextIndex, 1);
  assert.ok(Math.abs(midFade.fadeWeight - 0.5) < 1e-6);

  const slides = PAGE_SCENES.map(() => ({ style: {} }));
  const pb = createPageBackdrop({ rootEl: { querySelectorAll: () => slides } });
  const st = pb.update(0.1);
  assert.equal(st.activeIndex, 0);
  assert.match(slides[0].style.transform, /^scale\(/);
});
