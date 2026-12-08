import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { readFileSync } from 'node:fs';
import { setTimeout as delay } from 'node:timers/promises';
import { createOnlineClient, mirrorState } from '../src/net/online_client.js';
import { createRoomManager } from '../server/rooms.mjs';
import { createPlayerProfile } from '../src/ui/player_profile.js';
import { bindScreens } from '../src/ui/screens.js';

function createMockConn() {
  let onMsg = () => {};
  let onCls = () => {};
  const inbox = [];
  let closed = false;
  return {
    inbox,
    send(text) { inbox.push(JSON.parse(text)); },
    emit(msg) { onMsg(JSON.stringify(msg)); },
    close() { if (!closed) { closed = true; onCls(); } },
    onMessage(fn) { onMsg = fn; },
    onClose(fn) { onCls = fn; },
    get closed() { return closed; },
    last(type) {
      for (let i = inbox.length - 1; i >= 0; i--) {
        if (!type || inbox[i].t === type) return inbox[i];
      }
      return null;
    },
  };
}

test('game initializes both simulations before binding the battle canvas', async () => {
  globalThis.window = { addEventListener() {} };
  const reachedCanvas = new Error('reached canvas');
  globalThis.document = { getElementById(id) { assert.equal(id, 'battle'); throw reachedCanvas; } };
  try {
    await assert.rejects(import('../src/main.js'), error => error === reachedCanvas);
  } finally {
    delete globalThis.window;
    delete globalThis.document;
  }
});

test('player profile stores and reloads nickname independently per browser storage', () => {
  const store = new Map();
  const storage = {
    getItem(k) { return store.has(k) ? store.get(k) : null; },
    setItem(k, v) { store.set(k, v); },
  };
  const p1 = createPlayerProfile(storage);
  assert.ok(p1.getName().length > 0);
  p1.setName('  Hieu Pro  ');
  assert.equal(p1.getName(), 'Hieu Pro');
  const p2 = createPlayerProfile(storage);
  assert.equal(p2.getName(), 'Hieu Pro');
});

test('mirrorState flips side-1 popup altText and altColor cleanly', () => {
  const s = {
    units: [], corpses: [], arrows: [], spears: [], fireballs: [], iceZones: [],
    mageExplosions: [], mushrooms: [], lightnings: [], chestBursts: [], sparks: [],
    popups: [
      { x: 2820, y: 200, text: 'ĐỐI THỦ KHIÊN TƯỢNG!', color: '#f87171', altText: 'KHIÊN TƯỢNG +450!', altColor: '#38bdf8' },
    ],
    mines: [
      { side: 0, x: 265, y: 268 },
      { side: 1, x: 2935, y: 268 },
    ],
    gold: 500, enemyGold: 700,
    spells: { shield: 1 }, botSpells: { shield: 2 },
    order: 'defend', enemyOrder: 'attack',
    toast: { text: 'A' }, toast2: { text: 'B' },
    hp: [2500, 1800], maxHp: [2500, 2500],
    statueShieldHp: [0, 450], statueShieldTimer: [0, 15],
    winner: 1,
  };
  mirrorState(s);
  assert.equal(s.popups[0].x, 380);
  assert.equal(s.popups[0].text, 'KHIÊN TƯỢNG +450!');
  assert.equal(s.popups[0].color, '#38bdf8');
  assert.equal(s.winner, 0);
  assert.equal(s.gold, 700);
  assert.equal(s.toast.text, 'B');
});

