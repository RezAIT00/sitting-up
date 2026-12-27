import { amp, clamp } from './acoustics.js';

// Shoe positions are in world space. The runners and wet boot marks are in plan metres.
export function floorAt(room,at,surface,her=false) {
  const x=at.x,y=-at.z;
  if (surface==='stairs'||surface==='stair') return surface;
  if (room==='hall') {
    if (!her && Math.hypot((x-5.10)/.32,(y-.84)/.34)<1) return 'puddle';
    if (Math.abs(x-5.509)<.404 && Math.abs(y-3.664)<1.96) return 'carpet';
  }
  if (room==='landing' && Math.abs(x-5.353)<.397 && Math.abs(y-4.058)<1.99) return 'carpet';
  if (room==='living') return Math.abs(x-2.333)<1.286 && Math.abs(y-2.646)<.933 ? 'carpet':'wood';
  return surface;
}

// Keep the source on her foot, and measure range from the player's feet.
// Measuring from the camera would keep an ankle more than one metre away even at contact.
export const pursuing=nana=>nana?.mode==='hunt' || nana?.mode==='reach';
export function proximity(id,at,player,nana) {
  const sole=id.startsWith('her_step_') || id==='her_toe' || id==='wet_foot';
  if (!player?.pos || (!sole && !['her_drag','her_hem','her_breath_close','her_breath_far'].includes(id))) return 1;
  if(!pursuing(nana))return 1;
  const source=nana.pos||at;
  const d=source.distanceTo(player.pos);

  const blend=clamp((5-d)/2);
  const hem=id==='her_drag' || id==='her_hem';
  const pressure=hem ? 4.5*clamp((3.4-d)*1.8) : 0;
  const gain=amp(5.5*blend*blend*(3-2*blend)+pressure);
  return sole ? gain*clamp((d-1)/.19) : gain;
}

// Door events carry intent. The moving handle supplies speed, position and pauses.
// Automatic doors get the same treatment using GAME's opening curve.
export function hinges(ctx,play) {
  const live=new Map(),slammed=new Set();
  function finish(id) {
    const m=live.get(id);
    if(!m) return;
    m.creak?.stop(.06);live.delete(id);
  }
  function move({id,pos,open,speed},dragged=true) {
    const now=ctx.time.now;
    let m=live.get(id);
    if (!m) {
      m={at:pos.clone(),dragged,next:0,last:now,squeak:-5,creak:null,fast:false,open};
      live.set(id,m);
    }
    m.dragged=dragged;m.last=now;m.at.copy(pos);
    const v=Math.abs(speed);
    if (v<.026) {
      m.creak?.stop(.042);m.creak=null;m.fast=false;m.next=now;return;
    }
    if(v>=.8) {
      m.creak?.stop(.05);m.creak=null;
      if(!m.fast && now-m.squeak>.49) {
        const gain=clamp(.57+v*.39,.86,1.4);
        play('door_squeak',{at:m.at,rate:.93+ctx.rand()*.19,gain});
        play('door_draught',{at:m.at,gain,delay:.078});
        m.squeak=now;
      }
      m.fast=true;m.next=now+.26;
    } else if(now>=m.next) {
      m.fast=false;
      const rate=.61+v*.55+ctx.rand()*.09;
      m.creak=play('door_creak',{at:m.at,gain:.29+.84*v,rate});
      m.pause=now+.23+ctx.rand()*.67;
      m.next=m.pause+.05+ctx.rand()*.22;
    }
    m.open=open;
  }
  ctx.events.on('door:drag',e=>move(e));
  ctx.events.on('door',({id,kind,open,speed})=>{
    const d=ctx.world.doors.get(id);
    if(!d || kind==='unlock') return;
    finish(id);
    if(kind==='latch' && slammed.delete(id))return;
    if(kind==='slam')slammed.add(id);
    if(kind==='open')slammed.delete(id);
    if(kind==='open' || kind==='close') {
      if(kind==='open' && d.open<.06) play('door_latch',{at:d.pos,rate:.94});
      move({id,pos:d.pos,open:d.open,speed:speed??d.speed??1.25},false);
      return;
    }
    const cue={locked:'rattle',latch:'close',slam:'slam',bump:'bump'}[kind];
    if(cue) play('door_'+cue,{at:d.pos,rate:kind==='slam'?1:.95+.1*ctx.rand(),delay:kind==='slam' ? .06:0});
    if(kind==='slam' || kind==='bump')play('door_draught',{at:d.pos,gain:1.3});
  });
  return {
    reset(){live.clear();slammed.clear();},
    update(dt){
      const now=ctx.time.now;
      for (const [id,m] of live) {
        const d=ctx.world.doors.get(id);
        if(m.creak && now>=m.pause){m.creak.stop(.052);m.creak=null;}
        if(m.dragged){if(now-m.last>.25)finish(id);continue;}
        if(!d?.moving){finish(id);continue;}
        if(!dt || m.last===now)continue;
        const speed=(d.open-m.open)*(d.max||1)*(d.len||1)/dt;
        move({id,open:d.open,pos:d.pos,speed},false);
      }
    }
  };
}

