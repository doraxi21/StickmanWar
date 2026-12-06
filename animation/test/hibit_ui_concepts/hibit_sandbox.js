// Hi-Bit 640x360 Pixel High Graphics Interactive Stickman Battlefield Engine
// Uses nearest-neighbor pixel rendering, real 640x360 Hi-Bit map plates,
// real Hi-Bit Swordwrath run spritesheet, and real patch-gg/pixelfx Fireball & Explosion.

window.createHibitSandbox = function createHibitSandbox({
  canvas,
  minimapCanvas,
  plateSrc,
  minePositions,
  groundTopY = 216,
  groundBottomY = 342,
  onHudUpdate,
}) {
  const ctx = canvas.getContext('2d');
  const mctx = minimapCanvas ? minimapCanvas.getContext('2d') : null;

  // Virtual wide battlefield in native Hi-Bit art pixels (640x360 viewport pans across 960px width)
  const VIEW_W = 640;
  const VIEW_H = 360;
  const WORLD_W = 960;

  function loadImg(src) {
    const im = new Image();
    im.src = src;
    return im;
  }

  const assets = {
    plate: loadImg(plateSrc),
    swordRun: loadImg('../hibit_sword_run/run_sheet_1x.png'), // 12 frames x 93x90, anchor [44, 81]
    fireball: loadImg('../pixelfx_fireball/sheet.png'),       // 29 frames, 4 cols, 136x56, pivot [112, 28]
    explosion: loadImg('../pixelfx_explosion/sheet.png'),     // 131 frames, 11 cols, 300x240, pivot [150, 196]
  };

  const SPECS = {
    miner:  { name: 'Thợ mỏ',    cost: 150, hp: 70,  speed: 36, range: 14, dmg: 0 },
    sword:  { name: 'Kiếm sĩ',   cost: 125, hp: 135, speed: 56, range: 22, dmg: 18 },
    archer: { name: 'Cung thủ',  cost: 300, hp: 80,  speed: 44, range: 155, dmg: 14 },
    sparta: { name: 'Giáo khiên', cost: 500, hp: 240, speed: 42, range: 26, dmg: 22 },
    mage:   { name: 'Pháp sư',   cost: 1200, hp: 95, speed: 36, range: 185, dmg: 38 },
  };

  const MINES = minePositions || [
    { x: 112, y: 298, side: 0 },
    { x: 188, y: 258, side: 0 },
    { x: 256, y: 318, side: 0 },
    { x: WORLD_W - 112, y: 298, side: 1 },
    { x: WORLD_W - 188, y: 258, side: 1 },
    { x: WORLD_W - 256, y: 318, side: 1 },
  ];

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
      fireballs: [],
      explosions: [],
      arrows: [],
      popups: [],
      aiTimer: 2.2,
    };

    // Initial Stick War-style 2.5D depth squads
    spawn('miner', 0, 134, 294);
    spawn('miner', 0, 204, 256);
    spawn('sword', 0, 240, 286);
    spawn('sword', 0, 278, 314);
    spawn('archer', 0, 198, 280);
    spawn('sparta', 0, 305, 296);

    spawn('miner', 1, WORLD_W - 134, 294);
    spawn('sword', 1, WORLD_W - 270, 282);
    spawn('sword', 1, WORLD_W - 310, 312);
    spawn('archer', 1, WORLD_W - 220, 272);
    spawn('sparta', 1, WORLD_W - 340, 296);

    camX = 0;
    targetCamX = 40;
    notifyHud();
  }

  function spawn(type, side, customX, customY) {
    const spec = SPECS[type];
    if (!spec) return false;
    if (customX === undefined) {
      if (side === 0) {
        if (state.gold < spec.cost || state.units.filter(u => u.side === 0).length >= 40) return false;
        state.gold -= spec.cost;
      } else {
        if (state.enemyGold < spec.cost || state.units.filter(u => u.side === 1).length >= 40) return false;
        state.enemyGold -= spec.cost;
      }
    }
    const id = state.nextId++;
    const x = customX !== undefined ? customX : (side === 0 ? 115 : WORLD_W - 115);
    const y = customY !== undefined ? customY : (groundTopY + 26 + ((id * 37) % Math.max(24, groundBottomY - groundTopY - 38)));
    const mineIdx = type === 'miner'
      ? MINES.findIndex((m, idx) => m.side === side && !state.units.some(u => u.mine === idx))
      : -1;
    state.units.push({
      id, side, type, x, y,
      hp: spec.hp, maxHp: spec.hp,
      facing: side === 0 ? 1 : -1,
      anim: Math.random() * 12,
      cd: 0.35 + Math.random() * 0.5,
      atk: 0,
      mine: mineIdx,
      moving: false,
    });
    notifyHud();
    return true;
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

  function addDamagePopup(x, y, dmg) {
    state.popups.push({ x, y: y - 42, text: `-${dmg}`, life: 0.7 });
  }

  function castFireballAt(worldX, worldY) {
    const tx = Math.max(90, Math.min(WORLD_W - 70, worldX));
    const ty = Math.max(groundTopY + 18, Math.min(groundBottomY - 6, worldY || 288));
    const sx = Math.max(30, tx - 260);
    state.fireballs.push({
      side: 0,
      x: sx,
      y: ty - 26,
      tx,
      ty,
      vx: 270,
      frame: 0,
      acc: 0,
      dmg: 48,
    });
  }

  function spawnExplosion(x, y, side, dmg) {
    state.explosions.push({ x, y, frame: 0, acc: 0 });
    shake = Math.min(6, shake + 4);
    if (dmg > 0) {
      for (const u of state.units) {
        if (u.side !== side && Math.hypot(u.x - x, (u.y - y) * 1.4) <= 58) {
          u.hp -= dmg;
          addDamagePopup(u.x, u.y, dmg);
        }
      }
      if (side === 0 && Math.abs((WORLD_W - 85) - x) <= 68) state.hp[1] = Math.max(0, state.hp[1] - dmg);
      if (side === 1 && Math.abs(85 - x) <= 68) state.hp[0] = Math.max(0, state.hp[0] - dmg);
    }
  }

  function step(dt) {
    if (state.paused) return;
    state.time += dt;
    shake = Math.max(0, shake - dt * 18);

    state.aiTimer -= dt;
    if (state.aiTimer <= 0) {
      state.aiTimer = 3.0;
      const eCombat = state.units.filter(u => u.side === 1 && u.type !== 'miner').length;
      if (eCombat < 7) {
        const r = Math.random();
        spawn(r < 0.55 ? 'sword' : r < 0.8 ? 'archer' : 'sparta', 1);
      }
      state.enemyOrder = eCombat >= 3 ? 'attack' : 'defend';
    }

    for (const u of state.units) {
      if (u.hp <= 0) continue;
      const spec = SPECS[u.type];
      u.cd = Math.max(0, u.cd - dt);
      u.atk = Math.max(0, u.atk - dt);
      const ord = u.side === 0 ? state.order : state.enemyOrder;
      u.moving = false;

      if (u.type === 'miner') {
        const m = u.mine >= 0 ? MINES[u.mine] : { x: u.side === 0 ? 150 : WORLD_W - 150, y: 290 };
        const gx = ord === 'retreat' ? (u.side === 0 ? 64 : WORLD_W - 64) : m.x + (u.side === 0 ? -12 : 12);
        const gy = ord === 'retreat' ? 276 : m.y;
        const dx = gx - u.x, dy = gy - u.y;
        const d = Math.hypot(dx, dy);
        if (d > 4) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * dt);
          u.y += (dy / d) * Math.min(d, spec.speed * 0.7 * dt);
          u.moving = true;
          u.anim += dt * 10;
        } else if (ord !== 'retreat') {
          u.facing = u.side === 0 ? 1 : -1;
          u.anim += dt * 7;
          if (u.side === 0) state.gold += 11 * dt;
          else state.enemyGold += 11 * dt;
        }
        continue;
      }

      if (ord === 'retreat') {
        const sx = u.side === 0 ? 74 + (u.id % 4) * 9 : WORLD_W - 74 - (u.id % 4) * 9;
        const dx = sx - u.x;
        if (Math.abs(dx) > 4) {
          u.facing = Math.sign(dx);
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.15 * dt);
          u.moving = true;
          u.anim += dt * 16;
        }
        continue;
      }

      const foes = state.units
        .filter(v => v.side !== u.side && v.hp > 0)
        .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y));
      const foe = foes[0];
      const enemyBaseX = u.side === 0 ? WORLD_W - 85 : 85;
      const defendX = u.side === 0 ? 310 + (u.id % 5) * 14 : WORLD_W - 310 - (u.id % 5) * 14;
      const foeDist = foe ? Math.hypot(foe.x - u.x, (foe.y - u.y) * 1.2) : Infinity;

      if (foe && foeDist <= spec.range) {
        u.facing = Math.sign(foe.x - u.x) || (u.side === 0 ? 1 : -1);
        if (u.cd <= 0) {
          u.cd = u.type === 'sword' ? 0.65 : u.type === 'sparta' ? 0.95 : u.type === 'archer' ? 1.35 : 2.5;
          u.atk = 0.28;
          if (u.type === 'archer') {
            state.arrows.push({ x: u.x + u.facing * 12, y: u.y - 26, tx: foe.x, ty: foe.y - 20, side: u.side, dir: u.facing, life: 0.55, dmg: spec.dmg });
          } else if (u.type === 'mage') {
            state.fireballs.push({
              side: u.side,
              x: u.x + u.facing * 14,
              y: u.y - 26,
              tx: foe.x,
              ty: foe.y,
              vx: u.facing * 240,
              frame: 0,
              acc: 0,
              dmg: spec.dmg,
            });
          } else {
            foe.hp -= spec.dmg;
            addDamagePopup(foe.x, foe.y, spec.dmg);
          }
        }
      } else if (ord === 'attack' && Math.abs(enemyBaseX - u.x) <= spec.range + 16) {
        u.facing = u.side === 0 ? 1 : -1;
        if (u.cd <= 0) {
          u.cd = 0.9;
          u.atk = 0.28;
          state.hp[1 - u.side] = Math.max(0, state.hp[1 - u.side] - spec.dmg);
          addDamagePopup(enemyBaseX, 265, spec.dmg);
        }
      } else {
        const gx = ord === 'defend'
          ? (foe && Math.abs(foe.x - defendX) < 130 ? foe.x : defendX)
          : (foe ? foe.x : enemyBaseX);
        const gy = foe && ord === 'attack' ? foe.y : u.y;
        const dx = gx - u.x, dy = (gy - u.y) * 0.45;
        const d = Math.hypot(dx, dy);
        if (d > 4) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * dt);
          u.y = Math.max(groundTopY + 18, Math.min(groundBottomY - 6, u.y + (dy / d) * Math.min(d, spec.speed * 0.55 * dt)));
          u.moving = true;
          u.anim += dt * 16;
        }
      }
    }

    // Arrows
    for (let i = state.arrows.length - 1; i >= 0; i--) {
      const a = state.arrows[i];
      a.x += a.dir * 260 * dt;
      a.life -= dt;
      const hit = state.units.find(u => u.side !== a.side && u.hp > 0 && Math.abs(u.x - a.x) < 12 && Math.abs(u.y - 20 - a.y) < 22);
      if (hit) {
        hit.hp -= a.dmg;
        addDamagePopup(hit.x, hit.y, a.dmg);
        state.arrows.splice(i, 1);
      } else if (a.life <= 0) state.arrows.splice(i, 1);
    }

    // Real pixelfx Fireballs (29 frames, 4 cols, 136x56)
    for (let i = state.fireballs.length - 1; i >= 0; i--) {
      const f = state.fireballs[i];
      f.x += f.vx * dt;
      f.acc += dt;
      while (f.acc >= 1 / 24) { f.acc -= 1 / 24; f.frame = (f.frame + 1) % 29; }
      const passed = f.vx > 0 ? f.x >= f.tx : f.x <= f.tx;
      const hit = state.units.find(u => u.side !== f.side && u.hp > 0 && Math.abs(u.x - f.x) < 18 && Math.abs(u.y - f.ty) < 34);
      if (passed || hit) {
        spawnExplosion(hit ? hit.x : f.tx, hit ? hit.y : f.ty, f.side, f.dmg);
        state.fireballs.splice(i, 1);
      }
    }

    // Real pixelfx Explosions (131 frames, 11 cols, 300x240) — play snappy at 36fps for combat punch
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

    state.units = state.units.filter(u => u.hp > 0);
  }

  function drawPixelUnit(u) {
    const x = Math.round(u.x);
    const y = Math.round(u.y);

    // Crisp pixel oval ground shadow
    ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';
    ctx.fillRect(x - 11, y - 1, 22, 4);
    ctx.fillRect(x - 8, y - 2, 16, 6);

    // Player Swordwrath uses our real Hi-Bit 12-frame Pixel Sprite Sheet!
    if (u.type === 'sword' && u.side === 0 && assets.swordRun.complete && assets.swordRun.naturalWidth > 0) {
      const fr = u.moving ? (Math.floor(u.anim) % 12) : 0;
      const scale = 0.62; // ~56px tall crisp game unit on 640x360 Hi-Bit plate
      const dw = Math.round(93 * scale);
      const dh = Math.round(90 * scale);
      const ax = Math.round(44 * scale);
      const ay = Math.round(81 * scale);
      ctx.save();
      ctx.translate(x, y);
      if (u.facing < 0) ctx.scale(-1, 1);
      ctx.drawImage(assets.swordRun, fr * 93, 0, 93, 90, -ax, -ay, dw, dh);
      ctx.restore();
      drawPixelHp(u, x, y - dh + 4);
      return;
    }

    // Crisp pixel-snapped Stickman silhouettes for Miner, Archer, Sparta, Mage & Crimson Enemy
    const ink = u.side === 0 ? '#0d1017' : '#580d12';
    const rim = u.side === 0 ? '#6e839e' : '#c4463d';
    const walk = u.moving ? Math.round(Math.sin(u.anim) * 6) : 0;
    const atk = u.atk > 0 ? 1 : 0;

    ctx.save();
    ctx.translate(x, y);
    if (u.facing < 0) ctx.scale(-1, 1);

    // Legs (crisp 3px pixel strokes)
    ctx.fillStyle = ink;
    ctx.fillRect(-3 + walk, -12, 3, 12);
    ctx.fillRect(1 - walk, -12, 3, 12);
    // Torso
    ctx.fillRect(-3, -27, 6, 16);
    ctx.fillStyle = rim;
    ctx.fillRect(-3, -27, 2, 14);
    // Head (pixel-rounded 10x10)
    ctx.fillStyle = ink;
    ctx.fillRect(-4, -37, 9, 9);
    ctx.fillRect(-3, -38, 7, 11);

    // Class gear
    if (u.type === 'miner') {
      // Gold sack on back + pickaxe
      ctx.fillStyle = '#231c16';
      ctx.fillRect(-13, -18, 9, 11);
      ctx.fillStyle = '#e8ba44';
      ctx.fillRect(-11, -16, 4, 4);
      ctx.fillStyle = '#7a542d';
      ctx.fillRect(3, -30 - Math.round(Math.sin(u.anim) * 4), 2, 14);
      ctx.fillStyle = '#cfd8e3';
      ctx.fillRect(1, -32 - Math.round(Math.sin(u.anim) * 4), 8, 3);
    } else if (u.type === 'archer') {
      ctx.fillStyle = '#9e6b35';
      ctx.fillRect(6, -34, 2, 18);
      ctx.fillRect(8, -32, 2, 14);
      ctx.fillStyle = '#f2e8cf';
      ctx.fillRect(4, -25, 11, 1);
    } else if (u.type === 'sparta') {
      // Red/gold crest helmet + big pixel shield + spear
      ctx.fillStyle = u.side === 0 ? '#c92a2a' : '#f2c144';
      ctx.fillRect(-4, -42, 9, 4);
      ctx.fillStyle = '#d6a43e';
      ctx.fillRect(4, -31, 6, 16);
      ctx.fillStyle = '#232b38';
      ctx.fillRect(5, -29, 4, 12);
      ctx.fillStyle = '#dfe7f0';
      ctx.fillRect(-6, -24, 24 + atk * 5, 2);
    } else if (u.type === 'mage') {
      // Wizard hat + glowing fire staff
      ctx.fillStyle = '#c8501c';
      ctx.fillRect(-6, -40, 13, 3);
      ctx.fillRect(-3, -45, 7, 5);
      ctx.fillRect(-1, -48, 4, 3);
      ctx.fillStyle = '#5c3c24';
      ctx.fillRect(6, -34, 2, 34);
      ctx.fillStyle = '#ffae30';
      ctx.fillRect(5, -38, 5, 5);
      ctx.fillStyle = '#fff9c4';
      ctx.fillRect(6, -37, 3, 3);
    } else {
      // Enemy sword
      ctx.fillStyle = '#d5dfe8';
      ctx.fillRect(4, -24 - atk * 6, 16, 3);
      ctx.fillStyle = '#e0a42c';
      ctx.fillRect(4, -27 - atk * 6, 3, 9);
    }
    ctx.restore();
    drawPixelHp(u, x, y - 46);
  }

  function drawPixelHp(u, x, y) {
    if (u.hp >= u.maxHp) return;
    const w = 22;
    ctx.fillStyle = '#0a0d12';
    ctx.fillRect(x - 11, y, w, 4);
    ctx.fillStyle = u.side === 0 ? '#43d957' : '#e8382c';
    ctx.fillRect(x - 10, y + 1, Math.max(1, Math.round((w - 2) * (u.hp / u.maxHp))), 2);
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

    // 1. Draw real 640x360 Hi-Bit Map Plate stretched slightly across pan range cleanly
    if (assets.plate.complete && assets.plate.naturalWidth > 0) {
      const panRatio = maxCam > 0 ? camX / maxCam : 0;
      const platePan = Math.round(panRatio * 96);
      // Draw crisp Hi-Bit plate slightly wider (736px) so panning glides smoothly over the real art!
      ctx.drawImage(assets.plate, 0, 0, 640, 360, -platePan, 0, 736, 360);
    } else {
      ctx.fillStyle = '#182433';
      ctx.fillRect(0, 0, VIEW_W, VIEW_H);
    }

    // 2. World-space entities (pixel-snapped camera)
    ctx.save();
    ctx.translate(-Math.round(camX), 0);

    // Enemy stone statue on far right (mirrored pixel monolith)
    const rx = WORLD_W - 76;
    ctx.fillStyle = '#4e555e'; ctx.fillRect(rx - 22, 232, 44, 34);
    ctx.fillStyle = '#737d87'; ctx.fillRect(rx - 14, 170, 28, 62);
    ctx.fillStyle = '#9aa5b0'; ctx.fillRect(rx - 10, 152, 20, 18);
    ctx.fillStyle = '#d43a2e'; ctx.fillRect(rx - 20, 232, 40, 4);

    // Units sorted by 2.5D Y depth!
    const sorted = [...state.units].sort((a, b) => a.y - b.y);
    for (const u of sorted) drawPixelUnit(u);

    // Arrows
    for (const a of state.arrows) {
      ctx.fillStyle = '#141820';
      ctx.fillRect(Math.round(a.x) - 6, Math.round(a.y), 12, 2);
      ctx.fillStyle = '#f5e8c2';
      ctx.fillRect(Math.round(a.x) + (a.dir > 0 ? 4 : -6), Math.round(a.y), 3, 2);
    }

    // Real patch-gg/pixelfx Fireballs (136x56, 4 cols, pivot [112, 28])
    if (assets.fireball.complete && assets.fireball.naturalWidth > 0) {
      for (const f of state.fireballs) {
        const col = f.frame % 4;
        const row = Math.floor(f.frame / 4);
        ctx.save();
        ctx.translate(Math.round(f.x), Math.round(f.y));
        if (f.vx < 0) ctx.scale(-1, 1);
        ctx.drawImage(assets.fireball, col * 136, row * 56, 136, 56, -112, -28, 136, 56);
        ctx.restore();
      }
    }

    // Real patch-gg/pixelfx Explosions (300x240, 11 cols, pivot [150, 196])
    if (assets.explosion.complete && assets.explosion.naturalWidth > 0) {
      for (const e of state.explosions) {
        const col = e.frame % 11;
        const row = Math.floor(e.frame / 11);
        const sc = 0.72;
        ctx.drawImage(
          assets.explosion,
          col * 300, row * 240, 300, 240,
          Math.round(e.x - 150 * sc), Math.round(e.y - 196 * sc),
          Math.round(300 * sc), Math.round(240 * sc)
        );
      }
    }

    // Floating pixel damage numbers (-18)
    ctx.font = 'bold 11px monospace';
    ctx.textAlign = 'center';
    for (const p of state.popups) {
      ctx.fillStyle = '#090b0f';
      ctx.fillText(p.text, Math.round(p.x) + 1, Math.round(p.y) + 1);
      ctx.fillStyle = '#ff4438';
      ctx.fillText(p.text, Math.round(p.x), Math.round(p.y));
    }

    ctx.restore();
    ctx.restore();

    // Minimap if present
    if (mctx && minimapCanvas) {
      const mw = minimapCanvas.width, mh = minimapCanvas.height;
      mctx.imageSmoothingEnabled = false;
      mctx.fillStyle = '#121821'; mctx.fillRect(0, 0, mw, mh);
      mctx.fillStyle = '#243140'; mctx.fillRect(0, mh * 0.62, mw, mh * 0.38);
      for (const u of state.units) {
        mctx.fillStyle = u.side === 0 ? '#67e0e6' : '#ff6859';
        mctx.fillRect(Math.round((u.x / WORLD_W) * mw) - 1, Math.round(mh * 0.45), 3, 6);
      }
      mctx.strokeStyle = '#f5c542';
      mctx.lineWidth = 2;
      mctx.strokeRect(Math.round((camX / WORLD_W) * mw) + 1, 1, Math.round((VIEW_W / WORLD_W) * mw) - 2, mh - 2);
    }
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
      const rect = canvas.getBoundingClientRect();
      const lx = (e.clientX - rect.left) * (VIEW_W / rect.width);
      const ly = (e.clientY - rect.top) * (VIEW_H / rect.height);
      castFireballAt(camX + lx, ly);
    }
    dragging = false;
  });

  if (minimapCanvas) {
    minimapCanvas.addEventListener('pointerdown', e => {
      const r = minimapCanvas.getBoundingClientRect();
      targetCamX = ((e.clientX - r.left) / r.width) * WORLD_W - VIEW_W * 0.5;
    });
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
    if (k === ' ') { e.preventDefault(); togglePause(); }
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));

  let last = performance.now(), hudAcc = 0;
  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.05); last = now;
    if (keys.has('arrowleft') || keys.has('a')) targetCamX -= 260 * dt;
    if (keys.has('arrowright') || keys.has('d')) targetCamX += 260 * dt;
    step(dt);
    render();
    hudAcc += dt;
    if (hudAcc >= 0.12) { hudAcc = 0; notifyHud(); }
    requestAnimationFrame(frame);
  }

  reset();
  requestAnimationFrame(frame);

  return {
    recruit: type => spawn(type, 0),
    setOrder,
    togglePause,
    reset,
    castFireball: () => castFireballAt(camX + VIEW_W * 0.65, 290),
  };
};
