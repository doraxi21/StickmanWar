// 5 Stockpilable Support Spells (Per-slot cast cooldowns, Unit Shield, Statue Shield, Ice Spikes, Sky Lightning, Mushroom Bomb)

export const MAX_STATUE_SHIELD = 600;
export const SUPPLY_CRATE_GOLD = 700;

export const SPELLS = {
  shield:       { name: 'Khiên Quân',  cost: 275, radius: 86,  color: '#6ef2ff', key: 'Z', instant: false, cooldown: 2.0 },
  statueShield: { name: 'Khiên Tượng', cost: 300, radius: 0,   color: '#38bdf8', key: 'G', instant: true,  cooldown: 2.0 },
  slow:         { name: 'Băng Gai',    cost: 225, radius: 105, color: '#78d2ff', key: 'X', instant: false, cooldown: 1.0, duration: 5.5, tickDmg: 5, slowMul: 0.4 },
  lightning:    { name: 'Sét Đánh',    cost: 350, radius: 66,  color: '#fff380', key: 'V', instant: false, cooldown: 2.5, dmg: 90, statueDmg: 65 },
  explosion:    { name: 'Bom Nấm',     cost: 500, radius: 115, color: '#ff8a3d', key: 'B', instant: false, cooldown: 3.6, dmg: 110, statueDmg: 80 },
};

export const SPELL_KEYS = ['shield', 'statueShield', 'slow', 'lightning', 'explosion'];
