// Authoritative Online/LAN 1v1 Room Manager:
// - Public room list (n x 1) with 6-char displayCode, optional password, and hidden 6-char inviteCode
// - Dedicated waiting room (map, pause limit, live room name/password edit, exclusive packs, kick, ready)
// - Shared pause cooldown (20s), per-side pause cap, pauser-only resume with synced 3-2-1 countdown
// - Mutual consent voting for Return to Room and Quick Restart

import { createSimulation } from '../src/engine/simulation.js';
import { getPlayablePackIds } from '../src/config/packs.js';
import { MAPS } from '../src/config/maps.js';

const SIM_DT = 1 / 60;
const SEND_HZ = 20;
const CODE_LEN = 6;
const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const ALLOWED_PAUSE_LIMITS = new Set([0, 1, 2, 3, -1]);

const SKIP_KEYS = new Set([
  'selectedIds', 'snowflakes', 'recentBotDeaths', 'armedSpell', 'microMode', 'microOrderMode',
  'botFlexUnit', 'botPhase', 'botUnderAttack', 'botLastStatueHitTime', 'botBurstMode',
  'botTierGoldCd', 'botGoldBurstTimer', 'botGoldBurstRate', 'botTierFreeSpellCd',
  'botTierFreeUnitsCd', 'botDecisionTimer', 'botTrainTimer', 'botSpellTimer',
  'stageTitle', 'hpMilestones',
]);

function snapshotReplacer(key, value) {
  if (SKIP_KEYS.has(key)) return undefined;
  if (typeof value === 'number' && !Number.isInteger(value)) return Math.round(value * 100) / 100;
  return value;
}

export function serializeSnapshot(state, events, pauseMeta = null) {
  return JSON.stringify({ t: 'snap', state, events, pauseMeta }, snapshotReplacer);
}

function cleanText(val, maxLen, fallback = '') {
  const s = String(val ?? '').replace(/\s+/g, ' ').trim().slice(0, maxLen);
  return s || fallback;
}

function cleanPassword(val) {
  return String(val ?? '').trim().slice(0, 24);
}

function parsePauseLimit(val, fallback = 3) {
  const n = Number(val);
  return ALLOWED_PAUSE_LIMITS.has(n) ? n : fallback;
}

