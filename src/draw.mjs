import {MINES} from '../dist/level1.js';
import { TYPES } from './game.mjs';
const colors = ['#65bfc6', '#d4795c'];
function path(c, points, fill) {
  c.beginPath(); points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fillStyle = fill; c.fill();
}
function line(c, points, color, width = 3) {
  c.beginPath(); points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.strokeStyle = color; c.lineWidth = width; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke();
}
function circle(c, x, y, r, fill) { c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fillStyle = fill; c.fill(); }
function tree(c, x, y, size, color) {
  c.fillStyle = color; c.fillRect(x - size * .04, y - size * .3, size * .08, size * .3);
  for (let i = 0; i < 3; i++) path(c, [[x, y - size + i * size * .22], [x - size * (.2 + i * .07), y - size * .45 + i * size * .2], [x + size * (.2 + i * .07), y - size * .45 + i * size * .2]], color);
}
function castle(c, side) {
  c.save(); if (side) { c.translate(1200, 0); c.scale(-1, 1); }
  c.fillStyle = '#687574'; c.fillRect(38, 225, 85, 102);
  c.fillStyle = '#7d8983'; c.fillRect(24, 211, 32, 116); c.fillRect(105, 211, 32, 116);
  for (const x of [22, 35, 48, 103, 116, 129]) c.fillRect(x, 201, 10, 22);
  c.fillStyle = '#a1a896'; c.fillRect(23, 224, 34, 6); c.fillRect(104, 224, 34, 6);
  c.fillStyle = '#283d40'; c.beginPath(); c.roundRect(65, 273, 30, 54, [16, 16, 0, 0]); c.fill();
  line(c, [[79, 225], [79, 159]], '#384a4b', 3);
  path(c, [[80, 158], [120, 166], [112, 181], [80, 177]], colors[side]);
  path(c, [[63, 233], [97, 233], [97, 253], [80, 267], [63, 253]], colors[side]);
  line(c, [[73, 241], [87, 255]], '#e9e9d4', 2); line(c, [[87, 241], [73, 255]], '#e9e9d4', 2);
  for (let y = 242; y < 320; y += 18) { line(c, [[27, y], [51, y]], '#647571', 1); line(c, [[109, y], [133, y]], '#647571', 1); }
  c.restore();
}
function gold(c, x) {
  for (let i = 0; i < 5; i++) { const px = x + i * 12, py = 332 - (i % 2) * 8; path(c, [[px - 13, py], [px - 8, py - 16], [px + 3, py - 23], [px + 13, py - 12], [px + 10, py]], '#c49948'); path(c, [[px - 8, py - 16], [px + 3, py - 23], [px + 5, py - 7]], '#f5d87b'); }
}
function soldier(c, u, t, reduced) {
  const direction = u.side === 0 ? 1 : -1;
  const y = 333 + (u.id % 3) * 7;
  const swing = reduced ? 0 : Math.sin(t * 7 + u.id) * 5;
  c.save(); c.translate(u.x, y); c.scale(direction, 1);
  c.fillStyle = '#273c3b30'; c.beginPath(); c.ellipse(0, 2, 15, 4, 0, 0, 7); c.fill();
  const ink = '#243637';
  line(c, [[0, -33], [-2, -16], [-11 - swing, 0]], ink, 4);
  line(c, [[-2, -16], [9 + swing, 0]], ink, 4);
  circle(c, 1, -43, 8, ink);
  c.fillStyle = colors[u.side]; c.beginPath(); c.arc(1, -44, 9, Math.PI, Math.PI * 2); c.fill();
  line(c, [[-7, -44], [12, -44]], colors[u.side], 3);
  line(c, [[-2, -32], [8, -27], [16, -32]], ink, 4);
  if (u.type === 'miner') {
    line(c, [[8, -23], [24 + swing, -45]], '#796347', 3);
    line(c, [[15 + swing, -47], [27 + swing, -43], [31 + swing, -36]], '#d8dacc', 3);
    circle(c, 6, -47, 3, '#f1ce6b');
  } else if (u.type === 'archer') {
    c.beginPath(); c.arc(10, -29, 19, -1.2, 1.2); c.strokeStyle = '#ac8c5b'; c.lineWidth = 3; c.stroke();
    line(c, [[17, -47], [11, -29], [17, -11]], '#ddd4aa', 1);
    line(c, [[7, -29], [34, -29]], '#e4debe', 1.5);
  } else {
    const hit = u.flash > 0 ? 13 : 0;
    line(c, [[14, -29], [24 + hit, -51 + hit]], '#e3e3c9', 4);
    line(c, [[12, -35], [23, -29]], '#d1a653', 3);
    if (u.type === 'shield') {
      path(c, [[-12, -35], [5, -35], [5, -15], [-4, -8], [-13, -16]], colors[u.side]);
      line(c, [[-4, -31], [-4, -16]], '#d9e1cc', 2);
    }
  }
  c.restore();
  if (u.hp < TYPES[u.type].hp) { c.fillStyle = '#263737'; c.fillRect(u.x - 13, y - 61, 26, 3); c.fillStyle = colors[u.side]; c.fillRect(u.x - 13, y - 61, 26 * Math.max(0, u.hp / TYPES[u.type].hp), 3); }
}
export function draw(c, g, reduced = false, selection = new Set()) {
  c.clearRect(0, 0, 1200, 430);
  c.fillStyle = '#bfccbd'; c.fillRect(0, 0, 1200, 430);
  circle(c, 865, 79, 37, '#e8deae'); circle(c, 865, 79, 49, '#e8deae30');
  path(c, [[0, 227], [0, 160], [95, 117], [155, 150], [267, 57], [325, 111], [390, 90], [510, 167], [650, 101], [730, 142], [852, 105], [930, 149], [1040, 80], [1200, 173], [1200, 260]], '#94aaa2');
  path(c, [[189, 123], [267, 57], [325, 111], [276, 94], [259, 107], [244, 96]], '#dce0cb');
  path(c, [[0, 271], [0, 227], [130, 180], [260, 219], [407, 166], [566, 238], [721, 172], [898, 211], [1049, 169], [1200, 207], [1200, 300]], '#78998e');
  for (let i = 0; i < 31; i++) tree(c, i * 43 - 20, 285 + Math.sin(i) * 10, 40 + i % 4 * 13, '#64877c');
  path(c, [[0, 300], [170, 282], [357, 303], [520, 282], [733, 298], [910, 278], [1200, 300], [1200, 430], [0, 430]], '#879c73');
  path(c, [[0, 345], [210, 339], [402, 347], [600, 338], [820, 344], [1000, 338], [1200, 346], [1200, 430], [0, 430]], '#a39670');
  path(c, [[0, 363], [190, 369], [410, 360], [632, 371], [829, 364], [1200, 369], [1200, 430], [0, 430]], '#6c7059');
  path(c, [[0, 385], [120, 399], [310, 383], [470, 404], [740, 382], [1000, 400], [1200, 384], [1200, 430], [0, 430]], '#535e50');
  for (let i = 0; i < 55; i++) { const x = i * 23; line(c, [[x, 348], [x + 3, 342], [x + 6, 349]], '#607a55', 1.5); }
  castle(c, 0); castle(c, 1); for(const x of MINES){c.save();c.translate(x,332);c.scale(.55,.65);c.translate(0,-332);gold(c,-20);c.restore();}
  line(c, [[600, 298], [600, 248]], '#667568', 2);
  path(c, [[601, 249], [627, 256], [601, 266]], '#dbd8b6');
  c.font = '9px Segoe UI'; c.textAlign = 'center'; c.fillStyle = '#e6e6cd';
  c.fillText('CĂN CỨ CỦA BẠN', 80, 402); c.fillText('CĂN CỨ ĐỐI PHƯƠNG', 1120, 402);
  for (const u of [...g.units].sort((a, b) => a.id % 3 - b.id % 3)) soldier(c, u, g.time, reduced);
  for(const u of g.units)if(selection.has(u.id)){c.strokeStyle='#fff4a0';c.beginPath();c.ellipse(u.x,342+(u.id%3)*7,16,4,0,0,7);c.stroke();}
  for (const e of g.effects) line(c, [[e.from, 308], [e.to, 310]], e.ranged ? '#f2e5b8' : '#f6d889', e.ranged ? 1.5 : 3);
}
export function unitIcon(type) {
  const equipment = type === 'archer' ? '<path d="M48 12 Q70 31 48 50 M48 12 L42 31 L48 50 M36 31 H67" stroke="#d4b774" stroke-width="2"/>' : type === 'miner' ? '<path d="M44 40 L63 14 M52 12 Q64 11 70 25" stroke="#d4b774" stroke-width="3"/>' : '<path d="M45 38 L64 10 M49 25 L59 33" stroke="#e3dbb9" stroke-width="3"/>';
  return `<svg class="unit-art" viewBox="0 0 90 65" fill="none" aria-hidden="true"><ellipse cx="38" cy="60" rx="21" ry="3" fill="#102126"/><circle cx="35" cy="13" r="8" fill="currentColor"/><path d="M34 23 L32 42 L22 58 M32 42 L44 58 M34 26 L45 36 L52 29" stroke="currentColor" stroke-width="5" stroke-linecap="round"/>${equipment}${type === 'shield' ? '<path d="M19 28 H38 V44 L28 52 L19 44 Z" fill="#4f9096" stroke="#b2d1c9" stroke-width="2"/>' : ''}</svg>`;
}
