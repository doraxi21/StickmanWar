// Front-End Screen Controller: Home, Offline Stage Select (Hình 2), Pack Select, Setting Modal, Pause/Result Modal

import { STAGES } from '../config/stages.js';
import { SPECS, UNIT_CLIPS } from '../config/units.js';
import { PACKS } from '../config/packs.js';
import { getMapConfig } from '../config/maps.js';

const STAGE_COUNT = 5;

function loadSprite(src, onLoad) {
  const im = new Image();
  im.onload = () => onLoad(im);
  im.src = src;
}

export function bindScreens({ sim, renderer, audio, audioEngine = null, menuBackdrop = null, online = null }) {
  let activeScreen = 'home'; // 'home' | 'stages' | 'packs' | 'online' | 'battle'
  let selectedStage = sim.state.stage || 3;
  let playerPack = 'order';
  let settingOpen = false;
  let resultShown = false;
  let inOnlineMatch = false;

  const battleHud = document.getElementById('battleHud');
  const screenHome = document.getElementById('screenHome');
  const screenStages = document.getElementById('screenStages');
  const screenPacks = document.getElementById('screenPacks');
  const screenOnline = document.getElementById('screenOnline');
  const modalSetting = document.getElementById('modalSetting');
  const modalPause = document.getElementById('modalPause');

  const onlineMapSel = document.getElementById('onlineMapSel');
  const onlineCodeInput = document.getElementById('onlineCodeInput');
  const onlineStatus = document.getElementById('onlineStatus');
  const onlineCodeBox = document.getElementById('onlineCodeBox');
  const onlineCodeDisplay = document.getElementById('onlineCodeDisplay');

  const stageTitleBadge = document.getElementById('stageSelectBadge');
  const stagePreviewBg = document.getElementById('stagePreviewBg');
  const stageFocusLabel = document.getElementById('stageFocusLabel');
  const stageHpLabel = document.getElementById('stageHpLabel');
  const stageIndexLabel = document.getElementById('stageIndexLabel');
  const stageDots = document.getElementById('stageDots');
  const stageUnitCanvas = document.getElementById('stageUnitPreview');

  const bgmSlider = document.getElementById('bgmSlider');
  const sfxSlider = document.getElementById('sfxSlider');
  const bgmVal = document.getElementById('bgmVal');
  const sfxVal = document.getElementById('sfxVal');
  const bgmMuteBtn = document.getElementById('bgmMuteBtn');
  const sfxMuteBtn = document.getElementById('sfxMuteBtn');

  const pauseTitle = document.getElementById('pauseTitle');
  const resumeBtn = document.getElementById('resumeBtn');

  function setScreen(next) {
    activeScreen = next;
    const inBattle = next === 'battle';
    battleHud.classList.toggle('hidden', !inBattle);
    screenHome.classList.toggle('hidden', next !== 'home');
    screenStages.classList.toggle('hidden', next !== 'stages');
    screenPacks.classList.toggle('hidden', next !== 'packs');
    if (screenOnline) screenOnline.classList.toggle('hidden', next !== 'online');
    modalPause.classList.add('hidden');
    resultShown = false;

    renderer.setBackdropMode(!inBattle);
    if (menuBackdrop) menuBackdrop.setScreen(next === 'online' ? 'stages' : next);
    if (!inBattle) {
      if (inOnlineMatch && online) {
        online.client.leave();
        online.useOnline(false);
        inOnlineMatch = false;
      }
      sim.state.paused = true;
      if (audioEngine) audioEngine.setMode('menu');
    } else if (audioEngine) {
      audioEngine.setMode('battle');
    }
    if (next === 'home') renderer.setMap('03_frost');
    if (next === 'stages') renderStageCard();
    if (next === 'packs') renderPackCards();
    if (next === 'online' && onlineCodeBox) {
      onlineCodeBox.classList.add('hidden');
      if (onlineStatus) onlineStatus.textContent = `Pack hiện tại: ${PACKS[playerPack].name.toUpperCase()} — Tạo phòng hoặc nhập mã phòng để vào.`;
    }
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

  function startOfflineBattle() {
    if (online) { online.client.leave(); online.useOnline(false); }
    inOnlineMatch = false;
    const enemyPack = playerPack === 'order' ? 'chaos' : 'order';
    const stg = STAGES[selectedStage] || STAGES[3];
    renderer.setPacks([playerPack, enemyPack]);
    renderer.setMap(stg.mapId);
    const leftTag = document.getElementById('leftSideTag');
    if (leftTag) leftTag.textContent = `PHE 1 · ${PACKS[playerPack].name.toUpperCase()}`;
    sim.reset(selectedStage, 'offline', stg.mapId);
    renderer.resetCamera();
    setScreen('battle');
    sim.state.paused = false;
    sim.notifyHud();
  }

  function onOnlineMessage(m) {
    if (!m) return;
    if (m.t === 'created') {
      if (onlineCodeDisplay) onlineCodeDisplay.textContent = m.code;
      if (onlineCodeBox) onlineCodeBox.classList.remove('hidden');
      if (onlineStatus) onlineStatus.textContent = `Đã tạo phòng ${m.code}. Chia sẻ mã này cho máy kia.`;
    } else if (m.t === 'error') {
      if (onlineStatus) onlineStatus.textContent = `Lỗi: ${m.msg}`;
    } else if (m.t === 'start') {
      inOnlineMatch = true;
      if (online) online.useOnline(true);
      const myPack = m.packs[m.side];
      const foePack = m.packs[1 - m.side];
      renderer.setPacks([myPack, foePack]);
      renderer.setMap(m.mapId);
      const leftTag = document.getElementById('leftSideTag');
      const rightTag = document.getElementById('rightSideTag');
      if (leftTag) leftTag.textContent = `BẠN · ${PACKS[myPack].name.toUpperCase()}`;
      if (rightTag) rightTag.textContent = `ĐỐI THỦ · ${PACKS[foePack].name.toUpperCase()}`;
      renderer.resetCamera();
      setScreen('battle');
      sim.notifyHud();
    } else if (m.t === 'restarted') {
      resultShown = false;
      modalPause.classList.add('hidden');
      renderer.resetCamera();
    } else if (m.t === 'opponentLeft' || m.t === 'disconnected') {
      if (activeScreen === 'battle' && inOnlineMatch) {
        sim.setToast(m.t === 'opponentLeft' ? 'Đối thủ đã rời phòng!' : 'Mất kết nối server!', '#e99981', 5.0);
        setScreen('online');
        if (onlineStatus) onlineStatus.textContent = m.t === 'opponentLeft' ? 'Đối thủ đã rời phòng.' : 'Mất kết nối server.';
      } else if (activeScreen === 'online' && onlineStatus) {
        onlineStatus.textContent = 'Mất kết nối server.';
        if (onlineCodeBox) onlineCodeBox.classList.add('hidden');
      }
    }
  }

  function syncBattleOverlay(h) {
    if (activeScreen !== 'battle') return;
    if (h.winner !== null && !resultShown) {
      resultShown = true;
      pauseTitle.textContent = h.winner === 0 ? 'CHIẾN THẮNG!' : 'THẤT BẠI!';
      pauseTitle.classList.toggle('win', h.winner === 0);
      pauseTitle.classList.toggle('lose', h.winner !== 0);
      resumeBtn.classList.add('hidden');
      modalPause.classList.remove('hidden');
      return;
    }
    if (h.winner === null) {
      pauseTitle.classList.remove('win', 'lose');
      pauseTitle.textContent = 'TẠM DỪNG';
      resumeBtn.classList.remove('hidden');
      modalPause.classList.toggle('hidden', !h.paused);
    }
  }

  // Home buttons
  document.getElementById('btnOffline').onclick = () => { audio.playUiBlip(620); setScreen('stages'); };
  document.getElementById('btnOnline').onclick = () => { audio.playUiBlip(600); setScreen('online'); };
  document.getElementById('btnPacks').onclick = () => { audio.playUiBlip(580); setScreen('packs'); };

  // Online / LAN lobby controls
  const onlineCreateBtn = document.getElementById('onlineCreateBtn');
  const onlineJoinBtn = document.getElementById('onlineJoinBtn');
  const onlineHomeBtn = document.getElementById('onlineHomeBtn');
  if (onlineCreateBtn && online) {
    onlineCreateBtn.onclick = () => {
      audio.playUiBlip(640);
      const mapId = onlineMapSel ? onlineMapSel.value : '03_frost';
      if (onlineStatus) onlineStatus.textContent = 'Đang kết nối server...';
      online.client.createRoom(playerPack, mapId).catch(err => {
        if (onlineStatus) onlineStatus.textContent = `Lỗi: ${err.message}`;
      });
    };
  }
  if (onlineJoinBtn && online) {
    onlineJoinBtn.onclick = () => {
      audio.playUiBlip(640);
      const code = (onlineCodeInput ? onlineCodeInput.value : '').trim().toUpperCase();
      if (!code) { if (onlineStatus) onlineStatus.textContent = 'Hãy nhập mã phòng 4 ký tự.'; return; }
      if (onlineStatus) onlineStatus.textContent = `Đang vào phòng ${code}...`;
      online.client.joinRoom(code, playerPack).catch(err => {
        if (onlineStatus) onlineStatus.textContent = `Lỗi: ${err.message}`;
      });
    };
  }
  if (onlineHomeBtn) {
    onlineHomeBtn.onclick = () => {
      audio.playUiBlip(460);
      if (online) online.client.leave();
      setScreen('home');
    };
  }

  // Stage Select controls (Hình 2)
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
  document.getElementById('pauseRestartBtn').onclick = () => {
    audio.playUiBlip(520);
    if (inOnlineMatch && online) online.client.restart();
    else startOfflineBattle();
  };
  document.getElementById('pauseHomeBtn').onclick = () => { audio.playUiBlip(440); setScreen('home'); };

  // Menu keyboard shortcuts
  window.addEventListener('keydown', e => {
    if (settingOpen) {
      if (e.key === 'Escape') openSettings(false);
      return;
    }
    if (activeScreen === 'stages') {
      if (e.key === 'ArrowLeft') { selectedStage = selectedStage <= 1 ? STAGE_COUNT : selectedStage - 1; renderStageCard(); }
      else if (e.key === 'ArrowRight') { selectedStage = selectedStage >= STAGE_COUNT ? 1 : selectedStage + 1; renderStageCard(); }
      else if (e.key === 'Enter') startOfflineBattle();
      else if (e.key === 'Escape') setScreen('home');
    } else if ((activeScreen === 'packs' || activeScreen === 'online') && e.key === 'Escape') {
      if (activeScreen === 'online' && online) online.client.leave();
      setScreen('home');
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
