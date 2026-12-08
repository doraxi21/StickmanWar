// Online/LAN client: same API surface as the local simulation (renderer/HUD don't care),
// sends commands to the authoritative server and renders mirrored snapshots for side 1.

import { createSimulation } from '../engine/simulation.js';
import { SPELLS } from '../config/spells.js';
import { WORLD_W, ZONES } from '../config/maps.js';

const mx = x => WORLD_W - x;

function swapKeys(s, a, b) {
  const t = s[a];
  s[a] = s[b];
  s[b] = t;
}

// Mirror a snapshot in place so that side 1 becomes side 0 on the left (pure, testable).
export function mirrorState(s) {
  const half = s.mines.length / 2;
  for (const u of s.units) {
    u.x = mx(u.x);
    u.facing = -u.facing;
    if (u.side === 0 || u.side === 1) u.side = 1 - u.side;
    if (u.targetSide === 0 || u.targetSide === 1) u.targetSide = 1 - u.targetSide;
    if (typeof u.leapTargetX === 'number') u.leapTargetX = mx(u.leapTargetX);
    if (u.microOrder && typeof u.microOrder.x === 'number') u.microOrder.x = mx(u.microOrder.x);
    if (u.mine >= 0) u.mine = (u.mine + half) % s.mines.length;
  }
  for (const c of s.corpses) { c.x = mx(c.x); c.facing = -c.facing; if (c.side === 0 || c.side === 1) c.side = 1 - c.side; }
  for (const a of s.arrows) {
    a.x = mx(a.x); a.prevX = mx(a.prevX); a.vx = -a.vx;
    a.angle = Math.PI - a.angle; if (a.side === 0 || a.side === 1) a.side = 1 - a.side;
  }
  for (const p of s.spears) { p.x = mx(p.x); p.dir = -p.dir; if (p.side === 0 || p.side === 1) p.side = 1 - p.side; }
  for (const f of s.fireballs) { f.x = mx(f.x); f.tx = mx(f.tx); f.vx = -f.vx; if (f.side === 0 || f.side === 1) f.side = 1 - f.side; }
  for (const z of s.iceZones) { z.x = mx(z.x); if (z.side === 0 || z.side === 1) z.side = 1 - z.side; }
  for (const m of s.meteors || []) { m.x = mx(m.x); }
  for (const list of [s.mageExplosions, s.mushrooms, s.lightnings, s.chestBursts]) {
    for (const o of list) o.x = mx(o.x);
  }
  for (const p of s.popups) {
    p.x = mx(p.x);
    if (p.altText !== undefined) p.text = p.altText;
    if (p.altColor !== undefined) p.color = p.altColor;
  }
  for (const sp of s.sparks) { sp.x = mx(sp.x); sp.vx = -sp.vx; }
  if (s.crate) s.crate.x = mx(s.crate.x);
  s.mines = [...s.mines.slice(half), ...s.mines.slice(0, half)].map(m => ({ ...m, x: mx(m.x), side: 1 - m.side }));
  swapKeys(s, 'gold', 'enemyGold');
  swapKeys(s, 'spells', 'botSpells');
  swapKeys(s, 'order', 'enemyOrder');
  swapKeys(s, 'toast', 'toast2');
  for (const k of ['hp', 'maxHp', 'statueShieldHp', 'statueShieldTimer', 'spellCds']) {
    if (s[k]) s[k] = [s[k][1], s[k][0]];
  }
  if (s.winner === 0 || s.winner === 1) s.winner = 1 - s.winner;
  return s;
}

