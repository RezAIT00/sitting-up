// Read packed geometry exactly as it is stored, without loading textures.
import fs from 'node:fs';
import { MeshoptDecoder as decoder } from '../../game/vendor/three/jsm/libs/meshopt_decoder.module.js';
await decoder.ready;
const dir = new URL('../../game/assets/rooms/',import.meta.url);
const manifest = JSON.parse(fs.readFileSync(new URL(process.argv.includes('--new')?'index_new.json':'index.json',dir),'utf8'));
export function decode(room, pick = () => true) {
  const data=fs.readFileSync(new URL(manifest[room].file,dir));
  const N=data.readUInt32LE(12), g=JSON.parse(data.subarray(20,N+20));
  const cache = new Map();
  function accessor(id,position){
    const a=g.accessors[id],v=g.bufferViews[a.bufferView],m=v.extensions?.EXT_meshopt_compression;
    let buf=cache.get(a.bufferView);
    if(!buf){
      if (m) {
        const at=N+28+(m.byteOffset||0);
        buf=Buffer.alloc(m.count*m.byteStride);
        decoder.decodeGltfBuffer(buf,m.count,m.byteStride,data.subarray(at,at+m.byteLength),m.mode,m.filter);
      }else buf=data.subarray(N+28+(v.byteOffset||0));
      cache.set(a.bufferView,buf);
    }
    const arr=position ? new Float32Array(3*a.count) : new Uint32Array(a.count);
    if(position && a.componentType!==5126) throw new Error('Expected unscaled float coordinates');
    const stride = v.byteStride || m?.byteStride || (position ? 12 : (a.componentType===5123?2:4));
    for(let j=0; j<a.count; ++j) {
      const o=(a.byteOffset||0)+j*stride;
      if(position) for(let k=0;k<3;k++) arr[j*3+k]=buf.readFloatLE(o+k*4);
      else arr[j]=a.componentType===5123?buf.readUInt16LE(o):buf.readUInt32LE(o);
    }
    return arr;
  }
  return g.nodes.flatMap(n=>n.mesh==null || !pick(n)?[]:g.meshes[n.mesh].primitives.map(q=>({
    object:n.name,name:g.materials[q.material].name, pos:accessor(q.attributes.POSITION,true), ix:accessor(q.indices,false)
  })));
}