test('mirrorState preserves neutral Chaos Demon side=2, flips targetSide, mirrors meteors, and swaps spellCds', () => {
  const s = {
    units: [{ id: 1, side: 2, type: 'demon', x: 1520, y: 280, facing: -1, targetSide: 0, mine: -1 }],
    corpses: [{ type: 'demon', side: 2, x: 1500, y: 280, facing: -1 }],
    arrows: [], spears: [], fireballs: [], iceZones: [],
    meteors: [{ x: 1000, y: 270, warnTimer: 0.5, maxWarn: 1.1, fallT: 0, radius: 75, dmg: 70 }],
    mageExplosions: [], mushrooms: [], lightnings: [], chestBursts: [], sparks: [], popups: [],
    mines: [{ side: 0, x: 265, y: 268 }, { side: 1, x: 2935, y: 268 }],
    gold: 500, enemyGold: 700,
    spells: { shield: 1 }, botSpells: { shield: 2 },
    spellCds: [{ shield: 1.5 }, { shield: 0.4 }],
    order: 'defend', enemyOrder: 'attack',
    toast: { text: 'a' }, toast2: { text: 'b' },
    hp: [2500, 2000], maxHp: [2500, 2500],
    statueShieldHp: [0, 0], statueShieldTimer: [0, 0],
    winner: null,
  };
  mirrorState(s);
  assert.equal(s.units[0].side, 2);
  assert.equal(s.units[0].targetSide, 1);
  assert.equal(s.units[0].x, 3200 - 1520);
  assert.equal(s.corpses[0].side, 2);
  assert.equal(s.meteors[0].x, 2200);
  assert.equal(s.spellCds[0].shield, 0.4);
  assert.equal(s.spellCds[1].shield, 1.5);
});

test('room manager: dual 6-char codes, password vs quickJoin bypass, live edits, exclusive packs, kick', () => {
  const mgr = createRoomManager({ log() {} });
  const host = createMockConn();
  const guest = createMockConn();
  const browser = createMockConn();
  mgr.handleConnection(host);
  mgr.handleConnection(guest);
  mgr.handleConnection(browser);

  // Create locked room
  host.emit({ t: 'create', name: 'HostA', roomName: 'Kèo Vui', password: 'secret', pack: 'order', mapId: '03_frost', pauseLimit: 2 });
  const hostState = host.last('roomState');
  assert.ok(hostState);
  const { displayCode, inviteCode } = hostState.room;
  assert.equal(displayCode.length, 6);
  assert.equal(inviteCode.length, 6);
  assert.notEqual(displayCode, inviteCode);
  assert.equal(hostState.room.password, 'secret');
  assert.equal(hostState.room.hasPassword, true);

  // Public list hides inviteCode and password
  const pubList = browser.last('rooms').rooms;
  assert.equal(pubList.length, 1);
  assert.equal(pubList[0].displayCode, displayCode);
  assert.equal(pubList[0].hasPassword, true);
  assert.equal(pubList[0].inviteCode, undefined);
  assert.equal(pubList[0].password, undefined);

  // Wrong password rejected; displayCode rejected in quickJoin
  guest.emit({ t: 'join', displayCode, password: 'wrong', name: 'GuestB', pack: 'order' });
  assert.equal(guest.last('error').code, 'WRONG_PASSWORD');
  guest.emit({ t: 'quickJoin', code: displayCode, name: 'GuestB', pack: 'order' });
  assert.ok(guest.last('error'));

  // QuickJoin with inviteCode bypasses password and auto-assigns non-duplicate pack
  guest.emit({ t: 'quickJoin', code: inviteCode, name: 'GuestB', pack: 'order' });
  const guestState = guest.last('roomState');
  assert.equal(guestState.mySide, 1);
  assert.equal(guestState.room.password, undefined); // guest never receives password string
  assert.notEqual(guestState.room.players[1].pack, 'order');

  // Exclusive pack rule prevents picking opponent pack
  guest.emit({ t: 'pickPack', pack: 'order' });
  assert.ok(guest.last('notice'));
  assert.notEqual(guest.last('roomState').room.players[1].pack, 'order');

  // Guest readies, host edits map/name/password -> codes stay fixed, guest ready resets
  guest.emit({ t: 'ready', value: true });
  assert.equal(host.last('roomState').room.players[1].ready, true);
  host.emit({ t: 'updateRoom', roomName: 'Kèo Mới', password: '', mapId: '05_volcanic_citadel', pauseLimit: 1 });
  const updated = host.last('roomState').room;
  assert.equal(updated.displayCode, displayCode);
  assert.equal(updated.inviteCode, inviteCode);
  assert.equal(updated.name, 'Kèo Mới');
  assert.equal(updated.hasPassword, false);
  assert.equal(updated.mapId, '05_volcanic_citadel');
  assert.equal(updated.pauseLimit, 1);
  assert.equal(updated.players[1].ready, false);

  // Host kicks guest -> guest gets kicked, host remains in room
  host.emit({ t: 'kick' });
  assert.ok(guest.last('kicked'));
  assert.equal(host.last('roomState').room.players[1], null);

  host.close();
  guest.close();
  browser.close();
});

