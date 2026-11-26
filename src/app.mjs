import { createLevel as createGame, buySword, command as issueOrder, advanceLevel as step, assign, MINES, TYPES, ORDERS } from '../dist/level1.js';
import { draw, unitIcon } from './draw.mjs';
const selection = new Set();
let pending = null;
let game = createGame();
const $ = id => document.getElementById(id);
const ctx = $('battle').getContext('2d');
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const format = n => Math.floor(n).toLocaleString('vi-VN');
const cards = $('unit-cards');
for (const [type, spec] of Object.entries({sword:TYPES.sword})) {
  const button = document.createElement('button');
  button.className = 'unit-card'; button.dataset.type = type;
  button.setAttribute('aria-label', `Tuyển ${spec.name}, ${spec.cost} vàng`);
  button.innerHTML = `<kbd>${spec.key}</kbd>${unitIcon(type)}<strong>${spec.name}</strong><small>${spec.description}</small><span class="price">◆ ${spec.cost}</span>`;
  button.addEventListener('click', () => buy(type)); cards.append(button);
}
function notice(text) { $('notice').textContent = text; }
function buy(type) {
  if (type === 'sword' && buySword(game, 0)) notice(`${TYPES[type].name} đã gia nhập đội quân. −${TYPES[type].cost} vàng.`);
  else notice('Không thể tuyển: kiểm tra vàng, giới hạn 24 quân hoặc trạng thái tạm dừng.');
  render();
}
function command(order) { cancelPoint(); if (issueOrder(game, 0, order)) notice(`Đã ra lệnh: ${ORDERS[order]}.`); render(); }
for (const button of document.querySelectorAll('[data-order]')) button.addEventListener('click', () => command(button.dataset.order));
function restart() { game = createGame(); selection.clear(); cancelPoint(); notice('Trận mới đã sẵn sàng. Tuyển quân và chọn Tấn công.'); render(); }
function togglePause() { if (game.winner !== null) return; game.paused = !game.paused; render(); }
$('pause').addEventListener('click', togglePause);
$('reset').addEventListener('click', restart);
$('resume').addEventListener('click', () => game.winner !== null ? restart() : togglePause());
let pausedBeforeHelp = false;
$('help').addEventListener('click', () => { pausedBeforeHelp = game.paused; game.paused = true; $('guide').showModal(); render(); });
$('guide').addEventListener('close', () => { game.paused = pausedBeforeHelp; render(); });
document.addEventListener('visibilitychange', () => { if (document.hidden && game.winner === null) { game.paused = true; render(); } });
document.addEventListener('keydown', event => {
  if (event.repeat || event.ctrlKey || event.metaKey || event.altKey || $('guide').open || event.target.isContentEditable || /INPUT|TEXTAREA|SELECT/.test(event.target.tagName)) return;
  const key = event.key.toLowerCase();
  if(key==='escape') cancelPoint();
  const type = ['sword'].find(type => TYPES[type].key === key);
  if (type) { event.preventDefault(); buy(type); }
  if (['q', 'w', 'e'].includes(key)) { event.preventDefault(); command({ q: 'defend', w: 'retreat', e: 'attack' }[key]); }
  if (key === ' ' && event.target.tagName !== 'BUTTON') { event.preventDefault(); togglePause(); }
});
let multi = false;
function selectUnit(id, additive){
  cancelPoint();
  if(!additive)selection.clear();
  if(additive && selection.has(id))selection.delete(id);
  else selection.add(id);
  render();
}
$('multi').onclick=()=>{
  multi=!multi;
  $('multi').setAttribute('aria-pressed',String(multi));
};
let previousRoster = '';
function render() {
  const own = game.units.filter(u => u.side === 0);
  const rosterKey=own.map(u=>u.id).join(',');
  if(previousRoster!==rosterKey){
    previousRoster=rosterKey;
    $('roster').replaceChildren();
    for(const id of selection)if(!own.some(u=>u.id===id))selection.delete(id);
    for(const unit of own){
      const button=document.createElement('button');
      button.textContent=TYPES[unit.type].name+' '+unit.id;
      button.dataset.unit=unit.id;
      button.onclick=e=>selectUnit(unit.id,multi||e.shiftKey);
      $('roster').append(button);
    }
  }
  for(const b of $('roster').children)b.setAttribute('aria-pressed',String(selection.has(Number(b.dataset.unit))));
  const selected=own.filter(u=>selection.has(u.id));
  const workers=selected.filter(u=>u.type==='miner');
  const names=selected.map(u=>TYPES[u.type].name+' '+u.id).join(', ');
  const hint=game.orders[0]==='retreat'?'Toàn quân đang rút.':workers.length?'Bấm mỏ ở chân bãi vàng.':'Bấm đất để chỉ điểm theo lệnh toàn quân.';
  const summary=names?'Đang chọn: '+names+' · '+hint:'Bấm vào quân hoặc nút tên để chọn.';
  if($('selection-info').textContent!==summary)$('selection-info').textContent=summary;
  for(const b of document.querySelectorAll('[data-point]')){
    const action=b.dataset.point;
    b.disabled=game.paused || game.winner!==null || game.orders[0]==='retreat' ||
      (action==='mine'?workers.length!==1:action!==game.orders[0] || selected.length===workers.length);
  }
  $('gold').textContent = format(game.gold[0]);
  $('income').textContent = `+${own.filter(u => u.working).length * 8} vàng / giây`;
  $('population').textContent = `${own.length} / 24`;
  $('population-bar').style.width = `${own.length / 24 * 100}%`;
  $('clock').textContent = `${String(Math.floor(game.time / 60)).padStart(2, '0')}:${String(Math.floor(game.time % 60)).padStart(2, '0')}`;
  for (const [i, color] of ['blue', 'red'].entries()) { $(`${color}-hp`).textContent = `${format(game.base[i])} / 1.600`; $(`${color}-health`).value = game.base[i]; }
  for (const b of cards.children) b.disabled = game.paused || game.winner !== null || own.length >= 24 || game.gold[0] < TYPES[b.dataset.type].cost;
  for (const b of document.querySelectorAll('[data-order]')) { b.setAttribute('aria-pressed', String(b.dataset.order === game.orders[0])); b.disabled = game.paused || game.winner !== null; }
  $('pause').disabled = game.winner !== null;
  $('pause').innerHTML = game.paused ? '▶ <span>Tiếp tục</span>' : 'Ⅱ <span>Tạm dừng</span>';
  $('pause').setAttribute('aria-label', game.paused ? 'Tiếp tục trận' : 'Tạm dừng trận');
  $('battle-state').textContent = game.winner !== null ? 'Trận đấu kết thúc' : game.paused ? 'Đã tạm dừng' : `Đang mô phỏng · ${ORDERS[game.orders[0]]}`;
  $('overlay').hidden = !game.paused && game.winner === null;
  $('result-label').textContent = game.winner === null ? 'TẠM DỪNG' : 'KẾT QUẢ TRẬN ĐẤU';
  $('result-title').textContent = game.winner === null ? 'Chiến trường đang chờ' : game.winner === 0 ? 'Chiến thắng thuộc về bạn!' : game.winner === 'draw' ? 'Hai đội hòa nhau' : 'Căn cứ đã thất thủ';
  $('result-copy').textContent = game.winner === null ? 'Tiếp tục khi bạn sẵn sàng.' : 'Thử đội hình khác trong trận tiếp theo.';
  $('resume').textContent = game.winner === null ? 'Tiếp tục trận' : 'Chơi trận mới';
  draw(ctx, game, reduced, selection);
}
function cancelPoint(){
  pending=null;
  $('battle').style.cursor='pointer';
}
for(const b of document.querySelectorAll('[data-point]')) b.onclick=()=>{
  if(!selection.size){notice('Chọn đơn vị trên bản đồ trước.');return;}
  pending=b.dataset.point;
  $('battle').style.cursor=pending==='mine'?'cell':pending==='attack'?'crosshair':'copy';
  notice(pending==='mine'?'Bấm vào mỏ muốn đào.':'Bấm vị trí trên chiến trường.');
};
$('battle').oncontextmenu=e=>{e.preventDefault();cancelPoint();};
$('battle').onclick=e=>{
  if(game.paused||game.winner!==null)return;
  const rect=e.currentTarget.getBoundingClientRect();
  const x=(e.clientX-rect.left)*1200/rect.width, y=(e.clientY-rect.top)*430/rect.height;
  if(pending){
    const target=pending==='mine'?MINES.findIndex(m=>Math.abs(m-x)<25 && Math.abs(y-330)<46):x;
    notice(assign(game,[...selection],pending,target));
    cancelPoint();
  }else{
    const additive=multi||e.shiftKey;
    const mine=MINES.findIndex(m=>Math.abs(m-x)<25 && Math.abs(y-330)<20);
    const hasWorker=game.units.some(u=>selection.has(u.id)&&u.type==='miner');
    const unit=game.units.filter(u=>u.side===0 && Math.abs(x-u.x)<=18 && Math.abs(y-(310+u.id%3*7))<=27)
      .sort((a,b)=>Math.hypot(x-a.x,y-310-a.id%3*7)-Math.hypot(x-b.x,y-310-b.id%3*7))[0];
    if(unit && (additive || !hasWorker || mine<0 || y<325)){
      selectUnit(unit.id,additive);
    }else if(hasWorker && mine>=0){
      notice(assign(game,[...selection],'mine',mine));
    }else if(selection.size && !hasWorker){
      notice(assign(game,[...selection],game.orders[0],x));
    }else{
      notice('Chọn đơn vị bằng nút tên hoặc bấm lên người que.');
    }
  }
  render();
};
let previous = performance.now(), accumulator = 0, lastUi = 0;
function frame(now) {
  accumulator += Math.min((now - previous) / 1000, 0.1); previous = now;
  while (accumulator >= 1 / 30) { step(game, 1 / 30); accumulator -= 1 / 30; }
  if (now - lastUi > 100) { render(); lastUi = now; } else draw(ctx, game, reduced, selection);
  requestAnimationFrame(frame);
}
render(); requestAnimationFrame(frame);
