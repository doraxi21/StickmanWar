import test from 'node:test';
import assert from 'node:assert/strict';
import {createLevel,advanceLevel,assign,command,buySword,MINES} from '../dist/level1.js';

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
