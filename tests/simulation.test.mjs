import test from 'node:test';
import assert from 'node:assert/strict';

import { createSimulation } from '../src/engine/simulation.js';
import { BOT_TRAIN_INTERVAL_NORMAL, BOT_TRAIN_INTERVAL_RICH } from '../src/engine/bot_ai.js';
import { SPECS, GIANT_H, SWORD_BODY } from '../src/config/units.js';
import { createPackSelection } from '../src/config/packs.js';
import { getMapConfig } from '../src/config/maps.js';
import {
  getStartingGold,
  getStatueMaxHp,
  getUnitCost,
  getPassiveGoldRate,
  getMinerGoldRate,
} from '../src/config/stages.js';

test('melee clash deals continuous damage across multiple swings without frame-lock deadlock', () => {
  const sim = createSimulation({ stage: 3 });
  sim.setOrder('attack');
  sim.state.units.length = 0;

  sim.spawn('sword', 0, 1580, 280, true);
  sim.spawn('sword', 1, 1612, 280, true);

  for (let i = 0; i < 180; i++) sim.step(1 / 30);
  const corpses = sim.state.corpses.filter(c => c.type === 'sword');
  assert.ok(corpses.length >= 1, `Expected continuous melee swings to kill at least 1 sword; corpses=${corpses.length}`);
});

test('melee closes Y-offset gap cleanly instead of freezing in idle', () => {
  const sim = createSimulation({ stage: 3 });
  sim.setOrder('attack');
  sim.state.enemyOrder = 'attack';
  sim.state.units.length = 0;

  sim.spawn('sword', 0, 1595, 248, true);
  sim.spawn('sword', 1, 1605, 296, true);
  const enemy = sim.state.units[1];
  const initialHp = enemy.hp;

  for (let i = 0; i < 90; i++) sim.step(1 / 30);
  assert.ok(enemy.hp < initialHp, `Expected sword to close Y gap and deal damage; HP=${enemy.hp}/${initialHp}`);
});

test('defending unit intercepts enemy attacking Player Statue regardless of staging position', () => {
  const sim = createSimulation({ stage: 3 });
  sim.setOrder('defend');
  sim.state.enemyOrder = 'attack';
  sim.state.units.length = 0;

  sim.spawn('sparta', 0, 760, 280, true);
  sim.spawn('sword', 1, 400, 280, true);
  const defender = sim.state.units[0];

  for (let i = 0; i < 120; i++) sim.step(1 / 30);
  assert.ok(defender.x < 580, `Expected defender to rush back toward Statue threat; x=${defender.x.toFixed(1)}`);
});

test('archer fires ballistic arrows within 3x Giant range and deals damage', () => {
  const sim = createSimulation({ stage: 3 });
  sim.setOrder('attack');
  sim.state.units.length = 0;

  sim.spawn('archer', 0, 1420, 280, true);
  sim.spawn('giant', 1, 1600, 280, true);
  const giant = sim.state.units[1];
  let sawArrow = false;

  for (let i = 0; i < 150; i++) {
    sim.step(1 / 30);
    if (sim.state.arrows.length > 0) sawArrow = true;
  }
  assert.ok(sawArrow, 'Expected archer to launch ballistic arrow objects');
  assert.ok(giant.hp < giant.maxHp, `Expected arrows to hit enemy giant; HP=${giant.hp}/${giant.maxHp}`);
});

test('Statue Shield spell absorbs incoming Statue damage before HP drops', () => {
  const sim = createSimulation({ stage: 3 });
  sim.state.gold = 1000;
  assert.equal(sim.buySpell('statueShield'), true);
  sim.armSpell('statueShield');
  assert.equal(sim.state.statueShieldHp[0], 450);

  const hpBefore = sim.state.hp[0];
  sim.damageStatueIfNear(0, 380, 50, 200);
  assert.equal(sim.state.hp[0], hpBefore);
  assert.equal(sim.state.statueShieldHp[0], 250);
});

test('miners cost 0 units while combat units use 1/1/2/4/4 conversion', () => {
  const sim = createSimulation({ stage: 3 });
  assert.equal(sim.getPopUsed(0), 0);
  sim.spawn('miner', 0, 24, 268, true);
  assert.equal(sim.getPopUsed(0), 0);
  sim.spawn('sword', 0, 400, 280, true);
  sim.spawn('archer', 0, 410, 280, true);
  sim.spawn('sparta', 0, 420, 280, true);
  sim.spawn('mage', 0, 430, 280, true);
  sim.spawn('giant', 0, 440, 280, true);
  assert.equal(sim.getPopUsed(0), 12);
});

test('archer=3x Giant, mage=2.5x Giant range & missed arrows delete within 1.0s', () => {
  const sim = createSimulation({ stage: 3 });
  assert.equal(SPECS.archer.range, GIANT_H * 3);
  assert.equal(SPECS.mage.range, Math.round(GIANT_H * 2.5));

  sim.state.units.length = 0;
  sim.state.arrows.push({
    side: 0, x: 1000, y: 279, prevX: 995, prevY: 278,
    vx: 400, vy: 120, groundY: 280, isArc: false, dmg: 12,
    stuck: false, stuckTimer: 1.0, angle: 0.2,
  });
  sim.step(1 / 30);
  assert.equal(sim.state.arrows[0].stuck, true);
  for (let i = 0; i < 34; i++) sim.step(1 / 30);
  assert.equal(sim.state.arrows.length, 0);
});

