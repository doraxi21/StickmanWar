// Bot Tactical AI: 4-tier HP milestones, committed frontline, 0-50% low-unit/low-gold retreat,
// 3-5 random home guards, dominant relentless push, stage-ratio training, and purchased spell AI.

import { SPECS, MAX_MINERS } from '../config/units.js';
import { SPELLS } from '../config/spells.js';
import { STAGES, getUnitCost } from '../config/stages.js';
import { ZONES, WORLD_W, GROUND_TOP, GROUND_BOT } from '../config/maps.js';

const { DEF_L, ATK_L, ATK_R, DEF_R, STATUE_R } = ZONES;

export const BOT_TRAIN_INTERVAL_NORMAL = 1.25;
export const BOT_TRAIN_INTERVAL_RICH = 0.9;
export const BOT_FREE_WAVE_CD = 60.0;

// Non-stacking free reinforcement waves by Bot Statue HP phase (triggered when under attack, 60s CD, bypasses 24-unit cap)
export const BOT_FREE_WAVES = {
  1: null,
  2: { sword: 1, archer: 1, sparta: 1, mage: 1 },
  3: { sword: 1, archer: 1, sparta: 1, mage: 1, giant: 1 },
  4: { archer: 3, sword: 3, sparta: 3, mage: 3, giant: 2 },
};

function spawnFreeWave(sim, waveMap) {
  let idx = 0;
  for (const [type, count] of Object.entries(waveMap)) {
    for (let i = 0; i < count; i++) {
      const sx = WORLD_W - 14 + (idx % 5) * 14;
      const sy = GROUND_TOP + 18 + ((idx * 27) % (GROUND_BOT - GROUND_TOP - 32));
      sim.spawn(type, 1, sx, sy, true, { bypassPopCap: true });
      idx++;
    }
  }
  return idx;
}

function weightedPick(weights) {
  let total = 0;
  for (const [, w] of weights) total += w;
  if (total <= 0) return weights[0][0];
  let r = Math.random() * total;
  for (const [k, w] of weights) {
    r -= w;
    if (r <= 0) return k;
  }
  return weights[weights.length - 1][0];
}

