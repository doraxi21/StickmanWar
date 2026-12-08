// HD Hi-Bit 1280x720 Canvas Renderer & Input Controller (loads all runtime assets cleanly from ./assets/)

import { UNIT_CLIPS } from '../config/units.js';
import { SPELLS, MAX_STATUE_SHIELD } from '../config/spells.js';
import { PACKS } from '../config/packs.js';
import { VIEW_W, VIEW_H, RENDER_SCALE, WORLD_W, GROUND_TOP, GROUND_BOT, ZONES, getMapConfig } from '../config/maps.js';

const { SAFE_L, STATUE_L, ATK_L, ATK_R, STATUE_R, SAFE_R } = ZONES;

function loadImg(src) {
  const im = new Image();
  im.src = src;
  return im;
}

export function createRenderer({ canvas, minimapCanvas, sim, packs = ['order', 'chaos'] }) {
  const ctx = canvas.getContext('2d');
  const mctx = minimapCanvas ? minimapCanvas.getContext('2d') : null;

  const p0 = PACKS[packs[0]] || PACKS.order;
  const p1 = PACKS[packs[1]] || PACKS.chaos;
  let mapCfg = getMapConfig(sim.state.mapId, sim.state.mode);
  let loadedMapId = mapCfg.id;

  const mapLayers = {
    sky: loadImg(mapCfg.layers.sky),
    mtns: loadImg(mapCfg.layers.mtns),
    trees: loadImg(mapCfg.layers.trees),
    ground: loadImg(mapCfg.layers.ground),
  };

  function setMap(mapId) {
    const nextCfg = getMapConfig(mapId, sim.state.mode);
    if (nextCfg.id === loadedMapId) return;
    mapCfg = nextCfg;
    loadedMapId = nextCfg.id;
    mapLayers.sky = loadImg(mapCfg.layers.sky);
    mapLayers.mtns = loadImg(mapCfg.layers.mtns);
    mapLayers.trees = loadImg(mapCfg.layers.trees);
    mapLayers.ground = loadImg(mapCfg.layers.ground);
  }

  const props = {
    mineBase: loadImg('./assets/props/common/gold_mine_2x/gold_mine_2x_base.png'),
    mineGlint: loadImg('./assets/props/common/gold_mine_2x/gold_mine_2x_glint.png'),
    statuePlayer: loadImg(p0.statue),
    statueEnemy: loadImg(p1.statue),
    stakes: loadImg('./assets/props/common/barricade_stakes.png'),
    stakesAlt: loadImg('./assets/props/common/barricade_stakes_alt.png'),
    supplyParachute: loadImg('./assets/props/common/supply_parachute.png'),
    supplyLanded: loadImg('./assets/props/common/supply_landed.png'),
    arrowPlayer: loadImg(p0.arrow),
    arrowEnemy: loadImg(p1.arrow),
    spearPlayer: loadImg(p0.spear),
    spearEnemy: loadImg(p1.spear),
  };

  const vfx = {
    mageFireball: loadImg('./assets/vfx/mage_fireball/sheet.png'),
    mageExplosion: loadImg('./assets/vfx/mage_explosion/sheet.png'),
    mushroom: loadImg('./assets/vfx/mushroom_explosion/sheet.png'),
    iceSpikes: loadImg('./assets/vfx/ice_spikes/sheet.png'),
    lightning: loadImg('./assets/vfx/lightning_strike/sheet.png'),
    statueShieldPlayer: loadImg(p0.shieldVfx),
    statueShieldEnemy: loadImg(p1.shieldVfx),
    chestOpen: loadImg('./assets/vfx/chest_open/sheet.png'),
  };

  const sheets = { 0: {}, 1: {}, 2: {} };
  function loadPackAssets(nextPacks) {
    const np0 = PACKS[nextPacks[0]] || PACKS.order;
    const np1 = PACKS[nextPacks[1]] || PACKS.chaos;
    props.statuePlayer = loadImg(np0.statue);
    props.statueEnemy = loadImg(np1.statue);
    props.arrowPlayer = loadImg(np0.arrow);
    props.arrowEnemy = loadImg(np1.arrow);
    props.spearPlayer = loadImg(np0.spear);
    props.spearEnemy = loadImg(np1.spear);
    vfx.statueShieldPlayer = loadImg(np0.shieldVfx);
    vfx.statueShieldEnemy = loadImg(np1.shieldVfx);
    for (const [unit, cfg] of Object.entries(UNIT_CLIPS)) {
      if (unit === 'demon') {
        sheets[2].demon = {};
        for (const act of Object.keys(cfg.actions)) {
          sheets[2].demon[act] = loadImg(`./assets/units/event_demon/${act}/${act}_sheet_1x.png`);
        }
        continue;
      }
      sheets[0][unit] = {};
      sheets[1][unit] = {};
      for (const act of Object.keys(cfg.actions)) {
        sheets[0][unit][act] = loadImg(`${np0.unitRoot}/${unit}/${act}/${act}_sheet_1x.png`);
        sheets[1][unit][act] = loadImg(`${np1.unitRoot}/${unit}/${act}/${act}_sheet_1x.png`);
      }
    }
  }
  loadPackAssets(packs);

  let backdropMode = false;
  let backdropPhase = 0;

  function setPacks(nextPacks) {
    loadPackAssets(nextPacks);
  }

  function setBackdropMode(enabled) {
    backdropMode = !!enabled;
    if (backdropMode) {
      draggingCam = false;
      dragBox = null;
      keys.clear();
      canvas.style.cursor = 'default';
    } else {
      updateCursor();
    }
  }

  let camX = 80;
  let targetCamX = 80;
  let draggingCam = false;
  let dragStartX = 0;
  let camStartX = 0;
  let dragBox = null;
  let mouseView = { x: VIEW_W / 2, y: 280, inside: false };
  const keys = new Set();

  function updateCursor() {
    const st = sim.state;
    if (st.armedSpell || st.microOrderMode) canvas.style.cursor = 'crosshair';
    else if (st.microMode) canvas.style.cursor = 'cell';
    else canvas.style.cursor = 'grab';
  }

  function resetCamera() {
    camX = 80;
    targetCamX = 80;
    updateCursor();
  }

  function drawUnitSprite(type, side, act, frame, x, y, facing, alpha = 1) {
    const cfg = UNIT_CLIPS[type];
    const bank = sheets[side] && sheets[side][type];
    if (!bank) return false;
    const im = bank[act] || bank.idle;
    if (!im || !im.complete || !im.naturalWidth) return false;
    const [cw, ch] = cfg.cell;
    const sc = cfg.scale;
    const [ax0, ay0] = cfg.anchor;
    const dw = Math.round(cw * sc), dh = Math.round(ch * sc);
    const ax = Math.round(ax0 * sc), ay = Math.round(ay0 * sc);
    ctx.save();
    if (alpha < 1) ctx.globalAlpha = alpha;
    ctx.translate(Math.round(x), Math.round(y));
    if (facing < 0) ctx.scale(-1, 1);
    ctx.drawImage(im, frame * cw, 0, cw, ch, -ax, -ay, dw, dh);
    ctx.restore();
    return true;
  }

  function drawHp(u, x, y) {
    if (u.hp >= u.maxHp && u.shieldHp <= 0) return;
    const w = u.type === 'giant' ? 42 : 24;
    ctx.fillStyle = '#090d12'; ctx.fillRect(Math.round(x - w / 2), y, w, 4);
    ctx.fillStyle = u.side === 0 ? '#43d957' : (u.side === 2 ? '#e855d0' : '#e8382c');
    ctx.fillRect(Math.round(x - w / 2 + 1), y + 1, Math.max(1, Math.round((w - 2) * (u.hp / u.maxHp))), 2);
    if (u.shieldHp > 0) {
      ctx.fillStyle = '#090d12'; ctx.fillRect(Math.round(x - w / 2), y - 4, w, 4);
      ctx.fillStyle = '#6ef2ff';
      ctx.fillRect(Math.round(x - w / 2 + 1), y - 3, Math.max(2, Math.round((w - 2) * Math.min(1, u.shieldHp / 120))), 2);
    }
  }

  function drawStatue(x, y, side, hp, maxHp) {
    const state = sim.state;
    ctx.fillStyle = 'rgba(12, 26, 38, 0.30)'; ctx.fillRect(x - 42, y - 3, 84, 7);
    ctx.fillStyle = 'rgba(12, 26, 38, 0.16)'; ctx.fillRect(x - 48, y - 1, 96, 4);
    const im = side === 1 ? props.statueEnemy : props.statuePlayer;
    if (im && im.complete && im.naturalWidth) {
      const sc = 0.84;
      const dw = Math.round(im.naturalWidth * sc), dh = Math.round(im.naturalHeight * sc);
      const ax = Math.round(68 * sc), ay = Math.round(148 * sc);
      ctx.save();
      ctx.translate(x, y);
      if (side === 1) ctx.scale(-1, 1);
      ctx.drawImage(im, -ax, -ay, dw, dh);
      ctx.restore();
    }
    const shHp = state.statueShieldHp[side] || 0;
    if (shHp > 0) {
      const shIm = side === 1 ? vfx.statueShieldEnemy : vfx.statueShieldPlayer;
      if (shIm && shIm.complete && shIm.naturalWidth) {
        const sc = 1.92;
        const dw = Math.round(88 * sc), dh = Math.round(84 * sc);
        ctx.drawImage(shIm, state.statueShieldFrame * 88, 0, 88, 84, Math.round(x - dw / 2), Math.round(y - dh + 26), dw, dh);
      }
      ctx.fillStyle = '#080d10'; ctx.fillRect(x - 36, y - 142, 72, 6);
      ctx.fillStyle = side === 0 ? '#38bdf8' : '#f87171';
      ctx.fillRect(x - 35, y - 141, Math.max(2, Math.round(70 * Math.min(1, shHp / MAX_STATUE_SHIELD))), 4);
    }
    ctx.fillStyle = '#080d10'; ctx.fillRect(x - 36, y - 134, 72, 7);
    ctx.fillStyle = side === 0 ? '#81c8cb' : '#e99981';
    ctx.fillRect(x - 35, y - 133, Math.max(0, Math.round(70 * (hp / maxHp))), 5);
    ctx.fillStyle = '#080d10';
    for (const m of [0.25, 0.5, 0.75]) ctx.fillRect(x - 35 + Math.round(70 * m), y - 134, 1, 7);
  }

  function drawStakes(x, y, dir, useAlt = false) {
    const im = useAlt && props.stakesAlt.complete && props.stakesAlt.naturalWidth ? props.stakesAlt : props.stakes;
    if (!im || !im.complete || !im.naturalWidth) return;
    const sc = 0.44;
    const dw = Math.round(im.naturalWidth * sc), dh = Math.round(im.naturalHeight * sc);
    ctx.save();
    ctx.translate(Math.round(x), Math.round(y));
    ctx.fillStyle = 'rgba(12, 26, 38, 0.20)'; ctx.fillRect(-Math.round(dw * 0.42), -2, Math.round(dw * 0.84), 4);
    if (dir < 0) ctx.scale(-1, 1);
    ctx.drawImage(im, -Math.round(dw * 0.45), -dh + 3, dw, dh);
    ctx.restore();
  }

  function render(dt = 0) {
    const state = sim.state;
    if (!backdropMode && state.mapId !== loadedMapId) setMap(state.mapId);
    const maxCam = WORLD_W - VIEW_W;
    const riseWeather = mapCfg.weather === 'embers' || mapCfg.weather === 'mana';
    if (backdropMode) {
      backdropPhase += dt * 0.14;
      targetCamX = 1280 + Math.sin(backdropPhase) * 580;
      camX += (targetCamX - camX) * 0.06;
      for (const sf of state.snowflakes) {
        sf.x += sf.vx * dt;
        sf.y += (riseWeather ? -sf.vy : sf.vy) * dt;
        if (sf.x < 0) sf.x += VIEW_W;
        if (sf.y > VIEW_H) { sf.y -= VIEW_H; sf.x = (sf.x + 97) % VIEW_W; }
        if (sf.y < 0) { sf.y += VIEW_H; sf.x = (sf.x + 97) % VIEW_W; }
      }
    } else {
      if (keys.has('a') || keys.has('arrowleft')) targetCamX -= 460 * dt;
      if (keys.has('d') || keys.has('arrowright')) targetCamX += 460 * dt;
      targetCamX = Math.max(0, Math.min(maxCam, targetCamX));
      camX += (targetCamX - camX) * 0.16;
    }

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, VIEW_W * RENDER_SCALE, VIEW_H * RENDER_SCALE);

    const sx = state.shake > 0.2 ? Math.round((Math.random() - 0.5) * state.shake) : 0;
    const sy = state.shake > 0.2 ? Math.round((Math.random() - 0.5) * state.shake) : 0;

    ctx.save();
    ctx.scale(RENDER_SCALE, RENDER_SCALE);
    ctx.translate(sx, sy);

    if (mapLayers.sky.complete && mapLayers.sky.naturalWidth) {
      ctx.fillStyle = mapCfg.skyFill; ctx.fillRect(0, 0, VIEW_W, VIEW_H);
      const skyOff = Math.round((camX / Math.max(1, maxCam)) * 72) - 36;
      ctx.drawImage(mapLayers.sky, -skyOff, 0, VIEW_W, VIEW_H);
    }
    if (mapLayers.mtns.complete && mapLayers.mtns.naturalWidth) {
      const mOff = Math.round(camX * 0.28) % 1920;
      ctx.drawImage(mapLayers.mtns, -mOff, 24, 1920, 220);
      ctx.drawImage(mapLayers.mtns, 1920 - mOff, 24, 1920, 220);
    }
    if (mapLayers.trees.complete && mapLayers.trees.naturalWidth) {
      const tOff = Math.round(camX * 0.52) % 2400;
      ctx.drawImage(mapLayers.trees, -tOff, 100, 2400, 120);
      ctx.drawImage(mapLayers.trees, 2400 - tOff, 100, 2400, 120);
    }
    if (mapLayers.ground.complete && mapLayers.ground.naturalWidth) {
      ctx.drawImage(mapLayers.ground, -Math.round(camX), 0, WORLD_W, VIEW_H);
    }

    if (backdropMode) {
      ctx.fillStyle = mapCfg.particleColor || 'rgba(232, 250, 255, 0.78)';
      for (const sf of state.snowflakes) ctx.fillRect(Math.round(sf.x), Math.round(sf.y), sf.sz, sf.sz);
      ctx.restore();
      return;
    }

    ctx.save();
    ctx.translate(-Math.round(camX), 0);

    const queue = [
      { y: 252, fn() { drawStakes(SAFE_L - 4, 252, 1, true); drawStakes(SAFE_R + 4, 252, -1, true); } },
      { y: 318, fn() { drawStakes(SAFE_L + 6, 318, 1, false); drawStakes(SAFE_R - 6, 318, -1, false); } },
      { y: 268, fn() { drawStatue(STATUE_L, 268, 0, state.hp[0], state.maxHp[0]); drawStatue(STATUE_R, 268, 1, state.hp[1], state.maxHp[1]); } },
    ];

    state.mines.forEach((m, idx) => {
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

    for (const z of state.iceZones) {
      queue.push({
        y: z.y + 4,
        fn() {
          if (vfx.iceSpikes.complete && vfx.iceSpikes.naturalWidth) {
            const sc = 0.86;
            ctx.drawImage(vfx.iceSpikes, z.frame * 264, 0, 264, 112, Math.round(z.x - 132 * sc), Math.round(z.y - 96 * sc), Math.round(264 * sc), Math.round(112 * sc));
          }
        },
      });
    }

    for (const m of state.meteors || []) {
      queue.push({
        y: m.y - 2,
        fn() {
          const mx0 = Math.round(m.x), my0 = Math.round(m.y);
          const prog = m.warnTimer > 0 ? (1 - m.warnTimer / Math.max(0.1, m.maxWarn)) : 1;
          const rx = m.radius, ry = Math.round(m.radius * 0.34);
          ctx.save();
          ctx.fillStyle = 'rgba(255, 72, 48, 0.16)';
          ctx.beginPath(); ctx.ellipse(mx0, my0, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = 'rgba(255, 130, 56, 0.28)';
          ctx.beginPath(); ctx.ellipse(mx0, my0, Math.max(4, rx * prog), Math.max(2, ry * prog), 0, 0, Math.PI * 2); ctx.fill();
          ctx.strokeStyle = prog > 0.7 ? '#ffdf6b' : '#ff5238';
          ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.ellipse(mx0, my0, rx, ry, 0, 0, Math.PI * 2); ctx.stroke();
          ctx.fillStyle = '#ffdf6b';
          ctx.fillRect(mx0 - 4, my0 - 1, 8, 2); ctx.fillRect(mx0 - 1, my0 - 4, 2, 8);
          ctx.restore();
        },
      });
    }

    if (state.crate && state.crate.carrierId === null) {
      const cr = state.crate;
      queue.push({
        y: cr.y,
        fn() {
          const cx = Math.round(cr.x), cy = Math.round(cr.dropY);
          const falling = cr.dropY < cr.y - 2;
          const sway = falling ? Math.round(Math.sin(state.time * 4.5) * 6) : 0;
          ctx.fillStyle = 'rgba(10,20,30,0.24)'; ctx.fillRect(cx - 13, Math.round(cr.y) - 2, 26, 4);
          if (falling && props.supplyParachute.complete && props.supplyParachute.naturalWidth) {
            const sc = 0.46;
            const dw = Math.round(props.supplyParachute.naturalWidth * sc);
            const dh = Math.round(props.supplyParachute.naturalHeight * sc);
            ctx.drawImage(props.supplyParachute, cx + sway - Math.round(dw / 2), cy - dh + 3, dw, dh);
          } else if (props.supplyLanded.complete && props.supplyLanded.naturalWidth) {
            const sc = 0.46;
            const dw = Math.round(props.supplyLanded.naturalWidth * sc);
            const dh = Math.round(props.supplyLanded.naturalHeight * sc);
            ctx.drawImage(props.supplyLanded, cx - Math.round(dw / 2), cy - dh + 2, dw, dh);
            const bob = Math.round(Math.sin(state.time * 6) * 2.5);
            const py = cy - dh - 10 + bob;
            ctx.fillStyle = '#080d10';
            ctx.fillRect(cx - 5, py - 1, 10, 3); ctx.fillRect(cx - 3, py + 2, 6, 2); ctx.fillRect(cx - 1, py + 4, 2, 2);
            ctx.fillStyle = cr.rewardType === 'gold' ? '#ffe173' : '#7ae7ff';
            ctx.fillRect(cx - 4, py, 8, 2); ctx.fillRect(cx - 2, py + 2, 4, 2); ctx.fillRect(cx - 1, py + 4, 2, 1);
          }
        },
      });
    }

    for (const a of state.arrows) {
      if (!a.stuck) continue;
      queue.push({
        y: a.groundY,
        fn() {
          const im = a.side === 1 ? props.arrowEnemy : props.arrowPlayer;
          if (!im || !im.complete || !im.naturalWidth) return;
          ctx.save();
          ctx.globalAlpha = Math.min(1, a.stuckTimer);
          ctx.translate(Math.round(a.x), Math.round(a.y));
          ctx.rotate(a.angle);
          const sc = 0.42;
          ctx.drawImage(im, -Math.round(im.width * sc * 0.82), -Math.round(im.height * sc / 2), Math.round(im.width * sc), Math.round(im.height * sc));
          ctx.restore();
        },
      });
    }

    for (const c of state.corpses) {
      queue.push({ y: c.y, fn() { drawUnitSprite(c.type, c.side, 'die', c.frame, c.x, c.y, c.facing, Math.min(1, c.ttl)); } });
    }

    for (const u of state.units) {
      queue.push({
        y: u.y,
        fn() {
          const x = Math.round(u.x), y = Math.round(u.y);
          const sw = u.type === 'giant' ? 24 : 11;
          ctx.fillStyle = 'rgba(12, 26, 38, 0.28)'; ctx.fillRect(x - sw, y - 1, sw * 2, 4);
          if (state.selectedIds.has(u.id)) {
            ctx.strokeStyle = '#6ef2ff'; ctx.lineWidth = 2;
            ctx.beginPath(); ctx.ellipse(x, y + 1, sw + 6, 5, 0, 0, Math.PI * 2); ctx.stroke();
          }
          drawUnitSprite(u.type, u.side, u.action, u.frame, x, y, u.facing);
          if (u.slowTimer > 0) { ctx.fillStyle = '#9ad4ff'; ctx.fillRect(x - 6, y - 3, 12, 2); }
          if (state.crate && state.crate.carrierId === u.id && props.supplyLanded.complete && props.supplyLanded.naturalWidth) {
            const cy = y + UNIT_CLIPS[u.type].headY - 22 + Math.round(Math.sin(state.time * 7) * 2);
            ctx.drawImage(props.supplyLanded, x - 9, cy - 8, 18, 17);
          }
          drawHp(u, x, y - (u.type === 'giant' ? 114 : 62));
        },
      });
    }

    queue.sort((a, b) => a.y - b.y);
    for (const item of queue) item.fn();

    for (const a of state.arrows) {
      if (a.stuck) continue;
      const spd = Math.hypot(a.vx, a.vy) || 1;
      ctx.save();
      ctx.strokeStyle = a.side === 1 ? 'rgba(220, 38, 38, 0.45)' : 'rgba(13, 148, 136, 0.45)';
      ctx.lineWidth = 1.25;
      ctx.beginPath();
      ctx.moveTo(Math.round(a.x - (a.vx / spd) * 18), Math.round(a.y - (a.vy / spd) * 18));
      ctx.lineTo(Math.round(a.x), Math.round(a.y));
      ctx.stroke();
      ctx.restore();

      const im = a.side === 1 ? props.arrowEnemy : props.arrowPlayer;
      if (im && im.complete && im.naturalWidth) {
        ctx.save();
        ctx.translate(Math.round(a.x), Math.round(a.y));
        ctx.rotate(a.angle);
        const sc = 0.42;
        ctx.drawImage(im, -Math.round(im.width * sc / 2), -Math.round(im.height * sc / 2), Math.round(im.width * sc), Math.round(im.height * sc));
        ctx.restore();
      }
    }

    for (const p of state.spears) {
      const im = p.side === 1 ? props.spearEnemy : props.spearPlayer;
      if (im && im.complete && im.naturalWidth) {
        ctx.save();
        ctx.translate(Math.round(p.x), Math.round(p.y));
        if (p.dir < 0) ctx.scale(-1, 1);
        const sc = 0.58;
        ctx.drawImage(im, -Math.round(im.width * sc / 2), -Math.round(im.height * sc / 2), Math.round(im.width * sc), Math.round(im.height * sc));
        ctx.restore();
      }
    }

    for (const sp of state.sparks) {
      const sx0 = Math.round(sp.x), sy0 = Math.round(sp.y);
      if (sp.kind === 'flash') {
        ctx.fillStyle = sp.color || '#fffce0';
        ctx.fillRect(sx0 - 5, sy0 - 1, 10, 2); ctx.fillRect(sx0 - 1, sy0 - 5, 2, 10);
      } else {
        const sz = sp.size || 2;
        ctx.fillStyle = '#0b0f17'; ctx.fillRect(sx0 - 1, sy0 - 1, sz + 2, sz + 2);
        ctx.fillStyle = sp.color || '#ffd54a'; ctx.fillRect(sx0, sy0, sz, sz);
      }
    }

    if (vfx.mageFireball.complete && vfx.mageFireball.naturalWidth) {
      for (const f of state.fireballs) {
        const col = f.frame % 4, row = Math.floor(f.frame / 4);
        ctx.save(); ctx.translate(Math.round(f.x), Math.round(f.y));
        if (f.vx < 0) ctx.scale(-1, 1);
        ctx.drawImage(vfx.mageFireball, col * 136, row * 56, 136, 56, -112, -28, 136, 56);
        ctx.restore();
      }
    }
    if (vfx.mageExplosion.complete && vfx.mageExplosion.naturalWidth) {
      for (const e of state.mageExplosions) {
        const col = e.frame % 11, row = Math.floor(e.frame / 11);
        const sc = 0.68;
        ctx.drawImage(vfx.mageExplosion, col * 300, row * 240, 300, 240, Math.round(e.x - 150 * sc), Math.round(e.y - 196 * sc), Math.round(300 * sc), Math.round(240 * sc));
      }
    }
    if (vfx.mushroom.complete && vfx.mushroom.naturalWidth) {
      for (const m of state.mushrooms) {
        const sc = 0.72;
        ctx.drawImage(vfx.mushroom, m.frame * 360, 0, 360, 280, Math.round(m.x - 180 * sc), Math.round(m.y - 250 * sc), Math.round(360 * sc), Math.round(280 * sc));
      }
    }
    if (vfx.lightning.complete && vfx.lightning.naturalWidth) {
      for (const lt of state.lightnings) {
        const sc = 1.04;
        ctx.drawImage(vfx.lightning, lt.frame * 240, 0, 240, 264, Math.round(lt.x - 120 * sc), Math.round(lt.y - 236 * sc), Math.round(240 * sc), Math.round(264 * sc));
      }
    }
    if (vfx.chestOpen.complete && vfx.chestOpen.naturalWidth) {
      for (const cb of state.chestBursts) {
        const sc = 1.05;
        ctx.drawImage(vfx.chestOpen, cb.frame * 176, 0, 176, 112, Math.round(cb.x - 88 * sc), Math.round(cb.y - 94 * sc), Math.round(176 * sc), Math.round(112 * sc));
      }
    }

    // Falling Meteor Fireballs streaking diagonally from sky to ground impact!
    for (const m of state.meteors || []) {
      if (m.warnTimer > 0) continue;
      const t = Math.min(1, m.fallT);
      const curX = m.x - 140 * (1 - t);
      const curY = m.y - 250 * (1 - t);
      ctx.save();
      ctx.strokeStyle = 'rgba(255, 92, 42, 0.88)';
      ctx.lineWidth = 9;
      ctx.beginPath();
      ctx.moveTo(Math.round(curX - 42), Math.round(curY - 74));
      ctx.lineTo(Math.round(curX), Math.round(curY));
      ctx.stroke();
      ctx.strokeStyle = '#ffdf6b';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(Math.round(curX - 24), Math.round(curY - 42));
      ctx.lineTo(Math.round(curX), Math.round(curY));
      ctx.stroke();
      ctx.fillStyle = '#2d1216';
      ctx.beginPath(); ctx.arc(Math.round(curX), Math.round(curY), 11, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#ff6b2b';
      ctx.beginPath(); ctx.arc(Math.round(curX) + 1, Math.round(curY) + 1, 8, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#fff5b8';
      ctx.beginPath(); ctx.arc(Math.round(curX) + 2, Math.round(curY) + 2, 4, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }

    if (state.armedSpell) {
      const bounds = sim.getSpellXBounds(0);
      ctx.save();
      ctx.strokeStyle = 'rgba(110, 242, 255, 0.65)';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(Math.round(bounds.maxX), GROUND_TOP - 10);
      ctx.lineTo(Math.round(bounds.maxX), GROUND_BOT + 4);
      ctx.stroke();
      ctx.restore();

      if (mouseView.inside) {
        const wx = mouseView.x + camX;
        const wy = Math.max(GROUND_TOP + 8, Math.min(GROUND_BOT - 6, mouseView.y));
        const sp = SPELLS[state.armedSpell];
        const col = wx > bounds.maxX + 8 ? '#ff5d4d' : sp.color;
        ctx.save();
        ctx.strokeStyle = col; ctx.fillStyle = col; ctx.globalAlpha = 0.16;
        ctx.beginPath(); ctx.ellipse(Math.round(wx), Math.round(wy), sp.radius, Math.round(sp.radius * 0.36), 0, 0, Math.PI * 2); ctx.fill();
        ctx.globalAlpha = 0.92; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillRect(Math.round(wx) - 1, Math.round(wy) - 8, 2, 16);
        ctx.fillRect(Math.round(wx) - 8, Math.round(wy) - 1, 16, 2);
        ctx.restore();
      }
    } else if (mouseView.inside && state.microOrderMode) {
      const wx = mouseView.x + camX;
      const wy = Math.max(GROUND_TOP + 8, Math.min(GROUND_BOT - 6, mouseView.y));
      const col = state.microOrderMode === 'attack' ? '#ff6b5e' : '#81c8cb';
      ctx.save();
      ctx.strokeStyle = col; ctx.fillStyle = col; ctx.globalAlpha = 0.16;
      ctx.beginPath(); ctx.ellipse(Math.round(wx), Math.round(wy), 28, 10, 0, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 0.92; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillRect(Math.round(wx) - 1, Math.round(wy) - 8, 2, 16);
      ctx.fillRect(Math.round(wx) - 8, Math.round(wy) - 1, 16, 2);
      ctx.restore();
    }

    ctx.font = 'bold 11px monospace'; ctx.textAlign = 'center';
    for (const p of state.popups) {
      ctx.fillStyle = '#090d12'; ctx.fillText(p.text, Math.round(p.x) + 1, Math.round(p.y) + 1);
      ctx.fillStyle = p.color; ctx.fillText(p.text, Math.round(p.x), Math.round(p.y));
    }

    ctx.restore(); // end world transform

    // Ambient biome weather particles (petals / dust / snow / mana / embers)
    ctx.fillStyle = mapCfg.particleColor || 'rgba(232, 250, 255, 0.72)';
    for (const sf of state.snowflakes) ctx.fillRect(Math.round(sf.x), Math.round(sf.y), sf.sz, sf.sz);

    // Surging Wind Event visual gusts sweeping across screen!
    if (state.activeEvent && state.activeEvent.type === 'wind') {
      ctx.save();
      for (let i = 0; i < 18; i++) {
        const speed = 420 + (i % 4) * 110;
        const len = 36 + (i % 5) * 16;
        const gx = ((state.time * speed + i * 97) % (VIEW_W + len)) - len;
        const gy = 86 + ((i * 39) % (VIEW_H - 110));
        ctx.fillStyle = i % 3 === 0 ? 'rgba(180, 252, 255, 0.42)' : 'rgba(110, 242, 255, 0.24)';
        ctx.fillRect(Math.round(gx), Math.round(gy), len, i % 4 === 0 ? 2 : 1);
      }
      ctx.restore();
    }

    // Active Battlefield Event / Warning Banner (y = 46, cleanly above toast!)
    const evBar = state.eventWarning || state.activeEvent;
    if (evBar) {
      ctx.save();
      ctx.font = 'bold 10px monospace';
      const secTxt = `${Math.ceil(Math.max(0, evBar.timer))}s`;
      const label = state.eventWarning ? `⚠ ${evBar.title} (${secTxt})` : `✦ ${evBar.title} · ${secTxt}`;
      const tw = Math.min(VIEW_W - 24, ctx.measureText(label).width + 20);
      const bx = Math.round((VIEW_W - tw) / 2);
      ctx.fillStyle = 'rgba(10, 14, 22, 0.88)'; ctx.fillRect(bx, 44, tw, 18);
      if (state.activeEvent && state.activeEvent.maxTimer > 0) {
        const frac = Math.max(0, Math.min(1, state.activeEvent.timer / state.activeEvent.maxTimer));
        ctx.fillStyle = evBar.color;
        ctx.fillRect(bx + 1, 60, Math.round((tw - 2) * frac), 2);
      }
      ctx.strokeStyle = evBar.color; ctx.lineWidth = 1; ctx.strokeRect(bx, 44, tw, 18);
      ctx.fillStyle = evBar.color; ctx.textAlign = 'center';
      ctx.fillText(label, VIEW_W / 2, 56);
      ctx.restore();
    }

    if (dragBox) {
      const rx = Math.min(dragBox.sx, dragBox.ex), ry = Math.min(dragBox.sy, dragBox.ey);
      const rw = Math.abs(dragBox.ex - dragBox.sx), rh = Math.abs(dragBox.ey - dragBox.sy);
      ctx.save();
      ctx.fillStyle = 'rgba(110, 242, 255, 0.16)'; ctx.fillRect(rx, ry, rw, rh);
      ctx.strokeStyle = '#6ef2ff'; ctx.lineWidth = 1.5; ctx.strokeRect(rx, ry, rw, rh);
      ctx.restore();
    }

    if (state.toast && state.toast.life > 0) {
      ctx.save();
      ctx.font = 'bold 11px monospace';
      const tw = Math.min(VIEW_W - 24, ctx.measureText(state.toast.text).width + 20);
      const bx = Math.round((VIEW_W - tw) / 2);
      ctx.fillStyle = 'rgba(11, 18, 26, 0.88)'; ctx.fillRect(bx, 66, tw, 20);
      ctx.strokeStyle = state.toast.color; ctx.lineWidth = 1; ctx.strokeRect(bx, 66, tw, 20);
      ctx.fillStyle = state.toast.color; ctx.textAlign = 'center';
      ctx.fillText(state.toast.text, VIEW_W / 2, 79);
      ctx.restore();
    }

    ctx.restore(); // end shake + scale

    if (mctx && minimapCanvas) {
      const mw = minimapCanvas.width, mh = minimapCanvas.height;
      mctx.imageSmoothingEnabled = false;
      mctx.fillStyle = '#0f1821'; mctx.fillRect(0, 0, mw, mh);
      mctx.fillStyle = 'rgba(110, 242, 255, 0.16)'; mctx.fillRect(0, 0, Math.round((SAFE_L / WORLD_W) * mw), mh);
      mctx.fillStyle = 'rgba(255, 107, 94, 0.16)'; mctx.fillRect(Math.round((SAFE_R / WORLD_W) * mw), 0, mw, mh);
      mctx.fillStyle = 'rgba(232, 186, 102, 0.10)'; mctx.fillRect(Math.round((ATK_L / WORLD_W) * mw), 0, Math.round(((ATK_R - ATK_L) / WORLD_W) * mw), mh);
      mctx.fillStyle = '#203242'; mctx.fillRect(0, mh * 0.58, mw, mh * 0.42);
      mctx.fillStyle = '#f2c144';
      for (const m of state.mines) mctx.fillRect(Math.round((m.x / WORLD_W) * mw) - 1, mh - 7, 3, 3);
      mctx.fillStyle = '#81c8cb'; mctx.fillRect(Math.round((STATUE_L / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      mctx.fillStyle = '#e99981'; mctx.fillRect(Math.round((STATUE_R / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      if (state.crate) { mctx.fillStyle = '#ffe173'; mctx.fillRect(Math.round((state.crate.x / WORLD_W) * mw) - 2, 3, 5, 5); }
      for (const m of state.meteors || []) {
        mctx.fillStyle = '#ff6b4a';
        mctx.fillRect(Math.round((m.x / WORLD_W) * mw) - 1, 4, 3, 3);
      }
      for (const u of state.units) {
        if (u.x < 0 || u.x > WORLD_W) continue;
        mctx.fillStyle = state.selectedIds.has(u.id) ? '#ffffff' : (u.side === 0 ? '#72e3ea' : (u.side === 2 ? '#e855d0' : '#ff6859'));
        const h = u.type === 'giant' ? 10 : 6;
        mctx.fillRect(Math.round((u.x / WORLD_W) * mw) - 1, Math.round(mh * 0.58 - h), u.type === 'giant' ? 3 : 2, h);
      }
      mctx.strokeStyle = '#e8ba66'; mctx.lineWidth = 2;
      mctx.strokeRect(Math.round((camX / WORLD_W) * mw) + 1, 1, Math.round((VIEW_W / WORLD_W) * mw) - 2, mh - 2);
    }
  }

  function getViewCoords(e) {
    const r = canvas.getBoundingClientRect();
    return { x: ((e.clientX - r.left) / r.width) * VIEW_W, y: ((e.clientY - r.top) / r.height) * VIEW_H };
  }

  canvas.addEventListener('contextmenu', e => {
    e.preventDefault();
    const st = sim.state;
    if (st.armedSpell || st.microOrderMode) { st.armedSpell = null; st.microOrderMode = null; updateCursor(); sim.notifyHud(); }
    else if (st.selectedIds.size > 0) { sim.clearSelection(); updateCursor(); }
  });

  canvas.addEventListener('mousedown', e => {
    if (backdropMode || e.button !== 0) return;
    const st = sim.state;
    const pt = getViewCoords(e);
    const wx = pt.x + camX, wy = pt.y;
    if (st.armedSpell) { sim.castSpellAt(st.armedSpell, wx, wy, 0, false); updateCursor(); return; }
    if (st.microOrderMode) { sim.commitMicroOrder(wx, wy); updateCursor(); return; }
    if (st.microMode) { dragBox = { sx: pt.x, sy: pt.y, ex: pt.x, ey: pt.y, shift: e.shiftKey }; return; }
    draggingCam = true; dragStartX = e.clientX; camStartX = targetCamX; canvas.style.cursor = 'grabbing';
  });

  window.addEventListener('mousemove', e => {
    const pt = getViewCoords(e);
    mouseView = { x: pt.x, y: pt.y, inside: pt.x >= 0 && pt.x <= VIEW_W && pt.y >= 0 && pt.y <= VIEW_H };
    if (dragBox) { dragBox.ex = pt.x; dragBox.ey = pt.y; return; }
    if (!draggingCam) return;
    const dx = (e.clientX - dragStartX) * (VIEW_W / canvas.getBoundingClientRect().width);
    targetCamX = camStartX - dx;
  });

  window.addEventListener('mouseup', () => {
    const st = sim.state;
    if (dragBox) {
      const rx0 = Math.min(dragBox.sx, dragBox.ex) + camX, rx1 = Math.max(dragBox.sx, dragBox.ex) + camX;
      const ry0 = Math.min(dragBox.sy, dragBox.ey), ry1 = Math.max(dragBox.sy, dragBox.ey);
      const isClick = (rx1 - rx0 < 8 && ry1 - ry0 < 8);
      if (!dragBox.shift) sim.clearSelection();
      if (isClick) {
        const hit = st.units
          .filter(u => u.side === 0 && u.hp > 0 && Math.abs(u.x - rx0) <= 22 && Math.abs(u.y - 24 - ry0) <= 34)
          .sort((a, b) => Math.hypot(a.x - rx0, a.y - 24 - ry0) - Math.hypot(b.x - rx0, b.y - 24 - ry0))[0];
        if (hit) st.selectedIds.add(hit.id);
      } else {
        for (const u of st.units) {
          if (u.side === 0 && u.hp > 0 && u.x >= rx0 - 10 && u.x <= rx1 + 10 && (u.y - 20) >= ry0 - 16 && (u.y - 20) <= ry1 + 24) {
            st.selectedIds.add(u.id);
          }
        }
      }
      dragBox = null; sim.notifyHud(); return;
    }
    if (draggingCam) { draggingCam = false; updateCursor(); }
  });

  if (minimapCanvas) {
    const panMini = e => {
      const r = minimapCanvas.getBoundingClientRect();
      targetCamX = ((e.clientX - r.left) / r.width) * WORLD_W - VIEW_W / 2;
    };
    let miniDrag = false;
    minimapCanvas.addEventListener('mousedown', e => { miniDrag = true; panMini(e); });
    window.addEventListener('mousemove', e => { if (miniDrag) panMini(e); });
    window.addEventListener('mouseup', () => { miniDrag = false; });
  }

  window.addEventListener('keydown', e => {
    if (backdropMode) return;
    if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)) {
      keys.clear();
      return;
    }
    const k = e.key.toLowerCase();
    keys.add(k);
    const st = sim.state;
    if (k === 'escape') {
      if (st.armedSpell || st.microOrderMode) { st.armedSpell = null; st.microOrderMode = null; updateCursor(); sim.notifyHud(); }
      else if (st.selectedIds.size > 0 || st.microMode) { sim.toggleMicroMode(false); updateCursor(); }
      return;
    }
    if (k === '1') sim.spawn('miner', 0);
    else if (k === '2') sim.spawn('sword', 0);
    else if (k === '3') sim.spawn('archer', 0);
    else if (k === '4') sim.spawn('sparta', 0);
    else if (k === '5') sim.spawn('mage', 0);
    else if (k === '6') sim.spawn('giant', 0);
    else if (k === 'w') sim.setOrder('retreat');
    else if (k === 'q') sim.setOrder('defend');
    else if (k === 'e') sim.setOrder('attack');
    else if (k === 'c') { sim.toggleMicroMode(); updateCursor(); }
    else if (k === 'z') { sim.armSpell('shield'); updateCursor(); }
    else if (k === 'g') { sim.armSpell('statueShield'); updateCursor(); }
    else if (k === 'x') { sim.armSpell('slow'); updateCursor(); }
    else if (k === 'v') { sim.armSpell('lightning'); updateCursor(); }
    else if (k === 'b') { sim.armSpell('explosion'); updateCursor(); }
    else if (k === ' ') { e.preventDefault(); sim.togglePause(); }
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));

  updateCursor();
  return { render, updateCursor, resetCamera, setPacks, setBackdropMode, setMap };
}
