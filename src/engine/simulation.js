// Pure headless Stickfront Battle Simulation (zero DOM dependency — runs identically in browser & Node tests!)

import { SPECS, UNIT_CLIPS, MAX_MINERS, MAX_POP, GIANT_H, SWORD_BODY, ARROW_GRAVITY } from '../config/units.js';
import { SPELLS, SPELL_KEYS, MAX_STATUE_SHIELD, SUPPLY_CRATE_GOLD } from '../config/spells.js';
import { VIEW_W, VIEW_H, WORLD_W, CENTER_X, GROUND_TOP, GROUND_BOT, ZONES, getMapConfig } from '../config/maps.js';
import { STAGES, getUnitCost, getStatueMaxHp, getStartingGold, getPassiveGoldRate, getMinerGoldRate } from '../config/stages.js';
import { stepBotAI } from './bot_ai.js';

const { SAFE_L, STATUE_L, DEF_L, ATK_L, ATK_R, DEF_R, STATUE_R, SAFE_R } = ZONES;
const EVENT_TYPES = ['chaos', 'wind', 'meteor'];
const WIND_MINE_MUL = 1.4;
const WIND_MOVE_MUL = 1.3;
const WIND_ATK_MUL = 1.15;
const METEOR_RADIUS = 75;
const METEOR_DMG = 70;

function makeZeroSpellBag() {
  return { shield: 0, statueShield: 0, slow: 0, lightning: 0, explosion: 0 };
}

