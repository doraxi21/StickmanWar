// Campaign stage definitions & Bot-only progressive balance (Offline vs symmetric Online)

export const BASE_STATUE_HP = 2500;
export const STATUE_HP_STEP_PER_STAGE = 100;
export const BASE_STARTING_GOLD = 500;
export const BASE_PASSIVE_GOLD_PER_SEC = 12;
export const BASE_MINER_GOLD_PER_SEC = 35;

export const STAGES = {
  1: {
    title: 'MÀN 1 · KIẾM SĨ',
    mapId: '01_meadow_dawn',
    focus: 'sword',
    botBurstMode: 'timed',
    botExtraPassive: 0,
    botExtraMiner: 0,
    enemyStatueHp: 2500,
    ratio: { sword: 4, archer: 2, sparta: 1 },
    flex: ['archer', 'sparta'],
  },
  2: {
    title: 'MÀN 2 · CUNG THỦ',
    mapId: '02_canyon_dusk',
    focus: 'archer',
    botBurstMode: 'timed',
    botExtraPassive: 3,
    botExtraMiner: 3,
    enemyStatueHp: 2600,
    ratio: { sword: 3, archer: 4, sparta: 1 },
    flex: ['sparta', 'sword'],
  },
  3: {
    title: 'MÀN 3 · GIÁO KHIÊN',
    mapId: '03_frost',
    focus: 'sparta',
    botBurstMode: 'timed',
    botExtraPassive: 5,
    botExtraMiner: 5,
    enemyStatueHp: 2700,
    ratio: { sparta: 2, sword: 2, archer: 4 },
    flex: ['mage', 'sword'],
  },
  4: {
    title: 'MÀN 4 · PHÁP SƯ',
    mapId: '04_arcane_ruins',
    focus: 'mage',
    botBurstMode: 'timed',
    botExtraPassive: 7,
    botExtraMiner: 7,
    enemyStatueHp: 2800,
    ratio: { sparta: 2, sword: 2, archer: 3, mage: 2 },
    flex: ['giant', 'sparta'],
  },
  5: {
    title: 'MÀN 5 · KHỔNG LỒ',
    mapId: '05_volcanic_citadel',
    focus: 'giant',
    botBurstMode: 'timed',
    botExtraPassive: 9,
    botExtraMiner: 9,
    enemyStatueHp: 2900,
    ratio: { sparta: 2, archer: 3, mage: 1, giant: 2 },
    flex: ['sword', 'mage'],
  },
};

function roundCost5(val) {
  return Math.round(val / 5) * 5;
}

// Player (side 0), Miner, and Online PvP always keep 100% original base prices.
// Offline Bot (side 1) gets -20% on stage focus unit and +5% on the other 4 combat units (Mức A).
export function getUnitCost(type, side, stageNum, specs, mode = 'offline') {
  const base = specs[type].cost;
  if (mode === 'online' || side === 0 || type === 'miner') return base;
  const stg = STAGES[stageNum] || STAGES[3];
  if (type === stg.focus) return roundCost5(base * 0.8);
  return roundCost5(base * 1.05);
}

// Player Statue stays 2500 HP; Offline Enemy Statue scales +100 HP per stage (2500..2900).
export function getStatueMaxHp(side, stageNum, mode = 'offline') {
  if (mode === 'online' || side === 0) return BASE_STATUE_HP;
  const stg = STAGES[stageNum] || STAGES[3];
  return stg.enemyStatueHp || (BASE_STATUE_HP + (stageNum - 1) * STATUE_HP_STEP_PER_STAGE);
}

// Equal 500◆ starting gold for both sides across all stages & modes.
export function getStartingGold(_side, _stageNum, _mode = 'offline') {
  return BASE_STARTING_GOLD;
}

// Player stays 12◆/s; Offline Bot scales +0/+3/+5/+7/+9 ◆/s by stage.
export function getPassiveGoldRate(side, stageNum, mode = 'offline') {
  if (mode === 'online' || side === 0) return BASE_PASSIVE_GOLD_PER_SEC;
  const stg = STAGES[stageNum] || STAGES[3];
  return BASE_PASSIVE_GOLD_PER_SEC + (stg.botExtraPassive || 0);
}

// Player stays 35◆/s per active miner; Offline Bot scales +0/+3/+5/+7/+9 ◆/s by stage.
export function getMinerGoldRate(side, stageNum, mode = 'offline') {
  if (mode === 'online' || side === 0) return BASE_MINER_GOLD_PER_SEC;
  const stg = STAGES[stageNum] || STAGES[3];
  return BASE_MINER_GOLD_PER_SEC + (stg.botExtraMiner || 0);
}
