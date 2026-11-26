import test from 'node:test';
import assert from 'node:assert/strict';
import {createLevel,advanceLevel,assign,command,buySword,MINES,TYPES,ORDERS} from '../dist/level1.js';

test('level 1 starts with three miners, one sword, and 500 gold per side',()=>{
  const g=createLevel();
  assert.equal(TYPES.sword.key,'2');
  assert.deepEqual(Object.keys(ORDERS),['defend','retreat','attack']);
  for(const side of [0,1]){
    assert.equal(g.gold[side],500);
    assert.equal(g.units.filter(u=>u.side===side && u.type==='miner').length,3);
    assert.equal(g.units.filter(u=>u.side===side && u.type==='sword').length,1);
  }
});

test('invasion overrides guards; forced mining yields to global retreat',()=>{
  const g=createLevel(), worker=g.units[0];
  const invader=g.units.find(u=>u.side===1 && u.type==='sword');
  invader.x=310;
  advanceLevel(g,.1);
  assert.equal(worker.mine,-1);
  assert.equal(assign(g,[worker.id],'mine',0),'Đã giao mỏ cho thợ.');
  advanceLevel(g,.1);
  assert.equal(worker.mine,0);
  command(g,0,'retreat');
  assign(g,[worker.id],'mine',0);
  assert.equal(worker.mine,-1);
  assert.equal(worker.forced,false);
});
test('enemy mine requires two available nearby escorts and has one reservation',()=>{
  const g=createLevel(),worker=g.units[0],sword=g.units.find(u=>u.side===0 && u.type==='sword');
  assign(g,[worker.id,sword.id],'mine',7);
  assert.equal(worker.mine,0);
  buySword(g,0);
  assign(g,[worker.id,sword.id,g.units.at(-1).id],'mine',7);
  assert.equal(worker.mine,7);
  assign(g,[g.units[1].id,sword.id,g.units.at(-1).id],'mine',7);
  assert.equal(g.units[1].mine,1);
  assert.equal(MINES.length,8);
});
test('current army order rejects conflicting point orders',()=>{
  const g=createLevel(),u=g.units.find(u=>u.type==='sword');
  assign(g,[u.id],'attack',650);
  assert.equal(u.post,null);
  command(g,0,'attack');assign(g,[u.id],'attack',650);
  assert.equal(u.post,650);
  command(g,0,'defend');
  assert.equal(u.post,null);
});
test('AI holds until grouped and withdraws after losses',()=>{
  const g=createLevel();
  for(let i=0;i<12;i++)advanceLevel(g,1);
  assert.equal(g.orders[1],'attack');
  g.units=g.units.filter(u=>u.side===0||u.type==='miner');
  advanceLevel(g,1);advanceLevel(g,1);
  assert.equal(g.orders[1],'retreat');
});
test('statue damage pays actual damage and crossed threshold once',()=>{
  const g=createLevel();g.units=g.units.filter(u=>u.side===0&&u.type==='sword');
  command(g,0,'attack');g.units[0].x=1100;g.base[1]=1201;
  advanceLevel(g,.1);assert.equal(g.gold[0],601.9);
  advanceLevel(g,.1);assert.equal(g.gold[0],601.9);
});
test('AI recruits swords and wins when player statue reaches zero',()=>{
  const g=createLevel();
  for(let i=0;i<12;i++)advanceLevel(g,1);
  assert.ok(g.units.filter(u=>u.side===1 && u.type==='sword').length>=4);
  g.units=g.units.filter(u=>u.side===1 && u.type==='sword');
  g.units[0].x=100;g.units[0].cooldown=0;g.base[0]=1;
  advanceLevel(g,.1);
  assert.equal(g.winner,1);
  assert.equal(g.base[0],0);
});