export function createSimulation({ stage = 3, mode = 'offline', mapId = '03_frost', onHudUpdate = null, onEvent = null } = {}) {
  let state = null;
  let currentStage = stage;
  let currentMode = mode;
  let currentMapId = mapId;

  function emitEvent(type, data = {}) {
    if (onEvent) onEvent(type, data);
  }

  // Side 0 is always human; in Online PvP side 1 is human too (no Bot AI).
  const isHuman = side => side === 0 || state.mode === 'online';
  const foeName = () => (state.mode === 'online' ? 'ĐỐI THỦ' : 'BOT');
  // Per-viewer toast: fn(viewerSide) => [text, color, life]
  function toastEach(fn) {
    for (const v of [0, 1]) {
      const [text, color, life] = fn(v);
      setToast(text, color, life, v);
    }
  }

  function notifyHud() {
    if (!onHudUpdate || !state) return;
    onHudUpdate({
      gold: Math.floor(state.gold),
      pop: getPopUsed(0),
      enemyPop: getPopUsed(1),
      maxPop: MAX_POP,
      miners: countMiners(0),
      enemyMiners: countMiners(1),
      maxMiners: MAX_MINERS,
      time: state.time,
      paused: state.paused,
      order: state.order,
      stage: state.stage,
      mode: state.mode,
      stageTitle: state.stageTitle,
      playerPower: getPower(0),
      botPower: getPower(1),
      botPhase: state.botPhase,
      spells: { ...state.spells },
      spellCds: { ...state.spellCds[0] },
      armedSpell: state.armedSpell,
      microMode: state.microMode,
      microOrderMode: state.microOrderMode,
      selectedCount: state.selectedIds.size,
      crateTimer: state.crate ? 0 : Math.ceil(state.crateTimer),
      crateActive: !!state.crate,
      activeEvent: state.activeEvent ? { type: state.activeEvent.type, title: state.activeEvent.title, color: state.activeEvent.color, timer: state.activeEvent.timer, maxTimer: state.activeEvent.maxTimer } : null,
      eventWarning: state.eventWarning ? { type: state.eventWarning.type, title: state.eventWarning.title, color: state.eventWarning.color, timer: state.eventWarning.timer } : null,
      winner: state.winner,
    });
  }

  function reset(stageNum = currentStage, nextMode = currentMode, nextMapId = currentMapId) {
    currentStage = Math.max(1, Math.min(5, stageNum));
    currentMode = nextMode === 'online' ? 'online' : 'offline';
    const stg = STAGES[currentStage];
    currentMapId = nextMapId || stg.mapId || '03_frost';
    const mapCfg = getMapConfig(currentMapId, currentMode);
    const flexPick = stg.flex[Math.floor(Math.random() * stg.flex.length)];
    const maxHp0 = getStatueMaxHp(0, currentStage, currentMode);
    const maxHp1 = getStatueMaxHp(1, currentStage, currentMode);

    state = {
      stage: currentStage,
      mode: currentMode,
      mapId: mapCfg.id,
      mines: mapCfg.activeMines,
      stageTitle: stg.title,
      botFlexUnit: flexPick,
      time: 0,
      paused: false,
      winner: null,
      shake: 0,
      gold: getStartingGold(0, currentStage, currentMode),
      enemyGold: getStartingGold(1, currentStage, currentMode),
      hp: [maxHp0, maxHp1],
      maxHp: [maxHp0, maxHp1],
      statueShieldHp: [0, 0],
      statueShieldTimer: [0, 0],
      statueShieldAnimAcc: 0,
      statueShieldFrame: 0,
      hpMilestones: [[0.75, 0.5, 0.25], [0.75, 0.5, 0.25]],
      order: 'defend',
      enemyOrder: 'defend',
      botPhase: 1,
      botUnderAttack: false,
      botLastStatueHitTime: -99,
      botBurstMode: stg.botBurstMode || 'timed',
      botTierGoldCd: 0,
      botGoldBurstTimer: 0,
      botGoldBurstRate: 0,
      botTierFreeSpellCd: 0,
      botTierFreeUnitsCd: 0,
      botDecisionTimer: 1.8,
      botTrainTimer: 1.4,
      botSpellTimer: 5.5,
      recentBotDeaths: [],
      nextId: 1,
      units: [],
      corpses: [],
      fireballs: [],
      mageExplosions: [],
      mushrooms: [],
      lightnings: [],
      iceZones: [],
      chestBursts: [],
      arrows: [],
      spears: [],
      popups: [],
      sparks: [],
      toast: { text: stg.title, color: '#81c8cb', life: 2.2 },
      toast2: { text: currentMode === 'online' ? 'ONLINE 1v1' : stg.title, color: '#81c8cb', life: 2.2 },

      spells: makeZeroSpellBag(),
      botSpells: makeZeroSpellBag(),
      spellCds: [makeZeroSpellBag(), makeZeroSpellBag()],
      armedSpell: null,

      eventTimer: 52.0,
      eventCount: 0,
      chaosWaveCount: 0,
      lastEventType: null,
      eventWarning: null,
      activeEvent: null,
      meteors: [],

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
    notifyHud();
  }

  function setToast(text, color = '#e8ba66', life = 3.2, viewer = null) {
    if (viewer !== 1) state.toast = { text, color, life };
    if (viewer !== 0) state.toast2 = { text, color, life };
  }

  function getPower(side) {
    let p = 0;
    for (const u of state.units) if (u.side === side && u.hp > 0) p += SPECS[u.type].power;
    return p;
  }

  function getSpellXBounds(side) {
    const allies = state.units.filter(u => u.side === side && u.hp > 0);
    if (side === 0) {
      const highestX = allies.length ? Math.max(...allies.map(u => u.x)) : STATUE_L;
      return { minX: 40, maxX: Math.min(WORLD_W - 40, Math.max(CENTER_X, highestX + GIANT_H)) };
    }
    const lowestX = allies.length ? Math.min(...allies.map(u => u.x)) : STATUE_R;
    return { minX: Math.max(40, Math.min(CENTER_X, lowestX - GIANT_H)), maxX: WORLD_W - 40 };
  }

  function getDefenseFrontX(side) {
    const assignedMines = state.units
      .filter(u => u.side === side && u.type === 'miner' && u.hp > 0 && u.mine >= 0 && state.mines[u.mine])
      .map(u => state.mines[u.mine].x);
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

  function spawn(type, side, cx, cy, free = false, { bypassPopCap = false, targetSide = null } = {}) {
    const spec = SPECS[type];
    if (!spec || state.winner !== null) return false;
    if (type === 'miner' && countMiners(side) >= MAX_MINERS) {
      if (isHuman(side) && !free) setToast('Đã đạt tối đa 4 Thợ mỏ (4/4)!', '#e99981', 2.0, side);
      return false;
    }
    if (!bypassPopCap && spec.pop > 0 && getPopUsed(side) + spec.pop > MAX_POP) {
      if (isHuman(side) && !free) setToast(`Không đủ giới hạn unit (${getPopUsed(side)}/${MAX_POP} unit, cần +${spec.pop})!`, '#e99981', 2.0, side);
      return false;
    }
    const cost = free ? 0 : getUnitCost(type, side, state.stage, SPECS, state.mode);
    if (!free) {
      if (side === 0) {
        if (state.gold < cost) return false;
        state.gold -= cost;
      } else {
        if (state.enemyGold < cost) return false;
        state.enemyGold -= cost;
      }
    }

    const id = state.nextId++;
    const x = cx !== undefined ? cx : (side === 0 ? 18 - (id % 4) * 18 : WORLD_W - 18 + (id % 4) * 18);
    const y = cy !== undefined ? cy : (GROUND_TOP + 16 + ((id * 29) % (GROUND_BOT - GROUND_TOP - 28)));
    const mineIdx = type === 'miner'
      ? state.mines.findIndex((m, idx) => m.side === side && !state.units.some(u => u.hp > 0 && u.mine === idx))
      : -1;
    const initFacing = side === 2 ? (targetSide === 0 ? -1 : 1) : (side === 0 ? 1 : -1);

    state.units.push({
      id, side, type, x, y,
      hp: spec.hp, maxHp: spec.hp,
      shieldHp: 0, shieldTimer: 0,
      slowTimer: 0, stunTimer: 0,
      lastCombatTime: -99,
      lastHitBySide: null,
      targetSide: side === 2 ? (targetSide === 0 ? 0 : 1) : null,
      facing: initFacing,
      action: 'idle',
      frame: 0,
      animAcc: 0,
      cd: 0.3 + Math.random() * 0.3,
      specialCd: 2.0 + Math.random() * 2.0,
      swordBlockCd: 0,
      actionLock: 0,
      hitDealt: false,
      leapTargetX: x,
      spearState: 0,
      mine: mineIdx,
      hurtRetreatTimer: 0,
      committedAcross: false,
      microOrder: null,
      botRole: 'main',
      laneFrac: (y - GROUND_TOP) / (GROUND_BOT - GROUND_TOP),
    });
    if (!free && isHuman(side)) emitEvent('spawn', { type, side });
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

  function setOrder(ord, side = 0) {
    if (!['retreat', 'defend', 'attack'].includes(ord)) return;
    if (side !== 0) {
      state.enemyOrder = ord;
      for (const u of state.units) {
        if (u.side !== side) continue;
        if (ord === 'retreat') u.microOrder = null;
        else if (u.microOrder && u.microOrder.type !== 'mine' && u.microOrder.type !== ord) u.microOrder = null;
      }
      emitEvent('order', { order: ord, side });
      return;
    }
    state.order = ord;
    state.microOrderMode = null;
    for (const u of state.units) {
      if (u.side !== 0) continue;
      if (ord === 'retreat') u.microOrder = null;
      else if (u.microOrder && u.microOrder.type !== 'mine' && u.microOrder.type !== ord) u.microOrder = null;
    }
    if (ord === 'retreat') state.selectedIds.clear();
    emitEvent('order', { order: ord, side: 0 });
    notifyHud();
  }

  function toggleMicroMode(forceVal) {
    state.microMode = forceVal !== undefined ? !!forceVal : !state.microMode;
    state.armedSpell = null;
    state.microOrderMode = null;
    if (!state.microMode) clearSelection();
    notifyHud();
  }

  function clearMineOrders(side = 0) {
    for (const u of state.units) {
      if (u.side === side && u.microOrder && u.microOrder.type === 'mine') u.microOrder = null;
    }
  }

  // Assign a micro order to given unit ids of one side. Returns affected count.
  function issueMicroOrder(kind, wx, wy, side = 0, ids = null) {
    if (!['attack', 'defend', 'mine'].includes(kind)) return 0;
    const idSet = ids ? new Set(ids) : state.selectedIds;
    let count = 0;
    if (kind === 'mine') {
      for (const u of state.units) {
        if (u.side === side && idSet.has(u.id) && u.type === 'miner') { u.microOrder = { type: 'mine' }; count++; }
      }
      return count;
    }
    if (!Number.isFinite(wx) || !Number.isFinite(wy)) return 0;
    const clampedX = Math.max(SAFE_L + 10, Math.min(SAFE_R - 10, wx));
    const clampedY = Math.max(GROUND_TOP + 8, Math.min(GROUND_BOT - 6, wy));
    for (const u of state.units) {
      if (u.side === side && idSet.has(u.id)) { u.microOrder = { type: kind, x: clampedX, y: clampedY }; count++; }
    }
    return count;
  }

  // Offline UI: commit the armed micro order at a world point for the current selection.
  function commitMicroOrder(wx, wy) {
    const kind = state.microOrderMode;
    if (!kind) return;
    issueMicroOrder(kind, wx, wy, 0);
    setToast(`Đã chỉ định ${state.selectedIds.size} unit ${kind === 'attack' ? 'TIẾN CÔNG' : 'GIỮ ĐIỂM'}!`, '#6ef2ff', 2.0);
    state.microOrderMode = null;
    notifyHud();
  }

  // Network/PvP command entry point (data-only commands, validated here).
  function applyCommand(side, c) {
    if (!c || typeof c !== 'object' || (side !== 0 && side !== 1)) return false;
    switch (c.type) {
      case 'spawn': return SPECS[c.unit] ? spawn(c.unit, side) : false;
      case 'order': setOrder(c.order, side); return true;
      case 'buySpell': return SPELLS[c.key] ? buySpell(c.key, side) : false;
      case 'cast': return SPELLS[c.key] && Number.isFinite(c.x) && Number.isFinite(c.y) ? castSpellAt(c.key, c.x, c.y, side, false) : false;
      case 'micro': return issueMicroOrder(c.kind, c.x, c.y, side, Array.isArray(c.ids) ? c.ids.slice(0, 200) : []) > 0;
      case 'clearMine': clearMineOrders(side); return true;
      case 'pause': togglePause(); return true;
      default: return false;
    }
  }

  function loadState(next) {
    state = next;
  }

  function clearSelection() {
    clearMineOrders(0);
    state.selectedIds.clear();
    state.microOrderMode = null;
    notifyHud();
  }

  function armMicroOrder(kind) {
    if (state.selectedIds.size === 0) {
      setToast('Hãy chọn ít nhất 1 unit trước khi ra lệnh riêng!', '#e99981', 2.0);
      return;
    }
    if (kind === 'mine') {
      const count = issueMicroOrder('mine', 0, 0, 0);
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
    notifyHud();
  }

  function buySpell(key, side = 0) {
    const sp = SPELLS[key];
    if (!sp || state.winner !== null) return false;
    if (isHuman(side)) {
      const gold = side === 0 ? state.gold : state.enemyGold;
      const bag = side === 0 ? state.spells : state.botSpells;
      if (gold < sp.cost) {
        setToast(`Thiếu vàng mua ${sp.name} (${sp.cost}◆)`, '#e99981', 1.8, side);
        return false;
      }
      if (side === 0) state.gold -= sp.cost;
      else state.enemyGold -= sp.cost;
      bag[key]++;
      setToast(`Đã tích trữ ${sp.name} (x${bag[key]})`, sp.color, 1.8, side);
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
    if (state.armedSpell === key) { state.armedSpell = null; notifyHud(); return; }
    if (state.spells[key] <= 0) {
      setToast(`Chưa có ${sp.name} — bấm dấu [+] góc phải trên để mua!`, '#e99981', 2.2);
      return;
    }
    const cdLeft = state.spellCds[0][key] || 0;
    if (cdLeft > 0) {
      setToast(`${sp.name} đang hồi chiêu (${cdLeft.toFixed(1)}s)!`, '#e99981', 1.6);
      return;
    }
    if (sp.instant) {
      castSpellAt(key, STATUE_L, 268, 0, false);
      return;
    }
    state.armedSpell = key;
    state.microOrderMode = null;
    notifyHud();
  }

  function castSpellAt(key, wx, wy, side = 0, freeCast = false) {
    const sp = SPELLS[key];
    if (!sp) return false;
    if (!freeCast && state.spellCds[side] && state.spellCds[side][key] > 0) {
      if (isHuman(side)) setToast(`${sp.name} đang hồi chiêu (${state.spellCds[side][key].toFixed(1)}s)!`, '#e99981', 1.6, side);
      return false;
    }
    if (!sp.instant) {
      const bounds = getSpellXBounds(side);
      const outOfRange = side === 0 ? wx > bounds.maxX + 8 : wx < bounds.minX - 8;
      if (isHuman(side) && outOfRange) {
        setToast('Ngoài tầm phép! Sang nửa địch chỉ cast tối đa quân cao nhất + 1 chiều cao Giant.', '#e99981', 2.4, side);
        return false;
      }
      wx = Math.max(bounds.minX, Math.min(bounds.maxX, wx));
    }
    if (!freeCast) {
      const stock = side === 0 ? state.spells : state.botSpells;
      if (stock[key] <= 0) return false;
      stock[key]--;
      if (state.spellCds[side]) state.spellCds[side][key] = sp.cooldown || 0;
    }
    const tx = Math.max(40, Math.min(WORLD_W - 40, wx));
    const ty = Math.max(GROUND_TOP + 8, Math.min(GROUND_BOT - 6, wy || 286));

    if (key === 'shield') {
      let buffed = 0;
      for (const u of state.units) {
        if (u.side === side && u.hp > 0 && Math.hypot(u.x - tx, (u.y - ty) * 1.25) <= sp.radius) {
          u.shieldHp = Math.min(180, u.shieldHp + 120);
          u.shieldTimer = 30.0;
          buffed++;
        }
      }
      spawnSparkBurst(tx, ty - 22, 0, 10, ['#e6fdff', '#6ef2ff', '#81c8cb']);
      addPopup(
        tx, ty - 10,
        side === 0 ? `KHIÊN QUÂN (+${buffed})` : 'ĐỊCH KHIÊN QUÂN',
        '#6ef2ff',
        side === 1 ? `KHIÊN QUÂN (+${buffed})` : 'ĐỊCH KHIÊN QUÂN'
      );
      emitEvent('spell_shield', { side });
    } else if (key === 'statueShield') {
      const sx = side === 0 ? STATUE_L : STATUE_R;
      state.statueShieldHp[side] = Math.min(MAX_STATUE_SHIELD, state.statueShieldHp[side] + 450);
      state.statueShieldTimer[side] = 15.0;
      spawnSparkBurst(sx, 240, 0, 14, side === 0 ? ['#ffffff', '#bae6fd', '#38bdf8'] : ['#ffffff', '#fecaca', '#ef4444']);
      addPopup(
        sx, 250,
        side === 0 ? 'KHIÊN TƯỢNG +450!' : `${foeName()} KHIÊN TƯỢNG!`,
        side === 0 ? '#38bdf8' : '#f87171',
        side === 1 ? 'KHIÊN TƯỢNG +450!' : `${foeName()} KHIÊN TƯỢNG!`,
        side === 1 ? '#38bdf8' : '#f87171'
      );
      toastEach(v => v === side
        ? ['Đã bật KHIÊN TƯỢNG (+450 giáp / 15s)!', '#38bdf8', 2.4]
        : [`${foeName()} kích hoạt KHIÊN TƯỢNG bảo vệ!`, '#f87171', 2.4]);
      emitEvent('spell_shield', { side });
    } else if (key === 'slow') {
      state.iceZones.push({ side, x: tx, y: ty, radius: sp.radius, life: sp.duration || 5.5, frame: 0, acc: 0, dotAcc: 0 });
      spawnSparkBurst(tx, ty - 16, 0, 10, ['#ffffff', '#9ad4ff', '#4b8fe8']);
      addPopup(
        tx, ty - 10,
        side === 0 ? 'BĂNG GAI -60%' : 'ĐỊCH BĂNG GAI',
        '#78d2ff',
        side === 1 ? 'BĂNG GAI -60%' : 'ĐỊCH BĂNG GAI'
      );
      emitEvent('spell_ice', { side });
    } else if (key === 'lightning') {
      state.lightnings.push({ x: tx, y: ty, frame: 0, acc: 0 });
      state.shake = Math.min(8, state.shake + 5.0);
      spawnSparkBurst(tx, ty - 16, 0, 12, ['#ffffff', '#fff380', '#70d8ff']);
      for (const u of state.units) {
        if (u.side !== side && u.hp > 0 && Math.hypot(u.x - tx, (u.y - ty) * 1.3) <= sp.radius) {
          damageUnit(u, sp.dmg || 90, tx, true, side);
          u.stunTimer = Math.max(u.stunTimer, 0.85);
        }
      }
      damageStatueIfNear(1 - side, tx, sp.radius + 14, sp.statueDmg || 65, side);
      emitEvent('spell_lightning', { side });
    } else if (key === 'explosion') {
      state.mushrooms.push({ x: tx, y: ty, frame: 0, acc: 0 });
      state.shake = Math.min(9, state.shake + 6.5);
      for (const u of state.units) {
        if (u.side !== side && u.hp > 0 && Math.hypot(u.x - tx, (u.y - ty) * 1.35) <= sp.radius) {
          damageUnit(u, sp.dmg || 110, tx, true, side);
        }
      }
      damageStatueIfNear(1 - side, tx, sp.radius + 14, sp.statueDmg || 80, side);
      emitEvent('spell_nuke', { side });
    }

    if (side === 0) {
      state.armedSpell = null;
      notifyHud();
    }
    return true;
  }

  function isInActiveCombat(side) {
    const friends = state.units.filter(u => u.side === side && u.type !== 'miner' && u.hp > 0);
    const enemies = state.units.filter(u => u.side !== side && u.hp > 0);
    for (const f of friends) {
      if (state.time - f.lastCombatTime < 2.2) return true;
      for (const e of enemies) if (Math.abs(f.x - e.x) < 110) return true;
    }
    return false;
  }

  function togglePause() {
    state.paused = !state.paused;
    notifyHud();
  }

  function addPopup(x, y, text, color = '#ff4a3d', altText = null, altColor = null) {
    const p = { x, y: y - 50, text, color, life: 0.78 };
    if (altText !== null) p.altText = altText;
    if (altColor !== null) p.altColor = altColor;
    state.popups.push(p);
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

  function damageStatueIfNear(targetSide, x, reach, dmg, attackerSide = 1 - targetSide) {
    const sx = targetSide === 0 ? STATUE_L : STATUE_R;
    if (Math.abs(sx - x) > reach || state.winner !== null) return false;
    if (targetSide === 1) state.botLastStatueHitTime = state.time;
    if (state.statueShieldHp[targetSide] > 0) {
      const abs = Math.min(state.statueShieldHp[targetSide], dmg);
      state.statueShieldHp[targetSide] -= abs;
      dmg -= abs;
      spawnSparkBurst(sx + (targetSide === 0 ? 18 : -18), 235, targetSide === 0 ? 1 : -1, 6, targetSide === 0 ? ['#ffffff', '#bae6fd', '#38bdf8'] : ['#ffffff', '#fecaca', '#ef4444']);
      if (dmg <= 0) {
        addPopup(sx, 250, 'KHIÊN TƯỢNG!', targetSide === 0 ? '#38bdf8' : '#f87171', 'KHIÊN TƯỢNG!', targetSide === 1 ? '#38bdf8' : '#f87171');
        return true;
      }
    }
    const before = state.hp[targetSide];
    state.hp[targetSide] = Math.max(0, before - dmg);
    const dealt = before - state.hp[targetSide];
    const rewardSide = (attackerSide === 0 || attackerSide === 1) ? attackerSide : -1;
    const smallReward = Math.round(dealt * 0.35);
    if (rewardSide === 0) state.gold += smallReward;
    else if (rewardSide === 1) state.enemyGold += smallReward;
    addPopup(sx, 260, `-${dealt}`, '#ff5d4d');
    emitEvent('statue_hit', { targetSide, dealt });

    const ratio = state.hp[targetSide] / state.maxHp[targetSide];
    const ms = state.hpMilestones[targetSide];
    while (ms.length && ratio <= ms[0]) {
      const crossed = ms.shift();
      if (rewardSide === 0) state.gold += 250;
      else if (rewardSide === 1) state.enemyGold += 250;
      if (rewardSide === 0 || rewardSide === 1) {
        toastEach(v => [`${rewardSide === v ? 'BẠN' : foeName()} phá mốc ${Math.round(crossed * 100)}% tượng! (+250◆)`, rewardSide === v ? '#81c8cb' : '#e99981', 2.8]);
      } else {
        setToast(`QUỶ HỖN MANG phá mốc ${Math.round(crossed * 100)}% tượng!`, '#e855d0', 2.8);
      }
    }
    if (state.hp[targetSide] <= 0) {
      const winnerSide = 1 - targetSide;
      state.winner = winnerSide;
      toastEach(v => winnerSide === v
        ? [`CHIẾN THẮNG! Tượng ${foeName() === 'BOT' ? 'Bot' : 'đối thủ'} đã sụp đổ!`, '#9fd28a', 99]
        : ['THẤT BẠI! Tượng của bạn đã sụp đổ!', '#e99981', 99]);
      emitEvent(winnerSide === 0 ? 'victory' : 'defeat', { winner: winnerSide });
      notifyHud();
    }
    return true;
  }

  function damageUnit(target, dmg, attackerX, isSpell = false, attackerSide = null) {
    if (target.hp <= 0) return;
    target.lastCombatTime = state.time;
    if (attackerSide === 0 || attackerSide === 1) target.lastHitBySide = attackerSide;
    if (target.type === 'miner') target.hurtRetreatTimer = 6.5;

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

  function launchBallisticArrow(archer, foes, enemyBaseX) {
    const startX = archer.x + archer.facing * 14;
    const startY = archer.y - 30;
    const dir = archer.facing;
    const maxRange = SPECS.archer.range;

    const nearFoe = foes.find(f => Math.abs(f.x - archer.x) <= 95);
    let targetX, targetY, isArc;

    if (nearFoe) {
      targetX = nearFoe.x;
      targetY = nearFoe.y;
      isArc = false;
    } else {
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
        targetX = archer.x + dir * maxRange;
        targetY = archer.y;
      }
      isArc = Math.abs(targetX - startX) > 95;
    }

    const dx = Math.max(36, Math.min(maxRange, Math.abs(targetX - startX)));
    let vx, vy;
    if (!isArc) {
      const spd = 560;
      const ang = (3 + Math.random() * 3) * (Math.PI / 180);
      vx = dir * Math.cos(ang) * spd;
      vy = -Math.sin(ang) * spd;
    } else {
      const flightT = Math.max(0.26, Math.min(0.58, dx / 460));
      vx = dir * (dx / flightT);
      vy = ((targetY - 22 - startY) - 0.5 * ARROW_GRAVITY * flightT * flightT) / flightT;
      vy = Math.min(-42, Math.max(-360, vy));
    }

    state.arrows.push({
      side: archer.side, x: startX, y: startY, prevX: startX, prevY: startY,
      vx, vy,
      groundY: Math.max(GROUND_TOP + 12, Math.min(GROUND_BOT - 4, targetY)),
      isArc, dmg: isArc ? 20 : 12,
      stuck: false, stuckTimer: 1.0,
      angle: Math.atan2(vy, vx),
    });
    emitEvent('arrow', { side: archer.side });
  }

  function castMageFireball(tx, ty, side, startX) {
    const dir = tx >= startX ? 1 : -1;
    const clampedTx = startX + dir * Math.min(SPECS.mage.range, Math.abs(tx - startX));
    state.fireballs.push({ side, x: startX, y: ty - 28, tx: clampedTx, ty, vx: dir * 440, frame: 0, acc: 0, dmg: SPECS.mage.dmg });
    emitEvent('fireball', { side });
  }

  function spawnMageExplosion(x, y, side, dmg, radius = 72) {
    state.mageExplosions.push({ x, y, frame: 0, acc: 0 });
    state.shake = Math.min(7, state.shake + 4.0);
    emitEvent('explosion', { side });
    if (dmg > 0) {
      for (const u of state.units) {
        if (u.side !== side && u.hp > 0 && Math.hypot(u.x - x, (u.y - y) * 1.35) <= radius) damageUnit(u, dmg, x, true, side);
      }
      if (side === 0 || side === 1) damageStatueIfNear(1 - side, x, radius + 14, Math.round(dmg * 0.7), side);
    }
  }

  function spawnSupplyCrate() {
    const rewardType = Math.random() < 0.55 ? 'gold' : 'spells';
    const x = CENTER_X + Math.round((Math.random() - 0.5) * 440);
    const y = GROUND_TOP + 42 + Math.round(Math.random() * 56);
    state.crate = { x, y, dropY: 28, rewardType, carrierId: null };
    emitEvent('crate_drop', { rewardType });
    setToast(`THÍNH TIẾP TẾ RƠI Ở KHU GIAO TRANH! (${rewardType === 'gold' ? `+${SUPPLY_CRATE_GOLD} VÀNG` : '+2 PHÉP HỖ TRỢ'})`, '#ffe173', 4.0);
  }

  function startEventWarning(forcedType = null) {
    const pool = EVENT_TYPES.filter(t => t !== state.lastEventType);
    const type = forcedType && EVENT_TYPES.includes(forcedType)
      ? forcedType
      : pool[Math.floor(Math.random() * pool.length)];
    state.lastEventType = type;
    state.eventCount++;
    const meta = {
      chaos:  { title: 'CẢNH BÁO: KHE NỨT HỖN MANG SẮP MỞ!', color: '#e855d0' },
      wind:   { title: 'CẢNH BÁO: GIÓ CUỘN TRÀO SẮP ĐẾN!', color: '#6ef2ff' },
      meteor: { title: 'CẢNH BÁO: MƯA THIÊN THẠCH SẮP RƠI!', color: '#ff6b4a' },
    }[type];
    state.eventWarning = { type, title: meta.title, color: meta.color, timer: 3.0 };
    setToast(meta.title, meta.color, 3.0);
    emitEvent('event_warn', { type });
    notifyHud();
  }

  function activateBattleEvent(type) {
    if (type === 'chaos') {
      state.chaosWaveCount++;
      const perSide = Math.min(10, 5 + (state.chaosWaveCount - 1));
      const total = perSide * 2;
      for (let i = 0; i < perSide; i++) {
        const yL = GROUND_TOP + 20 + ((i * 23) % (GROUND_BOT - GROUND_TOP - 32));
        const yR = GROUND_TOP + 26 + ((i * 29) % (GROUND_BOT - GROUND_TOP - 32));
        const xL = CENTER_X - 24 - (i % 5) * 18 - Math.floor(i / 5) * 14;
        const xR = CENTER_X + 24 + (i % 5) * 18 + Math.floor(i / 5) * 14;
        spawn('demon', 2, xL, yL, true, { bypassPopCap: true, targetSide: 0 });
        spawn('demon', 2, xR, yR, true, { bypassPopCap: true, targetSide: 1 });
      }
      spawnSparkBurst(CENTER_X, 286, 0, 18, ['#ffd6f6', '#e855d0', '#8b5cf6']);
      state.shake = Math.min(8, state.shake + 4.5);
      state.activeEvent = {
        type: 'chaos',
        title: `QUỶ HỖN MANG TRỖI DẬY (${perSide}v${perSide} · +25◆/CON)`,
        color: '#e855d0',
        timer: 10.0,
        maxTimer: 10.0,
      };
      setToast(`SỰ KIỆN CHAOS! ${total} Quỷ Hỗn Mang tràn ra tấn công đều cả 2 phe (+25◆/con)!`, '#e855d0', 4.2);
      emitEvent('event_chaos', { total, perSide });
    } else if (type === 'wind') {
      state.activeEvent = {
        type: 'wind',
        title: 'GIÓ CUỘN TRÀO (+40% ĐÀO · +30% CHẠY · +15% ĐÁNH)',
        color: '#6ef2ff',
        timer: 14.0,
        maxTimer: 14.0,
      };
      setToast('GIÓ CUỘN TRÀO! Thợ đào +40% · Lính chạy +30% · Đánh +15% (14s)!', '#6ef2ff', 4.0);
      emitEvent('event_wind', {});
    } else if (type === 'meteor') {
      state.activeEvent = {
        type: 'meteor',
        title: 'MƯA THIÊN THẠCH (VÙNG THỦ ↔ VÙNG THỦ)',
        color: '#ff6b4a',
        timer: 12.0,
        maxTimer: 12.0,
        spawnAcc: 0.15,
      };
      setToast('MƯA THIÊN THẠCH! Thiên thạch rơi ngẫu nhiên khắp chiến trường (né vòng đỏ)!', '#ff6b4a', 4.0);
      emitEvent('event_meteor', {});
    }
    notifyHud();
  }

  function spawnMeteorStrike(forcedX = null, forcedY = null) {
    const x = forcedX !== null ? Math.max(DEF_L, Math.min(DEF_R, forcedX)) : (DEF_L + Math.random() * (DEF_R - DEF_L));
    const y = forcedY !== null ? Math.max(GROUND_TOP + 12, Math.min(GROUND_BOT - 8, forcedY)) : (GROUND_TOP + 16 + Math.random() * (GROUND_BOT - GROUND_TOP - 28));
    state.meteors.push({
      x, y,
      warnTimer: 1.1,
      maxWarn: 1.1,
      fallT: 0,
      radius: METEOR_RADIUS,
      dmg: METEOR_DMG,
    });
  }

  function triggerRandomEvent(forcedType = null, { immediate = false } = {}) {
    state.eventWarning = null;
    if (immediate && forcedType && EVENT_TYPES.includes(forcedType)) {
      state.lastEventType = forcedType;
      state.eventCount++;
      activateBattleEvent(forcedType);
      return;
    }
    startEventWarning(forcedType);
  }

  function getDiagonalStagingX(u, baseMinX, baseMaxX) {
    const lane = u.laneFrac;
    const diagShift = (lane - 0.5) * 76 * (u.side === 0 ? 1 : -1);
    const rankFrac = SPECS[u.type].ranged ? 0.22 : (u.type === 'giant' ? 0.72 : (0.50 + ((u.id % 5) / 10.0)));
    return baseMinX + (baseMaxX - baseMinX) * rankFrac + diagShift;
  }

  function triggerAttack(u, spec, cfg, foe, foeDist) {
    if (u.cd > 0) { setAction(u, 'idle'); return; }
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
      u.cd = 1.5;
      const act = u.specialCd <= 0 ? 'cast_aoe' : 'cast_single';
      if (act === 'cast_aoe') u.specialCd = 5.0;
      u.actionLock = cfg.actions[act].frames / cfg.actions[act].fps;
      setAction(u, act, true);
    } else if (u.type === 'demon') {
      u.cd = 0.68; u.actionLock = 10 / 18; setAction(u, 'attack', true);
    } else if (u.type === 'giant') {
      u.cd = 1.65;
      const act = Math.random() < 0.65 ? 'smash' : 'stomp';
      u.actionLock = 10 / 14;
      setAction(u, act, true);
    }
  }

  const api = {
    get state() { return state; },
    reset,
    spawn,
    setOrder,
    toggleMicroMode,
    clearSelection,
    clearMineOrders,
    issueMicroOrder,
    commitMicroOrder,
    applyCommand,
    loadState,
    armMicroOrder,
    buySpell,
    armSpell,
    castSpellAt,
    togglePause,
    setToast,
    getPower,
    getPopUsed,
    countMiners,
    isInActiveCombat,
    getSpellXBounds,
    getDefenseFrontX,
    damageUnit,
    damageStatueIfNear,
    triggerRandomEvent,
    spawnMeteorStrike,
    notifyHud,
    step,
  };

  function step(dt) {
    if (state.paused || state.winner !== null) return;
    state.time += dt;
    state.shake = Math.max(0, state.shake - dt * 20);
    if (state.toast && state.toast.life > 0) state.toast.life -= dt;
    if (state.toast2 && state.toast2.life > 0) state.toast2.life -= dt;

    for (const s of [0, 1]) {
      if (state.statueShieldTimer[s] > 0) {
        state.statueShieldTimer[s] -= dt;
        if (state.statueShieldTimer[s] <= 0) state.statueShieldHp[s] = 0;
      }
      if (state.spellCds[s]) {
        for (const k of SPELL_KEYS) {
          if (state.spellCds[s][k] > 0) state.spellCds[s][k] = Math.max(0, state.spellCds[s][k] - dt);
        }
      }
    }

    // Random Mid-Match Battlefield Events (Chaos Demon Horde / Surging Wind / Meteor Shower)
    if (state.eventWarning) {
      state.eventWarning.timer -= dt;
      if (state.eventWarning.timer <= 0) {
        const nextType = state.eventWarning.type;
        state.eventWarning = null;
        activateBattleEvent(nextType);
      }
    } else if (state.activeEvent) {
      state.activeEvent.timer -= dt;
      if (state.activeEvent.type === 'meteor') {
        state.activeEvent.spawnAcc -= dt;
        if (state.activeEvent.spawnAcc <= 0) {
          state.activeEvent.spawnAcc = 0.95 + Math.random() * 0.25;
          spawnMeteorStrike();
        }
      }
      if (state.activeEvent.timer <= 0) {
        state.activeEvent = null;
        state.eventTimer = 56.0 + Math.random() * 16.0;
      }
    } else {
      state.eventTimer -= dt;
      if (state.eventTimer <= 0) startEventWarning();
    }

    // Active Meteors (telegraph -> diagonal streak -> AoE blast across DEF_L..DEF_R)
    for (let i = state.meteors.length - 1; i >= 0; i--) {
      const m = state.meteors[i];
      if (m.warnTimer > 0) {
        m.warnTimer = Math.max(0, m.warnTimer - dt);
      } else {
        m.fallT += dt / 0.28;
        if (m.fallT >= 1.0) {
          state.mageExplosions.push({ x: m.x, y: m.y, frame: 0, acc: 0 });
          state.shake = Math.min(9, state.shake + 5.5);
          spawnSparkBurst(m.x, m.y - 10, 0, 14, ['#fff7d6', '#ff9b3d', '#ff3b30']);
          emitEvent('explosion', { side: 2 });
          for (const u of state.units) {
            if (u.hp > 0 && Math.hypot(u.x - m.x, (u.y - m.y) * 1.3) <= m.radius) {
              damageUnit(u, m.dmg, m.x, true, 2);
            }
          }
          state.meteors.splice(i, 1);
        }
      }
    }
    state.statueShieldAnimAcc += dt;
    while (state.statueShieldAnimAcc >= 1 / 12) {
      state.statueShieldAnimAcc -= 1 / 12;
      state.statueShieldFrame = (state.statueShieldFrame + 1) % 16;
    }

    for (const sf of state.snowflakes) {
      sf.x += sf.vx * dt;
      sf.y += sf.vy * dt;
      if (sf.x < 0) sf.x += VIEW_W;
      if (sf.y > VIEW_H) { sf.y -= VIEW_H; sf.x = (sf.x + 97) % VIEW_W; }
    }

    // Passive economy (Player stays base rate; Offline Bot scales cleanly per stage; Online stays symmetric!)
    state.gold += getPassiveGoldRate(0, state.stage, state.mode) * dt;
    state.enemyGold += getPassiveGoldRate(1, state.stage, state.mode) * dt;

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
            if (carrier.side === 0) state.gold += SUPPLY_CRATE_GOLD;
            else state.enemyGold += SUPPLY_CRATE_GOLD;
          } else {
            const bag = carrier.side === 0 ? state.spells : state.botSpells;
            bag[SPELL_KEYS[Math.floor(Math.random() * SPELL_KEYS.length)]]++;
            bag[SPELL_KEYS[Math.floor(Math.random() * SPELL_KEYS.length)]]++;
          }
          state.chestBursts.push({ x: homeStatue, y: 274, frame: 0, acc: 0 });
          spawnSparkBurst(homeStatue, 250, 0, 14, ['#fffbe0', '#ffe173', '#81c8cb']);
          emitEvent('crate_collect', { side: carrier.side });
          toastEach(v => [`${carrier.side === v ? 'BẠN' : foeName()} MANG THÍNH VỀ TƯỢNG! (${rw === 'gold' ? `+${SUPPLY_CRATE_GOLD}◆` : '+2 PHÉP'})`, carrier.side === v ? '#9fd28a' : '#e99981', 3.5]);
          state.crate = null;
          notifyHud();
        }
      }
    }

    // Ice Spikes Zones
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
          if (tickDmg) damageUnit(u, SPELLS.slow.tickDmg || 5, z.x, true, z.side);
        }
      }
      if (z.life <= 0) state.iceZones.splice(i, 1);
    }

    if (state.mode !== 'online') stepBotAI(api, dt);

    // Closest eligible Crate Collector per side (exempt from committedAcross & Bot retreat!)
    const crateRunner = [null, null];
    if (state.crate && state.crate.dropY >= state.crate.y && state.crate.carrierId === null) {
      for (const side of [0, 1]) {
        const eligible = state.units.filter(u => {
          if (u.side !== side || u.hp <= 0) return false;
          if (!['sword', 'sparta', 'archer'].includes(u.type)) return false;
          if (isHuman(side)) {
            const ord = side === 0 ? state.order : state.enemyOrder;
            return ord !== 'retreat' || (u.microOrder && u.microOrder.type === 'attack');
          }
          return u.botRole !== 'guard';
        });
        if (eligible.length > 0) {
          eligible.sort((a, b) => Math.hypot(a.x - state.crate.x, a.y - state.crate.y) - Math.hypot(b.x - state.crate.x, b.y - state.crate.y));
          crateRunner[side] = eligible[0].id;
        }
      }
    }

    const defFront = [getDefenseFrontX(0), getDefenseFrontX(1)];
    const enemiesInDef = [
      state.units.filter(u => u.side !== 0 && u.hp > 0 && u.x <= DEF_L + 15).length,
      state.units.filter(u => u.side !== 1 && u.hp > 0 && u.x >= DEF_R - 15).length,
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

    const windActive = state.activeEvent && state.activeEvent.type === 'wind';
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
      if (u.side === 1 && !isHuman(1) && u.type !== 'miner' && u.x < CENTER_X) u.committedAcross = true;

      const slowMul = u.slowTimer > 0 ? (SPELLS.slow.slowMul || 0.4) : 1.0;
      const moveMul = slowMul * (windActive && u.type !== 'miner' ? WIND_MOVE_MUL : 1.0);
      const atkMul = slowMul * (windActive && u.type !== 'miner' ? WIND_ATK_MUL : 1.0);
      const mineMul = slowMul * (windActive && u.type === 'miner' && u.action === 'mine' ? WIND_MINE_MUL : 1.0);
      const animMul = u.type === 'miner' && u.action === 'mine' ? mineMul : (u.actionLock > 0 ? atkMul : moveMul);

      u.cd = Math.max(0, u.cd - dt * atkMul);
      u.specialCd = Math.max(0, u.specialCd - dt);
      u.swordBlockCd = Math.max(0, u.swordBlockCd - dt);
      u.actionLock = Math.max(0, u.actionLock - dt * atkMul);

      if (u.stunTimer > 0) { setAction(u, 'idle'); continue; }

      const meta = cfg.actions[u.action] || cfg.actions.idle;
      const prevFrame = u.frame;
      u.animAcc += dt * animMul;
      while (u.animAcc >= 1 / meta.fps) {
        u.animAcc -= 1 / meta.fps;
        if (meta.loop) u.frame = (u.frame + 1) % meta.frames;
        else u.frame = Math.min(meta.frames - 1, u.frame + 1);
      }

      if (u.type === 'miner' && u.action === 'mine' && prevFrame !== 5 && u.frame === 5) {
        const m = u.mine >= 0 ? state.mines[u.mine] : state.mines[u.side * 4];
        const mineRate = getMinerGoldRate(u.side, state.stage, state.mode);
        const strikeGold = Math.round(mineRate * (10 / 14));
        if (u.side === 0) state.gold += strikeGold;
        else state.enemyGold += strikeGold;
        spawnSparkBurst(m.x + (u.side === 0 ? -10 : 10), m.y - 12, u.facing, 7);
        addPopup(m.x + (u.side === 0 ? -12 : 12), m.y + 16, `+${strikeGold}◆`, '#ffe173');
      }

      if (u.type === 'sparta' && u.spearState === 2 && u.actionLock <= 0) {
        const inHomeDef = u.side === 0 ? (u.x <= DEF_L && u.x >= SAFE_L - 10) : (u.x >= DEF_R && u.x <= SAFE_R + 10);
        if (inHomeDef) { u.spearState = 0; u.actionLock = 8 / 14; setAction(u, 'draw_spear', true); continue; }
      }

      const globalOrd = u.side === 0 ? state.order : (u.side === 1 ? state.enemyOrder : 'attack');
      const targetStatueSide = u.side === 2 ? (u.targetSide === 0 ? 0 : 1) : (1 - u.side);
      const enemyBaseX = targetStatueSide === 0 ? STATUE_L : STATUE_R;
      const enemySafeLimit = targetStatueSide === 1 ? SAFE_R - 8 : SAFE_L + 8;

      if (u.actionLock > 0) {
        const foes = state.units
          .filter(v => v.side !== u.side && v.hp > 0)
          .sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y));
        const foe = foes[0];

        if (u.action === 'leap_attack') {
          if (u.frame >= 2 && u.frame <= 7) u.x += (u.leapTargetX - u.x) * Math.min(1, dt * 7.5);
          if (u.frame >= 7 && !u.hitDealt) {
            u.hitDealt = true; state.shake = Math.max(state.shake, 2.2);
            for (const f of foes) if (Math.hypot(f.x - u.x, f.y - u.y) <= 46) damageUnit(f, 28, u.x, false, u.side);
          }
        } else if (u.type === 'archer' && u.action === 'attack' && u.frame >= 6 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time;
          launchBallisticArrow(u, foes, enemyBaseX);
        } else if (u.type === 'sparta' && u.action === 'throw' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true; u.spearState = 2; u.lastCombatTime = state.time;
          state.spears.push({ x: u.x + u.facing * 20, y: u.y - 34, side: u.side, dir: u.facing, speed: 350, life: 0.68, dmg: 75 });
          emitEvent('spear', { side: u.side });
        } else if (u.type === 'mage' && u.action === 'cast_single' && u.frame >= 4 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time;
          castMageFireball(foe ? foe.x : enemyBaseX, foe ? foe.y : u.y, u.side, u.x + u.facing * 22);
        } else if (u.type === 'mage' && u.action === 'cast_aoe' && u.frame >= 6 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time;
          const rawTx = foe ? foe.x : enemyBaseX;
          const dirM = rawTx >= u.x ? 1 : -1;
          const tx = u.x + dirM * Math.min(SPECS.mage.range, Math.abs(rawTx - u.x));
          spawnMageExplosion(tx, foe ? foe.y : u.y, u.side, 75, 72);
        } else if (u.type === 'giant' && (u.action === 'smash' || u.action === 'stomp') && u.frame >= 5 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time; state.shake = Math.max(state.shake, 5.0);
          emitEvent('smash', { side: u.side });
          const radius = u.action === 'smash' ? 74 : 62;
          let hitAny = false;
          for (const f of foes) {
            if (Math.hypot(f.x - (u.x + u.facing * 24), f.y - u.y) <= radius) {
              damageUnit(f, u.action === 'smash' ? spec.dmg : 30, u.x, false, u.side);
              hitAny = true;
            }
          }
          if (!hitAny) damageStatueIfNear(targetStatueSide, u.x, spec.range + 48, spec.dmg, u.side);
        } else if (u.type !== 'archer' && ['attack', 'jab', 'slash_down', 'slash_jab'].includes(u.action) && u.frame >= 3 && !u.hitDealt) {
          u.hitDealt = true; u.lastCombatTime = state.time;
          const dmgVal = u.type === 'sparta' && u.action !== 'jab' ? 18 : spec.dmg;
          if (foe && Math.hypot(foe.x - u.x, foe.y - u.y) <= spec.range + 20) {
            damageUnit(foe, dmgVal, u.x, false, u.side);
            emitEvent('melee', { side: u.side });
            if (u.action === 'jab') foe.slowTimer = Math.max(foe.slowTimer, 1.8);
          } else {
            damageStatueIfNear(targetStatueSide, u.x, spec.range + 48, dmgVal, u.side);
          }
        }
        continue;
      }

      // 1. MINER LOGIC
      if (u.type === 'miner') {
        const m = u.mine >= 0 ? state.mines[u.mine] : state.mines[u.side * 4];
        const isSafeMine = m.zone === 'safe';
        // Mine micro orders only exist while selected (cleared together with the selection).
        const isForcedMicro = isHuman(u.side) && u.microOrder && u.microOrder.type === 'mine';
        const defThreat = enemiesInDef[u.side] > 0 && !(alliesInDef[u.side] >= enemiesInDef[u.side] * 2);
        const botUnderAttackRetreat = u.side === 1 && !isHuman(1) && state.botUnderAttack && !isSafeMine;
        const mustRetreat = globalOrd === 'retreat' || (!isForcedMicro && (u.hurtRetreatTimer > 0 || botUnderAttackRetreat || (!isSafeMine && defThreat)));

        const gx = mustRetreat ? (u.side === 0 ? -24 - (u.id % 4) * 14 : WORLD_W + 24 + (u.id % 4) * 14) : (m.x + (u.side === 0 ? -44 : 44));
        const gy = mustRetreat ? (256 + (u.id % 4) * 18) : (m.y + 4);
        const dx = gx - u.x, dy = gy - u.y, d = Math.hypot(dx, dy);
        if (d > 5) {
          u.facing = Math.sign(dx) || u.facing;
          u.x += (dx / d) * Math.min(d, spec.speed * moveMul * dt);
          u.y += (dy / d) * Math.min(d, spec.speed * 0.7 * moveMul * dt);
          setAction(u, 'walk');
        } else if (!mustRetreat) {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'mine');
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
        continue;
      }

      // 1b. NEUTRAL CHAOS DEMON AI (side === 2 — marches cleanly toward assigned targetSide!)
      if (u.side === 2) {
        const targetDir = targetStatueSide === 0 ? -1 : 1;
        const dFoes = state.units
          .filter(v => v.side !== 2 && v.hp > 0 && v.x > SAFE_L + 4 && v.x < SAFE_R - 4)
          .sort((a, b) => {
            const da = Math.hypot(a.x - u.x, a.y - u.y) + (a.side === targetStatueSide ? 0 : 90);
            const db = Math.hypot(b.x - u.x, b.y - u.y) + (b.side === targetStatueSide ? 0 : 90);
            return da - db;
          });
        const dFoe = dFoes[0];
        const dFoeDist = dFoe ? Math.hypot(dFoe.x - u.x, (dFoe.y - u.y) * 1.15) : Infinity;
        const distToTargetStatue = Math.abs(enemyBaseX - u.x);
        const canHitTargetStatue = distToTargetStatue <= spec.range + 42;
        if ((dFoe && dFoeDist <= spec.range + 6) || canHitTargetStatue) {
          u.facing = dFoe && dFoeDist <= spec.range + 6 ? (Math.sign(dFoe.x - u.x) || targetDir) : targetDir;
          triggerAttack(u, spec, cfg, dFoe && dFoeDist <= spec.range + 6 ? dFoe : null, Math.min(dFoeDist, distToTargetStatue));
        } else {
          const engage = dFoe && Math.abs(dFoe.x - u.x) < 260;
          const gx = engage ? (dFoe.x - (Math.sign(dFoe.x - u.x) || targetDir) * 16) : (enemyBaseX - targetDir * 24);
          const gy = engage ? dFoe.y : (264 + (u.laneFrac - 0.5) * 44);
          const dx = gx - u.x, dy = gy - u.y, d = Math.hypot(dx, dy);
          if (d > 3) {
            u.facing = Math.sign(dx) || targetDir;
            u.x += (dx / d) * Math.min(d, spec.speed * moveMul * dt);
            u.y = Math.max(GROUND_TOP + 14, Math.min(GROUND_BOT - 8, u.y + (dy / d) * Math.min(d, spec.speed * 0.85 * moveMul * dt)));
            u.laneFrac = (u.y - GROUND_TOP) / (GROUND_BOT - GROUND_TOP);
            setAction(u, 'run');
          } else {
            u.facing = targetDir;
            setAction(u, 'idle');
          }
        }
        continue;
      }

      // 2. SUPPLY CRATE CARRIER & RUNNER (exempt from committedAcross & Bot retreat!)
      if (state.crate && state.crate.carrierId === u.id) {
        const homeStatue = u.side === 0 ? STATUE_L : STATUE_R;
        const dx = homeStatue - u.x;
        u.facing = Math.sign(dx) || (u.side === 0 ? -1 : 1);
        u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.08 * moveMul * dt);
        setAction(u, spec.moveAct);
        continue;
      }
      if (state.crate && state.crate.carrierId === null && crateRunner[u.side] === u.id) {
        const cdx = state.crate.x - u.x, cdy = state.crate.y - u.y, cd = Math.hypot(cdx, cdy);
        if (cd <= 22) {
          state.crate.carrierId = u.id;
          toastEach(v => [`${u.side === v ? 'QUÂN BẠN' : `QUÂN ${foeName()}`} (${spec.name}) đã nhặt thính! Đang chạy về tượng!`, '#ffe173', 2.4]);
          continue;
        }
        u.facing = Math.sign(cdx) || u.facing;
        u.x += (cdx / cd) * Math.min(cd, spec.speed * 1.12 * moveMul * dt);
        u.y += (cdy / cd) * Math.min(cd, spec.speed * 0.7 * moveMul * dt);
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

      // 3. SAFE ZONE SHELTER
      const inOwnSafe = u.side === 0 ? u.x <= SAFE_L : u.x >= SAFE_R;
      const playerRangedWaitMelee = isHuman(u.side) && spec.ranged && globalOrd !== 'retreat' && inOwnSafe &&
        meleeOutOfSafe[u.side] < 1 &&
        state.units.some(m => m.side === u.side && m.type !== 'miner' && !SPECS[m.type].ranged && m.hp > 0 &&
          (u.side === 0 ? m.x <= SAFE_L + 10 : m.x >= SAFE_R - 10));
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
          u.x += u.facing * Math.min(Math.abs(dx), spec.speed * 1.15 * moveMul * dt);
          setAction(u, spec.moveAct);
        } else {
          u.facing = u.side === 0 ? 1 : -1;
          setAction(u, 'idle');
        }
        continue;
      }

      // 4. COMBAT & STATIC-ANCHOR DEFENSE POSITIONING
      const effOrd = isHuman(u.side)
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
        let lockedRangedBand = false;
        if (isHuman(u.side) && u.microOrder && u.microOrder.x !== undefined) {
          gx = u.microOrder.x + (u.laneFrac - 0.5) * 44;
          if (u.microOrder.type === 'attack' && foe && Math.abs(foe.x - u.microOrder.x) < 180) {
            gx = foe.x; gy = foe.y; engagingFoe = true;
          }
        } else if (u.side === 1 && !isHuman(1) && spec.ranged && state.botUnderAttack && !u.committedAcross) {
          // Distribute defending Bot Archers & Mages across 3 bands:
          // 0: Front of Defense Zone | 1: Defense/Safe Border | 2: Behind Safe Zone stakes
          const band = u.id % 3;
          const jitter = (u.laneFrac - 0.5) * 44;
          if (band === 0) gx = DEF_R + 20 + jitter;
          else if (band === 1) gx = SAFE_R - 8 + jitter * 0.45;
          else gx = SAFE_R + 52 + jitter * 0.5;
          gy = GROUND_TOP + 22 + u.laneFrac * (GROUND_BOT - GROUND_TOP - 36);
          lockedRangedBand = true;
        } else if (effOrd === 'defend') {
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

        if (spec.ranged && meleeOutOfSafe[u.side] > 0 && effOrd === 'attack' && !engagingFoe && !lockedRangedBand) {
          if (u.side === 0) gx = Math.min(gx, meleeFrontX[0] - 78 + (u.laneFrac - 0.5) * 44);
          else gx = Math.max(gx, meleeFrontX[1] + 78 - (u.laneFrac - 0.5) * 44);
        }

        if (u.side === 0) gx = Math.min(gx, enemySafeLimit);
        else gx = Math.max(gx, enemySafeLimit);

        const dx = gx - u.x;
        const dy = engagingFoe ? (gy - u.y) : (gy - u.y) * 0.6;
        const d = Math.hypot(dx, dy);
        const stopTol = engagingFoe ? 2.5 : 5.5;
        if (d > stopTol) {
          u.facing = Math.sign(dx) || (foe && engagingFoe ? Math.sign(foe.x - u.x) : u.facing) || (u.side === 0 ? 1 : -1);
          u.x += (dx / d) * Math.min(d, spec.speed * moveMul * dt);
          const ySpd = engagingFoe ? spec.speed * 0.92 : spec.speed * 0.62;
          u.y = Math.max(GROUND_TOP + 14, Math.min(GROUND_BOT - 8, u.y + (dy / d) * Math.min(d, ySpd * moveMul * dt)));
          u.laneFrac = (u.y - GROUND_TOP) / (GROUND_BOT - GROUND_TOP);
          setAction(u, spec.moveAct);
        } else {
          u.facing = (foe && engagingFoe) ? (Math.sign(foe.x - u.x) || (u.side === 0 ? 1 : -1)) : (u.side === 0 ? 1 : -1);
          setAction(u, 'idle');
        }
      }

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

    // Deaths & Corpses (including +25◆ bounty for slaying Chaos Event Demons!)
    for (let i = state.units.length - 1; i >= 0; i--) {
      const u = state.units[i];
      if (u.hp <= 0) {
        if (u.side === 1 && u.type !== 'miner') state.recentBotDeaths.push(state.time);
        if (u.type === 'demon' && (u.lastHitBySide === 0 || u.lastHitBySide === 1)) {
          const bounty = SPECS.demon.bounty || 25;
          if (u.lastHitBySide === 0) state.gold += bounty;
          else state.enemyGold += bounty;
          addPopup(u.x, u.y, `+${bounty}◆`, '#ffe173');
        }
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

    // Ballistic Arrows
    for (let i = state.arrows.length - 1; i >= 0; i--) {
      const a = state.arrows[i];
      if (a.stuck) {
        a.stuckTimer -= dt;
        if (a.stuckTimer <= 0) state.arrows.splice(i, 1);
        continue;
      }
      a.prevX = a.x; a.prevY = a.y;
      a.x += a.vx * dt;
      a.y += a.vy * dt;
      a.vy += ARROW_GRAVITY * dt;
      a.angle = Math.atan2(a.vy, a.vx);

      const hit = state.units.find(u => {
        if (u.side === a.side || u.hp <= 0) return false;
        const hTop = u.type === 'giant' ? u.y - 98 : u.y - 52;
        return Math.abs(u.x - a.x) <= (u.type === 'giant' ? 22 : 13) && a.y >= hTop && a.y <= u.y + 4;
      });
      if (hit) {
        const headHit = a.isArc && a.vy > 40 && a.y < hit.y - 34;
        damageUnit(hit, headHit ? 26 : a.dmg, a.x, false, a.side);
        state.arrows.splice(i, 1);
      } else if (damageStatueIfNear(1 - a.side, a.x, 24, a.dmg, a.side)) {
        state.arrows.splice(i, 1);
      } else if (a.y >= a.groundY) {
        a.y = a.groundY; a.stuck = true; a.stuckTimer = 1.0;
      } else if (a.x < -160 || a.x > WORLD_W + 160) {
        state.arrows.splice(i, 1);
      }
    }

    // Thrown Spears
    for (let i = state.spears.length - 1; i >= 0; i--) {
      const p = state.spears[i];
      p.x += p.dir * p.speed * dt;
      p.life -= dt;
      const hit = state.units.find(u => u.side !== p.side && u.hp > 0 && Math.abs(u.x - p.x) < 16 && Math.abs(u.y - 26 - p.y) < 30);
      if (hit) { damageUnit(hit, p.dmg, p.x, false, p.side); state.spears.splice(i, 1); }
      else if (damageStatueIfNear(1 - p.side, p.x, 26, Math.round(p.dmg * 0.6), p.side)) state.spears.splice(i, 1);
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
    for (let i = state.mushrooms.length - 1; i >= 0; i--) {
      const m = state.mushrooms[i];
      m.acc += dt;
      while (m.acc >= 1 / 14) { m.acc -= 1 / 14; m.frame++; }
      if (m.frame >= 24) state.mushrooms.splice(i, 1);
    }
    for (let i = state.lightnings.length - 1; i >= 0; i--) {
      const lt = state.lightnings[i];
      lt.acc += dt;
      while (lt.acc >= 1 / 16) { lt.acc -= 1 / 16; lt.frame++; }
      if (lt.frame >= 20) state.lightnings.splice(i, 1);
    }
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

  reset(currentStage, currentMode, currentMapId);
  return api;
}
