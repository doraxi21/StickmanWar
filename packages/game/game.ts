export const TYPES = {
  miner: { name: 'Thợ mỏ', cost: 100, hp: 65, speed: 0, damage: 0, range: 0, description: '+8 vàng / giây', key: '1' },
  sword: { name: 'Kiếm sĩ', cost: 150, hp: 110, speed: 42, damage: 19, range: 28, description: 'Cận chiến · linh hoạt', key: '2' },
  shield: { name: 'Lính khiên', cost: 220, hp: 260, speed: 26, damage: 13, range: 30, description: 'Tiên phong · bền bỉ', key: '3' },
  archer: { name: 'Cung thủ', cost: 180, hp: 70, speed: 34, damage: 15, range: 175, description: 'Tầm xa · hỗ trợ', key: '4' }
};
export const BASE_HP = 1600;
export const ORDERS = { defend: 'Phòng thủ', hold: 'Giữ vị trí', attack: 'Tấn công' };
type Side = 0 | 1;
type UnitType = keyof typeof TYPES;
type Order = keyof typeof ORDERS;

interface Unit {
  id: number;
  side: Side;
  type: UnitType;
  hp: number;
  x: number;
  cooldown: number;
  flash: number;
}

interface Effect {
  from: number;
  to: number;
  side: Side;
  ranged: boolean;
  life: number;
}

export interface Game {
  gold: [number, number];
  base: [number, number];
  units: Unit[];
  effects: Effect[];
  nextId: number;
  time: number;
  order: Order;
  paused: boolean;
  winner: Side | 'draw' | null;
}

function addUnit(g: Game, side: Side, type: UnitType) {
  const index = g.units.filter(u => u.side === side && u.type === type).length;
  const x = type === 'miner' ? 160 + index * 21 : 260 + index * 16;
  g.units.push({ id: g.nextId++, side, type, hp: TYPES[type].hp, x: side === 0 ? x : 1200 - x, cooldown: 0, flash: 0 });
}
export function createGame() {
  const g: Game = { gold: [500, 500], base: [BASE_HP, BASE_HP], units: [], nextId: 1, time: 0, order: 'defend', paused: false, winner: null, effects: [] };
  for (const side of [0, 1] as const) for (const type of ['miner', 'miner', 'sword'] as const) addUnit(g, side, type);
  return g;
}
export function recruit(g: Game, side: Side, type: UnitType) {
  if (![0, 1].includes(side) || !Object.hasOwn(TYPES, type) || g.winner !== null || g.paused) return false;
  if (g.gold[side] < TYPES[type].cost || g.units.filter(u => u.side === side).length >= 24) return false;
  g.gold[side] -= TYPES[type].cost;
  addUnit(g, side, type);
  return true;
}
export function setOrder(g: Game, order: Order) {
  if (!Object.hasOwn(ORDERS, order) || g.winner !== null || g.paused) return false;
  g.order = order;
  return true;
}
export function step(g: Game, dt: number) {
  if (g.paused || g.winner !== null || !Number.isFinite(dt) || dt <= 0) return;
  dt = Math.min(dt, 1);
  g.time += dt;
  for (const side of [0, 1]) g.gold[side] += g.units.filter(u => u.side === side && u.type === 'miner' && u.hp > 0).length * 8 * dt;
  g.effects = g.effects.filter(e => (e.life -= dt) > 0);
  // shortcut: simple 1D combat without collision; replace if unit formations become part of gameplay.
  for (const u of g.units) {
    if (u.hp <= 0 || u.type === 'miner') continue;
    const spec = TYPES[u.type];
    u.cooldown = Math.max(0, u.cooldown - dt);
    u.flash = Math.max(0, u.flash - dt);
    const enemy = g.units.filter(v => v.side !== u.side && v.hp > 0).sort((a, b) => Math.abs(a.x - u.x) - Math.abs(b.x - u.x))[0];
    const enemyBase = u.side === 0 ? 1100 : 100;
    const order = u.side === 0 ? g.order : 'attack';
    const retreat = order === 'defend' && u.x > 300;
    const inRange = enemy && Math.abs(enemy.x - u.x) <= spec.range;
    const atBase = Math.abs(enemyBase - u.x) <= spec.range;
    if (!retreat && (inRange || (atBase && order === 'attack'))) {
      if (u.cooldown === 0) {
        if (inRange) enemy.hp -= spec.damage;
        else g.base[1 - u.side] = Math.max(0, g.base[1 - u.side] - spec.damage);
        u.cooldown = u.type === 'archer' ? 1.25 : 0.8;
        u.flash = 0.2;
        g.effects.push({ from: u.x, to: inRange ? enemy.x : enemyBase, side: u.side, ranged: u.type === 'archer', life: 0.2 });
      }
    } else if (order !== 'hold') {
      const target = order === 'defend' ? 280 : (enemy?.x ?? enemyBase);
      const distance = target - u.x;
      u.x += Math.sign(distance) * Math.min(Math.abs(distance), spec.speed * dt);
    }
  }
  g.units = g.units.filter(u => u.hp > 0);
  if (g.base[0] <= 0 || g.base[1] <= 0) g.winner = g.base[0] <= 0 && g.base[1] <= 0 ? 'draw' : g.base[1] <= 0 ? 0 : 1;
}
