// Stickfront v3 — Full Upgraded Hi-Bit Frost Gameplay Engine (3200x360 = 5.0 viewports)
// - Dedicated Player (./) & Enemy (./enemy/) Hi-Bit unit folders & independent Statues (ZERO runtime tint hacks!)
// - 7-zone layout (3200px): an toan____|-----thu------|>>>>>cong>>>>>|.....giao tranh (960px).....|<<<<<cong<<<<<|-----thu-----|____an toan
//   Half-width Safe Zones (-160..120 / 3080..3360) bordered by 2D Side-View Wooden Palisade Stakes
// - Asymmetric Offline Mines: Player mine #1 behind Statue in Defense Zone; Bot mine #1 sheltered in Safe Zone
// - Stick War Legacy balanced stats & Pop Cap = 24 (weighted pop slots: 1/2/4)
// - Non-stacking 4-Tier Bot HP Milestone Buffs + Detailed Rule-Based Purchased Spell AI (isInActiveCombat check)
// - 5 Stockpilable Support Spells powered by patch-gg/pixelfx:
//   1. Shield (275g, cyan bar above unit HP — zero clutter), 2. Statue Shield (300g, 360° divine-shield dome on Statue),
//   3. Ice Spikes (225g, Slow+DoT), 4. Sky Lightning (350g), 5. X-Stem Mushroom Explosion (500g)
// - Single closest eligible (sword/sparta/archer) Supply Drop collector + Side-View Parachute Crate + pixelfx Chest Open
// - High-contrast #0b0f17-outlined Ballistic Parabolic War Arrows (Order emerald-cyan vs Chaos crimson) with wind trail
// - Diagonal Echelon Defense/Staging Formation & reliable Defense/Statue combat targeting