test('room manager: pause limit, shared cooldown, pauser-only resume countdown, and consent voting', async () => {
  const mgr = createRoomManager({ log() {}, pauseCooldownMs: 220, resumeCountdownMs: 120 });
  const host = createMockConn();
  const guest = createMockConn();
  mgr.handleConnection(host);
  mgr.handleConnection(guest);

  host.emit({ t: 'create', name: 'H', roomName: 'PauseTest', password: '', pack: 'order', mapId: '03_frost', pauseLimit: 1 });
  const { inviteCode } = host.last('roomState').room;
  guest.emit({ t: 'quickJoin', code: inviteCode, name: 'G', pack: 'chaos' });
  guest.emit({ t: 'ready', value: true });
  host.emit({ t: 'start' });
  assert.ok(host.last('loadingStart'));
  host.emit({ t: 'loadReady' });
  assert.equal(host.last('start'), null); // waits until BOTH clients finish loading
  guest.emit({ t: 'loadReady' });
  assert.ok(host.last('start'));

  // Host pauses (uses 1/1 pause)
  host.emit({ t: 'cmd', c: { type: 'pause' } });
  let snap = host.last('snap');
  assert.equal(snap.state.paused, true);
  assert.equal(snap.pauseMeta.pausedBy, 0);

  // Guest cannot resume host's pause
  guest.emit({ t: 'cmd', c: { type: 'pause' } });
  assert.ok(guest.last('notice'));
  assert.equal(host.last('snap').pauseMeta.pausedBy, 0);

  // Host resumes -> enters synced countdown before unpausing
  host.emit({ t: 'cmd', c: { type: 'pause' } });
  snap = host.last('snap');
  assert.equal(snap.pauseMeta.pausedBy, null);
  assert.ok(snap.pauseMeta.resumeMs > 0);
  assert.equal(snap.state.paused, true);

  // Wait for countdown to finish
  await delay(180);
  assert.equal(host.last('snap').state.paused, false);

  // Guest tries to pause immediately -> blocked by shared cooldown
  guest.emit({ t: 'cmd', c: { type: 'pause' } });
  assert.match(guest.last('notice').msg, /chờ thêm/i);

  // Wait for shared cooldown -> host still blocked by 1/1 pause limit, guest succeeds!
  await delay(250);
  host.emit({ t: 'cmd', c: { type: 'pause' } });
  assert.match(host.last('notice').msg, /hết 1 lượt/i);
  guest.emit({ t: 'cmd', c: { type: 'pause' } });
  assert.equal(guest.last('snap').pauseMeta.pausedBy, 1);

  // Quick restart requires opponent consent
  host.emit({ t: 'request', kind: 'quickRestart' });
  assert.equal(guest.last('voteState').kind, 'quickRestart');
  guest.emit({ t: 'voteRespond', accept: false });
  assert.match(host.last('notice').msg, /từ chối/i);

  host.emit({ t: 'request', kind: 'quickRestart' });
  guest.emit({ t: 'voteRespond', accept: true });
  assert.ok(host.last('restarted'));
  assert.equal(host.last('snap').state.paused, false);

  // Return to room requires opponent consent and returns both to lobby without winner
  host.emit({ t: 'request', kind: 'returnRoom' });
  assert.equal(guest.last('voteState').kind, 'returnRoom');
  guest.emit({ t: 'voteRespond', accept: true });
  assert.ok(host.last('returnedToRoom'));
  assert.equal(host.last('roomState').room.phase, 'lobby');
  assert.equal(guest.last('roomState').room.players[1].ready, false);

  host.close();
  guest.close();
});

