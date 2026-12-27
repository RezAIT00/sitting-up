// Replay the standing bake on a flat path at the distances used by brain.js.
// Measure in world coordinates, including all swinging sole vertices.
import * as T from 'three';
import {loadCloth} from '../../game/src/nana/body-cache.js';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
T.TextureLoader.prototype.loadAsync=async()=>new T.Texture();
globalThis.fetch=async u=>new Response(await readFile(process.argv.includes('--draft')&&u.toString().endsWith('upright.bin')?'tmp/nana/upright.bin':new URL(u)),{status:200});
const {group,sample}=await loadCloth();
const [linen,,...feet]=group.children;
const state={turn:0,lean:0,tail:0,reveal:0,blend:0,settle:0,breath:0,walk:1,chair:0,reach:0,stair:0,stairsDir:1,hang:false};
for(const fast of [0,1]){
  const peak=[0,0],plant=[null,null],length=fast?1.4:.84;
  let drift=0,contact=0,ground=1,hemGap=0;
  for(let k=0;k<=240;k++){
    const phase=k/120;
    sample(false,{...state,phase:phase*2*Math.PI+Math.PI/2,fast});
    group.position.z=phase*length;
    group.updateMatrixWorld(true);
    const v=linen.geometry.attributes.position;
    let gap=10;
    for(let i=0;i<v.count;i++)gap=Math.min(gap,v.getY(i));
    hemGap=Math.max(hemGap,gap);ground=Math.min(gap,ground);
    for(const [i,foot] of feet.entries()){
      const a=foot.geometry.attributes.position,e=foot.matrixWorld.elements;
      let floor=Infinity;
      for(let j=0;j<a.count;j++)floor=Math.min(floor,e[1]*a.getX(j)+e[5]*a.getY(j)+e[9]*a.getZ(j)+e[13]);
      peak[i]=Math.max(peak[i],floor);ground=Math.min(ground,floor);
      if((k+(i?0:60))%120<=60){
        const here=new T.Vector3().setFromMatrixPosition(foot.matrixWorld);
        plant[i]??=here;
        drift=Math.max(drift,here.distanceTo(plant[i]));
        contact=Math.max(contact,Math.abs(floor));
      }else plant[i]=null;
    }
  }
  const mm=x=>+(x*1e3).toFixed(3);
  console.log(fast?'rush':'walk','drift, support, floor, hem gap, sole lift in mm',...[drift,contact,ground,hemGap,...peak].map(mm));
  assert(drift<.00001&&contact<.0001&&ground>=-.0001);
  assert(hemGap<.006);
  if(!fast)assert(peak[0]<.013&&peak[1]>.049);
}

import {locateStairs} from '../../game/src/nana/body-step.js';
const plan=JSON.parse(await readFile('game/plan.json','utf8'));
const trim=linen.getObjectByName('drawn_work');
for(const a of plan.stairs)for(const dir of [-1,1]){
  const h=(a.z1-a.z0)/a.risers;
  const root={position:{x:(a.x[0]+a.x[1])/2},rotation:{y:dir>0?Math.PI:0}};
  const step={...state,fast:0,stair:1,stairsDir:dir};
  const parts=[...feet,linen,trim],worst=parts.map(()=>Infinity);
  for(let i=0;i<=96;i++){
    const k=i/16+1.5;
    const f=k-Math.floor(k),u=Math.max(0,(f-.35)/.65);
    root.position.z=-(a.y_bottom+(k-1)*a.going);
    root.position.y=a.z0+h*(Math.floor(k)+f*.45+.55*u*u*(3-2*u));
    locateStairs(step,root,plan);
    assert.equal(step.steps?.id,a.id);
    sample(false,step);
    group.position.z=0;group.updateMatrixWorld(true);
    for(const [index,mesh] of parts.entries()){
      const p=mesh.geometry.attributes.position,e=mesh.matrixWorld.elements;
      for(let j=0;j<p.count;j++){
        const x=p.getX(j),y=p.getY(j),z=p.getZ(j);
        const Y=e[1]*x+e[5]*y+e[9]*z+e[13];
        const Z=e[2]*x+e[6]*y+e[10]*z+e[14];
        const t=Math.min(a.risers,Math.max(0,Math.floor(k+dir*Z/a.going)));
        const clearance=root.position.y-a.z0+Y-t*h;
        worst[index]=Math.min(worst[index],clearance);
      }
    }
  }
  console.log(a.id,dir,'smallest vertical gaps for both feet, sheet and trim (mm)',worst.map(x=>+(x*1000).toFixed(3)));
  assert(worst.every(x=>x>=-.0001));
}

// Compare partial mouth updates with a fresh sample of the same pose.
// Catch any rows lost from the update window in the higher density grid.
const basePose={...state,walk:0,fast:0,phase:0,turn:0,stairsDir:-1};
const channel=linen.geometry.getAttribute('cottonTransmission');
for(const angle of [-1.06,0,1.18]){
  sample(false,{...basePose,turn:angle});
  const p=linen.geometry.getAttribute('position'),rest=p.array.slice();
  sample(false,{...basePose,turn:angle,breath:1});
  const pulled=p.array.slice();
  sample(false,{...basePose,turn:angle+.001});
  sample(false,{...basePose,turn:angle,breath:1});
  let missed=0,travel=0;
  for(let j=0;j<p.count;j++){
    let r=0;
    for(let u=0;u<3;u++){
      const k=j*3+u;
      missed=Math.max(missed,Math.abs(p.array[k]-pulled[k]));
      r+=(rest[k]-p.array[k])**2;
    }
    travel=Math.max(travel,Math.sqrt(r));
  }
  console.log('turn rad',angle,'lip travel, partial update error (mm)',(travel*1e3).toFixed(3),(missed*1e3).toFixed(3));
  assert(travel>.019&&travel<.033&&missed<.0004);
}
if(channel){
  let low=1,high=0;
  for(const v of channel.array){low=Math.min(low,v);high=Math.max(high,v)}
  console.log('transmission range',low,high);
  assert(low===0&&high>.97&&high<=1);
}

