// v3 Full-Roster Interactive Hi-Bit Frost Battlefield (1920x360 = 3 full 640x360 screens)
// ALL 6 UNITS use real v3 Hi-Bit multi-action sprite sheets (Player + Crimson-tinted Enemy):
//   miner (4), sword (6), archer (4 + arrow), sparta (10 + spear), mage (6), giant (5, 192x192)
// Plus Hi-Bit classic carved base statue (props/statue_default.png), gold_mine_2x (base+glint),
// pickaxe gold-strike sparks, and patch-gg/pixelfx Fireball + Explosion.

window.createV3Battlefield = function createV3Battlefield({ canvas, minimapCanvas, onHudUpdate }) {
  const ctx = canvas.getContext('2d');
  const mctx = minimapCanvas ? minimapCanvas.getContext('2d') : null;

  const VIEW_W = 640;
  const VIEW_H = 360;
  const WORLD_W = 1920;
  const GROUND_TOP = 224;
  const GROUND_BOT = 346;
  const STATUE_L = 118;
  const STATUE_R = 1802;

  const MINES = [
    { side: 0, x: 228, y: 256 },
    { side: 0, x: 296, y: 312 },
    { side: 0, x: 384, y: 252 },
    { side: 0, x: 456, y: 318 },
    { side: 1, x: 1692, y: 256 },
    { side: 1, x: 1624, y: 312 },
    { side: 1, x: 1536, y: 252 },
    { side: 1, x: 1464, y: 318 },
  ];

  function loadImg(src, onLoad) {
    const im = new Image();
    if (onLoad) im.onload = () => onLoad(im);
    im.src = src;
    return im;
  }

  // Generate crisp pixel-exact crimson enemy variant on an offscreen canvas (matching docs/TECH.md tint rule)
  function makeEnemyTint(srcImg) {
    try {
      const c = document.createElement('canvas');
      c.width = srcImg.naturalWidth;
      c.height = srcImg.naturalHeight;
      const g = c.getContext('2d');
      g.drawImage(srcImg, 0, 0);
      const id = g.getImageData(0, 0, c.width, c.height);
      const d = id.data;
      for (let i = 0; i < d.length; i += 4) {
        if (d[i + 3] < 128) continue;
        const r = d[i], gr = d[i + 1], b = d[i + 2];
        // Shift near-black ink body into rich Stick War maroon-crimson (#6a1218) while keeping highlights crisp!
        if (r < 48 && gr < 54 && b < 68) {
          d[i] = Math.min(255, r + 88);
          d[i + 1] = Math.max(0, Math.round(gr * 0.45));
          d[i + 2] = Math.max(0, Math.round(b * 0.45));
        } else if (gr > r + 15 && gr > b + 5) {
          // Turn emerald archer hood -> dark crimson-amber for enemy team readability
          d[i] = Math.min(255, Math.round(gr * 1.15));
          d[i + 1] = Math.round(r * 0.75 + 24);
          d[i + 2] = Math.round(b * 0.6);
        } else {
          // Subtle warm crimson tint on steel/robes
          d[i] = Math.min(255, Math.round(r * 1.08 + 14));
          d[i + 1] = Math.round(gr * 0.86);
          d[i + 2] = Math.round(b * 0.82);
        }
      }
      g.putImageData(id, 0, 0);
      return c;
    } catch {
      return srcImg; // Graceful fallback if browser blocks pixel read on file://
    }
  }

  const mapLayers = {
    sky: loadImg('./map_frost_wide/layer_sky_moon.png'),
    mtns: loadImg('./map_frost_wide/layer_mountains_1280.png'),
    trees: loadImg('./map_frost_wide/layer_trees_1600.png'),
    ground: loadImg('./map_frost_wide/layer_ground_1920.png'),
  };

  const props = {
    mineBase: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_base.png'),
    mineGlint: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_glint.png'),
    statue: loadImg('./props/statue_default.png'),
    arrow: loadImg('./archer/items/arrow.png'),
    spear: loadImg('./sparta/items/spear.png'),
  };

  const UNIT_CLIPS = {
    miner: {
      cell: 128, anchor: [58, 116], dieAnchor: [76, 116], scale: 0.66,
      actions: {
        idle: { frames: 6,  fps: 10, loop: true },
        walk: { frames: 10, fps: 14, loop: true },
        mine: { frames: 10, fps: 14, loop: true },
        die:  { frames: 8,  fps: 12, loop: false },
      },
    },
    sword: {
      cell: 128, anchor: [58, 116], dieAnchor: [58, 116], scale: 0.68,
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
      cell: 128, anchor: [58, 116], dieAnchor: [76, 116], scale: 0.68,
      actions: {
        idle:   { frames: 8,  fps: 10, loop: true },
        run:    { frames: 10, fps: 15, loop: true },
        attack: { frames: 10, fps: 16, loop: false },
        die:    { frames: 8,  fps: 12, loop: false },
      },
    },
    sparta: {
      cell: 128, anchor: [58, 116], dieAnchor: [76, 116], scale: 0.72,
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
      cell: 128, anchor: [58, 116], dieAnchor: [76, 116], scale: 0.70,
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
      cell: 192, anchor: [92, 178], dieAnchor: [110, 178], scale: 0.76,
      actions: {
        idle:  { frames: 6,  fps: 8,  loop: true },
        walk:  { frames: 10, fps: 10, loop: true },
        smash: { frames: 10, fps: 14, loop: false },
        stomp: { frames: 10, fps: 14, loop: false },
        die:   { frames: 10, fps: 11, loop: false },
      },
    },
  };

  // Load all sheets + prebuild enemy tinted canvases
  const sheets = {};
  const enemySheets = {};
  for (const [unit, cfg] of Object.entries(UNIT_CLIPS)) {
    sheets[unit] = {};
    enemySheets[unit] = {};
    for (const act of Object.keys(cfg.actions)) {
      sheets[unit][act] = loadImg(`./${unit}/${act}/${act}_sheet_1x.png`, im => {
        enemySheets[unit][act] = makeEnemyTint(im);
      });
    }
  }

  const vfx = {
    fireball: loadImg('../v2_hibit/pixelfx_fireball/sheet.png'),
    explosion: loadImg('../v2_hibit/pixelfx_explosion/sheet.png'),
  };

  const SPECS = {
    miner:  { cost: 150,  hp: 75,   speed: 44, range: 16,  dmg: 0,  moveAct: 'walk' },
    sword:  { cost: 125,  hp: 150,  speed: 74, range: 28,  dmg: 22, moveAct: 'run' },
    archer: { cost: 300,  hp: 85,   speed: 54, range: 190, dmg: 16, moveAct: 'run' },
    sparta: { cost: 500,  hp: 290,  speed: 52, range: 34,  dmg: 26, moveAct: 'run' },
    mage:   { cost: 1200, hp: 100,  speed: 46, range: 235, dmg: 44, moveAct: 'fly' },
    giant:  { cost: 1500, hp: 920,  speed: 32, range: 48,  dmg: 68, moveAct: 'walk' },
  };

  let state = null;
  let camX = 0;
  let targetCamX = 0;
  let dragging = false;
  let dragStartX = 0;
  let camStartX = 0;
  let dragMoved = false;
  let shake = 0;

  function reset() {
    state = {
      time: 0,
      paused: false,
      gold: 1850,
      enemyGold: 1600,
      hp: [1600, 1600],
      order: 'attack',
      enemyOrder: 'attack',
      nextId: 1,
      units: [],
      corpses: [],
      fireballs: [],
      explosions: [],
      projectiles: [], // arrows & thrown Spartan spears
      popups: [],
      sparks: [],
      aiTimer: 2.8,
    };

    // Showcase ALL 6 Hi-Bit units right away! (Miners spaced ~1 full body behind gold piles)
    spawn('miner',  0, 184, 256);
    spawn('miner',  0, 252, 312);
    spawn('sword',  0, 560, 268);
    spawn('sword',  0, 600, 304);
    spawn('archer', 0, 465, 286);
    spawn('sparta', 0, 650, 286);
    spawn('mage',   0, 410, 302);
    spawn('giant',  0, 510, 294);

    // Enemy crimson Hi-Bit army across midfield
    spawn('miner',  1, 1736, 256);
    spawn('miner',  1, 1668, 312);
    spawn('sword',  1, 1140, 270);
    spawn('sword',  1, 1185, 306);
    spawn('archer', 1, 1280, 284);
    spawn('sparta', 1, 1095, 288);
    spawn('mage',   1, 1345, 298);
    spawn('giant',  1, 1225, 296);

    camX = 240;
    targetCamX = 240;
    notifyHud();
  }

  function spawn(type, side, cx, cy) {
    const spec = SPECS[type];
    if (!spec) return false;
    if (cx === undefined) {
      if (side === 0) {
        if (state.gold < spec.cost || state.units.filter(u => u.side === 0).length >= 40) return false;
        state.gold -= spec.cost;
      } else {
        if (state.enemyGold < spec.cost || state.units.filter(u => u.side === 1).length >= 40) return false;
        state.enemyGold -= spec.cost;
      }
    }
    const id = state.nextId++;
    const x = cx !== undefined ? cx : (side === 0 ? STATUE_L + 44 : STATUE_R - 44);
    const y = cy !== undefined ? cy : (GROUND_TOP + 22 + ((id * 39) % (GROUND_BOT - GROUND_TOP - 32)));
    const mineIdx = type === 'miner'
      ? MINES.findIndex((m, idx) => m.side === side && !state.units.some(u => u.mine === idx))
      : -1;
    state.units.push({
      id, side, type, x, y,
      hp: spec.hp, maxHp: spec.hp,
      facing: side === 0 ? 1 : -1,
      action: 'idle',
      frame: 0,
      animAcc: 0,
      cd: 0.35 + Math.random() * 0.4,
      specialCd: 2.2 + Math.random() * 2.5,
      blockCd: 0,
      actionLock: 0,
      hitDealt: false,
      leapTargetX: x,
      spearThrown: false,
      mine: mineIdx,
    });
    notifyHud();
    return true;
  }

  function setAction(u, act) {
    const cfg = UNIT_CLIPS[u.type];
    if (!cfg.actions[act]) act = 'idle';
    if (u.action === act) return;
    u.action = act;
    u.frame = 0;
    u.animAcc = 0;
    u.hitDealt = false;
  }

  function setOrder(ord) {
    if (!['retreat', 'defend', 'attack'].includes(ord)) return;
    state.order = ord;
    notifyHud();
  }

  function togglePause() {
    state.paused = !state.paused;
    notifyHud();
  }

  function addPopup(x, y, text, color = '#ff4a3d') {
    state.popups.push({ x, y: y - 50, text, color, life: 0.72 });
  }

  function spawnSparkBurst(x, y, dir = 1, count = 6, palette = ['#fffce0', '#ffd54a', '#ff8e2b']) {
    // Crisp central flash cross
    state.sparks.push({ kind: 'flash', x, y, vx: 0, vy: 0, life: 0.13, maxLife: 0.13, color: palette[0] });
    // Flying pixel embers / ore sparks with arc gravity
    for (let i = 0; i < count; i++) {
      const spread = (Math.random() - 0.5) * 2.1;
      const vx = (-dir * (26 + Math.random() * 54)) + spread * 34;
      const vy = -(38 + Math.random() * 64);
      const col = palette[i % palette.length];
      const life = 0.22 + Math.random() * 0.18;
      state.sparks.push({ kind: 'dot', x, y, vx, vy, life, maxLife: life, color: col, size: i < 2 ? 3 : 2 });
    }
  }

  function damageUnit(target, dmg, attackerX) {
    // Sword & Sparta can raise real Hi-Bit BLOCK!
    if ((target.type === 'sword' || target.type === 'sparta') && target.blockCd <= 0 && target.actionLock <= 0) {
      const chance = target.type === 'sparta' ? 0.55 : 0.38;
      if (Math.random() < chance) {
        target.blockCd = 2.4;
        target.actionLock = target.type === 'sparta' ? 8 / 12 : 6 / 12;
        setAction(target, 'block');
        const reduced = Math.max(3, Math.round(dmg * (target.type === 'sparta' ? 0.25 : 0.38)));
        target.hp -= reduced;
        addPopup(target.x, target.y, `ĐỠ -${reduced}`, '#81e6f0');
        spawnSparkBurst(target.x + target.facing * 14, target.y - 30, target.facing, 5, ['#eefcff', '#81e6f0', '#ffd54a']);
        return;
      }
    }
    target.hp -= dmg;
    addPopup(target.x, target.y, `-${dmg}`);
    if (attackerX !== undefined) {
      spawnSparkBurst((target.x + attackerX) * 0.5, target.y - 28, Math.sign(target.x - attackerX) || 1, 4, ['#fff9c4', '#ffb84d', '#ff5a3c']);
    }
  }

  function castFireballAt(worldX, worldY, side = 0, startX) {
    const tx = Math.max(120, Math.min(WORLD_W - 100, worldX));
    const ty = Math.max(GROUND_TOP + 16, Math.min(GROUND_BOT - 8, worldY || 288));
    const dir = startX !== undefined ? (tx >= startX ? 1 : -1) : (side === 0 ? 1 : -1);
    const sx = startX !== undefined ? startX : Math.max(40, tx - 320);
    state.fireballs.push({ side, x: sx, y: ty - 28, tx, ty, vx: dir * 300, frame: 0, acc: 0, dmg: 52 });
  }

  function triggerSwordLeap() {
    for (const u of state.units) {
      if (u.side === 0 && u.type === 'sword' && u.actionLock <= 0) {
        u.specialCd = 3.5;
        u.actionLock = 12 / 16;
        u.leapTargetX = Math.min(WORLD_W - 140, u.x + u.facing * 72);
        setAction(u, 'leap_attack');
      }
    }
  }

  function spawnExplosion(x, y, side, dmg) {
    state.explosions.push({ x, y, frame: 0, acc: 0 });
    shake = Math.min(7, shake + 4.5);
    if (dmg > 0) {
      for (const u of state.units) {
        if (u.side !== side && Math.hypot(u.x - x, (u.y - y) * 1.4) <= 64) damageUnit(u, dmg);
      }
      if (side === 0 && Math.abs(STATUE_R - x) <= 75) state.hp[1] = Math.max(0, state.hp[1] - dmg);
      if (side === 1 && Math.abs(STATUE_L - x) <= 75) state.hp[0] = Math.max(0, state.hp[0] - dmg);
    }
  }

  function step(dt) {
    if (state.paused) return;
    state.time += dt;
    shake = Math.max(0, shake - dt * 20);

    state.aiTimer -= dt;
    if (state.aiTimer <= 0) {
      state.aiTimer = 3.5;
      const eCombat = state.units.filter(u => u.side === 1 && u.type !== 'miner').length;
      if (eCombat < 9) {
        const r = Math.random();
        spawn(r < 0.36 ? 'sword' : r < 0.62 ? 'archer' : r < 0.82 ? 'sparta' : r < 0.94 ? 'mage' : 'giant', 1);
      }
      state.enemyOrder = eCombat >= 3 ? 'attack' : 'defend';
    }

    for (const u of state.units) {
      if (u.hp <= 0) continue;
      const spec = SPECS[u.type];
      const cfg = UNIT_CLIPS[u.type];
      u.cd = Math.max(0, u.cd - dt);
      u.specialCd = Math.max(0, u.specialCd - dt);
      u.blockCd = Math.max(0, u.blockCd - dt);
      u.actionLock = Math.max(0, u.actionLock - dt);

      const meta = cfg.actions[u.action] || cfg.actions.idle;
      const prevFrame = u.frame;
      u.animAcc += dt;
      while (u.animAcc >= 1 / meta.fps) {
        u.animAcc -= 1 / meta.fps;
        if (meta.loop) u.frame = (u.frame + 1) % meta.frames;
        else u.frame = Math.min(meta.frames - 1, u.frame + 1);
      }
      // Pickaxe hits gold ore on mine impact frame f05 -> spray golden sparks!
      if (u.type === 'miner' && u.action === 'mine' && prevFrame !== 5 && u.frame === 5) {
        const m = u.mine >= 0 ? MINES[u.mine] : MINES[u.side * 4];
        spawnSparkBurst(m.x + (u.side === 0 ? -10 : 10), m.y - 12, u.facing, 7);
      }

      const ord = u.side === 0 ? state.order : state.enemyOrder;

      // Locked combat animations across ALL 6 classes!
      if (u.actionLock > 0) {
        const foes = state.units
          .filter(v => v.side !== u.side && v.hp > 0)
          .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y));
        const foe = foes[0];
        const enemyBaseX = u.side === 0 ? STATUE_R : STATUE_L;

        if (u.action === 'leap_attack') {
          if (u.frame >= 2 && u.frame <= 7) u.x += (u.leapTargetX - u.x) * Math.min(1, dt * 7.5);
          if (u.frame >= 7 && !u.hitDealt) {
            u.hitDealt = true;
            shake = Math.max(shake, 2.5);
            for (const f of foes) if (Math.hypot(f.x - u.x, f.y - u.y) <= 46) damageUnit(f, Math.round(spec.dmg * 1.45), u.x);
          }
        } else if (u.type === 'archer' && u.action === 'attack' && u.frame >= 6 && !u.hitDealt) {
          u.hitDealt = true;
          state.projectiles.push({ kind: 'arrow', x: u.x + u.facing * 18, y: u.y - 30, side: u.side, dir: u.facing, speed: 320, life: 0.78, dmg: spec.dmg });
        } else if (u.type === 'sparta' && u.action === 'throw' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true;
          u.spearThrown = true;
          state.projectiles.push({ kind: 'spear', x: u.x + u.facing * 20, y: u.y - 34, side: u.side, dir: u.facing, speed: 340, life: 0.65, dmg: 38 });
        } else if (u.type === 'mage' && u.action === 'cast_single' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true;
          const tx = foe ? foe.x : enemyBaseX;
          const ty = foe ? foe.y : u.y;
          castFireballAt(tx, ty, u.side, u.x + u.facing * 22);
        } else if (u.type === 'mage' && u.action === 'cast_aoe' && u.frame >= 6 && !u.hitDealt) {
          u.hitDealt = true;
          const tx = foe ? foe.x : enemyBaseX;
          const ty = foe ? foe.y : u.y;
          spawnExplosion(tx, ty, u.side, 64);
        } else if (u.type === 'giant' && (u.action === 'smash' || u.action === 'stomp') && u.frame >= 5 && !u.hitDealt) {
          u.hitDealt = true;
          shake = Math.max(shake, 5.5);
          const radius = u.action === 'smash' ? 74 : 62;
          let hitAny = false;
          for (const f of foes) {
            if (Math.hypot(f.x - (u.x + u.facing * 24), f.y - u.y) <= radius) {
              damageUnit(f, u.action === 'smash' ? spec.dmg : Math.round(spec.dmg * 0.75), u.x);
              hitAny = true;
            }
          }
          if (!hitAny && Math.abs(enemyBaseX - u.x) <= spec.range + 36) {
            state.hp[1 - u.side] = Math.max(0, state.hp[1 - u.side] - spec.dmg);
            addPopup(enemyBaseX, 270, `-${spec.dmg}`);
          }
        } else if (['attack', 'jab', 'slash_down', 'slash_jab'].includes(u.action) && u.frame >= 3 && !u.hitDealt) {
          u.hitDealt = true;
          if (foe && Math.hypot(foe.x - u.x, foe.y - u.y) <= spec.range + 16) {
            damageUnit(foe, spec.dmg, u.x);
          } else if (Math.abs(enemyBaseX - u.x) <= spec.range + 30) {
            state.hp[1 - u.side] = Math.max(0, state.hp[1 - u.side] - spec.dmg);
            addPopup(enemyBaseX, 270, `-${spec.dmg}`);
          }
        }
        continue;
      }

      // Miner behavior (stand ~1 full body width back from gold pile so pickaxe tip hits ore cleanly!)
      if (u.type === 'miner') {
        const m = u.mine >= 0 ? MINES[u.mine] : MINES[u.side * 4];
        const gx = ord === 'retreat' ? (u.side === 0 ? 78 : WORLD_W - 78) : m.x + (u.side === 0 ? -44 : 44);
        const gy = ord === 'retreat' ? 278 : m.y + 4;
        const dx = gx - u.x, dy = gy - u.y, d = Math.hypot(dx, dy);
        if (d > 5) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * dt);
          u.y += (dy / d) * Math.min(d, spec.speed * 0.7 * dt);
          setAction(u, 'walk');
        } else if (ord !== 'retreat') {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'mine');
          if (u.side === 0) state.gold += 12 * dt;
          else state.enemyGold += 12 * dt;
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
        continue;
      }

      // Global Retreat
      if (ord === 'retreat') {
        const sx = u.side === 0 ? 86 + (u.id % 5) * 10 : WORLD_W - 86 - (u.id % 5) * 10;
        const dx = sx - u.x;
        if (Math.abs(dx) > 5) {
          u.facing = Math.sign(dx);
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.15 * dt);
          setAction(u, spec.moveAct);
        } else {
          if (u.type === 'sparta' && u.spearThrown) {
            u.spearThrown = false;
            u.actionLock = 8 / 14;
            setAction(u, 'draw_spear');
          } else {
            u.facing = u.side === 0 ? 1 : -1;
            setAction(u, 'idle');
          }
        }
        continue;
      }

      const foes = state.units
        .filter(v => v.side !== u.side && v.hp > 0)
        .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y));
      const foe = foes[0];
      const enemyBaseX = u.side === 0 ? STATUE_R : STATUE_L;
      const defendX = u.side === 0 ? 520 + (u.id % 5) * 16 : WORLD_W - 520 - (u.id % 5) * 16;
      const foeDist = foe ? Math.hypot(foe.x - u.x, (foe.y - u.y) * 1.15) : Infinity;

      // Sparta mid-range spear throw (then switches to gladius!)
      if (u.type === 'sparta' && !u.spearThrown && foe && foeDist > 75 && foeDist < 155 && ord === 'attack' && u.specialCd <= 0) {
        u.facing = Math.sign(foe.x - u.x) || 1;
        u.specialCd = 6.0;
        u.actionLock = 8 / 16;
        setAction(u, 'throw');
        continue;
      }
      // Swordwrath leap attack gap-closer
      if (u.type === 'sword' && foe && foeDist > 56 && foeDist < 96 && u.specialCd <= 0 && ord === 'attack') {
        u.facing = Math.sign(foe.x - u.x) || 1;
        u.specialCd = 4.6;
        u.actionLock = 12 / 16;
        u.leapTargetX = foe.x - u.facing * 18;
        setAction(u, 'leap_attack');
        continue;
      }

      if ((foe && foeDist <= spec.range) || (ord === 'attack' && Math.abs(enemyBaseX - u.x) <= spec.range + 26)) {
        u.facing = foe && foeDist <= spec.range ? (Math.sign(foe.x - u.x) || 1) : (u.side === 0 ? 1 : -1);
        if (u.cd <= 0) {
          if (u.type === 'sword') {
            u.cd = 0.72; u.actionLock = 10 / 18; setAction(u, 'attack');
          } else if (u.type === 'archer') {
            u.cd = 1.35; u.actionLock = 10 / 16; setAction(u, 'attack');
          } else if (u.type === 'sparta') {
            u.cd = 0.85;
            const act = u.spearThrown ? (Math.random() < 0.5 ? 'slash_down' : 'slash_jab') : 'jab';
            u.actionLock = cfg.actions[act].frames / cfg.actions[act].fps;
            setAction(u, act);
          } else if (u.type === 'mage') {
            u.cd = 2.6;
            const act = u.specialCd <= 0 ? 'cast_aoe' : 'cast_single';
            if (act === 'cast_aoe') u.specialCd = 6.0;
            u.actionLock = cfg.actions[act].frames / cfg.actions[act].fps;
            setAction(u, act);
          } else if (u.type === 'giant') {
            u.cd = 1.65;
            const act = Math.random() < 0.65 ? 'smash' : 'stomp';
            u.actionLock = 10 / 14;
            setAction(u, act);
          }
        } else {
          setAction(u, 'idle');
        }
      } else {
        const gx = ord === 'defend'
          ? (foe && Math.abs(foe.x - defendX) < 175 ? foe.x : defendX)
          : (foe ? foe.x : enemyBaseX);
        const gy = foe && ord === 'attack' ? foe.y : u.y;
        const dx = gx - u.x, dy = (gy - u.y) * 0.45, d = Math.hypot(dx, dy);
        if (d > 6) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * dt);
          u.y = Math.max(GROUND_TOP + 16, Math.min(GROUND_BOT - 8, u.y + (dy / d) * Math.min(d, spec.speed * 0.55 * dt)));
          setAction(u, spec.moveAct);
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
      }
    }

    // All 6 classes play their real Hi-Bit DIE animation upon defeat!
    for (let i = state.units.length - 1; i >= 0; i--) {
      const u = state.units[i];
      if (u.hp <= 0) {
        state.corpses.push({ type: u.type, side: u.side, x: u.x, y: u.y, facing: u.facing, frame: 0, acc: 0, ttl: 2.2 });
        state.units.splice(i, 1);
      }
    }
    for (let i = state.corpses.length - 1; i >= 0; i--) {
      const c = state.corpses[i];
      const dm = UNIT_CLIPS[c.type].actions.die;
      c.acc += dt;
      while (c.acc >= 1 / dm.fps) { c.acc -= 1 / dm.fps; c.frame = Math.min(dm.frames - 1, c.frame + 1); }
      c.ttl -= dt;
      if (c.ttl <= 0) state.corpses.splice(i, 1);
    }

    // Arrows & thrown Spartan spears
    for (let i = state.projectiles.length - 1; i >= 0; i--) {
      const p = state.projectiles[i];
      p.x += p.dir * p.speed * dt;
      p.life -= dt;
      const hit = state.units.find(u => u.side !== p.side && u.hp > 0 && Math.abs(u.x - p.x) < 16 && Math.abs(u.y - 24 - p.y) < 30);
      if (hit) { damageUnit(hit, p.dmg, p.x); state.projectiles.splice(i, 1); }
      else if (p.life <= 0) state.projectiles.splice(i, 1);
    }

    // pixelfx Fireballs
    for (let i = state.fireballs.length - 1; i >= 0; i--) {
      const f = state.fireballs[i];
      f.x += f.vx * dt;
      f.acc += dt;
      while (f.acc >= 1 / 24) { f.acc -= 1 / 24; f.frame = (f.frame + 1) % 29; }
      const passed = f.vx > 0 ? f.x >= f.tx : f.x <= f.tx;
      const hit = state.units.find(u => u.side !== f.side && u.hp > 0 && Math.abs(u.x - f.x) < 18 && Math.abs(u.y - f.ty) < 38);
      if (passed || hit) {
        spawnExplosion(hit ? hit.x : f.tx, hit ? hit.y : f.ty, f.side, f.dmg);
        state.fireballs.splice(i, 1);
      }
    }

    // pixelfx Explosions
    for (let i = state.explosions.length - 1; i >= 0; i--) {
      const e = state.explosions[i];
      e.acc += dt;
      while (e.acc >= 1 / 34) { e.acc -= 1 / 34; e.frame++; }
      if (e.frame >= 112) state.explosions.splice(i, 1);
    }

    for (let i = state.popups.length - 1; i >= 0; i--) {
      state.popups[i].y -= 24 * dt;
      state.popups[i].life -= dt;
      if (state.popups[i].life <= 0) state.popups.splice(i, 1);
    }
    for (let i = state.sparks.length - 1; i >= 0; i--) {
      const sp = state.sparks[i];
      sp.life -= dt;
      if (sp.kind === 'dot') {
        sp.x += sp.vx * dt;
        sp.y += sp.vy * dt;
        sp.vy += 240 * dt;
      }
      if (sp.life <= 0) state.sparks.splice(i, 1);
    }
  }

  function drawUnitSprite(type, side, act, frame, x, y, facing, alpha = 1) {
    const cfg = UNIT_CLIPS[type];
    const bank = side === 1 && enemySheets[type][act] ? enemySheets[type] : sheets[type];
    const im = bank[act] || bank.idle;
    if (!im || (im instanceof HTMLImageElement && (!im.complete || !im.naturalWidth))) return false;
    const cell = cfg.cell;
    const sc = cfg.scale;
    const [ax0, ay0] = act === 'die' ? cfg.dieAnchor : cfg.anchor;
    const dw = Math.round(cell * sc), dh = Math.round(cell * sc);
    const ax = Math.round(ax0 * sc), ay = Math.round(ay0 * sc);
    ctx.save();
    if (alpha < 1) ctx.globalAlpha = alpha;
    ctx.translate(Math.round(x), Math.round(y));
    if (facing < 0) ctx.scale(-1, 1);
    ctx.drawImage(im, frame * cell, 0, cell, cell, -ax, -ay, dw, dh);
    ctx.restore();
    return true;
  }

  function drawHp(u, x, y) {
    if (u.hp >= u.maxHp) return;
    const w = u.type === 'giant' ? 42 : 24;
    ctx.fillStyle = '#090d12'; ctx.fillRect(Math.round(x - w / 2), y, w, 4);
    ctx.fillStyle = u.side === 0 ? '#43d957' : '#e8382c';
    ctx.fillRect(Math.round(x - w / 2 + 1), y + 1, Math.max(1, Math.round((w - 2) * (u.hp / u.maxHp))), 2);
  }

  function drawStatue(x, y, side, hp) {
    // Natural Frost ground shadow beneath carved stone boulder pedestal (no boxy slab!)
    ctx.fillStyle = 'rgba(12, 26, 38, 0.30)';
    ctx.fillRect(x - 42, y - 3, 84, 7);
    ctx.fillStyle = 'rgba(12, 26, 38, 0.16)';
    ctx.fillRect(x - 48, y - 1, 96, 4);
    if (props.statue.complete && props.statue.naturalWidth) {
      const sc = 0.84;
      const dw = Math.round(props.statue.naturalWidth * sc);
      const dh = Math.round(props.statue.naturalHeight * sc);
      const ax = Math.round(68 * sc);
      const ay = Math.round(148 * sc);
      ctx.save();
      ctx.translate(x, y);
      if (side === 1) ctx.scale(-1, 1);
      ctx.drawImage(props.statue, -ax, -ay, dw, dh);
      ctx.restore();
    }
    ctx.fillStyle = '#080d10'; ctx.fillRect(x - 32, y - 132, 64, 6);
    ctx.fillStyle = side === 0 ? '#81c8cb' : '#e99981';
    ctx.fillRect(x - 31, y - 131, Math.max(0, Math.round(62 * (hp / 1600))), 4);
  }

  function render() {
    const maxCam = WORLD_W - VIEW_W;
    targetCamX = Math.max(0, Math.min(maxCam, targetCamX));
    camX += (targetCamX - camX) * 0.16;

    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, VIEW_W, VIEW_H);

    const sx = shake > 0.2 ? Math.round((Math.random() - 0.5) * shake) : 0;
    const sy = shake > 0.2 ? Math.round((Math.random() - 0.5) * shake) : 0;

    ctx.save();
    ctx.translate(sx, sy);

    // 4-layer panoramic Hi-Bit Frost background
    if (mapLayers.sky.complete && mapLayers.sky.naturalWidth) {
      ctx.fillStyle = '#0b192c'; ctx.fillRect(0, 0, VIEW_W, VIEW_H);
      ctx.drawImage(mapLayers.sky, -Math.round(camX * 0.06) + 38, 0);
    }
    if (mapLayers.mtns.complete && mapLayers.mtns.naturalWidth) {
      const mOff = Math.round(camX * 0.30);
      ctx.drawImage(mapLayers.mtns, -mOff, 24);
      ctx.drawImage(mapLayers.mtns, 1280 - mOff, 24);
    }
    if (mapLayers.trees.complete && mapLayers.trees.naturalWidth) {
      const tOff = Math.round(camX * 0.55);
      ctx.drawImage(mapLayers.trees, -tOff, 100);
      ctx.drawImage(mapLayers.trees, 1600 - tOff, 100);
    }
    if (mapLayers.ground.complete && mapLayers.ground.naturalWidth) {
      ctx.drawImage(mapLayers.ground, -Math.round(camX), 0);
    }

    ctx.save();
    ctx.translate(-Math.round(camX), 0);

    // Y-sorted render queue: statues + gold_mine_2x + corpses + ALL 6 Hi-Bit units
    const queue = [{ y: 266, fn() { drawStatue(STATUE_L, 266, 0, state.hp[0]); drawStatue(STATUE_R, 266, 1, state.hp[1]); } }];
    MINES.forEach((m, idx) => {
      queue.push({
        y: m.y,
        fn() {
          const glint = Math.sin(state.time * 2.4 + idx * 1.7) > 0.72;
          const im = (glint && props.mineGlint.complete && props.mineGlint.naturalWidth) ? props.mineGlint : props.mineBase;
          if (im.complete && im.naturalWidth) {
            const sc = 0.38, dw = Math.round(192 * sc), dh = Math.round(128 * sc);
            ctx.drawImage(im, Math.round(m.x - dw / 2), Math.round(m.y - dh + 7), dw, dh);
          }
        },
      });
    });
    for (const c of state.corpses) {
      queue.push({ y: c.y, fn() { drawUnitSprite(c.type, c.side, 'die', c.frame, c.x, c.y, c.facing, Math.min(1, c.ttl)); } });
    }
    for (const u of state.units) {
      queue.push({
        y: u.y,
        fn() {
          const x = Math.round(u.x), y = Math.round(u.y);
          const sw = u.type === 'giant' ? 24 : 11;
          ctx.fillStyle = 'rgba(12, 26, 38, 0.28)';
          ctx.fillRect(x - sw, y - 1, sw * 2, 4);
          drawUnitSprite(u.type, u.side, u.action, u.frame, x, y, u.facing);
          drawHp(u, x, y - (u.type === 'giant' ? 112 : 60));
        },
      });
    }
    queue.sort((a, b) => a.y - b.y);
    for (const item of queue) item.fn();

    // Real pixel arrows & thrown Spartan spears
    for (const p of state.projectiles) {
      const im = p.kind === 'spear' ? props.spear : props.arrow;
      if (im && im.complete && im.naturalWidth) {
        ctx.save();
        ctx.translate(Math.round(p.x), Math.round(p.y));
        if (p.dir < 0) ctx.scale(-1, 1);
        const sc = p.kind === 'spear' ? 0.58 : 0.65;
        ctx.drawImage(im, -Math.round(im.width * sc / 2), -Math.round(im.height * sc / 2), Math.round(im.width * sc), Math.round(im.height * sc));
        ctx.restore();
      }
    }

    for (const sp of state.sparks) {
      const sx0 = Math.round(sp.x), sy0 = Math.round(sp.y);
      if (sp.kind === 'flash') {
        ctx.fillStyle = sp.color || '#fffce0';
        ctx.fillRect(sx0 - 5, sy0 - 1, 10, 2);
        ctx.fillRect(sx0 - 1, sy0 - 5, 2, 10);
        ctx.fillStyle = '#ffd54a';
        ctx.fillRect(sx0 - 2, sy0 - 2, 4, 4);
      } else {
        const sz = sp.size || 2;
        ctx.fillStyle = '#0b0f17';
        ctx.fillRect(sx0 - 1, sy0 - 1, sz + 2, sz + 2);
        ctx.fillStyle = sp.color || '#ffd54a';
        ctx.fillRect(sx0, sy0, sz, sz);
      }
    }

    if (vfx.fireball.complete && vfx.fireball.naturalWidth) {
      for (const f of state.fireballs) {
        const col = f.frame % 4, row = Math.floor(f.frame / 4);
        ctx.save();
        ctx.translate(Math.round(f.x), Math.round(f.y));
        if (f.vx < 0) ctx.scale(-1, 1);
        ctx.drawImage(vfx.fireball, col * 136, row * 56, 136, 56, -112, -28, 136, 56);
        ctx.restore();
      }
    }
    if (vfx.explosion.complete && vfx.explosion.naturalWidth) {
      for (const e of state.explosions) {
        const col = e.frame % 11, row = Math.floor(e.frame / 11);
        const sc = 0.72;
        ctx.drawImage(vfx.explosion, col * 300, row * 240, 300, 240, Math.round(e.x - 150 * sc), Math.round(e.y - 196 * sc), Math.round(300 * sc), Math.round(240 * sc));
      }
    }

    ctx.font = 'bold 11px monospace';
    ctx.textAlign = 'center';
    for (const p of state.popups) {
      ctx.fillStyle = '#090d12'; ctx.fillText(p.text, Math.round(p.x) + 1, Math.round(p.y) + 1);
      ctx.fillStyle = p.color; ctx.fillText(p.text, Math.round(p.x), Math.round(p.y));
    }

    ctx.restore();
    ctx.restore();

    if (mctx && minimapCanvas) {
      const mw = minimapCanvas.width, mh = minimapCanvas.height;
      mctx.imageSmoothingEnabled = false;
      mctx.fillStyle = '#0f1821'; mctx.fillRect(0, 0, mw, mh);
      mctx.fillStyle = '#203242'; mctx.fillRect(0, mh * 0.56, mw, mh * 0.44);
      mctx.fillStyle = 'rgba(232,186,102,0.35)'; mctx.fillRect(Math.round(mw / 2), 2, 1, mh - 4);
      mctx.fillStyle = '#f2c144';
      for (const m of MINES) mctx.fillRect(Math.round((m.x / WORLD_W) * mw) - 1, mh - 8, 3, 3);
      mctx.fillStyle = '#81c8cb'; mctx.fillRect(Math.round((STATUE_L / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      mctx.fillStyle = '#e99981'; mctx.fillRect(Math.round((STATUE_R / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      for (const u of state.units) {
        mctx.fillStyle = u.side === 0 ? '#72e3ea' : '#ff6859';
        const h = u.type === 'giant' ? 10 : 6;
        mctx.fillRect(Math.round((u.x / WORLD_W) * mw) - 1, Math.round(mh * 0.56 - h), u.type === 'giant' ? 3 : 2, h);
      }
      mctx.strokeStyle = '#e8ba66'; mctx.lineWidth = 2;
      mctx.strokeRect(Math.round((camX / WORLD_W) * mw) + 1, 1, Math.round((VIEW_W / WORLD_W) * mw) - 2, mh - 2);
    }
  }

  function notifyHud() {
    if (!onHudUpdate || !state) return;
    onHudUpdate({
      gold: Math.floor(state.gold),
      pop: state.units.filter(u => u.side === 0).length,
      hp: [...state.hp],
      order: state.order,
      paused: state.paused,
      time: state.time,
    });
  }

  canvas.addEventListener('pointerdown', e => {
    dragging = true; dragMoved = false; dragStartX = e.clientX; camStartX = targetCamX;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', e => {
    if (!dragging) return;
    const dx = e.clientX - dragStartX;
    if (Math.abs(dx) > 6) dragMoved = true;
    targetCamX = camStartX - dx * (VIEW_W / canvas.getBoundingClientRect().width);
  });
  canvas.addEventListener('pointerup', e => {
    if (dragging && !dragMoved) {
      const r = canvas.getBoundingClientRect();
      castFireballAt(camX + (e.clientX - r.left) * (VIEW_W / r.width), (e.clientY - r.top) * (VIEW_H / r.height));
    }
    dragging = false;
  });

  if (minimapCanvas) {
    let miniDrag = false;
    const jump = e => {
      const r = minimapCanvas.getBoundingClientRect();
      targetCamX = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * WORLD_W - VIEW_W * 0.5;
    };
    minimapCanvas.addEventListener('pointerdown', e => { miniDrag = true; jump(e); });
    window.addEventListener('pointermove', e => { if (miniDrag) jump(e); });
    window.addEventListener('pointerup', () => { miniDrag = false; });
  }

  const keys = new Set();
  window.addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    keys.add(k);
    if (k === '1') spawn('miner', 0);
    if (k === '2') spawn('sword', 0);
    if (k === '3') spawn('archer', 0);
    if (k === '4') spawn('sparta', 0);
    if (k === '5') spawn('mage', 0);
    if (k === '6') spawn('giant', 0);
    if (k === 'w') setOrder('retreat');
    if (k === 'q') setOrder('defend');
    if (k === 'e') setOrder('attack');
    if (k === 'f') castFireballAt(camX + VIEW_W * 0.65, 290);
    if (k === 'l') triggerSwordLeap();
    if (k === ' ') { e.preventDefault(); togglePause(); }
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));

  let last = performance.now(), hudAcc = 0;
  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.05); last = now;
    if (keys.has('arrowleft') || keys.has('a')) targetCamX -= 360 * dt;
    if (keys.has('arrowright') || keys.has('d')) targetCamX += 360 * dt;
    step(dt);
    render();
    hudAcc += dt;
    if (hudAcc >= 0.12) { hudAcc = 0; notifyHud(); }
    requestAnimationFrame(frame);
  }

  reset();
  requestAnimationFrame(frame);

  return {
    recruit: t => spawn(t, 0),
    setOrder,
    togglePause,
    reset,
    castFireball: () => castFireballAt(camX + VIEW_W * 0.65, 290),
    triggerLeap: triggerSwordLeap,
  };
};
