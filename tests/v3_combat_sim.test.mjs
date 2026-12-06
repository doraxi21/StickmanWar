import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import vm from 'node:vm';

function createMockBattlefield() {
  const noop = () => {};
  const ctx = {
    save: noop, restore: noop, translate: noop, scale: noop, rotate: noop,
    setTransform: noop, clearRect: noop, fillRect: noop, strokeRect: noop,
    drawImage: noop, beginPath: noop, moveTo: noop, lineTo: noop, stroke: noop,
    ellipse: noop, fill: noop, fillText: noop, measureText: () => ({ width: 60 }),
    imageSmoothingEnabled: false,
  };
  const canvas = {
    width: 1280, height: 720, style: {},
    getContext: () => ctx,
    addEventListener: noop,
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 1280, height: 720 }),
  };
  const sandbox = {
    window: { addEventListener: noop },
    Image: class MockImage { constructor() { this.complete = true; this.naturalWidth = 64; this.naturalHeight = 64; this.width = 64; this.height = 64; } },
    performance: { now: () => 0 },
    requestAnimationFrame: noop,
    Math, Set, Array, Object, Number, String, Boolean, Infinity, isNaN,
  };
  sandbox.window.window = sandbox.window;
  const code = readFileSync(resolve('animation/test/v3/v3_battlefield.js'), 'utf8');
  vm.runInNewContext(code, sandbox);
  return sandbox.window.createV3Battlefield({ canvas, minimapCanvas: null, onHudUpdate: noop });
}

test('v3 melee clash deals continuous damage across multiple swings without frame-lock deadlock', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  bf.setOrder('attack');
  // Clear miners so only controlled combatants remain
  dbg.getState().units.length = 0;

  dbg.spawnUnit('sword', 0, 1580, 280, true);
  dbg.spawnUnit('sword', 1, 1612, 280, true);

  // Simulate 6 seconds at 30fps (180 ticks) — two 100 HP swordsmen MUST kill at least one fighter!
  for (let i = 0; i < 180; i++) dbg.stepFixed(1 / 30);

  const st = dbg.getState();
  const survivors = st.units.filter(u => u.type === 'sword' && u.hp > 0);
  const corpses = st.corpses.filter(c => c.type === 'sword');
  assert.ok(corpses.length >= 1, `Expected continuous melee swings to kill at least 1 sword; got ${corpses.length} dead, survivors HP=${survivors.map(s => s.hp)}`);
});

test('v3 melee closes Y-offset gap cleanly instead of freezing in idle', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  bf.setOrder('attack');
  dbg.getState().enemyOrder = 'attack';
  dbg.getState().units.length = 0;

  // Offset by 48px vertically (previously triggered the 0.45 vs 1.15 Y-deadzone!)
  dbg.spawnUnit('sword', 0, 1595, 248, true);
  dbg.spawnUnit('sword', 1, 1605, 296, true);
  const enemy = dbg.getState().units[1];
  const initialHp = enemy.hp;

  for (let i = 0; i < 90; i++) dbg.stepFixed(1 / 30); // 3 seconds
  assert.ok(enemy.hp < initialHp, `Expected sword to close Y gap and deal damage; enemy HP still ${enemy.hp}/${initialHp}`);
});

test('v3 defending unit intercepts enemy attacking Player Statue regardless of staging position', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  bf.setOrder('defend');
  dbg.getState().enemyOrder = 'attack';
  dbg.getState().units.length = 0;

  // Player defender staged far forward (x=760), Enemy attacking Player Statue (x=400)
  dbg.spawnUnit('sparta', 0, 760, 280, true);
  dbg.spawnUnit('sword', 1, 400, 280, true);
  const defender = dbg.getState().units[0];

  for (let i = 0; i < 120; i++) dbg.stepFixed(1 / 30); // 4 seconds
  assert.ok(defender.x < 580, `Expected defender at x=760 to rush back toward Statue threat at x=400; ended at x=${defender.x.toFixed(1)}`);
});

test('v3 archer fires visible ballistic arrows and deals damage', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  bf.setOrder('attack');
  dbg.getState().units.length = 0;

  dbg.spawnUnit('archer', 0, 1420, 280, true);
  dbg.spawnUnit('giant', 1, 1600, 280, true);
  const giant = dbg.getState().units[1];
  let sawArrow = false;

  for (let i = 0; i < 150; i++) {
    dbg.stepFixed(1 / 30);
    if (dbg.getState().arrows.length > 0) sawArrow = true;
  }
  assert.ok(sawArrow, 'Expected archer to launch ballistic arrow objects');
  assert.ok(giant.hp < giant.maxHp, `Expected arrows to hit enemy giant; HP still ${giant.hp}/${giant.maxHp}`);
});