export const handled=new Set(['door:drag','breath','brush','phone:hand','sofa']);
export function bodyFoley(ctx,{play,busy}) {
  const {events,P,player}=ctx;
  const sofa=P(2.25,1.25,.59);
  let nextHer=0,nextMine=0,nextBeat=0,inside=false,rattleAt=0,lastBrush=-9,close,breathing,held=false;
  events.on('sofa',({seated})=>{
    play(seated?'sofa_sit':'sofa_rise',{at:sofa,delay:seated ? .48:.072});
    play('lap_blanket',{delay:seated ? .97:.016,gain:seated ? .9:.67});
    lastBrush=ctx.time.now;
  });
  events.on('phone:hand',({out})=>play(out?'phone_out':'phone_in'));
  events.on('brush',({pos,side,strength})=>{
    const at=pos.clone(),f=player.forward;
    at.x-=side*.27*f.z;at.z+=side*.27*f.x;
    play('shoulder',{at,gain:.43+.88*strength});
  });
  events.on('breath',({phase,k})=>{
    if(!(k>.016) || busy() || inside)return;
    breathing?.stop(.043);
    breathing=play('you_breath_'+phase,{gain:(phase==='in' ? .81:1)*k,rate:.89+.22*k});
    nextMine=ctx.time.now+1.68;
  });
  events.on('torch',()=>{rattleAt=ctx.time.now+.72;});
  function onStep(speed) {
    const now=ctx.time.now;
    if(player.torchOn && speed>1.62 && now>=rattleAt) {
      play('torch_rattle',{delay:.084,gain:.39});rattleAt=now+.95+ctx.rand()*.8;
    }
    if(player.room==='living' && !player.sitting && now-lastBrush>4 &&
       player.pos.z> -1.94 && player.pos.x<3.53) {
      play('sofa_brush',{at:sofa,gain:.67});lastBrush=now;
    }
  }
  function update(){
    const now=ctx.time.now,nana=ctx.nana;
    if(!pursuing(nana) || !nana.pos || !player.pos || busy() || ctx.scares?.kit?.big?.()){
      if(held){close?.stop(.092);held=inside=false;close=null;}
      return;
    }
    const d=nana.pos.distanceTo(player.pos);
    if(d>3.5){if(held)close?.stop(.17);held=inside=false;close=null;return;}
    if(d<3 && now>=nextBeat) {
      const load=clamp((3-d)/1.75);
      play('you_heart',{gain:.7+.37*load,rate:.96+.105*load+.061*ctx.rand()});
      nextBeat=now+.625-.176*load+ctx.rand()*.042;
    }
    if(d<=1) {
      breathing?.stop(.059);breathing=null;
      if(!inside && !close)nextHer=now;
    }
    held=true;inside=d<=1;
    if(now>=nextHer){
      const rate=.93+.13*ctx.rand();
      close=play('her_breath_close',{at:nana.pos.clone(),rate,gain:clamp(2.16-d*.5,.36,1.58)});
      const take=close;
      take.ended?.then(()=>{if(close===take)close=null;});
      nextHer=now+(d<1.2?1.88:2.83)+ctx.rand()*1.11;
    }
    if(close)close.move(nana.pos.clone().setY(nana.pos.y+1.4));
    if(d>1.06 && d<2.96 && now>nextMine){
      breathing=play('you_breath_nose',{gain:1.19-.12*d,rate:.9+.183*ctx.rand()});
      nextMine=now+2.17+ctx.rand()*.9;
    }
  }
  function reset(){nextHer=nextMine=nextBeat=rattleAt=0;lastBrush=-9;close=breathing=null;held=inside=false;}
  return {onStep,update,reset};
}

