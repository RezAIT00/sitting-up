import * as T from 'three';
import {bareFeet} from '../../game/src/nana/body-feet.js';
import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const data=await readFile('game/assets/nana/feet.bin'),skin=new T.Texture();
const models=bareFeet(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),skin);
const parts=[];
for(const [i,m] of models.entries()){
  m.position.x=i?.074:-.074;m.updateMatrixWorld();
  const sole=m.geometry.getAttribute('position'),original=sole.array.slice();
  const nails=m.getObjectByName('opal_nails');
  const before=nails.geometry.attributes.position.array.slice();
  const tint=nails.geometry.attributes.color.array.slice();
  m.userData.setHem(true);
  const tips=nails.geometry.attributes.position;
  for(let j=0;j<5;j++){
    const end=(j*17+16)*19+9;
    let tip=0;
    for(let k=0;k<sole.count;k++)if(Math.abs(sole.getX(k)-tips.getX(end))<.006)tip=Math.max(tip,sole.getZ(k));
    const extension=tips.getZ(end)-tip;
    assert(extension>=.004&&extension<.006,m.name+' toe '+j+' '+extension);
  }
  assert(nails&&nails.geometry.getAttribute('position').count===5*19*17);
  m.traverse(o=>{
    const g=o.geometry,uv=g.getAttribute('uv'),pos=g.getAttribute('position');
    assert(pos.array.every(Number.isFinite));
    assert(uv.array.every(a=>a>=0&&a<=1));
    const b=new T.Box3().setFromBufferAttribute(pos);
    if(o===m)assert(b.min.y>=0&&b.min.y<.0001);
    else assert(b.min.y>.007&&b.max.y<.04);
    if(process.argv.includes('--dump'))parts.push({p:[...pos.clone().applyMatrix4(o.matrixWorld).array],uv:[...uv.array],f:[...g.index.array],c:[...g.attributes.color.array]});
  });
  m.userData.setHem(false);assert.deepEqual(sole.array,original);
  assert.deepEqual(tips.array,before);
  assert.deepEqual(nails.geometry.attributes.color.array,tint);
}
if(parts.length)await writeFile('tmp/nana/toes.json',JSON.stringify(parts));
console.log('Both bare feet, nail plates, UV bounds, sole level and reversible hem pose passed.');
