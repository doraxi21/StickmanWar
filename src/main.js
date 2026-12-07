// StickmanWar HD Hi-Bit Main Entry Point

import { createSimulation } from './engine/simulation.js';
import { createRenderer } from './engine/renderer.js';
import { bindHud } from './ui/hud.js';
import { createAudioSettings } from './ui/audio_settings.js';
import { createAudioEngine } from './ui/audio_engine.js';
import { createMenuBackdrop } from './ui/menu_backdrop.js';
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
const menuBackdrop = createMenuBackdrop({
  rootEl: document.getElementById('menuBackdrop'),
  fxCanvas: document.getElementById('menuBackdropFx'),
});
screenController = bindScreens({ sim, renderer, audio, audioEngine, menuBackdrop });
sim.notifyHud();

let last = performance.now();
let hudAcc = 0;

function loop(now) {
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  if (screenController.activeScreen === 'battle') {
    sim.step(dt);
    renderer.render(dt);
  } else {
    menuBackdrop.update(dt);
  }
  hudAcc += dt;
  if (hudAcc >= 0.14) {
    hudAcc = 0;
    sim.notifyHud();
  }
  requestAnimationFrame(loop);
}

requestAnimationFrame(loop);
