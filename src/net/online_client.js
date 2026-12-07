// Online/LAN client: same API surface as the local simulation (renderer/HUD don't care),
// but every gameplay action is sent to the authoritative server and state comes from snapshots.
// Player on side 1 sees a mirrored world so that they always stand on the LEFT.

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
    u.side = 1 - u.side;
    if (typeof u.leapTargetX === 'number') u.leapTargetX = mx(u.leapTargetX);
    if (u.microOrder && typeof u.microOrder.x === 'number') u.microOrder.x = mx(u.microOrder.x);
    if (u.mine >= 0) u.mine = (u.mine + half) % s.mines.length;
  }
  for (const c of s.corpses) { c.x = mx(c.x); c.facing = -c.facing; c.side = 1 - c.side; }
  for (const a of s.arrows) {
    a.x = mx(a.x); a.prevX = mx(a.prevX); a.vx = -a.vx;
    a.angle = Math.PI - a.angle; a.side = 1 - a.side;
  }
  for (const p of s.spears) { p.x = mx(p.x); p.dir = -p.dir; p.side = 1 - p.side; }
  for (const f of s.fireballs) { f.x = mx(f.x); f.tx = mx(f.tx); f.vx = -f.vx; f.side = 1 - f.side; }
  for (const z of s.iceZones) { z.x = mx(z.x); z.side = 1 - z.side; }
  for (const list of [s.mageExplosions, s.mushrooms, s.lightnings, s.chestBursts, s.popups]) {
    for (const o of list) o.x = mx(o.x);
  }
  for (const sp of s.sparks) { sp.x = mx(sp.x); sp.vx = -sp.vx; }
  if (s.crate) s.crate.x = mx(s.crate.x);
  s.mines = [...s.mines.slice(half), ...s.mines.slice(0, half)].map(m => ({ ...m, x: mx(m.x), side: 1 - m.side }));
  swapKeys(s, 'gold', 'enemyGold');
  swapKeys(s, 'spells', 'botSpells');
  swapKeys(s, 'order', 'enemyOrder');
  swapKeys(s, 'toast', 'toast2');
  for (const k of ['hp', 'maxHp', 'statueShieldHp', 'statueShieldTimer', 'hpMilestones']) s[k] = [s[k][1], s[k][0]];
  if (s.winner === 0 || s.winner === 1) s.winner = 1 - s.winner;
  return s;
}

export function createOnlineClient({ onHudUpdate = null, onEvent = null, onMessage = null } = {}) {
  const local = createSimulation({ stage: 3, mode: 'online', onHudUpdate });
  const flakes = local.state.snowflakes;
  let ws = null;
  let mySide = 0;
  let lastSnapAt = 0;
  let lastSnapTime = 0;
  let localToast = null;
  let localToastUntil = 0;

  const st = () => local.state;
  const toServerX = x => (mySide === 1 ? mx(x) : x);

  function sendRaw(msg) {
    if (ws && ws.readyState === 1) ws.send(JSON.stringify(msg));
  }
  const cmd = c => sendRaw({ t: 'cmd', c });

  function connect() {
    if (ws && (ws.readyState === 0 || ws.readyState === 1)) {
      return ws.readyState === 1 ? Promise.resolve() : new Promise((res, rej) => {
        ws.addEventListener('open', () => res(), { once: true });
        ws.addEventListener('error', () => rej(new Error('Không kết nối được server')), { once: true });
      });
    }
    return new Promise((resolve, reject) => {
      const proto = location.protocol === 'https:' ? 'wss' : 'ws';
      ws = new WebSocket(`${proto}://${location.host}/ws`);
      ws.addEventListener('open', () => resolve(), { once: true });
      ws.addEventListener('error', () => reject(new Error('Không kết nối được server')), { once: true });
      ws.addEventListener('message', e => handleMessage(e.data));
      ws.addEventListener('close', () => { if (onMessage) onMessage({ t: 'disconnected' }); });
    });
  }

  function handleMessage(text) {
    let m;
    try { m = JSON.parse(text); } catch { return; }
    if (m.t === 'snap') { applySnapshot(m); return; }
    if (m.t === 'start') {
      mySide = m.side;
      lastSnapTime = 0;
    }
    if (onMessage) onMessage(m);
  }

  function applySnapshot(m) {
    const s = m.state;
    // Events: decide victory/defeat from MY perspective, mirror sides for side 1.
    for (const ev of m.events || []) {
      const data = ev.data || {};
      let type = ev.type;
      if (type === 'victory' || type === 'defeat') type = data.winner === mySide ? 'victory' : 'defeat';
      const evSide = typeof data.side === 'number' ? data.side : null;
      if ((type === 'spawn' || type === 'order') && evSide !== mySide) continue;
      if (onEvent) onEvent(type, { ...data, side: evSide === null ? undefined : (evSide === mySide ? 0 : 1) });
    }
    if (mySide === 1) mirrorState(s);

    // Carry over local-only UI state (selection, armed spell/micro) from previous view.
    const prev = st();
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
  }

  // Client-side smoothing: extrapolate positions between 30 Hz snapshots.
  function step(dt) {
    const s = st();
    for (const sf of s.snowflakes) {
      sf.x += sf.vx * dt; sf.y += sf.vy * dt;
      if (sf.x < 0) sf.x += 640;
      if (sf.y > 360) { sf.y -= 360; sf.x = (sf.x + 97) % 640; }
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
    if (localToast && performance.now() < localToastUntil) {
      localToast.life = (localToastUntil - performance.now()) / 1000;
      s.toast = localToast;
    }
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

  const api = {
    get state() { return st(); },
    get side() { return mySide; },
    connect,
    createRoom(pack, mapId) { return connect().then(() => sendRaw({ t: 'create', pack, mapId })); },
    joinRoom(code, pack) { return connect().then(() => sendRaw({ t: 'join', code, pack })); },
    restart() { sendRaw({ t: 'restart' }); },
    leave() {
      sendRaw({ t: 'leave' });
      if (ws) { try { ws.close(); } catch { /* ignore */ } }
      ws = null;
      lastSnapAt = 0;
    },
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
      s.order = ord;
      s.microOrderMode = null;
      if (ord === 'retreat') s.selectedIds.clear();
      local.notifyHud();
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
