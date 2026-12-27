import * as T from 'three';
import {makeHead} from '../../game/src/nana/body-head.js';
import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
T.TextureLoader.prototype.loadAsync=async()=>new T.Texture();
globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const q=await makeHead(),surface=q.group.getObjectByName('opal_face').geometry;
const config={sit:0,turn:0,reveal:1},buf=[];
const full=surface.clone(),current=surface.attributes.normal.array;
let maxNormalError=0;
const samples=[{lidL:.75,lidR:.78,jaw:0},{lidL:.05,lidR:.25,jaw:0},{lidL:0,lidR:0,jaw:0,load1:.66},
 {lidL:.6,lidR:0,jaw:.28,coin1:true},{lidL:.7,lidR:.93,jaw:.84},{lidL:1,lidR:.72,jaw:.04,smile:1},
 {lidL:.08,lidR:.67,jaw:.04,smile:1},{lidL:.42,lidR:.59,jaw:0}];
for(const state of samples){
  q.sample(true,config,state);
  full.attributes.position.copy(surface.attributes.position);
  full.computeVertexNormals();
  const expected=full.attributes.normal.array;
  for(let i=0;i<expected.length;i++)maxNormalError=Math.max(maxNormalError,Math.abs(current[i]-expected[i]));
  for(const a of ['position','normal'])buf.push(Buffer.from(surface.attributes[a].array.slice().buffer));
}
console.log('Largest difference from full normal recomputation',maxNormalError);
assert(maxNormalError<.0002);full.dispose();
const dump=Buffer.concat(buf),path='tmp/nana/baseline_f32.bin';
if(process.argv.includes('--save'))await writeFile(path,dump);
else if(process.argv.includes('--check')){
  const ref=new Float32Array((await readFile(path)).buffer),data=new Float32Array(dump.buffer);
  let dp=0,dn=0;
  for(let i=0;i<data.length;i++){
    const x=Math.abs(data[i]-ref[i]);
    if(Math.floor(i/surface.attributes.position.array.length)%2===1)dn=Math.max(dn,x);
    else dp=Math.max(dp,x);
  }
  console.log('Max vertex error (mm), normal component error',dp*1000,dn);
  assert(dp<.000001&&dn<.0002);
}
const n=process.argv.includes('--save')?36:120;
for(const key of ['lids','load','jaw']){
  const dt=[];
  for(let i=0;i<n+5;i++){
    const t=((i*37)%127)/127;
    const cfg=key==='lids'?{lidL:1-t,lidR:1-t,jaw:0}:key==='load'?{lidL:0,lidR:0,jaw:0,load1:t}:{lidL:.79,lidR:.81,jaw:t};
    const a=performance.now();q.sample(true,config,cfg);
    if(i>=5)dt.push(performance.now()-a);
  }
  dt.sort((a,b)=>a-b);
  console.log(key,'median and 95th percentile in milliseconds',dt[n>>1].toFixed(3),dt[Math.floor(n*.95)].toFixed(3));
}
