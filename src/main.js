// StickmanWar HD Hi-Bit Main Entry Point

import { createSimulation } from './engine/simulation.js';
import { createRenderer } from './engine/renderer.js';
import { bindHud } from './ui/hud.js';
import { createAudioSettings } from './ui/audio_settings.js';
import { createAudioEngine } from './ui/audio_engine.js';
import { createMenuBackdrop, createPageBackdrop } from './ui/menu_backdrop.js';
import { bindScreens } from './ui/screens.js';
import { createPlayerProfile } from './ui/player_profile.js';
import { createOnlineClient } from './net/online_client.js';

let hudUpdater = null;
let screenController = null;
let activeSim = null;

const audio = createAudioSettings();
const audioEngine = createAudioEngine(audio);
const profile = createPlayerProfile();

window.addEventListener('pointerdown', () => audioEngine.unlock(), { once: true });
window.addEventListener('keydown', () => audioEngine.unlock(), { once: true });

const offlineSim = createSimulation({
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

const onlineClient = createOnlineClient({
  onHudUpdate(h) {
    if (!activeSim || activeSim !== onlineClient) return;
    if (hudUpdater) hudUpdater(h);
    if (screenController) screenController.syncBattleOverlay(h);
  },
  onEvent(type) {
    if (activeSim === onlineClient && screenController && screenController.activeScreen === 'battle') {
      audioEngine.playSfx(type);
    }
  },
  onMessage(m) {
    if (screenController) screenController.onOnlineMessage(m);
  },
});

// Renderer/HUD/screens talk to `sim`; it forwards to the offline sim or the online client.
activeSim = offlineSim;
const sim = new Proxy({}, {
  get(_, key) {
    const v = activeSim[key];
    return typeof v === 'function' ? v.bind(activeSim) : v;
  },
});
function useOnline(on) {
  activeSim = on ? onlineClient : offlineSim;
}

const renderer = createRenderer({
  canvas: document.getElementById('battle'),
  minimapCanvas: document.getElementById('minimap'),
  sim,
  packs: ['order', 'chaos'],
});

const hud = bindHud({ sim, renderer });
hudUpdater = hud.updateHud;
const pageBackdrop = createPageBackdrop({
  rootEl: document.getElementById('pageBackdrop'),
});
const menuBackdrop = createMenuBackdrop({
  rootEl: document.getElementById('menuBackdrop'),
  fxCanvas: document.getElementById('menuBackdropFx'),
});
screenController = bindScreens({ sim, renderer, audio, audioEngine, menuBackdrop, profile, online: { client: onlineClient, useOnline } });
sim.notifyHud();

let last = performance.now();
let hudAcc = 0;

function loop(now) {
  const dt = Math.min((now - last) / 1000, 0.05);
  last = now;
  pageBackdrop.update(dt);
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
