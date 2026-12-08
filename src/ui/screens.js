// Front-End Screen Controller:
// Home (with corner Nickname), Offline Stage Select, Pack Select,
// Online Room List (n x 1), Online Waiting Room, Setting Modal, Pause/Result/Countdown/Vote Overlays

import { STAGES } from '../config/stages.js';
import { SPECS, UNIT_CLIPS } from '../config/units.js';
import { PACKS, getPlayablePackIds } from '../config/packs.js';
import { MAPS, getMapConfig } from '../config/maps.js';

const STAGE_COUNT = 5;
const MAP_IDS = Object.keys(MAPS);
const PACK_IDS = getPlayablePackIds();
const PACK_CARD_IMG = {
  order: './assets/ui/pack_card_order.png',
  chaos: './assets/ui/pack_card_chaos.png',
  sylvan: './assets/ui/pack_card_sylvan.png',
  inferno: './assets/ui/pack_card_inferno.png',
};

function loadSprite(src, onLoad) {
  const im = new Image();
  im.onload = () => onLoad(im);
  im.src = src;
}

function formatPauseLimit(lim) {
  if (lim < 0) return 'Không giới hạn';
  if (lim === 0) return '0 lần (Tắt)';
  return `${lim} lần`;
}

export function bindScreens({ sim, renderer, audio, audioEngine = null, menuBackdrop = null, profile = null, online = null }) {
  let activeScreen = 'home'; // 'home' | 'stages' | 'packs' | 'online' | 'room' | 'loading' | 'battle'
  let selectedStage = sim.state.stage || 3;
  let playerPack = 'order';
  let settingOpen = false;
  let resultShown = false;
  let inOnlineMatch = false;
  let currentRoom = null;
  let currentMySide = 0;
  let pendingPassRoom = null; // { displayCode, name }
  let activeOnlineModal = null;
  let prepEndAt = 0;
  let prepTick = null;
  let queueStartedAt = 0;
  let queueTick = null;
  let queueAckTimer = null;
  let loadState = null; // { rafId, targetPct, visualPct, lastSentPct, readySent, peerPct, frame, animAcc, lastTs, sprite, mySide }

  const battleHud = document.getElementById('battleHud');
  const screenHome = document.getElementById('screenHome');
  const screenStages = document.getElementById('screenStages');
  const screenPacks = document.getElementById('screenPacks');
  const screenOnline = document.getElementById('screenOnline');
  const screenRoom = document.getElementById('screenRoom');
  const screenLoading = document.getElementById('screenLoading');
  const modalSetting = document.getElementById('modalSetting');
  const modalPause = document.getElementById('modalPause');

  const playerNameInput = document.getElementById('playerNameInput');
  const roomListContainer = document.getElementById('roomListContainer');
  const onlineStatus = document.getElementById('onlineStatus');

  const modalCreateRoom = document.getElementById('modalCreateRoom');
  const createRoomName = document.getElementById('createRoomName');
  const createRoomPass = document.getElementById('createRoomPass');
  const modalQuickJoin = document.getElementById('modalQuickJoin');
  const quickJoinCode = document.getElementById('quickJoinCode');
  const quickJoinErr = document.getElementById('quickJoinErr');
  const modalRoomPass = document.getElementById('modalRoomPass');
  const joinRoomPassLabel = document.getElementById('joinRoomPassLabel');
  const joinRoomPass = document.getElementById('joinRoomPass');
  const joinRoomPassErr = document.getElementById('joinRoomPassErr');
  const modalMatchmaking = document.getElementById('modalMatchmaking');
  const matchmakeTimer = document.getElementById('matchmakeTimer');
  const matchmakeHint = modalMatchmaking ? modalMatchmaking.querySelector('.matchmake-hint') : null;
  const cancelMatchmakeBtn = document.getElementById('cancelMatchmakeBtn');
  const matchmakeBtn = document.getElementById('matchmakeBtn');

  // Waiting Room elements
  const roomHostEditWrap = document.getElementById('roomHostEditWrap');
  const roomNameInput = document.getElementById('roomNameInput');
  const roomPassInput = document.getElementById('roomPassInput');
  const roomPassEyeBtn = document.getElementById('roomPassEyeBtn');
  const roomSaveMetaBtn = document.getElementById('roomSaveMetaBtn');
  const roomGuestMetaWrap = document.getElementById('roomGuestMetaWrap');
  const roomTitleReadonly = document.getElementById('roomTitleReadonly');
  const roomLockReadonly = document.getElementById('roomLockReadonly');
  const roomDisplayCode = document.getElementById('roomDisplayCode');
  const roomInviteCode = document.getElementById('roomInviteCode');
  const copyInviteBtn = document.getElementById('copyInviteBtn');
  const roomHostName = document.getElementById('roomHostName');
  const roomHostRoleTag = document.getElementById('roomHostRoleTag');
  const roomHostPackImg = document.getElementById('roomHostPackImg');
  const roomHostPacks = document.getElementById('roomHostPacks');
  const roomGuestName = document.getElementById('roomGuestName');
  const roomGuestReadyTag = document.getElementById('roomGuestReadyTag');
  const roomKickBtn = document.getElementById('roomKickBtn');
  const roomGuestEmpty = document.getElementById('roomGuestEmpty');
  const roomGuestFilled = document.getElementById('roomGuestFilled');
  const roomGuestPackImg = document.getElementById('roomGuestPackImg');
  const roomGuestPacks = document.getElementById('roomGuestPacks');
  const roomPrepTimer = document.getElementById('roomPrepTimer');
  const roomPrevMapBtn = document.getElementById('roomPrevMapBtn');
  const roomNextMapBtn = document.getElementById('roomNextMapBtn');
  const roomMapPreview = document.getElementById('roomMapPreview');
  const roomMapName = document.getElementById('roomMapName');
  const roomPauseLimitSel = document.getElementById('roomPauseLimitSel');
  const roomPauseLimitReadonly = document.getElementById('roomPauseLimitReadonly');
  const roomStatus = document.getElementById('roomStatus');
  const roomBackBtn = document.getElementById('roomBackBtn');
  const roomActionBtn = document.getElementById('roomActionBtn');
  const roomActionLabel = document.getElementById('roomActionLabel');

  // Loading Screen elements
  const loadingMapTitle = document.getElementById('loadingMapTitle');
  const loadingVsLine = document.getElementById('loadingVsLine');
  const loadingRunnerCanvas = document.getElementById('loadingRunnerCanvas');
  const loadingBarFill = document.getElementById('loadingBarFill');
  const loadingPctText = document.getElementById('loadingPctText');
  const loadingStatusText = document.getElementById('loadingStatusText');

  // Stage Select elements
  const stageTitleBadge = document.getElementById('stageSelectBadge');
  const stagePreviewBg = document.getElementById('stagePreviewBg');
  const stageFocusLabel = document.getElementById('stageFocusLabel');
  const stageHpLabel = document.getElementById('stageHpLabel');
  const stageIndexLabel = document.getElementById('stageIndexLabel');
  const stageDots = document.getElementById('stageDots');
  const stageUnitCanvas = document.getElementById('stageUnitPreview');

  // Audio elements
  const bgmSlider = document.getElementById('bgmSlider');
  const sfxSlider = document.getElementById('sfxSlider');
  const bgmVal = document.getElementById('bgmVal');
  const sfxVal = document.getElementById('sfxVal');
  const bgmMuteBtn = document.getElementById('bgmMuteBtn');
  const sfxMuteBtn = document.getElementById('sfxMuteBtn');

  // Battle overlay elements
  const pauseTitle = document.getElementById('pauseTitle');
  const pauseSub = document.getElementById('pauseSub');
  const resumeBtn = document.getElementById('resumeBtn');
  const pauseRestartBtn = document.getElementById('pauseRestartBtn');
  const resumeCountdownOverlay = document.getElementById('resumeCountdownOverlay');
  const resumeCountdownNum = document.getElementById('resumeCountdownNum');
  const voteBanner = document.getElementById('voteBanner');
  const voteText = document.getElementById('voteText');
  const voteAcceptBtn = document.getElementById('voteAcceptBtn');
  const voteDeclineBtn = document.getElementById('voteDeclineBtn');
  const battleChat = document.getElementById('battleChat');
  const battleChatLog = document.getElementById('battleChatLog');
  const battleChatInput = document.getElementById('battleChatInput');
  const battleChatSend = document.getElementById('battleChatSend');

  function getNickname() {
    return profile ? profile.getName() : 'ChiếnBinh';
  }

  function closeOnlineModals() {
    activeOnlineModal = null;
    [modalCreateRoom, modalQuickJoin, modalRoomPass, modalMatchmaking].forEach(el => el?.classList.add('hidden'));
    stopQueueTimer();
  }

  function stopPrepTimer() {
    if (prepTick) clearInterval(prepTick);
    prepTick = null;
    prepEndAt = 0;
  }

  function startPrepTimer(prepMs) {
    stopPrepTimer();
    if (!prepMs || prepMs <= 0) {
      if (roomPrepTimer) roomPrepTimer.classList.add('hidden');
      return;
    }
    prepEndAt = performance.now() + prepMs;
    const updateLabel = () => {
      if (!roomPrepTimer) return;
      const rem = Math.max(0, Math.ceil((prepEndAt - performance.now()) / 1000));
      roomPrepTimer.textContent = `BẮT ĐẦU SAU: ${rem}s`;
      roomPrepTimer.classList.remove('hidden');
    };
    updateLabel();
    prepTick = setInterval(updateLabel, 250);
  }

  function stopQueueTimer() {
    if (queueTick) clearInterval(queueTick);
    queueTick = null;
    if (queueAckTimer) clearTimeout(queueAckTimer);
    queueAckTimer = null;
  }

  function startQueueTimer() {
    stopQueueTimer();
    queueStartedAt = performance.now();
    const update = () => {
      if (!matchmakeTimer) return;
      const sec = Math.floor((performance.now() - queueStartedAt) / 1000);
      const m = String(Math.floor(sec / 60)).padStart(2, '0');
      const s = String(sec % 60).padStart(2, '0');
      matchmakeTimer.textContent = `${m}:${s}`;
    };
    update();
    queueTick = setInterval(update, 500);
  }

  function stopLoadingFlow() {
    if (loadState && loadState.rafId && typeof cancelAnimationFrame === 'function') {
      cancelAnimationFrame(loadState.rafId);
    }
    loadState = null;
  }

  function drawLoadingRunner(state) {
    if (!loadingRunnerCanvas) return;
    const ctx = loadingRunnerCanvas.getContext('2d');
    if (!ctx) return;
    const cw = loadingRunnerCanvas.width || 560;
    const ch = loadingRunnerCanvas.height || 96;
    ctx.clearRect(0, 0, cw, ch);
    ctx.imageSmoothingEnabled = false;
    const im = state.sprite;
    if (!im || !im.complete || !im.naturalWidth) return;
    const clip = UNIT_CLIPS.sword;
    const [cellW, cellH] = clip.cell;
    const sc = 0.62;
    const dw = Math.round(cellW * sc);
    const dh = Math.round(cellH * sc);
    const tipX = Math.max(46, Math.min(cw - 46, (state.visualPct / 100) * cw));
    const dx = Math.round(tipX - clip.anchor[0] * sc);
    const dy = Math.round(ch - clip.anchor[1] * sc - 2);
    ctx.drawImage(im, state.frame * cellW, 0, cellW, cellH, dx, dy, dw, dh);
  }

  function startLoadingFlow(m) {
    stopLoadingFlow();
    stopPrepTimer();
    const mapCfg = getMapConfig(m.mapId, 'online');
    if (loadingMapTitle) loadingMapTitle.textContent = mapCfg.name.toUpperCase();
    if (loadingVsLine) {
      loadingVsLine.innerHTML = '';
      const p0 = document.createElement('span');
      p0.textContent = (m.names && m.names[0]) || 'Phe 1';
      p0.style.color = (PACKS[m.packs[0]] && PACKS[m.packs[0]].accent) || '#81c8cb';
      const sep = document.createElement('span');
      sep.className = 'loading-vs-sep';
      sep.textContent = 'VS';
      const p1 = document.createElement('span');
      p1.textContent = (m.names && m.names[1]) || 'Phe 2';
      p1.style.color = (PACKS[m.packs[1]] && PACKS[m.packs[1]].accent) || '#e99981';
      loadingVsLine.append(p0, sep, p1);
    }

    // Collect real match assets to preload for both packs + map layers
    const urls = [
      mapCfg.layers.sky,
      mapCfg.layers.mtns,
      mapCfg.layers.trees,
      mapCfg.layers.ground,
    ];
    for (const packId of m.packs || []) {
      const p = PACKS[packId];
      if (!p) continue;
      urls.push(p.statue, p.arrow, p.spear, p.shieldVfx);
      for (const u of ['miner', 'sword', 'archer']) {
        const moveAct = SPECS[u].moveAct;
        urls.push(`${p.unitRoot}/${u}/idle/idle_sheet_1x.png`);
        urls.push(`${p.unitRoot}/${u}/${moveAct}/${moveAct}_sheet_1x.png`);
      }
    }

    const sprite = new Image();
    sprite.src = './assets/units/order/sword/run/run_sheet_1x.png';

    const st = {
      rafId: 0,
      targetPct: 0,
      visualPct: 0,
      lastSentPct: -1,
      readySent: false,
      peerPct: 0,
      frame: 0,
      animAcc: 0,
      startedAt: performance.now(),
      lastTs: performance.now(),
      sprite,
      mySide: m.side,
    };
    loadState = st;

    const minDurationMs = 1250;
    let loaded = 0;
    const total = Math.max(1, urls.length);
    const onAssetDone = () => {
      if (loadState !== st) return;
      loaded++;
      st.targetPct = Math.min(100, Math.round((loaded / total) * 100));
    };

    for (const src of urls) {
      const im = new Image();
      im.onload = onAssetDone;
      im.onerror = onAssetDone;
      im.src = src;
    }

    // Headless test environments without requestAnimationFrame finish immediately
    if (typeof requestAnimationFrame !== 'function') {
      st.visualPct = 100;
      st.readySent = true;
      if (loadingBarFill) loadingBarFill.style.width = '100%';
      if (loadingPctText) loadingPctText.textContent = '100%';
      if (online) online.client.sendLoadReady();
      return;
    }

    const tick = now => {
      if (loadState !== st || activeScreen !== 'loading') return;
      const dt = Math.min(0.05, Math.max(0, (now - st.lastTs) / 1000));
      st.lastTs = now;

      // Animate Order Swordsman running sprite (10 frames @ 15 fps)
      const runMeta = UNIT_CLIPS.sword.actions.run;
      st.animAcc += dt;
      while (st.animAcc >= 1 / runMeta.fps) {
        st.animAcc -= 1 / runMeta.fps;
        st.frame = (st.frame + 1) % runMeta.frames;
      }

      // Smoothly progress bar up to min(realPreloadPct, timeCapPct)
      const timeCap = Math.min(100, ((now - st.startedAt) / minDurationMs) * 100);
      const goal = Math.min(st.targetPct, timeCap);
      st.visualPct = Math.min(goal, st.visualPct + dt * 115);
      if (st.targetPct >= 100 && timeCap >= 100) st.visualPct = 100;

      const shownPct = Math.round(st.visualPct);
      if (loadingBarFill) loadingBarFill.style.width = `${shownPct}%`;
      if (loadingPctText) loadingPctText.textContent = `${shownPct}%`;
      if (loadingStatusText) {
        loadingStatusText.textContent = st.readySent
          ? `Đã sẵn sàng — Đang chờ đối thủ (${st.peerPct}%)...`
          : 'Đang tải tài nguyên & kiểm tra độ ổn định...';
      }
      drawLoadingRunner(st);

      if (online && shownPct - st.lastSentPct >= 5) {
        st.lastSentPct = shownPct;
        online.client.sendLoadProgress(shownPct);
      }
      if (!st.readySent && shownPct >= 100) {
        st.readySent = true;
        if (online) online.client.sendLoadReady();
      }
      st.rafId = requestAnimationFrame(tick);
    };
    st.rafId = requestAnimationFrame(tick);
  }

  function openOnlineModal(el) {
    closeOnlineModals();
    if (!el) return;
    activeOnlineModal = el;
    el.classList.remove('hidden');
  }

  function hideVoteBanner() {
    if (voteBanner) voteBanner.classList.add('hidden');
  }

  function hideCountdown() {
    if (resumeCountdownOverlay) resumeCountdownOverlay.classList.add('hidden');
  }

  function clearBattleChat() {
    if (battleChatLog) battleChatLog.innerHTML = '';
    if (battleChatInput) battleChatInput.value = '';
  }

  function appendChatMessage({ name, pack, text }) {
    if (!battleChatLog || !text) return;
    const line = document.createElement('div');
    line.className = 'battle-chat-msg';
    const sender = document.createElement('span');
    sender.className = 'battle-chat-name';
    sender.style.color = (PACKS[pack] && PACKS[pack].accent) || '#81c8cb';
    sender.textContent = `${name}:`;
    const body = document.createElement('span');
    body.textContent = text;
    line.append(sender, body);
    battleChatLog.appendChild(line);
    while (battleChatLog.children.length > 40) battleChatLog.removeChild(battleChatLog.firstChild);
    battleChatLog.scrollTop = battleChatLog.scrollHeight;
  }

  function setScreen(next) {
    activeScreen = next;
    const inBattle = next === 'battle';
    battleHud.classList.toggle('hidden', !inBattle);
    screenHome.classList.toggle('hidden', next !== 'home');
    screenStages.classList.toggle('hidden', next !== 'stages');
    screenPacks.classList.toggle('hidden', next !== 'packs');
    if (screenOnline) screenOnline.classList.toggle('hidden', next !== 'online');
    if (screenRoom) screenRoom.classList.toggle('hidden', next !== 'room');
    if (screenLoading) screenLoading.classList.toggle('hidden', next !== 'loading');
    if (battleChat) battleChat.classList.toggle('hidden', !(inBattle && inOnlineMatch));
    if (next !== 'room') stopPrepTimer();
    if (next !== 'loading') stopLoadingFlow();
    closeOnlineModals();
    modalPause.classList.add('hidden');
    hideCountdown();
    hideVoteBanner();
    resultShown = false;

    renderer.setBackdropMode(!inBattle);
    if (menuBackdrop) menuBackdrop.setScreen(next === 'online' || next === 'room' || next === 'loading' ? 'stages' : next);

    if (!inBattle) {
      if (inOnlineMatch && online) {
        if (next !== 'room' && next !== 'loading') online.client.leaveRoom();
        online.useOnline(false);
        inOnlineMatch = false;
      }
      if ((next === 'home' || next === 'stages' || next === 'packs') && online) {
        online.client.disconnect();
        currentRoom = null;
      }
      sim.state.paused = true;
      if (audioEngine) audioEngine.setMode('menu');
    } else if (audioEngine) {
      audioEngine.setMode('battle');
    }

    if (next === 'home') renderer.setMap('03_frost');
    if (next === 'stages') renderStageCard();
    if (next === 'packs') renderPackCards();
    if (next === 'online') {
      currentRoom = null;
      if (onlineStatus) onlineStatus.textContent = '';
      if (online) {
        online.client.listRooms().catch(err => {
          if (onlineStatus) onlineStatus.textContent = `Lỗi kết nối: ${err.message}`;
          renderRoomList([]);
        });
      }
    }
    if (next === 'room' && currentRoom) renderWaitingRoom();
  }

  function syncAudioUI() {
    const a = audio.get();
    bgmSlider.value = a.bgmVolume;
    sfxSlider.value = a.sfxVolume;
    bgmVal.textContent = a.bgmMuted ? 'TẮT' : `${a.bgmVolume}%`;
    sfxVal.textContent = a.sfxMuted ? 'TẮT' : `${a.sfxVolume}%`;
    bgmMuteBtn.textContent = a.bgmMuted ? '🔇' : '🔊';
    sfxMuteBtn.textContent = a.sfxMuted ? '🔇' : '🔊';
    bgmMuteBtn.classList.toggle('muted', a.bgmMuted);
    sfxMuteBtn.classList.toggle('muted', a.sfxMuted);
  }

  function openSettings(open) {
    settingOpen = open;
    modalSetting.classList.toggle('hidden', !open);
    if (open) syncAudioUI();
  }

  function drawStageFocusSprite(unitType) {
    if (!stageUnitCanvas) return;
    const ctx = stageUnitCanvas.getContext('2d');
    ctx.clearRect(0, 0, stageUnitCanvas.width, stageUnitCanvas.height);
    const cfg = UNIT_CLIPS[unitType];
    if (!cfg) return;
    const packObj = PACKS[playerPack] || PACKS.order;
    const act = cfg.actions.idle ? 'idle' : Object.keys(cfg.actions)[0];
    loadSprite(`${packObj.unitRoot}/${unitType}/${act}/${act}_sheet_1x.png`, im => {
      if (STAGES[selectedStage].focus !== unitType) return;
      ctx.clearRect(0, 0, stageUnitCanvas.width, stageUnitCanvas.height);
      ctx.imageSmoothingEnabled = false;
      const [cw, ch] = cfg.cell;
      const sc = unitType === 'giant' ? 0.85 : 1.05;
      const dw = Math.round(cw * sc);
      const dh = Math.round(ch * sc);
      const dx = Math.round((stageUnitCanvas.width - dw) / 2);
      const dy = Math.round(stageUnitCanvas.height - dh + (unitType === 'giant' ? 16 : 8));
      ctx.drawImage(im, 0, 0, cw, ch, dx, dy, dw, dh);
    });
  }

  function renderStageCard() {
    const stg = STAGES[selectedStage] || STAGES[3];
    const mapCfg = getMapConfig(stg.mapId, 'offline');
    const focusSpec = SPECS[stg.focus];
    stageTitleBadge.textContent = stg.title;
    stagePreviewBg.style.backgroundImage = `url('${mapCfg.plate}')`;
    stagePreviewBg.style.backgroundPosition = '50% center';
    stagePreviewBg.style.boxShadow = 'none';
    stageFocusLabel.textContent = `★ ${focusSpec.name} · ${mapCfg.name}`;
    stageHpLabel.textContent = `🏛 TƯỢNG ${stg.enemyStatueHp} HP`;
    stageIndexLabel.textContent = `${selectedStage}/${STAGE_COUNT}`;
    renderer.setMap(stg.mapId);
    drawStageFocusSprite(stg.focus);

    if (stageDots) {
      stageDots.querySelectorAll('.s-dot').forEach(dot => {
        dot.classList.toggle('active', Number(dot.dataset.stageDot) === selectedStage);
      });
    }
  }

  function renderPackCards() {
    document.querySelectorAll('[data-pick-pack]').forEach(btn => {
      const id = btn.dataset.pickPack;
      const isSelected = id === playerPack;
      btn.textContent = isSelected ? 'ĐANG DÙNG' : 'CHỌN';
      btn.classList.toggle('picked', isSelected);
      btn.closest('.pack-card')?.classList.toggle('selected', isSelected);
    });
  }

  function renderRoomList(rooms) {
    if (!roomListContainer) return;
    roomListContainer.innerHTML = '';
    if (!rooms || rooms.length === 0) {
      const empty = document.createElement('div');
      empty.className = 'room-empty';
      empty.textContent = 'Chưa có phòng chờ nào — Bấm TẠO PHÒNG để bắt đầu.';
      roomListContainer.appendChild(empty);
      return;
    }
    for (const r of rooms) {
      const row = document.createElement('div');
      row.className = 'room-row';

      const titleWrap = document.createElement('div');
      titleWrap.className = 'room-row-title';
      const nameEl = document.createElement('span');
      nameEl.className = 'room-row-name';
      nameEl.textContent = r.name;
      const codeEl = document.createElement('span');
      codeEl.className = 'room-row-code';
      codeEl.textContent = `#${r.displayCode}`;
      titleWrap.append(nameEl, codeEl);

      const mapEl = document.createElement('span');
      mapEl.className = 'room-row-map';
      mapEl.textContent = (MAPS[r.mapId] || MAPS['03_frost']).name;

      const lockEl = document.createElement('span');
      lockEl.className = 'room-row-lock';
      lockEl.textContent = r.hasPassword ? '🔒' : '';
      lockEl.title = r.hasPassword ? 'Phòng có mật khẩu' : 'Phòng công khai';

      const capEl = document.createElement('span');
      capEl.className = `room-row-cap${r.players >= 2 ? ' full' : ''}`;
      capEl.textContent = `${r.players}/2`;

      const btn = document.createElement('button');
      btn.className = 'room-join-btn';
      btn.textContent = 'THAM GIA';
      btn.disabled = r.players >= 2;
      btn.onclick = () => {
        audio.playUiBlip(620);
        if (r.hasPassword) {
          pendingPassRoom = { displayCode: r.displayCode, name: r.name };
          if (joinRoomPassLabel) joinRoomPassLabel.textContent = `MẬT KHẨU · ${r.name}`;
          if (joinRoomPass) { joinRoomPass.value = ''; joinRoomPass.type = 'password'; }
          if (joinRoomPassErr) joinRoomPassErr.textContent = '';
          openOnlineModal(modalRoomPass);
          joinRoomPass?.focus();
        } else if (online) {
          online.client.joinRoom({ displayCode: r.displayCode, password: '', name: getNickname(), pack: playerPack })
            .catch(err => { if (onlineStatus) onlineStatus.textContent = `Lỗi: ${err.message}`; });
        }
      };

      row.append(titleWrap, mapEl, lockEl, capEl, btn);
      roomListContainer.appendChild(row);
    }
  }

  function renderPackButtons(container, activePack, opponentPack, canEdit) {
    if (!container) return;
    container.innerHTML = '';
    for (const id of PACK_IDS) {
      const btn = document.createElement('button');
      btn.className = 'room-pack-btn';
      btn.textContent = PACKS[id].name.toUpperCase();
      const isMine = id === activePack;
      const isTaken = id === opponentPack;
      if (isMine) btn.classList.add('active');
      if (isTaken) btn.classList.add('taken');
      btn.disabled = !canEdit || isTaken;
      if (canEdit && !isTaken) {
        btn.onclick = () => {
          audio.playUiBlip(620);
          playerPack = id;
          if (online) online.client.pickPack(id);
        };
      }
      container.appendChild(btn);
    }
  }

  function renderWaitingRoom() {
    if (!currentRoom) return;
    const r = currentRoom;
    const isMatchmade = !!r.isMatchmade;
    const isHost = currentMySide === 0;
    const canHostEdit = isHost && !isMatchmade;
    const host = r.players[0];
    const guest = r.players[1];

    if (roomHostEditWrap) roomHostEditWrap.classList.toggle('hidden', !(isHost || isMatchmade));
    if (roomGuestMetaWrap) roomGuestMetaWrap.classList.toggle('hidden', isHost || isMatchmade);
    if (isMatchmade) {
      if (roomNameInput) { roomNameInput.value = r.name; roomNameInput.disabled = true; }
      if (roomPassInput) { roomPassInput.type = 'password'; roomPassInput.value = '••••••••'; roomPassInput.disabled = true; }
      if (roomPassEyeBtn) { roomPassEyeBtn.disabled = true; roomPassEyeBtn.classList.remove('shown'); }
      if (roomSaveMetaBtn) roomSaveMetaBtn.classList.add('hidden');
      startPrepTimer(r.prepMs);
    } else if (isHost) {
      if (roomNameInput) { roomNameInput.disabled = false; if (document.activeElement !== roomNameInput) roomNameInput.value = r.name; }
      if (roomPassInput) { roomPassInput.disabled = false; if (document.activeElement !== roomPassInput) roomPassInput.value = r.password || ''; }
      if (roomPassEyeBtn) roomPassEyeBtn.disabled = false;
      if (roomSaveMetaBtn) roomSaveMetaBtn.classList.remove('hidden');
      stopPrepTimer();
      if (roomPrepTimer) roomPrepTimer.classList.add('hidden');
    } else {
      if (roomTitleReadonly) roomTitleReadonly.textContent = r.name;
      if (roomLockReadonly) roomLockReadonly.classList.toggle('hidden', !r.hasPassword);
      stopPrepTimer();
      if (roomPrepTimer) roomPrepTimer.classList.add('hidden');
    }

    if (roomDisplayCode) roomDisplayCode.textContent = `#${r.displayCode}`;
    if (roomInviteCode) roomInviteCode.textContent = r.inviteCode;

    // Left slot (Host / Player 1)
    if (host) {
      if (roomHostName) roomHostName.textContent = host.name;
      if (roomHostRoleTag) {
        if (isMatchmade) {
          roomHostRoleTag.textContent = host.ready ? 'SẴN SÀNG' : 'CHƯA SẴN';
          roomHostRoleTag.classList.remove('host');
          roomHostRoleTag.classList.toggle('ready', host.ready);
        } else {
          roomHostRoleTag.textContent = 'CHỦ PHÒNG';
          roomHostRoleTag.classList.add('host');
          roomHostRoleTag.classList.remove('ready');
        }
      }
      if (roomHostPackImg) roomHostPackImg.src = PACK_CARD_IMG[host.pack] || PACK_CARD_IMG.order;
      renderPackButtons(roomHostPacks, host.pack, guest ? guest.pack : null, currentMySide === 0);
    }

    // Center map & pause limit
    const mapCfg = getMapConfig(r.mapId, 'online');
    if (roomMapPreview) roomMapPreview.style.backgroundImage = `url('${mapCfg.plate}')`;
    if (roomMapName) roomMapName.textContent = mapCfg.name;
    if (roomPrevMapBtn) roomPrevMapBtn.classList.toggle('hidden', !canHostEdit);
    if (roomNextMapBtn) roomNextMapBtn.classList.toggle('hidden', !canHostEdit);
    if (roomPauseLimitSel) {
      roomPauseLimitSel.classList.toggle('hidden', !canHostEdit);
      roomPauseLimitSel.value = String(r.pauseLimit);
    }
    if (roomPauseLimitReadonly) {
      roomPauseLimitReadonly.classList.toggle('hidden', canHostEdit);
      roomPauseLimitReadonly.textContent = formatPauseLimit(r.pauseLimit);
    }

    // Right slot (Guest / Player 2)
    if (guest) {
      if (roomGuestName) roomGuestName.textContent = guest.name;
      if (roomGuestEmpty) roomGuestEmpty.classList.add('hidden');
      if (roomGuestFilled) roomGuestFilled.classList.remove('hidden');
      if (roomGuestPackImg) roomGuestPackImg.src = PACK_CARD_IMG[guest.pack] || PACK_CARD_IMG.chaos;
      if (roomGuestReadyTag) {
        roomGuestReadyTag.textContent = guest.ready ? 'SẴN SÀNG' : 'CHƯA SẴN';
        roomGuestReadyTag.classList.toggle('ready', guest.ready);
      }
      if (roomKickBtn) roomKickBtn.classList.toggle('hidden', !canHostEdit);
      renderPackButtons(roomGuestPacks, guest.pack, host ? host.pack : null, currentMySide === 1);
    } else {
      if (roomGuestName) roomGuestName.textContent = 'Đang chờ...';
      if (roomGuestEmpty) roomGuestEmpty.classList.remove('hidden');
      if (roomGuestFilled) roomGuestFilled.classList.add('hidden');
      if (roomGuestReadyTag) {
        roomGuestReadyTag.textContent = 'CHỜ';
        roomGuestReadyTag.classList.remove('ready');
      }
      if (roomKickBtn) roomKickBtn.classList.add('hidden');
    }

    // Bottom-right START / READY button
    if (roomActionBtn && roomActionLabel) {
      if (isMatchmade) {
        const me = r.players[currentMySide];
        roomActionLabel.textContent = me && me.ready ? 'HỦY SẴN' : 'READY';
        roomActionBtn.disabled = false;
      } else if (isHost) {
        roomActionLabel.textContent = 'START';
        roomActionBtn.disabled = !(guest && guest.ready);
      } else {
        roomActionLabel.textContent = guest && guest.ready ? 'HỦY SẴN' : 'READY';
        roomActionBtn.disabled = false;
      }
    }
  }

  function startOfflineBattle() {
    if (online) { online.client.disconnect(); online.useOnline(false); }
    inOnlineMatch = false;
    currentRoom = null;
    const enemyPack = playerPack === 'order' ? 'chaos' : 'order';
    const stg = STAGES[selectedStage] || STAGES[3];
    renderer.setPacks([playerPack, enemyPack]);
    renderer.setMap(stg.mapId);
    const leftTag = document.getElementById('leftSideTag');
    if (leftTag) leftTag.textContent = `${getNickname().toUpperCase()} · ${PACKS[playerPack].name.toUpperCase()}`;
    if (pauseRestartBtn) pauseRestartBtn.textContent = 'CHƠI LẠI';
    sim.reset(selectedStage, 'offline', stg.mapId);
    renderer.resetCamera();
    setScreen('battle');
    sim.state.paused = false;
    sim.notifyHud();
  }

  function onOnlineMessage(m) {
    if (!m) return;
    if (m.t === 'rooms') {
      renderRoomList(m.rooms);
      if (onlineStatus && (onlineStatus.textContent.startsWith('Đang tải') || onlineStatus.textContent.startsWith('Mất kết nối'))) {
        onlineStatus.textContent = '';
      }
    } else if (m.t === 'roomState') {
      currentRoom = m.room;
      currentMySide = m.mySide;
      closeOnlineModals();
      if (activeScreen !== 'room' && m.room.phase === 'lobby') setScreen('room');
      else renderWaitingRoom();
    } else if (m.t === 'error') {
      if (activeOnlineModal === modalRoomPass && joinRoomPassErr) {
        joinRoomPassErr.textContent = m.msg;
      } else if (activeOnlineModal === modalQuickJoin && quickJoinErr) {
        quickJoinErr.textContent = m.msg;
      } else if (onlineStatus) {
        onlineStatus.textContent = m.msg;
      }
    } else if (m.t === 'notice') {
      if (activeScreen === 'room' && roomStatus) roomStatus.textContent = m.msg;
      else if (activeScreen === 'online' && onlineStatus) onlineStatus.textContent = m.msg;
    } else if (m.t === 'kicked' || m.t === 'roomClosed') {
      currentRoom = null;
      setScreen('online');
      if (onlineStatus) onlineStatus.textContent = m.msg || 'Bạn đã rời khỏi phòng.';
    } else if (m.t === 'queueStatus') {
      if (queueAckTimer) { clearTimeout(queueAckTimer); queueAckTimer = null; }
      if (m.searching) {
        if (matchmakeHint) matchmakeHint.textContent = 'Đang tìm đối thủ...';
        if (activeOnlineModal !== modalMatchmaking) {
          openOnlineModal(modalMatchmaking);
          startQueueTimer();
        }
      } else if (activeOnlineModal === modalMatchmaking) {
        closeOnlineModals();
      }
    } else if (m.t === 'loadingStart') {
      currentMySide = m.side;
      setScreen('loading');
      startLoadingFlow(m);
    } else if (m.t === 'loadState') {
      if (loadState && Array.isArray(m.pcts)) {
        loadState.peerPct = m.pcts[1 - loadState.mySide] ?? 0;
      }
    } else if (m.t === 'start') {
      stopLoadingFlow();
      inOnlineMatch = true;
      if (online) online.useOnline(true);
      const myPack = m.packs[m.side];
      const foePack = m.packs[1 - m.side];
      const myName = (m.names && m.names[m.side]) || 'BẠN';
      const foeName = (m.names && m.names[1 - m.side]) || 'ĐỐI THỦ';
      renderer.setPacks([myPack, foePack]);
      renderer.setMap(m.mapId);
      const leftTag = document.getElementById('leftSideTag');
      const rightTag = document.getElementById('rightSideTag');
      if (leftTag) leftTag.textContent = `${myName} · ${PACKS[myPack].name.toUpperCase()}`;
      if (rightTag) rightTag.textContent = `${foeName} · ${PACKS[foePack].name.toUpperCase()}`;
      if (pauseRestartBtn) pauseRestartBtn.textContent = 'TRỞ LẠI PHÒNG';
      clearBattleChat();
      renderer.resetCamera();
      setScreen('battle');
      sim.notifyHud();
    } else if (m.t === 'chat') {
      appendChatMessage(m);
    } else if (m.t === 'restarted') {
      resultShown = false;
      modalPause.classList.add('hidden');
      hideCountdown();
      hideVoteBanner();
      renderer.resetCamera();
    } else if (m.t === 'returnedToRoom') {
      inOnlineMatch = false;
      if (online) online.useOnline(false);
      setScreen('room');
    } else if (m.t === 'voteState') {
      if (!m.kind || activeScreen !== 'battle') {
        hideVoteBanner();
        return;
      }
      const label = m.kind === 'returnRoom' ? 'trở lại phòng chờ' : 'chơi lại nhanh';
      const fromMe = m.from === currentMySide;
      if (voteText) voteText.textContent = fromMe ? `Đang chờ đối thủ đồng ý ${label}...` : `Đối thủ muốn ${label}`;
      if (voteAcceptBtn) voteAcceptBtn.classList.toggle('hidden', fromMe);
      if (voteDeclineBtn) voteDeclineBtn.textContent = fromMe ? 'HỦY' : 'TỪ CHỐI';
      if (voteBanner) voteBanner.classList.remove('hidden');
    } else if (m.t === 'opponentLeft' || m.t === 'disconnected') {
      currentRoom = null;
      stopLoadingFlow();
      const msg = m.t === 'opponentLeft' ? (m.msg || 'Đối thủ đã thoát trận.') : 'Mất kết nối máy chủ.';
      if (activeScreen === 'battle' || activeScreen === 'room' || activeScreen === 'loading') {
        setScreen('online');
      }
      if (onlineStatus) onlineStatus.textContent = msg;
    }
  }

  function syncBattleOverlay(h) {
    if (activeScreen !== 'battle') return;

    // 1. Victory / Defeat overlay
    if (h.winner !== null) {
      hideCountdown();
      if (!resultShown) {
        resultShown = true;
        pauseTitle.textContent = h.winner === 0 ? 'CHIẾN THẮNG!' : 'THẤT BẠI!';
        pauseTitle.classList.toggle('win', h.winner === 0);
        pauseTitle.classList.toggle('lose', h.winner !== 0);
        if (pauseSub) pauseSub.classList.add('hidden');
        resumeBtn.classList.add('hidden');
        modalPause.classList.remove('hidden');
      }
      return;
    }

    resultShown = false;

    // 2. Online synchronized 3-2-1 countdown (hides pause/waiting modal immediately on both sides!)
    if (h.isOnline && h.resumeMs > 0) {
      modalPause.classList.add('hidden');
      if (resumeCountdownOverlay && resumeCountdownNum) {
        resumeCountdownNum.textContent = String(Math.min(3, Math.max(1, Math.ceil(h.resumeMs / 1000))));
        resumeCountdownOverlay.classList.remove('hidden');
      }
      return;
    }
    hideCountdown();

    // 3. Pause / Waiting modal
    pauseTitle.classList.remove('win', 'lose');
    if (h.isOnline && h.pausedByFoe) {
      pauseTitle.textContent = 'ĐỐI THỦ ĐANG TẠM DỪNG';
      if (pauseSub) {
        pauseSub.textContent = 'Đang chờ đối thủ bấm tiếp tục...';
        pauseSub.classList.remove('hidden');
      }
      resumeBtn.classList.add('hidden');
      modalPause.classList.remove('hidden');
    } else {
      pauseTitle.textContent = 'TẠM DỪNG';
      if (pauseSub) pauseSub.classList.add('hidden');
      resumeBtn.classList.remove('hidden');
      modalPause.classList.toggle('hidden', !h.paused);
    }
  }

  // Home Nickname (per-browser localStorage)
  if (playerNameInput && profile) {
    playerNameInput.value = profile.getName();
    const saveNick = () => { playerNameInput.value = profile.setName(playerNameInput.value); };
    playerNameInput.addEventListener('blur', saveNick);
    playerNameInput.addEventListener('keydown', e => {
      if (e.key === 'Enter') { saveNick(); playerNameInput.blur(); }
    });
  }

  // Password eye toggles
  document.querySelectorAll('[data-toggle-eye]').forEach(btn => {
    btn.onclick = () => {
      if (btn.disabled) return;
      const target = document.getElementById(btn.dataset.toggleEye);
      if (!target || target.disabled) return;
      const show = target.type === 'password';
      target.type = show ? 'text' : 'password';
      btn.classList.toggle('shown', show);
    };
  });

  // Modal close buttons & backdrop clicks
  document.querySelectorAll('[data-close-modal]').forEach(btn => {
    btn.onclick = () => { audio.playUiBlip(440); closeOnlineModals(); };
  });
  [modalCreateRoom, modalQuickJoin, modalRoomPass].forEach(el => {
    if (el) el.addEventListener('click', e => { if (e.target === el) closeOnlineModals(); });
  });

  // Home buttons
  document.getElementById('btnOffline').onclick = () => { audio.playUiBlip(620); setScreen('stages'); };
  document.getElementById('btnOnline').onclick = () => { audio.playUiBlip(600); setScreen('online'); };
  document.getElementById('btnPacks').onclick = () => { audio.playUiBlip(580); setScreen('packs'); };

  // Online Room List actions
  const onlineRefreshBtn = document.getElementById('onlineRefreshBtn');
  const openCreateRoomBtn = document.getElementById('openCreateRoomBtn');
  const openQuickJoinBtn = document.getElementById('openQuickJoinBtn');
  const confirmCreateRoomBtn = document.getElementById('confirmCreateRoomBtn');
  const confirmQuickJoinBtn = document.getElementById('confirmQuickJoinBtn');
  const confirmRoomPassBtn = document.getElementById('confirmRoomPassBtn');
  const onlineHomeBtn = document.getElementById('onlineHomeBtn');

  if (onlineRefreshBtn && online) {
    onlineRefreshBtn.onclick = () => {
      audio.playUiBlip(580);
      if (onlineStatus) onlineStatus.textContent = 'Đang tải lại danh sách phòng...';
      online.client.listRooms().catch(err => {
        if (onlineStatus) onlineStatus.textContent = `Lỗi kết nối: ${err.message}`;
        renderRoomList([]);
      });
    };
  }

  if (openCreateRoomBtn) {
    openCreateRoomBtn.onclick = () => {
      audio.playUiBlip(620);
      if (createRoomName) createRoomName.value = '';
      if (createRoomPass) { createRoomPass.value = ''; createRoomPass.type = 'password'; }
      openOnlineModal(modalCreateRoom);
      createRoomName?.focus();
    };
  }
  if (confirmCreateRoomBtn && online) {
    const doCreate = () => {
      audio.playUiBlip(660);
      online.client.createRoom({
        name: getNickname(),
        roomName: createRoomName ? createRoomName.value : '',
        password: createRoomPass ? createRoomPass.value : '',
        pack: playerPack,
        mapId: '03_frost',
        pauseLimit: 3,
      }).catch(err => {
        closeOnlineModals();
        if (onlineStatus) onlineStatus.textContent = `Lỗi: ${err.message}`;
      });
    };
    confirmCreateRoomBtn.onclick = doCreate;
    createRoomName?.addEventListener('keydown', e => { if (e.key === 'Enter') doCreate(); });
    createRoomPass?.addEventListener('keydown', e => { if (e.key === 'Enter') doCreate(); });
  }

  if (openQuickJoinBtn) {
    openQuickJoinBtn.onclick = () => {
      audio.playUiBlip(620);
      if (quickJoinCode) quickJoinCode.value = '';
      if (quickJoinErr) quickJoinErr.textContent = '';
      openOnlineModal(modalQuickJoin);
      quickJoinCode?.focus();
    };
  }
  if (confirmQuickJoinBtn && online) {
    const doQuickJoin = () => {
      const code = (quickJoinCode ? quickJoinCode.value : '').trim().toUpperCase();
      if (code.length < 6) {
        if (quickJoinErr) quickJoinErr.textContent = 'Vui lòng nhập đủ mã 6 ký tự.';
        return;
      }
      audio.playUiBlip(660);
      online.client.quickJoin({ code, name: getNickname(), pack: playerPack })
        .catch(err => { if (quickJoinErr) quickJoinErr.textContent = `Lỗi: ${err.message}`; });
    };
    confirmQuickJoinBtn.onclick = doQuickJoin;
    quickJoinCode?.addEventListener('keydown', e => { if (e.key === 'Enter') doQuickJoin(); });
  }

  if (confirmRoomPassBtn && online) {
    const doJoinPass = () => {
      if (!pendingPassRoom) return;
      audio.playUiBlip(660);
      online.client.joinRoom({
        displayCode: pendingPassRoom.displayCode,
        password: joinRoomPass ? joinRoomPass.value : '',
        name: getNickname(),
        pack: playerPack,
      }).catch(err => { if (joinRoomPassErr) joinRoomPassErr.textContent = `Lỗi: ${err.message}`; });
    };
    confirmRoomPassBtn.onclick = doJoinPass;
    joinRoomPass?.addEventListener('keydown', e => { if (e.key === 'Enter') doJoinPass(); });
  }

  if (onlineHomeBtn) {
    onlineHomeBtn.onclick = () => { audio.playUiBlip(460); if (online) online.client.leaveQueue(); setScreen('home'); };
  }

  if (matchmakeBtn && online) {
    matchmakeBtn.onclick = () => {
      audio.playUiBlip(700, 0.08);
      if (matchmakeHint) matchmakeHint.textContent = 'Đang kết nối hàng đợi...';
      openOnlineModal(modalMatchmaking);
      startQueueTimer();
      queueAckTimer = setTimeout(() => {
        if (activeOnlineModal === modalMatchmaking && matchmakeHint) {
          matchmakeHint.textContent = 'Server chưa phản hồi ghép trận — hãy tắt (Ctrl+C) và chạy lại npm run start:lan!';
        }
      }, 3000);
      online.client.joinQueue({ name: getNickname(), pack: playerPack }).catch(err => {
        closeOnlineModals();
        if (onlineStatus) onlineStatus.textContent = `Lỗi kết nối: ${err.message}`;
      });
    };
  }
  if (cancelMatchmakeBtn && online) {
    cancelMatchmakeBtn.onclick = () => {
      audio.playUiBlip(440);
      online.client.leaveQueue();
      closeOnlineModals();
    };
  }

  // Waiting Room controls
  if (roomSaveMetaBtn && online) {
    const saveMeta = () => {
      if (!currentRoom || currentMySide !== 0) return;
      audio.playUiBlip(600);
      online.client.updateRoom({
        roomName: roomNameInput ? roomNameInput.value : currentRoom.name,
        password: roomPassInput ? roomPassInput.value : '',
      });
      if (roomStatus) roomStatus.textContent = 'Đã cập nhật thông tin phòng.';
    };
    roomSaveMetaBtn.onclick = saveMeta;
    roomNameInput?.addEventListener('keydown', e => { if (e.key === 'Enter') saveMeta(); });
    roomPassInput?.addEventListener('keydown', e => { if (e.key === 'Enter') saveMeta(); });
  }

  if (copyInviteBtn) {
    copyInviteBtn.onclick = () => {
      if (!currentRoom) return;
      audio.playUiBlip(640);
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(currentRoom.inviteCode).catch(() => {});
      }
      if (roomStatus) roomStatus.textContent = `Đã sao chép mã vào nhanh: ${currentRoom.inviteCode}`;
    };
  }

  function stepRoomMap(delta) {
    if (!currentRoom || currentMySide !== 0 || !online) return;
    audio.playUiBlip(540);
    const idx = Math.max(0, MAP_IDS.indexOf(currentRoom.mapId));
    const nextId = MAP_IDS[(idx + delta + MAP_IDS.length) % MAP_IDS.length];
    online.client.updateRoom({ mapId: nextId });
  }
  if (roomPrevMapBtn) roomPrevMapBtn.onclick = () => stepRoomMap(-1);
  if (roomNextMapBtn) roomNextMapBtn.onclick = () => stepRoomMap(1);

  if (roomPauseLimitSel && online) {
    roomPauseLimitSel.onchange = e => {
      if (!currentRoom || currentMySide !== 0) return;
      audio.playUiBlip(560);
      online.client.updateRoom({ pauseLimit: Number(e.target.value) });
    };
  }

  if (roomKickBtn && online) {
    roomKickBtn.onclick = () => {
      audio.playUiBlip(420);
      online.client.kickGuest();
    };
  }

  if (roomBackBtn && online) {
    roomBackBtn.onclick = () => {
      audio.playUiBlip(460);
      online.client.leaveRoom();
      currentRoom = null;
      setScreen('online');
    };
  }

  if (roomActionBtn && online) {
    roomActionBtn.onclick = () => {
      if (!currentRoom) return;
      audio.playUiBlip(720, 0.08);
      if (currentRoom.isMatchmade) online.client.setReady();
      else if (currentMySide === 0) online.client.startMatch();
      else online.client.setReady();
    };
  }

  // Mutual Consent Vote buttons
  if (voteAcceptBtn && online) {
    voteAcceptBtn.onclick = () => { audio.playUiBlip(680); online.client.respondVote(true); };
  }
  if (voteDeclineBtn && online) {
    voteDeclineBtn.onclick = () => { audio.playUiBlip(420); online.client.respondVote(false); };
  }

  // In-Match Online Chat controls
  if (battleChatInput && online) {
    const submitChat = () => {
      const text = battleChatInput.value.trim();
      if (text) online.client.sendChat(text);
      battleChatInput.value = '';
      battleChatInput.blur();
    };
    if (battleChatSend) battleChatSend.onclick = submitChat;
    battleChatInput.addEventListener('keydown', e => {
      if (e.key === 'Enter') { e.preventDefault(); submitChat(); }
      else if (e.key === 'Escape') { e.preventDefault(); battleChatInput.blur(); }
    });
  }

  // Stage Select controls
  document.getElementById('prevStageBtn').onclick = () => {
    audio.playUiBlip(500);
    selectedStage = selectedStage <= 1 ? STAGE_COUNT : selectedStage - 1;
    renderStageCard();
  };
  document.getElementById('nextStageBtn').onclick = () => {
    audio.playUiBlip(560);
    selectedStage = selectedStage >= STAGE_COUNT ? 1 : selectedStage + 1;
    renderStageCard();
  };
  if (stageDots) {
    stageDots.querySelectorAll('.s-dot').forEach(dot => {
      dot.onclick = () => {
        audio.playUiBlip(540);
        selectedStage = Number(dot.dataset.stageDot);
        renderStageCard();
      };
    });
  }
  document.getElementById('stageHomeBtn').onclick = () => { audio.playUiBlip(460); setScreen('home'); };
  document.getElementById('stageStartBtn').onclick = () => { audio.playUiBlip(740, 0.09); startOfflineBattle(); };

  // Pack Select controls
  document.querySelectorAll('[data-pick-pack]').forEach(btn => {
    btn.onclick = () => {
      audio.playUiBlip(640);
      playerPack = btn.dataset.pickPack;
      const enemyPack = playerPack === 'order' ? 'chaos' : 'order';
      renderer.setPacks([playerPack, enemyPack]);
      renderPackCards();
    };
  });
  document.getElementById('packHomeBtn').onclick = () => { audio.playUiBlip(460); setScreen('home'); };

  // Shared Gear (Setting) triggers
  document.querySelectorAll('[data-open-settings]').forEach(btn => {
    btn.onclick = () => { audio.playUiBlip(520); openSettings(true); };
  });
  document.getElementById('closeSettingBtn').onclick = () => { audio.playUiBlip(440); openSettings(false); };
  modalSetting.addEventListener('click', e => { if (e.target === modalSetting) openSettings(false); });

  bgmSlider.oninput = e => { audio.set({ bgmVolume: e.target.value, bgmMuted: false }); if (audioEngine) { audioEngine.unlock(); audioEngine.syncVolume(); } syncAudioUI(); };
  sfxSlider.oninput = e => { audio.set({ sfxVolume: e.target.value, sfxMuted: false }); if (audioEngine) { audioEngine.unlock(); audioEngine.syncVolume(); audioEngine.playSfx('click'); } else audio.playUiBlip(600, 0.04); syncAudioUI(); };
  bgmMuteBtn.onclick = () => { const a = audio.get(); audio.set({ bgmMuted: !a.bgmMuted }); if (audioEngine) { audioEngine.unlock(); audioEngine.syncVolume(); } syncAudioUI(); audio.playUiBlip(480); };
  sfxMuteBtn.onclick = () => { const a = audio.get(); audio.set({ sfxMuted: !a.sfxMuted }); if (audioEngine) { audioEngine.unlock(); audioEngine.syncVolume(); } syncAudioUI(); audio.playUiBlip(520); };

  // Battle Pause / Result modal buttons
  resumeBtn.onclick = () => { audio.playUiBlip(580); sim.togglePause(); };
  pauseRestartBtn.onclick = () => {
    audio.playUiBlip(520);
    if (inOnlineMatch && online) online.client.requestReturnRoom();
    else startOfflineBattle();
  };
  document.getElementById('pauseHomeBtn').onclick = () => { audio.playUiBlip(440); setScreen('home'); };

  // Menu keyboard shortcuts
  window.addEventListener('keydown', e => {
    if (settingOpen) {
      if (e.key === 'Escape') openSettings(false);
      return;
    }
    if (activeOnlineModal) {
      if (e.key === 'Escape') {
        if (activeOnlineModal === modalMatchmaking && online) online.client.leaveQueue();
        closeOnlineModals();
      }
      return;
    }
    const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName);
    if (typing) return;
    if (activeScreen === 'battle' && inOnlineMatch && e.key === 'Enter' && battleChatInput) {
      e.preventDefault();
      battleChatInput.focus();
      return;
    }
    if (activeScreen === 'stages') {
      if (e.key === 'ArrowLeft') { selectedStage = selectedStage <= 1 ? STAGE_COUNT : selectedStage - 1; renderStageCard(); }
      else if (e.key === 'ArrowRight') { selectedStage = selectedStage >= STAGE_COUNT ? 1 : selectedStage + 1; renderStageCard(); }
      else if (e.key === 'Enter') startOfflineBattle();
      else if (e.key === 'Escape') setScreen('home');
    } else if (activeScreen === 'packs' && e.key === 'Escape') {
      setScreen('home');
    } else if (activeScreen === 'online' && e.key === 'Escape') {
      setScreen('home');
    } else if (activeScreen === 'room' && e.key === 'Escape') {
      if (online) online.client.leaveRoom();
      currentRoom = null;
      setScreen('online');
    }
  });

  syncAudioUI();
  setScreen('home');

  return {
    get activeScreen() { return activeScreen; },
    setScreen,
    syncBattleOverlay,
    onOnlineMessage,
  };
}
