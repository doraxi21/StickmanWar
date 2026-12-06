// v3 Interactive Hi-Bit Frost Battlefield Engine (1920x360 = 3 full 640x360 screens wide)
// Features:
//  - Standard Frost Night multi-layer parallax map (sky/moon 0.08x, mountains 0.30x, pines 0.55x, ground 1.0x)
//  - Approved assets/ổn/gold_mine_2x (base + glint shimmer) & stone_stickman_statue_2x
//  - Full 6-action v3 Hi-Bit Swordwrath state machine (idle, run, attack, block, leap_attack, die)
//  - Real patch-gg/pixelfx Fireball (straight) + Explosion (burst)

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

  function loadImg(src) {
    const im = new Image();
    im.src = src;
    return im;
  }

  // Panoramic Frost layers
  const mapLayers = {
    sky: loadImg('./map_frost_wide/layer_sky_moon.png'),
    mtns: loadImg('./map_frost_wide/layer_mountains_1280.png'),
    trees: loadImg('./map_frost_wide/layer_trees_1600.png'),
    ground: loadImg('./map_frost_wide/layer_ground_1920.png'),
  };

  // Approved props from assets/ổn/
  const props = {
    mineBase: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_base.png'),
    mineGlint: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_glint.png'),
    statue: loadImg('../../../assets/%E1%BB%95n/stone_stickman_statue_2x/stone_stickman_statue_2x_base.png'),
  };

  // All 6 unified 128x128 v3 Hi-Bit Swordwrath sheets (anchor [58, 116])
  const SWORD_META = {
    idle:        { frames: 8,  fps: 10, loop: true },
    run:         { frames: 10, fps: 15, loop: true },
    attack:      { frames: 10, fps: 18, loop: false },
    block:       { frames: 6,  fps: 12, loop: false },
    leap_attack: { frames: 12, fps: 16, loop: false },
    die:         { frames: 8,  fps: 12, loop: false },
  };
  const swordSheets = {};
  for (const act of Object.keys(SWORD_META)) {
    swordSheets[act] = loadImg(`./sword/${act}/${act}_sheet_1x.png`);
  }

  // Real patch-gg/pixelfx Fireball & Explosion
  const vfx = {
    fireball: loadImg('../v2_hibit/pixelfx_fireball/sheet.png'),   // 29f, 4 cols, 136x56, pivot [112,28]
    explosion: loadImg('../v2_hibit/pixelfx_explosion/sheet.png'), // 131f, 11 cols, 300x240, pivot [150,196]
  };

  const SPECS = {
    miner:  { cost: 150,  hp: 75,  speed: 44, range: 16,  dmg: 0 },
    sword:  { cost: 125,  hp: 150, speed: 74, range: 28,  dmg: 22 },
    archer: { cost: 300,  hp: 85,  speed: 52, range: 185, dmg: 15 },
    sparta: { cost: 500,  hp: 260, speed: 50, range: 30,  dmg: 24 },
    mage:   { cost: 1200, hp: 95,  speed: 44, range: 230, dmg: 44 },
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
      gold: 640,
      enemyGold: 640,
      hp: [1600, 1600],
      order: 'attack',
      enemyOrder: 'attack',
      nextId: 1,
      units: [],
      corpses: [],
      fireballs: [],
      explosions: [],
      arrows: [],
      popups: [],
      sparks: [],
      aiTimer: 2.5,
    };

    // Player starting squad near Left Base
    spawn('miner', 0, 214, 256);
    spawn('miner', 0, 280, 312);
    spawn('miner', 0, 368, 252);
    spawn('sword', 0, 520, 268);
    spawn('sword', 0, 560, 304);
    spawn('sword', 0, 595, 286);
    spawn('archer', 0, 470, 284);

    // Enemy starting squad across midfield / right base
    spawn('miner', 1, 1706, 256);
    spawn('miner', 1, 1640, 312);
    spawn('sword', 1, 1180, 270);
    spawn('sword', 1, 1220, 304);
    spawn('sword', 1, 1270, 286);
    spawn('archer', 1, 1340, 280);
    spawn('sparta', 1, 1140, 290);

    camX = 120;
    targetCamX = 120;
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
    const x = cx !== undefined ? cx : (side === 0 ? STATUE_L + 42 : STATUE_R - 42);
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
      cd: 0.3 + Math.random() * 0.4,
      leapCd: 2.0 + Math.random() * 2.5,
      blockCd: 0,
      actionLock: 0,
      hitDealt: false,
      leapTargetX: x,
      mine: mineIdx,
    });
    notifyHud();
    return true;
  }

  function setAction(u, act) {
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
    state.popups.push({ x, y: y - 48, text, color, life: 0.72 });
  }

  function damageUnit(target, dmg, attackerX) {
    // Player Swordwrath can raise vertical parry BLOCK when off block cooldown!
    if (target.type === 'sword' && target.side === 0 && target.blockCd <= 0 && target.action !== 'leap_attack' && Math.random() < 0.42) {
      target.blockCd = 2.6;
      target.actionLock = 0.5;
      setAction(target, 'block');
      const reduced = Math.max(4, Math.round(dmg * 0.35));
      target.hp -= reduced;
      addPopup(target.x, target.y, `ĐỠ -${reduced}`, '#81e6f0');
      state.sparks.push({ x: target.x + target.facing * 12, y: target.y - 30, life: 0.22 });
      return;
    }
    target.hp -= dmg;
    addPopup(target.x, target.y, `-${dmg}`);
    if (attackerX !== undefined) {
      state.sparks.push({ x: (target.x + attackerX) * 0.5, y: target.y - 28, life: 0.18 });
    }
  }

  function castFireballAt(worldX, worldY) {
    const tx = Math.max(120, Math.min(WORLD_W - 100, worldX));
    const ty = Math.max(GROUND_TOP + 16, Math.min(GROUND_BOT - 8, worldY || 288));
    const sx = Math.max(40, tx - 320);
    state.fireballs.push({ side: 0, x: sx, y: ty - 26, tx, ty, vx: 300, frame: 0, acc: 0, dmg: 52 });
  }

  function triggerSwordLeap() {
    for (const u of state.units) {
      if (u.side === 0 && u.type === 'sword' && u.actionLock <= 0) {
        u.leapCd = 3.5;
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
        if (u.side !== side && Math.hypot(u.x - x, (u.y - y) * 1.4) <= 64) {
          damageUnit(u, dmg);
        }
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
      state.aiTimer = 3.2;
      const eCombat = state.units.filter(u => u.side === 1 && u.type !== 'miner').length;
      if (eCombat < 8) {
        const r = Math.random();
        spawn(r < 0.55 ? 'sword' : r < 0.8 ? 'archer' : 'sparta', 1);
      }
      state.enemyOrder = eCombat >= 3 ? 'attack' : 'defend';
    }

    for (const u of state.units) {
      if (u.hp <= 0) continue;
      const spec = SPECS[u.type];
      u.cd = Math.max(0, u.cd - dt);
      u.leapCd = Math.max(0, u.leapCd - dt);
      u.blockCd = Math.max(0, u.blockCd - dt);
      u.actionLock = Math.max(0, u.actionLock - dt);

      // Advance sprite frame
      const meta = SWORD_META[u.action] || SWORD_META.idle;
      u.animAcc += dt;
      while (u.animAcc >= 1 / meta.fps) {
        u.animAcc -= 1 / meta.fps;
        if (meta.loop) u.frame = (u.frame + 1) % meta.frames;
        else u.frame = Math.min(meta.frames - 1, u.frame + 1);
      }

      const ord = u.side === 0 ? state.order : state.enemyOrder;

      // Locked combat animations (attack / leap_attack / block)
      if (u.actionLock > 0) {
        if (u.action === 'leap_attack') {
          if (u.frame >= 2 && u.frame <= 7) {
            u.x += (u.leapTargetX - u.x) * Math.min(1, dt * 7.5);
          }
          if (u.frame >= 7 && !u.hitDealt) {
            u.hitDealt = true;
            shake = Math.max(shake, 2.5);
            for (const f of state.units) {
              if (f.side !== u.side && f.hp > 0 && Math.hypot(f.x - u.x, f.y - u.y) <= 44) {
                damageUnit(f, Math.round(spec.dmg * 1.45), u.x);
              }
            }
          }
        } else if (u.action === 'attack' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true;
          const foe = state.units
            .filter(v => v.side !== u.side && v.hp > 0)
            .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y))[0];
          const enemyBaseX = u.side === 0 ? STATUE_R : STATUE_L;
          if (foe && Math.hypot(foe.x - u.x, foe.y - u.y) <= spec.range + 14) {
            damageUnit(foe, spec.dmg, u.x);
          } else if (Math.abs(enemyBaseX - u.x) <= spec.range + 28) {
            state.hp[1 - u.side] = Math.max(0, state.hp[1 - u.side] - spec.dmg);
            addPopup(enemyBaseX, 270, `-${spec.dmg}`);
          }
        }
        continue;
      }

      if (u.type === 'miner') {
        const m = u.mine >= 0 ? MINES[u.mine] : MINES[u.side * 4];
        const gx = ord === 'retreat' ? (u.side === 0 ? 78 : WORLD_W - 78) : m.x + (u.side === 0 ? -18 : 18);
        const gy = ord === 'retreat' ? 278 : m.y;
        const dx = gx - u.x, dy = gy - u.y, d = Math.hypot(dx, dy);
        if (d > 5) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * dt);
          u.y += (dy / d) * Math.min(d, spec.speed * 0.7 * dt);
          setAction(u, 'run');
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
          if (ord !== 'retreat') {
            if (u.side === 0) state.gold += 11 * dt;
            else state.enemyGold += 11 * dt;
          }
        }
        continue;
      }

      if (ord === 'retreat') {
        const sx = u.side === 0 ? 86 + (u.id % 5) * 10 : WORLD_W - 86 - (u.id % 5) * 10;
        const dx = sx - u.x;
        if (Math.abs(dx) > 5) {
          u.facing = Math.sign(dx);
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.15 * dt);
          setAction(u, 'run');
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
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

      // Dynamic Swordwrath leap_attack initiation when closing gap!
      if (u.type === 'sword' && u.side === 0 && foe && foeDist > 54 && foeDist < 94 && u.leapCd <= 0 && ord === 'attack') {
        u.facing = Math.sign(foe.x - u.x) || 1;
        u.leapCd = 4.5;
        u.actionLock = 12 / 16;
        u.leapTargetX = foe.x - u.facing * 18;
        setAction(u, 'leap_attack');
        continue;
      }

      if (foe && foeDist <= spec.range) {
        u.facing = Math.sign(foe.x - u.x) || (u.side === 0 ? 1 : -1);
        if (u.cd <= 0) {
          if (u.type === 'sword') {
            u.cd = 0.72;
            u.actionLock = 10 / 18;
            setAction(u, 'attack');
          } else if (u.type === 'archer') {
            u.cd = 1.4;
            setAction(u, 'attack');
            state.arrows.push({ x: u.x + u.facing * 14, y: u.y - 28, side: u.side, dir: u.facing, life: 0.7, dmg: spec.dmg });
          } else if (u.type === 'mage') {
            u.cd = 2.6;
            setAction(u, 'attack');
            state.fireballs.push({ side: u.side, x: u.x + u.facing * 16, y: u.y - 28, tx: foe.x, ty: foe.y, vx: u.facing * 270, frame: 0, acc: 0, dmg: spec.dmg });
          } else {
            u.cd = 0.95;
            setAction(u, 'attack');
            damageUnit(foe, spec.dmg, u.x);
          }
        } else {
          setAction(u, 'idle');
        }
      } else if (ord === 'attack' && Math.abs(enemyBaseX - u.x) <= spec.range + 22) {
        u.facing = u.side === 0 ? 1 : -1;
        if (u.cd <= 0) {
          if (u.type === 'sword') {
            u.cd = 0.8;
            u.actionLock = 10 / 18;
            setAction(u, 'attack');
          } else {
            u.cd = 1.1;
            state.hp[1 - u.side] = Math.max(0, state.hp[1 - u.side] - spec.dmg);
            addPopup(enemyBaseX, 270, `-${spec.dmg}`);
          }
        } else setAction(u, 'idle');
      } else {
        const gx = ord === 'defend'
          ? (foe && Math.abs(foe.x - defendX) < 165 ? foe.x : defendX)
          : (foe ? foe.x : enemyBaseX);
        const gy = foe && ord === 'attack' ? foe.y : u.y;
        const dx = gx - u.x, dy = (gy - u.y) * 0.45, d = Math.hypot(dx, dy);
        if (d > 6) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * dt);
          u.y = Math.max(GROUND_TOP + 16, Math.min(GROUND_BOT - 8, u.y + (dy / d) * Math.min(d, spec.speed * 0.55 * dt)));
          setAction(u, 'run');
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
      }
    }

    // Move defeated units to corpses (Swordwrath plays full 8-frame Hi-Bit DIE animation!)
    for (let i = state.units.length - 1; i >= 0; i--) {
      const u = state.units[i];
      if (u.hp <= 0) {
        if (u.type === 'sword' && u.side === 0) {
          state.corpses.push({ x: u.x, y: u.y, facing: u.facing, frame: 0, acc: 0, ttl: 2.0 });
        }
        state.units.splice(i, 1);
      }
    }
    for (let i = state.corpses.length - 1; i >= 0; i--) {
      const c = state.corpses[i];
      c.acc += dt;
      while (c.acc >= 1 / 12) { c.acc -= 1 / 12; c.frame = Math.min(7, c.frame + 1); }
      c.ttl -= dt;
      if (c.ttl <= 0) state.corpses.splice(i, 1);
    }

    // Arrows
    for (let i = state.arrows.length - 1; i >= 0; i--) {
      const a = state.arrows[i];
      a.x += a.dir * 290 * dt;
      a.life -= dt;
      const hit = state.units.find(u => u.side !== a.side && u.hp > 0 && Math.abs(u.x - a.x) < 14 && Math.abs(u.y - 22 - a.y) < 24);
      if (hit) { damageUnit(hit, a.dmg, a.x); state.arrows.splice(i, 1); }
      else if (a.life <= 0) state.arrows.splice(i, 1);
    }

    // Real pixelfx Fireballs
    for (let i = state.fireballs.length - 1; i >= 0; i--) {
      const f = state.fireballs[i];
      f.x += f.vx * dt;
      f.acc += dt;
      while (f.acc >= 1 / 24) { f.acc -= 1 / 24; f.frame = (f.frame + 1) % 29; }
      const passed = f.vx > 0 ? f.x >= f.tx : f.x <= f.tx;
      const hit = state.units.find(u => u.side !== f.side && u.hp > 0 && Math.abs(u.x - f.x) < 18 && Math.abs(u.y - f.ty) < 36);
      if (passed || hit) {
        spawnExplosion(hit ? hit.x : f.tx, hit ? hit.y : f.ty, f.side, f.dmg);
        state.fireballs.splice(i, 1);
      }
    }

    // Real pixelfx Explosions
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
      state.sparks[i].life -= dt;
      if (state.sparks[i].life <= 0) state.sparks.splice(i, 1);
    }
  }

  function drawSwordSprite(act, frame, x, y, facing, alpha = 1) {
    const im = swordSheets[act];
    if (!im || !im.complete || !im.naturalWidth) return false;
    const sc = 0.68; // ~52px body height on 640x360 Hi-Bit snowfield
    const dw = Math.round(128 * sc);
    const dh = Math.round(128 * sc);
    const ax = Math.round(58 * sc);
    const ay = Math.round(116 * sc);
    ctx.save();
    if (alpha < 1) ctx.globalAlpha = alpha;
    ctx.translate(Math.round(x), Math.round(y));
    if (facing < 0) ctx.scale(-1, 1);
    ctx.drawImage(im, frame * 128, 0, 128, 128, -ax, -ay, dw, dh);
    ctx.restore();
    return true;
  }

  function drawUnit(u) {
    const x = Math.round(u.x), y = Math.round(u.y);
    ctx.fillStyle = 'rgba(12, 26, 38, 0.28)';
    ctx.fillRect(x - 11, y - 1, 22, 4);
    ctx.fillRect(x - 8, y - 2, 16, 6);

    if (u.type === 'sword' && u.side === 0) {
      if (drawSwordSprite(u.action, u.frame, x, y, u.facing)) {
        drawHp(u, x, y - 58);
        return;
      }
    }

    // Matching crisp pixel-snapped silhouettes for other classes & crimson enemy team
    const ink = u.side === 0 ? '#0d1118' : '#5e0e14';
    const rim = u.side === 0 ? '#6e86a3' : '#c94c42';
    const walk = u.action === 'run' ? Math.round(Math.sin(state.time * 14 + u.id) * 6) : 0;

    ctx.save();
    ctx.translate(x, y);
    if (u.facing < 0) ctx.scale(-1, 1);
    ctx.fillStyle = ink;
    ctx.fillRect(-3 + walk, -13, 3, 13);
    ctx.fillRect(1 - walk, -13, 3, 13);
    ctx.fillRect(-3, -29, 6, 17);
    ctx.fillStyle = rim; ctx.fillRect(-3, -29, 2, 14);
    ctx.fillStyle = ink;
    ctx.fillRect(-4, -39, 9, 9);
    ctx.fillRect(-3, -40, 7, 11);

    if (u.type === 'miner') {
      ctx.fillStyle = '#241c15'; ctx.fillRect(-13, -19, 9, 11);
      ctx.fillStyle = '#f2c144'; ctx.fillRect(-11, -17, 4, 4);
      const sw = Math.round(Math.sin(state.time * 8 + u.id) * 4);
      ctx.fillStyle = '#7c562e'; ctx.fillRect(4, -32 - sw, 2, 15);
      ctx.fillStyle = '#d3dce6'; ctx.fillRect(2, -34 - sw, 8, 3);
    } else if (u.type === 'archer') {
      ctx.fillStyle = '#9e6b35'; ctx.fillRect(6, -36, 2, 19); ctx.fillRect(8, -34, 2, 15);
      ctx.fillStyle = '#f2e8cf'; ctx.fillRect(4, -27, 11, 1);
    } else if (u.type === 'sparta') {
      ctx.fillStyle = u.side === 0 ? '#c92a2a' : '#f2c144'; ctx.fillRect(-4, -44, 9, 4);
      ctx.fillStyle = '#d8a63f'; ctx.fillRect(4, -33, 6, 17);
      ctx.fillStyle = '#242c3a'; ctx.fillRect(5, -31, 4, 13);
      ctx.fillStyle = '#dfe7f0'; ctx.fillRect(-6, -25, 25, 2);
    } else if (u.type === 'mage') {
      ctx.fillStyle = '#c8501c'; ctx.fillRect(-6, -42, 13, 3); ctx.fillRect(-3, -47, 7, 5);
      ctx.fillStyle = '#5c3c24'; ctx.fillRect(6, -36, 2, 36);
      ctx.fillStyle = '#ffae30'; ctx.fillRect(5, -40, 5, 5);
    } else {
      ctx.fillStyle = '#d5dfe8'; ctx.fillRect(4, -26, 16, 3);
      ctx.fillStyle = '#e0a42c'; ctx.fillRect(4, -29, 3, 9);
    }
    ctx.restore();
    drawHp(u, x, y - 48);
  }

  function drawHp(u, x, y) {
    if (u.hp >= u.maxHp) return;
    ctx.fillStyle = '#090d12'; ctx.fillRect(x - 11, y, 22, 4);
    ctx.fillStyle = u.side === 0 ? '#43d957' : '#e8382c';
    ctx.fillRect(x - 10, y + 1, Math.max(1, Math.round(20 * (u.hp / u.maxHp))), 2);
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

    // 1. Multi-layer panoramic Hi-Bit Frost background (1920px world!)
    if (mapLayers.sky.complete && mapLayers.sky.naturalWidth) {
      const skyOff = Math.round(camX * 0.06);
      ctx.fillStyle = '#0b192c'; ctx.fillRect(0, 0, VIEW_W, VIEW_H);
      ctx.drawImage(mapLayers.sky, -skyOff + 38, 0);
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

    // 2. World-space props & entities
    ctx.save();
    ctx.translate(-Math.round(camX), 0);

    // Build Y-sorted draw queue combining statues, approved gold_mine_2x, corpses, and live units!
    const drawList = [];

    // Statues (approved stone_stickman_statue_2x!)
    drawList.push({
      y: 266,
      fn() {
        drawStatue(STATUE_L, 266, 0, state.hp[0]);
        drawStatue(STATUE_R, 266, 1, state.hp[1]);
      },
    });

    // Approved gold_mine_2x mines with periodic pixel glint!
    MINES.forEach((m, idx) => {
      drawList.push({
        y: m.y,
        fn() {
          const glintOn = Math.sin(state.time * 2.4 + idx * 1.7) > 0.72;
          const im = (glintOn && props.mineGlint.complete && props.mineGlint.naturalWidth) ? props.mineGlint : props.mineBase;
          if (im.complete && im.naturalWidth) {
            const sc = 0.38; // 192x128 -> ~73x49 px crisp Hi-Bit scale on 640x360
            const dw = Math.round(192 * sc), dh = Math.round(128 * sc);
            ctx.drawImage(im, Math.round(m.x - dw / 2), Math.round(m.y - dh + 7), dw, dh);
          }
        },
      });
    });

    for (const c of state.corpses) {
      drawList.push({
        y: c.y,
        fn() { drawSwordSprite('die', c.frame, c.x, c.y, c.facing, Math.min(1, c.ttl)); },
      });
    }
    for (const u of state.units) {
      drawList.push({ y: u.y, fn() { drawUnit(u); } });
    }

    drawList.sort((a, b) => a.y - b.y);
    for (const item of drawList) item.fn();

    // Arrows
    for (const a of state.arrows) {
      ctx.fillStyle = '#12171e'; ctx.fillRect(Math.round(a.x) - 6, Math.round(a.y), 12, 2);
      ctx.fillStyle = '#f5e8c2'; ctx.fillRect(Math.round(a.x) + (a.dir > 0 ? 4 : -6), Math.round(a.y), 3, 2);
    }

    // Melee/Block steel clash sparks
    for (const sp of state.sparks) {
      ctx.fillStyle = '#fff9c4';
      ctx.fillRect(Math.round(sp.x) - 4, Math.round(sp.y) - 1, 8, 2);
      ctx.fillRect(Math.round(sp.x) - 1, Math.round(sp.y) - 4, 2, 8);
    }

    // Real patch-gg/pixelfx Fireballs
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

    // Real patch-gg/pixelfx Explosions
    if (vfx.explosion.complete && vfx.explosion.naturalWidth) {
      for (const e of state.explosions) {
        const col = e.frame % 11, row = Math.floor(e.frame / 11);
        const sc = 0.72;
        ctx.drawImage(
          vfx.explosion,
          col * 300, row * 240, 300, 240,
          Math.round(e.x - 150 * sc), Math.round(e.y - 196 * sc),
          Math.round(300 * sc), Math.round(240 * sc)
        );
      }
    }

    // Damage / Block popups
    ctx.font = 'bold 11px monospace';
    ctx.textAlign = 'center';
    for (const p of state.popups) {
      ctx.fillStyle = '#090d12'; ctx.fillText(p.text, Math.round(p.x) + 1, Math.round(p.y) + 1);
      ctx.fillStyle = p.color; ctx.fillText(p.text, Math.round(p.x), Math.round(p.y));
    }

    ctx.restore();
    ctx.restore();

    // Wide 3-screen pixel RADAR minimap
    if (mctx && minimapCanvas) {
      const mw = minimapCanvas.width, mh = minimapCanvas.height;
      mctx.imageSmoothingEnabled = false;
      mctx.fillStyle = '#0f1821'; mctx.fillRect(0, 0, mw, mh);
      mctx.fillStyle = '#203242'; mctx.fillRect(0, mh * 0.56, mw, mh * 0.44);
      // Center line
      mctx.fillStyle = 'rgba(232,186,102,0.35)';
      mctx.fillRect(Math.round(mw / 2), 2, 1, mh - 4);
      // Mines
      mctx.fillStyle = '#f2c144';
      for (const m of MINES) mctx.fillRect(Math.round((m.x / WORLD_W) * mw) - 1, mh - 8, 3, 3);
      // Statues
      mctx.fillStyle = '#81c8cb'; mctx.fillRect(Math.round((STATUE_L / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      mctx.fillStyle = '#e99981'; mctx.fillRect(Math.round((STATUE_R / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      // Units
      for (const u of state.units) {
        mctx.fillStyle = u.side === 0 ? '#72e3ea' : '#ff6859';
        mctx.fillRect(Math.round((u.x / WORLD_W) * mw) - 1, Math.round(mh * 0.44), 2, 6);
      }
      // Viewport box (1/3 of full 1920px map!)
      mctx.strokeStyle = '#e8ba66';
      mctx.lineWidth = 2;
      mctx.strokeRect(Math.round((camX / WORLD_W) * mw) + 1, 1, Math.round((VIEW_W / WORLD_W) * mw) - 2, mh - 2);
    }
  }

  function drawStatue(x, y, side, hp) {
    // Ground pedestal + team banner stripe
    ctx.fillStyle = '#1b2631';
    ctx.fillRect(x - 32, y - 10, 64, 14);
    ctx.fillStyle = side === 0 ? '#81c8cb' : '#e99981';
    ctx.fillRect(x - 30, y - 8, 60, 3);

    if (props.statue.complete && props.statue.naturalWidth) {
      const sc = 0.62;
      const dw = Math.round(props.statue.naturalWidth * sc);
      const dh = Math.round(props.statue.naturalHeight * sc);
      ctx.save();
      ctx.translate(x, y - 8);
      if (side === 1) ctx.scale(-1, 1);
      ctx.drawImage(props.statue, -Math.round(dw / 2), -dh + 10, dw, dh);
      ctx.restore();
    }
    // Statue HP bar above head
    ctx.fillStyle = '#080d10'; ctx.fillRect(x - 30, y - 126, 60, 6);
    ctx.fillStyle = side === 0 ? '#81c8cb' : '#e99981';
    ctx.fillRect(x - 29, y - 125, Math.max(0, Math.round(58 * (hp / 1600))), 4);
  }

  function notifyHud() {
    if (!onHudUpdate || !state) return;
    const own = state.units.filter(u => u.side === 0);
    onHudUpdate({
      gold: Math.floor(state.gold),
      pop: own.length,
      hp: [...state.hp],
      order: state.order,
      paused: state.paused,
      time: state.time,
    });
  }

  // Pan & click-to-cast Fireball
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
      const ratio = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
      targetCamX = ratio * WORLD_W - VIEW_W * 0.5;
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
