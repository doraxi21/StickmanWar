import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import { activeFx, normalizePackage, resolveFrame, validatePackage } from '../src/assets.mjs';

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const wood = read('../drafts/pale_bastion_defense/wood_barricade/package.json');

test('wood barricade package validates under the generic schema', () => {
  assert.equal(wood.schema, 'stickman-war.asset-package.v1');
  assert.equal(wood.id, 'wood_barricade');
  assert.equal(wood.kind, 'prop');
  assert.deepEqual(validatePackage(wood), wood);
});

test('resolveFrame returns state frame and generated file pattern', () => {
  const intact = resolveFrame(wood, 'intact');
  assert.equal(intact.frame, 0);
  assert.deepEqual(intact.range, [0, 0]);
  assert.equal(intact.file, 'wood_barricade_intact.png');

  const destroyed = resolveFrame(wood, 'destroyed');
  assert.equal(destroyed.frame, 2);
  assert.equal(destroyed.file, 'wood_barricade_destroyed.png');

  assert.throws(() => resolveFrame(wood, 'burning'), /no state burning/);
});

test('normalizePackage refuses inheritance and invalid geometry', () => {
  const inherited = { ...wood, inherits: 'some_other_prop' };
  assert.throws(() => normalizePackage(inherited), /extends\/inherits/);

  const badPivot = structuredClone(wood);
  badPivot.pivot = [96, 58];
  assert.throws(() => normalizePackage(badPivot), /pivot must be inside cell/);

  const badState = structuredClone(wood);
  badState.layers[0].states.destroyed = 9;
  assert.throws(() => normalizePackage(badState), /exceeds frames/);
});

test('activeFx selects only layers whose trigger matches', () => {
  const packageWithFx = structuredClone(wood);
  packageWithFx.layers.push(
    {
      id: 'burn',
      role: 'fx',
      file: 'fx_burn.png',
      frames: 8,
      fps: 12,
      loop: true,
      blend: 'add',
      anchor: [48, 40],
      z: 10,
      trigger: { on: 'state', state: 'damaged' },
      end: 'loop',
    },
    {
      id: 'break',
      role: 'fx',
      file: 'fx_break.png',
      frames: 12,
      fps: 24,
      loop: false,
      trigger: { on: 'transition', from: 'damaged', to: 'destroyed' },
      end: 'remove',
    },
  );
  validatePackage(packageWithFx);

  const damaged = activeFx(packageWithFx, { type: 'state', state: 'damaged' });
  assert.deepEqual(damaged.map(layer => layer.id), ['burn']);

  const broken = activeFx(packageWithFx, {
    type: 'transition',
    from: 'damaged',
    to: 'destroyed',
  });
  assert.deepEqual(broken.map(layer => layer.id), ['break']);

  const manual = activeFx(packageWithFx, { type: 'manual' });
  assert.equal(manual.length, 0);
});
