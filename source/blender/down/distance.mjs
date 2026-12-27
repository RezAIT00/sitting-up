// Read-only offline test for a second index stream at the reflection / shadow passes.
// Never touches the published geometry, engine code or scene sources.
import { decode } from './room_mesh.mjs';
import { MeshoptSimplifier as reduce } from '../../game/vendor/three/jsm/libs/meshopt_simplifier.module.js';
await reduce.ready;
function simplify(room,groups,err,ratio,shadow=false){
  let total=0, low=0, keep=0, elapsed=0,max=0;
  const flags=['ErrorAbsolute','Permissive','Sparse','Prune'];
  for (const {object,name,pos,ix} of groups){
    if(!name?.startsWith('down_'))continue;
    total+=ix.length/3;
    if(ix.length<400*3||/mirror|door|decal|glass|plastic|_cut|screen|_thin/.test(name)||/dy_clock|dy_photo|dy_card/.test(object)){
      low+=ix.length/3;keep+=ix.length/3;continue;
    }
    const t=performance.now();
    let I=ix;
    if(shadow) {
      const remap=reduce.generatePositionRemap(pos,3);
      I=ix.map(i=>remap[i]);
    }
    const [out,error]=reduce.simplify(I,pos,3,Math.floor(ix.length*ratio/3)*3,err,flags);
    if (error>err+1e-6)throw new Error('Excess error');
    const time=performance.now()-t;
    low+=out.length/3;elapsed+=time;max=Math.max(max,time);
  }
  console.log(room,Math.round(err*1000)+'mm',shadow?'weld':'raw ',total,'to',low,Math.round(100*(1-low/total))+'% saved,',keep,'untouched,',Math.round(elapsed)+' ms;',max.toFixed(1)+' worst');
}
for(const room of ['hall','living','kitchen']){
  const groups=decode(room);
  for(const [err,ratio] of [[.002,.38],[.006,.20],[.014,.15]]) {
    simplify(room,groups,err,ratio);
    simplify(room,groups,err,ratio,true);
  }
}