test('room manager: in-match chat broadcasts sender name, chosen pack, and trimmed text', () => {
  const mgr = createRoomManager({ log() {} });
  const host = createMockConn();
  const guest = createMockConn();
  mgr.handleConnection(host);
  mgr.handleConnection(guest);

  host.emit({ t: 'create', name: 'An', roomName: 'ChatRoom', password: '', pack: 'sylvan', mapId: '03_frost', pauseLimit: 3 });
  const { inviteCode } = host.last('roomState').room;
  guest.emit({ t: 'quickJoin', code: inviteCode, name: 'Binh', pack: 'inferno' });
  guest.emit({ t: 'ready', value: true });
  host.emit({ t: 'start' });
  host.emit({ t: 'loadReady' });
  guest.emit({ t: 'loadReady' });

  // Blank message ignored
  host.emit({ t: 'chat', text: '    ' });
  assert.equal(guest.last('chat'), null);

  // Valid chat includes sender nickname & pack id for color styling
  host.emit({ t: 'chat', text: '  chào bạn  ' });
  const msg1 = guest.last('chat');
  assert.equal(msg1.name, 'An');
  assert.equal(msg1.pack, 'sylvan');
  assert.equal(msg1.text, 'chào bạn');

  guest.emit({ t: 'chat', text: 'glhf!' });
  const msg2 = host.last('chat');
  assert.equal(msg2.name, 'Binh');
  assert.equal(msg2.pack, 'inferno');
  assert.equal(msg2.text, 'glhf!');

  host.close();
  guest.close();
});

test('room manager: matchmaking pairs 2 players into locked 15s prep room (fixed 2 pauses, hidden password, ready-only) and auto-loads on timeout or both ready', async () => {
  const mgr = createRoomManager({ log() {}, matchPrepMs: 140, loadTimeoutMs: 500 });
  const p1 = createMockConn();
  const p2 = createMockConn();
  const browser = createMockConn();
  mgr.handleConnection(p1);
  mgr.handleConnection(p2);
  mgr.handleConnection(browser);

  // First player enters queue
  p1.emit({ t: 'queueJoin', name: 'P1', pack: 'order' });
  assert.equal(p1.last('queueStatus').searching, true);

  // Second player triggers pairing
  p2.emit({ t: 'queueJoin', name: 'P2', pack: 'order' });
  const s1 = p1.last('roomState');
  const s2 = p2.last('roomState');
  assert.equal(s1.room.isMatchmade, true);
  assert.equal(s1.room.pauseLimit, 2);
  assert.equal(s1.room.hasPassword, true);
  assert.equal(s1.room.password, undefined); // password hidden from BOTH players
  assert.equal(s2.room.password, undefined);
  assert.ok(s1.room.prepMs > 0);
  assert.notEqual(s1.room.players[0].pack, s1.room.players[1].pack);
  // Matchmade rooms stay out of public list
  assert.equal(browser.last('rooms').rooms.length, 0);

  // Host edits & kick are ignored in matchmade rooms
  p1.emit({ t: 'updateRoom', roomName: 'Hacked', pauseLimit: 0 });
  assert.notEqual(p1.last('roomState').room.name, 'Hacked');
  assert.equal(p1.last('roomState').room.pauseLimit, 2);
  p1.emit({ t: 'kick' });
  assert.equal(p2.last('kicked'), null);

  // Both ready immediately transitions to synchronized loading phase
  p1.emit({ t: 'ready', value: true });
  assert.equal(p1.last('loadingStart'), null);
  p2.emit({ t: 'ready', value: true });
  assert.ok(p1.last('loadingStart'));
  assert.ok(p2.last('loadingStart'));

  p1.emit({ t: 'loadProgress', pct: 60 });
  assert.deepEqual(p2.last('loadState').pcts, [60, 0]);
  p1.emit({ t: 'loadReady' });
  assert.equal(p1.last('start'), null);
  p2.emit({ t: 'loadReady' });
  assert.ok(p1.last('start'));
  assert.ok(p2.last('start'));

  p1.close();
  p2.close();

  // Verify prep timer auto-starts loading when countdown expires without ready
  const p3 = createMockConn();
  const p4 = createMockConn();
  mgr.handleConnection(p3);
  mgr.handleConnection(p4);
  p3.emit({ t: 'queueJoin', name: 'P3', pack: 'sylvan' });
  p4.emit({ t: 'queueJoin', name: 'P4', pack: 'inferno' });
  assert.equal(p3.last('loadingStart'), null);
  await delay(220);
  assert.ok(p3.last('loadingStart'));
  assert.ok(p4.last('loadingStart'));

  p3.close();
  p4.close();
  browser.close();
});