window.createV3Battlefield = function createV3Battlefield({ canvas, minimapCanvas, onHudUpdate }) {
  const ctx = canvas.getContext('2d');
  const mctx = minimapCanvas ? minimapCanvas.getContext('2d') : null;

  const VIEW_W = 640;
  const VIEW_H = 360;
  const RENDER_SCALE = 2; // Native 1280x720 HD Hi-Bit canvas backing buffer!
  const WORLD_W = 3200;
  const CENTER_X = 1600;
  const GROUND_TOP = 224;
  const GROUND_BOT = 346;

  // 7-Zone Geometry (3200px = 5 full viewports, 960px wide-open Central Clash Zone!):
  const SAFE_L = 120;    // Wooden palisade stakes border
  const STATUE_L = 380;  // Player Defense Zone: [120..640], Statue centered @ 380
  const DEF_L = 640;
  const ATK_L = 1120;    // Central Clash & Thính Zone: [1120..2080] (960px = 1.5 screens!)
  const ATK_R = 2080;
  const DEF_R = 2560;    // Bot Defense Zone: [2560..3080], Statue centered @ 2820
  const STATUE_R = 2820;
  const SAFE_R = 3080;

  const MAX_STATUE_HP = 2500;
  const MAX_STATUE_SHIELD = 600;
  const MAX_MINERS = 4;
  const MAX_POP = 24;          // Unit cap (combat units ONLY; miners do NOT consume unit slots!)
  const GIANT_H = 96;          // Standard Giant height unit in logical px (Archer=3x, Mage=2.5x, Spell=+1x)
  const SWORD_BODY = 32;       // 1 Swordsman body width for Defense Line anchor (furthest mine + 1 Sword body!)
  const ARROW_GRAVITY = 720;   // Crisp, fast parabolic arc gravity

  // Offline Mine Layout (Player #1 behind Statue in Defense; Bot #1 sheltered in Safe Zone for challenge!)
  const MINES = [
    { side: 0, zone: 'behind_statue', x: 265,  y: 268 },
    { side: 0, zone: 'border',        x: 625,  y: 318 },
    { side: 0, zone: 'attack',        x: 825,  y: 256 },
    { side: 0, zone: 'attack',        x: 1020, y: 320 },
    { side: 1, zone: 'safe',          x: 3138, y: 262 },
    { side: 1, zone: 'border',        x: 2575, y: 318 },
    { side: 1, zone: 'attack',        x: 2375, y: 256 },
    { side: 1, zone: 'attack',        x: 2180, y: 320 },
  ];

  // Stick War Legacy balanced unit specs (cost, HP, damage, weighted UNIT slot — Miners = 0 units!, Giant-height scaled ranges)
  const SPECS = {
    miner:  { name: 'Thợ mỏ',     cost: 150,  hp: 100,  speed: 48, range: 16,                      dmg: 0,  pop: 0, power: 0,  ranged: false, moveAct: 'walk' },
    sword:  { name: 'Kiếm sĩ',    cost: 125,  hp: 100,  speed: 78, range: 28,                      dmg: 14, pop: 1, power: 10, ranged: false, moveAct: 'run' },
    archer: { name: 'Cung thủ',   cost: 300,  hp: 75,   speed: 56, range: GIANT_H * 3,             dmg: 12, pop: 1, power: 16, ranged: true,  moveAct: 'run' },
    sparta: { name: 'Giáo khiên', cost: 500,  hp: 420,  speed: 55, range: 36,                      dmg: 20, pop: 2, power: 30, ranged: false, moveAct: 'run' },
    mage:   { name: 'Pháp sư',    cost: 1200, hp: 150,  speed: 48, range: Math.round(GIANT_H * 2.5), dmg: 45, pop: 4, power: 50, ranged: true,  moveAct: 'fly' },
    giant:  { name: 'Khổng lồ',   cost: 1500, hp: 1050, speed: 34, range: 52,                      dmg: 42, pop: 4, power: 75, ranged: false, moveAct: 'walk' },
  };

  // 5 Stockpilable Support Spells (Unit Shield bar-only, Statue Shield 360° dome, Ice Spikes, Sky Lightning, X-Stem Mushroom)
  const SPELLS = {
    shield:       { name: 'Khiên Quân',  cost: 275, radius: 86,  color: '#6ef2ff', key: 'Z', instant: false },
    statueShield: { name: 'Khiên Tượng', cost: 300, radius: 0,   color: '#38bdf8', key: 'G', instant: true },
    slow:         { name: 'Băng Gai',    cost: 225, radius: 105, color: '#78d2ff', key: 'X', instant: false },
    lightning:    { name: 'Sét Đánh',    cost: 350, radius: 66,  color: '#fff380', key: 'V', instant: false },
    explosion:    { name: 'Bom Nấm',     cost: 500, radius: 115, color: '#ff8a3d', key: 'B', instant: false },
  };

  const STAGES = {
    1: { title: 'MÀN 1 · KIẾM SĨ',    focus: 'sword',  botBonusGold: 100, ratio: { sword: 4, archer: 2, sparta: 1 }, flex: ['archer', 'sparta'] },
    2: { title: 'MÀN 2 · CUNG THỦ',   focus: 'archer', botBonusGold: 225, ratio: { sword: 3, archer: 4, sparta: 1 }, flex: ['sparta', 'sword'] },
    3: { title: 'MÀN 3 · GIÁO KHIÊN', focus: 'sparta', botBonusGold: 350, ratio: { sparta: 2, sword: 2, archer: 4 }, flex: ['mage', 'sword'] },
    4: { title: 'MÀN 4 · PHÁP SƯ',    focus: 'mage',   botBonusGold: 500, ratio: { sparta: 2, sword: 2, archer: 3, mage: 2 }, flex: ['giant', 'sparta'] },
    5: { title: 'MÀN 5 · KHỔNG LỒ',   focus: 'giant',  botBonusGold: 700, ratio: { sparta: 2, archer: 3, mage: 1, giant: 2 }, flex: ['sword', 'mage'] },
  };

  function loadImg(src) {
    const im = new Image();
    im.src = src;
    return im;
  }

  const mapLayers = {
    sky: loadImg('./map_frost_wide/layer_sky_moon.png'),
    mtns: loadImg('./map_frost_wide/layer_mountains_3840.png'),
    trees: loadImg('./map_frost_wide/layer_trees_4800.png'),
    ground: loadImg('./map_frost_wide/layer_ground_6400.png'),
  };

  const props = {
    mineBase: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_base.png'),
    mineGlint: loadImg('../../../assets/%E1%BB%95n/gold_mine_2x/gold_mine_2x_glint.png'),
    statuePlayer: loadImg('./props/statue_default.png'),
    statueEnemy: loadImg('./enemy/props/statue_enemy.png'),
    stakes: loadImg('./props/barricade_stakes.png'),
    stakesAlt: loadImg('./props/barricade_stakes_alt.png'),
    supplyParachute: loadImg('./props/supply_parachute.png'),
    supplyLanded: loadImg('./props/supply_landed.png'),
    arrowPlayer: loadImg('./archer/items/arrow.png'),
    arrowEnemy: loadImg('./enemy/archer/items/arrow.png'),
    spearPlayer: loadImg('./sparta/items/spear.png'),
    spearEnemy: loadImg('./enemy/sparta/items/spear.png'),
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

  // Load completely separate Player (./) and Enemy (./enemy/) Hi-Bit sheets!
  const sheets = { 0: {}, 1: {} };
  for (const [unit, cfg] of Object.entries(UNIT_CLIPS)) {
    sheets[0][unit] = {};
    sheets[1][unit] = {};
    for (const act of Object.keys(cfg.actions)) {
      sheets[0][unit][act] = loadImg(`./${unit}/${act}/${act}_sheet_1x.png`);
      sheets[1][unit][act] = loadImg(`./enemy/${unit}/${act}/${act}_sheet_1x.png`);
    }
  }

  const vfx = {
    mageFireball: loadImg('../v2_hibit/pixelfx_fireball/sheet.png'),
    mageExplosion: loadImg('../v2_hibit/pixelfx_explosion/sheet.png'),
    mushroom: loadImg('./vfx/mushroom_explosion/sheet.png'),          // 24f @ 360x280 (pixelfx custom X-stem!)
    iceSpikes: loadImg('./vfx/ice_spikes/sheet.png'),                 // 20f @ 264x112 (pixelfx ice/ice-spikes!)
    lightning: loadImg('./vfx/lightning_strike/sheet.png'),           // 20f @ 240x264 (pixelfx lightning/lightning-strike!)
    statueShieldPlayer: loadImg('./vfx/statue_shield/sheet.png'),     // 16f @ 88x84   (pixelfx holy/divine-shield cyan!)
    statueShieldEnemy: loadImg('./vfx/statue_shield/sheet_enemy.png'),// 16f @ 88x84   (pixelfx holy/divine-shield crimson!)
    chestOpen: loadImg('./vfx/chest_open/sheet.png'),                 // 18f @ 176x112 (pixelfx pickups/chest-open!)
  };

  let state = null;
  let currentStage = 3;
  let camX = 0;
  let targetCamX = 0;
  let draggingCam = false;
  let dragStartX = 0;
  let camStartX = 0;
  let dragBox = null;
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
      winner: null,
      gold: 500,
      enemyGold: 500 + stg.botBonusGold,
      hp: [MAX_STATUE_HP, MAX_STATUE_HP],
      statueShieldHp: [0, 0],
      statueShieldTimer: [0, 0],
      statueShieldAnimAcc: 0,
      statueShieldFrame: 0,
      hpMilestones: [[0.75, 0.5, 0.25], [0.75, 0.5, 0.25]],
      order: 'defend',
      enemyOrder: 'defend',
      botPhase: 1, // 1: 75-100%, 2: 50-75%, 3: 25-50%, 4: 0-25%
      // Separate cooldowns for non-stacking HP-tier free buffs (50-75%: 45s gold; 25-50% & 0-25%: 40s free spells!)
      botTierGoldCd: 0,
      botTierFreeSpellCd: 0,
      botDecisionTimer: 1.8,
      botTrainTimer: 1.4,
      botSpellTimer: 5.5,
      recentBotDeaths: [],
      nextId: 1,
      units: [],
      corpses: [],
      fireballs: [],      // Mage projectiles ONLY
      mageExplosions: [], // Mage pixelfx explosion
      mushrooms: [],      // Support Spell: X-Stem Mushroom Cloud Explosion!
      lightnings: [],     // Support Spell: Sky Lightning Strike!
      iceZones: [],       // Support Spell: Jagged Ice Spikes (Slow + Frost DoT!)
      chestBursts: [],    // Supply Crate open/capture burst (pixelfx pickups/chest-open!)
      arrows: [],         // Ballistic Parabolic Arrows (fly & stick in ground for 5s!)
      spears: [],         // Thrown Spartan spears
      popups: [],
      sparks: [],
      toast: { text: `${stg.title} — 1 Thợ khởi đầu · Trần ${MAX_POP} unit (ko tính thợ) · Thính mỗi 30s`, color: '#81c8cb', life: 4.0 },

      spells: { shield: 0, statueShield: 0, slow: 0, lightning: 0, explosion: 0 },
      botSpells: { shield: 0, statueShield: 0, slow: 0, lightning: 0, explosion: 0 },
      armedSpell: null,

      microMode: false,
      microOrderMode: null,
      selectedIds: new Set(),

      snowflakes: Array.from({ length: 42 }, (_, i) => ({
        x: (i * 83) % VIEW_W,
        y: (i * 47) % VIEW_H,
        vx: -10 - (i % 4) * 5,
        vy: 18 + (i % 5) * 6,
        sz: i % 3 === 0 ? 2 : 1,
      })),

      crateTimer: 30.0,
      crate: null,
    };

    // 1 default miner per side — starts INSIDE Safe Zone and marches out to mine!
    spawn('miner', 0, 24, 268, true);
    spawn('miner', 1, WORLD_W - 24, 262, true);

    camX = 80;
    targetCamX = 80;
    notifyHud();
  }

  function setToast(text, color = '#e8ba66', life = 3.2) {
    state.toast = { text, color, life };
  }

  function getPower(side) {
    let p = 0;
    for (const u of state.units) if (u.side === side && u.hp > 0) p += SPECS[u.type].power;
    return p;
  }

  // Directional spell frontier limit:
  // Full freedom on own half; on enemy half, capped at furthest living allied unit + 1 Giant height (GIANT_H)!
  function getSpellXBounds(side) {
    const allies = state.units.filter(u => u.side === side && u.hp > 0);
    if (side === 0) {
      const highestX = allies.length ? Math.max(...allies.map(u => u.x)) : STATUE_L;
      return { minX: 40, maxX: Math.min(WORLD_W - 40, Math.max(CENTER_X, highestX + GIANT_H)) };
    }
    const lowestX = allies.length ? Math.min(...allies.map(u => u.x)) : STATUE_R;
    return { minX: Math.max(40, Math.min(CENTER_X, lowestX - GIANT_H)), maxX: WORLD_W - 40 };
  }

  // Static-Anchor Defense Line ("THỦ"):
  // Anchored to the FURTHEST assigned Gold Mine coordinate + 1 Sword body (+32px) — NEVER jitters when miners walk/retreat!
  function getDefenseFrontX(side) {
    const assignedMines = state.units
      .filter(u => u.side === side && u.type === 'miner' && u.hp > 0 && u.mine >= 0 && MINES[u.mine])
      .map(u => MINES[u.mine].x);
    if (side === 0) {
      const furthestMineX = assignedMines.length ? Math.max(...assignedMines) : STATUE_L;
      return Math.min(ATK_L + 40, Math.max(STATUE_L + SWORD_BODY * 2, furthestMineX + SWORD_BODY));
    }
    const furthestMineX = assignedMines.length ? Math.min(...assignedMines) : STATUE_R;
    return Math.max(ATK_R - 40, Math.min(STATUE_R - SWORD_BODY * 2, furthestMineX - SWORD_BODY));
  }

  function getPopUsed(side) {
    let p = 0;
    for (const u of state.units) if (u.side === side && u.hp > 0) p += SPECS[u.type].pop;
    return p;
  }

  function countMiners(side) {
    return state.units.filter(u => u.side === side && u.type === 'miner' && u.hp > 0).length;
  }

  function spawn(type, side, cx, cy, free = false) {
    const spec = SPECS[type];
    if (!spec || state.winner !== null) return false;
    if (type === 'miner' && countMiners(side) >= MAX_MINERS) {
      if (side === 0 && !free) setToast('Đã đạt tối đa 4 Thợ mỏ (4/4)!', '#e99981', 2.0);
      return false;
    }
    if (spec.pop > 0 && getPopUsed(side) + spec.pop > MAX_POP) {
      if (side === 0 && !free) setToast(`Không đủ giới hạn unit (${getPopUsed(0)}/${MAX_POP} unit, cần +${spec.pop})!`, '#e99981', 2.0);
      return false;
    }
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
    // New units emerge from deep Safe Zone (smoothly marches past wooden stakes onto battlefield!)
    const x = cx !== undefined ? cx : (side === 0 ? 18 - (id % 4) * 18 : WORLD_W - 18 + (id % 4) * 18);
    const y = cy !== undefined ? cy : (GROUND_TOP + 16 + ((id * 29) % (GROUND_BOT - GROUND_TOP - 28)));
    const mineIdx = type === 'miner'
      ? MINES.findIndex((m, idx) => m.side === side && !state.units.some(u => u.hp > 0 && u.mine === idx))
      : -1;

    state.units.push({
      id, side, type, x, y,
      hp: spec.hp, maxHp: spec.hp,
      shieldHp: 0, shieldTimer: 0,
      slowTimer: 0, stunTimer: 0,
      lastCombatTime: -99,
      facing: side === 0 ? 1 : -1,
      action: 'idle',
      frame: 0,
      animAcc: 0,
      cd: 0.3 + Math.random() * 0.3,
      specialCd: 2.0 + Math.random() * 2.0,
      swordBlockCd: 0,
      actionLock: 0,
      hitDealt: false,
      leapTargetX: x,
      spearState: 0, // 0=Held, 1=Stowed, 2=Thrown
      mine: mineIdx,
      hurtRetreatTimer: 0,
      committedAcross: false,
      microOrder: null,
      botRole: 'main',
      // Normalized lane depth [0..1] for crisp diagonal echelon spacing
      laneFrac: (y - GROUND_TOP) / (GROUND_BOT - GROUND_TOP),
    });
    notifyHud();
    return true;
  }

  function setAction(u, act, forceRestart = false) {
    const cfg = UNIT_CLIPS[u.type];
    if (!cfg.actions[act]) act = 'idle';
    if (u.action === act && !forceRestart) return;
    u.action = act;
    u.frame = 0;
    u.animAcc = 0;
    u.hitDealt = false;
  }

  function setOrder(ord) {
    if (!['retreat', 'defend', 'attack'].includes(ord)) return;
    state.order = ord;
    state.microOrderMode = null;
    for (const u of state.units) {
      if (u.side !== 0) continue;
      if (ord === 'retreat') u.microOrder = null;
      else if (u.microOrder && u.microOrder.type !== 'mine' && u.microOrder.type !== ord) u.microOrder = null;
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
      if (u.side === 0 && u.microOrder && u.microOrder.type === 'mine') u.microOrder = null;
    }
    state.selectedIds.clear();
    state.microOrderMode = null;
    updateCursor();
    notifyHud();
  }

  function armMicroOrder(kind) {
    if (state.selectedIds.size === 0) {
      setToast('Hãy chọn ít nhất 1 unit trước khi ra lệnh riêng!', '#e99981', 2.0);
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
    if (state.order === 'retreat') {
      setToast('Đang RÚT toàn quân (ưu tiên cao nhất)!', '#e99981', 2.2);
      return;
    }
    state.microOrderMode = state.microOrderMode === kind ? null : kind;
    state.armedSpell = null;
    updateCursor();
    notifyHud();
  }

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
    }
    if (state.enemyGold < sp.cost) return false;
    state.enemyGold -= sp.cost;
    state.botSpells[key]++;
    return true;
  }

  function armSpell(key) {
    const sp = SPELLS[key];
    if (!sp) return;
    if (state.armedSpell === key) { state.armedSpell = null; updateCursor(); notifyHud(); return; }
    if (state.spells[key] <= 0) {
      setToast(`Chưa có ${sp.name} — bấm dấu [+] góc phải trên để mua!`, '#e99981', 2.2);
      return;
    }
    // Instant self-cast spells like Khiên Tượng trigger immediately on own Statue!
    if (sp.instant) {
      castSpellAt(key, STATUE_L, 268, 0, false);
      return;
    }
    state.armedSpell = key;
    state.microOrderMode = null;
    updateCursor();
    notifyHud();
  }

  // Cast directional spell (enforces getSpellXBounds: free on own half, capped at furthest ally + 1 GIANT_H on enemy half!)
  function castSpellAt(key, wx, wy, side = 0, freeCast = false) {
    const sp = SPELLS[key];
    if (!sp) return false;
    if (!sp.instant) {
      const bounds = getSpellXBounds(side);
      if (side === 0 && wx > bounds.maxX + 8) {
        setToast('Ngoài tầm phép! Sang nửa địch chỉ cast tối đa quân cao nhất + 1 chiều cao Giant.', '#e99981', 2.4);
        return false;
      }
      wx = Math.max(bounds.minX, Math.min(bounds.maxX, wx));
    }
    if (!freeCast) {
      const stock = side === 0 ? state.spells : state.botSpells;
      if (stock[key] <= 0) return false;
      stock[key]--;
    }
    const tx = Math.max(40, Math.min(WORLD_W - 40, wx));
    const ty = Math.max(GROUND_TOP + 8, Math.min(GROUND_BOT - 6, wy || 286));

    if (key === 'shield') {
      // Unit Shield lasts 30s — shown ONLY as a crisp blue bar above unit HP bar (zero clutter!)
      let buffed = 0;
      for (const u of state.units) {
        if (u.side === side && u.hp > 0 && Math.hypot(u.x - tx, (u.y - ty) * 1.25) <= sp.radius) {
          u.shieldHp = Math.min(180, u.shieldHp + 120);
          u.shieldTimer = 30.0;
          buffed++;
        }
      }
      spawnSparkBurst(tx, ty - 22, 0, 10, ['#e6fdff', '#6ef2ff', '#81c8cb']);
      addPopup(tx, ty - 10, side === 0 ? `KHIÊN QUÂN (+${buffed})` : 'ĐỊCH KHIÊN QUÂN', '#6ef2ff');
    } else if (key === 'statueShield') {
      // NEW Statue Shield: 360° glowing divine-shield dome around own Statue (+450 barrier, max 600, 15s)
      const sx = side === 0 ? STATUE_L : STATUE_R;
      state.statueShieldHp[side] = Math.min(MAX_STATUE_SHIELD, state.statueShieldHp[side] + 450);
      state.statueShieldTimer[side] = 15.0;
      spawnSparkBurst(sx, 240, 0, 14, side === 0 ? ['#ffffff', '#bae6fd', '#38bdf8'] : ['#ffffff', '#fecaca', '#ef4444']);
      addPopup(sx, 250, side === 0 ? 'KHIÊN TƯỢNG +450!' : 'BOT KHIÊN TƯỢNG!', side === 0 ? '#38bdf8' : '#f87171');
      setToast(side === 0 ? 'Đã bật KHIÊN TƯỢNG (+450 giáp / 15s)!' : 'BOT kích hoạt KHIÊN TƯỢNG bảo vệ!', side === 0 ? '#38bdf8' : '#f87171', 2.4);
    } else if (key === 'slow') {
      // Erupting Jagged Ice Spikes: slows 50% AND deals light frost DoT (8 dmg/s)!
      state.iceZones.push({ side, x: tx, y: ty, radius: sp.radius, life: 5.0, frame: 0, acc: 0, dotAcc: 0 });
      spawnSparkBurst(tx, ty - 16, 0, 10, ['#ffffff', '#9ad4ff', '#4b8fe8']);
      addPopup(tx, ty - 10, side === 0 ? 'BĂNG GAI -50%' : 'ĐỊCH BĂNG GAI', '#78d2ff');
    } else if (key === 'lightning') {
      // Sky-to-Ground Thunderbolt VFX (10f @ 128x256)
      state.lightnings.push({ x: tx, y: ty, frame: 0, acc: 0 });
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
      // Brand-new Mushroom Cloud Explosion VFX (14f @ 192x176) — distinct from Mage!
      state.mushrooms.push({ x: tx, y: ty, frame: 0, acc: 0 });
      shake = Math.min(9, shake + 6.5);
      for (const u of state.units) {
        if (u.side !== side && u.hp > 0 && Math.hypot(u.x - tx, (u.y - ty) * 1.35) <= sp.radius) {
          damageUnit(u, 130, tx, true);
        }
      }
      damageStatueIfNear(1 - side, tx, sp.radius + 14, 95);
    }

    if (side === 0) {
      state.armedSpell = null;
      updateCursor();
      notifyHud();
    }
    return true;
  }

  // Helper: Check if a side has combat units actively fighting right now (prevents wasting 30s Shield when idle!)
  function isInActiveCombat(side) {
    const friends = state.units.filter(u => u.side === side && u.type !== 'miner' && u.hp > 0);
    const enemies = state.units.filter(u => u.side !== side && u.hp > 0);
    for (const f of friends) {
      if (state.time - f.lastCombatTime < 2.2) return true;
      for (const e of enemies) {
        if (Math.abs(f.x - e.x) < 110) return true;
      }
    }
    return false;
  }

  function weightedPick(weights) {
    let total = 0;
    for (const [, w] of weights) total += w;
    if (total <= 0) return weights[0][0];
    let r = Math.random() * total;
    for (const [k, w] of weights) {
      r -= w;
      if (r <= 0) return k;
    }
    return weights[weights.length - 1][0];
  }

  function updateCursor() {
    if (state.armedSpell || state.microOrderMode) canvas.style.cursor = 'crosshair';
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
    // Absorb with Statue Shield ("Khiên Tượng") first!
    if (state.statueShieldHp[targetSide] > 0) {
      const abs = Math.min(state.statueShieldHp[targetSide], dmg);
      state.statueShieldHp[targetSide] -= abs;
      dmg -= abs;
      spawnSparkBurst(sx + (targetSide === 0 ? 18 : -18), 235, targetSide === 0 ? 1 : -1, 6, targetSide === 0 ? ['#ffffff', '#bae6fd', '#38bdf8'] : ['#ffffff', '#fecaca', '#ef4444']);
      if (dmg <= 0) {
        addPopup(sx, 250, 'KHIÊN TƯỢNG!', targetSide === 0 ? '#38bdf8' : '#f87171');
        return true;
      }
    }
    const before = state.hp[targetSide];
    state.hp[targetSide] = Math.max(0, before - dmg);
    const dealt = before - state.hp[targetSide];
    const attackerSide = 1 - targetSide;
    const smallReward = Math.round(dealt * 0.35);
    if (attackerSide === 0) state.gold += smallReward;
    else state.enemyGold += smallReward;
    addPopup(sx, 260, `-${dealt}`, '#ff5d4d');

    const ratio = state.hp[targetSide] / MAX_STATUE_HP;
    const ms = state.hpMilestones[targetSide];
    while (ms.length && ratio <= ms[0]) {
      const crossed = ms.shift();
      if (attackerSide === 0) state.gold += 250;
      else state.enemyGold += 250;
      setToast(`${attackerSide === 0 ? 'BẠN' : 'BOT'} phá mốc ${Math.round(crossed * 100)}% tượng! (+250◆)`, attackerSide === 0 ? '#81c8cb' : '#e99981', 2.8);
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
    target.lastCombatTime = state.time;
    // Miner hit by enemy -> immediately retreats to Safe Zone even when friendly troops are nearby!
    if (target.type === 'miner') {
      target.hurtRetreatTimer = 6.5;
    }

    if (target.shieldHp > 0) {
      const abs = Math.min(target.shieldHp, dmg);
      target.shieldHp -= abs;
      dmg -= abs;
      spawnSparkBurst(target.x, target.y - 30, 0, 4, ['#e6fdff', '#6ef2ff']);
      if (dmg <= 0) { addPopup(target.x, target.y, 'KHIÊN!', '#6ef2ff'); return; }
    }

    const fromFront = attackerX === undefined ? true : Math.sign(attackerX - target.x) === target.facing;
    if (!isSpell && fromFront && (target.type === 'sparta' || target.type === 'sword') && target.swordBlockCd <= 0 && target.actionLock <= 0) {
      const chance = target.type === 'sparta' ? 0.58 : 0.34;
      if (Math.random() < chance) {
        target.swordBlockCd = 2.0;
        target.actionLock = target.type === 'sparta' ? 8 / 12 : 6 / 12;
        setAction(target, 'block', true);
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

  // Ballistic Parabolic Arrow Launcher — strictly capped at maxRange = 3 * GIANT_H (288px), fast velocity, 1s ground cleanup!
  function launchBallisticArrow(archer, foes, enemyBaseX) {
    const startX = archer.x + archer.facing * 14;
    const startY = archer.y - 30;
    const dir = archer.facing;
    const maxRange = SPECS.archer.range; // Strictly 3 * GIANT_H = 288px!

    // Check if an enemy is right in melee range -> fast flat direct shot!
    const nearFoe = foes.find(f => Math.abs(f.x - archer.x) <= 95);
    let targetX, targetY, isArc;

    if (nearFoe) {
      targetX = nearFoe.x;
      targetY = nearFoe.y;
      isArc = false;
    } else {
      // Strictly filter ONLY enemies within maxRange (no cross-map auto-targeting!)
      const inRange = foes.filter(f => {
        const dx = (f.x - archer.x) * dir;
        return dx > 12 && dx <= maxRange;
      });
      const backliners = inRange.filter(f => SPECS[f.type].ranged);
      const chosen = backliners.length > 0
        ? backliners[Math.floor(Math.random() * backliners.length)]
        : inRange[0];
      if (chosen) {
        targetX = chosen.x;
        targetY = chosen.y;
      } else if (Math.abs(enemyBaseX - archer.x) <= maxRange + 24) {
        targetX = enemyBaseX;
        targetY = 262;
      } else {
        // Nothing within 3*GIANT_H -> fire max-range volley capped strictly at maxRange
        targetX = archer.x + dir * maxRange;
        targetY = archer.y;
      }
      isArc = Math.abs(targetX - startX) > 95;
    }

    // Clamp horizontal travel strictly to <= maxRange (3 * GIANT_H = 288px)
    const dx = Math.max(36, Math.min(maxRange, Math.abs(targetX - startX)));
    let vx, vy;
    if (!isArc) {
      // Crisp, fast close-range flat shot
      const spd = 560;
      const ang = (3 + Math.random() * 3) * (Math.PI / 180);
      vx = dir * Math.cos(ang) * spd;
      vy = -Math.sin(ang) * spd;
    } else {
      // Fast, athletic Quadrant-I parabolic arc (0.26s..0.58s flight time)
      const flightT = Math.max(0.26, Math.min(0.58, dx / 460));
      vx = dir * (dx / flightT);
      vy = ((targetY - 22 - startY) - 0.5 * ARROW_GRAVITY * flightT * flightT) / flightT;
      vy = Math.min(-42, Math.max(-360, vy));
    }

    state.arrows.push({
      side: archer.side,
      x: startX,
      y: startY,
      prevX: startX,
      prevY: startY,
      vx,
      vy,
      groundY: Math.max(GROUND_TOP + 12, Math.min(GROUND_BOT - 4, targetY)),
      isArc,
      dmg: isArc ? 20 : 12,
      stuck: false,
      stuckTimer: 1.0, // Missed arrows vanish cleanly after 1.0s!
      angle: Math.atan2(vy, vx),
    });
  }

  function castMageFireball(tx, ty, side, startX) {
    const dir = tx >= startX ? 1 : -1;
    // Strictly clamp Mage range to 2.5 * GIANT_H (240px)!
    const clampedTx = startX + dir * Math.min(SPECS.mage.range, Math.abs(tx - startX));
    state.fireballs.push({ side, x: startX, y: ty - 28, tx: clampedTx, ty, vx: dir * 320, frame: 0, acc: 0, dmg: 45 });
  }

  function spawnMageExplosion(x, y, side, dmg, radius = 72) {
    state.mageExplosions.push({ x, y, frame: 0, acc: 0 });
    shake = Math.min(7, shake + 4.0);
    if (dmg > 0) {
      for (const u of state.units) {
        if (u.side !== side && u.hp > 0 && Math.hypot(u.x - x, (u.y - y) * 1.35) <= radius) damageUnit(u, dmg, x, true);
      }
      damageStatueIfNear(1 - side, x, radius + 14, Math.round(dmg * 0.7));
    }
  }

  function spawnSupplyCrate() {
    const rewardType = Math.random() < 0.55 ? 'gold' : 'spells';
    // Drops inside wide 960px Central Clash Zone [1120..2080]
    const x = CENTER_X + Math.round((Math.random() - 0.5) * 440);
    const y = GROUND_TOP + 42 + Math.round(Math.random() * 56);
    state.crate = { x, y, dropY: 28, rewardType, carrierId: null };
    setToast(`THÍNH TIẾP TẾ RƠI Ở KHU GIAO TRANH! (${rewardType === 'gold' ? '+1000 VÀNG' : '+2 PHÉP HỖ TRỢ'})`, '#ffe173', 4.0);
  }

  // Compute diagonal staggered defense/staging X spread across [Statue -> mid-Attack] (Hình 4!)
  function getDiagonalStagingX(u, baseMinX, baseMaxX) {
    const lane = u.laneFrac; // 0 (top lane) -> 1 (bottom lane)
    // Diagonal slope: bottom-lane units step slightly further forward, top-lane slightly further back (Hình 4!)
    const diagShift = (lane - 0.5) * 76 * (u.side === 0 ? 1 : -1);
    const rankFrac = SPECS[u.type].ranged ? 0.22 : (u.type === 'giant' ? 0.72 : (0.50 + ((u.id % 5) / 10.0)));
    const rawX = baseMinX + (baseMaxX - baseMinX) * rankFrac + diagShift;
    return rawX;
  }

  // Bot Non-Stacking 4-Tier HP Buffs + Roster Training + Detailed Purchased Spell AI
  function stepBotAI(dt) {
    const botHpPct = state.hp[1] / MAX_STATUE_HP;
    const pPower = getPower(0);
    const bPower = getPower(1);
    const botCombat = state.units.filter(u => u.side === 1 && u.type !== 'miner' && u.hp > 0);
    const playerCombat = state.units.filter(u => u.side === 0 && u.type !== 'miner' && u.hp > 0);
    const playerPushingBot = playerCombat.some(u => u.x >= ATK_R - 40);

    // Non-stacking HP phase determination
    if (botHpPct > 0.75) state.botPhase = 1;
    else if (botHpPct > 0.50) state.botPhase = 2;
    else if (botHpPct > 0.25) state.botPhase = 3;
    else state.botPhase = 4;

    // 1. NON-STACKING HP-TIER BUFFS (Strictly only the active tier applies!)
    state.botTierGoldCd = Math.max(0, state.botTierGoldCd - dt);
    state.botTierFreeSpellCd = Math.max(0, state.botTierFreeSpellCd - dt);

    if (state.botPhase === 1) {
      // 75-100%: Zero extra buff!
    } else if (state.botPhase === 2) {
      // 50-75%: Bonus gold burst when attacked, 45s cooldown
      if (playerPushingBot && state.botTierGoldCd <= 0) {
        state.enemyGold += 350;
        state.botTierGoldCd = 45.0;
        setToast('BOT (50–75% HP) nhận tiếp tế vàng khẩn! (Hồi 45s)', '#e99981', 2.8);
      }
    } else if (state.botPhase === 3) {
      // 25-50%: +15 gold/s passive + 1 random FREE spell when attacked (40s CD)
      state.enemyGold += 15 * dt;
      if (playerPushingBot && state.botTierFreeSpellCd <= 0 && playerCombat.length > 0) {
        state.botTierFreeSpellCd = 40.0;
        const target = [...playerCombat].sort((a, b) => b.x - a.x)[0];
        const freeKey = ['slow', 'lightning', 'explosion'][Math.floor(Math.random() * 3)];
        castSpellAt(freeKey, target.x, target.y, 1, true);
        setToast(`BOT (25–50% HP) kích hoạt miễn phí ${SPELLS[freeKey].name}!`, '#e99981', 2.8);
      }
    } else {
      // 0-25%: +30 gold/s passive + 2 random FREE spells when attacked (40s CD)
      state.enemyGold += 30 * dt;
      if (playerPushingBot && state.botTierFreeSpellCd <= 0 && playerCombat.length > 0) {
        state.botTierFreeSpellCd = 40.0;
        const sorted = [...playerCombat].sort((a, b) => b.x - a.x);
        const k1 = ['slow', 'lightning', 'explosion'][Math.floor(Math.random() * 3)];
        const k2 = ['lightning', 'explosion', 'shield'][Math.floor(Math.random() * 3)];
        castSpellAt(k1, sorted[0].x, sorted[0].y, 1, true);
        const t2 = k2 === 'shield' && botCombat.length ? botCombat[0] : (sorted[1] || sorted[0]);
        castSpellAt(k2, t2.x, t2.y, 1, true);
        setToast('BOT (0–25% HP) xả 2 phép phòng vệ tối hậu!', '#ff6b5e', 3.0);
      }
    }

    // 2. Aggressive Tactical Decision Cycle:
    // - 0-50% HP (Phase 3/4): if Bot combat units <= 12 AND gold < 1500 -> proactively RETREAT to regroup;
    //   if gold >= 1500 -> keep recruiting & pushing according to stage!
    // - Whenever Bot leads in force (bPower >= pPower*1.15) OR unit count (+2 units), ATTACK RELENTLESSLY!
    // - Units already across CENTER_X (committedAcross) NEVER turn back (except Supply Crate collector!).
    state.botDecisionTimer -= dt;
    if (state.botDecisionTimer <= 0) {
      state.botDecisionTimer = 3.8 + Math.random() * 1.4;
      const roll = Math.random();
      const botPop = getPopUsed(1);
      const powerRatio = bPower / Math.max(16, pPower);
      const botDominant = (bPower >= 35 && powerRatio >= 1.15) || (botCombat.length >= playerCombat.length + 2 && botCombat.length >= 4);
      const enemiesInBotDef = playerCombat.some(u => u.x >= DEF_R - 60);
      const lowHpShouldRetreat = (state.botPhase === 3 || state.botPhase === 4) && botPop <= 12 && state.enemyGold < 1500;

      for (const u of botCombat) {
        if (u.committedAcross) { u.botRole = 'main'; continue; }
        u.botRole = 'main';
      }

      if (lowHpShouldRetreat) {
        state.enemyOrder = 'retreat';
      } else if (enemiesInBotDef && bPower < pPower * 0.85 && state.enemyGold < 1500) {
        state.enemyOrder = 'defend';
      } else if (botDominant) {
        state.enemyOrder = 'attack';
      } else if (state.botPhase === 1) {
        state.enemyOrder = (botCombat.length >= 5 && (powerRatio >= 0.95 || roll < 0.55)) ? 'attack' : 'defend';
      } else if (state.botPhase === 2) {
        state.enemyOrder = (bPower >= 35 && (powerRatio >= 0.78 || roll < 0.65)) ? 'attack' : 'defend';
      } else if (state.botPhase === 3) {
        state.enemyOrder = (botCombat.length >= 2 || state.enemyGold >= 1500 || roll < 0.78) ? 'attack' : 'defend';
      } else {
        state.enemyOrder = (state.enemyGold >= 1500 || (powerRatio >= 1.0 && bPower >= 50)) ? 'attack' : 'defend';
      }

      // Assign ONLY 3-5 random home-half garrison soldiers to guard; committed units across CENTER_X NEVER become guards!
      const homeEligible = botCombat.filter(u => !u.committedAcross);
      if (state.enemyOrder !== 'retreat' && homeEligible.length >= 6) {
        const shuffled = [...homeEligible].sort(() => Math.random() - 0.5);
        const wantGuards = 3 + Math.floor(Math.random() * 3); // 3..5 random guards
        if (state.enemyOrder === 'attack') {
          const guardCount = botDominant ? Math.min(wantGuards, Math.max(0, homeEligible.length - 5)) : Math.min(wantGuards, Math.max(1, homeEligible.length - 4));
          for (let i = 0; i < guardCount; i++) shuffled[i].botRole = 'guard';
        } else {
          const guardCount = Math.min(wantGuards, homeEligible.length);
          for (let i = guardCount; i < shuffled.length; i++) shuffled[i].botRole = 'scout';
        }
      } else if (state.enemyOrder === 'defend' && homeEligible.length >= 3 && !enemiesInBotDef) {
        const shuffled = [...homeEligible].sort(() => Math.random() - 0.5);
        for (let i = 0; i < Math.min(3, shuffled.length - 1); i++) shuffled[i].botRole = 'scout';
      }
    }

    // 3. Training Priority: ALWAYS Miners -> Soldiers -> (only leftover gold for Spells!)
    state.botTrainTimer -= dt;
    if (state.botTrainTimer <= 0) {
      // Recruit faster when Bot has rich gold reserves (>= 1500) during 0-50% HP surge!
      state.botTrainTimer = state.enemyGold >= 1500 ? 0.65 : 1.05;
      const stg = STAGES[state.stage];
      const bMiners = countMiners(1);
      const bMelee = botCombat.filter(u => !SPECS[u.type].ranged).length;
      const bRanged = botCombat.filter(u => SPECS[u.type].ranged).length;

      if (bMiners < 3 && state.enemyGold >= 150 && (bMiners < 2 || botCombat.length >= 2)) {
        spawn('miner', 1);
      } else if (bMiners < MAX_MINERS && botCombat.length >= 4 && state.enemyGold >= 300) {
        spawn('miner', 1);
      } else if (bRanged > 0 && bMelee < 2 && state.enemyGold >= 125) {
        spawn(state.enemyGold >= 500 && state.stage >= 3 ? 'sparta' : 'sword', 1);
      } else {
        const counts = { sword: 0, archer: 0, sparta: 0, mage: 0, giant: 0 };
        for (const u of botCombat) if (counts[u.type] !== undefined) counts[u.type]++;
        let pick = stg.focus;
        let lowestFill = Infinity;
        for (const [ut, targetW] of Object.entries(stg.ratio)) {
          const fill = counts[ut] / targetW;
          if (fill < lowestFill) { lowestFill = fill; pick = ut; }
        }
        if (Math.random() < 0.22) pick = state.botFlexUnit;
        if (state.enemyGold >= SPECS[pick].cost) spawn(pick, 1);
      }
    }

    // 4. DETAILED PURCHASED SPELL AI (Strict real gold budget! Only buys AFTER miners & core army!)
    state.recentBotDeaths = state.recentBotDeaths.filter(t => state.time - t < 6.0);
    state.botSpellTimer -= dt;
    if (state.botSpellTimer <= 0) {
      state.botSpellTimer = 4.2 + Math.random() * 2.2;
      const botPop = getPopUsed(1);
      const bMiners = countMiners(1);
      const armyReady = bMiners >= 3 && (bPower >= 60 || botPop >= 12);

      // Step A: Buy spells ONLY if economy & army threshold met and Bot truly has spare gold!
      if (armyReady && state.enemyGold >= 550) {
        const totalStock = state.botSpells.shield + state.botSpells.statueShield + state.botSpells.slow + state.botSpells.lightning + state.botSpells.explosion;
        if (totalStock < 3) {
          const buyPick = weightedPick([['slow', 26], ['lightning', 24], ['statueShield', 20], ['shield', 16], ['explosion', 14]]);
          buySpell(buyPick, 1);
        }
      }

      // Step B: Tactical Deployment Rules (probabilistic weighted choice, NEVER wastes Shield on idle defenders!)
      const inCombat = isInActiveCombat(1);
      if (playerCombat.length >= 2) {
        const frontPlayer = [...playerCombat].sort((a, b) => b.x - a.x)[0];
        const frontBot = botCombat.length ? [...botCombat].sort((a, b) => a.x - b.x)[0] : null;
        const playerCrowdingBot = playerCombat.filter(u => u.x >= ATK_R - 80).length >= 2;

        // If Player threatens Bot Statue directly and Bot owns Statue Shield, pop it!
        if (frontPlayer.x >= STATUE_R - 180 && state.statueShieldHp[1] <= 0 && state.botSpells.statueShield > 0) {
          castSpellAt('statueShield', STATUE_R, 268, 1, false);
        }

        if (state.enemyOrder === 'defend' && playerCrowdingBot) {
          // DEFENDING (never cast Shield on idle defending group!)
          let weights;
          if (frontPlayer.x >= STATUE_R - 110) {
            // Right at Bot Statue -> prioritize Mushroom Explosion!
            weights = [['explosion', 65], ['lightning', 25], ['slow', 10]];
          } else if (frontPlayer.x >= DEF_R - 40) {
            // Mid-way entering Defense -> prioritize Lightning!
            weights = [['lightning', 55], ['slow', 25], ['explosion', 20]];
          } else {
            // Far out (Center/Attack) -> prioritize Ice Spikes Slow!
            weights = [['slow', 60], ['lightning', 25], ['explosion', 15]];
          }
          const avail = weights.filter(([k]) => state.botSpells[k] > 0);
          if (avail.length) {
            const chosen = weightedPick(avail);
            castSpellAt(chosen, frontPlayer.x, frontPlayer.y, 1, false);
          }
        } else if (state.enemyOrder === 'attack' && frontBot) {
          if (frontBot.x <= DEF_L + 40) {
            // Pushing into Player Defense Zone: adapt to casualties & block Player retreat!
            const highLosses = state.recentBotDeaths.length >= 2;
            const weights = highLosses
              ? [['shield', inCombat ? 50 : 0], ['lightning', 24], ['slow', 18], ['explosion', 8]]
              : [['lightning', 36], ['slow', 34], ['explosion', 18], ['shield', inCombat ? 12 : 0]];
            const avail = weights.filter(([k, w]) => w > 0 && state.botSpells[k] > 0);
            if (avail.length) {
              const chosen = weightedPick(avail);
              const tgt = chosen === 'shield' ? frontBot : frontPlayer;
              castSpellAt(chosen, tgt.x, tgt.y, 1, false);
            }
          } else if (inCombat && frontBot.x >= ATK_L - 60 && frontBot.x <= ATK_R + 60) {
            // Heavy clash in Center Zone: Shield > Explosion > Lightning > Slow
            const weights = [['shield', 38], ['explosion', 28], ['lightning', 20], ['slow', 14]];
            const avail = weights.filter(([k]) => state.botSpells[k] > 0);
            if (avail.length) {
              const chosen = weightedPick(avail);
              const tgt = chosen === 'shield' ? frontBot : frontPlayer;
              castSpellAt(chosen, tgt.x, tgt.y, 1, false);
            }
          }
        }
      }
    }
  }

  function step(dt) {
    if (state.paused || state.winner !== null) return;
    state.time += dt;
    shake = Math.max(0, shake - dt * 20);
    if (state.toast && state.toast.life > 0) state.toast.life -= dt;

    // Tick Statue Shields ("Khiên Tượng") & looping divine-shield dome animation
    for (const s of [0, 1]) {
      if (state.statueShieldTimer[s] > 0) {
        state.statueShieldTimer[s] -= dt;
        if (state.statueShieldTimer[s] <= 0) state.statueShieldHp[s] = 0;
      }
    }
    state.statueShieldAnimAcc += dt;
    while (state.statueShieldAnimAcc >= 1 / 12) {
      state.statueShieldAnimAcc -= 1 / 12;
      state.statueShieldFrame = (state.statueShieldFrame + 1) % 16;
    }

    // Gentle ambient Frost Night snowfall drift
    for (const sf of state.snowflakes) {
      sf.x += sf.vx * dt;
      sf.y += sf.vy * dt;
      if (sf.x < 0) sf.x += VIEW_W;
      if (sf.y > VIEW_H) { sf.y -= VIEW_H; sf.x = (sf.x + 97) % VIEW_W; }
    }

    // Balanced Stick War economy: +12/s base + 35/s per active miner!
    state.gold += 12 * dt;
    state.enemyGold += 12 * dt;

    // 30s Supply Drop ("Thính") lifecycle
    if (!state.crate) {
      state.crateTimer -= dt;
      if (state.crateTimer <= 0) { state.crateTimer = 30.0; spawnSupplyCrate(); }
    } else if (state.crate.dropY < state.crate.y) {
      state.crate.dropY = Math.min(state.crate.y, state.crate.dropY + 95 * dt);
    } else if (state.crate.carrierId !== null) {
      const carrier = state.units.find(u => u.id === state.crate.carrierId && u.hp > 0);
      if (!carrier) {
        state.crate.carrierId = null;
        setToast('Lính mang thính bị hạ! Hòm thính rơi xuống đất!', '#ffe173', 2.4);
      } else {
        state.crate.x = carrier.x;
        state.crate.y = carrier.y;
        const homeStatue = carrier.side === 0 ? STATUE_L : STATUE_R;
        if (Math.abs(carrier.x - homeStatue) <= 34) {
          const rw = state.crate.rewardType;
          if (rw === 'gold') {
            if (carrier.side === 0) state.gold += 1000;
            else state.enemyGold += 1000;
          } else {
            const keys = ['shield', 'statueShield', 'slow', 'lightning', 'explosion'];
            const bag = carrier.side === 0 ? state.spells : state.botSpells;
            bag[keys[Math.floor(Math.random() * keys.length)]]++;
            bag[keys[Math.floor(Math.random() * keys.length)]]++;
          }
          state.chestBursts.push({ x: homeStatue, y: 274, frame: 0, acc: 0 });
          spawnSparkBurst(homeStatue, 250, 0, 14, ['#fffbe0', '#ffe173', '#81c8cb']);
          setToast(`${carrier.side === 0 ? 'BẠN' : 'BOT'} MANG THÍNH VỀ TƯỢNG! (${rw === 'gold' ? '+1000◆' : '+2 PHÉP'})`, carrier.side === 0 ? '#9fd28a' : '#e99981', 3.5);
          state.crate = null;
          notifyHud();
        }
      }
    }

    // Ice Spikes Zones (pixelfx ice/ice-spikes 20f @ 15fps — Slow 50% + Frost DoT 8 dmg/s!)
    for (let i = state.iceZones.length - 1; i >= 0; i--) {
      const z = state.iceZones[i];
      z.life -= dt;
      z.acc += dt;
      while (z.acc >= 1 / 15) {
        z.acc -= 1 / 15;
        if (z.life > 0.65) z.frame = Math.min(9, z.frame + 1);
        else z.frame = Math.min(19, z.frame + 1);
      }
      z.dotAcc += dt;
      const tickDmg = z.dotAcc >= 0.5;
      if (tickDmg) z.dotAcc -= 0.5;
      for (const u of state.units) {
        if (u.side !== z.side && u.hp > 0 && Math.hypot(u.x - z.x, (u.y - z.y) * 1.2) <= z.radius) {
          u.slowTimer = Math.max(u.slowTimer, 0.45);
          if (tickDmg) damageUnit(u, 4, z.x, true); // 8 dmg/s frost spike bleed
        }
      }
      if (z.life <= 0) state.iceZones.splice(i, 1);
    }

    stepBotAI(dt);

    // Precompute SINGLE closest eligible Crate Collector per side (ONLY sword / sparta / archer!)
    // Applies independently on EITHER half — chosen collector is exempt from committedAcross!
    const crateRunner = [null, null];
    if (state.crate && state.crate.dropY >= state.crate.y && state.crate.carrierId === null) {
      for (const side of [0, 1]) {
        const eligible = state.units.filter(u => {
          if (u.side !== side || u.hp <= 0) return false;
          if (!['sword', 'sparta', 'archer'].includes(u.type)) return false;
          if (side === 0) return state.order !== 'retreat' || (u.microOrder && u.microOrder.type === 'attack');
          return u.botRole !== 'guard';
        });
        if (eligible.length > 0) {
          eligible.sort((a, b) => Math.hypot(a.x - state.crate.x, a.y - state.crate.y) - Math.hypot(b.x - state.crate.x, b.y - state.crate.y));
          crateRunner[side] = eligible[0].id;
        }
      }
    }

    // Static-Anchor Defense Lines: furthest assigned Gold Mine + 1 Sword body (+32px) — ZERO jitter!
    const defFront = [getDefenseFrontX(0), getDefenseFrontX(1)];

    // Zone threats & frontlines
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
      u.hurtRetreatTimer = Math.max(0, (u.hurtRetreatTimer || 0) - dt);
      // Track Bot combat units that have crossed onto Player's half (they stay committed to fighting!)
      if (u.side === 1 && u.type !== 'miner' && u.x < CENTER_X) {
        u.committedAcross = true;
      }
      const speedMul = u.slowTimer > 0 ? 0.5 : 1.0;

      u.cd = Math.max(0, u.cd - dt * speedMul);
      u.specialCd = Math.max(0, u.specialCd - dt);
      u.swordBlockCd = Math.max(0, u.swordBlockCd - dt);
      u.actionLock = Math.max(0, u.actionLock - dt * speedMul);

      if (u.stunTimer > 0) { setAction(u, 'idle'); continue; }

      const meta = cfg.actions[u.action] || cfg.actions.idle;
      const prevFrame = u.frame;
      u.animAcc += dt * speedMul;
      while (u.animAcc >= 1 / meta.fps) {
        u.animAcc -= 1 / meta.fps;
        if (meta.loop) u.frame = (u.frame + 1) % meta.frames;
        else u.frame = Math.min(meta.frames - 1, u.frame + 1);
      }

      if (u.type === 'miner' && u.action === 'mine' && prevFrame !== 5 && u.frame === 5) {
        const m = u.mine >= 0 ? MINES[u.mine] : MINES[u.side * 4];
        spawnSparkBurst(m.x + (u.side === 0 ? -10 : 10), m.y - 12, u.facing, 7);
      }

      // Sparta re-arms thrown spear when back in home Defense Zone
      if (u.type === 'sparta' && u.spearState === 2 && u.actionLock <= 0) {
        const inHomeDef = u.side === 0 ? (u.x <= DEF_L && u.x >= SAFE_L - 10) : (u.x >= DEF_R && u.x <= SAFE_R + 10);
        if (inHomeDef) { u.spearState = 0; u.actionLock = 8 / 14; setAction(u, 'draw_spear'); continue; }
      }

      const globalOrd = u.side === 0 ? state.order : state.enemyOrder;
      const enemyBaseX = u.side === 0 ? STATUE_R : STATUE_L;
      const enemySafeLimit = u.side === 0 ? SAFE_R - 8 : SAFE_L + 8;

      // Locked combat actions
      if (u.actionLock > 0) {
        const foes = state.units
          .filter(v => v.side !== u.side && v.hp > 0)
          .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y));
        const foe = foes[0];

        if (u.action === 'leap_attack') {
          if (u.frame >= 2 && u.frame <= 7) u.x += (u.leapTargetX - u.x) * Math.min(1, dt * 7.5);
          if (u.frame >= 7 && !u.hitDealt) {
            u.hitDealt = true; shake = Math.max(shake, 2.2);
            for (const f of foes) if (Math.hypot(f.x - u.x, f.y - u.y) <= 46) damageUnit(f, 28, u.x);
          }
        } else if (u.type === 'archer' && u.action === 'attack' && u.frame >= 6 && !u.hitDealt) {
          // Archer animation strictly launches true ballistic arrow object!
          u.hitDealt = true;
          u.lastCombatTime = state.time;
          launchBallisticArrow(u, foes, enemyBaseX);
        } else if (u.type === 'sparta' && u.action === 'throw' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true; u.spearState = 2; u.lastCombatTime = state.time;
          state.spears.push({ x: u.x + u.facing * 20, y: u.y - 34, side: u.side, dir: u.facing, speed: 350, life: 0.68, dmg: 75 });
        } else if (u.type === 'mage' && u.action === 'cast_single' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time;
          const tx = foe ? foe.x : enemyBaseX;
          const ty = foe ? foe.y : u.y;
          castMageFireball(tx, ty, u.side, u.x + u.facing * 22);
        } else if (u.type === 'mage' && u.action === 'cast_aoe' && u.frame >= 6 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time;
          const rawTx = foe ? foe.x : enemyBaseX;
          const rawTy = foe ? foe.y : u.y;
          const dirM = rawTx >= u.x ? 1 : -1;
          const tx = u.x + dirM * Math.min(SPECS.mage.range, Math.abs(rawTx - u.x));
          spawnMageExplosion(tx, rawTy, u.side, 65, 72);
        } else if (u.type === 'giant' && (u.action === 'smash' || u.action === 'stomp') && u.frame >= 5 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time; shake = Math.max(shake, 5.0);
          const radius = u.action === 'smash' ? 74 : 62;
          let hitAny = false;
          for (const f of foes) {
            if (Math.hypot(f.x - (u.x + u.facing * 24), f.y - u.y) <= radius) {
              damageUnit(f, u.action === 'smash' ? spec.dmg : 30, u.x);
              hitAny = true;
            }
          }
          if (!hitAny) damageStatueIfNear(1 - u.side, u.x, spec.range + 48, spec.dmg);
        } else if (u.type !== 'archer' && ['attack', 'jab', 'slash_down', 'slash_jab'].includes(u.action) && u.frame >= 3 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time;
          const dmgVal = u.type === 'sparta' && u.action !== 'jab' ? 18 : spec.dmg;
          if (foe && Math.hypot(foe.x - u.x, foe.y - u.y) <= spec.range + 20) {
            damageUnit(foe, dmgVal, u.x);
            if (u.action === 'jab') foe.slowTimer = Math.max(foe.slowTimer, 1.8);
          } else {
            damageStatueIfNear(1 - u.side, u.x, spec.range + 48, dmgVal);
          }
        }
        continue;
      }

      // 1. MINER LOGIC
      if (u.type === 'miner') {
        const m = u.mine >= 0 ? MINES[u.mine] : MINES[u.side * 4];
        const isSafeMine = m.zone === 'safe';
        const isForcedMicro = u.side === 0 && state.selectedIds.has(u.id) && u.microOrder && u.microOrder.type === 'mine';
        const defThreat = enemiesInDef[u.side] > 0 && !(alliesInDef[u.side] >= enemiesInDef[u.side] * 2);
        // Miner hit by enemy ALWAYS retreats automatically (even when friendly troops are present!) unless forced-mine!
        const mustRetreat = globalOrd === 'retreat' || (!isForcedMicro && (u.hurtRetreatTimer > 0 || (!isSafeMine && defThreat)));

        // Sheltered miners wait deeply in Safe Zone (behind camera margin if needed!)
        const gx = mustRetreat ? (u.side === 0 ? -24 - (u.id % 4) * 14 : WORLD_W + 24 + (u.id % 4) * 14) : (m.x + (u.side === 0 ? -44 : 44));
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
          if (u.side === 0) state.gold += 35 * dt;
          else state.enemyGold += 35 * dt;
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
        continue;
      }

      // 2. SUPPLY CRATE CARRIER -> sprint home to own Statue center! (Exempt from committedAcross & retreat!)
      if (state.crate && state.crate.carrierId === u.id) {
        const homeStatue = u.side === 0 ? STATUE_L : STATUE_R;
        const dx = homeStatue - u.x;
        u.facing = Math.sign(dx) || (u.side === 0 ? -1 : 1);
        u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.08 * speedMul * dt);
        setAction(u, spec.moveAct);
        continue;
      }

      // 2B. SINGLE CLOSEST ELIGIBLE COLLECTOR RUNS FOR CRATE (Exempt from committedAcross & Bot retreat!)
      if (state.crate && state.crate.carrierId === null && crateRunner[u.side] === u.id) {
        const cdx = state.crate.x - u.x, cdy = state.crate.y - u.y, cd = Math.hypot(cdx, cdy);
        if (cd <= 22) {
          state.crate.carrierId = u.id;
          setToast(`${u.side === 0 ? 'QUÂN BẠN' : 'QUÂN BOT'} (${spec.name}) đã nhặt thính! Đang chạy về tượng!`, '#ffe173', 2.4);
          continue;
        }
        u.facing = Math.sign(cdx) || u.facing;
        u.x += (cdx / cd) * Math.min(cd, spec.speed * 1.12 * speedMul * dt);
        u.y += (cdy / cd) * Math.min(cd, spec.speed * 0.7 * speedMul * dt);
        setAction(u, spec.moveAct);
        continue;
      }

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

      // 3. HALF-WIDTH SAFE ZONE SHELTER (Bot units already committedAcross on Player half do NOT turn back!)
      const inOwnSafe = u.side === 0 ? u.x <= SAFE_L : u.x >= SAFE_R;
      const playerRangedWaitMelee = u.side === 0 && spec.ranged && globalOrd !== 'retreat' && inOwnSafe &&
        meleeOutOfSafe[0] < 1 &&
        state.units.some(m => m.side === 0 && m.type !== 'miner' && !SPECS[m.type].ranged && m.hp > 0 && m.x <= SAFE_L + 10);
      const shouldRetreat = globalOrd === 'retreat' && !(u.side === 1 && u.committedAcross);

      if (shouldRetreat || playerRangedWaitMelee) {
        const edgeX = u.side === 0
          ? (spec.ranged ? (68 + (u.laneFrac - 0.5) * 28) : (-20 - (u.id % 5) * 16))
          : (spec.ranged ? (WORLD_W - 68 - (u.laneFrac - 0.5) * 28) : (WORLD_W + 20 + (u.id % 5) * 16));
        const dx = edgeX - u.x;
        if (spec.ranged && Math.abs(dx) <= 22 && foe && foeDist <= spec.range + 30) {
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

      // 5. COMBAT & STATIC-ANCHOR DEFENSE ECHELON POSITIONING
      // Bot units already committed across CENTER_X ALWAYS stay on 'attack' (never awkwardly retreat mid-fight!)
      const effOrd = u.side === 0
        ? ((u.microOrder && u.microOrder.type !== 'mine') ? u.microOrder.type : globalOrd)
        : (u.committedAcross ? 'attack' : (u.botRole === 'scout' ? 'attack' : (u.botRole === 'guard' ? 'defend' : globalOrd)));

      if (u.type === 'sparta' && u.spearState === 0 && foe && foeDist > 75 && foeDist < 160 && effOrd === 'attack' && u.specialCd <= 0) {
        u.facing = Math.sign(foe.x - u.x) || 1;
        u.specialCd = 6.0; u.actionLock = 8 / 16; setAction(u, 'throw', true); continue;
      }
      if (u.type === 'sword' && foe && foeDist > 56 && foeDist < 96 && u.specialCd <= 0 && effOrd === 'attack') {
        u.facing = Math.sign(foe.x - u.x) || 1;
        u.specialCd = 4.8; u.actionLock = 12 / 16;
        u.leapTargetX = Math.max(SAFE_L + 10, Math.min(SAFE_R - 10, foe.x - u.facing * 18));
        setAction(u, 'leap_attack', true); continue;
      }

      const distToStatue = Math.abs(enemyBaseX - u.x);
      const canHitStatue = effOrd === 'attack' && distToStatue <= spec.range + (spec.ranged ? 18 : 42);
      const foeInRange = foe && foeDist <= (spec.ranged ? spec.range : spec.range + 6);
      if (foeInRange || canHitStatue) {
        u.facing = foeInRange ? (Math.sign(foe.x - u.x) || 1) : (u.side === 0 ? 1 : -1);
        triggerAttack(u, spec, cfg, foeInRange ? foe : null, foeInRange ? foeDist : distToStatue);
      } else {
        let gx;
        let gy = u.y;
        let engagingFoe = false;
        if (u.side === 0 && u.microOrder && u.microOrder.x !== undefined) {
          gx = u.microOrder.x + (u.laneFrac - 0.5) * 44;
          if (u.microOrder.type === 'attack' && foe && Math.abs(foe.x - u.microOrder.x) < 180) {
            gx = foe.x; gy = foe.y; engagingFoe = true;
          }
        } else if (effOrd === 'defend') {
          // Static-Anchor Defense Front = furthest assigned Gold Mine + 1 Sword body (NEVER jitters when miners walk!)
          const frontX = defFront[u.side];
          const defTarget = u.side === 0
            ? getDiagonalStagingX(u, Math.max(STATUE_L + 20, frontX - 240), frontX)
            : getDiagonalStagingX(u, Math.min(STATUE_R - 20, frontX + 240), frontX);
          const foeThreateningDef = foe && (u.side === 0 ? foe.x <= frontX + 100 : foe.x >= frontX - 100);
          if (foe && (foeThreateningDef || Math.abs(foe.x - defTarget) < 200)) {
            gx = foe.x; gy = foe.y; engagingFoe = true;
          } else {
            gx = defTarget;
          }
        } else {
          // Attack advance: close straight into closest enemy (no Y-deadzone offset!), or march to enemy Statue!
          if (foe && Math.abs(foe.x - u.x) <= Math.abs(enemyBaseX - u.x) + 45) {
            const standOff = spec.ranged ? spec.range * 0.82 : Math.max(8, spec.range * 0.55);
            const approachDir = Math.sign(foe.x - u.x) || (u.side === 0 ? 1 : -1);
            gx = foe.x - approachDir * standOff;
            gy = foe.y;
            engagingFoe = true;
          } else {
            gx = enemyBaseX - (u.side === 0 ? 1 : -1) * Math.max(12, spec.range * 0.65);
            gy = 264 + (u.laneFrac - 0.5) * 32;
          }
        }

        if (spec.ranged && meleeOutOfSafe[u.side] > 0 && effOrd === 'attack' && !engagingFoe) {
          if (u.side === 0) gx = Math.min(gx, meleeFrontX[0] - 78 + (u.laneFrac - 0.5) * 44);
          else gx = Math.max(gx, meleeFrontX[1] + 78 - (u.laneFrac - 0.5) * 44);
        }

        if (u.side === 0) gx = Math.min(gx, enemySafeLimit);
        else gx = Math.max(gx, enemySafeLimit);

        // Unified X/Y closing distance (full Y speed when engaging a foe -> ZERO Y-deadzone!)
        const dx = gx - u.x;
        const dy = engagingFoe ? (gy - u.y) : (gy - u.y) * 0.6;
        const d = Math.hypot(dx, dy);
        const stopTol = engagingFoe ? 2.5 : 5.5;
        if (d > stopTol) {
          u.facing = Math.sign(dx) || (foe && engagingFoe ? Math.sign(foe.x - u.x) : u.facing) || (u.side === 0 ? 1 : -1);
          u.x += (dx / d) * Math.min(d, spec.speed * speedMul * dt);
          const ySpd = engagingFoe ? spec.speed * 0.92 : spec.speed * 0.62;
          u.y = Math.max(GROUND_TOP + 14, Math.min(GROUND_BOT - 8, u.y + (dy / d) * Math.min(d, ySpd * speedMul * dt)));
          u.laneFrac = (u.y - GROUND_TOP) / (GROUND_BOT - GROUND_TOP);
          setAction(u, spec.moveAct);
        } else {
          u.facing = (foe && engagingFoe) ? (Math.sign(foe.x - u.x) || (u.side === 0 ? 1 : -1)) : (u.side === 0 ? 1 : -1);
          setAction(u, 'idle');
        }
      }
      // Subtle same-side melee separation so stacked fighters fan out naturally during clashes
      if (!spec.ranged && u.type !== 'miner') {
        for (const other of state.units) {
          if (other === u || other.side !== u.side || other.hp <= 0 || other.type === 'miner') continue;
          const sdx = u.x - other.x, sdy = u.y - other.y;
          const sd = Math.hypot(sdx, sdy);
          if (sd > 0.01 && sd < 12) {
            const push = (12 - sd) * 1.4 * dt;
            u.x = Math.max(SAFE_L - 120, Math.min(SAFE_R + 120, u.x + (sdx / sd) * push));
            u.y = Math.max(GROUND_TOP + 14, Math.min(GROUND_BOT - 8, u.y + (sdy / sd) * push * 0.85));
          }
        }
      }
    }

    // Death & corpses
    for (let i = state.units.length - 1; i >= 0; i--) {
      const u = state.units[i];
      if (u.hp <= 0) {
        if (u.side === 1 && u.type !== 'miner') state.recentBotDeaths.push(state.time);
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

    // BALLISTIC PARABOLIC ARROWS (true hitboxes + 5s ground sticking on miss!)
    for (let i = state.arrows.length - 1; i >= 0; i--) {
      const a = state.arrows[i];
      if (a.stuck) {
        a.stuckTimer -= dt;
        if (a.stuckTimer <= 0) state.arrows.splice(i, 1);
        continue;
      }
      a.prevX = a.x;
      a.prevY = a.y;
      a.x += a.vx * dt;
      a.y += a.vy * dt;
      a.vy += ARROW_GRAVITY * dt;
      a.angle = Math.atan2(a.vy, a.vx);

      // Only deal damage on real physical collision (arc arrows fly OVER frontliners while high!)
      const hit = state.units.find(u => {
        if (u.side === a.side || u.hp <= 0) return false;
        const hTop = u.type === 'giant' ? u.y - 98 : u.y - 52;
        return Math.abs(u.x - a.x) <= (u.type === 'giant' ? 22 : 13) && a.y >= hTop && a.y <= u.y + 4;
      });
      if (hit) {
        // Plunging arrow hitting near head deals bonus crit!
        const headHit = a.isArc && a.vy > 40 && a.y < hit.y - 34;
        damageUnit(hit, headHit ? 26 : a.dmg, a.x);
        state.arrows.splice(i, 1);
      } else if (damageStatueIfNear(1 - a.side, a.x, 24, a.dmg)) {
        state.arrows.splice(i, 1);
      } else if (a.y >= a.groundY) {
        // Missed arrow embeds briefly in snow and deletes itself within 1.0s!
        a.y = a.groundY;
        a.stuck = true;
        a.stuckTimer = 1.0;
      } else if (a.x < -160 || a.x > WORLD_W + 160) {
        state.arrows.splice(i, 1);
      }
    }

    // Thrown Spartan spears
    for (let i = state.spears.length - 1; i >= 0; i--) {
      const p = state.spears[i];
      p.x += p.dir * p.speed * dt;
      p.life -= dt;
      const hit = state.units.find(u => u.side !== p.side && u.hp > 0 && Math.abs(u.x - p.x) < 16 && Math.abs(u.y - 26 - p.y) < 30);
      if (hit) { damageUnit(hit, p.dmg, p.x); state.spears.splice(i, 1); }
      else if (damageStatueIfNear(1 - p.side, p.x, 26, Math.round(p.dmg * 0.6))) state.spears.splice(i, 1);
      else if (p.life <= 0) state.spears.splice(i, 1);
    }

    // Mage Fireballs & Explosions
    for (let i = state.fireballs.length - 1; i >= 0; i--) {
      const f = state.fireballs[i];
      f.x += f.vx * dt;
      f.acc += dt;
      while (f.acc >= 1 / 24) { f.acc -= 1 / 24; f.frame = (f.frame + 1) % 29; }
      const passed = f.vx > 0 ? f.x >= f.tx : f.x <= f.tx;
      const hit = state.units.find(u => u.side !== f.side && u.hp > 0 && Math.abs(u.x - f.x) < 18 && Math.abs(u.y - f.ty) < 38);
      if (passed || hit) {
        spawnMageExplosion(hit ? hit.x : f.tx, hit ? hit.y : f.ty, f.side, f.dmg, 64);
        state.fireballs.splice(i, 1);
      }
    }
    for (let i = state.mageExplosions.length - 1; i >= 0; i--) {
      const e = state.mageExplosions[i];
      e.acc += dt;
      while (e.acc >= 1 / 34) { e.acc -= 1 / 34; e.frame++; }
      if (e.frame >= 112) state.mageExplosions.splice(i, 1);
    }
    // X-Stem Mushroom Explosion VFX (24f @ 14fps)
    for (let i = state.mushrooms.length - 1; i >= 0; i--) {
      const m = state.mushrooms[i];
      m.acc += dt;
      while (m.acc >= 1 / 14) { m.acc -= 1 / 14; m.frame++; }
      if (m.frame >= 24) state.mushrooms.splice(i, 1);
    }
    // Sky Lightning Strike VFX (20f @ 16fps)
    for (let i = state.lightnings.length - 1; i >= 0; i--) {
      const lt = state.lightnings[i];
      lt.acc += dt;
      while (lt.acc >= 1 / 16) { lt.acc -= 1 / 16; lt.frame++; }
      if (lt.frame >= 20) state.lightnings.splice(i, 1);
    }
    // Supply Crate Chest Open Burst VFX (18f @ 14fps)
    for (let i = state.chestBursts.length - 1; i >= 0; i--) {
      const cb = state.chestBursts[i];
      cb.acc += dt;
      while (cb.acc >= 1 / 14) { cb.acc -= 1 / 14; cb.frame++; }
      if (cb.frame >= 18) state.chestBursts.splice(i, 1);
    }
    for (let i = state.popups.length - 1; i >= 0; i--) {
      state.popups[i].y -= 24 * dt;
      state.popups[i].life -= dt;
      if (state.popups[i].life <= 0) state.popups.splice(i, 1);
    }
    for (let i = state.sparks.length - 1; i >= 0; i--) {
      const sp = state.sparks[i];
      sp.life -= dt;
      if (sp.kind === 'dot') { sp.x += sp.vx * dt; sp.y += sp.vy * dt; sp.vy += 240 * dt; }
      if (sp.life <= 0) state.sparks.splice(i, 1);
    }
  }

  function triggerAttack(u, spec, cfg, foe, foeDist) {
    if (u.cd > 0) { setAction(u, 'idle'); return; }
    // CRITICAL: Always pass forceRestart=true so consecutive attacks ALWAYS reset frame=0 & hitDealt=false!
    if (u.type === 'sword') {
      u.cd = 0.62; u.actionLock = 10 / 18; setAction(u, 'attack', true);
    } else if (u.type === 'archer') {
      u.cd = 1.35; u.actionLock = 10 / 16; setAction(u, 'attack', true);
    } else if (u.type === 'sparta') {
      if (u.spearState === 0 && foe && foeDist < 22) {
        u.spearState = 1; u.cd = 0.62; u.actionLock = 8 / 14; setAction(u, 'draw_sword', true);
      } else if (u.spearState === 0) {
        u.cd = 1.05; u.actionLock = 6 / 16; setAction(u, 'jab', true);
      } else {
        u.cd = 0.62;
        const act = Math.random() < 0.5 ? 'slash_down' : 'slash_jab';
        u.actionLock = cfg.actions[act].frames / cfg.actions[act].fps;
        setAction(u, act, true);
      }
    } else if (u.type === 'mage') {
      u.cd = 2.4;
      const act = u.specialCd <= 0 ? 'cast_aoe' : 'cast_single';
      if (act === 'cast_aoe') u.specialCd = 6.5;
      u.actionLock = cfg.actions[act].frames / cfg.actions[act].fps;
      setAction(u, act, true);
    } else if (u.type === 'giant') {
      u.cd = 1.65;
      const act = Math.random() < 0.65 ? 'smash' : 'stomp';
      u.actionLock = 10 / 14;
      setAction(u, act, true);
    }
  }

  function drawUnitSprite(type, side, act, frame, x, y, facing, alpha = 1) {
    const cfg = UNIT_CLIPS[type];
    const bank = sheets[side][type];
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
    ctx.fillStyle = u.side === 0 ? '#43d957' : '#e8382c';
    ctx.fillRect(Math.round(x - w / 2 + 1), y + 1, Math.max(1, Math.round((w - 2) * (u.hp / u.maxHp))), 2);
    // Clean cyan shield bar directly above HP bar (NO noisy body circle!)
    if (u.shieldHp > 0) {
      ctx.fillStyle = '#090d12'; ctx.fillRect(Math.round(x - w / 2), y - 4, w, 4);
      ctx.fillStyle = '#6ef2ff';
      ctx.fillRect(Math.round(x - w / 2 + 1), y - 3, Math.max(2, Math.round((w - 2) * Math.min(1, u.shieldHp / 120))), 2);
    }
  }

  function drawStatue(x, y, side, hp) {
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
    // Render 360° glowing divine-shield dome when Statue Shield ("Khiên Tượng") is active!
    const shHp = state.statueShieldHp[side] || 0;
    if (shHp > 0) {
      const shIm = side === 1 ? vfx.statueShieldEnemy : vfx.statueShieldPlayer;
      if (shIm && shIm.complete && shIm.naturalWidth) {
        const sc = 1.92;
        const dw = Math.round(88 * sc), dh = Math.round(84 * sc);
        ctx.drawImage(
          shIm,
          state.statueShieldFrame * 88, 0, 88, 84,
          Math.round(x - dw / 2), Math.round(y - dh + 26), dw, dh
        );
      }
      // Crisp blue shield bar directly above Statue HP bar
      ctx.fillStyle = '#080d10'; ctx.fillRect(x - 36, y - 142, 72, 6);
      ctx.fillStyle = side === 0 ? '#38bdf8' : '#f87171';
      ctx.fillRect(x - 35, y - 141, Math.max(2, Math.round(70 * Math.min(1, shHp / MAX_STATUE_SHIELD))), 4);
    }
    ctx.fillStyle = '#080d10'; ctx.fillRect(x - 36, y - 134, 72, 7);
    ctx.fillStyle = side === 0 ? '#81c8cb' : '#e99981';
    ctx.fillRect(x - 35, y - 133, Math.max(0, Math.round(70 * (hp / MAX_STATUE_HP))), 5);
    ctx.fillStyle = '#080d10';
    for (const m of [0.25, 0.5, 0.75]) ctx.fillRect(x - 35 + Math.round(70 * m), y - 134, 1, 7);
  }

  function drawStakes(x, y, dir, useAlt = false) {
    const im = useAlt && props.stakesAlt.complete && props.stakesAlt.naturalWidth ? props.stakesAlt : props.stakes;
    if (!im || !im.complete || !im.naturalWidth) return;
    // HD extracted prop (157x108 / 117x97) drawn at 0.44 logical scale = crisp 1:1 HD pixels on 1280x720!
    const sc = 0.44;
    const dw = Math.round(im.naturalWidth * sc), dh = Math.round(im.naturalHeight * sc);
    ctx.save();
    ctx.translate(Math.round(x), Math.round(y));
    ctx.fillStyle = 'rgba(12, 26, 38, 0.20)'; ctx.fillRect(-Math.round(dw * 0.42), -2, Math.round(dw * 0.84), 4);
    if (dir < 0) ctx.scale(-1, 1);
    ctx.drawImage(im, -Math.round(dw * 0.45), -dh + 3, dw, dh);
    ctx.restore();
  }

  function render() {
    const maxCam = WORLD_W - VIEW_W;
    targetCamX = Math.max(0, Math.min(maxCam, targetCamX));
    camX += (targetCamX - camX) * 0.16;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, VIEW_W * RENDER_SCALE, VIEW_H * RENDER_SCALE);

    const sx = shake > 0.2 ? Math.round((Math.random() - 0.5) * shake) : 0;
    const sy = shake > 0.2 ? Math.round((Math.random() - 0.5) * shake) : 0;

    ctx.save();
    ctx.scale(RENDER_SCALE, RENDER_SCALE);
    ctx.translate(sx, sy);

    if (mapLayers.sky.complete && mapLayers.sky.naturalWidth) {
      ctx.fillStyle = '#0b192c'; ctx.fillRect(0, 0, VIEW_W, VIEW_H);
      // 1280x720 HD sky drawn 1:1 into VIEW_W x VIEW_H logical space!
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

    ctx.save();
    ctx.translate(-Math.round(camX), 0);

    // Y-sorted render queue: 2 distinct Barricade Stakes rows + Statues + 8 Gold Mines + Ice Spikes + Crate + Corpses + Units!
    const queue = [
      { y: 252, fn() { drawStakes(SAFE_L - 4, 252, 1, true); drawStakes(SAFE_R + 4, 252, -1, true); } },
      { y: 318, fn() { drawStakes(SAFE_L + 6, 318, 1, false); drawStakes(SAFE_R - 6, 318, -1, false); } },
      { y: 268, fn() { drawStatue(STATUE_L, 268, 0, state.hp[0]); drawStatue(STATUE_R, 268, 1, state.hp[1]); } },
    ];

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

    // Erupting Ice Spikes VFX (pixelfx ice/ice-spikes 20f @ 264x112)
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

    // Supply Drop ("Thính") crate — crisp 1:1 HD 2D Side-View Parachute & Square Crate!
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
            const sc = 0.46; // 100x128 HD -> 46x59 logical = 92x118 HD px
            const dw = Math.round(props.supplyParachute.naturalWidth * sc);
            const dh = Math.round(props.supplyParachute.naturalHeight * sc);
            ctx.drawImage(props.supplyParachute, cx + sway - Math.round(dw / 2), cy - dh + 3, dw, dh);
          } else if (props.supplyLanded.complete && props.supplyLanded.naturalWidth) {
            const sc = 0.46; // 54x52 HD -> 25x24 logical = 50x48 HD px (zero snow clump, zero specks!)
            const dw = Math.round(props.supplyLanded.naturalWidth * sc);
            const dh = Math.round(props.supplyLanded.naturalHeight * sc);
            ctx.drawImage(props.supplyLanded, cx - Math.round(dw / 2), cy - dh + 2, dw, dh);
            // Crisp bobbing pixel chevron pointer ▼ above crate (replaces crude T-block!)
            const bob = Math.round(Math.sin(state.time * 6) * 2.5);
            const py = cy - dh - 10 + bob;
            ctx.fillStyle = '#080d10';
            ctx.fillRect(cx - 5, py - 1, 10, 3);
            ctx.fillRect(cx - 3, py + 2, 6, 2);
            ctx.fillRect(cx - 1, py + 4, 2, 2);
            ctx.fillStyle = cr.rewardType === 'gold' ? '#ffe173' : '#7ae7ff';
            ctx.fillRect(cx - 4, py, 8, 2);
            ctx.fillRect(cx - 2, py + 2, 4, 2);
            ctx.fillRect(cx - 1, py + 4, 2, 1);
          }
        },
      });
    }

    // Ground-stuck HD arrows (80x28 -> 34x12 logical = 68x24 HD px, fade cleanly!)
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
          if (state.crate && state.crate.carrierId === u.id) {
            const cy = y + UNIT_CLIPS[u.type].headY - 22 + Math.round(Math.sin(state.time * 7) * 2);
            if (props.supplyLanded.complete && props.supplyLanded.naturalWidth) {
              ctx.drawImage(props.supplyLanded, x - 9, cy - 8, 18, 17);
            }
          }
          drawHp(u, x, y - (u.type === 'giant' ? 114 : 62));
        },
      });
    }

    queue.sort((a, b) => a.y - b.y);
    for (const item of queue) item.fn();

    // Airborne Ballistic Parabolic Arrows (sleek slim 48x14 HD sprite @ sc=0.42 -> 20x6 logical + crisp flight streak!)
    for (const a of state.arrows) {
      if (a.stuck) continue;
      const spd = Math.hypot(a.vx, a.vy) || 1;
      const tx0 = a.x - (a.vx / spd) * 18;
      const ty0 = a.y - (a.vy / spd) * 18;
      ctx.save();
      ctx.strokeStyle = a.side === 1 ? 'rgba(220, 38, 38, 0.45)' : 'rgba(13, 148, 136, 0.45)';
      ctx.lineWidth = 1.25;
      ctx.beginPath();
      ctx.moveTo(Math.round(tx0), Math.round(ty0));
      ctx.lineTo(Math.round(a.x), Math.round(a.y));
      ctx.stroke();
      ctx.restore();

      const im = a.side === 1 ? props.arrowEnemy : props.arrowPlayer;
      if (im && im.complete && im.naturalWidth) {
        ctx.save();
        ctx.translate(Math.round(a.x), Math.round(a.y));
        ctx.rotate(a.angle);
        const sc = 0.42; // 48x14 HD -> sleek 20x6 logical = 40x12 HD px!
        ctx.drawImage(im, -Math.round(im.width * sc / 2), -Math.round(im.height * sc / 2), Math.round(im.width * sc), Math.round(im.height * sc));
        ctx.restore();
      }
    }

    // Thrown Spartan spears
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

    // Sparks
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

    // Mage Fireball + Mage pixelfx Explosion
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

    // X-Stem Mushroom Cloud Explosion VFX (pixelfx custom/mushroom-x 24f @ 360x280)!
    if (vfx.mushroom.complete && vfx.mushroom.naturalWidth) {
      for (const m of state.mushrooms) {
        const sc = 0.72;
        ctx.drawImage(vfx.mushroom, m.frame * 360, 0, 360, 280, Math.round(m.x - 180 * sc), Math.round(m.y - 250 * sc), Math.round(360 * sc), Math.round(280 * sc));
      }
    }

    // Sky-to-Ground Lightning Strike VFX (pixelfx lightning/lightning-strike 20f @ 240x264)!
    if (vfx.lightning.complete && vfx.lightning.naturalWidth) {
      for (const lt of state.lightnings) {
        const sc = 1.04;
        ctx.drawImage(vfx.lightning, lt.frame * 240, 0, 240, 264, Math.round(lt.x - 120 * sc), Math.round(lt.y - 236 * sc), Math.round(240 * sc), Math.round(264 * sc));
      }
    }

    // Supply Crate Chest Open Burst VFX (pixelfx pickups/chest-open 18f @ 176x112)!
    if (vfx.chestOpen.complete && vfx.chestOpen.naturalWidth) {
      for (const cb of state.chestBursts) {
        const sc = 1.05;
        ctx.drawImage(vfx.chestOpen, cb.frame * 176, 0, 176, 112, Math.round(cb.x - 88 * sc), Math.round(cb.y - 94 * sc), Math.round(176 * sc), Math.round(112 * sc));
      }
    }

    // Directional Spell or Micro Point Targeting Reticle + Enemy-Half Frontier Limit Line!
    if (state.armedSpell) {
      const bounds = getSpellXBounds(0);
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
        const outOfRange = wx > bounds.maxX + 8;
        const col = outOfRange ? '#ff5d4d' : sp.color;
        const r = sp.radius;
        ctx.save();
        ctx.strokeStyle = col; ctx.fillStyle = col; ctx.globalAlpha = 0.16;
        ctx.beginPath(); ctx.ellipse(Math.round(wx), Math.round(wy), r, Math.round(r * 0.36), 0, 0, Math.PI * 2); ctx.fill();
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

    // Crisp Frost Night ambient falling snow particles
    ctx.fillStyle = 'rgba(232, 250, 255, 0.72)';
    for (const sf of state.snowflakes) {
      ctx.fillRect(Math.round(sf.x), Math.round(sf.y), sf.sz, sf.sz);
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

    if (state.winner !== null) {
      ctx.save();
      ctx.fillStyle = 'rgba(8, 13, 18, 0.72)'; ctx.fillRect(0, 0, VIEW_W, VIEW_H);
      ctx.font = 'bold 28px monospace'; ctx.textAlign = 'center';
      ctx.fillStyle = state.winner === 0 ? '#9fd28a' : '#ff6b5e';
      ctx.fillText(state.winner === 0 ? 'CHIẾN THẮNG!' : 'THẤT BẠI!', VIEW_W / 2, VIEW_H / 2 - 8);
      ctx.font = '13px monospace'; ctx.fillStyle = '#eef3f8';
      ctx.fillText('Bấm [Chơi lại] hoặc chọn màn mới bên dưới để đấu tiếp.', VIEW_W / 2, VIEW_H / 2 + 20);
      ctx.restore();
    }

    ctx.restore(); // end shake

    // Minimap 7-Zone Radar (clean subtle shading, no ugly map flags!)
    if (mctx && minimapCanvas) {
      const mw = minimapCanvas.width, mh = minimapCanvas.height;
      mctx.imageSmoothingEnabled = false;
      mctx.fillStyle = '#0f1821'; mctx.fillRect(0, 0, mw, mh);
      // Safe zones (1/2 width) & Central Clash zone subtle bands
      mctx.fillStyle = 'rgba(110, 242, 255, 0.16)'; mctx.fillRect(0, 0, Math.round((SAFE_L / WORLD_W) * mw), mh);
      mctx.fillStyle = 'rgba(255, 107, 94, 0.16)'; mctx.fillRect(Math.round((SAFE_R / WORLD_W) * mw), 0, mw, mh);
      mctx.fillStyle = 'rgba(232, 186, 102, 0.10)'; mctx.fillRect(Math.round((ATK_L / WORLD_W) * mw), 0, Math.round(((ATK_R - ATK_L) / WORLD_W) * mw), mh);
      mctx.fillStyle = '#203242'; mctx.fillRect(0, mh * 0.58, mw, mh * 0.42);
      mctx.fillStyle = '#f2c144';
      for (const m of MINES) mctx.fillRect(Math.round((m.x / WORLD_W) * mw) - 1, mh - 7, 3, 3);
      mctx.fillStyle = '#81c8cb'; mctx.fillRect(Math.round((STATUE_L / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      mctx.fillStyle = '#e99981'; mctx.fillRect(Math.round((STATUE_R / WORLD_W) * mw) - 2, 5, 4, mh - 10);
      if (state.crate) { mctx.fillStyle = '#ffe173'; mctx.fillRect(Math.round((state.crate.x / WORLD_W) * mw) - 2, 3, 5, 5); }
      for (const u of state.units) {
        if (u.x < 0 || u.x > WORLD_W) continue;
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
      pop: getPopUsed(0),
      maxPop: MAX_POP,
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
    return { x: ((e.clientX - r.left) / r.width) * VIEW_W, y: ((e.clientY - r.top) / r.height) * VIEW_H };
  }

  canvas.addEventListener('contextmenu', e => {
    e.preventDefault();
    if (state.armedSpell || state.microOrderMode) { state.armedSpell = null; state.microOrderMode = null; updateCursor(); notifyHud(); }
    else if (state.selectedIds.size > 0) clearSelection();
  });

  canvas.addEventListener('mousedown', e => {
    if (e.button !== 0) return;
    const pt = getViewCoords(e);
    const wx = pt.x + camX, wy = pt.y;
    if (state.armedSpell) { castSpellAt(state.armedSpell, wx, wy, 0, false); return; }
    if (state.microOrderMode) {
      const kind = state.microOrderMode;
      const clampedX = Math.max(SAFE_L + 10, Math.min(SAFE_R - 10, wx));
      for (const u of state.units) {
        if (u.side === 0 && state.selectedIds.has(u.id)) u.microOrder = { type: kind, x: clampedX, y: wy };
      }
      setToast(`Đã chỉ định ${state.selectedIds.size} unit ${kind === 'attack' ? 'TIẾN CÔNG' : 'GIỮ ĐIỂM'}!`, '#6ef2ff', 2.0);
      state.microOrderMode = null; updateCursor(); notifyHud(); return;
    }
    if (state.microMode) { dragBox = { sx: pt.x, sy: pt.y, ex: pt.x, ey: pt.y, shift: e.shiftKey }; return; }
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
    if (dragBox) {
      const rx0 = Math.min(dragBox.sx, dragBox.ex) + camX, rx1 = Math.max(dragBox.sx, dragBox.ex) + camX;
      const ry0 = Math.min(dragBox.sy, dragBox.ey), ry1 = Math.max(dragBox.sy, dragBox.ey);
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
      dragBox = null; notifyHud(); return;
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

  const keys = new Set();
  window.addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    keys.add(k);
    if (k === 'escape') {
      if (state.armedSpell || state.microOrderMode) { state.armedSpell = null; state.microOrderMode = null; updateCursor(); notifyHud(); }
      else if (state.selectedIds.size > 0 || state.microMode) toggleMicroMode(false);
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
    else if (k === 'g') armSpell('statueShield');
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
    _debug: {
      getState: () => state,
      stepFixed: dt => step(dt),
      spawnUnit: (type, side, x, y, free = true) => spawn(type, side, x, y, free),
      castSpellAt,
      damageUnit,
      damageStatueIfNear,
      getSpellXBounds,
      getDefenseFrontX,
      getPopUsed,
      SPECS,
      GIANT_H,
      SWORD_BODY,
      MINES,
    },
  };
};
