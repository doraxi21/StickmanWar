// Shared interactive 2D side-view stickman battlefield sandbox for UI/Map visual prototypes.
// Supports smooth camera panning, minimap navigation, unit recruiting, orders (Q/W/E),
// live Sword Run + Fireball + Explosion sprite sheets, and pluggable art-direction renderers.

window.createBattlefieldSandbox = function createBattlefieldSandbox({ canvas, minimapCanvas, themeRenderer, onHudUpdate }) {
  const ctx = canvas.getContext('2d');
  const mctx = minimapCanvas ? minimapCanvas.getContext('2d') : null;

  const WORLD_W = 2200;
  const GROUND_Y = 470;
  const STATUE_L = 170;
  const STATUE_R = WORLD_W - 170;
  const MINES = [275, 355, 435, 515, WORLD_W - 275, WORLD_W - 355, WORLD_W - 435, WORLD_W - 515];

  // Load our newly generated sprite sheets from animation/test/
  const assets = {
    swordRun: loadImg('../sword_run_new/run_sheet.png'),
    fireball: loadImg('../vfx_fireball_straight/fireball_sheet.png'),
    explosion: loadImg('../vfx_explosion_burst/explosion_sheet.png'),
  };

  function loadImg(src) {
    const im = new Image();
    im.src = src;
    return im;
  }

  const UNIT_SPECS = {
    miner: { name: 'Thợ mỏ', cost: 100, hp: 70, speed: 68, range: 20, dmg: 0 },
    sword: { name: 'Kiếm sĩ', cost: 150, hp: 130, speed: 104, range: 36, dmg: 18 },
    archer: { name: 'Cung thủ', cost: 180, hp: 80, speed: 84, range: 260, dmg: 14 },
    mage: { name: 'Pháp sư', cost: 280, hp: 90, speed: 70, range: 310, dmg: 32 },
  };

  let state = null;
  let camX = 0;
  let targetCamX = 180;
  let dragging = false;
  let dragStartX = 0;
  let camStartX = 0;
  let dragMoved = false;
  let shake = 0;

  function reset() {
    state = {
      time: 0,
      paused: false,
      gold: 500,
      enemyGold: 500,
      hp: [1600, 1600],
      order: 'attack',
      enemyOrder: 'attack',
      nextId: 1,
      units: [],
      projectiles: [],
      blasts: [],
      arrows: [],
      particles: [],
      aiTimer: 2.5,
      winner: null,
    };
    // Initial armies for rich immediate preview
    spawn('miner', 0, 275);
    spawn('miner', 0, 355);
    spawn('miner', 0, 435);
    spawn('sword', 0, 560);
    spawn('sword', 0, 620);
    spawn('archer', 0, 490);
    spawn('mage', 0, 430);

    spawn('miner', 1, WORLD_W - 275);
    spawn('miner', 1, WORLD_W - 355);
    spawn('sword', 1, WORLD_W - 600);
    spawn('sword', 1, WORLD_W - 660);
    spawn('archer', 1, WORLD_W - 510);
    spawn('mage', 1, WORLD_W - 440);
    camX = 240;
    targetCamX = 240;
    notifyHud();
  }

  function spawn(type, side, customX) {
    const spec = UNIT_SPECS[type];
    if (!spec) return false;
    if (customX === undefined) {
      if (side === 0) {
        if (state.gold < spec.cost || state.units.filter(u => u.side === 0).length >= 24) return false;
        state.gold -= spec.cost;
      } else {
        if (state.enemyGold < spec.cost || state.units.filter(u => u.side === 1).length >= 24) return false;
        state.enemyGold -= spec.cost;
      }
    }
    const id = state.nextId++;
    const x = customX !== undefined ? customX : (side === 0 ? STATUE_L + 60 : STATUE_R - 60);
    const mineIdx = type === 'miner'
      ? MINES.findIndex((_, i) => (side === 0 ? i < 4 : i >= 4) && !state.units.some(u => u.mine === i))
      : -1;
    state.units.push({
      id,
      side,
      type,
      x,
      laneY: (id % 5) * 6 - 10,
      hp: spec.hp,
      maxHp: spec.hp,
      facing: side === 0 ? 1 : -1,
      anim: Math.random() * 12,
      cd: 0.4 + Math.random() * 0.6,
      attackAnim: 0,
      mine: mineIdx,
      moving: false,
    });
    notifyHud();
    return true;
  }

  function setOrder(ord) {
    if (!['defend', 'retreat', 'attack'].includes(ord)) return;
    state.order = ord;
    notifyHud();
  }

  function togglePause() {
    state.paused = !state.paused;
    notifyHud();
  }

  function castFireballAt(worldX) {
    const clamped = Math.max(220, Math.min(WORLD_W - 220, worldX));
    const startX = Math.max(STATUE_L + 40, clamped - 460);
    state.projectiles.push({
      side: 0,
      x: startX,
      y: GROUND_Y - 54,
      tx: clamped,
      vx: 640,
      frame: 0,
      acc: 0,
      dmg: 45,
    });
  }

  function spawnBlast(x, y, side, dmg = 0) {
    state.blasts.push({ x, y, frame: 0, acc: 0 });
    shake = Math.min(10, shake + 6);
    if (dmg > 0) {
      for (const u of state.units) {
        if (u.side !== side && Math.abs(u.x - x) <= 95) {
          u.hp -= dmg;
        }
      }
      if (side === 0 && Math.abs(STATUE_R - x) <= 100) state.hp[1] = Math.max(0, state.hp[1] - dmg);
      if (side === 1 && Math.abs(STATUE_L - x) <= 100) state.hp[0] = Math.max(0, state.hp[0] - dmg);
    }
  }

  function step(dt) {
    if (state.paused || state.winner !== null) return;
    state.time += dt;
    shake = Math.max(0, shake - dt * 24);

    // Passive AI recruitment & order rhythm for lively showcase
    state.aiTimer -= dt;
    if (state.aiTimer <= 0) {
      state.aiTimer = 3.2;
      const enemyCombat = state.units.filter(u => u.side === 1 && u.type !== 'miner').length;
      if (enemyCombat < 6) {
        const roll = Math.random();
        spawn(roll < 0.5 ? 'sword' : roll < 0.8 ? 'archer' : 'mage', 1);
      }
      state.enemyOrder = enemyCombat >= 3 ? 'attack' : 'defend';
    }

    for (const u of state.units) {
      if (u.hp <= 0) continue;
      const spec = UNIT_SPECS[u.type];
      u.cd = Math.max(0, u.cd - dt);
      u.attackAnim = Math.max(0, u.attackAnim - dt);
      const ord = u.side === 0 ? state.order : state.enemyOrder;
      u.moving = false;

      if (u.type === 'miner') {
        const homeTarget = ord === 'retreat'
          ? (u.side === 0 ? 85 : WORLD_W - 85)
          : (u.mine >= 0 ? MINES[u.mine] : (u.side === 0 ? 310 : WORLD_W - 310));
        const dx = homeTarget - u.x;
        if (Math.abs(dx) > 5) {
          u.facing = Math.sign(dx);
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * dt);
          u.moving = true;
          u.anim += dt * 10;
        } else if (ord !== 'retreat') {
          u.anim += dt * 7;
          if (u.side === 0) state.gold += 9 * dt;
          else state.enemyGold += 9 * dt;
        }
        continue;
      }

      if (ord === 'retreat') {
        const safe = u.side === 0 ? 115 + (u.id % 4) * 14 : WORLD_W - 115 - (u.id % 4) * 14;
        const dx = safe - u.x;
        if (Math.abs(dx) > 5) {
          u.facing = Math.sign(dx);
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.15 * dt);
          u.moving = true;
          u.anim += dt * 16;
        }
        continue;
      }

      const foes = state.units
        .filter(v => v.side !== u.side && v.hp > 0)
        .sort((a, b) => Math.abs(a.x - u.x) - Math.abs(b.x - u.x));
      const foe = foes[0];
      const enemyBase = u.side === 0 ? STATUE_R : STATUE_L;
      const defendPost = u.side === 0 ? 590 + (u.id % 5) * 18 : WORLD_W - 590 - (u.id % 5) * 18;

      const foeDist = foe ? Math.abs(foe.x - u.x) : Infinity;
      const baseDist = Math.abs(enemyBase - u.x);

      if (foeDist <= spec.range) {
        u.facing = Math.sign(foe.x - u.x) || (u.side === 0 ? 1 : -1);
        if (u.cd <= 0) {
          u.cd = u.type === 'sword' ? 0.65 : u.type === 'archer' ? 1.35 : 2.3;
          u.attackAnim = 0.28;
          if (u.type === 'sword') {
            foe.hp -= spec.dmg;
            state.particles.push({ x: (u.x + foe.x) * 0.5, y: GROUND_Y - 46 + u.laneY, life: 0.22, max: 0.22, kind: 'spark' });
          } else if (u.type === 'archer') {
            state.arrows.push({ x: u.x + u.facing * 20, y: GROUND_Y - 56 + u.laneY, tx: foe.x, side: u.side, dir: u.facing, life: 0.45, dmg: spec.dmg });
          } else if (u.type === 'mage') {
            state.projectiles.push({
              side: u.side,
              x: u.x + u.facing * 26,
              y: GROUND_Y - 56 + u.laneY,
              tx: foe.x,
              vx: u.facing * 520,
              frame: 0,
              acc: 0,
              dmg: spec.dmg,
            });
          }
        }
      } else if (ord === 'attack' && baseDist <= spec.range + 20) {
        u.facing = u.side === 0 ? 1 : -1;
        if (u.cd <= 0) {
          u.cd = u.type === 'sword' ? 0.7 : 1.5;
          u.attackAnim = 0.28;
          if (u.type === 'mage') {
            state.projectiles.push({
              side: u.side,
              x: u.x + u.facing * 26,
              y: GROUND_Y - 56,
              tx: enemyBase,
              vx: u.facing * 520,
              frame: 0,
              acc: 0,
              dmg: spec.dmg,
            });
          } else {
            state.hp[1 - u.side] = Math.max(0, state.hp[1 - u.side] - spec.dmg);
            state.particles.push({ x: enemyBase - u.facing * 24, y: GROUND_Y - 50, life: 0.22, max: 0.22, kind: 'spark' });
          }
        }
      } else {
        const goal = ord === 'defend'
          ? (foe && Math.abs(foe.x - defendPost) < 230 ? foe.x : defendPost)
          : (foe ? foe.x : enemyBase);
        const dx = goal - u.x;
        if (Math.abs(dx) > 6) {
          u.facing = Math.sign(dx);
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * dt);
          u.moving = true;
          u.anim += dt * (u.type === 'sword' ? 16 : 11);
        }
      }
    }

    // Update arrows
    for (let i = state.arrows.length - 1; i >= 0; i--) {
      const ar = state.arrows[i];
      ar.x += ar.dir * 520 * dt;
      ar.life -= dt;
      const hit = state.units.find(u => u.side !== ar.side && u.hp > 0 && Math.abs(u.x - ar.x) < 18);
      if (hit) {
        hit.hp -= ar.dmg;
        state.arrows.splice(i, 1);
      } else if (ar.life <= 0) {
        state.arrows.splice(i, 1);
      }
    }

    // Update fireballs (our new vfx_fireball_straight!)
    for (let i = state.projectiles.length - 1; i >= 0; i--) {
      const p = state.projectiles[i];
      p.x += p.vx * dt;
      p.acc += dt;
      while (p.acc >= 1 / 18) { p.acc -= 1 / 18; p.frame = (p.frame + 1) % 10; }
      const passed = p.vx > 0 ? p.x >= p.tx : p.x <= p.tx;
      const hit = state.units.find(u => u.side !== p.side && u.hp > 0 && Math.abs(u.x - p.x) < 26);
      if (passed || hit) {
        spawnBlast(hit ? hit.x : p.tx, GROUND_Y, p.side, p.dmg);
        state.projectiles.splice(i, 1);
      }
    }

    // Update explosions (our new vfx_explosion_burst!)
    for (let i = state.blasts.length - 1; i >= 0; i--) {
      const b = state.blasts[i];
      b.acc += dt;
      while (b.acc >= 1 / 18) { b.acc -= 1 / 18; b.frame++; }
      if (b.frame >= 14) state.blasts.splice(i, 1);
    }

    for (let i = state.particles.length - 1; i >= 0; i--) {
      state.particles[i].life -= dt;
      if (state.particles[i].life <= 0) state.particles.splice(i, 1);
    }

    state.units = state.units.filter(u => u.hp > 0);
    if (state.hp[0] <= 0 || state.hp[1] <= 0) {
      state.winner = state.hp[1] <= 0 ? 0 : 1;
    }
  }

  function drawStickmanProcedural(c, u, style) {
    const x = u.x;
    const y = GROUND_Y + u.laneY;
    const f = u.facing;
    const teamCol = u.side === 0 ? style.teamBlue : style.teamRed;
    const ink = u.side === 0 ? style.inkBlue : style.inkRed;
    const walk = u.moving ? Math.sin(u.anim) : 0;
    const atk = u.attackAnim > 0 ? Math.sin((u.attackAnim / 0.28) * Math.PI) : 0;

    // Ground shadow
    c.fillStyle = style.shadow;
    c.beginPath();
    c.ellipse(x, y + 2, 19, 5, 0, 0, Math.PI * 2);
    c.fill();

    // Use our brand-new Sword Run spritesheet for moving player/enemy sword units!
    if (u.type === 'sword' && u.moving && assets.swordRun.complete && assets.swordRun.naturalWidth > 0 && u.side === 0) {
      const fr = Math.floor(u.anim) % 12;
      c.save();
      c.translate(x, y);
      c.scale(f * 0.44, 0.44);
      c.drawImage(assets.swordRun, fr * 400, 0, 400, 400, -200, -330, 400, 400);
      c.restore();
      drawHpBar(c, u, y - 82, teamCol);
      return;
    }

    c.save();
    c.translate(x, y);
    c.scale(f, 1);
    c.lineCap = 'round';
    c.lineJoin = 'round';

    const lean = u.moving ? 6 : 2;
    const bob = u.moving ? Math.abs(Math.cos(u.anim)) * -4 : Math.sin(state.time * 3 + u.id) * 1.2;
    const hipY = -28 + bob;
    const shX = lean;
    const shY = -56 + bob;

    // Legs
    c.strokeStyle = ink;
    c.lineWidth = 6;
    c.beginPath();
    c.moveTo(0, hipY); c.lineTo(walk * 12 + 4, -13); c.lineTo(walk * 17, 0);
    c.moveTo(0, hipY); c.lineTo(-walk * 12 + 4, -13); c.lineTo(-walk * 17, 0);
    c.stroke();

    // Torso
    c.lineWidth = 7.5;
    c.beginPath(); c.moveTo(0, hipY); c.lineTo(shX, shY); c.stroke();

    // Head
    c.fillStyle = ink;
    c.beginPath(); c.arc(shX + 2, shY - 12, 10.5, 0, Math.PI * 2); c.fill();

    // Team headband / pennant
    c.strokeStyle = teamCol;
    c.lineWidth = 3.2;
    c.beginPath();
    c.moveTo(shX - 7, shY - 14); c.lineTo(shX + 12, shY - 13);
    c.moveTo(shX - 7, shY - 14); c.lineTo(shX - 20 - Math.sin(state.time * 9 + u.id) * 3, shY - 10);
    c.stroke();

    // Arms + Weapon
    c.strokeStyle = ink;
    c.lineWidth = 5;
    if (u.type === 'miner') {
      const swing = Math.sin(u.anim) * 16;
      c.beginPath(); c.moveTo(shX, shY + 4); c.lineTo(shX + 14, shY + 12 - swing * 0.4); c.stroke();
      c.strokeStyle = '#7b5a36'; c.lineWidth = 3.2;
      c.beginPath(); c.moveTo(shX + 10, shY + 16); c.lineTo(shX + 26, shY - 8 - swing * 0.6); c.stroke();
      c.strokeStyle = '#cfd6de'; c.lineWidth = 3.5;
      c.beginPath(); c.moveTo(shX + 18, shY - 12 - swing * 0.6); c.lineTo(shX + 32, shY - 2 - swing * 0.6); c.stroke();
    } else if (u.type === 'sword') {
      const sw = atk * 32;
      c.beginPath(); c.moveTo(shX, shY + 4); c.lineTo(shX + 14 + sw * 0.3, shY + 11 - sw * 0.4); c.stroke();
      // Steel blade
      c.strokeStyle = '#dfe6ef'; c.lineWidth = 3.8;
      c.beginPath(); c.moveTo(shX + 14 + sw * 0.3, shY + 11 - sw * 0.4); c.lineTo(shX + 38 + sw * 0.5, shY - 16 + sw * 0.8); c.stroke();
      c.strokeStyle = '#d9a441'; c.lineWidth = 3.5;
      c.beginPath(); c.moveTo(shX + 11 + sw * 0.3, shY + 5 - sw * 0.4); c.lineTo(shX + 20 + sw * 0.3, shY + 15 - sw * 0.4); c.stroke();
    } else if (u.type === 'archer') {
      c.beginPath(); c.moveTo(shX, shY + 4); c.lineTo(shX + 18, shY + 4); c.stroke();
      c.strokeStyle = '#9c6f3e'; c.lineWidth = 3;
      c.beginPath(); c.arc(shX + 16, shY + 4, 18, -1.1, 1.1); c.stroke();
      c.strokeStyle = '#eae2cf'; c.lineWidth = 1.4;
      c.beginPath(); c.moveTo(shX + 24, shY - 12); c.lineTo(shX + 12 - atk * 6, shY + 4); c.lineTo(shX + 24, shY + 20); c.stroke();
    } else if (u.type === 'mage') {
      // Wizard hat accent
      c.fillStyle = ink;
      c.beginPath(); c.moveTo(shX - 10, shY - 18); c.lineTo(shX + 14, shY - 18); c.lineTo(shX - 2, shY - 40); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(shX, shY + 4); c.lineTo(shX + 18, shY + 6); c.stroke();
      c.strokeStyle = '#5c4028'; c.lineWidth = 3.5;
      c.beginPath(); c.moveTo(shX + 18, shY + 26); c.lineTo(shX + 22, shY - 26); c.stroke();
      c.fillStyle = '#ff9830';
      c.beginPath(); c.arc(shX + 22, shY - 28, 6 + atk * 4, 0, Math.PI * 2); c.fill();
      c.fillStyle = '#fff5bd';
      c.beginPath(); c.arc(shX + 22, shY - 28, 3, 0, Math.PI * 2); c.fill();
    }
    c.restore();
    drawHpBar(c, u, y - 82, teamCol);
  }

  function drawHpBar(c, u, y, col) {
    if (u.hp >= u.maxHp) return;
    const w = 32;
    c.fillStyle = 'rgba(0,0,0,0.55)';
    c.fillRect(u.x - w / 2, y, w, 4);
    c.fillStyle = col;
    c.fillRect(u.x - w / 2, y, w * Math.max(0, u.hp / u.maxHp), 4);
  }

  function render() {
    const viewW = canvas.width;
    const viewH = canvas.height;
    const maxCam = Math.max(0, WORLD_W - viewW);
    targetCamX = Math.max(0, Math.min(maxCam, targetCamX));
    camX += (targetCamX - camX) * 0.16;

    const sx = shake > 0.2 ? (Math.random() - 0.5) * shake : 0;
    const sy = shake > 0.2 ? (Math.random() - 0.5) * shake : 0;

    ctx.save();
    ctx.translate(sx, sy);

    // 1. Theme background, parallax mountains, ground, statues & mines
    const style = themeRenderer({
      ctx,
      viewW,
      viewH,
      worldW: WORLD_W,
      groundY: GROUND_Y,
      camX,
      time: state.time,
      statueL: STATUE_L,
      statueR: STATUE_R,
      mines: MINES,
      hp: state.hp,
      order: state.order,
    });

    // 2. World-space entities
    ctx.save();
    ctx.translate(-camX, 0);

    // Draw units sorted by laneY
    const sorted = [...state.units].sort((a, b) => a.laneY - b.laneY);
    for (const u of sorted) drawStickmanProcedural(ctx, u, style);

    // Arrows
    ctx.strokeStyle = style.arrowCol || '#f5e8c8';
    ctx.lineWidth = 2;
    for (const ar of state.arrows) {
      ctx.beginPath();
      ctx.moveTo(ar.x - ar.dir * 16, ar.y);
      ctx.lineTo(ar.x + ar.dir * 6, ar.y);
      ctx.stroke();
    }

    // Fireballs (new spritesheet!)
    for (const p of state.projectiles) {
      if (assets.fireball.complete && assets.fireball.naturalWidth > 0) {
        ctx.save();
        ctx.translate(p.x, p.y);
        if (p.vx < 0) ctx.scale(-1, 1);
        ctx.scale(0.68, 0.68);
        ctx.drawImage(assets.fireball, p.frame * 256, 0, 256, 128, -196, -64, 256, 128);
        ctx.restore();
      } else {
        ctx.fillStyle = '#ff7b1a';
        ctx.beginPath(); ctx.arc(p.x, p.y, 12, 0, Math.PI * 2); ctx.fill();
      }
    }

    // Explosions (new spritesheet!)
    for (const b of state.blasts) {
      if (assets.explosion.complete && assets.explosion.naturalWidth > 0) {
        ctx.drawImage(assets.explosion, b.frame * 320, 0, 320, 256, b.x - 160, b.y - 206, 320, 256);
      }
    }

    // Melee clash sparks
    for (const pt of state.particles) {
      const k = pt.life / pt.max;
      ctx.strokeStyle = `rgba(255, 240, 175, ${k})`;
      ctx.lineWidth = 2.5;
      for (let a = 0; a < 5; a++) {
        const ang = a * 1.25 + pt.x;
        ctx.beginPath();
        ctx.moveTo(pt.x + Math.cos(ang) * 4, pt.y + Math.sin(ang) * 4);
        ctx.lineTo(pt.x + Math.cos(ang) * (18 * (1 - k * 0.4)), pt.y + Math.sin(ang) * (18 * (1 - k * 0.4)));
        ctx.stroke();
      }
    }

    ctx.restore();
    ctx.restore();

    // 3. Minimap render
    if (mctx && minimapCanvas) {
      const mw = minimapCanvas.width, mh = minimapCanvas.height;
      mctx.clearRect(0, 0, mw, mh);
      mctx.fillStyle = style.miniBg || 'rgba(12,16,22,0.75)';
      mctx.fillRect(0, 0, mw, mh);
      mctx.fillStyle = style.miniGround || 'rgba(255,255,255,0.14)';
      mctx.fillRect(0, mh * 0.68, mw, mh * 0.32);

      // Mines
      mctx.fillStyle = '#e8ba55';
      for (const mx of MINES) mctx.fillRect((mx / WORLD_W) * mw - 2, mh * 0.60, 4, 4);

      // Statues
      mctx.fillStyle = style.teamBlue;
      mctx.fillRect((STATUE_L / WORLD_W) * mw - 3, mh * 0.25, 6, mh * 0.45);
      mctx.fillStyle = style.teamRed;
      mctx.fillRect((STATUE_R / WORLD_W) * mw - 3, mh * 0.25, 6, mh * 0.45);

      // Units
      for (const u of state.units) {
        mctx.fillStyle = u.side === 0 ? style.teamBlue : style.teamRed;
        mctx.fillRect((u.x / WORLD_W) * mw - 1.5, mh * 0.48, 3, 7);
      }

      // Camera box
      const vx = (camX / WORLD_W) * mw;
      const vw = (viewW / WORLD_W) * mw;
      mctx.strokeStyle = style.miniViewport || '#ffffff';
      mctx.lineWidth = 2;
      mctx.strokeRect(vx + 1, 2, vw - 2, mh - 4);
    }
  }

  function notifyHud() {
    if (!onHudUpdate || !state) return;
    const own = state.units.filter(u => u.side === 0);
    const enemy = state.units.filter(u => u.side === 1);
    onHudUpdate({
      gold: Math.floor(state.gold),
      income: own.filter(u => u.type === 'miner').length * 9,
      pop: own.length,
      enemyPop: enemy.length,
      hp: [...state.hp],
      order: state.order,
      paused: state.paused,
      time: state.time,
      winner: state.winner,
    });
  }

  // Mouse pan & click-to-fireball on main canvas
  canvas.addEventListener('pointerdown', e => {
    dragging = true;
    dragMoved = false;
    dragStartX = e.clientX;
    camStartX = targetCamX;
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove', e => {
    if (!dragging) return;
    const dx = e.clientX - dragStartX;
    if (Math.abs(dx) > 6) dragMoved = true;
    const scale = canvas.width / canvas.getBoundingClientRect().width;
    targetCamX = camStartX - dx * scale;
  });
  canvas.addEventListener('pointerup', e => {
    if (dragging && !dragMoved) {
      const rect = canvas.getBoundingClientRect();
      const localX = (e.clientX - rect.left) * (canvas.width / rect.width);
      castFireballAt(camX + localX);
    }
    dragging = false;
  });

  // Minimap click/drag to jump camera
  if (minimapCanvas) {
    const jumpMini = e => {
      const rect = minimapCanvas.getBoundingClientRect();
      const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
      targetCamX = ratio * WORLD_W - canvas.width * 0.5;
    };
    let miniDrag = false;
    minimapCanvas.addEventListener('pointerdown', e => { miniDrag = true; jumpMini(e); });
    window.addEventListener('pointermove', e => { if (miniDrag) jumpMini(e); });
    window.addEventListener('pointerup', () => { miniDrag = false; });
  }

  // Keyboard shortcuts
  const keys = new Set();
  window.addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    keys.add(k);
    if (k === '1') spawn('miner', 0);
    if (k === '2') spawn('sword', 0);
    if (k === '3') spawn('archer', 0);
    if (k === '4') spawn('mage', 0);
    if (k === 'q') setOrder('defend');
    if (k === 'w') setOrder('retreat');
    if (k === 'e') setOrder('attack');
    if (k === ' ') { e.preventDefault(); togglePause(); }
    if (k === 'f') castFireballAt(camX + canvas.width * 0.62);
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));

  let last = performance.now();
  let hudAcc = 0;
  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    if (keys.has('arrowleft') || keys.has('a')) targetCamX -= 680 * dt;
    if (keys.has('arrowright') || keys.has('d')) targetCamX += 680 * dt;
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
    castFireball: () => castFireballAt(camX + canvas.width * 0.62),
  };
}