test('style.css keeps battle-hud pass-through so top-bar Pause/Restart buttons stay fully clickable and styles dark scrollbars', () => {
  const css = readFileSync(new URL('../style.css', import.meta.url), 'utf8');
  assert.doesNotMatch(css, /\.battle-hud\s*>\s*\*\s*\{\s*pointer-events:\s*auto/);
  assert.match(css, /\.battle-chat-log::-webkit-scrollbar/);
  assert.match(css, /#matchmakeBtn,\s*#roomActionBtn/);
  assert.match(css, /\.start-arrow-btn[\s\S]*?white-space:\s*nowrap/);
});

test('bindScreens handles two consecutive online rounds (room -> battle -> return -> room -> battle) without runtime errors', () => {
  const prevDoc = globalThis.document;
  const prevWin = globalThis.window;
  const prevImg = globalThis.Image;
  const elements = new Map();
  const makeEl = (id = '') => ({
    id,
    value: '',
    textContent: '',
    innerHTML: '',
    disabled: false,
    type: 'text',
    src: '',
    style: {},
    dataset: {},
    children: [],
    classList: {
      set: new Set(),
      add(c) { this.set.add(c); },
      remove(c) { this.set.delete(c); },
      toggle(c, force) {
        if (force === undefined) this.set.has(c) ? this.set.delete(c) : this.set.add(c);
        else if (force) this.set.add(c);
        else this.set.delete(c);
      },
      contains(c) { return this.set.has(c); },
    },
    addEventListener() {},
    append(...nodes) { this.children.push(...nodes); },
    appendChild(n) { this.children.push(n); return n; },
    removeChild(n) { const i = this.children.indexOf(n); if (i >= 0) this.children.splice(i, 1); },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    closest() { return null; },
    focus() {},
    blur() {},
    getContext() { return { clearRect() {}, drawImage() {} }; },
  });
  globalThis.document = {
    activeElement: null,
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, makeEl(id));
      return elements.get(id);
    },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    createElement(tag) { return makeEl(tag); },
  };
  globalThis.window = { addEventListener() {} };
  globalThis.Image = class { set src(_) {} };

  try {
    const sim = { state: { stage: 3, paused: true, mode: 'online' }, reset() {}, notifyHud() {}, togglePause() {} };
    const renderer = { setBackdropMode() {}, setMap() {}, setPacks() {}, resetCamera() {} };
    const audio = { get: () => ({ bgmVolume: 70, sfxVolume: 85, bgmMuted: false, sfxMuted: false }), set() {}, playUiBlip() {} };
    const onlineCalls = [];
    const online = {
      client: {
        listRooms: () => Promise.resolve(),
        leaveRoom: () => onlineCalls.push('leaveRoom'),
        disconnect: () => onlineCalls.push('disconnect'),
        createRoom: () => Promise.resolve(),
        joinRoom: () => Promise.resolve(),
        quickJoin: () => Promise.resolve(),
        joinQueue: () => Promise.resolve(),
        leaveQueue: () => {},
        sendLoadProgress: () => {},
        sendLoadReady: () => onlineCalls.push('loadReady'),
        sendChat: () => {},
      },
      useOnline() {},
    };
    const ctrl = bindScreens({ sim, renderer, audio, online });
    const sampleRoom = {
      displayCode: 'AAAAAA', inviteCode: 'BBBBBB', name: 'R1', hasPassword: false,
      isMatchmade: false, prepMs: 0,
      mapId: '03_frost', pauseLimit: 3, phase: 'lobby',
      players: [{ name: 'Host', pack: 'order', ready: true }, { name: 'Guest', pack: 'chaos', ready: true }],
    };

    ctrl.setScreen('online');
    // Matchmade room locks name, password & disables eye button
    ctrl.onOnlineMessage({
      t: 'roomState', mySide: 0,
      room: { ...sampleRoom, isMatchmade: true, hasPassword: true, pauseLimit: 2, prepMs: 15000 },
    });
    assert.equal(ctrl.activeScreen, 'room');
    assert.equal(elements.get('roomNameInput').disabled, true);
    assert.equal(elements.get('roomPassInput').disabled, true);
    assert.equal(elements.get('roomPassEyeBtn').disabled, true);

    // Loading phase enters screenLoading and sends loadReady
    ctrl.onOnlineMessage({ t: 'loadingStart', side: 0, packs: ['order', 'chaos'], names: ['Host', 'Guest'], mapId: '03_frost' });
    assert.equal(ctrl.activeScreen, 'loading');
    assert.ok(onlineCalls.includes('loadReady'));

    // Round 1: battle -> return to room -> Round 2 roomState -> Round 2 start
    ctrl.onOnlineMessage({ t: 'start', side: 1, packs: ['order', 'chaos'], names: ['Host', 'Guest'], mapId: '03_frost' });
    assert.equal(ctrl.activeScreen, 'battle');
    assert.equal(elements.get('battleChat').classList.contains('hidden'), false);

    ctrl.onOnlineMessage({ t: 'returnedToRoom' });
    assert.equal(ctrl.activeScreen, 'room');
    ctrl.onOnlineMessage({ t: 'roomState', mySide: 1, room: sampleRoom });
    assert.equal(ctrl.activeScreen, 'room');
    ctrl.onOnlineMessage({ t: 'start', side: 1, packs: ['order', 'chaos'], names: ['Host', 'Guest'], mapId: '05_volcanic_citadel' });
    assert.equal(ctrl.activeScreen, 'battle');
  } finally {
    if (prevDoc === undefined) delete globalThis.document; else globalThis.document = prevDoc;
    if (prevWin === undefined) delete globalThis.window; else globalThis.window = prevWin;
    if (prevImg === undefined) delete globalThis.Image; else globalThis.Image = prevImg;
  }
});

