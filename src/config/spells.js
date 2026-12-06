// 5 Stockpilable Support Spells (Unit Shield bar-only, Statue Shield 360° dome, Ice Spikes, Sky Lightning, X-Stem Mushroom)

export const MAX_STATUE_SHIELD = 600;

export const SPELLS = {
  shield:       { name: 'Khiên Quân',  cost: 275, radius: 86,  color: '#6ef2ff', key: 'Z', instant: false },
  statueShield: { name: 'Khiên Tượng', cost: 300, radius: 0,   color: '#38bdf8', key: 'G', instant: true },
  slow:         { name: 'Băng Gai',    cost: 225, radius: 105, color: '#78d2ff', key: 'X', instant: false },
  lightning:    { name: 'Sét Đánh',    cost: 350, radius: 66,  color: '#fff380', key: 'V', instant: false },
  explosion:    { name: 'Bom Nấm',     cost: 500, radius: 115, color: '#ff8a3d', key: 'B', instant: false },
};

export const SPELL_KEYS = ['shield', 'statueShield', 'slow', 'lightning', 'explosion'];
