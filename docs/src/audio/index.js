import { Vector3, Quaternion } from 'three';
import { trace, amp, clamp, roomReturn } from './acoustics.js';
import { roomColor, shockChain, fallout, memoryDeck } from './detail.js';
import { proximity, handled } from './foley.js';
import { wireHouse } from './house.js';

const bankURL=new URL('../../assets/sound/',import.meta.url);
const dead={stop(){},gain(){},move(){},duration:0,ended:Promise.resolve()};
const smooth=(param,value,now,seconds=.024) => {
  if (seconds>0) param.setTargetAtTime(value,now,seconds);
  else param.setValueAtTime(value,now);
};
function setXYZ(node,key,v,time,slew=0) {
  smooth(node[key+'X'],v.x,time,slew);
  smooth(node[key+'Y'],v.y,time,slew);
  smooth(node[key+'Z'],v.z,time,slew);
}
function masterChain(ac, offline) {
  const master=ac.createGain(), effects=ac.createGain(), voice=ac.createGain();
  const limiter=ac.createWaveShaper(), cloth=ac.createBiquadFilter(), closeBreath=ac.createGain();
  cloth.frequency.value=ac.sampleRate*.49;
  cloth.Q.value=-3;
  // The crack is outside the sheet. Only the sound after it reaches the listener through linen.
  const cover=on=>{
    cloth.frequency.cancelScheduledValues(ac.currentTime);
    smooth(cloth.frequency,on?900:ac.sampleRate*.49,ac.currentTime+(on ? .058:0),on ? .021:.095);
  };
  // Smooth saturation from -6.7 to -4.2 dBFS. Leave room for peaks when a clip is encoded.
  const curve=new Float32Array(8193);
  for (let i=0;i<curve.length;i++) {
    const x=i/4096-1, a=Math.abs(x);
    curve[i]=a<.46 ? x : Math.sign(x)*(.46+.16*Math.tanh((a-.46)/.16));
  }
  limiter.curve=curve;
  limiter.oversample='2x';
  voice.connect(cloth);
  const shock=shockChain(ac,effects,cloth,curve,closeBreath);
  cloth.connect(master);
  closeBreath.connect(master);
  master.connect(limiter).connect(ac.destination);
  const capture=offline?null:ac.createMediaStreamDestination();
  if (capture) limiter.connect(capture);
  return {master,effects,voice,shock,stream:capture?.stream,cover,closeBreath};
}

export async function init(ctx) {
  if (ctx.flags.sim || !globalThis.AudioContext) return null;
  const res=await fetch(new URL('sounds.json',bankURL));
  if (!res.ok) throw new Error('Sound manifest HTTP '+res.status);
  const bank=await res.json();
  const ac=new AudioContext({latencyHint:'interactive'});
  return createMixer(ctx,ac,bank);
}

