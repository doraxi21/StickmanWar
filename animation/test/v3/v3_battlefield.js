// Stickfront v3 — Full Gameplay Prototype on Wide Hi-Bit Frost Battlefield (1920x360)
// Features:
//  - Symmetric 3-zone map per side: Safe [0..210] | Defense [210..560, Statue@385] | Attack [560..960] | 0 | Mirror
//  - 4 staggered gold mines/side (1 Safe, 1 Def/Atk border, 2 Attack), 1 starting miner, max 4 miners
//  - Economy: +50/s base + 100/s per mining miner + Bot anti-snowball Comeback Boost (+200/s for 5s)
//  - Unit Power Scores + Stage 1-5 Bot templates + 4-Tier HP% AI (75-100 / 50-75 / 25-50 / 0-25%)
//  - Safe-zone ranged shelter firing, staged sortie (melee -> ranged -> miners), miner auto-retreat
//  - Individual/Group Micro-Control mode ([C], drag-box/click selection ring, sub-orders under Global Order)
//  - 4 Directional Purchasable & Stockpilable Support Spells (Shield, Slow, Lightning, Explosion - no Fireball)
//  - 30s Supply Drop ("Thính") capture & return-to-statue-center event (+1000 gold or +2 free spells)
//  - Distinct Bot visual identity: crimson warband tint + horned/spiked pixel accessories + obsidian enemy statue

