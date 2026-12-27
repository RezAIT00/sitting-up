import * as T from 'three';
import {makeHead} from '../../game/src/nana/body-head.js';
import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
T.TextureLoader.prototype.loadAsync=async url=>{assert((await readFile(new URL(url))).length);const t=new T.Texture();t.name=url.split('/').pop();return t};
globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const q=await makeHead();await q.dress();
q.sample(true,{sit:1,turn:0,reveal:1},{lidL:.91,lidR:.94,jaw:0});
q.group.updateMatrixWorld(true);
const o=q.group.getObjectByName('opal_gown');
assert(o&&o.visible&&!q.group.getObjectByName('opal_nightdress').visible);
const rings=[],hands=[],parts=[];
o.traverseVisible(m=>{
  if(!m.isMesh)return;
  const p=m.geometry.attributes.position.clone().applyMatrix4(m.matrixWorld);
  assert(p.array.every(Number.isFinite));
  const box=new T.Box3().setFromBufferAttribute(p);
  if(m.name.includes('wedding'))rings.push(m);
  if(m.name.startsWith('opal_hand_'))hands.push(m);
  if(m.name.includes('hand')||m.name.includes('lawn')||m.name.includes('sleeve'))console.log(m.name,box.min.toArray().map(a=>a.toFixed(3)),box.max.toArray().map(a=>a.toFixed(3)));
  if(process.argv.includes('--dump'))parts.push({p:[...p.array],f:[...m.geometry.index.array],uv:[...m.geometry.attributes.uv.array],map:m.material.map?.name});
});
assert.equal(hands.length,2);assert.equal(rings.length,1);assert.equal(rings[0].parent.name,'opal_hand_R');
if(parts.length)await writeFile('tmp/nana/dress.json',JSON.stringify(parts));
console.log('Portrait, two sleeve cuffs, both hands, ring on her right.');

