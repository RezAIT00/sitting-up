// Check bed clearance against UP's actual pressed linen on a two millimetre grid.
import {MeshoptDecoder as decoder} from '../../game/vendor/three/jsm/libs/meshopt_decoder.module.js';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {clearPillow} from '../../game/src/nana/body-contact.js';
const file=readFileSync(process.argv[2]??'game/assets/rooms/nana.glb');
const end=20+file.readUInt32LE(12),doc=JSON.parse(file.toString('utf8',20,end));
await decoder.ready;
// The pillow trim can be folded into the same draw as the pillowcase.
const surfaces=(name,filter)=>doc.nodes.filter(n=>n.name===name).flatMap(n=>
  doc.meshes[n.mesh].primitives.filter(filter).map(p=>({n,p})));
const mattress=surfaces('st_nana',p=>doc.materials[p.material].name==='up_washed_thin');
const pillowcase=surfaces('dy_bed_hollow',()=>true);
assert(mattress.length&&pillowcase.length,'Find both the sheet and the hollow in this bedroom');
const linen=[...mattress,...pillowcase];
function unpack(id,Type,channels){
  const a=doc.accessors[id],view=doc.bufferViews[a.bufferView],c=view.extensions.EXT_meshopt_compression;
  const out=new Uint8Array(view.byteLength),start=end+8+(c.byteOffset??0);
  decoder.decodeGltfBuffer(out,c.count,c.byteStride,file.subarray(start,start+c.byteLength),c.mode,c.filter);
  return new Type(out.buffer,a.byteOffset??0,a.count*channels);
}

const W=550,H=870;
const upper=new Float32Array(W*H),lower=new Float32Array(W*H);
upper.fill(-Infinity);
function raster(x,y,z,a,b,c,room){
  const x0=(x[a]+.55)*500,x1=(x[b]+.55)*500,x2=(x[c]+.55)*500;
  const z0=(z[a]+.915)*500,z1=(z[b]+.915)*500,z2=(z[c]+.915)*500;
  if(!room&&Math.min(y[a],y[b],y[c])>.155)return;
  const det=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0);
  if(Math.abs(det)<1e-8)return;
  const left=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),right=Math.min(W-1,Math.floor(Math.max(x0,x1,x2)));
  const top=Math.max(0,Math.ceil(Math.min(z0,z1,z2))),bottom=Math.min(H-1,Math.floor(Math.max(z0,z1,z2)));
  for(let j=top;j<=bottom;j++)for(let i=left;i<=right;i++){
    const f=((i-x0)*(z2-z0)-(j-z0)*(x2-x0))/det;
    const g=((j-z0)*(x1-x0)-(i-x0)*(z1-z0))/det;
    if(f<0||g<0||f+g>1)continue;
    const h=y[a]+f*(y[b]-y[a])+g*(y[c]-y[a]),k=i+j*W;
    if(room)upper[k]=Math.max(upper[k],h);
    else lower[k]=Math.min(lower[k],h);
  }
}
for(const {n,p} of linen){
  const indices=unpack(p.indices,doc.accessors[p.indices].componentType===5123?Uint16Array:Uint32Array,1);
  const pos=unpack(p.attributes.POSITION,Float32Array,3),[dx,dy,dz]=n.translation??[0,0,0];
  const x=[],y=[],z=[];
  for(let i=0;i<pos.length;i+=3){x.push(-pos[i+2]-dz-2.35);y.push(pos[i+1]+dy-3.57);z.push(pos[i]+dx-1.37)}
  for(let i=0;i<indices.length;i+=3)raster(x,y,z,indices[i],indices[i+1],indices[i+2],true);
}
const b=gunzipSync(readFileSync('game/assets/nana/bed.bin'));
const w=b.readUInt16LE(0),h=b.readUInt16LE(2),count=b.readUInt16LE(4),n=w*h;
const p=new Int16Array(b.buffer,b.byteOffset+8,4*n*count);
const coords=Array.from({length:3},()=>new Float32Array(n));
let min=Infinity,worst,pillow=Infinity;
const steps=4;
for(let t=0;t<=(count-1)*steps;t++){
  const f=Math.ceil(t/steps);
  lower.fill(Infinity);
  for(let d=0;d<3;d++)for(let i=0;i<n;i++)coords[d][i]+=p[f*4*n+d*n+i]/(f?2e4*steps:2e4);
  const raised=coords[1].map((y,i)=>clearPillow(coords[0][i],y,coords[2][i]));
  const sample=[coords[0],raised,coords[2]];
  for(let j=0;j<h-1;j++)for(let i=0;i<w-1;i++){
    const k=i+j*w;
    raster(...sample,k,k+w,k+1,false);raster(...sample,k+1,k+w,k+w+1,false);
  }
  let pixels=0;
  for(let i=0;i<upper.length;i++)if(Number.isFinite(lower[i]-upper[i])){
    pixels++;
    if(upper[i]>.026)pillow=Math.min(pillow,lower[i]-upper[i]);
    if(lower[i]-upper[i]<min){
      min=lower[i]-upper[i];
      worst=[t/steps,i%W/500-.55,lower[i],Math.floor(i/W)/500-.915];
    }
  }
  assert(pixels>10000,'No contact region in bed frame '+f);
}
console.log('Closest point [sample,x,y,z]',worst);
console.log((count-1)*steps+1,'samples. Minimum clearance (mm)',(1000*min).toFixed(2));
console.log('Pillow clearance (mm)',(pillow*1000).toFixed(2));
assert(Number.isFinite(pillow),'No pillow surface');
assert(min>0,'Pressed linen comes through moving cloth');
