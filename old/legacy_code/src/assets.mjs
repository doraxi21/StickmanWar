// Minimal loader/validator for stickman-war.asset-package.v1.
// It intentionally has no dependencies: the schema is the contract, this is
// the runtime guard used before any package reaches the renderer.

const KINDS = new Set(['prop', 'fx', 'illustration']);
const ROLES = new Set(['base', 'fx', 'light', 'shadow']);
const BLENDS = new Set(['normal', 'add', 'multiply', 'screen']);
const ENDS = new Set(['loop', 'hold', 'remove']);
const TRIGGERS = new Set(['manual', 'state', 'transition', 'interval', 'event']);
const HEX = /^#[0-9a-fA-F]{6}$/;
const ID = /^[a-z][a-z0-9_]*$/;

const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const isInt = value => Number.isInteger(value) && value >= 0;
const isPair = (value, min = 1) =>
  Array.isArray(value) && value.length === 2 && value.every(n => Number.isInteger(n) && n >= min);

function fail(errors) {
  if (errors.length) {
    throw new Error(`asset package: ${errors.join('; ')}`);
  }
}

export function validatePackage(pkg) {
  const errors = [];
  if (!isObject(pkg)) {
    throw new Error('asset package: expected an object');
  }
  if ('extends' in pkg || 'inherits' in pkg) {
    errors.push('object isolation: extends/inherits are forbidden');
  }
  if (pkg.schema !== 'stickman-war.asset-package.v1') {
    errors.push(`unsupported schema ${String(pkg.schema)}`);
  }
  if (typeof pkg.id !== 'string' || !ID.test(pkg.id)) {
    errors.push('id must be snake_case');
  }
  if (!KINDS.has(pkg.kind)) {
    errors.push(`kind must be one of ${[...KINDS].join(', ')}`);
  }
  if (!isPair(pkg.cell)) {
    errors.push('cell must be [width, height]');
  }
  if (!isPair(pkg.pivot, 0)) {
    errors.push('pivot must be [x, y]');
  } else if (isPair(pkg.cell)) {
    const [x, y] = pkg.pivot;
    const [w, h] = pkg.cell;
    if (x >= w || y >= h) {
      errors.push('pivot must be inside cell');
    }
  }
  if (pkg.baseline !== undefined && !isInt(pkg.baseline)) {
    errors.push('baseline must be a non-negative integer');
  } else if (pkg.baseline !== undefined && isPair(pkg.cell) && pkg.baseline > pkg.cell[1]) {
    errors.push('baseline must be inside cell height');
  }
  if (pkg.collision !== undefined) {
    const c = pkg.collision;
    if (!isObject(c) || !isInt(c.x) || !isInt(c.y) || !isInt(c.w) || !isInt(c.h)) {
      errors.push('collision must contain integer x, y, w, h');
    }
  }
  if (pkg.render !== undefined) {
    const r = pkg.render;
    if (!isObject(r)) {
      errors.push('render must be an object');
    } else {
      if (r.scale !== undefined && (!(typeof r.scale === 'number') || r.scale < 1)) {
        errors.push('render.scale must be >= 1');
      }
      if (r.snap !== undefined && !['art-px', 'device-px'].includes(r.snap)) {
        errors.push('render.snap must be art-px or device-px');
      }
      if (r.blend !== undefined && !BLENDS.has(r.blend)) {
        errors.push('render.blend is invalid');
      }
    }
  }
  if (!Array.isArray(pkg.layers) || pkg.layers.length === 0) {
    errors.push('layers must be a non-empty array');
  } else {
    const ids = new Set();
    pkg.layers.forEach((layer, index) => {
      const label = `layers[${index}]`;
      if (!isObject(layer)) {
        errors.push(`${label} must be an object`);
        return;
      }
      if (typeof layer.id !== 'string' || !ID.test(layer.id) || ids.has(layer.id)) {
        errors.push(`${label}.id must be a unique snake_case string`);
      } else {
        ids.add(layer.id);
      }
      if (!ROLES.has(layer.role)) {
        errors.push(`${label}.role is invalid`);
      }
      if (!layer.file && !layer.pattern) {
        errors.push(`${label} needs file or pattern`);
      }
      if (layer.frameSize !== undefined && !isPair(layer.frameSize)) {
        errors.push(`${label}.frameSize must be [width, height]`);
      }
      if (!Number.isInteger(layer.frames) || layer.frames < 1) {
        if (!layer.states) {
          errors.push(`${label} needs frames or states`);
        }
      }
      if (layer.fps !== undefined && (!(typeof layer.fps === 'number') || layer.fps <= 0)) {
        errors.push(`${label}.fps must be > 0`);
      }
      if (layer.blend !== undefined && !BLENDS.has(layer.blend)) {
        errors.push(`${label}.blend is invalid`);
      }
      if (layer.end !== undefined && !ENDS.has(layer.end)) {
        errors.push(`${label}.end is invalid`);
      }
      if (layer.anchor !== undefined && !isPair(layer.anchor, 0)) {
        errors.push(`${label}.anchor must be [x, y]`);
      }
      if (layer.states !== undefined) {
        if (!isObject(layer.states)) {
          errors.push(`${label}.states must be an object`);
        } else {
          Object.entries(layer.states).forEach(([state, value]) => {
            const frames = Array.isArray(value) ? value : [value];
            if (!frames.every(isInt)) {
              errors.push(`${label}.states.${state} must be a frame or range`);
            } else if (Number.isInteger(layer.frames) && frames.some(frame => frame >= layer.frames)) {
              errors.push(`${label}.states.${state} exceeds frames`);
            }
          });
        }
      }
      if (layer.trigger !== undefined) {
        const t = layer.trigger;
        if (!isObject(t) || !TRIGGERS.has(t.on)) {
          errors.push(`${label}.trigger.on is invalid`);
        } else {
          if (t.on === 'state' && typeof t.state !== 'string') {
            errors.push(`${label}.trigger.state is required`);
          }
          if (t.on === 'transition' && (!t.from || !t.to)) {
            errors.push(`${label}.trigger needs from and to`);
          }
          if (t.gap_s !== undefined && (!Array.isArray(t.gap_s) || t.gap_s.length !== 2 || t.gap_s.some(v => typeof v !== 'number' || v < 0))) {
            errors.push(`${label}.trigger.gap_s must be [min, max]`);
          }
        }
      }
    });
  }
  if (pkg.anchors !== undefined) {
    if (!isObject(pkg.anchors) || Object.values(pkg.anchors).some(anchor => !isPair(anchor, 0))) {
      errors.push('anchors values must be [x, y]');
    }
  }
  if (pkg.palette !== undefined && (!Array.isArray(pkg.palette) || pkg.palette.some(colour => typeof colour !== 'string' || !HEX.test(colour)))) {
    errors.push('palette must contain #RRGGBB strings');
  }
  if (!isObject(pkg.provenance)) {
    errors.push('provenance must be an object');
  } else {
    if (typeof pkg.provenance.route !== 'string' || !pkg.provenance.route) {
      errors.push('provenance.route is required');
    }
    if (!Number.isInteger(pkg.provenance.credit) || pkg.provenance.credit < 0) {
      errors.push('provenance.credit must be a non-negative integer');
    }
  }
  if (pkg.kind === 'illustration') {
    if (!isObject(pkg.textSlots) || Object.values(pkg.textSlots).some(slot => !isPair(slot, 0))) {
      errors.push('illustration needs textSlots with [x, y] values');
    }
    if (!Array.isArray(pkg.variants) || pkg.variants.length === 0) {
      errors.push('illustration needs variants');
    }
  }
  fail(errors);
  return pkg;
}