export function createOnlineClient({ onHudUpdate = null, onEvent = null, onMessage = null } = {}) {
  let ws = null;
  let mySide = 0;
  let lastSnapAt = 0;
  let lastSnapTime = 0;
  let localToast = null;
  let localToastUntil = 0;
  let pauseMeta = { pausedBy: null, resumeMs: 0, pauseUsed: [0, 0], pauseLimit: 3 };
  let resumeEndAt = 0;

  const local = createSimulation({
    stage: 3,
    mode: 'online',
    onHudUpdate(h) {
      if (!onHudUpdate) return;
      const resumeMs = resumeEndAt > 0 ? Math.max(0, Math.round(resumeEndAt - performance.now())) : 0;
      onHudUpdate({
        ...h,
        isOnline: true,
        pausedByMe: pauseMeta.pausedBy === mySide,
        pausedByFoe: pauseMeta.pausedBy !== null && pauseMeta.pausedBy !== mySide,
        resumeMs,
      });
    },
  });
  const flakes = local.state.snowflakes;

  const st = () => local.state;
  const toServerX = x => (mySide === 1 ? mx(x) : x);

  function sendRaw(msg) {
    if (ws && ws.readyState === 1) ws.send(JSON.stringify(msg));
  }
  const cmd = c => sendRaw({ t: 'cmd', c });

  function resetMatchLocal(mapId = '03_frost') {
    local.reset(3, 'online', mapId);
    local.state.paused = false;
    lastSnapTime = 0;
    lastSnapAt = 0;
    localToast = null;
    localToastUntil = 0;
    pauseMeta = { pausedBy: null, resumeMs: 0, pauseUsed: [0, 0], pauseLimit: 3 };
    resumeEndAt = 0;
  }

  function connect() {
    if (ws && (ws.readyState === 0 || ws.readyState === 1)) {
      const existing = ws;
      return existing.readyState === 1 ? Promise.resolve() : new Promise((res, rej) => {
        existing.addEventListener('open', () => res(), { once: true });
        existing.addEventListener('error', () => rej(new Error('Không kết nối được server')), { once: true });
      });
    }
    return new Promise((resolve, reject) => {
      const proto = location.protocol === 'https:' ? 'wss' : 'ws';
      const sock = new WebSocket(`${proto}://${location.host}/ws`);
      ws = sock;
      sock.addEventListener('open', () => {
        if (sock !== ws) return;
        resolve();
      }, { once: true });
      sock.addEventListener('error', () => {
        if (sock !== ws) return;
        reject(new Error('Không kết nối được server'));
      }, { once: true });
      sock.addEventListener('message', e => {
        if (sock !== ws) return;
        handleMessage(e.data);
      });
      sock.addEventListener('close', () => {
        if (sock !== ws) return;
        ws = null;
        if (onMessage) onMessage({ t: 'disconnected' });
      });
    });
  }

  function handleMessage(text) {
    let m;
    try { m = JSON.parse(text); } catch { return; }
    if (m.t === 'snap') { applySnapshot(m); return; }
    if (m.t === 'notice') {
      setToast(m.msg, m.color || '#e99981', 2.8);
      if (onMessage) onMessage(m);
      return;
    }
    if (m.t === 'start') {
      mySide = m.side;
      resetMatchLocal(m.mapId);
    } else if (m.t === 'restarted') {
      resetMatchLocal(st().mapId);
    }
    if (onMessage) onMessage(m);
  }

  function applySnapshot(m) {
    const s = m.state;
    const prev = st();
    const prevPaused = prev.paused;
    const prevPausedBy = pauseMeta.pausedBy;
    const prevResumeActive = resumeEndAt > 0;
    const prevWinner = prev.winner;

    if (m.pauseMeta) {
      pauseMeta = m.pauseMeta;
      resumeEndAt = pauseMeta.resumeMs > 0 ? performance.now() + pauseMeta.resumeMs : 0;
    }

    for (const ev of m.events || []) {
      const data = ev.data || {};
      let type = ev.type;
      if (type === 'victory' || type === 'defeat') type = data.winner === mySide ? 'victory' : 'defeat';
      const evSide = typeof data.side === 'number' ? data.side : null;
      if ((type === 'spawn' || type === 'order') && evSide !== mySide) continue;
      if (onEvent) onEvent(type, { ...data, side: evSide === null ? undefined : (evSide === mySide ? 0 : 1) });
    }
    if (mySide === 1) mirrorState(s);

    const prevUnits = new Map(prev.units.map(u => [u.id, u]));
    const snapDt = s.time - lastSnapTime;
    const okDt = snapDt > 0 && snapDt < 0.5;
    for (const u of s.units) {
      const p = prevUnits.get(u.id);
      const hasP = okDt && p && p._bx !== undefined;
      u._bx = u.x; u._by = u.y;
      u._vx = hasP ? (u.x - p._bx) / snapDt : 0;
      u._vy = hasP ? (u.y - p._by) / snapDt : 0;
    }
    for (const a of s.arrows) { a._bx = a.x; a._by = a.y; }
    for (const p of s.spears) p._bx = p.x;
    for (const f of s.fireballs) f._bx = f.x;

    s.selectedIds = prev.selectedIds || new Set();
    const alive = new Set(s.units.filter(u => u.side === 0).map(u => u.id));
    for (const id of [...s.selectedIds]) if (!alive.has(id)) s.selectedIds.delete(id);
    s.armedSpell = prev.armedSpell || null;
    s.microMode = !!prev.microMode;
    s.microOrderMode = prev.microOrderMode || null;
    s.snowflakes = flakes;
    s.recentBotDeaths = [];
    if (localToast && performance.now() < localToastUntil) s.toast = localToast;

    lastSnapTime = s.time;
    lastSnapAt = performance.now();
    local.loadState(s);

    const overlayChanged =
      prevPaused !== s.paused ||
      prevPausedBy !== pauseMeta.pausedBy ||
      prevResumeActive !== (resumeEndAt > 0) ||
      prevWinner !== s.winner;
    if (overlayChanged || resumeEndAt > 0) local.notifyHud();
  }

  // Client-side smoothing: extrapolate positions between 20 Hz snapshots.
  function step(dt) {
    const s = st();
    for (const sf of s.snowflakes) {
      sf.x += sf.vx * dt; sf.y += sf.vy * dt;
      if (sf.x < 0) sf.x += 640;
      if (sf.y > 360) { sf.y -= 360; sf.x = (sf.x + 97) % 640; }
    }
    if (localToast && performance.now() < localToastUntil) {
      localToast.life = (localToastUntil - performance.now()) / 1000;
      s.toast = localToast;
    }
    if (resumeEndAt > 0 && performance.now() >= resumeEndAt) {
      resumeEndAt = 0;
      local.notifyHud();
    }
    if (!lastSnapAt || s.paused || s.winner !== null) return;
    const e = Math.min((performance.now() - lastSnapAt) / 1000, 0.08);
    for (const u of s.units) {
      if (u._bx === undefined) continue;
      u.x = u._bx + u._vx * e;
      u.y = u._by + u._vy * e;
    }
    for (const a of s.arrows) if (!a.stuck && a._bx !== undefined) { a.x = a._bx + a.vx * e; a.y = a._by + a.vy * e; }
    for (const p of s.spears) if (p._bx !== undefined) p.x = p._bx + p.dir * p.speed * e;
    for (const f of s.fireballs) if (f._bx !== undefined) f.x = f._bx + f.vx * e;
  }

  function setToast(text, color = '#e8ba66', life = 3.2) {
    localToast = { text, color, life };
    localToastUntil = performance.now() + life * 1000;
    st().toast = localToast;
  }

  function clearSelection() {
    const s = st();
    if (s.selectedIds.size) cmd({ type: 'clearMine' });
    s.selectedIds.clear();
    s.microOrderMode = null;
    local.notifyHud();
  }

  function leaveRoom() {
    sendRaw({ t: 'leave' });
    lastSnapAt = 0;
    resumeEndAt = 0;
  }

  function disconnect() {
    sendRaw({ t: 'leave' });
    const sock = ws;
    ws = null;
    if (sock) { try { sock.close(); } catch { /* ignore */ } }
    lastSnapAt = 0;
    resumeEndAt = 0;
  }

  const api = {
    get state() { return st(); },
    get side() { return mySide; },
    get pauseMeta() { return pauseMeta; },
    connect,
    listRooms() { return connect().then(() => sendRaw({ t: 'list' })); },
    joinQueue(opts) { return connect().then(() => sendRaw({ t: 'queueJoin', ...opts })); },
    leaveQueue() { sendRaw({ t: 'queueLeave' }); },
    sendLoadProgress(pct) { sendRaw({ t: 'loadProgress', pct }); },
    sendLoadReady() { sendRaw({ t: 'loadReady' }); },
    createRoom(opts) { return connect().then(() => sendRaw({ t: 'create', ...opts })); },
    joinRoom(opts) { return connect().then(() => sendRaw({ t: 'join', ...opts })); },
    quickJoin(opts) { return connect().then(() => sendRaw({ t: 'quickJoin', ...opts })); },
    updateRoom(patch) { sendRaw({ t: 'updateRoom', ...patch }); },
    pickPack(pack) { sendRaw({ t: 'pickPack', pack }); },
    setReady(value) { sendRaw({ t: 'ready', value }); },
    kickGuest() { sendRaw({ t: 'kick' }); },
    startMatch() { sendRaw({ t: 'start' }); },
    requestReturnRoom() { sendRaw({ t: 'request', kind: 'returnRoom' }); },
    requestQuickRestart() { sendRaw({ t: 'request', kind: 'quickRestart' }); },
    respondVote(accept) { sendRaw({ t: 'voteRespond', accept: !!accept }); },
    sendChat(text) {
      const clean = String(text ?? '').trim().slice(0, 120);
      if (clean) sendRaw({ t: 'chat', text: clean });
    },
    leaveRoom,
    leave: disconnect,
    disconnect,
    reset() {},
    step,
    notifyHud: () => local.notifyHud(),
    setToast,
    getPower: side => local.getPower(side),
    getPopUsed: side => local.getPopUsed(side),
    countMiners: side => local.countMiners(side),
    getSpellXBounds: side => local.getSpellXBounds(side),
    isInActiveCombat: side => local.isInActiveCombat(side),

    spawn(type) { cmd({ type: 'spawn', unit: type }); },
    setOrder(ord) {
      cmd({ type: 'order', order: ord });
      const s = st();
      if (!s.paused && resumeEndAt === 0) {
        s.order = ord;
        s.microOrderMode = null;
        if (ord === 'retreat') s.selectedIds.clear();
        local.notifyHud();
      }
    },
    buySpell(key) { cmd({ type: 'buySpell', key }); },
    togglePause() { cmd({ type: 'pause' }); },
    toggleMicroMode(forceVal) {
      const s = st();
      s.microMode = forceVal !== undefined ? !!forceVal : !s.microMode;
      s.armedSpell = null;
      s.microOrderMode = null;
      if (!s.microMode) clearSelection();
      local.notifyHud();
    },
    clearSelection,
    armMicroOrder(kind) {
      const s = st();
      if (s.selectedIds.size === 0) { setToast('Hãy chọn ít nhất 1 unit trước khi ra lệnh riêng!', '#e99981', 2.0); return; }
      if (kind === 'mine') {
        cmd({ type: 'micro', kind: 'mine', ids: [...s.selectedIds] });
        setToast('Đã ép Thợ đang chọn ở lại đào (giữ chọn để duy trì)!', '#e8ba66', 2.4);
        s.microOrderMode = null;
        local.notifyHud();
        return;
      }
      if (s.order === 'retreat') { setToast('Đang RÚT toàn quân (ưu tiên cao nhất)!', '#e99981', 2.2); return; }
      s.microOrderMode = s.microOrderMode === kind ? null : kind;
      s.armedSpell = null;
      local.notifyHud();
    },
    commitMicroOrder(wx, wy) {
      const s = st();
      const kind = s.microOrderMode;
      if (!kind) return;
      const x = Math.max(ZONES.SAFE_L + 10, Math.min(ZONES.SAFE_R - 10, wx));
      cmd({ type: 'micro', kind, x: toServerX(x), y: wy, ids: [...s.selectedIds] });
      setToast(`Đã chỉ định ${s.selectedIds.size} unit ${kind === 'attack' ? 'TIẾN CÔNG' : 'GIỮ ĐIỂM'}!`, '#6ef2ff', 2.0);
      s.microOrderMode = null;
      local.notifyHud();
    },
    armSpell(key) {
      const sp = SPELLS[key];
      const s = st();
      if (!sp) return;
      if (s.armedSpell === key) { s.armedSpell = null; local.notifyHud(); return; }
      if (s.spells[key] <= 0) { setToast(`Chưa có ${sp.name} — bấm dấu [+] góc phải trên để mua!`, '#e99981', 2.2); return; }
      const cdLeft = s.spellCds && s.spellCds[0] ? (s.spellCds[0][key] || 0) : 0;
      if (cdLeft > 0) { setToast(`${sp.name} đang hồi chiêu (${cdLeft.toFixed(1)}s)!`, '#e99981', 1.6); return; }
      if (sp.instant) { cmd({ type: 'cast', key, x: toServerX(ZONES.STATUE_L), y: 268 }); return; }
      s.armedSpell = key;
      s.microOrderMode = null;
      local.notifyHud();
    },
    castSpellAt(key, wx, wy) {
      const s = st();
      const sp = SPELLS[key];
      if (!sp) return false;
      if (!sp.instant && wx > local.getSpellXBounds(0).maxX + 8) {
        setToast('Ngoài tầm phép! Sang nửa địch chỉ cast tối đa quân cao nhất + 1 chiều cao Giant.', '#e99981', 2.4);
        return false;
      }
      cmd({ type: 'cast', key, x: toServerX(wx), y: wy });
      s.armedSpell = null;
      local.notifyHud();
      return true;
    },
  };
  return api;
}
