// Persisted Audio Settings (BGM & SFX volume + mute) with lightweight procedural WebAudio UI blip

const STORAGE_KEY = 'stickfront.audio.v1';

export const DEFAULT_AUDIO_SETTINGS = {
  bgmVolume: 70,
  sfxVolume: 85,
  bgmMuted: false,
  sfxMuted: false,
};

export function clampVolume(val, fallback = 70) {
  const n = Number(val);
  if (!Number.isFinite(n)) return fallback;
  return Math.max(0, Math.min(100, Math.round(n)));
}

export function createAudioSettings(storage = (typeof globalThis !== 'undefined' && globalThis.localStorage) ? globalThis.localStorage : null) {
  let settings = { ...DEFAULT_AUDIO_SETTINGS };

  if (storage) {
    try {
      const raw = storage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        settings = {
          bgmVolume: clampVolume(parsed.bgmVolume, DEFAULT_AUDIO_SETTINGS.bgmVolume),
          sfxVolume: clampVolume(parsed.sfxVolume, DEFAULT_AUDIO_SETTINGS.sfxVolume),
          bgmMuted: !!parsed.bgmMuted,
          sfxMuted: !!parsed.sfxMuted,
        };
      }
    } catch {
      settings = { ...DEFAULT_AUDIO_SETTINGS };
    }
  }

  let audioCtx = null;

  function persist() {
    if (!storage) return;
    try { storage.setItem(STORAGE_KEY, JSON.stringify(settings)); } catch { /* ignore quota errors */ }
  }

  function get() {
    return { ...settings };
  }

  function set(patch) {
    if (patch.bgmVolume !== undefined) settings.bgmVolume = clampVolume(patch.bgmVolume, settings.bgmVolume);
    if (patch.sfxVolume !== undefined) settings.sfxVolume = clampVolume(patch.sfxVolume, settings.sfxVolume);
    if (patch.bgmMuted !== undefined) settings.bgmMuted = !!patch.bgmMuted;
    if (patch.sfxMuted !== undefined) settings.sfxMuted = !!patch.sfxMuted;
    persist();
    return get();
  }

  function effectiveBgmGain() {
    return settings.bgmMuted ? 0 : settings.bgmVolume / 100;
  }

  function effectiveSfxGain() {
    return settings.sfxMuted ? 0 : settings.sfxVolume / 100;
  }

  function playUiBlip(freq = 540, dur = 0.055) {
    const gainVal = effectiveSfxGain();
    if (gainVal <= 0 || typeof window === 'undefined') return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try {
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === 'suspended') audioCtx.resume();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'square';
      osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
      gain.gain.setValueAtTime(0.05 * gainVal, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + dur);
    } catch { /* ignore autoplay restrictions */ }
  }

  return { get, set, effectiveBgmGain, effectiveSfxGain, playUiBlip };
}