test('v3 Statue Shield spell absorbs incoming Statue damage before HP drops', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  const st = dbg.getState();
  st.gold = 1000;

  assert.equal(bf.buySpell('statueShield'), true);
  bf.armSpell('statueShield'); // Instant cast on Player Statue!
  assert.equal(st.statueShieldHp[0], 450);

  const hpBefore = st.hp[0];
  dbg.damageStatueIfNear(0, 380, 50, 200);
  assert.equal(st.hp[0], hpBefore, 'Statue HP should remain untouched while Statue Shield absorbs 200 dmg');
  assert.equal(st.statueShieldHp[0], 250, 'Statue Shield should drop from 450 to 250');
});

test('v3 miners cost 0 units while combat units use 1/1/2/4/4 conversion', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  // Default match starts with 1 miner per side -> 0 combat units!
  assert.equal(dbg.getPopUsed(0), 0);
  dbg.spawnUnit('miner', 0, 220, 268, true);
  assert.equal(dbg.getPopUsed(0), 0, 'Miners must NOT count toward the 24 unit limit');
  dbg.spawnUnit('sword', 0, 400, 280, true);
  dbg.spawnUnit('archer', 0, 410, 280, true);
  dbg.spawnUnit('sparta', 0, 420, 280, true);
  dbg.spawnUnit('mage', 0, 430, 280, true);
  dbg.spawnUnit('giant', 0, 440, 280, true);
  assert.equal(dbg.getPopUsed(0), 1 + 1 + 2 + 4 + 4);
});

test('v3 archer=3x Giant, mage=2.5x Giant range & missed arrows delete within 1.0s', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  assert.equal(dbg.SPECS.archer.range, dbg.GIANT_H * 3);
  assert.equal(dbg.SPECS.mage.range, Math.round(dbg.GIANT_H * 2.5));

  // Verify missed ground-stuck arrow disappears cleanly within 1.0s
  const st = dbg.getState();
  st.units.length = 0;
  st.arrows.push({
    side: 0, x: 1000, y: 279, prevX: 995, prevY: 278,
    vx: 400, vy: 120, groundY: 280, isArc: false, dmg: 12,
    stuck: false, stuckTimer: 1.0, angle: 0.2,
  });
  dbg.stepFixed(1 / 30);
  assert.equal(st.arrows.length, 1);
  assert.equal(st.arrows[0].stuck, true);
  for (let i = 0; i < 34; i++) dbg.stepFixed(1 / 30); // ~1.13s
  assert.equal(st.arrows.length, 0, 'Missed ground-stuck arrow should vanish within 1 second');
});

test('v3 directional spells are free on own half and capped at highest ally + 1 Giant on enemy half', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  const st = dbg.getState();
  st.gold = 2000;
  st.units.length = 0;
  dbg.spawnUnit('sword', 0, 1750, 280, true); // Furthest ally on enemy half at x=1750

  const bounds = dbg.getSpellXBounds(0);
  assert.equal(bounds.maxX, 1750 + dbg.GIANT_H);

  bf.buySpell('lightning');
  bf.buySpell('lightning');
  // Beyond limit (x=2200 > 1846) -> rejected, stock preserved!
  assert.equal(dbg.castSpellAt('lightning', 2200, 280, 0, false), false);
  assert.equal(st.spells.lightning, 2);
  // Within limit (x=1820 <= 1846) -> succeeds!
  assert.equal(dbg.castSpellAt('lightning', 1820, 280, 0, false), true);
  assert.equal(st.spells.lightning, 1);
  // Own half (x=600) -> always succeeds!
  assert.equal(dbg.castSpellAt('lightning', 600, 280, 0, false), true);
  assert.equal(st.spells.lightning, 0);
});

test('v3 defense anchor locks to furthest assigned gold mine + 1 Sword body (no jitter when miner walks)', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  // Starting miners spawn INSIDE Safe Zone (x <= 120 for player, x >= 3080 for bot)!
  const initMiners = dbg.getState().units.filter(u => u.type === 'miner');
  assert.ok(initMiners.find(m => m.side === 0).x <= 120, 'Starting player miner must emerge from Safe Zone');
  assert.ok(initMiners.find(m => m.side === 1).x >= 3080, 'Starting bot miner must emerge from Safe Zone');

  // Assign all 4 player miners -> furthest mine is x=1020 -> defense anchor = 1020 + SWORD_BODY (1052), independent of miner x!
  for (let i = 0; i < 3; i++) dbg.spawnUnit('miner', 0, 24, 268, true);
  assert.equal(dbg.getDefenseFrontX(0), 1020 + dbg.SWORD_BODY);
});

