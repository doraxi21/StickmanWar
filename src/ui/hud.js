// HUD Binding Module for Stickfront Main Project

import { SPELL_KEYS } from '../config/spells.js';

export function bindHud({ sim, renderer }) {
  function updateHud(h) {
    document.getElementById('gold').textContent = h.gold;
    document.getElementById('pop').textContent = `${h.pop}/${h.maxPop}`;
    document.getElementById('enemyPop').textContent = `${h.enemyPop}/${h.maxPop}`;
    document.getElementById('minerCap').textContent = `${h.miners}/${h.maxMiners}`;
    const enemyMinersEl = document.getElementById('enemyMiners');
    if (enemyMinersEl) enemyMinersEl.textContent = `${h.enemyMiners}/${h.maxMiners}`;
    const m = String(Math.floor(h.time / 60)).padStart(2, '0');
    const s = String(Math.floor(h.time % 60)).padStart(2, '0');
    document.getElementById('clock').textContent = `${m}:${s}`;
    document.getElementById('pauseBtn').textContent = h.paused ? '▶' : 'Ⅱ';
    document.getElementById('stageTag').textContent = h.mode === 'online' ? 'ONLINE 1v1 · ĐỐI XỨNG' : h.stageTitle;
    document.getElementById('pPow').textContent = h.playerPower;
    document.getElementById('bPow').textContent = h.botPower;
    document.getElementById('botPhase').textContent = h.mode === 'online' ? 'PVP' : `P${h.botPhase}`;
    const rightTag = document.getElementById('rightSideTag');
    if (rightTag && h.mode !== 'online') rightTag.textContent = 'PHE 2 · BOT';
    document.getElementById('crateTag').textContent = h.crateActive ? '📦 THÍNH ĐANG RƠI!' : `THÍNH: ${h.crateTimer}s`;

    document.querySelectorAll('[data-ord]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.ord === h.order)));
    const mb = document.getElementById('microBtn');
    mb.classList.toggle('micro-on', h.microMode);
    const bar = document.getElementById('microBar');
    bar.classList.toggle('show', h.microMode || h.selectedCount > 0);
    document.getElementById('selLbl').textContent = `CHỌN: ${h.selectedCount}`;
    document.querySelectorAll('[data-micro]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.micro === h.microOrderMode)));

    for (const k of SPELL_KEYS) {
      const cntEl = document.getElementById(`sp-${k}`);
      if (cntEl) cntEl.textContent = h.spells[k];
      const cdVal = h.spellCds ? (h.spellCds[k] || 0) : 0;
      const cdEl = document.getElementById(`cd-${k}`);
      if (cdEl) cdEl.textContent = cdVal > 0 ? `${cdVal.toFixed(1)}s` : '';
      const slot = document.querySelector(`[data-spell="${k}"]`);
      if (slot) {
        slot.classList.toggle('armed', h.armedSpell === k && cdVal <= 0);
        slot.classList.toggle('on-cd', cdVal > 0);
      }
    }
  }

  document.querySelectorAll('[data-buy]').forEach(b => { b.onclick = () => sim.spawn(b.dataset.buy, 0); });
  document.querySelectorAll('[data-ord]').forEach(b => { b.onclick = () => sim.setOrder(b.dataset.ord); });
  document.getElementById('microBtn').onclick = () => { sim.toggleMicroMode(); renderer.updateCursor(); };
  document.getElementById('clearSelBtn').onclick = () => { sim.clearSelection(); renderer.updateCursor(); };
  document.querySelectorAll('[data-micro]').forEach(b => { b.onclick = () => { sim.armMicroOrder(b.dataset.micro); renderer.updateCursor(); }; });
  document.querySelectorAll('[data-buy-spell]').forEach(b => {
    b.onclick = e => { e.stopPropagation(); sim.buySpell(b.dataset.buySpell, 0); };
  });
  document.querySelectorAll('[data-spell]').forEach(el => {
    el.onclick = () => { sim.armSpell(el.dataset.spell); renderer.updateCursor(); };
  });
  document.getElementById('pauseBtn').onclick = () => sim.togglePause();
  const resetBtn = document.getElementById('resetBtn');
  if (resetBtn) resetBtn.onclick = () => {
    if (sim.state.mode === 'online' && typeof sim.requestQuickRestart === 'function') {
      sim.requestQuickRestart();
    } else {
      sim.reset();
      renderer.resetCamera();
    }
  };
  const stageSel = document.getElementById('stageSel');
  if (stageSel) stageSel.onchange = e => { sim.reset(Number(e.target.value)); renderer.resetCamera(); };
  const modeSel = document.getElementById('modeSel');
  if (modeSel) modeSel.onchange = e => { sim.reset(sim.state.stage, e.target.value); renderer.resetCamera(); };

  return { updateHud };
}
