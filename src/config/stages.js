// Campaign stage definitions (Commit 1: preserves exact migrated v3 settings; upgraded in Commit 2!)

export const BASE_STATUE_HP = 2500;
export const BASE_STARTING_GOLD = 500;
export const BASE_PASSIVE_GOLD_PER_SEC = 12;
export const BASE_MINER_GOLD_PER_SEC = 35;

export const STAGES = {
  1: { title: 'MÀN 1 · KIẾM SĨ',    mapId: '03_frost', focus: 'sword',  botBonusGold: 100, ratio: { sword: 4, archer: 2, sparta: 1 }, flex: ['archer', 'sparta'] },
  2: { title: 'MÀN 2 · CUNG THỦ',   mapId: '03_frost', focus: 'archer', botBonusGold: 225, ratio: { sword: 3, archer: 4, sparta: 1 }, flex: ['sparta', 'sword'] },
  3: { title: 'MÀN 3 · GIÁO KHIÊN', mapId: '03_frost', focus: 'sparta', botBonusGold: 350, ratio: { sparta: 2, sword: 2, archer: 4 }, flex: ['mage', 'sword'] },
  4: { title: 'MÀN 4 · PHÁP SƯ',    mapId: '03_frost', focus: 'mage',   botBonusGold: 500, ratio: { sparta: 2, sword: 2, archer: 3, mage: 2 }, flex: ['giant', 'sparta'] },
  5: { title: 'MÀN 5 · KHỔNG LỒ',   mapId: '03_frost', focus: 'giant',  botBonusGold: 700, ratio: { sparta: 2, archer: 3, mage: 1, giant: 2 }, flex: ['sword', 'mage'] },
};

export function getUnitCost(type, side, stageNum, specs) {
  return specs[type].cost;
}

export function getStatueMaxHp(side, stageNum) {
  return BASE_STATUE_HP;
}

export function getStartingGold(side, stageNum) {
  const stg = STAGES[stageNum] || STAGES[3];
  return side === 0 ? BASE_STARTING_GOLD : BASE_STARTING_GOLD + stg.botBonusGold;
}

export function getPassiveGoldRate(side, stageNum) {
  return BASE_PASSIVE_GOLD_PER_SEC;
}

export function getMinerGoldRate(side, stageNum) {
  return BASE_MINER_GOLD_PER_SEC;
}