export function normalizePackage(pkg) {
  return validatePackage(structuredClone(pkg));
}

export function resolveFrame(pkg, state, layerId = 'base') {
  validatePackage(pkg);
  const layer = pkg.layers.find(item => item.id === layerId);
  if (!layer) {
    throw new Error(`asset package ${pkg.id}: missing layer ${layerId}`);
  }
  const value = layer.states?.[state];
  if (value === undefined) {
    throw new Error(`asset package ${pkg.id}: layer ${layerId} has no state ${state}`);
  }
  const range = Array.isArray(value) ? value : [value, value];
  const frame = range[0];
  const file = layer.file
    ? layer.file
    : layer.pattern
      ? layer.pattern.replaceAll('{state}', state).replaceAll('{frame}', String(frame).padStart(2, '0'))
      : null;
  return { layer, state, frame, range, file };
}

export function activeFx(pkg, event) {
  validatePackage(pkg);
  if (!isObject(event) || typeof event.type !== 'string') {
    throw new Error('event.type is required');
  }
  return pkg.layers.filter(layer => {
    if (layer.role !== 'fx' && layer.role !== 'light') {
      return false;
    }
    const trigger = layer.trigger;
    if (!trigger || trigger.on !== event.type) {
      return false;
    }
    if (event.type === 'state') {
      return trigger.state === event.state;
    }
    if (event.type === 'transition') {
      return trigger.from === event.from && trigger.to === event.to;
    }
    if (event.type === 'event') {
      return trigger.name === event.name;
    }
    return true;
  });
}

export async function loadAssetPackage(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`loadAssetPackage: ${response.status} ${response.statusText}`);
  }
  return validatePackage(await response.json());
}
