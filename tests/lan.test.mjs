import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { setTimeout as delay } from 'node:timers/promises';
import { createOnlineClient } from '../src/net/online_client.js';

test('game initializes both simulations before binding the battle canvas', async () => {
  globalThis.window = { addEventListener() {} };
  const reachedCanvas = new Error('reached canvas');
  globalThis.document = { getElementById(id) { assert.equal(id, 'battle'); throw reachedCanvas; } };
  try {
    await assert.rejects(import('../src/main.js'), error => error === reachedCanvas);
  } finally {
    delete globalThis.window;
    delete globalThis.document;
  }
});

test('two LAN clients join and receive each other’s orders', { timeout: 10000 }, async t => {
  const server = spawn(process.execPath, ['server.mjs', '--lan'], {
    env: { ...process.env, STICKFRONT_PORT: '0' }, stdio: ['ignore', 'pipe', 'inherit'],
  });
  t.after(() => server.kill());
  const [banner] = await once(server.stdout, 'data');
  globalThis.location = new URL(String(banner).match(/http:\/\/127\.0\.0\.1:\d+/)[0]);
  t.after(() => { delete globalThis.location; });
  const room = Promise.withResolvers();
  const host = createOnlineClient({ onMessage(m) { if (m.t === 'created') room.resolve(m.code); } });
  const guest = createOnlineClient();
  try {
    await host.createRoom('order', '03_frost');
    await guest.joinRoom(await room.promise, 'chaos');
    for (let i = 0; i < 100 && guest.state.time === 0; i++) await delay(30);
    assert.ok(guest.state.time > 0);
    host.setOrder('attack');
    guest.setOrder('retreat');
    for (let i = 0; i < 100; i++) {
      if (host.state.enemyOrder === 'retreat' && guest.state.enemyOrder === 'attack') break;
      await delay(30);
    }
    assert.equal(host.state.enemyOrder, 'retreat');
    assert.equal(guest.state.enemyOrder, 'attack');
  } finally {
    host.leave();
    guest.leave();
  }
});