test('directional spells are free on own half and capped at highest ally + 1 Giant on enemy half', () => {
  const sim = createSimulation({ stage: 3 });
  sim.state.gold = 2000;
  sim.state.units.length = 0;
  sim.spawn('sword', 0, 1750, 280, true);

  assert.equal(sim.getSpellXBounds(0).maxX, 1750 + GIANT_H);
  sim.buySpell('lightning');
  sim.buySpell('lightning');
  assert.equal(sim.castSpellAt('lightning', 2200, 280, 0, false), false);
  assert.equal(sim.state.spells.lightning, 2);
  assert.equal(sim.castSpellAt('lightning', 1820, 280, 0, false), true);
  assert.equal(sim.castSpellAt('lightning', 600, 280, 0, false), true);
  assert.equal(sim.state.spells.lightning, 0);
});

test('starting miners emerge from Safe Zone, defense anchor locks to furthest mine + 1 Sword, and hurt miner retreats', () => {
  const sim = createSimulation({ stage: 3 });
  const initMiners = sim.state.units.filter(u => u.type === 'miner');
  assert.ok(initMiners.find(m => m.side === 0).x <= 120);
  assert.ok(initMiners.find(m => m.side === 1).x >= 3080);

  for (let i = 0; i < 3; i++) sim.spawn('miner', 0, 24, 268, true);
  assert.equal(sim.getDefenseFrontX(0), 1020 + SWORD_BODY);

  // Hurt miner retreats automatically even with allies around
  sim.state.units.length = 0;
  sim.spawn('miner', 0, 580, 318, true);
  for (let i = 0; i < 3; i++) sim.spawn('sword', 0, 620, 290 + i * 10, true);
  const miner = sim.state.units[0];
  sim.damageUnit(miner, 15, 650, false);
  const startX = miner.x;
  for (let i = 0; i < 60; i++) sim.step(1 / 30);
  assert.ok(miner.x < startX - 40);
});

test('bot units across enemy half stay committed, 0-50% low-unit/low-gold retreats, and crate collector stays exempt', () => {
  const sim = createSimulation({ stage: 3 });
  sim.state.units.length = 0;
  sim.state.hp[1] = 800;
  sim.state.enemyGold = 400;
  sim.state.botDecisionTimer = 0;

  sim.spawn('sword', 1, 1200, 280, true);
  sim.spawn('sword', 1, 2400, 280, true);
  sim.spawn('sword', 0, 900, 280, true);
  const committedBot = sim.state.units[0];
  const homeBot = sim.state.units[1];

  for (let i = 0; i < 60; i++) sim.step(1 / 30);
  assert.equal(sim.state.enemyOrder, 'retreat');
  assert.equal(committedBot.committedAcross, true);
  assert.ok(committedBot.x < 1180);
  assert.ok(homeBot.x > 2450);

  sim.state.crate = { x: 1550, y: 280, dropY: 280, rewardType: 'gold', carrierId: null };
  const xBefore = committedBot.x;
  for (let i = 0; i < 30; i++) sim.step(1 / 30);
  assert.ok(committedBot.x > xBefore + 20);
});

test('online pack selector enforces exclusive pack choice & online map mines are symmetric', () => {
  const selector = createPackSelection('order', 'chaos');
  assert.equal(selector.pick('p2', 'order'), false, 'Player 2 must NOT pick a pack already selected by Player 1');
  assert.equal(selector.pick('p1', 'chaos'), false, 'Player 1 must NOT pick a pack already selected by Player 2');

  const offCfg = getMapConfig('03_frost', 'offline');
  const onCfg = getMapConfig('03_frost', 'online');
  assert.equal(offCfg.activeMines[4].zone, 'safe');
  assert.equal(onCfg.activeMines[4].zone, 'behind_statue');
  assert.equal(onCfg.activeMines[0].x + onCfg.activeMines[4].x, 3200);
});

test('equal 500 starting gold & enemy statue HP scales +100 per stage (2500..2900)', () => {
  for (let stg = 1; stg <= 5; stg++) {
    assert.equal(getStartingGold(0, stg, 'offline'), 500);
    assert.equal(getStartingGold(1, stg, 'offline'), 500);
    assert.equal(getStatueMaxHp(0, stg, 'offline'), 2500);
    assert.equal(getStatueMaxHp(1, stg, 'offline'), 2500 + (stg - 1) * 100);

    const sim = createSimulation({ stage: stg, mode: 'offline' });
    assert.equal(sim.state.gold, 500);
    assert.equal(sim.state.enemyGold, 500);
    assert.equal(sim.state.maxHp[0], 2500);
    assert.equal(sim.state.maxHp[1], 2500 + (stg - 1) * 100);
  }
});

