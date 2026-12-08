// Per-browser player profile persisted in localStorage (each client keeps its own nickname)

const STORAGE_KEY = 'stickfront.profile.v1';

export function sanitizeNickname(raw, fallback = '') {
  const cleaned = String(raw ?? '').replace(/\s+/g, ' ').trim().slice(0, 16);
  return cleaned || fallback;
}

function randomDefaultName() {
  const num = 1000 + Math.floor(Math.random() * 9000);
  return `ChiếnBinh_${num}`;
}

export function createPlayerProfile(storage = (typeof globalThis !== 'undefined' && globalThis.localStorage) ? globalThis.localStorage : null) {
  let nickname = '';

  if (storage) {
    try {
      const raw = storage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        nickname = sanitizeNickname(parsed.nickname);
      }
    } catch { /* ignore corrupted storage */ }
  }

  if (!nickname) {
    nickname = randomDefaultName();
    persist();
  }

  function persist() {
    if (!storage) return;
    try { storage.setItem(STORAGE_KEY, JSON.stringify({ nickname })); } catch { /* ignore */ }
  }

  function getName() {
    return nickname;
  }

  function setName(next) {
    const clean = sanitizeNickname(next, nickname);
    nickname = clean;
    persist();
    return nickname;
  }

  return { getName, setName };
}