export function stepBotAI(sim, dt) {
  const { state } = sim;
  const botMaxHp = state.maxHp[1];
  const botHpPct = state.hp[1] / botMaxHp;
  const pPower = sim.getPower(0);
  const bPower = sim.getPower(1);
  const botCombat = state.units.filter(u => u.side === 1 && u.type !== 'miner' && u.hp > 0);
  const playerCombat = state.units.filter(u => u.side === 0 && u.type !== 'miner' && u.hp > 0);
  const playerPushingBot = playerCombat.some(u => u.x >= ATK_R - 40) || (state.time - state.botLastStatueHitTime <= 8.0);
  state.botUnderAttack = playerPushingBot;

  if (botHpPct > 0.75) state.botPhase = 1;
  else if (botHpPct > 0.50) state.botPhase = 2;
  else if (botHpPct > 0.25) state.botPhase = 3;
  else state.botPhase = 4;

  // 1. NON-STACKING HP-TIER BUFFS (Independent cooldowns: Gold 45s | Free Spell 40s | Free Units 60s)
  state.botTierGoldCd = Math.max(0, state.botTierGoldCd - dt);
  state.botTierFreeSpellCd = Math.max(0, state.botTierFreeSpellCd - dt);
  state.botTierFreeUnitsCd = Math.max(0, state.botTierFreeUnitsCd - dt);
  if (state.botGoldBurstTimer > 0) {
    const activeDt = Math.min(dt, state.botGoldBurstTimer);
    state.botGoldBurstTimer = Math.max(0, state.botGoldBurstTimer - dt);
    state.enemyGold += state.botGoldBurstRate * activeDt;
  }

  // Independent 60s Free Reinforcement Wave (only current phase, bypasses 24-unit cap)
  const waveSpec = BOT_FREE_WAVES[state.botPhase];
  if (playerPushingBot && waveSpec && state.botTierFreeUnitsCd <= 0) {
    state.botTierFreeUnitsCd = BOT_FREE_WAVE_CD;
    const spawned = spawnFreeWave(sim, waveSpec);
    const label = state.botPhase === 2 ? '50–75% HP' : (state.botPhase === 3 ? '25–50% HP' : '0–25% HP');
    sim.setToast(`BOT (${label}) gọi chi viện khẩn (+${spawned} quân miễn phí · Hồi 60s)!`, state.botPhase === 4 ? '#ff6b5e' : '#e99981', 3.4);
  }

  if (state.botPhase === 2) {
    if (playerPushingBot && state.botTierGoldCd <= 0) {
      state.enemyGold += 350;
      state.botTierGoldCd = 45.0;
      sim.setToast('BOT (50–75% HP) nhận tiếp tế vàng khẩn! (Hồi 45s)', '#e99981', 2.8);
    }
  } else if (state.botPhase === 3) {
    if (state.botBurstMode === 'timed') {
      if (state.botTierGoldCd <= 0) {
        state.botGoldBurstRate = 15;
        state.botGoldBurstTimer = 15.0;
        state.botTierGoldCd = 45.0;
        sim.setToast('BOT (25–50% HP) kích hoạt +15◆/s trong 15s!', '#e99981', 2.6);
      }
    } else {
      state.enemyGold += 15 * dt;
    }
    if (playerPushingBot && state.botTierFreeSpellCd <= 0 && playerCombat.length > 0) {
      state.botTierFreeSpellCd = 40.0;
      const target = [...playerCombat].sort((a, b) => b.x - a.x)[0];
      const freeKey = ['slow', 'lightning', 'explosion'][Math.floor(Math.random() * 3)];
      sim.castSpellAt(freeKey, target.x, target.y, 1, true);
      sim.setToast(`BOT (25–50% HP) kích hoạt miễn phí ${SPELLS[freeKey].name}!`, '#e99981', 2.8);
    }
  } else if (state.botPhase === 4) {
    if (state.botBurstMode === 'timed') {
      if (state.botTierGoldCd <= 0) {
        state.botGoldBurstRate = 30;
        state.botGoldBurstTimer = 15.0;
        state.botTierGoldCd = 45.0;
        sim.setToast('BOT (0–25% HP) kích hoạt +30◆/s trong 15s!', '#ff6b5e', 2.8);
      }
    } else {
      state.enemyGold += 30 * dt;
    }
    if (playerPushingBot && state.botTierFreeSpellCd <= 0 && playerCombat.length > 0) {
      state.botTierFreeSpellCd = 40.0;
      const sorted = [...playerCombat].sort((a, b) => b.x - a.x);
      const k1 = ['slow', 'lightning', 'explosion'][Math.floor(Math.random() * 3)];
      const k2 = ['lightning', 'explosion', 'shield'][Math.floor(Math.random() * 3)];
      sim.castSpellAt(k1, sorted[0].x, sorted[0].y, 1, true);
      const t2 = k2 === 'shield' && botCombat.length ? botCombat[0] : (sorted[1] || sorted[0]);
      sim.castSpellAt(k2, t2.x, t2.y, 1, true);
      sim.setToast('BOT (0–25% HP) xả 2 phép phòng vệ tối hậu!', '#ff6b5e', 3.0);
    }
  }

  // 2. Tactical Decision Cycle
  // Under attack: Bot IMMEDIATELY switches to continuous attack with ZERO retreat (only Miners retreat!)
  if (playerPushingBot) {
    state.enemyOrder = 'attack';
    for (const u of botCombat) u.botRole = 'main';
  }

  state.botDecisionTimer -= dt;
  if (state.botDecisionTimer <= 0) {
    state.botDecisionTimer = 3.8 + Math.random() * 1.4;
    const roll = Math.random();
    const botPop = sim.getPopUsed(1);
    const powerRatio = bPower / Math.max(16, pPower);
    const botDominant = (bPower >= 35 && powerRatio >= 1.15) || (botCombat.length >= playerCombat.length + 2 && botCombat.length >= 4);
    const enemiesInBotDef = playerCombat.some(u => u.x >= DEF_R - 60);
    const lowHpShouldRetreat = !playerPushingBot && (state.botPhase === 3 || state.botPhase === 4) && botPop <= 12 && state.enemyGold < 1500;

    for (const u of botCombat) {
      u.botRole = 'main';
    }

    if (playerPushingBot) {
      state.enemyOrder = 'attack';
    } else if (lowHpShouldRetreat) {
      state.enemyOrder = 'retreat';
    } else if (enemiesInBotDef && bPower < pPower * 0.85 && state.enemyGold < 1500) {
      state.enemyOrder = 'defend';
    } else if (botDominant) {
      state.enemyOrder = 'attack';
    } else if (state.botPhase === 1) {
      state.enemyOrder = (botCombat.length >= 5 && (powerRatio >= 0.95 || roll < 0.55)) ? 'attack' : 'defend';
    } else if (state.botPhase === 2) {
      state.enemyOrder = (bPower >= 35 && (powerRatio >= 0.78 || roll < 0.65)) ? 'attack' : 'defend';
    } else if (state.botPhase === 3) {
      state.enemyOrder = (botCombat.length >= 2 || state.enemyGold >= 1500 || roll < 0.78) ? 'attack' : 'defend';
    } else {
      state.enemyOrder = (state.enemyGold >= 1500 || (powerRatio >= 1.0 && bPower >= 50)) ? 'attack' : 'defend';
    }

    // Leave ONLY 3-5 random home-half guards when NOT under attack; committed units across CENTER_X NEVER turn back!
    const homeEligible = botCombat.filter(u => !u.committedAcross);
    if (!playerPushingBot && state.enemyOrder !== 'retreat' && homeEligible.length >= 6) {
      const shuffled = [...homeEligible].sort(() => Math.random() - 0.5);
      const wantGuards = 3 + Math.floor(Math.random() * 3);
      if (state.enemyOrder === 'attack') {
        const guardCount = botDominant
          ? Math.min(wantGuards, Math.max(0, homeEligible.length - 5))
          : Math.min(wantGuards, Math.max(1, homeEligible.length - 4));
        for (let i = 0; i < guardCount; i++) shuffled[i].botRole = 'guard';
      } else {
        const guardCount = Math.min(wantGuards, homeEligible.length);
        for (let i = guardCount; i < shuffled.length; i++) shuffled[i].botRole = 'scout';
      }
    } else if (state.enemyOrder === 'defend' && homeEligible.length >= 3 && !enemiesInBotDef) {
      const shuffled = [...homeEligible].sort(() => Math.random() - 0.5);
      for (let i = 0; i < Math.min(3, shuffled.length - 1); i++) shuffled[i].botRole = 'scout';
    }
  }

  // 3. Stage-prioritized Training (Miners -> Frontline -> Focus Unit -> Ratio)
  state.botTrainTimer -= dt;
  if (state.botTrainTimer <= 0) {
    state.botTrainTimer = state.enemyGold >= 1500 ? BOT_TRAIN_INTERVAL_RICH : BOT_TRAIN_INTERVAL_NORMAL;
    const stg = STAGES[state.stage];
    const bMiners = sim.countMiners(1);
    const bMelee = botCombat.filter(u => !SPECS[u.type].ranged).length;
    const bRanged = botCombat.filter(u => SPECS[u.type].ranged).length;
    const minerCost = getUnitCost('miner', 1, state.stage, SPECS, state.mode);

    if (bMiners < 3 && state.enemyGold >= minerCost && (bMiners < 2 || botCombat.length >= 2)) {
      sim.spawn('miner', 1);
    } else if (bMiners < MAX_MINERS && botCombat.length >= 4 && state.enemyGold >= minerCost * 2) {
      sim.spawn('miner', 1);
    } else if (bRanged > 0 && bMelee < 2 && state.enemyGold >= getUnitCost('sword', 1, state.stage, SPECS, state.mode)) {
      const tankType = state.stage >= 3 && state.enemyGold >= getUnitCost('sparta', 1, state.stage, SPECS, state.mode) ? 'sparta' : 'sword';
      sim.spawn(tankType, 1);
    } else {
      const counts = { sword: 0, archer: 0, sparta: 0, mage: 0, giant: 0 };
      for (const u of botCombat) if (counts[u.type] !== undefined) counts[u.type]++;
      let pick = stg.focus;
      let lowestFill = Infinity;
      for (const [ut, targetW] of Object.entries(stg.ratio)) {
        const fill = counts[ut] / targetW;
        if (fill < lowestFill) { lowestFill = fill; pick = ut; }
      }
      if (Math.random() < 0.22) pick = state.botFlexUnit;
      if (state.enemyGold >= getUnitCost(pick, 1, state.stage, SPECS, state.mode)) sim.spawn(pick, 1);
    }
  }

  // 4. Purchased Spell AI (real gold budget only!)
  state.recentBotDeaths = state.recentBotDeaths.filter(t => state.time - t < 6.0);
  state.botSpellTimer -= dt;
  if (state.botSpellTimer <= 0) {
    state.botSpellTimer = 4.2 + Math.random() * 2.2;
    const botPop = sim.getPopUsed(1);
    const bMiners = sim.countMiners(1);
    const armyReady = bMiners >= 3 && (bPower >= 60 || botPop >= 12);

    if (armyReady && state.enemyGold >= 550) {
      const totalStock = state.botSpells.shield + state.botSpells.statueShield + state.botSpells.slow + state.botSpells.lightning + state.botSpells.explosion;
      if (totalStock < 3) {
        const buyPick = weightedPick([['slow', 26], ['lightning', 24], ['statueShield', 20], ['shield', 16], ['explosion', 14]]);
        sim.buySpell(buyPick, 1);
      }
    }

    const inCombat = sim.isInActiveCombat(1);
    if (playerCombat.length >= 2) {
      const frontPlayer = [...playerCombat].sort((a, b) => b.x - a.x)[0];
      const frontBot = botCombat.length ? [...botCombat].sort((a, b) => a.x - b.x)[0] : null;
      const playerCrowdingBot = playerCombat.filter(u => u.x >= ATK_R - 80).length >= 2;

      if (frontPlayer.x >= STATUE_R - 180 && state.statueShieldHp[1] <= 0 && state.botSpells.statueShield > 0) {
        sim.castSpellAt('statueShield', STATUE_R, 268, 1, false);
      }

      if (state.enemyOrder === 'defend' && playerCrowdingBot) {
        let weights;
        if (frontPlayer.x >= STATUE_R - 110) weights = [['explosion', 65], ['lightning', 25], ['slow', 10]];
        else if (frontPlayer.x >= DEF_R - 40) weights = [['lightning', 55], ['slow', 25], ['explosion', 20]];
        else weights = [['slow', 60], ['lightning', 25], ['explosion', 15]];
        const avail = weights.filter(([k]) => state.botSpells[k] > 0);
        if (avail.length) sim.castSpellAt(weightedPick(avail), frontPlayer.x, frontPlayer.y, 1, false);
      } else if (state.enemyOrder === 'attack' && frontBot) {
        if (frontBot.x <= DEF_L + 40) {
          const highLosses = state.recentBotDeaths.length >= 2;
          const weights = highLosses
            ? [['shield', inCombat ? 50 : 0], ['lightning', 24], ['slow', 18], ['explosion', 8]]
            : [['lightning', 36], ['slow', 34], ['explosion', 18], ['shield', inCombat ? 12 : 0]];
          const avail = weights.filter(([k, w]) => w > 0 && state.botSpells[k] > 0);
          if (avail.length) {
            const chosen = weightedPick(avail);
            const tgt = chosen === 'shield' ? frontBot : frontPlayer;
            sim.castSpellAt(chosen, tgt.x, tgt.y, 1, false);
          }
        } else if (inCombat && frontBot.x >= ATK_L - 60 && frontBot.x <= ATK_R + 60) {
          const weights = [['shield', 38], ['explosion', 28], ['lightning', 20], ['slow', 14]];
          const avail = weights.filter(([k]) => state.botSpells[k] > 0);
          if (avail.length) {
            const chosen = weightedPick(avail);
            const tgt = chosen === 'shield' ? frontBot : frontPlayer;
            sim.castSpellAt(chosen, tgt.x, tgt.y, 1, false);
          }
        }
      }
    }
  }
}
