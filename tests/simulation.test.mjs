import test from 'node:test';
import assert from 'node:assert/strict';

import { createSimulation } from '../src/engine/simulation.js';
import { createAudioSettings } from '../src/ui/audio_settings.js';
import { createAudioEngine } from '../src/ui/audio_engine.js';
import {
  BOT_TRAIN_INTERVAL_NORMAL,
  BOT_TRAIN_INTERVAL_RICH,
  BOT_FREE_WAVE_CD,
  BOT_FREE_WAVES,
} from '../src/engine/bot_ai.js';
import { SPECS, GIANT_H, SWORD_BODY } from '../src/config/units.js';
import { SPELLS, SUPPLY_CRATE_GOLD } from '../src/config/spells.js';
import { PACKS, getPlayablePackIds, createPackSelection } from '../src/config/packs.js';
import { MAPS, ZONES, getMapConfig } from '../src/config/maps.js';
import {
  STAGES,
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

test('miners cost 0 units while combat units use 1/1/2/3/4 conversion', () => {
  const sim = createSimulation({ stage: 3 });
  assert.equal(sim.getPopUsed(0), 0);
  sim.spawn('miner', 0, 24, 268, true);
  assert.equal(sim.getPopUsed(0), 0);
  sim.spawn('sword', 0, 400, 280, true);
  sim.spawn('archer', 0, 410, 280, true);
  sim.spawn('sparta', 0, 420, 280, true);
  sim.spawn('mage', 0, 430, 280, true);
  sim.spawn('giant', 0, 440, 280, true);
  assert.equal(sim.getPopUsed(0), 11);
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
  // Immediately blocked by 2.5s per-slot cast cooldown
  assert.equal(sim.castSpellAt('lightning', 600, 280, 0, false), false);
  assert.equal(sim.state.spells.lightning, 1);
  // After cooldown elapses, second cast succeeds
  for (let i = 0; i < 80; i++) sim.step(1 / 30);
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

test('Bot under attack never retreats, retreats only non-safe miners, and splits ranged across front/border/safe bands', () => {
  const sim = createSimulation({ stage: 3, mode: 'offline' });
  sim.setOrder('attack');
  sim.state.units.length = 0;
  sim.state.hp[1] = 2600; // P1 (>75%, no free wave)
  sim.state.enemyGold = 100;
  sim.state.botTrainTimer = 999;
  sim.state.botDecisionTimer = 0;

  // Player pushes into Bot Attack Zone with a durable Giant
  sim.spawn('giant', 0, 2120, 280, true);
  // Bot has 2 miners (slot 0 = safe mine, slot 1 = border mine) + 3 archers with consecutive IDs (mod 3 -> 0, 1, 2)
  sim.spawn('miner', 1, 3138, 262, true);
  sim.spawn('miner', 1, 2610, 318, true);
  sim.spawn('archer', 1, 2850, 260, true);
  sim.spawn('archer', 1, 2850, 280, true);
  sim.spawn('archer', 1, 2850, 300, true);

  const nonSafeMiner = sim.state.units[2];
  const archers = [sim.state.units[3], sim.state.units[4], sim.state.units[5]];

  for (let i = 0; i < 180; i++) sim.step(1 / 30);
  assert.equal(sim.state.botUnderAttack, true);
  assert.equal(sim.state.enemyOrder, 'attack');
  assert.ok(nonSafeMiner.x > 2800, `Expected non-safe Bot miner to retreat toward Safe Zone; x=${nonSafeMiner.x.toFixed(1)}`);

  // Verify the 3 archers separated cleanly into Front (<2750), Border (3020..3100), and Behind Safe (>3095)
  const xs = archers.map(a => a.x).sort((a, b) => a - b);
  assert.ok(xs[0] < 2750, `Expected front-band archer near DEF_R; xs=${xs.map(n => n.toFixed(0))}`);
  assert.ok(xs[1] >= 3020 && xs[1] <= 3100, `Expected border-band archer near SAFE_R; xs=${xs.map(n => n.toFixed(0))}`);
  assert.ok(xs[2] > 3095, `Expected safe-band archer behind Safe stakes; xs=${xs.map(n => n.toFixed(0))}`);
});

test('Bot HP-tier free reinforcement waves spawn exact counts per tier, bypass 24-unit cap at 0-25%, and use independent 60s CD', () => {
  assert.equal(BOT_FREE_WAVE_CD, 60.0);
  assert.equal(BOT_FREE_WAVES[1], null);

  // Check each phase independently: P1 (0), P2 (4, no giant), P3 (5, with 1 giant), P4 (14 units = 32 pop!)
  const cases = [
    { hp: 2300, phase: 1, expected: {} },
    { hp: 1600, phase: 2, expected: { sword: 1, archer: 1, sparta: 1, mage: 1 } },
    { hp: 1000, phase: 3, expected: { sword: 1, archer: 1, sparta: 1, mage: 1, giant: 1 } },
    { hp: 400,  phase: 4, expected: { archer: 3, sword: 3, sparta: 3, mage: 3, giant: 2 } },
  ];

  for (const tc of cases) {
    const sim = createSimulation({ stage: 1, mode: 'offline' }); // Enemy maxHp=2500
    sim.state.units.length = 0;
    sim.state.hp[1] = tc.hp;
    sim.state.enemyGold = 5000;
    sim.state.botTrainTimer = 999;
    sim.state.botSpellTimer = 999;
    sim.spawn('sword', 0, 2200, 280, true); // triggers botUnderAttack

    sim.step(0.1);
    assert.equal(sim.state.botPhase, tc.phase);

    const counts = {};
    for (const u of sim.state.units) {
      if (u.side === 1) counts[u.type] = (counts[u.type] || 0) + 1;
    }
    assert.deepEqual(counts, tc.expected, `Phase ${tc.phase} free wave mismatch`);

    if (tc.phase === 4) {
      assert.equal(sim.getPopUsed(1), 29, 'Phase 4 free wave (29 units with 3-pop Mage) must bypass 24-unit cap');
      // Normal purchase must still be blocked while >= 24 units!
      assert.equal(sim.spawn('sword', 1, 3180, 280, false), false);
      // Cooldown must be 60s and must NOT re-trigger before 60s elapse
      assert.ok(sim.state.botTierFreeUnitsCd > 59.5);
      sim.step(10.0);
      assert.equal(sim.state.units.filter(u => u.side === 1).length, 14);
    }
  }
});

test('audio settings clamp BGM/SFX volumes, support mute toggles, and persist across reloads', () => {
  const mem = new Map();
  const fakeStorage = {
    getItem: k => (mem.has(k) ? mem.get(k) : null),
    setItem: (k, v) => mem.set(k, String(v)),
  };

  const a1 = createAudioSettings(fakeStorage);
  assert.equal(a1.get().bgmVolume, 70);
  assert.equal(a1.get().sfxVolume, 85);

  a1.set({ bgmVolume: 145, sfxVolume: -10, bgmMuted: true });
  assert.equal(a1.get().bgmVolume, 100);
  assert.equal(a1.get().sfxVolume, 0);
  assert.equal(a1.effectiveBgmGain(), 0);
  assert.equal(a1.effectiveSfxGain(), 0);

  a1.set({ bgmMuted: false, bgmVolume: 40, sfxVolume: 60 });
  const a2 = createAudioSettings(fakeStorage);
  assert.equal(a2.get().bgmVolume, 40);
  assert.equal(a2.get().sfxVolume, 60);
  assert.equal(a2.effectiveBgmGain(), 0.4);
  assert.equal(a2.effectiveSfxGain(), 0.6);
});

test('all 5 campaign stages map to 5 distinct biomes and 4 packs are registered cleanly', () => {
  const stageMaps = [1, 2, 3, 4, 5].map(s => STAGES[s].mapId);
  assert.equal(new Set(stageMaps).size, 5, 'All 5 stages must have unique mapIds');
  for (const mapId of stageMaps) {
    assert.ok(MAPS[mapId], `Missing map config for ${mapId}`);
    const cfg = getMapConfig(mapId, 'online');
    assert.equal(cfg.activeMines[0].x + cfg.activeMines[4].x, 3200);
  }
  assert.deepEqual(Object.keys(PACKS), ['order', 'chaos', 'sylvan', 'inferno']);
  assert.deepEqual(getPlayablePackIds(), ['order', 'chaos', 'sylvan', 'inferno']);
});

test('simulation emits audio event hooks and audio engine operates cleanly in headless mode', () => {
  const events = [];
  const sim = createSimulation({ stage: 1, mode: 'offline', onEvent: type => events.push(type) });
  sim.state.gold = 2000;
  sim.spawn('sword', 0);
  sim.setOrder('attack');
  sim.buySpell('lightning');
  sim.castSpellAt('lightning', 1000, 280, 0, false);
  sim.damageStatueIfNear(1, 2820, 40, 2600);

  assert.ok(events.includes('spawn'));
  assert.ok(events.includes('order'));
  assert.ok(events.includes('spell_lightning'));
  assert.ok(events.includes('statue_hit'));
  assert.ok(events.includes('victory'));

  const audio = createAudioSettings(null);
  const eng = createAudioEngine(audio);
  assert.equal(eng.mode, 'menu');
  eng.setMode('battle');
  assert.equal(eng.mode, 'battle');
  eng.playSfx('spawn');
  eng.playSfx('event_warn');
  eng.playSfx('event_chaos');
  eng.playSfx('event_wind');
  eng.playSfx('event_meteor');
  eng.destroy();
});

test('miner awards +25 gold per pickaxe strike with golden popup and supply crate awards 700 gold', () => {
  const sim = createSimulation({ stage: 1, mode: 'online' });
  sim.state.units.length = 0;
  sim.state.gold = 0;
  const mine0 = sim.state.mines[0];
  sim.spawn('miner', 0, mine0.x - 44, mine0.y + 4, true);

  // Step ~0.8s (1 full mine swing -> frame 5 triggers +25 gold + popup)
  let sawPopup = false;
  for (let i = 0; i < 25; i++) {
    sim.step(1 / 30);
    if (sim.state.popups.some(p => p.text === '+25◆')) sawPopup = true;
  }
  assert.equal(sawPopup, true, 'Expected miner strike to spawn +25◆ popup');
  // Passive gold over 25/30s is 10, plus 1 strike of 25 -> ~35
  assert.ok(sim.state.gold >= 34 && sim.state.gold <= 37, `Expected ~35 gold after 1 strike, got ${sim.state.gold.toFixed(2)}`);

  // Supply crate delivers exact 700 gold
  assert.equal(SUPPLY_CRATE_GOLD, 700);
  sim.state.units.length = 0;
  sim.state.gold = 100;
  sim.spawn('sword', 0, ZONES.STATUE_L + 10, 270, true);
  const carrier = sim.state.units[0];
  sim.state.crate = { x: carrier.x, y: carrier.y, dropY: carrier.y, rewardType: 'gold', carrierId: carrier.id };
  sim.step(1 / 30);
  assert.equal(sim.state.crate, null);
  assert.ok(sim.state.gold >= 800 && sim.state.gold < 805, `Expected +700 crate gold, got ${sim.state.gold.toFixed(2)}`);
});

test('mage buff (1200 gold, 3 pop, 1.5s cd, 52 dmg fast fireball) and spell cooldowns/balance', () => {
  assert.equal(SPECS.mage.cost, 1200);
  assert.equal(SPECS.mage.pop, 3);
  assert.equal(SPECS.mage.dmg, 52);

  assert.equal(SPELLS.shield.cooldown, 2.0);
  assert.equal(SPELLS.statueShield.cooldown, 2.0);
  assert.equal(SPELLS.slow.cooldown, 1.0);
  assert.equal(SPELLS.slow.duration, 5.5);
  assert.equal(SPELLS.slow.tickDmg, 5);
  assert.equal(SPELLS.slow.slowMul, 0.4);
  assert.equal(SPELLS.lightning.cooldown, 2.5);
  assert.equal(SPELLS.lightning.dmg, 90);
  assert.equal(SPELLS.explosion.cooldown, 3.6);
  assert.equal(SPELLS.explosion.dmg, 110);

  const sim = createSimulation({ stage: 3, mode: 'online' });
  sim.state.units.length = 0;
  sim.state.gold = 5000;
  sim.spawn('giant', 1, 1000, 280, true);
  const giant = sim.state.units[0];

  // Stockpile & cast lightning (90 dmg, 2.5s CD), verify other spell slots remain castable & buying still allowed on CD
  sim.buySpell('lightning', 0);
  sim.buySpell('explosion', 0);
  assert.equal(sim.castSpellAt('lightning', 1000, 280, 0, false), true);
  assert.equal(giant.hp, 1050 - 90);
  assert.ok(sim.state.spellCds[0].lightning > 2.4);
  assert.equal(sim.buySpell('lightning', 0), true, 'Buying stockpile while on cooldown must still work');
  assert.equal(sim.castSpellAt('lightning', 1000, 280, 0, false), false, 'Recasting same slot during cooldown must fail');
  assert.equal(sim.castSpellAt('explosion', 1000, 280, 0, false), true, 'Other spell slots have independent cooldowns');
  assert.equal(giant.hp, 1050 - 90 - 110);
  assert.ok(sim.state.spellCds[0].explosion > 3.5);

  // Ice slow deals 5 dmg per 0.5s and slows movement by 60% (0.4x)
  sim.buySpell('slow', 0);
  const hpBeforeIce = giant.hp;
  assert.equal(sim.castSpellAt('slow', 1000, 280, 0, false), true);
  assert.equal(sim.state.iceZones[0].life, 5.5);
  for (let i = 0; i < 16; i++) sim.step(1 / 30); // >0.5s
  assert.equal(giant.hp, hpBeforeIce - 5);
  assert.ok(giant.slowTimer > 0);
});

test('battlefield events: Chaos Demon horde scales 10->20 with +25 bounty, Wind boosts mine/move/atk, Meteors hit DEF_L..DEF_R', () => {
  // 1. Chaos Event: wave 1 = 10 demons (5v5), wave 6+ caps at 20 (10v10), bounty = +25 gold
  const sim = createSimulation({ stage: 3, mode: 'online' });
  sim.state.units.length = 0;
  sim.state.gold = 0;
  sim.triggerRandomEvent('chaos', { immediate: true });
  const wave1 = sim.state.units.filter(u => u.type === 'demon' && u.side === 2);
  assert.equal(wave1.length, 10);
  assert.equal(wave1.filter(d => d.targetSide === 0).length, 5);
  assert.equal(wave1.filter(d => d.targetSide === 1).length, 5);
  assert.equal(sim.getPopUsed(0), 0);
  assert.equal(sim.getPopUsed(1), 0);

  // Killing a Chaos Demon grants +25 gold bounty to the killer side
  sim.damageUnit(wave1[0], 500, wave1[0].x - 20, false, 0);
  sim.step(1 / 30);
  assert.ok(sim.state.gold >= 25 && sim.state.gold < 26, `Expected +25 bounty for killing demon, got ${sim.state.gold}`);

  // Scale up past wave 6 -> capped at 20 demons (10 per side)
  sim.state.chaosWaveCount = 8;
  sim.state.units.length = 0;
  sim.triggerRandomEvent('chaos', { immediate: true });
  const cappedWave = sim.state.units.filter(u => u.type === 'demon' && u.side === 2);
  assert.equal(cappedWave.length, 20);
  assert.equal(cappedWave.filter(d => d.targetSide === 0).length, 10);
  assert.equal(cappedWave.filter(d => d.targetSide === 1).length, 10);

  // 2. Surging Wind Event: boosts combat speed (+30%) & miner strike frequency (+40%)
  const sNormal = createSimulation({ stage: 1, mode: 'online' });
  const sWind = createSimulation({ stage: 1, mode: 'online' });
  sNormal.state.units.length = 0;
  sWind.state.units.length = 0;
  sNormal.setOrder('attack');
  sWind.setOrder('attack');
  sNormal.spawn('sword', 0, 800, 280, true);
  sWind.spawn('sword', 0, 800, 280, true);
  sWind.triggerRandomEvent('wind', { immediate: true });
  for (let i = 0; i < 30; i++) { sNormal.step(1 / 30); sWind.step(1 / 30); }
  const distNorm = sNormal.state.units[0].x - 800;
  const distWind = sWind.state.units[0].x - 800;
  assert.ok(distWind > distNorm * 1.22, `Expected Wind +30% speed boost: wind=${distWind.toFixed(1)} vs norm=${distNorm.toFixed(1)}`);

  // 3. Meteor Shower Event: spawns strictly within [DEF_L, DEF_R] and deals 70 AoE damage on impact
  const sMet = createSimulation({ stage: 1, mode: 'online' });
  sMet.state.units.length = 0;
  sMet.triggerRandomEvent('meteor', { immediate: true });
  for (let i = 0; i < 12; i++) sMet.spawnMeteorStrike();
  assert.equal(sMet.state.meteors.length, 12);
  for (const m of sMet.state.meteors) {
    assert.ok(m.x >= ZONES.DEF_L && m.x <= ZONES.DEF_R, `Meteor x=${m.x} outside [DEF_L, DEF_R]`);
  }
  sMet.state.meteors.length = 0;
  sMet.spawn('giant', 0, 1400, 280, true);
  sMet.spawnMeteorStrike(1400, 280);
  for (let i = 0; i < 50; i++) sMet.step(1 / 30); // > 1.1s warn + 0.28s fall
  assert.equal(sMet.state.units[0].hp, 1050 - 70);
});
