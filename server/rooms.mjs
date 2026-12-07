// Authoritative LAN/Online 1v1 rooms: server runs the simulation, clients only send commands.
import { createSimulation } from '../src/engine/simulation.js';
import { getPlayablePackIds } from '../src/config/packs.js';
import { MAPS } from '../src/config/maps.js';

const SIM_DT = 1 / 60;          // fixed simulation step
const SEND_HZ = 30;             // snapshot broadcast rate
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const SKIP_KEYS = new Set(['selectedIds', 'snowflakes', 'recentBotDeaths', 'armedSpell', 'microMode', 'microOrderMode']);

function snapshotReplacer(key, value) {
  if (SKIP_KEYS.has(key)) return undefined;
  if (typeof value === 'number' && !Number.isInteger(value)) return Math.round(value * 100) / 100;
  return value;
}

export function serializeSnapshot(state, events) {
  return JSON.stringify({ t: 'snap', state, events }, snapshotReplacer);
}

export function createRoomManager({ log = console.log } = {}) {
  const rooms = new Map();
  const packIds = getPlayablePackIds();

  function newCode() {
    let code;
    do {
      code = Array.from({ length: 4 }, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('');
    } while (rooms.has(code));
    return code;
  }

  function send(conn, msg) {
    if (conn && !conn.closed) conn.send(typeof msg === 'string' ? msg : JSON.stringify(msg));
  }

  function broadcast(room, msg) {
    const text = typeof msg === 'string' ? msg : JSON.stringify(msg);
    for (const p of room.players) send(p, text);
  }

  function startMatch(room) {
    room.events = [];
    room.sim = createSimulation({
      stage: 3,
      mode: 'online',
      mapId: room.mapId,
      onEvent(type, data) { room.events.push({ type, data }); },
    });
    room.sim.state.paused = false;
    for (let side = 0; side < 2; side++) {
      send(room.players[side], { t: 'start', side, packs: room.packs, mapId: room.mapId, code: room.code });
    }
    let last = performance.now();
    let acc = 0;
    room.timer = setInterval(() => {
      const now = performance.now();
      acc = Math.min(acc + (now - last) / 1000, 0.25);
      last = now;
      while (acc >= SIM_DT) {
        room.sim.step(SIM_DT);
        acc -= SIM_DT;
      }
      const events = room.events;
      room.events = [];
      broadcast(room, serializeSnapshot(room.sim.state, events));
    }, 1000 / SEND_HZ);
    log(`[room ${room.code}] match started (${room.packs.join(' vs ')}, ${room.mapId})`);
  }

  function closeRoom(room, reason) {
    if (room.timer) clearInterval(room.timer);
    room.timer = null;
    rooms.delete(room.code);
    log(`[room ${room.code}] closed: ${reason}`);
  }

  function handleConnection(conn) {
    let room = null;
    let side = -1;

    function leave() {
      if (!room) return;
      const r = room;
      room = null;
      r.players[side] = null;
      const other = r.players[1 - side];
      if (other) send(other, { t: 'opponentLeft' });
      closeRoom(r, `side ${side} left`);
      side = -1;
    }

    conn.onMessage(text => {
      let m;
      try { m = JSON.parse(text); } catch { return; }
      if (!m || typeof m !== 'object') return;

      if (m.t === 'create') {
        leave();
        const pack = packIds.includes(m.pack) ? m.pack : packIds[0];
        const mapId = MAPS[m.mapId] ? m.mapId : '03_frost';
        room = { code: newCode(), players: [conn, null], packs: [pack, null], mapId, sim: null, timer: null, events: [] };
        side = 0;
        rooms.set(room.code, room);
        send(conn, { t: 'created', code: room.code, pack, mapId });
        log(`[room ${room.code}] created`);
      } else if (m.t === 'join') {
        const code = String(m.code || '').trim().toUpperCase();
        const target = rooms.get(code);
        if (!target) { send(conn, { t: 'error', msg: `Không tìm thấy phòng ${code || '(trống)'}` }); return; }
        if (target.players[1]) { send(conn, { t: 'error', msg: 'Phòng đã đủ 2 người' }); return; }
        leave();
        // Exclusive pack rule: joiner cannot take the host's pack.
        let pack = packIds.includes(m.pack) ? m.pack : packIds[0];
        if (pack === target.packs[0]) pack = packIds.find(id => id !== target.packs[0]);
        target.players[1] = conn;
        target.packs[1] = pack;
        room = target;
        side = 1;
        startMatch(room);
      } else if (m.t === 'cmd') {
        if (room && room.sim) room.sim.applyCommand(side, m.c);
      } else if (m.t === 'restart') {
        if (room && room.sim) {
          room.sim.reset(3, 'online', room.mapId);
          room.sim.state.paused = false;
          room.events = [];
          broadcast(room, { t: 'restarted' });
        }
      } else if (m.t === 'leave') {
        leave();
      }
    });
    conn.onClose(leave);
  }

  return { handleConnection, rooms };
}
