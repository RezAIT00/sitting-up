import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {locateStairs,stairFoot} from '../../game/src/nana/body-step.js';
const plan=JSON.parse(await readFile('game/plan.json','utf8'));
let count=0;
for(const a of plan.stairs)for(const dir of [1,-1]){
  const h=(a.z1-a.z0)/a.risers;
  const s={stair:1,stairsDir:dir};
  const root={position:{x:6.5},rotation:{y:dir>0?Math.PI:0}};
  let worst=0,drift=0;
  const held=new Map();
  for(let i=0;i<=(a.risers+1)*100;i++){
    const k=(dir>0?i:(a.risers+1)*100-i)/100-.5;
    if(k<-.32||k>a.risers+.61)continue;
    const fy=a.y_bottom+(k-1)*a.going;
    const f=k-Math.floor(k),u=Math.max(0,(f-.35)/.65);
    const level=Math.floor(k)+f*.45+.55*u*u*(3-2*u);
    root.position.z=-fy;
    root.position.y=a.z0+h*Math.max(0,Math.min(a.risers,level));
    locateStairs(s,root,plan);
    assert.equal(s.steps?.id,a.id);
    for(const side of [-1,1]){
      const [x,y,z,angle,yaw]=stairFoot(s.steps,side);
      assert([x,y,z,angle,yaw].every(Number.isFinite));
      const planted=(s.steps.index%2===0)===(side>0);
      const position=fy+dir*z;
      if(planted){
        const key=s.steps.index;
        if(!held.has(key))held.set(key,position);
        drift=Math.max(drift,Math.abs(held.get(key)-position));
      }
      for(const p of [-.054,.01,.095,.175]){
        const at=position+dir*p*Math.cos(angle);
        const tread=Math.max(0,Math.min(a.risers,Math.floor((at-a.y_bottom)/a.going)+1));
        const gap=y+root.position.y-p*Math.sin(angle)-a.z0-h*tread;
        if(planted)assert(Math.abs(gap)<.0001);
        worst=Math.min(worst,gap);
        count++;
      }
    }
  }
  console.log(a.id,dir,'max drift mm',drift*1000,'worst penetration mm',worst*1000);
  assert(drift<.001&&worst>-.001);
}
console.log(count,'floor checks');