test('v3 miner retreats automatically when hit even with friendly soldiers present', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  const st = dbg.getState();
  st.units.length = 0;

  // Player miner at mine #2 (x=580) surrounded by 3 friendly swordsmen
  dbg.spawnUnit('miner', 0, 580, 318, true);
  for (let i = 0; i < 3; i++) dbg.spawnUnit('sword', 0, 620, 290 + i * 10, true);
  const miner = st.units[0];
  dbg.damageUnit(miner, 15, 650, false);
  assert.ok(miner.hurtRetreatTimer > 0, 'Damaged miner should trigger hurtRetreatTimer');

  const startX = miner.x;
  for (let i = 0; i < 60; i++) dbg.stepFixed(1 / 30); // 2 seconds
  assert.ok(miner.x < startX - 40, `Hurt miner must retreat toward Safe Zone even with allies nearby; x=${miner.x.toFixed(1)} vs ${startX}`);
});

test('v3 bot units across enemy half stay committed, 0-50% low-unit/low-gold retreats, and crate collector stays exempt', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  const st = dbg.getState();
  st.units.length = 0;
  st.hp[1] = 800;         // 32% HP -> Phase 3 (0-50% tier!)
  st.enemyGold = 400;     // < 1500 gold
  st.botDecisionTimer = 0;

  // 1 bot sword ALREADY across CENTER_X (x=1200) + 1 bot sword still on Bot half (x=2400)
  dbg.spawnUnit('sword', 1, 1200, 280, true);
  dbg.spawnUnit('sword', 1, 2400, 280, true);
  dbg.spawnUnit('sword', 0, 900, 280, true);
  const committedBot = st.units[0];
  const homeBot = st.units[1];

  for (let i = 0; i < 60; i++) dbg.stepFixed(1 / 30);
  assert.equal(st.enemyOrder, 'retreat', 'Bot at 0-50% HP with <=12 units & <1500 gold must proactively retreat');
  assert.equal(committedBot.committedAcross, true, 'Bot unit across CENTER_X must be marked committedAcross');
  assert.ok(committedBot.x < 1180, `Committed Bot unit across CENTER_X must keep attacking forward, not turn back! x=${committedBot.x.toFixed(1)}`);
  assert.ok(homeBot.x > 2450, `Bot unit still on Bot half should retreat to Safe Zone; x=${homeBot.x.toFixed(1)}`);

  // Now spawn a landed Supply Crate behind committedBot at x=1550: committedBot is closest -> exempt from committedAcross and runs to crate!
  st.crate = { x: 1550, y: 280, dropY: 280, rewardType: 'gold', carrierId: null };
  const xBeforeCrate = committedBot.x;
  for (let i = 0; i < 30; i++) dbg.stepFixed(1 / 30);
  assert.ok(committedBot.x > xBeforeCrate + 20, `Crate runner must be exempt from committedAcross and head toward crate; ${committedBot.x.toFixed(1)} vs ${xBeforeCrate.toFixed(1)}`);
});

test('v3 bot at 0-50% HP with >=1500 gold does NOT retreat and keeps recruiting', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  const st = dbg.getState();
  st.units.length = 0;
  st.hp[1] = 800;         // 32% HP -> Phase 3
  st.enemyGold = 2500;    // Rich gold (>= 1500!)
  st.botDecisionTimer = 0;
  dbg.spawnUnit('sword', 1, 2500, 280, true);
  dbg.spawnUnit('sword', 0, 1200, 280, true);

  for (let i = 0; i < 60; i++) dbg.stepFixed(1 / 30);
  assert.notEqual(st.enemyOrder, 'retreat', 'Bot with >=1500 gold must NOT retreat at 0-50% HP');
  assert.ok(st.units.filter(u => u.side === 1).length > 1, 'Bot with >=1500 gold should keep recruiting troops');
});

test('v3 bot aggressively attacks when dominant and deploys archers/mages out of base', () => {
  const bf = createMockBattlefield();
  const dbg = bf._debug;
  const st = dbg.getState();
  st.units.length = 0;
  st.botDecisionTimer = 0;

  // Player has only 1 sword; Bot has a dominant 7-unit army with Archers & Mages
  dbg.spawnUnit('sword', 0, 1100, 280, true);
  for (let i = 0; i < 4; i++) dbg.spawnUnit('sword', 1, 2900, 260 + i * 15, true);
  dbg.spawnUnit('archer', 1, 3120, 270, true);
  dbg.spawnUnit('archer', 1, 3120, 295, true);
  dbg.spawnUnit('mage', 1, 3120, 285, true);

  for (let i = 0; i < 120; i++) dbg.stepFixed(1 / 30); // 4 seconds
  assert.equal(st.enemyOrder, 'attack', 'Dominant Bot should aggressively switch to attack');
  const botRanged = st.units.filter(u => u.side === 1 && (u.type === 'archer' || u.type === 'mage'));
  assert.ok(botRanged.some(u => u.x < 3050), 'Bot archers/mages should leave Safe Zone and advance');
});
