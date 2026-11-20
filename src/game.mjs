import { createGame as createMatch, step as advance, recruit } from '../dist/game.js';
export { recruit, setOrder, TYPES, ORDERS } from '../dist/game.js';

const sequence = ['sword', 'archer', 'sword', 'shield'];

export function createGame() {
  return { ...createMatch(), nextBotTurn: 6, botIndex: 0 };
}

export function step(game, dt) {
  const previousTime = game.time;
  advance(game, dt);
  if (game.time > previousTime && game.time >= game.nextBotTurn && game.winner === null) {
    recruit(game, 1, sequence[game.botIndex % sequence.length]);
    game.botIndex++;
    game.nextBotTurn += 6;
  }
}
