import * as T from 'three';
import {locateStairs} from './body-step.js';
import {buildHead,warmPortrait,forgetPortrait} from './body-head.js';
import {loadCloth} from './body-cache.js';
import {preview} from './body-preview.js';

export const BED=[1.37,2.35,3.57];
const PI=Math.PI,clamp=x=>Math.min(1,Math.max(0,x));
const names={lying:'lie',bed:'lie',standing:'stand',sitting:'chair',walking:'walk',
  sitUp:'situp',sit_up:'situp',sit:'chair',stairsDown:'stairs',stairsUp:'stairs',
  walk_fast:'rush',fast:'rush',jerky:'walk_jerk',stairs_down:'stairs',stairs_up:'stairs',chair_sit:'chair',sit_idle:'sit_bed',hide:'hidden',off:'hidden',none:'hidden',turn:'stand',idle:'stand',face:'uncovered'};
const isBed=n=>['lie','uncovered','situp','sit_bed','liedown','lie_settle'].includes(n);
function feet(parent){
  const skin=new T.MeshStandardMaterial({color:0xb59d91,roughness:.8});
  return [-1,1].map(side=>{
    const foot=new T.Group();parent.add(foot);
    function part(x,y,z,a,b,c){
      const m=new T.Mesh(new T.SphereGeometry(1,12,9),skin);
      m.scale.set(a,b,c);m.position.set(x*side,y,z);m.castShadow=m.receiveShadow=true;
      foot.add(m);
    }
    part(0,.137,0,.038,.137,.043);part(0,.051,.006,.038,.05,.065);
    part(0,.037,.072,.044,.036,.091);
    for(let i=0;i<5;i++)part(-.032+i*.018,.023,.15-i*.006,.012-.001*i,.017-.0017*i,.027-i*.001);
    return foot;
  });
}
export function init(ctx={},mirrorCopy=false){
  const root=new T.Group();root.name='nana_body';
  const sheet=new T.MeshStandardMaterial({color:0xf1eeee,roughness:.93,vertexColors:true,side:T.DoubleSide});
  sheet.userData.translucency=.22;
  const rough=new T.Group();root.add(rough);
  const simulation=!!ctx.flags?.sim;
  const low=simulation?null:preview(rough,sheet),ankles=simulation?[]:feet(rough);
  let cache,head,disposed=false,closeUp=null,shut=-1;
  // During a catch the hand is recoiling below her jaw. Save and restore the held
  // light, including an unlit torch, when SCARES removes the portrait.
  let torch=null;
  function catchLight(on){
    if(!ctx.hands||!ctx.camera||!ctx.player)return;
    if(!on&&torch){
      ctx.hands.torchPose=torch.previous;ctx.player.torchLevel=torch.level;
      if(torch.light)torch.light.free=torch.free;
      torch.node.removeFromParent();torch=null;
    }
    if(!on)return;
    if(!torch){
      const node=new T.Object3D();node.name='opal_catch_light';
      node.position.set(.122,-.218,.251);node.rotation.set(.45,.272,0,'YXZ');
      ctx.camera.add(node);
      const light=ctx.engine?.torch?.light;
      torch={node,previous:ctx.hands.torchPose,level:ctx.player.torchLevel,light,free:light?.free};
      // Keep the below-chin source independent of the walking beam's
      // automatic adjustment to the distance of the wall behind her.
      if(light)light.free=true;
      ctx.hands.torchPose=node;
    }
    // The same lamp level for all four catches. SCARES locks the camera
    // exposure and cuts to black. If the portrait is held, fade the beam.
    const fall=clamp((closeUp.time-.4)/.16);
    ctx.player.torchLevel=.029*(1-fall*fall*(3-2*fall));
  }
  function caught(kind,t,index){
    if(kind==null){
      if(closeUp&&head){ctx.engine?.removeDynamic?.(head.group);root.add(head.group)}
      catchLight(false);closeUp=null;dirty=true;update(0);return;
    }
    if(!closeUp&&head){
      ctx.scene.add(head.group);
      ctx.engine?.addDynamic?.(head.group,{probe:true,shadow:true,contact:false});
    }
    closeUp={kind:Math.min(3,Math.max(0,kind)),time:t??0,still:t!=null,index};
    dirty=true;update(0);
  }
  function eyes(amount){
    shut=amount<=.002?0:-1;
    return set({lidL:amount,lidR:amount});
  }
  let state='lie',time=0,paused=false,speed=1,history='',dirty=true;
  const s={phase:0,walk:0,stair:0,chair:0,sit:0,reach:0,reveal:0,breath:0,turn:0};
  const marks=Array.from({length:7},()=>new T.Vector3()),bounds=new T.Box3();
  const durations={situp:.9,liedown:.9,reach:.68,lunge:.30,chair_rise:.9,lie_settle:.8,turn_head:.8,look:.65};
  const settings={lidL:.35,lidR:.35,jaw:0,coin1:false,coin2:false};
  let elapsed=0,opts={},pending,until=0,done=Promise.resolve(),cycle=0,remaining=0,tail=0,from,fade=0;
  function finish(){pending?.();pending=null}
  function set(o){Object.assign(opts,o);Object.assign(settings,o);update(0);return api}
  function setPhase(n,p){if(typeof n==='number'){p=n;n=state}
    if(n!==state)play(n,{fade:0});
    remaining=0;return set({progress:p,phase:p});
  }
  function points(){
    const g=isBed(state), c=s.chair*.37, a=s.sit*1.45, z=.39*s.chair;
    marks[0].set(0,1.48-c,.075+s.lean*.36);marks[1].set(0,1.14-c,0);
    marks[2].set(-.2,.88-c,.03+s.reach*.4);marks[3].set(.2,.88-c,.03+s.reach*.4);
    marks[4].set(0,.62-c*.55,.5*z);marks[5].set(-.14,.17,z);marks[6].set(.14,.17,z);
    if(g)for(const pt of marks){
      const d=.83-pt.y;pt.set(pt.x,.16+Math.max(0,-d)*Math.sin(a),d<0?d*Math.cos(a):d);
    }
    root.updateWorldMatrix(true,false);
    for(const pt of marks)pt.applyMatrix4(root.matrixWorld);
    return marks;
  }
  function setPosition(p,y,z){
    if(p?.isVector3){
      root.position.copy(p);
      // The brain always supplies floor contacts, including the upper bedroom.
      if(isBed(state)&&Math.abs(p.y-(ctx.plan?.levels?.upper??2.95))<.05)
        root.position.y+=ctx.plan?.furniture?.find(f=>f.id==='bed')?.h??.62;
    }
    else if(typeof p==='number')root.position.set(p,z,-y);
    else if(p)root.position.set(p[0]??p.x,p[2]??p.z,-(p[1]??p.y));
    return api;
  }
  function setDirection(yaw=0){
    if(Array.isArray(yaw))yaw=PI*.5+Math.atan2(yaw[1],yaw[0]);
    root.rotation.y=yaw;return api;
  }
  function freeze(v=true){if(v&&!paused)tail=.6;paused=!!v;return api}
  function setSpeed(v=1){speed=Math.max(0,v);return api}
  function play(name,o={}){
    if(name==='stairs_up'||name==='stairs_down')o={stairsDir:name==='stairs_up'?1:-1,...o};
    if(typeof name==='object'){o=name;name=o.state??o.pose}
    name=names[name]??name??state;
    if(name!==state||o.restart||o.again||o.from!=null){
      finish();elapsed=0;opts={};dirty=true;
      if(isBed(name)&&!isBed(state)){setPosition(BED);setDirection(PI/2)}
      from={...s};fade=remaining=o.fade??o.blend??(isBed(name)!==isBed(state)?0:.18);
      if(fade&&isBed(name)===isBed(state))cache?.transition(isBed(state));
      else remaining=0;
      state=name;
      until=o.duration??durations[state]??(o.loop===false?1:0);
      done=until>0?new Promise(resolve=>{pending=resolve}):Promise.resolve();
    }
    root.visible=state!=='hidden'&&o.visible!==false;
    if(o.at?.isVector3)setPosition(o.at);
    if(o.pos??o.position)setPosition(o.pos??o.position);
    if(o.yaw!==undefined||o.direction!==undefined)setDirection(o.yaw??o.direction);
    if(o.freeze!==undefined||o.frozen!==undefined)freeze(o.freeze??o.frozen);
    if(o.mps!==undefined)setSpeed(o.mps);
    Object.assign(opts,o);
    update(0);return done;
  }
  function update(dt=0){
    if(paused&&tail>0)tail=Math.max(0,tail-dt);
    // The player can still shut her eyes while Nana's locomotion is frozen.
    const realTime=dt;
    dt=paused?0:dt*(opts.speed??1);
    elapsed+=Math.abs(dt);time+=dt;
    if(pending&&elapsed>=until)finish();
    if(closeUp&&head){
      if(!closeUp.still)closeUp.time+=realTime;
      catchLight(true);
      head.caught(closeUp.kind,closeUp.time,closeUp.index);
    }
    if(shut>=0&&realTime>0){
      shut+=realTime;
      if(shut>.92){
        const f=clamp((shut-.92)/1.26);
        settings.lidL=settings.lidR=.35*f*f*(3-2*f);
        if(f>=1)shut=-1;
      }
    }
    if(!root.visible)return;
    const ground=isBed(state),stairs=state==='stairs';
    const walking=stairs||['walk','rush','walk_jerk'].includes(state);
    const k=clamp(opts.progress??elapsed/(until||1));
    const p=(opts.from??0)+((opts.to??1)-(opts.from??0))*k;
    s.hang=state==='hang';
    s.walk=+walking;s.stair=+stairs;s.stairsDir=opts.stairsDir??(Math.cos(root.rotation.y)<0?1:-1);s.fast=+(state==='rush');s.chair=state==='chair_rise'?1-p:+(state==='chair');
    // Root speed is measured along the sloping path (.25 m going and .184 m rise).
    if(walking)cycle=(cycle+dt*speed/(stairs?.62:state==='rush'?1.4:.84))%1;
    const jerk=state==='walk_jerk'?.058*Math.sin(cycle*PI*4):0;
    s.phase=((opts.phase??cycle)+jerk)*2*PI+PI/2;
    s.turn=opts.turn??(opts.headYaw!=null?opts.headYaw*PI/180:state==='turn_head'?1.14*p:0);
    s.lean=opts.lean??(state==='lunge'?p:state==='look'?p*.46:0);
    s.reach=opts.reach??(state==='reach'?p:0);
    s.sit=opts.sit??(state==='situp'?p:state==='liedown'?1-p:+(state==='sit_bed'));
    s.reveal=opts.reveal??+(state==='uncovered');
    s.breath=opts.breath??(ground&&!s.sit?0:Math.pow(.5+.5*Math.sin(time*2.63),3));
    s.tail=paused ? .009*Math.sin((.6-tail)*10)*tail:0;
    s.settle=state==='lie_settle'?1-p:0;
    s.blend=0;
    if(remaining>0){
      remaining=Math.max(0,remaining-Math.abs(dt));
      const q=remaining/fade;
      s.blend=q*q*(3-2*q);
      for(const key of ['walk','chair','stair','reach','lean','turn','sit'])s[key]+=(Number(from[key]||0)-s[key])*q*q*(3-2*q);
    }
    // The headless story runner asks for sight points and pose state, never vertices.
    if(simulation)return;
    locateStairs(s,root,ctx.plan);
    const key=[state,s.steps?.base,s.steps?.turn,...Object.values(s),settings.lidL,settings.lidR,settings.jaw,settings.gaze,settings.gazeX,settings.gazeY,settings.coin1,settings.coin2].join(',');
    if(!dirty&&history===key)return;
    history=key;dirty=false;
    if(!closeUp)head?.sample(ground,s,settings);
    if(cache){cache.sample(ground,s);return}
    low.bed.mesh.visible=ground;low.up.mesh.visible=!ground;
    (ground?low.bed:low.up).pose(s);
    for(let i=0;i<2;i++){
      const foot=ankles[i],side=i*2-1;
      foot.rotation.set(ground?-PI/2:0,side*.11,ground?side*.22:0,'YXZ');
      const lift=s.walk*Math.max(0,side*Math.cos(s.phase));
      if(ground)foot.position.set(side*.082,.049,.82);
      else foot.position.set(side*.075,lift*(stairs?.17:.041),s.chair*.39+s.walk*side*Math.sin(s.phase)*.16);
    }
  }
  function dispose(){
    if(closeUp)caught(null);
    if(!mirrorCopy)forgetPortrait(ctx);
    disposed=true;finish();ctx.engine?.removeDynamic?.(root);root.removeFromParent();
    const materials=new Set();
    root.traverse(o=>{o.geometry?.dispose();if(o.material)materials.add(o.material)});
    materials.forEach(m=>m.dispose());
  }
  const api={root,object:root,play,setPose:play,update,freeze,setSpeed,setPosition,setDirection,dispose,
    double(){return init(ctx,true)},
    set,setPhase,caught,breathe(breath){opts.breath=clamp(breath);if(!ctx.time)update(0)},face:reveal=>set({reveal}),eyes,
    penny:(i,v)=>set({['coin'+i]:v}),
    lidLoad(i,k){settings['load'+i]=clamp(k)},
    coinAnchor(i){return head?.coinAnchor(i-1)},
    get inCloseUp(){return !!closeUp},
    get points(){return points()},get bounds(){return bounds.setFromPoints(points()).expandByScalar(.13)},
    get visible(){return root.visible},set visible(v){root.visible=!!v},
    get state(){return state},get frozen(){return paused},get speed(){return speed},
    reset(){if(closeUp)caught(null);shut=-1;paused=false;cycle=time=0;speed=1;setPosition(BED);setDirection(PI/2);
      Object.assign(settings,{lidL:.35,lidR:.35,jaw:0,coin1:false,coin2:false});
      play('lie',{restart:true,fade:0})}};
  setPosition(BED);setDirection(PI/2);update(0);
  ctx.scene?.add(root);ctx.engine?.addDynamic?.(root,{probe:true,contact:true,shadow:true});
  api.ready=typeof document==='undefined'||ctx.flags?.sim?Promise.resolve():loadCloth().then(result=>{
    if(disposed)return;
    cache=result;rough.visible=false;root.add(cache.group);dirty=true;update(0);
  }).catch(e=>console.warn('Nana cloth cache unavailable',e));
  if(!mirrorCopy&&typeof document!=='undefined'&&!ctx.flags?.sim)api.ready=Promise.all([api.ready,
    warmPortrait(ctx,root).catch(e=>console.warn('Mirror portrait preload unavailable',e)),
    buildHead(ctx).then(result=>{
    if(disposed)return;
    head=result;root.add(head.group);
    if(closeUp){ctx.scene.add(head.group);ctx.engine?.addDynamic?.(head.group,{probe:true,shadow:true})}
    dirty=true;update(0);
  }).catch(e=>console.warn('Nana portrait unavailable',e))]);
  return api;
}
export default init;
