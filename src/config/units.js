// Unit balance specs, Giant-height range scale, weighted unit slots (Miners = 0 units!), and Hi-Bit sprite clip geometry.

export const MAX_MINERS = 4;
export const MAX_POP = 24;        // Combat unit cap (Miners do NOT consume unit slots!)
export const GIANT_H = 96;        // Standard Giant height in logical px (Archer=3x, Mage=2.5x, Spell=+1x)
export const SWORD_BODY = 32;     // 1 Swordsman body width (Defense anchor = furthest mine + 1 Sword body)
export const ARROW_GRAVITY = 720; // Crisp, fast parabolic arc gravity

export const SPECS = {
  miner:  { name: 'Thợ mỏ',     cost: 150,  hp: 100,  speed: 48, range: 16,                      dmg: 0,  pop: 0, power: 0,  ranged: false, moveAct: 'walk' },
  sword:  { name: 'Kiếm sĩ',    cost: 125,  hp: 100,  speed: 78, range: 28,                      dmg: 14, pop: 1, power: 10, ranged: false, moveAct: 'run' },
  archer: { name: 'Cung thủ',   cost: 300,  hp: 75,   speed: 56, range: GIANT_H * 3,             dmg: 12, pop: 1, power: 16, ranged: true,  moveAct: 'run' },
  sparta: { name: 'Giáo khiên', cost: 500,  hp: 420,  speed: 55, range: 36,                      dmg: 20, pop: 2, power: 30, ranged: false, moveAct: 'run' },
  mage:   { name: 'Pháp sư',      cost: 1200, hp: 150,  speed: 48, range: Math.round(GIANT_H * 2.5), dmg: 52, pop: 3, power: 50, ranged: true,  moveAct: 'fly' },
  giant:  { name: 'Khổng lồ',     cost: 1500, hp: 1050, speed: 34, range: 52,                      dmg: 42, pop: 4, power: 75, ranged: false, moveAct: 'walk' },
  demon:  { name: 'Quỷ Hỗn Mang', cost: 0,    hp: 115,  speed: 74, range: 28,                      dmg: 16, pop: 0, power: 12, ranged: false, moveAct: 'run', bounty: 25 },
};

export const UNIT_CLIPS = {
  miner: {
    cell: [192, 160], anchor: [84, 142], scale: 0.66, headY: -42,
    actions: {
      idle: { frames: 6,  fps: 10, loop: true },
      walk: { frames: 10, fps: 14, loop: true },
      mine: { frames: 10, fps: 14, loop: true },
      die:  { frames: 8,  fps: 12, loop: false },
    },
  },
  sword: {
    cell: [192, 160], anchor: [84, 142], scale: 0.68, headY: -47,
    actions: {
      idle:        { frames: 8,  fps: 10, loop: true },
      run:         { frames: 10, fps: 15, loop: true },
      attack:      { frames: 10, fps: 18, loop: false },
      block:       { frames: 6,  fps: 12, loop: false },
      leap_attack: { frames: 12, fps: 16, loop: false },
      die:         { frames: 8,  fps: 12, loop: false },
    },
  },
  archer: {
    cell: [192, 160], anchor: [84, 142], scale: 0.68, headY: -47,
    actions: {
      idle:   { frames: 8,  fps: 10, loop: true },
      run:    { frames: 10, fps: 15, loop: true },
      attack: { frames: 10, fps: 16, loop: false },
      die:    { frames: 8,  fps: 12, loop: false },
    },
  },
  sparta: {
    cell: [192, 160], anchor: [84, 142], scale: 0.72, headY: -53,
    actions: {
      idle:       { frames: 6, fps: 10, loop: true },
      run:        { frames: 8, fps: 14, loop: true },
      block:      { frames: 8, fps: 12, loop: false },
      jab:        { frames: 6, fps: 16, loop: false },
      throw:      { frames: 8, fps: 16, loop: false },
      draw_sword: { frames: 8, fps: 14, loop: false },
      slash_down: { frames: 8, fps: 18, loop: false },
      slash_jab:  { frames: 6, fps: 16, loop: false },
      draw_spear: { frames: 8, fps: 14, loop: false },
      die:        { frames: 8, fps: 12, loop: false },
    },
  },
  mage: {
    cell: [192, 160], anchor: [84, 142], scale: 0.70, headY: -50,
    actions: {
      idle:        { frames: 6,  fps: 10, loop: true },
      walk:        { frames: 8,  fps: 12, loop: true },
      fly:         { frames: 8,  fps: 14, loop: true },
      cast_single: { frames: 8,  fps: 16, loop: false },
      cast_aoe:    { frames: 10, fps: 16, loop: false },
      die:         { frames: 8,  fps: 12, loop: false },
    },
  },
  giant: {
    cell: [288, 240], anchor: [114, 214], scale: 0.76, headY: -94,
    actions: {
      idle:  { frames: 6,  fps: 8,  loop: true },
      walk:  { frames: 10, fps: 10, loop: true },
      smash: { frames: 10, fps: 14, loop: false },
      stomp: { frames: 10, fps: 14, loop: false },
      die:   { frames: 10, fps: 11, loop: false },
    },
  },
  demon: {
    cell: [192, 160], anchor: [84, 142], scale: 0.70, headY: -50,
    actions: {
      idle:   { frames: 8,  fps: 10, loop: true },
      run:    { frames: 10, fps: 15, loop: true },
      attack: { frames: 10, fps: 18, loop: false },
      die:    { frames: 8,  fps: 12, loop: false },
    },
  },
};
