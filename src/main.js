// StickmanWar HD Hi-Bit Main Entry Point

import { createSimulation } from './engine/simulation.js';
import { createRenderer } from './engine/renderer.js';
import { bindHud } from './ui/hud.js';
import { createAudioSettings } from './ui/audio_settings.js';
import { createAudioEngine } from './ui/audio_engine.js';
import { bindScreens } from './ui/screens.js';

let hudUpdater = null;
let screenController = null;

const audio = createAudioSettings();
const audioEngine = createAudioEngine(audio);

window.addEventListener('pointerdown', () => audioEngine.unlock(), { once: true });
window.addEventListener('keydown', () => audioEngine.unlock(), { once: true });

const sim = createSimulation({
  stage: 3,
  mode: 'offline',
  mapId: '03_frost',
  onHudUpdate(h) {
    if (hudUpdater) hudUpdater(h);
    if (screenController) screenController.syncBattleOverlay(h);
  },
  onEvent(type) {
    if (screenController && screenController.activeScreen === 'battle') {
      audioEngine.playSfx(type);
    }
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
screenController = bindScreens({ sim, renderer, audio, audioEngine });
sim.notifyHud();

let last = performance.now();
let hudAcc = 0;

function loop(now) {
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  if (screenController.activeScreen === 'battle') {
    sim.step(dt);
  }
  renderer.render(dt);
  hudAcc += dt;
  if (hudAcc >= 0.14) {
    hudAcc = 0;
    sim.notifyHud();
  }
  requestAnimationFrame(loop);
}

requestAnimationFrame(loop);