test('two online clients create room, quickJoin via inviteCode, ready, start, and sync orders', { timeout: 10000 }, async t => {
  const server = spawn(process.execPath, ['server.mjs', '--lan'], {
    env: { ...process.env, STICKFRONT_PORT: '0' }, stdio: ['ignore', 'pipe', 'inherit'],
  });
  t.after(() => server.kill());
  const [banner] = await once(server.stdout, 'data');
  globalThis.location = new URL(String(banner).match(/http:\/\/127\.0\.0\.1:\d+/)[0]);
  t.after(() => { delete globalThis.location; });

  const invite = Promise.withResolvers();
  const guestReady = Promise.withResolvers();
  const started = Promise.withResolvers();

  const host = createOnlineClient({
    onMessage(m) {
      if (m.t === 'roomState') {
        invite.resolve(m.room.inviteCode);
        if (m.room.players[1]?.ready) guestReady.resolve();
      }
      if (m.t === 'loadingStart') host.sendLoadReady();
      if (m.t === 'start') started.resolve();
    },
  });
  const guest = createOnlineClient({
    onMessage(m) {
      if (m.t === 'roomState' && m.mySide === 1 && !m.room.players[1]?.ready) {
        guest.setReady(true);
      }
      if (m.t === 'loadingStart') guest.sendLoadReady();
    },
  });

  try {
    await host.createRoom({ name: 'Host', roomName: 'LAN Room', password: '123', pack: 'order', mapId: '03_frost', pauseLimit: 3 });
    await guest.quickJoin({ code: await invite.promise, name: 'Guest', pack: 'chaos' });
    await guestReady.promise;
    host.startMatch();
    await started.promise;

    for (let i = 0; i < 100 && guest.state.time === 0; i++) await delay(30);
    assert.ok(guest.state.time > 0);
    host.setOrder('attack');
    guest.setOrder('retreat');
    for (let i = 0; i < 100; i++) {
      if (host.state.enemyOrder === 'retreat' && guest.state.enemyOrder === 'attack') break;
      await delay(30);
    }
    assert.equal(host.state.enemyOrder, 'retreat');
    assert.equal(guest.state.enemyOrder, 'attack');
  } finally {
    host.leave();
    guest.leave();
  }
});

