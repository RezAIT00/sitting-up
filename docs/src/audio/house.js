import { floorAt, hinges, bodyFoley, pursuing } from './foley.js';
import { rooms, clamp } from './acoustics.js';

// Long-lived sound sources belong to the house. Scripted actions and dialogue belong to the story.
export function wireHouse(ctx,{play,loop,stop,busy=()=>false}) {
  const {events,world,plan,P}=ctx;
  const clocks=new Map(),doors=hinges(ctx,play),body=bodyFoley(ctx,{play,busy});
  let chapter=0,tv=null,night=0,dawn=false,dripAt=Infinity,tickAt=Infinity,tickId,unwound=false;
  // The physical clocks can be stopped. Story progress also carries the night
  // forward on shorter runs where the phone never reaches three in real time.
  function hour(){
    const h=(ctx.objects?.clocks?.time??0)/3600;
    const actual=h ? clamp(((h+1)%24)/4) : 0;
    return dawn ? 0 : Math.max(actual,clamp((chapter-1)/4));
  }
  function morning(){
    if(dawn)return;
    dawn=true;night=0;settle(5);
    if(chapter!==7)play('bird',{at:P(2.48,-.5,4.4),gain:.43,delay:2.1});
    dripAt=ctx.time.now+1.4;
  }
  events.on('dawn',morning);
  events.on('scare',({id,phase})=>{
    if(id==='vigil' && phase==='start')dripAt=ctx.time.now+28;
  });
  events.on('chapter',({id})=>{
    chapter=parseInt(id,10)||0;
    night=hour();settle(12);
  });
  function weather(){
    const now=ctx.time.now;
    if(Math.abs(hour()-night)>.01){night=hour();settle(6);}
    if(!busy() && !ctx.scares?.kit?.big?.() && now>=tickAt && !unwound &&
       !dawn && !clocks.has(tickId) && !pursuing(ctx.nana)) {
      const c=plan.clocks.find(c=>c.id===tickId);
      if(c) {
        const at=P(...c.pos);if(c.id==='grandfather')at.y+=1.28;
        play('clock_tick',{at,gain:.87});
      }
      unwound=true;
    }
    if(now>=dripAt){
      const at=apparentWindow.clone();at.y-=.7;
      play('melt_drip',{at,gain:.65+.19*ctx.rand(),rate:.81+ctx.rand()*.33});
      dripAt=now+2.7+ctx.rand()*4.3;
    }
  }
  const lastStep=[0,0];
  let lastBend=-5,lastBoot=-5;
  let room,wind,air,fridge,furnace,pulse,drag,dragEnd=0,mains=true,depth=0;
  let nextNoise=0,lastFoley=-1,lastFoot=-5,lateHem=null;
  const windowPositions=new Map();
  for (const w of plan.windows) {
    const m=(w.at[0]+w.at[1])/2,c=(w.span[0]+w.span[1])/2;
    if (!windowPositions.has(w.room)) windowPositions.set(w.room,
      P(w.axis==='x'?m:c,w.axis==='x'?c:m,plan.rooms[w.room].z+(w.top+w.bottom)/2));
  }
  const apparentWindow=P(5.4,.3,1.4);
  const fallback=P(5.4,.3,1.4);
  function settle(fade=.54) {
    const count=clocks.size;
    // Each missing clock takes some of the broad room noise with it.
    const level=[.32,.54,.75,1][count] ?? 1;
    const outside=rooms[room]?.[3]??.66;
    wind?.gain(level*outside*(1-night*.76),fade);
    air?.gain(level*(.48+.52*outside)*(1-night*.33),fade);
    fridge?.gain(mains && night<.73 && !dawn?level:0,fade);
    const watching=room==='living' && mains && !dawn;
    if(watching && !tv)tv=loop('tv_hum',{at:P(1.7,4.725,.71),gain:0});
    if(watching)tv.gain(level*(1-night*.82),fade);
    else if(tv){tv.stop(.4);tv=null;}
    furnace?.gain(level*.82*(1-night*.43),fade);
  }
  function clock({id,running},fade=.36) {
    if (running && !clocks.has(id)) {
      const c=plan.clocks.find(c=>c.id===id);
      if (!c) return;
      const at=P(...c.pos);
      if (id==='grandfather') at.y+=1.28;
      clocks.set(id,loop('clock_'+id,{at,delay:{grandfather:0,mantel:.21,kitchen:.46}[id]}));
    } else if (!running) {
      clocks.get(id)?.stop(.038);
      clocks.delete(id);
      if(!unwound && tickAt===Infinity){tickId=id;tickAt=ctx.time.now+35+ctx.rand()*33;}
    }
    settle(fade);
  }
  function reset(id) {
    clocks.clear();
    doors.reset();body.reset();
    chapter=parseInt(id,10)||0;
    dawn=false;tv=null;night=hour();dripAt=tickAt=Infinity;
    unwound=false;tickId=null;
    lastStep.fill(0);
    room=ctx.player.room || 'hall';
    apparentWindow.copy(windowPositions.get(room)||fallback);
    depth=dragEnd=0;
    pulse=drag=null;
    mains=ctx.lights?.mains??true;
    nextNoise=ctx.time.now+19+ctx.rand()*18;
    lastFoley=-1;lastFoot=-5;lastBend=lastBoot=-5;lateHem=null;
    air=loop('room_tone');
    wind=loop('wind',{at:apparentWindow});
    fridge=loop('fridge',{at:P(4.11,9.54,.48)});
    furnace=loop('furnace',{at:P(.99,4.19,.73)});
    if (ctx.flags.walk || parseInt(chapter,10)<2) {
      for (const c of plan.clocks) if (!ctx.story?.state?.clocks?.[c.id]) clock({id:c.id,running:true},0);
    }
    settle(0);
  }
  function step({pos,surface,foot,speed=1,stair,stairs},her) {
    const at=pos.clone();
    at.y+=.052;
    const lane=her?1:0, info=world.stairAt?.(pos);
    const n=stair?.n??stair??info?.n??0;
    const vanished=her && pursuing(ctx.nana) && ctx.player.pos?.distanceTo(pos)<=1;
    const flight=stairs||stair?.id||info?.id;
    // With a long stride the fourth tread can fall between two foot contacts.
    if (!vanished && flight!=='basement' && n && lastStep[lane]!==4 &&
      (n===4 || (lastStep[lane] && (lastStep[lane]-4)*(n-4)<0))) {
      play('stair4_groan',{at:P(6.45,2.575,.786),delay:.025});
    }
    lastStep[lane]=flight==='basement'?0:n;
    if (!her) {
      const side=foot===0||foot==='left'||foot==='L'?-.104:.104;
      at.x-=side*ctx.player.forward.z;
      at.z+=side*ctx.player.forward.x;
    }
    const kind=floorAt(world.roomAt?.(pos)??ctx.player.room,at,surface||world.surfaceAt(pos),her);
    const left=foot===0||foot==='left'||foot==='L';
    const gait=clamp(.69+speed*.21,.69,1.24);
    if (!her) {
      // At a stair threshold the level stride and first tread can report the same landing.
      if(ctx.time.now-lastBoot<.105)return;
      lastBoot=ctx.time.now;
      body.onStep(speed);
      if(kind==='concrete') play('boot_grit',{at,delay:.064,rate:.89+.21*ctx.rand(),gain:gait});
      play('step_'+kind,{at,rate:.959+.077*ctx.rand(),gain:gait});
      return;
    }
    // One heel lands flat. The other foot is carried, with the sheet catching behind the ankle.
    const afterStep=speed<=.65;
    lastFoot=ctx.time.now;
    if(!vanished)play('her_step_'+kind,{at,rate:(left ? .893:1.011)+.055*ctx.rand(),
      gain:gait*(left?1.34:.89)*(afterStep ? .85:1)});
    if(!vanished && pursuing(ctx.nana) && (kind==='wood'||kind==='carpet'||kind==='stair'||kind==='lino') &&
       lastFoot-lastBend>.78 && pos.distanceTo(ctx.player.pos)<3){
      play('floor_weight',{at,delay:.086,gain:.92,rate:.94+.14*ctx.rand()});
      lastBend=lastFoot;
    }
    lateHem=play('her_hem',{at,delay:left ? .137:.097,rate:.91+.19*ctx.rand(),
      gain:afterStep ? .37:left ? .76:.5});
  }
  events.on('nana:stop',({pos})=>{
    drag?.stop(.105);drag=null;
    // The brain supplies the delayed last footfall in the hunt. Never double that beat.
    if (ctx.time.now-lastFoot<.08) return;
    lateHem?.stop(.087);
    if (pursuing(ctx.nana) && pos && ctx.player.pos.distanceTo(pos)<=1)return;
    if (pos && ctx.time.now-lastFoot<1.04) play('her_toe',{at:pos.clone(),delay:.082,gain:.42});
  });
  events.on('clock',evt=>clock(evt));
  events.on('step',evt=>step(evt,false));
  events.on('nana:step',evt=>step(evt,true));
  events.on('nana:drag',({pos,speed})=>{
    if (!drag) drag=loop('her_drag',{at:pos.clone()});
    drag.move(pos);
    drag.gain(clamp(.18+.28*(speed||0)),.12);
    dragEnd=ctx.time.now+.43;
  });
  events.on('power',({on})=>{mains=on;settle(on ? .74 :.12);});
  function dread(v) {
    v=clamp(v);
    if (v===depth) return;
    depth=v;
    if (v>0 && !pulse) pulse=loop('dread',{gain:0});
    if (v===0) {pulse?.stop(.45);pulse=null;}
    else pulse.gain(v**1.65,.29);
  }
  // Only between story beats. These move independently of all four continuous beds.
  function incidental() {
    if (ctx.time.now<nextNoise) return;
    if (busy() || ctx.scares?.kit?.big?.() || pursuing(ctx.nana)) {
      nextNoise=ctx.time.now+6.37; return;
    }
    const weights={
      hall:[0,3,2],living:[0,0,3,1],kitchen:[2,2,1,3],mudroom:[1,2,1],
      landing:[3,3,1,0],nana:[1,3,0],sewing:[0,1,3],bath:[2,2,3],closet:[3,2],basement:[2,2,0,3]
    };
    const choices=(weights[room]||weights.hall).filter(i=>i!==lastFoley);
    const n=choices[Math.floor(ctx.rand()*choices.length)];
    const points=[P(1.13,4.46,2.21),apparentWindow.clone(),P(4.25,7.91,.52),
      P(1.92+ctx.rand()*2.09,2.48+ctx.rand()*2.54,ctx.player.pos?.y<0 ? .08 : 2.98)];
    if (n===2 && room==='bath') points[n]=P(6.42,8.1,3.31);
    if (n===2 && room==='basement') points[n]=P(2.95,.94,-.43);
    play(['flue_gust','ice_slip','pipe_tap','joist'][n],{at:points[n],rate:.9+.18*ctx.rand(),gain:.66+.31*ctx.rand()});
    lastFoley=n;
    nextNoise=ctx.time.now+18.3+ctx.rand()*32.6;
  }
  function update(dt) {
    doors.update(dt);body.update();weather();incidental();
    if (drag && ctx.time.now>=dragEnd) {drag.stop(.27);drag=null;}
    if (ctx.player.room!==room) {
      room=ctx.player.room;
      settle(.66);
    }
    apparentWindow.lerp(windowPositions.get(room)||fallback,1-Math.exp(-4*dt));
  }
  return {reset,update,dread};
}

