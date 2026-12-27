import fs from 'node:fs';
import { MeshoptDecoder } from '../../game/vendor/three/jsm/libs/meshopt_decoder.module.js';
await MeshoptDecoder.ready;
for (const room of ['hall','kitchen','living']){
 const dir=new URL('../../game/assets/rooms/',import.meta.url);
 const index=JSON.parse(fs.readFileSync(new URL(process.argv.includes('--new')?'index_new.json':'index.json',dir),'utf8'));
 const data=fs.readFileSync(new URL(index[room].file,dir));
 const N=data.readUInt32LE(12), g=JSON.parse(data.subarray(20,N+20));
 function read(i,component=1){
  const a=g.accessors[i],v=g.bufferViews[a.bufferView],m=v.extensions?.EXT_meshopt_compression;
  let buf;
  if (m) {
   const at=N+28+(m.byteOffset||0);
   buf=Buffer.alloc(m.count*m.byteStride);
   MeshoptDecoder.decodeGltfBuffer(buf,m.count,m.byteStride,data.subarray(at,at+m.byteLength),m.mode,m.filter);
  }else buf=data.subarray(N+28+(v.byteOffset||0));
  return Array.from({length:a.count},(_,j)=>buf.readFloatLE((a.byteOffset||0)+j*(v.byteStride||m?.byteStride||(a.type==='VEC3'?12:8))+component*4));
 }
 if(room==='kitchen'){
   // Clip the condolence card in its own coordinates. Packing the printed face
   // and the paper stock at the same depth caused a blank card in the old mesh.
   const node=g.nodes.find(n=>n.name==='st_kitchen');
   const offset={down_paper_thin:[],down_parcel_thin:[]};
   for(const p of g.meshes[node.mesh].primitives){
      const key=g.materials[p.material].name;
      if(!(key in offset))continue;
      const [gx,gy,gz]=[0,1,2].map(axis=>read(p.attributes.POSITION,axis));
      for(let i=0;i<gx.length;i++){
        const x=gx[i]-2.689, y=-gz[i]-7.122, z=gy[i]-.8235;
        const a=x*Math.cos(.622)+y*Math.sin(.622);
        const b=-x*Math.sin(.622)+y*Math.cos(.622)+.0379;
        const height=b*Math.sin(.54)+z*Math.cos(.54);
        const depth=b*Math.cos(.54)-z*Math.sin(.54);
        if(Math.abs(Math.abs(a)-.081)<.003 && Math.abs(Math.abs(height)-.074)<.003 && Math.abs(depth)<.004)offset[key].push([a,height,depth]);
      }
   }
   const print=offset.down_parcel_thin;
   // The *other* folded leaf also ends within 1 mm of the top two
   // corners. Test within half the packed grid diagonal of the authored
   // front surface, in all three axes. This retains duplicate rim vertices.
   const rim=offset.down_paper_thin.filter(([x,z,y])=>
      Math.hypot(Math.abs(x)-.081,Math.abs(z)-.074,y+.00095) < .00034);
   const gap=Math.max(...print.map(p=>Math.min(...rim.map(q=>Math.hypot(...p.map((x,i)=>x-q[i]))))));
   console.log('printed sympathy card',print.length,'corners, maximum mismatch to card edges (mm)',Number((gap*1000).toFixed(3)));
   // Each printed corner meets two stock edges. The previous covered print
   // had a third paper vertex per corner. Allow one packed grid step per axis.
   const quantization=Math.hypot(2**-12,2**-11,2**-14);
   if(print.length!==4 || (process.argv.includes('--new') && (rim.length!==8 || gap>quantization)))process.exitCode=1;
 }
 for (let n of g.nodes.filter(n=>/^dy_photo_p|^dy_card$/.test(n.name))) for (let p of g.meshes[n.mesh].primitives){
   if (!/^(photo_p|card$)/.test(g.materials[p.material].name))continue;
   let y=read(p.attributes.POSITION), v=read(p.attributes.TEXCOORD_0);
   const top=v[y.indexOf(Math.max(...y))],bottom=v[y.indexOf(Math.min(...y))];
   console.log(n.name,'top',top,'bottom',bottom);if(top>bottom) process.exitCode=1;
 }
}