test('two real WebSocket clients pair instantly via matchmaking queue, ready, load, and enter battle', { timeout: 10000 }, async t => {
  const server = spawn(process.execPath, ['server.mjs', '--lan'], {
    env: { ...process.env, STICKFRONT_PORT: '0' }, stdio: ['ignore', 'pipe', 'inherit'],
  });
  t.after(() => server.kill());
  const [banner] = await once(server.stdout, 'data');
  globalThis.location = new URL(String(banner).match(/http:\/\/127\.0\.0\.1:\d+/)[0]);
  t.after(() => { delete globalThis.location; });

  const started0 = Promise.withResolvers();
  const started1 = Promise.withResolvers();

  const c0 = createOnlineClient({
    onMessage(m) {
      if (m.t === 'roomState' && m.room.isMatchmade && !m.room.players[m.mySide]?.ready) c0.setReady(true);
      if (m.t === 'loadingStart') c0.sendLoadReady();
      if (m.t === 'start') started0.resolve(m);
    },
  });
  const c1 = createOnlineClient({
    onMessage(m) {
      if (m.t === 'roomState' && m.room.isMatchmade && !m.room.players[m.mySide]?.ready) c1.setReady(true);
      if (m.t === 'loadingStart') c1.sendLoadReady();
      if (m.t === 'start') started1.resolve(m);
    },
  });

  try {
    await c0.joinQueue({ name: 'PlayerA', pack: 'order' });
    await c1.joinQueue({ name: 'PlayerB', pack: 'order' });
    const [s0, s1] = await Promise.all([started0.promise, started1.promise]);
    assert.equal(s0.displayCode, s1.displayCode);
    assert.notEqual(s0.packs[0], s0.packs[1]);
    assert.equal(s0.pauseLimit, 2);
  } finally {
    c0.leave();
    c1.leave();
  }
});

test('server exposes /health 200 OK and serves cacheable assets in cloud PORT mode', { timeout: 10000 }, async t => {
  const server = spawn(process.execPath, ['server.mjs'], {
    env: { ...process.env, PORT: '0' }, stdio: ['ignore', 'pipe', 'inherit'],
  });
  t.after(() => server.kill());
  const [banner] = await once(server.stdout, 'data');
  const baseUrl = String(banner).match(/http:\/\/127\.0\.0\.1:\d+/)[0];

  const healthRes = await fetch(`${baseUrl}/health`);
  assert.equal(healthRes.status, 200);
  assert.equal(await healthRes.text(), 'ok');

  const assetRes = await fetch(`${baseUrl}/assets/ui/logo_stickmanwar.png`, { method: 'HEAD' });
  assert.equal(assetRes.status, 200);
  assert.equal(assetRes.headers.get('cache-control'), 'public, no-cache');
  const etag = assetRes.headers.get('etag');
  assert.ok(etag && etag.startsWith('"'));

  const notModRes = await fetch(`${baseUrl}/assets/ui/logo_stickmanwar.png`, {
    headers: { 'If-None-Match': etag },
  });
  assert.equal(notModRes.status, 304);
});