export function createRoomManager({
  log = console.log,
  pauseCooldownMs = 20_000,
  resumeCountdownMs = 3_000,
  matchPrepMs = 15_000,
  loadTimeoutMs = 12_000,
} = {}) {
  const rooms = new Map();       // displayCode -> room
  const inviteIndex = new Map(); // inviteCode  -> room
  const usedCodes = new Set();   // union of all active displayCodes & inviteCodes
  const clients = new Set();     // all connected clients ({ conn, room, side })
  const matchQueue = [];         // FIFO matchmaking queue [{ cl, name, pack }]
  const packIds = getPlayablePackIds();
  const mapIds = Object.keys(MAPS);

  function generateUniqueCode() {
    let code;
    do {
      code = Array.from({ length: CODE_LEN }, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('');
    } while (usedCodes.has(code));
    usedCodes.add(code);
    return code;
  }

  function randomSecret(len = 12) {
    return Array.from({ length: len }, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('');
  }

  function send(conn, msg) {
    if (conn && !conn.closed) conn.send(typeof msg === 'string' ? msg : JSON.stringify(msg));
  }

  function broadcastRoom(room, msg) {
    const text = typeof msg === 'string' ? msg : JSON.stringify(msg);
    for (const c of room.players) if (c) send(c.conn, text);
  }

  function getPublicRoomList() {
    const list = [];
    for (const r of rooms.values()) {
      if (r.phase !== 'lobby' || r.isMatchmade) continue;
      list.push({
        displayCode: r.displayCode,
        name: r.name,
        mapId: r.mapId,
        hasPassword: r.password.length > 0,
        players: r.players.filter(Boolean).length,
      });
    }
    return list;
  }

  function removeFromQueue(cl) {
    const idx = matchQueue.findIndex(item => item.cl === cl);
    if (idx >= 0) matchQueue.splice(idx, 1);
  }

  function broadcastRoomList() {
    const payload = JSON.stringify({ t: 'rooms', rooms: getPublicRoomList() });
    for (const cl of clients) {
      if (!cl.room) send(cl.conn, payload);
    }
  }

  function sendRoomState(room) {
    const prepMs = room.prepEndsAt > 0 ? Math.max(0, Math.round(room.prepEndsAt - performance.now())) : 0;
    for (let side = 0; side < 2; side++) {
      const cl = room.players[side];
      if (!cl) continue;
      send(cl.conn, {
        t: 'roomState',
        mySide: side,
        room: {
          displayCode: room.displayCode,
          inviteCode: room.inviteCode,
          name: room.name,
          hasPassword: room.password.length > 0,
          // Normal host can inspect/edit password; matchmade password is hidden from BOTH players
          ...(!room.isMatchmade && side === 0 ? { password: room.password } : {}),
          isMatchmade: !!room.isMatchmade,
          prepMs,
          mapId: room.mapId,
          pauseLimit: room.pauseLimit,
          phase: room.phase,
          players: [
            room.players[0] ? { name: room.names[0], pack: room.packs[0], ready: room.isMatchmade ? room.ready[0] : true } : null,
            room.players[1] ? { name: room.names[1], pack: room.packs[1], ready: room.ready[1] } : null,
          ],
        },
      });
    }
  }

  function getPauseMeta(room, now = performance.now()) {
    return {
      pausedBy: room.pausedBy,
      resumeMs: room.resumeUntil > 0 ? Math.max(0, Math.round(room.resumeUntil - now)) : 0,
      pauseUsed: [...room.pauseUsed],
      pauseLimit: room.pauseLimit,
    };
  }

  function emitSnapshotNow(room) {
    if (!room.sim) return;
    const events = room.events;
    room.events = [];
    broadcastRoom(room, serializeSnapshot(room.sim.state, events, getPauseMeta(room)));
  }

  function resetBattleState(room) {
    room.events = [];
    room.pauseUsed = [0, 0];
    room.pausedBy = null;
    room.resumeUntil = 0;
    room.nextPauseAllowedAt = 0;
    room.pendingVote = null;
    if (!room.sim) {
      room.sim = createSimulation({
        stage: 3,
        mode: 'online',
        mapId: room.mapId,
        onEvent(type, data) { room.events.push({ type, data }); },
      });
    } else {
      room.sim.reset(3, 'online', room.mapId);
    }
    room.sim.state.paused = false;
  }

  function clearRoomTimers(room) {
    if (room.timer) clearInterval(room.timer);
    room.timer = null;
    if (room.prepTimer) clearInterval(room.prepTimer);
    room.prepTimer = null;
    if (room.loadTimer) clearTimeout(room.loadTimer);
    room.loadTimer = null;
  }

  function armMatchmadePrepTimer(room) {
    if (room.prepTimer) clearInterval(room.prepTimer);
    room.prepEndsAt = performance.now() + matchPrepMs;
    room.prepTimer = setInterval(() => {
      if (room.phase !== 'lobby') {
        clearInterval(room.prepTimer);
        room.prepTimer = null;
        return;
      }
      if (performance.now() >= room.prepEndsAt) {
        clearInterval(room.prepTimer);
        room.prepTimer = null;
        room.prepEndsAt = 0;
        beginLoading(room);
      }
    }, Math.min(250, Math.max(25, Math.floor(matchPrepMs / 6))));
    if (room.prepTimer.unref) room.prepTimer.unref();
  }

  function beginLoading(room) {
    if (room.phase === 'loading' || room.phase === 'battle') return;
    if (!room.players[0] || !room.players[1]) return;
    clearRoomTimers(room);
    room.prepEndsAt = 0;
    room.phase = 'loading';
    room.loadPcts = [0, 0];
    room.loadDone = [false, false];
    for (let side = 0; side < 2; side++) {
      const cl = room.players[side];
      if (!cl) continue;
      send(cl.conn, {
        t: 'loadingStart',
        side,
        packs: [...room.packs],
        names: [...room.names],
        mapId: room.mapId,
        displayCode: room.displayCode,
        pauseLimit: room.pauseLimit,
        isMatchmade: !!room.isMatchmade,
      });
    }
    broadcastRoomList();
    room.loadTimer = setTimeout(() => {
      room.loadTimer = null;
      if (room.phase === 'loading' && room.players[0] && room.players[1]) {
        startMatch(room);
      }
    }, loadTimeoutMs);
    if (room.loadTimer.unref) room.loadTimer.unref();
    log(`[room ${room.displayCode}] loading started (${room.packs.join(' vs ')}, ${room.mapId})`);
  }

  function startMatch(room) {
    clearRoomTimers(room);
    room.phase = 'battle';
    resetBattleState(room);
    for (let side = 0; side < 2; side++) {
      const cl = room.players[side];
      if (!cl) continue;
      send(cl.conn, {
        t: 'start',
        side,
        packs: [...room.packs],
        names: [...room.names],
        mapId: room.mapId,
        displayCode: room.displayCode,
        pauseLimit: room.pauseLimit,
      });
    }
    broadcastRoomList();

    let last = performance.now();
    let acc = 0;
    room.timer = setInterval(() => {
      const now = performance.now();
      if (room.resumeUntil > 0) {
        if (now >= room.resumeUntil) {
          room.resumeUntil = 0;
          room.sim.state.paused = false;
          room.nextPauseAllowedAt = now + pauseCooldownMs;
          last = now;
          acc = 0;
        } else {
          last = now;
          acc = 0;
        }
      } else if (!room.sim.state.paused) {
        acc = Math.min(acc + (now - last) / 1000, 0.25);
        last = now;
        while (acc >= SIM_DT) {
          room.sim.step(SIM_DT);
          acc -= SIM_DT;
        }
      } else {
        last = now;
        acc = 0;
      }
      emitSnapshotNow(room);
    }, 1000 / SEND_HZ);
    emitSnapshotNow(room);
    log(`[room ${room.displayCode}] match started (${room.packs.join(' vs ')}, ${room.mapId})`);
  }

  function returnRoomToLobby(room) {
    clearRoomTimers(room);
    room.sim = null;
    room.phase = 'lobby';
    room.ready = [false, false];
    room.pauseUsed = [0, 0];
    room.pausedBy = null;
    room.resumeUntil = 0;
    room.nextPauseAllowedAt = 0;
    room.pendingVote = null;
    if (room.isMatchmade) {
      room.mapId = mapIds[Math.floor(Math.random() * mapIds.length)];
      armMatchmadePrepTimer(room);
    }
    broadcastRoom(room, { t: 'returnedToRoom' });
    sendRoomState(room);
    broadcastRoomList();
    log(`[room ${room.displayCode}] returned to waiting room`);
  }

  function closeRoom(room, reason) {
    clearRoomTimers(room);
    room.sim = null;
    rooms.delete(room.displayCode);
    inviteIndex.delete(room.inviteCode);
    usedCodes.delete(room.displayCode);
    usedCodes.delete(room.inviteCode);
    log(`[room ${room.displayCode}] closed: ${reason}`);
  }

  function handlePauseCommand(room, side) {
    if (!room.sim || room.sim.state.winner !== null) return;
    const now = performance.now();
    // Already counting down 3-2-1 -> ignore clicks
    if (room.resumeUntil > 0) return;

    // Currently paused -> only the side who initiated pause can resume
    if (room.pausedBy !== null) {
      if (side !== room.pausedBy) {
        send(room.players[side]?.conn, { t: 'notice', msg: 'Đang chờ đối thủ tiếp tục trận đấu!', color: '#e8ba66' });
        return;
      }
      room.pausedBy = null;
      room.resumeUntil = now + resumeCountdownMs;
      emitSnapshotNow(room);
      return;
    }

    // Requesting a fresh pause -> validate shared 20s cooldown & per-side limit
    if (now < room.nextPauseAllowedAt) {
      const waitSec = Math.max(1, Math.ceil((room.nextPauseAllowedAt - now) / 1000));
      send(room.players[side]?.conn, { t: 'notice', msg: `Cần chờ thêm ${waitSec}s nữa mới có thể tạm dừng!`, color: '#e99981' });
      return;
    }
    if (room.pauseLimit >= 0 && room.pauseUsed[side] >= room.pauseLimit) {
      const msg = room.pauseLimit === 0
        ? 'Phòng này không cho phép tạm dừng!'
        : `Bạn đã dùng hết ${room.pauseLimit} lượt tạm dừng!`;
      send(room.players[side]?.conn, { t: 'notice', msg, color: '#e99981' });
      return;
    }

    room.pauseUsed[side]++;
    room.pausedBy = side;
    room.sim.state.paused = true;
    emitSnapshotNow(room);
  }

  function handleConnection(conn) {
    const cl = { conn, room: null, side: -1 };
    clients.add(cl);

    function detachGuest(room, notifyMsg = null, msgType = 'kicked') {
      const guest = room.players[1];
      if (!guest) return;
      room.players[1] = null;
      room.packs[1] = null;
      room.names[1] = null;
      room.ready[1] = false;
      guest.room = null;
      guest.side = -1;
      if (notifyMsg) send(guest.conn, { t: msgType, msg: notifyMsg });
      send(guest.conn, { t: 'rooms', rooms: getPublicRoomList() });
    }

    function leave() {
      const r = cl.room;
      if (!r) return;
      const mySide = cl.side;
      cl.room = null;
      cl.side = -1;
      r.players[mySide] = null;

      if (r.phase === 'lobby' && !r.isMatchmade && mySide === 1) {
        // Guest leaves normal waiting room -> Host stays in waiting room!
        r.packs[1] = null;
        r.names[1] = null;
        r.ready[1] = false;
        sendRoomState(r);
        broadcastRoomList();
        return;
      }

      const other = r.players[1 - mySide];
      if (other) {
        other.room = null;
        other.side = -1;
        if (r.phase === 'lobby') {
          send(other.conn, { t: 'roomClosed', msg: r.isMatchmade ? 'Đối thủ đã rời phòng ghép trận.' : 'Chủ phòng đã hủy phòng.' });
        } else if (r.phase === 'loading') {
          send(other.conn, { t: 'opponentLeft', msg: 'Đối thủ đã thoát khi đang tải trận.' });
        } else {
          send(other.conn, { t: 'opponentLeft', msg: 'Đối thủ đã thoát trận.' });
        }
      }
      closeRoom(r, `side ${mySide} left (${r.phase})`);
      broadcastRoomList();
    }

    function joinTarget(target, nick, requestedPack) {
      leave();
      let pack = packIds.includes(requestedPack) ? requestedPack : packIds[0];
      if (pack === target.packs[0]) pack = packIds.find(id => id !== target.packs[0]);
      target.players[1] = cl;
      target.names[1] = cleanText(nick, 16, 'Khách');
      target.packs[1] = pack;
      target.ready[1] = false;
      cl.room = target;
      cl.side = 1;
      sendRoomState(target);
      broadcastRoomList();
      log(`[room ${target.displayCode}] guest "${target.names[1]}" joined`);
    }

    // Push current room list right on connect
    send(conn, { t: 'rooms', rooms: getPublicRoomList() });

    conn.onMessage(text => {
      let m;
      try { m = JSON.parse(text); } catch { return; }
      if (!m || typeof m !== 'object') return;

      if (m.t === 'list') {
        send(conn, { t: 'rooms', rooms: getPublicRoomList() });
      } else if (m.t === 'queueJoin') {
        leave();
        removeFromQueue(cl);
        for (let i = matchQueue.length - 1; i >= 0; i--) {
          if (matchQueue[i].cl.conn.closed) matchQueue.splice(i, 1);
        }
        const nick = cleanText(m.name, 16, 'ChiếnBinh');
        const pack = packIds.includes(m.pack) ? m.pack : packIds[0];
        matchQueue.push({ cl, name: nick, pack });
        if (matchQueue.length < 2) {
          send(conn, { t: 'queueStatus', searching: true });
          log(`[queue] "${nick}" joined (waiting=${matchQueue.length})`);
        } else {
          const p0 = matchQueue.shift();
          const p1 = matchQueue.shift();
          const displayCode = generateUniqueCode();
          const inviteCode = generateUniqueCode();
          const p1Pack = p1.pack === p0.pack ? packIds.find(id => id !== p0.pack) : p1.pack;
          const r = {
            displayCode,
            inviteCode,
            name: `Ghép Trận #${displayCode}`,
            password: randomSecret(12),
            isMatchmade: true,
            mapId: mapIds[Math.floor(Math.random() * mapIds.length)],
            pauseLimit: 2,
            phase: 'lobby',
            players: [p0.cl, p1.cl],
            names: [p0.name, p1.name],
            packs: [p0.pack, p1Pack],
            ready: [false, false],
            prepEndsAt: 0,
            prepTimer: null,
            loadTimer: null,
            loadPcts: [0, 0],
            loadDone: [false, false],
            sim: null,
            timer: null,
            events: [],
            pauseUsed: [0, 0],
            pausedBy: null,
            resumeUntil: 0,
            nextPauseAllowedAt: 0,
            pendingVote: null,
          };
          rooms.set(displayCode, r);
          inviteIndex.set(inviteCode, r);
          p0.cl.room = r; p0.cl.side = 0;
          p1.cl.room = r; p1.cl.side = 1;
          send(p0.cl.conn, { t: 'queueStatus', searching: false });
          send(p1.cl.conn, { t: 'queueStatus', searching: false });
          armMatchmadePrepTimer(r);
          sendRoomState(r);
          log(`[matchmake ${displayCode}] paired "${p0.name}" vs "${p1.name}" (${r.mapId})`);
        }
      } else if (m.t === 'queueLeave') {
        removeFromQueue(cl);
        send(conn, { t: 'queueStatus', searching: false });
      } else if (m.t === 'create') {
        leave();
        removeFromQueue(cl);
        const hostName = cleanText(m.name, 16, 'Chủ phòng');
        const roomName = cleanText(m.roomName, 28, `Phòng của ${hostName}`);
        const password = cleanPassword(m.password);
        const pack = packIds.includes(m.pack) ? m.pack : packIds[0];
        const mapId = MAPS[m.mapId] ? m.mapId : '03_frost';
        const pauseLimit = parsePauseLimit(m.pauseLimit, 3);
        const displayCode = generateUniqueCode();
        const inviteCode = generateUniqueCode();
        const r = {
          displayCode,
          inviteCode,
          name: roomName,
          password,
          isMatchmade: false,
          mapId,
          pauseLimit,
          phase: 'lobby',
          players: [cl, null],
          names: [hostName, null],
          packs: [pack, null],
          ready: [true, false],
          prepEndsAt: 0,
          prepTimer: null,
          loadTimer: null,
          loadPcts: [0, 0],
          loadDone: [false, false],
          sim: null,
          timer: null,
          events: [],
          pauseUsed: [0, 0],
          pausedBy: null,
          resumeUntil: 0,
          nextPauseAllowedAt: 0,
          pendingVote: null,
        };
        rooms.set(displayCode, r);
        inviteIndex.set(inviteCode, r);
        cl.room = r;
        cl.side = 0;
        sendRoomState(r);
        broadcastRoomList();
        log(`[room ${displayCode}] created by "${hostName}" (locked=${password.length > 0})`);
      } else if (m.t === 'join') {
        removeFromQueue(cl);
        const displayCode = String(m.displayCode || '').trim().toUpperCase();
        const target = rooms.get(displayCode);
        if (!target || target.phase !== 'lobby' || target.isMatchmade) {
          send(conn, { t: 'error', msg: 'Phòng không tồn tại hoặc đã bắt đầu.' });
          return;
        }
        if (target.players[1]) {
          send(conn, { t: 'error', msg: 'Phòng đã đủ 2 người.' });
          return;
        }
        if (target.password.length > 0 && cleanPassword(m.password) !== target.password) {
          send(conn, { t: 'error', code: 'WRONG_PASSWORD', msg: 'Mật khẩu phòng không đúng!' });
          return;
        }
        joinTarget(target, m.name, m.pack);
      } else if (m.t === 'quickJoin') {
        removeFromQueue(cl);
        const code = String(m.code || '').trim().toUpperCase();
        const target = inviteIndex.get(code);
        if (!target || target.phase !== 'lobby' || target.isMatchmade) {
          send(conn, { t: 'error', msg: `Không tìm thấy phòng với mã vào nhanh "${code || '(trống)'}".` });
          return;
        }
        if (target.players[1]) {
          send(conn, { t: 'error', msg: 'Phòng đã đủ 2 người.' });
          return;
        }
        joinTarget(target, m.name, m.pack);
      } else if (m.t === 'updateRoom') {
        const r = cl.room;
        if (!r || r.isMatchmade || cl.side !== 0 || r.phase !== 'lobby') return;
        let rulesChanged = false;
        if (m.roomName !== undefined) r.name = cleanText(m.roomName, 28, r.name);
        if (m.password !== undefined) r.password = cleanPassword(m.password);
        if (m.mapId !== undefined && MAPS[m.mapId] && m.mapId !== r.mapId) {
          r.mapId = m.mapId;
          rulesChanged = true;
        }
        if (m.pauseLimit !== undefined) {
          const nextLim = parsePauseLimit(m.pauseLimit, r.pauseLimit);
          if (nextLim !== r.pauseLimit) {
            r.pauseLimit = nextLim;
            rulesChanged = true;
          }
        }
        if (rulesChanged && r.players[1]) r.ready[1] = false;
        sendRoomState(r);
        broadcastRoomList();
      } else if (m.t === 'pickPack') {
        const r = cl.room;
        if (!r || r.phase !== 'lobby') return;
        const pack = String(m.pack || '');
        if (!packIds.includes(pack)) return;
        if (r.packs[1 - cl.side] === pack) {
          send(conn, { t: 'notice', msg: 'Pack này đã được đối thủ chọn!', color: '#e99981' });
          return;
        }
        r.packs[cl.side] = pack;
        sendRoomState(r);
      } else if (m.t === 'ready') {
        const r = cl.room;
        if (!r || r.phase !== 'lobby') return;
        if (r.isMatchmade) {
          r.ready[cl.side] = typeof m.value === 'boolean' ? m.value : !r.ready[cl.side];
          if (r.ready[0] && r.ready[1]) {
            beginLoading(r);
          } else {
            sendRoomState(r);
          }
          return;
        }
        if (cl.side !== 1) return;
        r.ready[1] = typeof m.value === 'boolean' ? m.value : !r.ready[1];
        sendRoomState(r);
      } else if (m.t === 'kick') {
        const r = cl.room;
        if (!r || r.isMatchmade || cl.side !== 0 || r.phase !== 'lobby' || !r.players[1]) return;
        detachGuest(r, 'Chủ phòng đã mời bạn ra khỏi phòng.', 'kicked');
        sendRoomState(r);
        broadcastRoomList();
      } else if (m.t === 'start') {
        const r = cl.room;
        if (!r || r.isMatchmade || cl.side !== 0 || r.phase !== 'lobby') return;
        if (!r.players[1]) { send(conn, { t: 'notice', msg: 'Chưa có người chơi thứ 2 vào phòng!', color: '#e99981' }); return; }
        if (!r.ready[1]) { send(conn, { t: 'notice', msg: 'Người chơi thứ 2 chưa Sẵn sàng!', color: '#e99981' }); return; }
        if (r.packs[0] === r.packs[1]) { send(conn, { t: 'notice', msg: 'Hai bên không được chọn trùng Pack!', color: '#e99981' }); return; }
        beginLoading(r);
      } else if (m.t === 'loadProgress') {
        const r = cl.room;
        if (!r || r.phase !== 'loading' || cl.side < 0) return;
        const pct = Math.max(0, Math.min(100, Math.round(Number(m.pct) || 0)));
        r.loadPcts[cl.side] = Math.max(r.loadPcts[cl.side], pct);
        broadcastRoom(r, { t: 'loadState', pcts: [...r.loadPcts], done: [...r.loadDone] });
      } else if (m.t === 'loadReady') {
        const r = cl.room;
        if (!r || r.phase !== 'loading' || cl.side < 0) return;
        r.loadPcts[cl.side] = 100;
        r.loadDone[cl.side] = true;
        broadcastRoom(r, { t: 'loadState', pcts: [...r.loadPcts], done: [...r.loadDone] });
        if (r.loadDone[0] && r.loadDone[1]) startMatch(r);
      } else if (m.t === 'cmd') {
        const r = cl.room;
        if (!r || r.phase !== 'battle' || !r.sim || !m.c || typeof m.c !== 'object') return;
        if (m.c.type === 'pause') {
          handlePauseCommand(r, cl.side);
          return;
        }
        // Ignore combat/economy commands while paused or counting down
        if (r.sim.state.paused || r.resumeUntil > 0) return;
        r.sim.applyCommand(cl.side, m.c);
      } else if (m.t === 'request') {
        const r = cl.room;
        if (!r || r.phase !== 'battle') return;
        const kind = m.kind;
        if (kind !== 'returnRoom' && kind !== 'quickRestart') return;
        if (r.pendingVote) {
          if (r.pendingVote.from !== cl.side && r.pendingVote.kind === kind) {
            // Mutual simultaneous agreement!
            r.pendingVote = null;
            broadcastRoom(r, { t: 'voteState', kind: null, from: null });
            if (kind === 'returnRoom') returnRoomToLobby(r);
            else {
              resetBattleState(r);
              broadcastRoom(r, { t: 'restarted' });
              emitSnapshotNow(r);
            }
            return;
          }
          send(conn, { t: 'notice', msg: 'Đang có yêu cầu chờ phản hồi!', color: '#e8ba66' });
          return;
        }
        r.pendingVote = { kind, from: cl.side };
        broadcastRoom(r, { t: 'voteState', kind, from: cl.side });
      } else if (m.t === 'voteRespond') {
        const r = cl.room;
        if (!r || r.phase !== 'battle' || !r.pendingVote) return;
        const accept = !!m.accept;
        const { kind, from } = r.pendingVote;
        if (cl.side === from) {
          // Requester can cancel their own pending request
          if (!accept) {
            r.pendingVote = null;
            broadcastRoom(r, { t: 'voteState', kind: null, from: null });
          }
          return;
        }
        r.pendingVote = null;
        broadcastRoom(r, { t: 'voteState', kind: null, from: null });
        if (!accept) {
          send(r.players[from]?.conn, { t: 'notice', msg: 'Đối thủ đã từ chối yêu cầu.', color: '#e99981' });
          return;
        }
        if (kind === 'returnRoom') {
          returnRoomToLobby(r);
        } else if (kind === 'quickRestart') {
          resetBattleState(r);
          broadcastRoom(r, { t: 'restarted' });
          emitSnapshotNow(r);
        }
      } else if (m.t === 'chat') {
        const r = cl.room;
        if (!r || cl.side < 0) return;
        const text = cleanText(m.text, 120);
        if (!text) return;
        const now = performance.now();
        if (cl.lastChatAt && now - cl.lastChatAt < 250) return;
        cl.lastChatAt = now;
        broadcastRoom(r, {
          t: 'chat',
          side: cl.side,
          name: r.names[cl.side] || `Phe ${cl.side + 1}`,
          pack: r.packs[cl.side] || 'order',
          text,
        });
      } else if (m.t === 'leave') {
        removeFromQueue(cl);
        leave();
      }
    });

    conn.onClose(() => {
      clients.delete(cl);
      removeFromQueue(cl);
      leave();
    });
  }

  return { handleConnection, rooms, inviteIndex, matchQueue };
}
