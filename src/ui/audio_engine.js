// Procedural Hi-Bit Retro WebAudio Engine (Menu & Battle BGM loops + throttled Combat/UI SFX)
// Zero external audio dependencies; respects live BGM/SFX sliders & mute toggles from audio_settings.js.

const MENU_NOTES = [220, 261.63, 329.63, 392.0, 329.63, 293.66, 261.63, 196.0];
const MENU_BASS = [110, 110, 87.31, 87.31, 98.0, 98.0, 82.41, 82.41];

const BATTLE_LEAD = [293.66, 349.23, 440.0, 392.0, 349.23, 329.63, 293.66, 261.63, 293.66, 440.0, 523.25, 440.0, 392.0, 349.23, 329.63, 293.66];
const BATTLE_BASS = [146.83, 146.83, 116.54, 116.54, 130.81, 130.81, 110.0, 110.0];

export function createAudioEngine(audioSettings) {
  let ctx = null;
  let bgmGainNode = null;
  let sfxGainNode = null;
  let mode = 'menu'; // 'menu' | 'battle' | 'silent'
  let stepIdx = 0;
  let timer = null;
  let unlocked = false;
  const lastSfxAt = new Map();

  function ensureContext() {
    if (ctx) return ctx;
    if (typeof window === 'undefined') return null;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    try {
      ctx = new AC();
      bgmGainNode = ctx.createGain();
      sfxGainNode = ctx.createGain();
      bgmGainNode.connect(ctx.destination);
      sfxGainNode.connect(ctx.destination);
      syncVolume();
      return ctx;
    } catch {
      return null;
    }
  }

  function syncVolume() {
    if (!ctx || !bgmGainNode || !sfxGainNode) return;
    const now = ctx.currentTime;
    bgmGainNode.gain.setTargetAtTime(audioSettings.effectiveBgmGain() * 0.16, now, 0.03);
    sfxGainNode.gain.setTargetAtTime(audioSettings.effectiveSfxGain() * 0.24, now, 0.02);
  }

  function tone(dest, type, freq, dur, vol = 0.5, slideTo = null) {
    if (!ctx || !dest) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    if (slideTo !== null) osc.frequency.exponentialRampToValueAtTime(Math.max(24, slideTo), now + dur);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(vol, now + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, now + dur);
    osc.connect(g);
    g.connect(dest);
    osc.start(now);
    osc.stop(now + dur + 0.02);
  }

  function noiseBurst(dest, dur, vol = 0.35, cutoff = 1200) {
    if (!ctx || !dest) return;
    const len = Math.max(128, Math.floor(ctx.sampleRate * dur));
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / len);
    const src = ctx.createBufferSource();
    src.buffer = buf;
    const flt = ctx.createBiquadFilter();
    flt.type = 'lowpass';
    flt.frequency.value = cutoff;
    const g = ctx.createGain();
    g.gain.setValueAtTime(vol, ctx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + dur);
    src.connect(flt);
    flt.connect(g);
    g.connect(dest);
    src.start();
  }

  function tickBgm() {
    if (!ctx || ctx.state !== 'running' || mode === 'silent') return;
    if (audioSettings.effectiveBgmGain() <= 0) return;

    if (mode === 'menu') {
      const lead = MENU_NOTES[stepIdx % MENU_NOTES.length];
      const bass = MENU_BASS[Math.floor(stepIdx / 2) % MENU_BASS.length];
      tone(bgmGainNode, 'triangle', bass, 0.52, 0.42);
      tone(bgmGainNode, 'square', lead, 0.28, 0.14);
    } else if (mode === 'battle') {
      const lead = BATTLE_LEAD[stepIdx % BATTLE_LEAD.length];
      const bass = BATTLE_BASS[Math.floor(stepIdx / 2) % BATTLE_BASS.length];
      tone(bgmGainNode, 'sawtooth', bass, 0.22, 0.24);
      if (stepIdx % 2 === 0) tone(bgmGainNode, 'square', lead, 0.18, 0.15);
      if (stepIdx % 4 === 0) tone(bgmGainNode, 'triangle', 92, 0.11, 0.55, 36);
      if (stepIdx % 4 === 2) noiseBurst(bgmGainNode, 0.08, 0.24, 1800);
    }
    stepIdx++;
  }

  function restartTimer() {
    if (timer) { clearInterval(timer); timer = null; }
    if (typeof setInterval === 'undefined' || mode === 'silent' || !unlocked) return;
    const intervalMs = mode === 'battle' ? 235 : 460;
    timer = setInterval(tickBgm, intervalMs);
  }

  function unlock() {
    const c = ensureContext();
    if (!c) return false;
    if (c.state === 'suspended') c.resume().catch(() => {});
    if (!unlocked) {
      unlocked = true;
      restartTimer();
    }
    syncVolume();
    return true;
  }

  function setMode(nextMode) {
    if (!['menu', 'battle', 'silent'].includes(nextMode)) return;
    if (mode === nextMode) return;
    mode = nextMode;
    stepIdx = 0;
    restartTimer();
  }

  function playSfx(name) {
    if (audioSettings.effectiveSfxGain() <= 0) return;
    if (!unlocked) unlock();
    if (!ctx || !sfxGainNode) return;
    const nowMs = Date.now();
    const minGap = name === 'melee' || name === 'arrow' ? 85 : 45;
    if (nowMs - (lastSfxAt.get(name) || 0) < minGap) return;
    lastSfxAt.set(name, nowMs);

    switch (name) {
      case 'click':           tone(sfxGainNode, 'square', 580, 0.045, 0.35, 720); break;
      case 'spawn':           tone(sfxGainNode, 'square', 360, 0.09, 0.38, 620); break;
      case 'order':           tone(sfxGainNode, 'triangle', 420, 0.11, 0.48, 560); break;
      case 'melee':           noiseBurst(sfxGainNode, 0.06, 0.28, 2200); tone(sfxGainNode, 'square', 220, 0.05, 0.22, 120); break;
      case 'arrow':           tone(sfxGainNode, 'triangle', 740, 0.07, 0.22, 320); break;
      case 'spear':           tone(sfxGainNode, 'sawtooth', 520, 0.12, 0.30, 180); break;
      case 'fireball':        tone(sfxGainNode, 'sawtooth', 320, 0.14, 0.32, 140); noiseBurst(sfxGainNode, 0.10, 0.22, 950); break;
      case 'explosion':       noiseBurst(sfxGainNode, 0.26, 0.55, 650); tone(sfxGainNode, 'triangle', 120, 0.24, 0.55, 38); break;
      case 'smash':           noiseBurst(sfxGainNode, 0.18, 0.45, 520); tone(sfxGainNode, 'triangle', 110, 0.18, 0.62, 42); break;
      case 'spell_shield':    tone(sfxGainNode, 'sine', 440, 0.24, 0.45, 880); break;
      case 'spell_ice':       tone(sfxGainNode, 'triangle', 920, 0.20, 0.38, 420); noiseBurst(sfxGainNode, 0.14, 0.22, 2600); break;
      case 'spell_lightning': noiseBurst(sfxGainNode, 0.22, 0.52, 3400); tone(sfxGainNode, 'sawtooth', 680, 0.18, 0.36, 110); break;
      case 'spell_nuke':      noiseBurst(sfxGainNode, 0.42, 0.72, 480); tone(sfxGainNode, 'sawtooth', 140, 0.38, 0.65, 32); break;
      case 'crate_drop':      tone(sfxGainNode, 'square', 520, 0.14, 0.36, 780); break;
      case 'crate_collect':   tone(sfxGainNode, 'square', 523.25, 0.10, 0.40, 659.25); setTimeout(() => tone(sfxGainNode, 'square', 783.99, 0.18, 0.42), 85); break;
      case 'event_warn':      tone(sfxGainNode, 'sawtooth', 440, 0.16, 0.42, 330); setTimeout(() => tone(sfxGainNode, 'sawtooth', 440, 0.16, 0.42, 330), 190); break;
      case 'event_chaos':     noiseBurst(sfxGainNode, 0.34, 0.56, 720); tone(sfxGainNode, 'sawtooth', 165, 0.36, 0.52, 62); break;
      case 'event_wind':      noiseBurst(sfxGainNode, 0.38, 0.42, 2400); tone(sfxGainNode, 'sine', 520, 0.32, 0.30, 880); break;
      case 'event_meteor':    noiseBurst(sfxGainNode, 0.30, 0.52, 950); tone(sfxGainNode, 'triangle', 260, 0.28, 0.48, 70); break;
      case 'statue_hit':      noiseBurst(sfxGainNode, 0.10, 0.32, 900); tone(sfxGainNode, 'triangle', 160, 0.10, 0.42, 72); break;
      case 'victory':         tone(sfxGainNode, 'square', 523.25, 0.16, 0.42); setTimeout(() => tone(sfxGainNode, 'square', 659.25, 0.16, 0.42), 140); setTimeout(() => tone(sfxGainNode, 'square', 783.99, 0.32, 0.46), 280); break;
      case 'defeat':          tone(sfxGainNode, 'sawtooth', 311.13, 0.22, 0.38); setTimeout(() => tone(sfxGainNode, 'sawtooth', 261.63, 0.22, 0.38), 180); setTimeout(() => tone(sfxGainNode, 'sawtooth', 196.0, 0.40, 0.42), 360); break;
      default:                tone(sfxGainNode, 'square', 540, 0.05, 0.30); break;
    }
  }

  function destroy() {
    if (timer) { clearInterval(timer); timer = null; }
  }

  return {
    get mode() { return mode; },
    unlock,
    setMode,
    syncVolume,
    playSfx,
    destroy,
  };
}