test('Bot-only stage pricing gives -20% on focus unit & +5% on other 4 combat units while Player and Miner stay base', () => {
  const expectedFocus = { 1: ['sword', 100], 2: ['archer', 240], 3: ['sparta', 400], 4: ['mage', 960], 5: ['giant', 1200] };
  const expectedUp5 = { sword: 130, archer: 315, sparta: 525, mage: 1260, giant: 1575 };

  for (let stg = 1; stg <= 5; stg++) {
    const [focusUnit, focusCost] = expectedFocus[stg];
    // Miner is always 150 for both sides
    assert.equal(getUnitCost('miner', 0, stg, SPECS, 'offline'), 150);
    assert.equal(getUnitCost('miner', 1, stg, SPECS, 'offline'), 150);
    for (const u of ['sword', 'archer', 'sparta', 'mage', 'giant']) {
      // Player ALWAYS keeps original base cost
      assert.equal(getUnitCost(u, 0, stg, SPECS, 'offline'), SPECS[u].cost);
      // Bot gets -20% on focus unit, +5% on the other 4 combat units
      assert.equal(getUnitCost(u, 1, stg, SPECS, 'offline'), u === focusUnit ? focusCost : expectedUp5[u]);
    }
  }
});

test('Bot-only progressive economy buff scales +0/+3/+5/+7/+9 passive & miner while Player stays base', () => {
  const extraCurve = [0, 0, 3, 5, 7, 9];
  for (let stg = 1; stg <= 5; stg++) {
    assert.equal(getPassiveGoldRate(0, stg, 'offline'), 12);
    assert.equal(getMinerGoldRate(0, stg, 'offline'), 35);
    assert.equal(getPassiveGoldRate(1, stg, 'offline'), 12 + extraCurve[stg]);
    assert.equal(getMinerGoldRate(1, stg, 'offline'), 35 + extraCurve[stg]);
  }
  assert.equal(BOT_TRAIN_INTERVAL_NORMAL, 1.25);
  assert.equal(BOT_TRAIN_INTERVAL_RICH, 0.9);
});

test('HUD telemetry exposes symmetric pop & miner counters for both sides (Offline & Online)', () => {
  let latestHud = null;
  const sim = createSimulation({ stage: 3, mode: 'offline', onHudUpdate: h => { latestHud = h; } });
  assert.equal(latestHud.pop, 0);
  assert.equal(latestHud.enemyPop, 0);
  assert.equal(latestHud.miners, 1);
  assert.equal(latestHud.enemyMiners, 1);

  sim.spawn('sparta', 1, 2400, 280, true);
  assert.equal(latestHud.enemyPop, 2);
});

test('Bot 0-25% HP burst grants +30 gold/s for strictly 15s then stops during cooldown', () => {
  const sim = createSimulation({ stage: 1, mode: 'offline' }); // Stage 1: passive=12, no extra passive
  sim.state.units.length = 0; // No miners or combat training distractions
  sim.state.hp[1] = 400; // < 25% of 2500 -> Phase 4
  sim.state.enemyGold = 0;
  sim.state.botTrainTimer = 999;
  sim.state.botSpellTimer = 999;
  sim.state.botDecisionTimer = 999;

  // Step 15.5 seconds at 1/10s (155 steps) -> burst triggers on step 1, runs for exact 15.0s (+450 gold) + passive 12*15.5 (186)
  for (let i = 0; i < 155; i++) sim.step(0.1);
  assert.equal(sim.state.botPhase, 4);
  assert.equal(sim.state.botGoldBurstTimer, 0);
  const goldAt15_5 = sim.state.enemyGold;
  assert.ok(Math.abs(goldAt15_5 - (12 * 15.5 + 30 * 15.0)) < 1.0, `Expected ~636 gold after 15s burst, got ${goldAt15_5.toFixed(2)}`);

  // Step 5 more seconds (still inside 45s cooldown) -> ONLY passive 12/s (+60 gold), NO burst!
  for (let i = 0; i < 50; i++) sim.step(0.1);
  const delta = sim.state.enemyGold - goldAt15_5;
  assert.ok(Math.abs(delta - 60) < 0.5, `Expected strictly passive +60 gold during cooldown, got ${delta.toFixed(2)}`);
});

test('Online mode keeps Statue HP, unit costs, economy rates, and mines 100% symmetric', () => {
  const sim = createSimulation({ stage: 5, mode: 'online' });
  assert.equal(sim.state.maxHp[0], 2500);
  assert.equal(sim.state.maxHp[1], 2500);
  assert.equal(sim.state.gold, 500);
  assert.equal(sim.state.enemyGold, 500);
  assert.equal(getPassiveGoldRate(0, 5, 'online'), 12);
  assert.equal(getPassiveGoldRate(1, 5, 'online'), 12);
  assert.equal(getMinerGoldRate(0, 5, 'online'), 35);
  assert.equal(getMinerGoldRate(1, 5, 'online'), 35);
  for (const u of ['miner', 'sword', 'archer', 'sparta', 'mage', 'giant']) {
    assert.equal(getUnitCost(u, 0, 5, SPECS, 'online'), SPECS[u].cost);
    assert.equal(getUnitCost(u, 1, 5, SPECS, 'online'), SPECS[u].cost);
  }
});