window.createV3Battlefield = function createV3Battlefield({ canvas, minimapCanvas, onHudUpdate }) {
  const ctx = canvas.getContext('2d');
  const mctx = minimapCanvas ? minimapCanvas.getContext('2d') : null;

  const VIEW_W = 640;
  const VIEW_H = 360;
  const WORLD_W = 1920;
  const CENTER_X = 960;
  const GROUND_TOP = 224;
  const GROUND_BOT = 346;

  // Symmetric 3 zones per side: Safe | Defense (Statue centered) | Attack | 0 | Attack | Defense | Safe
  const SAFE_L = 210;
  const DEF_L = 560;
  const STATUE_L = 385;
  const DEF_R = 1360;
  const SAFE_R = 1710;
  const STATUE_R = 1535;
  const MAX_STATUE_HP = 2400;
  const MAX_MINERS = 4;
  const MAX_POP = 40;

  // 4 staggered mines per side: 1 in Safe, 1 at Def/Atk border, 2 staggered in Attack
  const MINES = [
    { side: 0, zone: 'safe',   x: 128,  y: 256 },
    { side: 0, zone: 'border', x: 520,  y: 314 },
    { side: 0, zone: 'attack', x: 645,  y: 254 },
    { side: 0, zone: 'attack', x: 775,  y: 318 },
    { side: 1, zone: 'safe',   x: 1792, y: 256 },
    { side: 1, zone: 'border', x: 1400, y: 314 },
    { side: 1, zone: 'attack', x: 1275, y: 254 },
    { side: 1, zone: 'attack', x: 1145, y: 318 },
  ];

  // Unit specs with Power Score (điểm sức mạnh tổng)
  const SPECS = {
    miner:  { name: 'Thợ mỏ',    cost: 150,  hp: 80,   speed: 46, range: 16,  dmg: 0,  power: 0,  ranged: false, moveAct: 'walk', cdTrain: 0.6 },
    sword:  { name: 'Kiếm sĩ',   cost: 125,  hp: 150,  speed: 76, range: 28,  dmg: 20, power: 10, ranged: false, moveAct: 'run',  cdTrain: 0.5 },
    archer: { name: 'Cung thủ',  cost: 300,  hp: 90,   speed: 56, range: 210, dmg: 17, power: 16, ranged: true,  moveAct: 'run',  cdTrain: 0.8 },
    sparta: { name: 'Giáo khiên',cost: 500,  hp: 310,  speed: 54, range: 36,  dmg: 26, power: 28, ranged: false, moveAct: 'run',  cdTrain: 1.0 },
    mage:   { name: 'Pháp sư',   cost: 1200, hp: 115,  speed: 48, range: 245, dmg: 44, power: 45, ranged: true,  moveAct: 'fly',  cdTrain: 1.4 },
    giant:  { name: 'Khổng lồ',  cost: 1500, hp: 960,  speed: 33, range: 50,  dmg: 70, power: 75, ranged: false, moveAct: 'walk', cdTrain: 1.8 },
  };

  // 4 Directional Purchasable & Stockpilable Support Spells (NO Fireball!)
  const SPELLS = {
    shield:    { name: 'Tạo Khiên',  cost: 250, radius: 74, color: '#6ef2ff', key: 'Z', desc: '+120 Giáp hấp thụ (6s)' },
    slow:      { name: 'Làm Chậm',   cost: 200, radius: 86, color: '#78b4ff', key: 'X', desc: 'Giảm 50% tốc đánh/chạy địch (5s)' },
    lightning: { name: 'Sét Đánh',   cost: 350, radius: 56, color: '#fff380', key: 'V', desc: '95 sát thương + choáng 0.85s' },
    explosion: { name: 'Vụ Nổ',      cost: 500, radius: 98, color: '#ff8a3d', key: 'B', desc: '125 sát thương diện rộng pixelfx' },
  };

  // Campaign Stage 1-5 Bot Doctrine (1 signature unit + 1 core ratio + 1 random flex + starting gold edge)
  const STAGES = {
    1: { title: 'MÀN 1 · KIẾM SĨ',    focus: 'sword',  botBonusGold: 100, ratio: { sword: 4, archer: 2, sparta: 1 }, flex: ['archer', 'sparta'] },
    2: { title: 'MÀN 2 · CUNG THỦ',   focus: 'archer', botBonusGold: 250, ratio: { sword: 3, archer: 4, sparta: 1 }, flex: ['sparta', 'sword'] },
    3: { title: 'MÀN 3 · GIÁO KHIÊN', focus: 'sparta', botBonusGold: 400, ratio: { sparta: 2, sword: 2, archer: 4 }, flex: ['mage', 'sword'] },
    4: { title: 'MÀN 4 · PHÁP SƯ',    focus: 'mage',   botBonusGold: 600, ratio: { sparta: 2, sword: 2, archer: 3, mage: 2 }, flex: ['giant', 'sparta'] },
    5: { title: 'MÀN 5 · KHỔNG LỒ',   focus: 'giant',  botBonusGold: 850, ratio: { sparta: 2, archer: 3, mage: 1, giant: 2 }, flex: ['sword', 'mage'] },
  };

  function loadImg(src, onLoad) {
    const im = new Image();
    if (onLoad) im.onload = () => onLoad(im);
    im.src = src;
    return im;
  }

  // Crimson-obsidian warband tint for Bot sprites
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
        if (r < 48 && gr < 54 && b < 68) {
          d[i] = Math.min(255, r + 92);
          d[i + 1] = Math.max(0, Math.round(gr * 0.38));
          d[i + 2] = Math.max(0, Math.round(b * 0.42));
        } else if (gr > r + 15 && gr > b + 5) {
          // Shift emerald archer hood -> tarnished bronze-crimson
          d[i] = Math.min(255, Math.round(gr * 1.15 + 18));
          d[i + 1] = Math.round(r * 0.65 + 22);
          d[i + 2] = Math.round(b * 0.50);
        } else {
          d[i] = Math.min(255, Math.round(r * 1.10 + 14));
          d[i + 1] = Math.round(gr * 0.82);
          d[i + 2] = Math.round(b * 0.78);
        }
      }
      g.putImageData(id, 0, 0);
      return c;
    } catch {
      return srcImg;
    }
  }

  // Obsidian-crimson stone tint for Bot Statue
  function makeEnemyStatueTint(srcImg) {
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
        if (r > 30) {
          d[i] = Math.min(255, Math.round(r * 0.88 + 18));
          d[i + 1] = Math.round(gr * 0.56);
          d[i + 2] = Math.round(b * 0.58);
        }
      }
      g.putImageData(id, 0, 0);
      return c;
    } catch {
      return srcImg;
    }
  }

  const mapLayers = {
    sky: loadImg('./map_frost_wide/layer_sky_moon.png'),
    mtns: loadImg('./map_frost_wide/layer_mountains_1280.png'),
    trees: loadImg('./map_frost_wide/layer_trees_1600.png'),
    ground: loadImg('./map_frost_wide/layer_ground_1920.png'),
  };

  let enemyStatueCanvas = null;
  const props = {
    mineBase: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_base.png'),
    mineGlint: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_glint.png'),
    statue: loadImg('./props/statue_default.png', im => { enemyStatueCanvas = makeEnemyStatueTint(im); }),
    arrow: loadImg('./archer/items/arrow.png'),
    spear: loadImg('./sparta/items/spear.png'),
  };

  const UNIT_CLIPS = {
    miner: {
      cell: [192, 160], anchor: [84, 142], scale: 0.66, headY: -42,
      actions: {
        idle: { frames: 6,  fps: 10, loop: true },
        walk: { frames: 10, fps: 14, loop: true },
        mine: { frames: 10, fps: 14, loop: true },
        die:  { frames: 8,  fps: 12, loop: false },
      },
    },
    sword: {
      cell: [192, 160], anchor: [84, 142], scale: 0.68, headY: -47,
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
      cell: [192, 160], anchor: [84, 142], scale: 0.68, headY: -47,
      actions: {
        idle:   { frames: 8,  fps: 10, loop: true },
        run:    { frames: 10, fps: 15, loop: true },
        attack: { frames: 10, fps: 16, loop: false },
        die:    { frames: 8,  fps: 12, loop: false },
      },
    },
    sparta: {
      cell: [192, 160], anchor: [84, 142], scale: 0.72, headY: -53,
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
      cell: [192, 160], anchor: [84, 142], scale: 0.70, headY: -50,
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
      cell: [288, 240], anchor: [114, 214], scale: 0.76, headY: -94,
      actions: {
        idle:  { frames: 6,  fps: 8,  loop: true },
        walk:  { frames: 10, fps: 10, loop: true },
        smash: { frames: 10, fps: 14, loop: false },
        stomp: { frames: 10, fps: 14, loop: false },
        die:   { frames: 10, fps: 11, loop: false },
      },
    },
  };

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

  let state = null;
  let currentStage = 3; // Default Stage 3 showcases Sword + Archer + Sparta + Mage/Giant unlockable!
  let camX = 0;
  let targetCamX = 0;
  let draggingCam = false;
  let dragStartX = 0;
  let camStartX = 0;
  let dragBox = null; // { sx, sy, ex, ey } in world/view coordinates when microMode is active
  let mouseView = { x: VIEW_W / 2, y: 280, inside: false };
  let shake = 0;

  function reset(stageNum = currentStage) {
    currentStage = Math.max(1, Math.min(5, stageNum));
    const stg = STAGES[currentStage];
    const flexPick = stg.flex[Math.floor(Math.random() * stg.flex.length)];
    state = {
      stage: currentStage,
      stageTitle: stg.title,
      botFlexUnit: flexPick,
      time: 0,
      paused: false,
      winner: null, // 0 = Player, 1 = Bot
      gold: 500,
      enemyGold: 500 + stg.botBonusGold,
      hp: [MAX_STATUE_HP, MAX_STATUE_HP],
      hpMilestones: [[0.75, 0.5, 0.25], [0.75, 0.5, 0.25]],
      order: 'defend',
      enemyOrder: 'defend',
      botPhase: 1, // 1: 75-100%, 2: 50-75%, 3: 25-50%, 4: 0-25%
      botComebackTimer: 0,
      botComebackCd: 0,
      botDecisionTimer: 1.5,
      botTrainTimer: 1.2,
      botSpellTimer: 4.5,
      trainCd: 0,
      nextId: 1,
      units: [],
      corpses: [],
      fireballs: [],     // Mage projectiles ONLY
      explosions: [],    // pixelfx explosions (Mage AOE & Explosion spell)
      projectiles: [],   // Archer arrows & Spartan thrown spears
      lightnings: [],    // Sky lightning bolts
      slowZones: [],     // Frost slow fields
      popups: [],
      sparks: [],
      toast: { text: `${stg.title} — 1 Thợ khởi đầu · Tối đa 4 Thợ · Thính mỗi 30s`, color: '#81c8cb', life: 4.2 },

      // Stockpilable Directional Spells
      spells: { shield: 0, slow: 0, lightning: 0, explosion: 0 },
      botSpells: { shield: 0, slow: 0, lightning: 0, explosion: 0 },
      armedSpell: null, // 'shield' | 'slow' | 'lightning' | 'explosion' | null

      // Individual / Group Micro-Control Mode
      microMode: false,
      microOrderMode: null, // 'attack' | 'defend' | null
      selectedIds: new Set(),

      // 30-Second Supply Drop ("Thính") Event
      crateTimer: 30.0,
      crate: null, // { x, y, dropY, rewardType: 'gold'|'spells', carrierId: null|id }
    };

    // Exact spec start: 1 default miner per side (at Safe Zone mine #0) + 1 vanguard sword to preview combat readiness
    spawn('miner', 0, 84, 256, true);
    spawn('miner', 1, 1836, 256, true);

    camX = 110;
    targetCamX = 110;
    notifyHud();
  }

  function setToast(text, color = '#e8ba66', life = 3.2) {
    state.toast = { text, color, life };
  }

  function getPower(side) {
    let p = 0;
    for (const u of state.units) {
      if (u.side === side && u.hp > 0) p += SPECS[u.type].power;
    }
    return p;
  }

  function countMiners(side) {
    return state.units.filter(u => u.side === side && u.type === 'miner' && u.hp > 0).length;
  }

  function countPop(side) {
    return state.units.filter(u => u.side === side && u.hp > 0).length;
  }

  function spawn(type, side, cx, cy, free = false) {
    const spec = SPECS[type];
    if (!spec || state.winner !== null) return false;
    if (type === 'miner' && countMiners(side) >= MAX_MINERS) {
      if (side === 0 && !free) setToast('Đã đạt tối đa 4 Thợ mỏ (4/4)!', '#e99981', 2.0);
      return false;
    }
    if (countPop(side) >= MAX_POP) return false;

    if (!free) {
      if (side === 0) {
        if (state.gold < spec.cost) return false;
        state.gold -= spec.cost;
      } else {
        if (state.enemyGold < spec.cost) return false;
        state.enemyGold -= spec.cost;
      }
    }

    const id = state.nextId++;
    // New recruits emerge from Safe Zone / Statue side
    const x = cx !== undefined ? cx : (side === 0 ? 158 + (id % 4) * 10 : WORLD_W - 158 - (id % 4) * 10);
    const y = cy !== undefined ? cy : (GROUND_TOP + 20 + ((id * 37) % (GROUND_BOT - GROUND_TOP - 32)));
    const mineIdx = type === 'miner'
      ? MINES.findIndex((m, idx) => m.side === side && !state.units.some(u => u.hp > 0 && u.mine === idx))
      : -1;

    state.units.push({
      id, side, type, x, y,
      hp: spec.hp, maxHp: spec.hp,
      shieldHp: 0, shieldTimer: 0,
      slowTimer: 0, stunTimer: 0,
      facing: side === 0 ? 1 : -1,
      action: 'idle',
      frame: 0,
      animAcc: 0,
      cd: 0.3 + Math.random() * 0.3,
      specialCd: 2.0 + Math.random() * 2.0,
      blockCd: 0,
      swordBlockCd: 0,
      actionLock: 0,
      hitDealt: false,
      leapTargetX: x,
      // Sparta 3-state spear: 0=Held, 1=Stowed, 2=Thrown
      spearState: 0,
      mine: mineIdx,
      // Micro-control individual/group override (subordinate to Global Order!)
      microOrder: null, // { type: 'attack'|'defend'|'mine', x, y }
      botRole: 'main',  // 'main' | 'scout' | 'guard'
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

  // Global Order (HIGHEST priority — clears conflicting micro orders; Retreat clears all micro!)
  function setOrder(ord) {
    if (!['retreat', 'defend', 'attack'].includes(ord)) return;
    state.order = ord;
    state.microOrderMode = null;
    for (const u of state.units) {
      if (u.side !== 0) continue;
      if (ord === 'retreat') {
        u.microOrder = null;
      } else if (u.microOrder && u.microOrder.type !== 'mine' && u.microOrder.type !== ord) {
        u.microOrder = null;
      }
    }
    if (ord === 'retreat') state.selectedIds.clear();
    notifyHud();
  }

  function toggleMicroMode(forceVal) {
    state.microMode = forceVal !== undefined ? !!forceVal : !state.microMode;
    state.armedSpell = null;
    state.microOrderMode = null;
    if (!state.microMode) clearSelection();
    updateCursor();
    notifyHud();
  }

  function clearSelection() {
    for (const u of state.units) {
      if (u.side === 0 && u.microOrder && u.microOrder.type === 'mine') {
        // Spec: releasing micro selection on a forced miner immediately reverts it to auto-retreat!
        u.microOrder = null;
      }
    }
    state.selectedIds.clear();
    state.microOrderMode = null;
    updateCursor();
    notifyHud();
  }

  function armMicroOrder(kind) {
    if (state.selectedIds.size === 0) {
      setToast('Hãy chọn ít nhất 1 quân trước khi ra lệnh riêng!', '#e99981', 2.0);
      return;
    }
    if (kind === 'mine') {
      let count = 0;
      for (const u of state.units) {
        if (u.side === 0 && state.selectedIds.has(u.id) && u.type === 'miner') {
          u.microOrder = { type: 'mine' };
          count++;
        }
      }
      setToast(count > 0 ? `Đã ép ${count} Thợ ở lại đào (giữ chọn để duy trì)!` : 'Không có Thợ mỏ trong nhóm đang chọn.', '#e8ba66', 2.4);
      state.microOrderMode = null;
      notifyHud();
      return;
    }
    // Check compatibility with Global Order (highest priority)
    if (state.order === 'retreat') {
      setToast('Đang RÚT toàn quân (ưu tiên cao nhất) — không thể ra lệnh riêng tiến ra!', '#e99981', 2.4);
      return;
    }
    state.microOrderMode = state.microOrderMode === kind ? null : kind;
    state.armedSpell = null;
    updateCursor();
    notifyHud();
  }

  // Support Spell Store (+ button buys & stockpiles; clicking card arms directional targeting)
  function buySpell(key, side = 0) {
    const sp = SPELLS[key];
    if (!sp || state.winner !== null) return false;
    if (side === 0) {
      if (state.gold < sp.cost) {
        setToast(`Thiếu vàng mua ${sp.name} (${sp.cost}◆)`, '#e99981', 1.8);
        return false;
      }
      state.gold -= sp.cost;
      state.spells[key]++;
      setToast(`Đã tích trữ ${sp.name} (x${state.spells[key]})`, sp.color, 1.8);
      notifyHud();
      return true;
    } else {
      if (state.enemyGold < sp.cost) return false;
      state.enemyGold -= sp.cost;
      state.botSpells[key]++;
      return true;
    }
  }

  function armSpell(key) {
    if (!SPELLS[key]) return;
    if (state.armedSpell === key) {
      state.armedSpell = null;
      updateCursor();
      notifyHud();
      return;
    }
    if (state.spells[key] <= 0) {
      setToast(`Chưa có ${SPELLS[key].name} — bấm dấu [+] để mua tích trữ!`, '#e99981', 2.2);
      return;
    }
    state.armedSpell = key;
    state.microOrderMode = null;
    updateCursor();
    notifyHud();
  }

  function castSpellAt(key, wx, wy, side = 0) {
    const sp = SPELLS[key];
    if (!sp) return false;
    const stock = side === 0 ? state.spells : state.botSpells;
    if (stock[key] <= 0) return false;
    stock[key]--;
    const tx = Math.max(40, Math.min(WORLD_W - 40, wx));
    const ty = Math.max(GROUND_TOP + 8, Math.min(GROUND_BOT - 6, wy || 286));

    if (key === 'shield') {
      let buffed = 0;
      for (const u of state.units) {
        if (u.side === side && u.hp > 0 && Math.hypot(u.x - tx, (u.y - ty) * 1.2) <= sp.radius) {
          u.shieldHp = Math.min(180, u.shieldHp + 120);
          u.shieldTimer = 6.0;
          buffed++;
        }
      }
      spawnSparkBurst(tx, ty - 22, 0, 10, ['#e6fdff', '#6ef2ff', '#81c8cb']);
      addPopup(tx, ty - 10, side === 0 ? `KHIÊN +${buffed}` : 'ĐỊCH TẠO KHIÊN', '#6ef2ff');
    } else if (key === 'slow') {
      state.slowZones.push({ side, x: tx, y: ty, radius: sp.radius, life: 5.0 });
      spawnSparkBurst(tx, ty - 16, 0, 10, ['#ffffff', '#9ad4ff', '#4b8fe8']);
      addPopup(tx, ty - 10, side === 0 ? 'BĂNG GIÁ -50%' : 'ĐỊCH LÀM CHẬM', '#78b4ff');
    } else if (key === 'lightning') {
      state.lightnings.push({ x: tx, y: ty, life: 0.38 });
      shake = Math.min(8, shake + 5.0);
      spawnSparkBurst(tx, ty - 16, 0, 12, ['#ffffff', '#fff380', '#70d8ff']);
      for (const u of state.units) {
        if (u.side !== side && u.hp > 0 && Math.hypot(u.x - tx, (u.y - ty) * 1.3) <= sp.radius) {
          damageUnit(u, 95, tx, true);
          u.stunTimer = Math.max(u.stunTimer, 0.85);
        }
      }
      damageStatueIfNear(1 - side, tx, sp.radius + 14, 70);
    } else if (key === 'explosion') {
      spawnExplosion(tx, ty, side, 125, sp.radius);
    }

    if (side === 0) {
      state.armedSpell = null;
      updateCursor();
      notifyHud();
    }
    return true;
  }

  function updateCursor() {
    if (state.armedSpell) canvas.style.cursor = 'crosshair';
    else if (state.microOrderMode) canvas.style.cursor = 'crosshair';
    else if (state.microMode) canvas.style.cursor = 'cell';
    else canvas.style.cursor = 'grab';
  }

  function togglePause() {
    state.paused = !state.paused;
    notifyHud();
  }

  function addPopup(x, y, text, color = '#ff4a3d') {
    state.popups.push({ x, y: y - 50, text, color, life: 0.78 });
  }

  function spawnSparkBurst(x, y, dir = 1, count = 6, palette = ['#fffce0', '#ffd54a', '#ff8e2b']) {
    state.sparks.push({ kind: 'flash', x, y, vx: 0, vy: 0, life: 0.13, maxLife: 0.13, color: palette[0] });
    for (let i = 0; i < count; i++) {
      const spread = (Math.random() - 0.5) * 2.1;
      const vx = (-dir * (22 + Math.random() * 52)) + spread * 36;
      const vy = -(36 + Math.random() * 62);
      const col = palette[i % palette.length];
      const life = 0.22 + Math.random() * 0.18;
      state.sparks.push({ kind: 'dot', x, y, vx, vy, life, maxLife: life, color: col, size: i < 2 ? 3 : 2 });
    }
  }

  function damageStatueIfNear(targetSide, x, reach, dmg) {
    const sx = targetSide === 0 ? STATUE_L : STATUE_R;
    if (Math.abs(sx - x) > reach || state.winner !== null) return false;
    const before = state.hp[targetSide];
    state.hp[targetSide] = Math.max(0, before - dmg);
    const dealt = before - state.hp[targetSide];
    const attackerSide = 1 - targetSide;
    // Small gold drip on actual statue damage + milestone big payout!
    const smallReward = Math.round(dealt * 0.45);
    if (attackerSide === 0) state.gold += smallReward;
    else state.enemyGold += smallReward;
    addPopup(sx, 260, `-${dealt}`, '#ff5d4d');

    const ratio = state.hp[targetSide] / MAX_STATUE_HP;
    const ms = state.hpMilestones[targetSide];
    while (ms.length && ratio <= ms[0]) {
      const crossed = ms.shift();
      if (attackerSide === 0) state.gold += 300;
      else state.enemyGold += 300;
      setToast(
        `${attackerSide === 0 ? 'BẠN' : 'BOT'} phá mốc ${Math.round(crossed * 100)}% tượng! (+300◆)`,
        attackerSide === 0 ? '#81c8cb' : '#e99981',
        2.8
      );
    }
    if (state.hp[targetSide] <= 0) {
      state.winner = attackerSide;
      setToast(attackerSide === 0 ? 'CHIẾN THẮNG! Tượng Bot đã sụp đổ!' : 'THẤT BẠI! Tượng của bạn đã sụp đổ!', attackerSide === 0 ? '#9fd28a' : '#e99981', 99);
      notifyHud();
    }
    return true;
  }

  function damageUnit(target, dmg, attackerX, isSpell = false) {
    if (target.hp <= 0) return;
    // Shield spell absorbs damage first!
    if (target.shieldHp > 0) {
      const abs = Math.min(target.shieldHp, dmg);
      target.shieldHp -= abs;
      dmg -= abs;
      spawnSparkBurst(target.x, target.y - 30, 0, 4, ['#e6fdff', '#6ef2ff']);
      if (dmg <= 0) {
        addPopup(target.x, target.y, 'KHIÊN!', '#6ef2ff');
        return;
      }
    }

    // Frontal melee/arrow block check for Sparta (2s sword block CD per UNITS.md!) & Sword
    const fromFront = attackerX === undefined ? true : Math.sign(attackerX - target.x) === target.facing;
    if (!isSpell && fromFront && (target.type === 'sparta' || target.type === 'sword') && target.swordBlockCd <= 0 && target.actionLock <= 0) {
      const chance = target.type === 'sparta' ? 0.58 : 0.34;
      if (Math.random() < chance) {
        target.swordBlockCd = 2.0; // Exact 2s block cooldown from UNITS.md
        target.actionLock = target.type === 'sparta' ? 8 / 12 : 6 / 12;
        setAction(target, 'block');
        const reduced = Math.max(2, Math.round(dmg * (target.type === 'sparta' ? 0.22 : 0.38)));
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

  function castMageFireball(tx, ty, side, startX) {
    const dir = tx >= startX ? 1 : -1;
    state.fireballs.push({ side, x: startX, y: ty - 28, tx, ty, vx: dir * 285, frame: 0, acc: 0, dmg: 44 });
  }

  function spawnExplosion(x, y, side, dmg, radius = 72) {
    state.explosions.push({ x, y, frame: 0, acc: 0 });
    shake = Math.min(8, shake + 5.0);
    if (dmg > 0) {
      for (const u of state.units) {
        if (u.side !== side && u.hp > 0 && Math.hypot(u.x - x, (u.y - y) * 1.35) <= radius) {
          damageUnit(u, dmg, x, true);
        }
      }
      damageStatueIfNear(1 - side, x, radius + 14, Math.round(dmg * 0.72));
    }
  }

  // Supply Drop ("Thính") spawner every 30s
  function spawnSupplyCrate() {
    const rewardType = Math.random() < 0.55 ? 'gold' : 'spells';
    const x = CENTER_X + Math.round((Math.random() - 0.5) * 280);
    const y = GROUND_TOP + 42 + Math.round(Math.random() * 54);
    state.crate = { x, y, dropY: 36, rewardType, carrierId: null };
    setToast(
      `THÍNH TIẾP TẾ ĐANG RƠI! (${rewardType === 'gold' ? '+1000 VÀNG' : '+2 PHÉP HỖ TRỢ'}) — Mang về tâm tượng để nhận!`,
      '#ffe173',
      4.2
    );
  }

  // Bot 4-Phase Tactical AI + Stage Roster + Anti-Snowball Comeback + Spell Usage
  function stepBotAI(dt) {
    const botHpPct = state.hp[1] / MAX_STATUE_HP;
    const pPower = getPower(0);
    const bPower = getPower(1);
    const botCombat = state.units.filter(u => u.side === 1 && u.type !== 'miner' && u.hp > 0);
    const playerCombat = state.units.filter(u => u.side === 0 && u.type !== 'miner' && u.hp > 0);

    // 1. Anti-snowball Comeback Boost (+200g/s for 5s when bot combat army is wiped while player threatens)
    state.botComebackCd = Math.max(0, state.botComebackCd - dt);
    if (state.botComebackTimer > 0) {
      state.botComebackTimer = Math.max(0, state.botComebackTimer - dt);
      state.enemyGold += 200 * dt;
    } else if (botCombat.length === 0 && pPower >= 25 && state.botComebackCd <= 0 && state.time > 8) {
      state.botComebackTimer = 5.0;
      state.botComebackCd = 24.0;
      setToast('BOT KÍCH HOẠT TIẾP VIỆN VÀNG (+200◆/s · 5s)!', '#e99981', 3.0);
    }

    // 2. Determine 4 Bot HP Phases (with slight power-ratio influence)
    if (botHpPct > 0.75) state.botPhase = 1;
    else if (botHpPct > 0.50) state.botPhase = 2;
    else if (botHpPct > 0.25) state.botPhase = 3;
    else state.botPhase = 4;

    // 3. Bot Decision Cycle (assigns orders & scout/guard roles every ~2.2s with organic randomness)
    state.botDecisionTimer -= dt;
    if (state.botDecisionTimer <= 0) {
      state.botDecisionTimer = 2.0 + Math.random() * 1.1;
      const roll = Math.random();
      const powerRatio = bPower / Math.max(15, pPower);
      const enemiesInBotDef = playerCombat.some(u => u.x >= DEF_R - 40);

      for (const u of botCombat) u.botRole = 'main';

      if (enemiesInBotDef && state.botPhase === 4 && bPower < pPower * 0.9) {
        state.enemyOrder = 'defend';
      } else if (state.botPhase === 1) {
        // 75-100%: Prioritize Defend, dispatch 2-5 scouts to harass/probe!
        state.enemyOrder = (powerRatio > 1.55 && roll < 0.30) ? 'attack' : 'defend';
        const scoutTarget = Math.min(botCombat.length, Math.max(2, Math.min(5, Math.floor(botCombat.length * 0.45))));
        if (state.enemyOrder === 'defend' && botCombat.length >= 3) {
          const sorted = [...botCombat].sort((a, b) => (SPECS[a.type].ranged ? 1 : 0) - (SPECS[b.type].ranged ? 1 : 0));
          for (let i = 0; i < scoutTarget; i++) sorted[i].botRole = 'scout';
        }
      } else if (state.botPhase === 2) {
        // 50-75%: Push larger assault while keeping ~25% home guard!
        state.enemyOrder = (bPower >= 40 && (powerRatio >= 0.75 || roll < 0.55)) ? 'attack' : 'defend';
        if (state.enemyOrder === 'attack' && botCombat.length >= 4) {
          const guardCount = Math.max(1, Math.round(botCombat.length * 0.25));
          for (let i = 0; i < guardCount; i++) botCombat[botCombat.length - 1 - i].botRole = 'guard';
        }
      } else if (state.botPhase === 3) {
        // 25-50%: Full all-in Attack!
        state.enemyOrder = (botCombat.length >= 2 || roll < 0.7) ? 'attack' : 'defend';
      } else {
        // 0-25%: Preserve total power near defense, counter-push only when stronger!
        state.enemyOrder = (powerRatio >= 1.15 && bPower >= 60) ? 'attack' : 'defend';
      }
    }

    // 4. Bot Training AI (Stage signature + core ratio + 1 flex + miner scaling up to 4)
    state.botTrainTimer -= dt;
    if (state.botTrainTimer <= 0) {
      state.botTrainTimer = 0.85;
      const stg = STAGES[state.stage];
      const bMiners = countMiners(1);
      const bMelee = botCombat.filter(u => !SPECS[u.type].ranged).length;
      const bRanged = botCombat.filter(u => SPECS[u.type].ranged).length;

      // Always train up to 3-4 miners early if safe
      if (bMiners < 3 && state.enemyGold >= 150 && (bMiners < 2 || botCombat.length >= 2)) {
        spawn('miner', 1);
      } else if (bMiners < MAX_MINERS && botCombat.length >= 5 && state.enemyGold >= 350) {
        spawn('miner', 1);
      } else if (bRanged > 0 && bMelee < 2 && state.enemyGold >= 125) {
        // Always ensure 1-2 melee bodyguards so ranged can exit Safe Zone!
        spawn(state.enemyGold >= 500 && state.stage >= 3 ? 'sparta' : 'sword', 1);
      } else {
        // Maintain proportional stage template ratio (e.g. 3 sword : 4 archer -> 6 : 8)
        const counts = { sword: 0, archer: 0, sparta: 0, mage: 0, giant: 0 };
        for (const u of botCombat) if (counts[u.type] !== undefined) counts[u.type]++;
        let pick = stg.focus;
        let lowestFill = Infinity;
        for (const [ut, targetW] of Object.entries(stg.ratio)) {
          const fill = counts[ut] / targetW;
          if (fill < lowestFill) {
            lowestFill = fill;
            pick = ut;
          }
        }
        // Occasional flex unit variety
        if (Math.random() < 0.22) pick = state.botFlexUnit;
        if (state.enemyGold >= SPECS[pick].cost) {
          spawn(pick, 1);
        } else if (botCombat.length < 3 && state.enemyGold >= 125) {
          spawn('sword', 1);
        }
      }
    }

    // 5. Bot Support Spell Stockpiling & Casting (scaled by Bot Phase 1..4)
    state.botSpellTimer -= dt;
    if (state.botSpellTimer <= 0) {
      state.botSpellTimer = state.botPhase === 1 ? 7.5 : state.botPhase === 2 ? 4.8 : state.botPhase === 3 ? 3.2 : 2.3;
      const buyChance = state.botPhase === 1 ? 0.12 : state.botPhase === 2 ? 0.35 : state.botPhase === 3 ? 0.65 : 0.85;
      if (Math.random() < buyChance && state.enemyGold >= 450) {
        const pool = state.botPhase >= 3 ? ['explosion', 'lightning', 'shield', 'slow'] : ['slow', 'shield', 'lightning'];
        buySpell(pool[Math.floor(Math.random() * pool.length)], 1);
      }
      // Cast stockpiled spells at real combat clumps!
      if (playerCombat.length >= 2) {
        const frontPlayer = [...playerCombat].sort((a, b) => b.x - a.x)[0];
        if (state.botSpells.explosion > 0 && playerCombat.filter(u => Math.abs(u.x - frontPlayer.x) < 100).length >= 2) {
          castSpellAt('explosion', frontPlayer.x, frontPlayer.y, 1);
        } else if (state.botSpells.lightning > 0 && frontPlayer.x > CENTER_X - 100) {
          castSpellAt('lightning', frontPlayer.x, frontPlayer.y, 1);
        } else if (state.botSpells.slow > 0 && frontPlayer.x > CENTER_X - 180) {
          castSpellAt('slow', frontPlayer.x, frontPlayer.y, 1);
        } else if (state.botSpells.shield > 0 && botCombat.length >= 2) {
          const frontBot = [...botCombat].sort((a, b) => a.x - b.x)[0];
          castSpellAt('shield', frontBot.x, frontBot.y, 1);
        }
      }
    }
  }

  function step(dt) {
    if (state.paused || state.winner !== null) return;
    state.time += dt;
    shake = Math.max(0, shake - dt * 20);
    state.trainCd = Math.max(0, state.trainCd - dt);
    if (state.toast && state.toast.life > 0) state.toast.life -= dt;

    // Base passive economy: +50 gold/s per side
    state.gold += 50 * dt;
    state.enemyGold += 50 * dt;

    // 30s Supply Drop ("Thính") lifecycle
    if (!state.crate) {
      state.crateTimer -= dt;
      if (state.crateTimer <= 0) {
        state.crateTimer = 30.0;
        spawnSupplyCrate();
      }
    } else if (state.crate.dropY < state.crate.y) {
      state.crate.dropY = Math.min(state.crate.y, state.crate.dropY + 95 * dt);
    } else if (state.crate.carrierId !== null) {
      const carrier = state.units.find(u => u.id === state.crate.carrierId && u.hp > 0);
      if (!carrier) {
        // Carrier died -> drop crate right where they fell!
        state.crate.carrierId = null;
        setToast('Lính mang thính bị hạ! Hòm thính đã rơi xuống đất!', '#ffe173', 2.4);
      } else {
        state.crate.x = carrier.x;
        state.crate.y = carrier.y;
        const homeStatue = carrier.side === 0 ? STATUE_L : STATUE_R;
        if (Math.abs(carrier.x - homeStatue) <= 34) {
          // DELIVERED TO STATUE CENTER!
          const rw = state.crate.rewardType;
          if (rw === 'gold') {
            if (carrier.side === 0) state.gold += 1000;
            else state.enemyGold += 1000;
          } else {
            const keys = ['shield', 'slow', 'lightning', 'explosion'];
            const k1 = keys[Math.floor(Math.random() * keys.length)];
            const k2 = keys[Math.floor(Math.random() * keys.length)];
            const bag = carrier.side === 0 ? state.spells : state.botSpells;
            bag[k1]++;
            bag[k2]++;
          }
          spawnSparkBurst(homeStatue, 250, 0, 14, ['#fffbe0', '#ffe173', '#81c8cb']);
          setToast(
            `${carrier.side === 0 ? 'BẠN' : 'BOT'} ĐÃ MANG THÍNH VỀ TƯỢNG! (${rw === 'gold' ? '+1000◆' : '+2 PHÉP HỖ TRỢ'})`,
            carrier.side === 0 ? '#9fd28a' : '#e99981',
            3.5
          );
          state.crate = null;
          notifyHud();
        }
      }
    }

    // Slow zones tick
    for (let i = state.slowZones.length - 1; i >= 0; i--) {
      const z = state.slowZones[i];
      z.life -= dt;
      for (const u of state.units) {
        if (u.side !== z.side && u.hp > 0 && Math.hypot(u.x - z.x, (u.y - z.y) * 1.2) <= z.radius) {
          u.slowTimer = Math.max(u.slowTimer, 0.4);
        }
      }
      if (z.life <= 0) state.slowZones.splice(i, 1);
    }

    // Run Bot 4-phase AI
    stepBotAI(dt);

    // Precompute zone threat & melee frontlines for both sides
    const enemiesInDef = [
      state.units.filter(u => u.side === 1 && u.hp > 0 && u.x <= DEF_L + 15).length,
      state.units.filter(u => u.side === 0 && u.hp > 0 && u.x >= DEF_R - 15).length,
    ];
    const alliesInDef = [
      state.units.filter(u => u.side === 0 && u.type !== 'miner' && u.hp > 0 && u.x <= DEF_L + 40).length,
      state.units.filter(u => u.side === 1 && u.type !== 'miner' && u.hp > 0 && u.x >= DEF_R - 40).length,
    ];
    const meleeOutOfSafe = [
      state.units.filter(u => u.side === 0 && u.type !== 'miner' && !SPECS[u.type].ranged && u.hp > 0 && u.x > SAFE_L + 6).length,
      state.units.filter(u => u.side === 1 && u.type !== 'miner' && !SPECS[u.type].ranged && u.hp > 0 && u.x < SAFE_R - 6).length,
    ];
    const meleeFrontX = [
      Math.max(SAFE_L + 20, ...state.units.filter(u => u.side === 0 && u.type !== 'miner' && !SPECS[u.type].ranged && u.hp > 0).map(u => u.x)),
      Math.min(SAFE_R - 20, ...state.units.filter(u => u.side === 1 && u.type !== 'miner' && !SPECS[u.type].ranged && u.hp > 0).map(u => u.x)),
    ];

    for (const u of state.units) {
      if (u.hp <= 0) continue;
      const spec = SPECS[u.type];
      const cfg = UNIT_CLIPS[u.type];

      if (u.shieldTimer > 0) {
        u.shieldTimer -= dt;
        if (u.shieldTimer <= 0) u.shieldHp = 0;
      }
      u.slowTimer = Math.max(0, u.slowTimer - dt);
      u.stunTimer = Math.max(0, u.stunTimer - dt);
      const speedMul = u.slowTimer > 0 ? 0.5 : 1.0;

      u.cd = Math.max(0, u.cd - dt * speedMul);
      u.specialCd = Math.max(0, u.specialCd - dt);
      u.swordBlockCd = Math.max(0, u.swordBlockCd - dt);
      u.actionLock = Math.max(0, u.actionLock - dt * speedMul);

      // Stunned by lightning
      if (u.stunTimer > 0) {
        setAction(u, 'idle');
        continue;
      }

      // Advance sprite animation
      const meta = cfg.actions[u.action] || cfg.actions.idle;
      const prevFrame = u.frame;
      u.animAcc += dt * speedMul;
      while (u.animAcc >= 1 / meta.fps) {
        u.animAcc -= 1 / meta.fps;
        if (meta.loop) u.frame = (u.frame + 1) % meta.frames;
        else u.frame = Math.min(meta.frames - 1, u.frame + 1);
      }

      // Miner pickaxe spark burst on f05 impact!
      if (u.type === 'miner' && u.action === 'mine' && prevFrame !== 5 && u.frame === 5) {
        const m = u.mine >= 0 ? MINES[u.mine] : MINES[u.side * 4];
        spawnSparkBurst(m.x + (u.side === 0 ? -10 : 10), m.y - 12, u.facing, 7);
      }

      // Sparta automatically re-arms thrown spear ONLY when truly back in home Defense Zone!
      if (u.type === 'sparta' && u.spearState === 2 && u.actionLock <= 0) {
        const inHomeDef = u.side === 0 ? (u.x <= DEF_L && u.x >= SAFE_L - 20) : (u.x >= DEF_R && u.x <= SAFE_R + 20);
        if (inHomeDef) {
          u.spearState = 0;
          u.actionLock = 8 / 14;
          setAction(u, 'draw_spear');
          continue;
        }
      }

      const globalOrd = u.side === 0 ? state.order : state.enemyOrder;
      const enemyBaseX = u.side === 0 ? STATUE_R : STATUE_L;
      const enemySafeLimit = u.side === 0 ? SAFE_R - 8 : SAFE_L + 8;

      // Locked combat animations
      if (u.actionLock > 0) {
        const foes = state.units
          .filter(v => v.side !== u.side && v.hp > 0)
          .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y));
        const foe = foes[0];

        if (u.action === 'leap_attack') {
          if (u.frame >= 2 && u.frame <= 7) u.x += (u.leapTargetX - u.x) * Math.min(1, dt * 7.5);
          if (u.frame >= 7 && !u.hitDealt) {
            u.hitDealt = true;
            shake = Math.max(shake, 2.2);
            for (const f of foes) if (Math.hypot(f.x - u.x, f.y - u.y) <= 46) damageUnit(f, Math.round(spec.dmg * 1.4), u.x);
          }
        } else if (u.type === 'archer' && u.action === 'attack' && u.frame >= 6 && !u.hitDealt) {
          u.hitDealt = true;
          state.projectiles.push({ kind: 'arrow', x: u.x + u.facing * 18, y: u.y - 30, side: u.side, dir: u.facing, speed: 300, life: 0.92, dmg: spec.dmg });
        } else if (u.type === 'sparta' && u.action === 'throw' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true;
          u.spearState = 2; // Thrown -> switches to sword+shield until back in home Defense Zone!
          state.projectiles.push({ kind: 'spear', x: u.x + u.facing * 20, y: u.y - 34, side: u.side, dir: u.facing, speed: 340, life: 0.68, dmg: 38 });
        } else if (u.type === 'mage' && u.action === 'cast_single' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true;
          const tx = foe ? foe.x : enemyBaseX;
          const ty = foe ? foe.y : u.y;
          castMageFireball(tx, ty, u.side, u.x + u.facing * 22);
        } else if (u.type === 'mage' && u.action === 'cast_aoe' && u.frame >= 6 && !u.hitDealt) {
          u.hitDealt = true;
          const tx = foe ? foe.x : enemyBaseX;
          const ty = foe ? foe.y : u.y;
          spawnExplosion(tx, ty, u.side, 58, 72);
        } else if (u.type === 'giant' && (u.action === 'smash' || u.action === 'stomp') && u.frame >= 5 && !u.hitDealt) {
          u.hitDealt = true;
          shake = Math.max(shake, 5.0);
          const radius = u.action === 'smash' ? 74 : 62;
          let hitAny = false;
          for (const f of foes) {
            if (Math.hypot(f.x - (u.x + u.facing * 24), f.y - u.y) <= radius) {
              damageUnit(f, u.action === 'smash' ? spec.dmg : Math.round(spec.dmg * 0.75), u.x);
              hitAny = true;
            }
          }
          if (!hitAny) damageStatueIfNear(1 - u.side, u.x, spec.range + 40, spec.dmg);
        } else if (['attack', 'jab', 'slash_down', 'slash_jab'].includes(u.action) && u.frame >= 3 && !u.hitDealt) {
          u.hitDealt = true;
          if (foe && Math.hypot(foe.x - u.x, foe.y - u.y) <= spec.range + 18) {
            damageUnit(foe, spec.dmg, u.x);
            // Sparta jab slows target (per UNITS.md!)
            if (u.action === 'jab') foe.slowTimer = Math.max(foe.slowTimer, 1.8);
          } else {
            damageStatueIfNear(1 - u.side, u.x, spec.range + 34, spec.dmg);
          }
        }
        continue;
      }

      // --- 1. MINER LOGIC (Auto-retreat + Micro Force-Mine + Staged Re-Entry) ---
      if (u.type === 'miner') {
        const m = u.mine >= 0 ? MINES[u.mine] : MINES[u.side * 4];
        const isSafeMine = m.zone === 'safe';
        const isForcedMicro = u.side === 0 && state.selectedIds.has(u.id) && u.microOrder && u.microOrder.type === 'mine';
        // Enemy threat inside Defense Zone -> retreat unless player explicitly holds selected force-mine!
        const defThreat = enemiesInDef[u.side] > 0 && !(alliesInDef[u.side] >= enemiesInDef[u.side] * 2);
        const mustRetreat = globalOrd === 'retreat' || (!isSafeMine && defThreat && !isForcedMicro);

        const gx = mustRetreat ? (u.side === 0 ? 74 + (u.id % 4) * 14 : WORLD_W - 74 - (u.id % 4) * 14) : (m.x + (u.side === 0 ? -44 : 44));
        const gy = mustRetreat ? (256 + (u.id % 4) * 18) : (m.y + 4);
        const dx = gx - u.x, dy = gy - u.y, d = Math.hypot(dx, dy);
        if (d > 5) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * speedMul * dt);
          u.y += (dy / d) * Math.min(d, spec.speed * 0.7 * speedMul * dt);
          setAction(u, 'walk');
        } else if (!mustRetreat) {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'mine');
          // +100 gold/s per actively mining miner!
          if (u.side === 0) state.gold += 100 * dt;
          else state.enemyGold += 100 * dt;
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
        continue;
      }

      // --- 2. SUPPLY DROP CARRIER (Sprint straight back to home Statue center!) ---
      if (state.crate && state.crate.carrierId === u.id) {
        const homeStatue = u.side === 0 ? STATUE_L : STATUE_R;
        const dx = homeStatue - u.x;
        u.facing = Math.sign(dx) || (u.side === 0 ? -1 : 1);
        u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.05 * speedMul * dt);
        setAction(u, spec.moveAct);
        continue;
      }

      // Pick nearest reachable foe (melee cannot enter enemy Safe Zone; ranged can shoot into/out of Safe Zone!)
      const foes = state.units
        .filter(v => {
          if (v.side === u.side || v.hp <= 0) return false;
          if (!spec.ranged) {
            if (u.side === 0 && v.x >= SAFE_R - 4) return false;
            if (u.side === 1 && v.x <= SAFE_L + 4) return false;
          }
          return true;
        })
        .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y));
      const foe = foes[0];
      const foeDist = foe ? Math.hypot(foe.x - u.x, (foe.y - u.y) * 1.15) : Infinity;

      // --- 3. SAFE-ZONE SHELTER & RETREAT LOGIC ---
      const inOwnSafe = u.side === 0 ? u.x <= SAFE_L : u.x >= SAFE_R;
      const botRangedMustShelter = u.side === 1 && spec.ranged && meleeOutOfSafe[1] < 1 && inOwnSafe;
      const playerRangedWaitMelee = u.side === 0 && spec.ranged && globalOrd !== 'retreat' && inOwnSafe &&
        state.units.some(m => m.side === 0 && m.type !== 'miner' && !SPECS[m.type].ranged && m.hp > 0 && m.x <= SAFE_L + 10);

      if (globalOrd === 'retreat' || botRangedMustShelter || playerRangedWaitMelee) {
        const edgeX = u.side === 0
          ? (spec.ranged ? SAFE_L - 18 : 88 + (u.id % 5) * 14)
          : (spec.ranged ? SAFE_R + 18 : WORLD_W - 88 - (u.id % 5) * 14);
        const dx = edgeX - u.x;
        // Ranged standing at Safe Zone edge shoots outward at incoming enemies!
        if (spec.ranged && Math.abs(dx) <= 18 && foe && foeDist <= spec.range + 28) {
          u.facing = Math.sign(foe.x - u.x) || (u.side === 0 ? 1 : -1);
          triggerAttack(u, spec, cfg, foe, foeDist);
          continue;
        }
        if (Math.abs(dx) > 6) {
          u.facing = Math.sign(dx);
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.15 * speedMul * dt);
          setAction(u, spec.moveAct);
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
        continue;
      }

      // --- 4. SUPPLY DROP CONTESTING ---
      if (state.crate && state.crate.dropY >= state.crate.y) {
        const crateFree = state.crate.carrierId === null;
        const playerHoldingCrate = state.crate.carrierId !== null && state.units.some(v => v.id === state.crate.carrierId && v.side === 0);
        const canPlayerContest = u.side === 0 && !spec.ranged && (globalOrd === 'attack' || (u.microOrder && u.microOrder.type === 'attack'));
        const canBotContest = u.side === 1 && !spec.ranged && (crateFree || playerHoldingCrate) && (u.botRole !== 'guard');

        if ((canPlayerContest && crateFree) || canBotContest) {
          const cdx = state.crate.x - u.x, cdy = state.crate.y - u.y, cd = Math.hypot(cdx, cdy);
          if (crateFree && cd <= 22) {
            state.crate.carrierId = u.id;
            setToast(`${u.side === 0 ? 'QUÂN BẠN' : 'QUÂN BOT'} đã nhặt thính! Đang chạy về tượng!`, '#ffe173', 2.4);
            continue;
          }
          if (crateFree && cd < 340) {
            u.facing = Math.sign(cdx) || u.facing;
            u.x += (cdx / cd) * Math.min(cd, spec.speed * 1.08 * speedMul * dt);
            u.y += (cdy / cd) * Math.min(cd, spec.speed * 0.65 * speedMul * dt);
            setAction(u, spec.moveAct);
            continue;
          }
        }
      }

      // --- 5. COMBAT & POSITIONING (Micro-order aware + Backline Priority for Ranged!) ---
      const effOrd = (u.side === 0 && u.microOrder && u.microOrder.type !== 'mine')
        ? u.microOrder.type
        : (u.side === 1 && u.botRole === 'scout' ? 'attack' : (u.side === 1 && u.botRole === 'guard' ? 'defend' : globalOrd));

      // Sparta mid-range spear throw on Attack!
      if (u.type === 'sparta' && u.spearState === 0 && foe && foeDist > 75 && foeDist < 160 && effOrd === 'attack' && u.specialCd <= 0) {
        u.facing = Math.sign(foe.x - u.x) || 1;
        u.specialCd = 6.0;
        u.actionLock = 8 / 16;
        setAction(u, 'throw');
        continue;
      }
      // Swordwrath leap gap-closer
      if (u.type === 'sword' && foe && foeDist > 56 && foeDist < 96 && u.specialCd <= 0 && effOrd === 'attack') {
        u.facing = Math.sign(foe.x - u.x) || 1;
        u.specialCd = 4.8;
        u.actionLock = 12 / 16;
        u.leapTargetX = Math.max(SAFE_L + 10, Math.min(SAFE_R - 10, foe.x - u.facing * 18));
        setAction(u, 'leap_attack');
        continue;
      }

      const canHitStatue = effOrd === 'attack' && Math.abs(enemyBaseX - u.x) <= spec.range + 30;
      if ((foe && foeDist <= spec.range) || canHitStatue) {
        u.facing = foe && foeDist <= spec.range ? (Math.sign(foe.x - u.x) || 1) : (u.side === 0 ? 1 : -1);
        triggerAttack(u, spec, cfg, foe, foeDist);
      } else {
        let gx;
        if (u.side === 0 && u.microOrder && u.microOrder.x !== undefined) {
          gx = u.microOrder.x;
          if (u.microOrder.type === 'attack' && foe && Math.abs(foe.x - gx) < 160) gx = foe.x;
        } else if (effOrd === 'defend') {
          const defLine = u.side === 0
            ? (spec.ranged ? STATUE_L + 42 : DEF_L - 36 + (u.id % 4) * 10)
            : (spec.ranged ? STATUE_R - 42 : DEF_R + 36 - (u.id % 4) * 10);
          gx = (foe && Math.abs(foe.x - defLine) < 185) ? foe.x : defLine;
        } else {
          // Attack advance (Scout stops around enemy attack zone to harass!)
          gx = foe ? foe.x : enemyBaseX;
        }

        // Backline priority: Archer & Mage stay behind friendly melee frontline when advancing!
        if (spec.ranged && meleeOutOfSafe[u.side] > 0) {
          if (u.side === 0) gx = Math.min(gx, meleeFrontX[0] - 68);
          else gx = Math.max(gx, meleeFrontX[1] + 68);
        }

        // Never cross into opposing Safe Zone!
        if (u.side === 0) gx = Math.min(gx, enemySafeLimit);
        else gx = Math.max(gx, enemySafeLimit);

        const gy = (foe && effOrd === 'attack') ? foe.y : u.y;
        const dx = gx - u.x, dy = (gy - u.y) * 0.45, d = Math.hypot(dx, dy);
        if (d > 6) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * speedMul * dt);
          u.y = Math.max(GROUND_TOP + 16, Math.min(GROUND_BOT - 8, u.y + (dy / d) * Math.min(d, spec.speed * 0.55 * speedMul * dt)));
          setAction(u, spec.moveAct);
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
      }
    }

    // Death & corpses
    for (let i = state.units.length - 1; i >= 0; i--) {
      const u = state.units[i];
      if (u.hp <= 0) {
        state.selectedIds.delete(u.id);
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

    // Arrows & thrown Spartan spears (frontal shield check!)
    for (let i = state.projectiles.length - 1; i >= 0; i--) {
      const p = state.projectiles[i];
      p.x += p.dir * p.speed * dt;
      p.life -= dt;
      const hit = state.units.find(u => u.side !== p.side && u.hp > 0 && Math.abs(u.x - p.x) < 16 && Math.abs(u.y - 26 - p.y) < 30);
      if (hit) {
        damageUnit(hit, p.dmg, p.x);
        state.projectiles.splice(i, 1);
      } else if (damageStatueIfNear(1 - p.side, p.x, 26, Math.round(p.dmg * 0.7))) {
        state.projectiles.splice(i, 1);
      } else if (p.life <= 0) {
        state.projectiles.splice(i, 1);
      }
    }

    // Mage Fireballs
    for (let i = state.fireballs.length - 1; i >= 0; i--) {
      const f = state.fireballs[i];
      f.x += f.vx * dt;
      f.acc += dt;
      while (f.acc >= 1 / 24) { f.acc -= 1 / 24; f.frame = (f.frame + 1) % 29; }
      const passed = f.vx > 0 ? f.x >= f.tx : f.x <= f.tx;
      const hit = state.units.find(u => u.side !== f.side && u.hp > 0 && Math.abs(u.x - f.x) < 18 && Math.abs(u.y - f.ty) < 38);
      if (passed || hit) {
        spawnExplosion(hit ? hit.x : f.tx, hit ? hit.y : f.ty, f.side, f.dmg, 64);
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

    for (let i = state.lightnings.length - 1; i >= 0; i--) {
      state.lightnings[i].life -= dt;
      if (state.lightnings[i].life <= 0) state.lightnings.splice(i, 1);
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

  function triggerAttack(u, spec, cfg, foe, foeDist) {
    if (u.cd > 0) {
      setAction(u, 'idle');
      return;
    }
    if (u.type === 'sword') {
      u.cd = 0.55; u.actionLock = 10 / 18; setAction(u, 'attack');
    } else if (u.type === 'archer') {
      u.cd = 1.35; u.actionLock = 10 / 16; setAction(u, 'attack');
    } else if (u.type === 'sparta') {
      // UNITS.md rule: if close melee with held spear -> stow & draw sword; defend -> jab (2s, slow); sword -> 0.55s slash
      if (u.spearState === 0 && foe && foeDist < 22) {
        u.spearState = 1;
        u.cd = 0.55; u.actionLock = 8 / 14; setAction(u, 'draw_sword');
      } else if (u.spearState === 0) {
        u.cd = 1.9; u.actionLock = 6 / 16; setAction(u, 'jab');
      } else {
        u.cd = 0.6;
        const act = Math.random() < 0.5 ? 'slash_down' : 'slash_jab';
        u.actionLock = cfg.actions[act].frames / cfg.actions[act].fps;
        setAction(u, act);
      }
    } else if (u.type === 'mage') {
      u.cd = 2.5;
      const act = u.specialCd <= 0 ? 'cast_aoe' : 'cast_single';
      if (act === 'cast_aoe') u.specialCd = 6.2;
      u.actionLock = cfg.actions[act].frames / cfg.actions[act].fps;
      setAction(u, act);
    } else if (u.type === 'giant') {
      u.cd = 1.65;
      const act = Math.random() < 0.65 ? 'smash' : 'stomp';
      u.actionLock = 10 / 14;
      setAction(u, act);
    }
  }

  // Distinct Pixel Chaos Accessories for Bot Units (horns, red bandana, warlock spikes, spiked crown!)
  function drawBotAccessory(u, x, y) {
    const cfg = UNIT_CLIPS[u.type];
    const hy = y + cfg.headY;
    ctx.save();
    ctx.translate(x, hy);
    if (u.facing < 0) ctx.scale(-1, 1);

    if (u.type === 'sword' || u.type === 'sparta') {
      // Curved Viking/Chaos iron horns + ember trim!
      ctx.fillStyle = '#0b0f17';
      ctx.fillRect(-7, -10, 4, 7);
      ctx.fillRect(3, -10, 4, 7);
      ctx.fillStyle = '#e8c488';
      ctx.fillRect(-6, -9, 2, 5);
      ctx.fillRect(4, -9, 2, 5);
      ctx.fillStyle = '#ff4b3a';
      ctx.fillRect(-4, -3, 8, 2);
    } else if (u.type === 'miner') {
      // Crimson warband bandana + glowing red miner lamp
      ctx.fillStyle = '#0b0f17';
      ctx.fillRect(-7, -3, 14, 4);
      ctx.fillStyle = '#e02828';
      ctx.fillRect(-6, -2, 12, 2);
      ctx.fillStyle = '#ff5252';
      ctx.fillRect(4, -3, 3, 3);
    } else if (u.type === 'archer') {
      // Spiked crimson hood trim
      ctx.fillStyle = '#0b0f17';
      ctx.fillRect(-6, -6, 12, 3);
      ctx.fillStyle = '#ff5a44';
      ctx.fillRect(-5, -5, 10, 2);
      ctx.fillRect(-8, -7, 3, 2);
    } else if (u.type === 'mage') {
      // Warlock floating crimson crown spikes
      ctx.fillStyle = '#0b0f17';
      ctx.fillRect(-7, -11, 14, 4);
      ctx.fillStyle = '#ff3844';
      ctx.fillRect(-6, -10, 3, 3);
      ctx.fillRect(-1, -12, 3, 4);
      ctx.fillRect(4, -10, 3, 3);
    } else if (u.type === 'giant') {
      // Iron spiked titan war-crown!
      ctx.fillStyle = '#0b0f17';
      ctx.fillRect(-13, -12, 26, 7);
      ctx.fillStyle = '#d93832';
      ctx.fillRect(-12, -10, 24, 4);
      ctx.fillStyle = '#f2d08b';
      ctx.fillRect(-10, -15, 3, 6);
      ctx.fillRect(-1, -17, 3, 8);
      ctx.fillRect(8, -15, 3, 6);
    }
    ctx.restore();
  }

  function drawUnitSprite(type, side, act, frame, x, y, facing, alpha = 1) {
    const cfg = UNIT_CLIPS[type];
    const bank = side === 1 && enemySheets[type][act] ? enemySheets[type] : sheets[type];
    const im = bank[act] || bank.idle;
    if (!im || (im instanceof HTMLImageElement && (!im.complete || !im.naturalWidth))) return false;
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
    ctx.fillStyle = u.side === 0 ? '#43d957' : '#e8382c';
    ctx.fillRect(Math.round(x - w / 2 + 1), y + 1, Math.max(1, Math.round((w - 2) * (u.hp / u.maxHp))), 2);
    if (u.shieldHp > 0) {
      ctx.fillStyle = '#6ef2ff';
      ctx.fillRect(Math.round(x - w / 2 + 1), y - 2, Math.max(2, Math.round((w - 2) * Math.min(1, u.shieldHp / 120))), 2);
    }
  }

  function drawStatue(x, y, side, hp) {
    ctx.fillStyle = 'rgba(12, 26, 38, 0.30)';
    ctx.fillRect(x - 42, y - 3, 84, 7);
    ctx.fillStyle = 'rgba(12, 26, 38, 0.16)';
    ctx.fillRect(x - 48, y - 1, 96, 4);

    const im = (side === 1 && enemyStatueCanvas) ? enemyStatueCanvas : props.statue;
    if (im && (im instanceof HTMLCanvasElement || (im.complete && im.naturalWidth))) {
      const sc = 0.84;
      const w = im instanceof HTMLCanvasElement ? im.width : im.naturalWidth;
      const h = im instanceof HTMLCanvasElement ? im.height : im.naturalHeight;
      const dw = Math.round(w * sc), dh = Math.round(h * sc);
      const ax = Math.round(68 * sc), ay = Math.round(148 * sc);
      ctx.save();
      ctx.translate(x, y);
      if (side === 1) ctx.scale(-1, 1);
      ctx.drawImage(im, -ax, -ay, dw, dh);
      // Distinct Iron War-Crown on Bot Statue!
      if (side === 1) {
        ctx.fillStyle = '#080d10'; ctx.fillRect(-13, -104, 22, 8);
        ctx.fillStyle = '#d93832'; ctx.fillRect(-12, -102, 20, 5);
        ctx.fillStyle = '#ffe173';
        ctx.fillRect(-10, -108, 3, 7); ctx.fillRect(-2, -110, 3, 9); ctx.fillRect(6, -108, 3, 7);
      }
      ctx.restore();
    }
    // Statue HP bar + 25/50/75% milestone ticks!
    ctx.fillStyle = '#080d10'; ctx.fillRect(x - 36, y - 134, 72, 7);
    ctx.fillStyle = side === 0 ? '#81c8cb' : '#e99981';
    ctx.fillRect(x - 35, y - 133, Math.max(0, Math.round(70 * (hp / MAX_STATUE_HP))), 5);
    ctx.fillStyle = '#080d10';
    for (const m of [0.25, 0.5, 0.75]) ctx.fillRect(x - 35 + Math.round(70 * m), y - 134, 1, 7);
  }

  function drawZoneMarkers() {
    // Crisp subtle battlefield zone boundary stakes (Safe | Defense | Attack | 0)
    const markers = [
      { x: SAFE_L,   label: 'AN TOÀN', col: '#6ef2ff' },
      { x: DEF_L,    label: 'PHÒNG THỦ', col: '#81c8cb' },
      { x: CENTER_X, label: '0', col: '#ffe173' },
      { x: DEF_R,    label: 'PHÒNG THỦ', col: '#e99981' },
      { x: SAFE_R,   label: 'AN TOÀN', col: '#ff6b5e' },
    ];
    for (const mk of markers) {
      ctx.fillStyle = 'rgba(16, 28, 38, 0.22)';
      for (let yy = GROUND_TOP + 2; yy < GROUND_BOT; yy += 8) ctx.fillRect(mk.x, yy, 2, 4);
      // Small pixel pennant post at top grass/snow rim
      ctx.fillStyle = '#0b0f17'; ctx.fillRect(mk.x - 1, GROUND_TOP - 14, 3, 16);
      ctx.fillStyle = mk.col; ctx.fillRect(mk.x + 1, GROUND_TOP - 13, 9, 6);
    }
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

    drawZoneMarkers();

    // Frost Slow Zones on ground
    for (const z of state.slowZones) {
      ctx.save();
      ctx.globalAlpha = Math.min(0.42, z.life * 0.15);
      ctx.fillStyle = '#5bb8ff';
      ctx.beginPath();
      ctx.ellipse(Math.round(z.x), Math.round(z.y), z.radius, Math.round(z.radius * 0.35), 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#d4f6ff';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.restore();
    }

    // Y-sorted render queue: Statues + 8 Gold Mines + Supply Crate + Corpses + Units
    const queue = [{ y: 268, fn() { drawStatue(STATUE_L, 268, 0, state.hp[0]); drawStatue(STATUE_R, 268, 1, state.hp[1]); } }];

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

    // Unclaimed / falling Supply Drop ("Thính") crate
    if (state.crate && state.crate.carrierId === null) {
      const cr = state.crate;
      queue.push({
        y: cr.y,
        fn() {
          const cx = Math.round(cr.x), cy = Math.round(cr.dropY);
          // Ground landing shadow
          ctx.fillStyle = 'rgba(10,20,30,0.32)';
          ctx.fillRect(cx - 12, Math.round(cr.y) - 2, 24, 5);
          // Parachute canopy while falling
          if (cr.dropY < cr.y - 2) {
            ctx.strokeStyle = '#f3f0e6'; ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.moveTo(cx - 14, cy - 28); ctx.lineTo(cx - 5, cy - 10);
            ctx.moveTo(cx + 14, cy - 28); ctx.lineTo(cx + 5, cy - 10);
            ctx.stroke();
            ctx.fillStyle = '#e8ba66';
            ctx.fillRect(cx - 15, cy - 34, 30, 8);
            ctx.fillStyle = '#080d10';
            ctx.strokeRect(cx - 15, cy - 34, 30, 8);
          }
          // Glowing golden supply crate
          ctx.fillStyle = '#080d10'; ctx.fillRect(cx - 10, cy - 18, 20, 18);
          ctx.fillStyle = cr.rewardType === 'gold' ? '#f2c144' : '#7ae7ff';
          ctx.fillRect(cx - 9, cy - 17, 18, 16);
          ctx.fillStyle = '#8a5216'; ctx.fillRect(cx - 9, cy - 10, 18, 3);
          ctx.fillRect(cx - 2, cy - 17, 4, 16);
          // Pulse beacon arrow
          const bob = Math.round(Math.sin(state.time * 6) * 3);
          ctx.fillStyle = '#ffe173';
          ctx.fillRect(cx - 3, cy - 28 + bob, 6, 4);
          ctx.fillRect(cx - 1, cy - 24 + bob, 2, 3);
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
          ctx.fillStyle = 'rgba(12, 26, 38, 0.28)';
          ctx.fillRect(x - sw, y - 1, sw * 2, 4);

          // Micro-selected tactical ring beneath feet!
          if (state.selectedIds.has(u.id)) {
            ctx.strokeStyle = '#6ef2ff';
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.ellipse(x, y + 1, sw + 6, 5, 0, 0, Math.PI * 2);
            ctx.stroke();
          }

          drawUnitSprite(u.type, u.side, u.action, u.frame, x, y, u.facing);

          // Distinct Bot Chaos Accessories!
          if (u.side === 1) drawBotAccessory(u, x, y);

          // Frost-Aegis Shield bubble visual
          if (u.shieldHp > 0) {
            ctx.save();
            ctx.strokeStyle = '#6ef2ff';
            ctx.fillStyle = 'rgba(110, 242, 255, 0.16)';
            ctx.lineWidth = 1.5;
            const sr = u.type === 'giant' ? 38 : 22;
            ctx.beginPath();
            ctx.arc(x, y - (u.type === 'giant' ? 50 : 28), sr, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
            ctx.restore();
          }

          // Slow frost indicator
          if (u.slowTimer > 0) {
            ctx.fillStyle = '#9ad4ff';
            ctx.fillRect(x - 6, y - 3, 12, 2);
          }

          // Supply Crate ("Thính") carried overhead!
          if (state.crate && state.crate.carrierId === u.id) {
            const cy = y + UNIT_CLIPS[u.type].headY - 18 + Math.round(Math.sin(state.time * 7) * 2);
            ctx.fillStyle = '#080d10'; ctx.fillRect(x - 8, cy - 8, 16, 14);
            ctx.fillStyle = state.crate.rewardType === 'gold' ? '#ffe173' : '#7ae7ff';
            ctx.fillRect(x - 7, cy - 7, 14, 12);
            ctx.fillStyle = '#8a5216'; ctx.fillRect(x - 7, cy - 2, 14, 2);
          }

          drawHp(u, x, y - (u.type === 'giant' ? 114 : 62));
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

    // Lightning bolts from sky!
    for (const lt of state.lightnings) {
      ctx.save();
      ctx.strokeStyle = '#fff9a6';
      ctx.lineWidth = 4;
      ctx.beginPath();
      let lx = lt.x, ly = 0;
      ctx.moveTo(lx, ly);
      while (ly < lt.y) {
        ly += 34;
        lx = lt.x + (Math.random() - 0.5) * 26;
        ctx.lineTo(lx, Math.min(lt.y, ly));
      }
      ctx.stroke();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.restore();
    }

    // Sparks
    for (const sp of state.sparks) {
      const sx0 = Math.round(sp.x), sy0 = Math.round(sp.y);
      if (sp.kind === 'flash') {
        ctx.fillStyle = sp.color || '#fffce0';
        ctx.fillRect(sx0 - 5, sy0 - 1, 10, 2);
        ctx.fillRect(sx0 - 1, sy0 - 5, 2, 10);
      } else {
        const sz = sp.size || 2;
        ctx.fillStyle = '#0b0f17'; ctx.fillRect(sx0 - 1, sy0 - 1, sz + 2, sz + 2);
        ctx.fillStyle = sp.color || '#ffd54a'; ctx.fillRect(sx0, sy0, sz, sz);
      }
    }

    // Mage Fireballs & pixelfx Explosions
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

    // Directional Spell Targeting Circle OR Micro Order Point Reticle
    if (mouseView.inside && (state.armedSpell || state.microOrderMode)) {
      const wx = mouseView.x + camX;
      const wy = Math.max(GROUND_TOP + 8, Math.min(GROUND_BOT - 6, mouseView.y));
      const sp = state.armedSpell ? SPELLS[state.armedSpell] : null;
      const col = sp ? sp.color : (state.microOrderMode === 'attack' ? '#ff6b5e' : '#81c8cb');
      const r = sp ? sp.radius : 28;
      ctx.save();
      ctx.strokeStyle = col;
      ctx.fillStyle = col;
      ctx.globalAlpha = 0.16;
      ctx.beginPath();
      ctx.ellipse(Math.round(wx), Math.round(wy), r, Math.round(r * 0.36), 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 0.92;
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.fillRect(Math.round(wx) - 1, Math.round(wy) - 8, 2, 16);
      ctx.fillRect(Math.round(wx) - 8, Math.round(wy) - 1, 16, 2);
      ctx.restore();
    }

    // Floating damage/status popups
    ctx.font = 'bold 11px monospace';
    ctx.textAlign = 'center';
    for (const p of state.popups) {
      ctx.fillStyle = '#090d12'; ctx.fillText(p.text, Math.round(p.x) + 1, Math.round(p.y) + 1);
      ctx.fillStyle = p.color; ctx.fillText(p.text, Math.round(p.x), Math.round(p.y));
    }

    ctx.restore(); // end world transform

    // Drag selection rectangle (screen space)
    if (dragBox) {
      const rx = Math.min(dragBox.sx, dragBox.ex), ry = Math.min(dragBox.sy, dragBox.ey);
      const rw = Math.abs(dragBox.ex - dragBox.sx), rh = Math.abs(dragBox.ey - dragBox.sy);
      ctx.save();
      ctx.fillStyle = 'rgba(110, 242, 255, 0.16)';
      ctx.fillRect(rx, ry, rw, rh);
      ctx.strokeStyle = '#6ef2ff';
      ctx.lineWidth = 1.5;
      ctx.strokeRect(rx, ry, rw, rh);
      ctx.restore();
    }

    // Event Toast Banner
    if (state.toast && state.toast.life > 0) {
      ctx.save();
      ctx.font = 'bold 11px monospace';
      const tw = Math.min(VIEW_W - 24, ctx.measureText(state.toast.text).width + 20);
      const bx = Math.round((VIEW_W - tw) / 2);
      ctx.fillStyle = 'rgba(11, 18, 26, 0.88)';
      ctx.fillRect(bx, 66, tw, 20);
      ctx.strokeStyle = state.toast.color;
      ctx.lineWidth = 1;
      ctx.strokeRect(bx, 66, tw, 20);
      ctx.fillStyle = state.toast.color;
      ctx.textAlign = 'center';
      ctx.fillText(state.toast.text, VIEW_W / 2, 79);
      ctx.restore();
    }

    // Victory / Defeat Overlay
    if (state.winner !== null) {
      ctx.save();
      ctx.fillStyle = 'rgba(8, 13, 18, 0.72)';
      ctx.fillRect(0, 0, VIEW_W, VIEW_H);
      ctx.font = 'bold 28px monospace';
      ctx.textAlign = 'center';
      ctx.fillStyle = state.winner === 0 ? '#9fd28a' : '#ff6b5e';
      ctx.fillText(state.winner === 0 ? 'CHIẾN THẮNG!' : 'THẤT BẠI!', VIEW_W / 2, VIEW_H / 2 - 8);
      ctx.font = '13px monospace';
      ctx.fillStyle = '#eef3f8';
      ctx.fillText('Bấm [Chơi lại] hoặc chọn màn mới bên dưới để đấu tiếp.', VIEW_W / 2, VIEW_H / 2 + 20);
      ctx.restore();
    }

    ctx.restore(); // end shake

    // Minimap 3x Radar showing Safe/Def/Atk zones, Mines, Statues, Supply Crate, & Units!
    if (mctx && minimapCanvas) {
      const mw = minimapCanvas.width, mh = minimapCanvas.height;
      mctx.imageSmoothingEnabled = false;
      mctx.fillStyle = '#0f1821'; mctx.fillRect(0, 0, mw, mh);
      // Safe zones subtle tint
      mctx.fillStyle = 'rgba(110, 242, 255, 0.14)'; mctx.fillRect(0, 0, Math.round((SAFE_L / WORLD_W) * mw), mh);
      mctx.fillStyle = 'rgba(255, 107, 94, 0.14)'; mctx.fillRect(Math.round((SAFE_R / WORLD_W) * mw), 0, mw, mh);
      mctx.fillStyle = '#203242'; mctx.fillRect(0, mh * 0.58, mw, mh * 0.42);
      // Center line 0
      mctx.fillStyle = 'rgba(232,186,102,0.45)'; mctx.fillRect(Math.round(mw / 2), 2, 1, mh - 4);
      // Mines
      mctx.fillStyle = '#f2c144';
      for (const m of MINES) mctx.fillRect(Math.round((m.x / WORLD_W) * mw) - 1, mh - 7, 3, 3);
      // Statues centered in Defense Zones
      mctx.fillStyle = '#81c8cb'; mctx.fillRect(Math.round((STATUE_L / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      mctx.fillStyle = '#e99981'; mctx.fillRect(Math.round((STATUE_R / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      // Supply Drop crate beacon
      if (state.crate) {
        mctx.fillStyle = '#ffe173';
        mctx.fillRect(Math.round((state.crate.x / WORLD_W) * mw) - 2, 3, 5, 5);
      }
      // Units
      for (const u of state.units) {
        mctx.fillStyle = state.selectedIds.has(u.id) ? '#ffffff' : (u.side === 0 ? '#72e3ea' : '#ff6859');
        const h = u.type === 'giant' ? 10 : 6;
        mctx.fillRect(Math.round((u.x / WORLD_W) * mw) - 1, Math.round(mh * 0.58 - h), u.type === 'giant' ? 3 : 2, h);
      }
      mctx.strokeStyle = '#e8ba66'; mctx.lineWidth = 2;
      mctx.strokeRect(Math.round((camX / WORLD_W) * mw) + 1, 1, Math.round((VIEW_W / WORLD_W) * mw) - 2, mh - 2);
    }
  }

  function notifyHud() {
    if (!onHudUpdate || !state) return;
    onHudUpdate({
      gold: Math.floor(state.gold),
      pop: countPop(0),
      miners: countMiners(0),
      maxMiners: MAX_MINERS,
      time: state.time,
      paused: state.paused,
      order: state.order,
      stage: state.stage,
      stageTitle: state.stageTitle,
      playerPower: getPower(0),
      botPower: getPower(1),
      botPhase: state.botPhase,
      botComeback: state.botComebackTimer > 0,
      spells: { ...state.spells },
      armedSpell: state.armedSpell,
      microMode: state.microMode,
      microOrderMode: state.microOrderMode,
      selectedCount: state.selectedIds.size,
      crateTimer: state.crate ? 0 : Math.ceil(state.crateTimer),
      crateActive: !!state.crate,
      winner: state.winner,
    });
  }

  function getViewCoords(e) {
    const r = canvas.getBoundingClientRect();
    return {
      x: ((e.clientX - r.left) / r.width) * VIEW_W,
      y: ((e.clientY - r.top) / r.height) * VIEW_H,
    };
  }

  // Mouse & drag interactions: Directional Spell cast, Micro select/order, or Camera pan
  canvas.addEventListener('contextmenu', e => {
    e.preventDefault();
    if (state.armedSpell || state.microOrderMode) {
      state.armedSpell = null;
      state.microOrderMode = null;
      updateCursor();
      notifyHud();
    } else if (state.selectedIds.size > 0) {
      clearSelection();
    }
  });

  canvas.addEventListener('mousedown', e => {
    if (e.button !== 0) return;
    const pt = getViewCoords(e);
    const wx = pt.x + camX;
    const wy = pt.y;

    // 1. Directional Spell Cast!
    if (state.armedSpell) {
      castSpellAt(state.armedSpell, wx, wy, 0);
      return;
    }

    // 2. Micro-Order Point Placement!
    if (state.microOrderMode) {
      const kind = state.microOrderMode;
      const clampedX = Math.max(SAFE_L + 10, Math.min(SAFE_R - 10, wx));
      for (const u of state.units) {
        if (u.side === 0 && state.selectedIds.has(u.id)) {
          u.microOrder = { type: kind, x: clampedX, y: wy };
        }
      }
      setToast(`Đã chỉ định ${state.selectedIds.size} quân ${kind === 'attack' ? 'TIẾN CÔNG' : 'GIỮ ĐIỂM'}!`, '#6ef2ff', 2.0);
      state.microOrderMode = null;
      updateCursor();
      notifyHud();
      return;
    }

    // 3. Micro Selection Mode (click single unit or drag box to select squad!)
    if (state.microMode) {
      dragBox = { sx: pt.x, sy: pt.y, ex: pt.x, ey: pt.y, shift: e.shiftKey };
      return;
    }

    // 4. Default camera pan drag
    draggingCam = true;
    dragStartX = e.clientX;
    camStartX = targetCamX;
    canvas.style.cursor = 'grabbing';
  });

  window.addEventListener('mousemove', e => {
    const pt = getViewCoords(e);
    mouseView = { x: pt.x, y: pt.y, inside: pt.x >= 0 && pt.x <= VIEW_W && pt.y >= 0 && pt.y <= VIEW_H };
    if (dragBox) {
      dragBox.ex = pt.x;
      dragBox.ey = pt.y;
      return;
    }
    if (!draggingCam) return;
    const dx = (e.clientX - dragStartX) * (VIEW_W / canvas.getBoundingClientRect().width);
    targetCamX = camStartX - dx;
  });

  window.addEventListener('mouseup', () => {
    if (dragBox) {
      const rx0 = Math.min(dragBox.sx, dragBox.ex) + camX;
      const rx1 = Math.max(dragBox.sx, dragBox.ex) + camX;
      const ry0 = Math.min(dragBox.sy, dragBox.ey);
      const ry1 = Math.max(dragBox.sy, dragBox.ey);
      const isClick = (rx1 - rx0 < 8 && ry1 - ry0 < 8);
      if (!dragBox.shift) clearSelection();

      if (isClick) {
        const hit = state.units
          .filter(u => u.side === 0 && u.hp > 0 && Math.abs(u.x - rx0) <= 22 && Math.abs(u.y - 24 - ry0) <= 34)
          .sort((a, b) => Math.hypot(a.x - rx0, a.y - 24 - ry0) - Math.hypot(b.x - rx0, b.y - 24 - ry0))[0];
        if (hit) state.selectedIds.add(hit.id);
      } else {
        for (const u of state.units) {
          if (u.side === 0 && u.hp > 0 && u.x >= rx0 - 10 && u.x <= rx1 + 10 && (u.y - 20) >= ry0 - 16 && (u.y - 20) <= ry1 + 24) {
            state.selectedIds.add(u.id);
          }
        }
      }
      dragBox = null;
      notifyHud();
      return;
    }
    if (draggingCam) {
      draggingCam = false;
      updateCursor();
    }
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

  const keys = new Set();
  window.addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    keys.add(k);
    if (k === 'escape') {
      if (state.armedSpell || state.microOrderMode) {
        state.armedSpell = null; state.microOrderMode = null; updateCursor(); notifyHud();
      } else if (state.selectedIds.size > 0 || state.microMode) {
        toggleMicroMode(false);
      }
      return;
    }
    if (k === '1') spawn('miner', 0);
    else if (k === '2') spawn('sword', 0);
    else if (k === '3') spawn('archer', 0);
    else if (k === '4') spawn('sparta', 0);
    else if (k === '5') spawn('mage', 0);
    else if (k === '6') spawn('giant', 0);
    else if (k === 'w') setOrder('retreat');
    else if (k === 'q') setOrder('defend');
    else if (k === 'e') setOrder('attack');
    else if (k === 'c') toggleMicroMode();
    else if (k === 'z') armSpell('shield');
    else if (k === 'x') armSpell('slow');
    else if (k === 'v') armSpell('lightning');
    else if (k === 'b') armSpell('explosion');
    else if (k === ' ') { e.preventDefault(); togglePause(); }
  });
  window.addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));

  let last = performance.now(), hudAcc = 0;
  function loop(now) {
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    if (keys.has('a') || keys.has('arrowleft')) targetCamX -= 460 * dt;
    if (keys.has('d') || keys.has('arrowright')) targetCamX += 460 * dt;
    step(dt);
    render();
    hudAcc += dt;
    if (hudAcc >= 0.14) { hudAcc = 0; notifyHud(); }
    requestAnimationFrame(loop);
  }

  reset(currentStage);
  updateCursor();
  requestAnimationFrame(loop);

  return {
    recruit: type => spawn(type, 0),
    setOrder,
    togglePause,
    toggleMicroMode,
    armMicroOrder,
    clearSelection,
    buySpell: key => buySpell(key, 0),
    armSpell,
    setStage: n => reset(n),
    reset: () => reset(currentStage),
  };
};