// Also accepts an OfflineAudioContext for the listening print and regression tests.
export function createMixer(ctx,ac,bank,offline=false) {
  const {master,effects,voice,shock,stream,cover,closeBreath}=masterChain(ac,offline);
  if(offline)ctx.audioMonitor?.buses?.(voice,effects,closeBreath);
  const wet=ac.createGain(), roomFloor=ac.createGain();
  wet.connect(effects);roomFloor.connect(effects);
  const verb=roomReturn(ac,ctx.plan,wet);
  const color=roomColor(ac);
  color.output.connect(effects);
  shock.send.connect(verb.input);
  const active=new Set(), loops=new Map(), bags=new Map(), quiet=[], warned=new Set();
  const buffers=new Map(), fetching=new Map(), errors=[];
  const ear=new Vector3(), front=new Vector3(), up=new Vector3(), right=new Vector3(), rot=new Quaternion();
  let lastPath=-1,paused=false,frozen=false,unlocked=offline,muted=ctx.flags.mute;
  function settings() {
    shock.reduce(ctx.settings.get('reducedLoudness'));
    for (const [node,key] of [[master,'volume'],[effects,'volumeEffects'],[closeBreath,'volumeEffects'],[voice,'volumeVoice']]) {
      const target=muted&&node===master?0:clamp(ctx.settings.get(key)??1);
      smooth(node.gain,target,ac.currentTime,ac.currentTime ? .012 :0);
    }
  }
  settings();
  ctx.events.on('settings',settings);
  const underSheet={her_breath_far:'her_breath_sheet',you_breath_held:'you_breath_sheet'};
  let covered=false,behindUntil=-1,finale=false,feet=null,tube=null,bath=false;
  // Cut the reflections first. A thread of house air stays under the blackout.
  function cutRoom(duration,air=0,floor=air){
    const t=ac.currentTime;
    for(const [bus,target] of [[wet,air],[roomFloor,floor]]){
      const g=bus.gain;
      g.cancelAndHoldAtTime(t);
      g.linearRampToValueAtTime(target,t+.009);
      g.setValueAtTime(target,t+duration-.008);
      g.linearRampToValueAtTime(1,t+duration);
    }
  }
  let stairFrame=-1;
  const ballast=()=>ctx.P(4.8,8,5);
  ctx.events.on('scare',({id,phase})=>{
    if(id==='bath_face'){
      if(phase==='hit'){cutRoom(.2);bath=true;}
      if(phase==='tube_on' || phase==='end' || phase==='start'){
        tube?.stop(.024);
        if(tube && phase==='tube_on')play('tube_restart',{at:ballast()});
        tube=null;bath=false;
      }
    }
    if(id==='stairs_mirror'){
      // If he lingered before looking, the earlier duck on the climb may have expired.
      if(phase==='glass')duck(7,4);
      if(phase==='still')cutRoom(.5,0,1);
      if(phase==='hit')stairFrame=ctx.time.frame;
    }
    if(id==='feet'){
      feet=phase;
      if(phase==='hit'){
        stop('you_breath_held',.012);
        silence(1.24,{keep:['wet_foot']});
        cutRoom(1.18);
      }
      if(phase==='nobody')cutRoom(1.18,0,.72);
    }
    if(id==='caught' && (phase==='wrong'||phase==='black')){
      const black=phase==='black';
      for(const s of active) if(!s.loop) s.handle.stop(.009);
      cutRoom(black?1.2:.21,black?amp(-9.5):0);
      if(black){
        silence(1.2,{keep:['her_breath_ear_L']});
        play('cloth_black',{delay:.165});
      }
    }
    if(id==='mirror_finale'){
      finale=phase!=='end';
      behindUntil=phase==='behind'?ac.currentTime+1.9:-1;
      if(phase==='still'){
        for(const s of active) if(!s.loop) s.handle.stop(.016);
        cutRoom(1.5);
      } else if(phase==='behind')play('hit_reflection');
    }
  });
  ctx.events.on('sheet:over',({on})=>{covered=on;cover(on);});
  function load(file) {
    if (fetching.has(file)) return fetching.get(file);
    const promise=fetch(new URL(file,bankURL)).then(r=>{
      if (!r.ok) throw new Error('HTTP '+r.status);
      return r.arrayBuffer();
    }).then(bytes=>ac.decodeAudioData(bytes)).then(buffer=>{
      buffers.set(file,buffer);
      return buffer;
    }).catch(err=>{
      errors.push(file);
      console.warn('[sound]',file,err.message);
    });
    fetching.set(file,promise);
    return promise;
  }
  // Prioritize opening and high impact cues. A play request jumps the queue on a cold cache.
  const files=Object.entries(bank).sort(([a],[b])=>priority(a)-priority(b)).flatMap(([,s])=>s.files);
  function priority(id) {
    if (/^(hit_(caught|mirror_stairs|cloth_face)|tube_)/.test(id)) return -1;
    if (/^(door_|phone_buzz|clock_|room_tone|wind|fridge|furnace|step_wood)/.test(id)) return 0;
    if (/^(hit_|phone_bell_|voice_|penny_)/.test(id)) return 1;
    return 2;
  }
  const queue=[...new Set(files)];
  async function worker() { while (queue.length) await load(queue.shift()); }
  const ready=muted?Promise.resolve():Promise.all(Array.from({length:5},worker));

  function listener() {
    ctx.camera.getWorldPosition(ear);
    ctx.camera.getWorldQuaternion(rot);
    front.set(0,0,-1).applyQuaternion(rot);
    up.set(0,1,0).applyQuaternion(rot);
    right.set(1,0,0).applyQuaternion(rot);
    const t=ac.currentTime;
    setXYZ(ac.listener,'position',ear,t);
    setXYZ(ac.listener,'forward',front,t);
    setXYZ(ac.listener,'up',up,t);
    const here=ctx.world.roomAt(ear) || ctx.player.room || 'hall';
    verb.enter(here);color.enter(here);
  }
  listener();
  function locate(s,initial=false) {
    const now=ac.currentTime, slew=initial?0:.025;
    if (s.side) {
      const at=ear.clone().addScaledVector(right,.105*s.side).addScaledVector(front,-.04);
      setXYZ(s.pan,'position',at,now);
      if(s.contact) s.contact.pan.value=(s.id==='hit_caught' ? .39 : .79)*s.side;
      return;
    }
    if (!s.at) return;
    const at=s.at.isObject3D?s.at.getWorldPosition(s.xyz):s.at;
    const p=trace(ctx.world,at,ear,s.def,s.muffle);
    if (s.contact) {
      const bearing=s.xyz.copy(p.position).sub(ear).normalize().dot(right);
      smooth(s.contact.pan,bearing*.81,now,slew);
    }
    if (s.def.stereo) {
      // Pan the stereo image as a whole. A 3D PannerNode would collapse both recorded channels.
      const delta=s.xyz.copy(p.position).sub(ear).normalize();
      smooth(s.pan.pan,delta.dot(right)*.61,now,slew);
    } else setXYZ(s.pan,'position',p.position,now,slew);
    smooth(s.path.gain,p.gain*proximity(s.id,at,ctx.player,ctx.nana),now,slew);
    smooth(s.filter.frequency,Math.min(p.freq,ac.sampleRate*.48),now,slew);
    if (s.send) smooth(s.send.gain,s.strike?Math.max(.61,p.wet*.57):p.wet,now,slew);
  }
  function gate(s,immediate=false) {
    const now=ac.currentTime;
    let level=1;
    for (const q of quiet) {
      // When he looks down immediately, the penny's hush may still be active at the heel.
      if (s.def===bank.wet_heel || s.id==='hit_reflection' || s.def.aftershock || q.end<=now || q.keep.has(s.id) || q.keep.has(s.bus)) continue;
      if (q.duck && (s.def.bus==='hit'||s.bus==='hit'||s.bus==='voice')) continue;
      level=Math.min(level,q.gain);
    }
    if (level===s.gate) return;
    s.gate=level;
    smooth(s.hush.gain,level,now,immediate?0:level<1 ? .009 :.13);
  }
  function dim(seconds,gain,keep=[],duck=false,owner=null) {
    quiet.push({end:ac.currentTime+seconds,gain,keep:new Set(keep),duck,owner});
    active.forEach(s=>gate(s));
  }
  function duck(db,secs) {
    if (db>60) [db,secs]=[secs,db/1000];
    dim(Math.max(0,secs),amp(-Math.abs(db)),[],true);
  }
  function silence(time,opts) {
    dim(time>60?time/1000:time,0,opts?.keep);
  }
  function finish(s) {
    if (!active.delete(s)) return;
    if (s.bus==='voice') for(const q of quiet) if(q.owner===s) q.end=ac.currentTime;
    if (loops.get(s.id)===s) loops.delete(s.id);
    for (const node of s.nodes) node.disconnect();
    s.resolve();
  }
  function begin(s,buffer) {
    if (!active.has(s) || s.stopping || !buffer) return finish(s);
    const src=ac.createBufferSource();
    s.src=src;
    s.nodes.push(src);
    src.buffer=buffer;
    src.loop=s.loop;
    src.playbackRate.value=s.rate;
    src.onended=()=>finish(s);
    src.connect(s.level);
    if (s.id==='room_tone') {
      // A calibrated trace of the live room survives hush. It still follows master/effects/mute.
      const threshold=ac.createGain();
      threshold.gain.value=amp(-62.8-s.def.rmsDb);
      src.connect(threshold).connect(roomFloor);
      s.nodes.push(threshold);
    }
    const when=Math.max(ac.currentTime,s.when);
    const late=when-s.when;
    // Never start a stale footfall after a stalled fetch. Dialogue always starts at word one.
    if (late>.36 && !s.loop && s.bus!=='voice' && s.bus!=='hit') return finish(s);
    const offset=s.loop && s.bus!=='hit'?late*s.rate%buffer.duration:0;
    if(s.edge){
      // Couple the first 9 ms directly to the ear. After the contact, fold in head
      // shadow and room reflections without shifting the leading peak to a vowel.
      if(s.id==='hit_caught' || s.id==='hit_mirror_stairs')shock.contact(when,s.rate);
      const edge=s.edge.gain, body=s.id==='hit_caught' ? .63 : s.pan ? .69 : s.id==='hit_mirror_stairs' ? .695 : .62;
      edge.value=s.pan ? 1.53 : .98;
      edge.setValueAtTime(edge.value,when+.0085/s.rate);
      edge.linearRampToValueAtTime(body,when+.012/s.rate);
      if(s.distant){
        s.distant.gain.value=0;
        s.distant.gain.setValueAtTime(0,when+.009/s.rate);
        s.distant.gain.linearRampToValueAtTime(.23,when+.035/s.rate);
      }
    }
    // Phone alerts and nearby clocks should never compete with a voice on the machine.
    // Stop the duck with the tape, even if the player presses the button a second time.
    if(s.bus==='voice' && s.at && !s.loop)dim(when-ac.currentTime+buffer.duration/s.rate,amp(-7),[],true,s);
    if(offline)ctx.audioMonitor?.start?.(s,when,buffer);
    src.start(when,offset);
    if (s.hold) {
      const end=when+s.hold;
      s.level.gain.setValueAtTime(s.level.gain.value,Math.max(when,end-.14));
      s.level.gain.linearRampToValueAtTime(0,end);
      src.stop(end+.001);
    }
  }
  // Walk every take before repeating, even through long ceiling sequences.
  function variant(id,n) {
    if (n===1) return 0;
    let bag=bags.get(id);
    if (!bag) { bag={left:[],last:-1}; bags.set(id,bag); }
    if (!bag.left.length) {
      for (let i=0;i<n;i++) bag.left.push(i);
      for (let j=n-1;j>0;j--) {
        const k=Math.floor(ctx.rand()*(j+1));
        [bag.left[j],bag.left[k]]=[bag.left[k],bag.left[j]];
      }
      if (bag.left[n-1]===bag.last) [bag.left[0],bag.left[n-1]]=[bag.last,bag.left[0]];
    }
    bag.last=bag.left.pop();
    return bag.last;
  }
  function play(id,opts={}) {
    // Short sync takes follow the two independent cloth movements.
    // Preserve the public cue for hush and handle.move while selecting the slab recording.
    const onSlab=opts.at?.y<-.2 && /^(penny_drop|penny_roll|penny_settle)$/.test(id);
    const stowing=id==='card_take' && !opts.at && ctx.story?.cardUp===false;
    // Picking up the card and opening it can arrive in the same game tick.
    if(id==='card_take' && !stowing && !opts.at){
      for(const s of active)if(s.id===id && !s.stopping && s.at && Math.abs(s.when-ac.currentTime)<.05)return s.handle;
    }
    // The robot and the held use key can both report one locked knob.
    if(id==='door_rattle' && opts.at && !opts.delay && !opts.delayMs){
      for(const s of active){
        if(s.id===id && !s.stopping && Math.abs(s.when-ac.currentTime)<.075 &&
           s.at?.distanceTo?.(opts.at)<.03)return s.handle;
      }
    }
    const peel=feet==='heel' && id==='wet_foot';
    const take=peel ? 'wet_heel' : (covered && underSheet[id]) || (onSlab ? id+'_concrete' : stowing?'card_stow':id);
    const def=bank[take];
    if (!def) {
      if (!warned.has(id)) {console.warn('[sound] unknown cue',id); warned.add(id);}
      return dead;
    }
    const loop=opts.loop??def.loop;
    const prev=loops.get(id);
    if (loop && prev && !prev.stopping) {
      if (opts.at) prev.handle.move(opts.at);
      if (opts.gain!=null) prev.handle.gain(opts.gain,.06);
      return prev.handle;
    }
    const idx=Number.isInteger(opts.take) && def.files[opts.take] ? opts.take : variant(take,def.files.length);
    const file=def.files[idx], bus=opts.bus||def.bus, rate=clamp(opts.rate??1,.33,3);
    let duration=def.durations[idx]/rate;
    // The stair portrait is lit during this frame. Allow that frame to reach the
    // display. Schedule on the sample clock so a busy render cannot add another frame.
    const portrait=id==='hit_mirror_stairs' && stairFrame===ctx.time.frame;
    const delay=Math.max(0,opts.delayMs!=null ? opts.delayMs/1000 : opts.delay??(portrait ? .034 : 0));
    const behind=def.side && behindUntil>ac.currentTime+delay;
    if (behind) duration=Math.min(duration,1.23,behindUntil-ac.currentTime-delay);
    if (muted || (!unlocked && !loop && ac.state!=='running')) {
      return {...dead,duration,ended:ctx.wait(duration+delay)};
    }
    const level=ac.createGain(),hush=ac.createGain(),path=ac.createGain(),filter=ac.createBiquadFilter();
    const t=ac.currentTime;
    const strike=def.bus==='hit';
    const side=id==='hit_caught'?[-1,1,-1,1][idx]:def.side;
    const s={id,bus,def,rate,loop,level,hush,path,filter,at:opts.at,side,strike,xyz:new Vector3(),
      when:t+delay,muffle:clamp(+opts.muffle||0),nodes:[level,hush,path,filter]};
    if (behind) s.hold=duration;
    filter.type='lowpass';
    filter.Q.value=-3;
    filter.frequency.value=clamp(19000/(1+9*s.muffle),300,ac.sampleRate*.48);
    // The reflected face has already hit. Glass shedding from the frame is its tail.
    // A basement blackout flips the bulb just before the sheet hits the floor.
    const blackout=id==='bulb_flicker' && (feet==='heel' || feet==='gone');
    const trim=blackout ? .115 : id==='penny_lay' ? .41 : finale && id==='hit_glass_crack' ? .29 : 1;
    level.gain.value=def.gain*(opts.gain??1)*trim;
    level.connect(filter).connect(path).connect(hush);
    const breathing=/^(?:her|you)_(?:breath|gasp|blow|sigh)/.test(id);
    const to=id==='hit_sheet_over' ? shock.palm : strike || def.aftershock ? shock.impact : id==='room_tone' ? color.input :
      breathing ? closeBreath : (bus==='voice'||def.bus==='voice'?voice:effects);
    if (strike) {
      s.edge=ac.createGain();
      s.nodes.push(s.edge);
      hush.connect(s.edge);
    }
    if (s.at || s.side) {
      const pan=def.stereo ? ac.createStereoPanner() : ac.createPanner();
      s.nodes.push(pan);
      s.pan=pan;
      if (!def.stereo) {
        pan.panningModel=bus==='ambience'?'equalpower':'HRTF';
        pan.rolloffFactor=0;
      }
      if (strike) {
        s.contact=ac.createStereoPanner();
        s.distant=ac.createGain();
        s.nodes.push(s.contact,s.distant);
        s.edge.connect(s.contact).connect(to);
        hush.connect(pan).connect(s.distant).connect(to);
      } else hush.connect(pan).connect(to);
      if (!def.stereo && (strike || (!s.side && (to===effects || def.aftershock)))) {
        s.send=ac.createGain();
        s.nodes.push(s.send);
        s.send.gain.value=strike ? .96 : .56;
        hush.connect(s.send).connect(strike||def.aftershock?shock.send:verb.input);
      }
      locate(s,true);
    } else {
      (s.edge||hush).connect(to);
      if (strike) {
        const reflections=ac.createGain();
        reflections.gain.value=.63;
        s.nodes.push(reflections);
        hush.connect(reflections).connect(shock.send);
      }
    }
    const ended=new Promise(resolve=>{s.resolve=resolve;});
    const handle={
      duration,ended,
      stop(fade=.024) {
        if (s.stopping || !active.has(s)) return;
        s.stopping=true;
        if(offline)ctx.audioMonitor?.stop?.(s,ac.currentTime+Math.max(0,fade));
        if (!s.src) return finish(s);
        const now=ac.currentTime,end=now+Math.max(0,fade);
        level.gain.cancelAndHoldAtTime(now);
        level.gain.linearRampToValueAtTime(0,end);
        s.src.stop(end+.004);
        if (loops.get(id)===s) loops.delete(id);
      },
      gain(v,fade=.035) {
        if (!s.stopping) smooth(level.gain,Math.max(0,v)*def.gain,ac.currentTime,fade/3);
      },
      move(v) {
        if (s.pan && v && !s.stopping && active.has(s)) { s.at=v; locate(s); }
      }
    };
    s.handle=handle;
    gate(s,true);
    active.add(s);
    if (loop) loops.set(id,s);
    if (buffers.has(file)) begin(s,buffers.get(file));
    else load(file).then(b=>begin(s,b));
    // Attach the secondary contacts to GAME's authored hand cues.
    if(id==='torch_click')play('torch_rattle',{delay:delay+.071,gain:.66});
    if(id==='sheet_throw')play('sheet_frame',{at:opts.at,delay:delay+.31,gain:.84});
    if(id==='photo_down')play('frame_wood',{at:opts.at,delay:delay+.11,gain:.93});
    if(id==='penny_lay')play('coin_skin',{at:opts.at,delay:delay+.382,gain:1.25});
    // Only the full impact trips the tube. The quiet return to the bathroom has no flash.
    if(bath && id==='hit_cloth_face' && (ctx.lights?.goal?.('bath','lamps')??1)>0){
      bath=false;
      tube=play('tube_drop',{at:ballast()});
    }
    if(feet==='shadow' && id==='you_breath_held'){
      // The player bends for 1.3 s. Leave the last fraction of the descent empty.
      level.gain.setValueAtTime(level.gain.value,t+.81);
      level.gain.linearRampToValueAtTime(0,t+1.055);
    }
    const response=fallout[id];
    if (response) {
      const [tail,after,earIndex]=response;
      shock.ring(s.when,side ? Number(side>0) : earIndex);
      play(tail,{at:opts.at,delay:delay+after,gain:(opts.gain??1)*trim});
    }
    return handle;
  }
  const loop=(id,opts)=>play(id,{...opts,loop:true});
  const stop=(id,fade)=>{for (const s of active) if (s.id===id) s.handle.stop(fade);};
  const stopAll=(fade=.035)=>{for (const s of active) s.handle.stop(fade);};
  const unlock=()=>{
    unlocked=true;
    if (!offline && !paused && !frozen && ac.state!=='running') return ac.resume().catch(()=>{});
  };
  ctx.events.on('pause',({on})=>{
    paused=on;
    if (offline || !unlocked) return;
    if (on) ac.suspend().catch(()=>{}); else unlock();
  });
  if (ctx.flags.look && !muted) unlock();
  const house=wireHouse(ctx,{play,loop,stop,busy:()=>quiet.length>0 || covered ||
    [...active].some(s=>s.bus==='voice'||s.strike)});
  function reset(chapter=0) {
    quiet.length=0;
    stopAll(.035);
    bags.clear();
    shock.clear();
    for(const bus of [wet,roomFloor]){
      bus.gain.cancelScheduledValues(ac.currentTime);
      bus.gain.setValueAtTime(1,ac.currentTime);
    }
    tube=null;bath=false;feet=null;stairFrame=-1;
    covered=false;behindUntil=-1;finale=false;
    cover(false);
    if (paused) {paused=false; if (unlocked && !frozen) unlock();}
    house.reset(chapter);
  }
  function update(dt) {
    if (muted || paused) return;
    if (!offline && unlocked && frozen!==!!ctx.isFrozen?.()) {
      frozen=!frozen;
      if (frozen) ac.suspend().catch(()=>{});
      else unlock();
    }
    if (frozen) return;
    listener();
    const now=ac.currentTime;
    if (quiet.some(q=>q.end<=now)) {
      for (let i=quiet.length-1;i>=0;i--) if (quiet[i].end<=now) quiet.splice(i,1);
      active.forEach(s=>gate(s));
    }
    const refresh=now-lastPath>=.048;
    if (refresh) lastPath=now;
    for (const s of active) if (s.pan && (s.side||refresh)) locate(s);
    house.update(dt);
  }
  return {foley:handled,play,loop,stop,stopAll,playMemory:memoryDeck(ctx,play),duck,silence,ready,unlock,update,reset,stream,dread:house.dread,
    duration:id=>bank[id]?.durations[0]||0,
    get latencyMs(){return 1000*((ac.outputLatency||0)+(ac.baseLatency||0)+128/ac.sampleRate);},
    info:()=>({state:ac.state,loaded:buffers.size,active:[...active].filter(s=>!s.stopping).map(s=>s.id),errors,missing:[...warned]})};
}

