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
