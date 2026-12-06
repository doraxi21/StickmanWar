import { createGame, recruit, TYPES, BASE_HP } from './game.js';
export { TYPES };
export const MINES = [155,205,255,305,1045,995,945,895];
export const ORDERS = {defend:'Phòng thủ', retreat:'Rút lui', attack:'Tấn công'};
type Side = 0 | 1;
type Order = keyof typeof ORDERS;
const mirror = (side: Side,x:number) => side ? 1200-x : x;
const clamp = (x:number,min:number,max:number) => Math.max(min,Math.min(max,x));
export function createLevel(){
  const g=createGame();
  for(const side of [0,1] as const){
    recruit(g,side,'miner');
    g.gold[side]=500;
  }
  const units=g.units.map(u=>({...u,mine:-1,forced:false,hurt:0,working:false,post:null as number|null,guard:0}));
  for(const side of [0,1] as const){
    units.filter(u=>u.side===side && u.type==='miner').forEach((u,i)=>{
      u.mine=side*4+i; u.x=MINES[u.mine]; u.working=true;
    });
  }
  return {...g,units,orders:['defend','defend'] as [Order,Order],nextDecision:4};
}
type Level = ReturnType<typeof createLevel>;
type Unit = Level['units'][number];
const live=(g:Level)=>!g.paused && g.winner===null;
export function buySword(g:Level,side:Side){
  if(!recruit(g,side,'sword')) return false;
  Object.assign(g.units.at(-1)!,{mine:-1,forced:false,hurt:0,working:false,post:null,guard:0,x:mirror(side,245)});
  return true;
}
export function command(g:Level,side:Side,order:Order){
  if(!live(g)||!Object.hasOwn(ORDERS,order))return false;
  g.orders[side]=order;
  for(const u of g.units.filter(u=>u.side===side)){
    u.post=null; u.guard=0;
    if(order==='retreat'){u.mine=-1;u.forced=false;u.working=false;}
  }
  return true;
}
function invasion(g:Level,side:Side){
  return g.units.some(u=>u.hp>0 && u.side!==side && mirror(side,u.x)<=330);
}
export function assign(g:Level,ids:number[],action:Order|'mine',point:number):string{
  if(!live(g)||!Number.isFinite(point))return 'Trận đang dừng.';
  const group=g.units.filter(u=>u.side===0 && ids.includes(u.id));
  if(!group.length)return 'Hãy chọn đơn vị.';
  if(g.orders[0]==='retreat')return 'Toàn quân đang rút.';
  const swords=group.filter(u=>u.type==='sword');
  if(action!=='mine'){
    if(action!==g.orders[0])return 'Lệnh riêng xung đột với lệnh toàn quân.';
    if(!swords.length)return 'Chọn kiếm sĩ để chỉ điểm.';
    for(const u of swords){u.post=clamp(point,85,1100);u.guard=0;}
    return 'Đã giao vị trí cho nhóm.';
  }
  const workers=group.filter(u=>u.type==='miner');
  if(workers.length!==1 || !Number.isInteger(point)||point<0||point>=8)return 'Chọn một thợ và một mỏ.';
  const worker=workers[0];
  if(g.units.some(u=>u.id!==worker.id && u.mine===point))return 'Mỏ đã có thợ nhận.';
  if(point>=4){
    const guards=g.units.filter(u=>u.side===0 && u.type==='sword' && (u.guard===worker.id || (swords.includes(u)&&!u.guard)) && Math.abs(u.x-worker.x)<=180);
    if(guards.length<2)return 'Cần hai kiếm sĩ ở gần thợ và chưa hộ tống đoàn khác.';
    for(const u of guards){u.guard=worker.id;u.post=null;}
  }else for(const u of g.units)if(u.guard===worker.id)u.guard=0;
  worker.mine=point;worker.forced=invasion(g,0)||worker.hurt>0;worker.working=false;
  return 'Đã giao mỏ cho thợ.';
}
function move(u:Unit,target:number,speed:number,dt:number){
  u.x+=Math.sign(target-u.x)*Math.min(Math.abs(target-u.x),speed*dt);
}
export function advanceLevel(g:Level,dt:number){
  if(!live(g)||!Number.isFinite(dt)||dt<=0)return;
  dt=Math.min(dt,1);g.time+=dt;
  if(g.time>=g.nextDecision){
    g.nextDecision=g.time+2;
    const army=g.units.filter(u=>u.side===1 && u.type==='sword');
    const state=g.orders[1];
    if(state==='attack' && army.length<=1)command(g,1,'retreat');
    else if(state==='retreat' && army.every(u=>u.x>=1125))command(g,1,'defend');
    else if(state==='defend' && army.length>=4 && !invasion(g,1))command(g,1,'attack');
    if(army.length<4 || (state==='attack' && g.gold[1]>=300))buySword(g,1);
  }
  g.effects=g.effects.filter(e=>(e.life-=dt)>0);
  for(const u of g.units){
    if(u.hp<=0)continue;
    const side=u.side,other=side===0?1:0, order=g.orders[side];
    const safe=mirror(side,42+u.id%4*8);
    u.flash=Math.max(0,u.flash-dt);u.cooldown=Math.max(0,u.cooldown-dt);
    if(u.type==='miner'){
      const threat=invasion(g,side)||u.hurt>0;
      u.hurt=Math.max(0,u.hurt-dt);
      if(!threat)u.forced=false;
      u.working=false;
      if(order==='retreat'||(threat&&!u.forced)){
        u.mine=-1;move(u,safe,65,dt);continue;
      }
      if(u.mine<0)u.mine=MINES.findIndex((_,i)=>Math.floor(i/4)===side&&!g.units.some(v=>v.mine===i));
      if(u.mine>=0){
        move(u,MINES[u.mine],40,dt);
        u.working=u.x===MINES[u.mine];
        if(u.working)g.gold[side]+=8*dt;
      }
      continue;
    }
    if(order==='retreat'){move(u,safe,52,dt);continue;}
    const worker=g.units.find(v=>v.id===u.guard && v.mine>=0 && v.hp>0);
    if(!worker)u.guard=0;
    const goal=worker?worker.x+14:(u.post??mirror(side,order==='attack'?1100:285+u.id%4*9));
    const foes=g.units.filter(v=>v.hp>0 && v.side===other && mirror(other,v.x)>=85);
    const foe=foes.sort((a,b)=>Math.abs(a.x-u.x)-Math.abs(b.x-u.x))[0];
    const near=foe && Math.abs(foe.x-u.x)<=28;
    const baseX=mirror(side,1100);
    const siege=order==='attack' && !worker && Math.abs(baseX-goal)<=32 && Math.abs(u.x-baseX)<=28;
    if(near||siege){
      if(u.cooldown>0)continue;
      u.cooldown=.5;u.flash=.2;
      if(near){foe.hp-=19;foe.hurt=2;}
      else{
        const before=g.base[other];g.base[other]=Math.max(0,before-19);
        g.gold[side]+=(before-g.base[other])*.1;
        for(const fraction of [.75,.5,.25])if(before>BASE_HP*fraction && g.base[other]<=BASE_HP*fraction)g.gold[side]+=100;
        if(!g.base[other]){g.winner=side;break;}
      }
    }else{
      const chase=foe && Math.abs(foe.x-u.x)<90 && (order==='attack'||Math.abs(foe.x-goal)<90);
      move(u,clamp(chase?foe.x:goal,85,1115),42,dt);
    }
  }
  g.units=g.units.filter(u=>u.hp>0);
}
