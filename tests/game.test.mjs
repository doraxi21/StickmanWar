import test from 'node:test';
import assert from 'node:assert/strict';
import { createGame, recruit, setOrder, step, TYPES } from '../dist/game.js';

test('recruitment spends gold exactly once and rejects invalid or unaffordable units', () => {
  const g = createGame();
  const before = g.gold[0];
  assert.equal(recruit(g, 0, 'sword'), true);
  assert.equal(g.gold[0], before - TYPES.sword.cost);
  const count = g.units.length;
  g.gold[0] = 0;
  assert.equal(recruit(g, 0, 'shield'), false);
  assert.equal(recruit(g, 0, 'unknown'), false);
  assert.equal(recruit(g, 4, 'sword'), false);
  assert.equal(g.units.length, count);
});
test('miners generate income; pause freezes all simulation', () => {
  const g = createGame();
  const before = g.gold[0];
  step(g, 1);
  assert.ok(g.gold[0] > before);
  g.paused = true;
  const snapshot = structuredClone(g);
  step(g, 1);
  assert.deepEqual(g, snapshot);
});
test('hold stops advancing; attack advances; defend returns troops', () => {
  const g = createGame();
  const u = g.units.find(u => u.side === 0 && u.type === 'sword');
  u.x = 400;
  setOrder(g, 'hold'); step(g, 0.1); assert.equal(u.x, 400);
  setOrder(g, 'attack'); step(g, 0.1); assert.ok(u.x > 400);
  setOrder(g, 'defend'); step(g, 0.1); assert.ok(u.x <= 400);
  assert.equal(setOrder(g, 'invalid'), false);
});
test('combat removes dead units and pays no recurring income for dead miners', () => {
  const g = createGame();
  g.units = g.units.filter(u => u.type === 'sword');
  setOrder(g, 'attack');
  const gold = [...g.gold];
  g.units[0].x = 500; g.units[1].x = 510;
  g.units[1].hp = 1;
  step(g, 0.1);
  assert.equal(g.units.some(u => u.side === 1), false);
  assert.deepEqual(g.gold, gold);
});
test('destroying a base ends the game and blocks further recruitment', () => {
  const g = createGame();
  g.units = g.units.filter(u => u.side === 0 && u.type === 'sword');
  g.units[0].x = 1090; g.base[1] = 1;
  setOrder(g, 'attack');
  step(g, 0.1);
  assert.equal(g.winner, 0); assert.equal(g.base[1], 0);
  assert.equal(recruit(g, 0, 'miner'), false);
  const snapshot = structuredClone(g); step(g, 1); assert.deepEqual(g, snapshot);
});
test('population is capped and reset produces independent fresh state', () => {
  const g = createGame(); g.gold[0] = 100000;
  while (recruit(g, 0, 'sword')) {}
  assert.equal(g.units.filter(u => u.side === 0).length, 24);
  assert.equal(createGame().gold[0], 500);
  assert.equal(createGame().units.length, 6);
});
test('invalid time inputs cannot corrupt simulation', () => {
  const g = createGame(); const before = structuredClone(g);
  for (const dt of [NaN, Infinity, -1, 0]) step(g, dt);
  assert.deepEqual(g, before);
});
test('pause rejects commands and spending', () => {
  const g = createGame(); g.paused = true;
  const before = structuredClone(g);
  assert.equal(recruit(g, 0, 'sword'), false);
  assert.equal(setOrder(g, 'attack'), false);
  assert.deepEqual(g, before);
});
test('archers attack at range without moving into melee', () => {
  const g = createGame(); recruit(g, 0, 'archer');
  g.units = g.units.filter(u => u.type === 'archer' || (u.type === 'sword' && u.side === 1));
  const archer = g.units.find(u => u.type === 'archer');
  const enemy = g.units.find(u => u.side === 1);
  archer.x = 500; enemy.x = 640; setOrder(g, 'attack');
  step(g, 0.1);
  assert.ok(enemy.hp < TYPES.sword.hp);
  assert.equal(archer.x, 500);
});
test('shared match advances without recruiting an opponent', () => {
  const game = createGame();
  for (let i = 0; i < 7; i++) step(game, 1);
  assert.equal(game.units.filter(unit => unit.side === 1).length, 3);
});

import * as local from '../src/game.mjs';
test('bot recruits on schedule and can destroy an undefended base', () => {
  const g = local.createGame();
  for (let i = 0; i < 7; i++) local.step(g, 1);
  assert.ok(g.units.filter(u => u.side === 1).length > 3);
  g.units = g.units.filter(u => u.side === 1 && u.type !== 'miner');
  g.units[0].x = 110; g.units[0].cooldown = 0; g.base[0] = 1;
  local.step(g, 0.1);
  assert.equal(g.winner, 1); assert.equal(g.base[0], 0);
});
