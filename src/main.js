// Stickfront HD Hi-Bit Main Entry Point

import { createSimulation } from './engine/simulation.js';
import { createRenderer } from './engine/renderer.js';
import { bindHud } from './ui/hud.js';

let hudUpdater = null;

const sim = createSimulation({
  stage: 3,
  mode: 'offline',
  mapId: '03_frost',
  onHudUpdate(h) {
    if (hudUpdater) hudUpdater(h);
  },
});

const renderer = createRenderer({
  canvas: document.getElementById('battle'),
  minimapCanvas: document.getElementById('minimap'),
  sim,
  packs: ['order', 'chaos'],
});

const hud = bindHud({ sim, renderer });
hudUpdater = hud.updateHud;
sim.notifyHud();

let last = performance.now();
let hudAcc = 0;

function loop(now) {
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  sim.step(dt);
  renderer.render(dt);
  hudAcc += dt;
  if (hudAcc >= 0.14) {
    hudAcc = 0;
    sim.notifyHud();
  }
  requestAnimationFrame(loop);
}

requestAnimationFrame(loop);
