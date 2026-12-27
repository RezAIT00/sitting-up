import * as T from 'three';
import {init} from '../../game/src/nana/body.js';
import {readFile,writeFile} from 'node:fs/promises';
T.TextureLoader.prototype.loadAsync=async url=>{const m=new T.Texture();m.name=new URL(url).pathname.split('/').pop();return m};
globalThis.document={};globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const scene=new T.Scene(),plan=JSON.parse(await readFile('game/plan.json','utf8')),camera=new T.PerspectiveCamera(60,1.5,.003,300);
const ctx={scene,plan,camera,player:{eye:camera.position},P:(x,y,z)=>new T.Vector3(x,z,-y),engine:{addDynamic(){}},flags:{},time:{now:0}};
const b=init(ctx);await b.ready;ctx.body=b;
const opt=process.argv[2],variant=+process.argv[3]||0;
if(opt==='press'){
  b.visible=false;
  const {init}=await import('../../game/src/nana/body_cloth.js'),o=await init(ctx);await o.ready;
  o.cover('bath',1);o.pressPose('bath',{press:1,mouth:variant});o.update(0);
}else if(opt==='stand'){
  b.play('stand',{at:ctx.P(1.25,.895,2.95),yaw:Math.PI*.5+variant,fade:0,breath:+process.argv[4]||0})
}else if(opt==='face'){
  b.face(1);b.eyes(variant);b.set({jaw:+process.argv[4]||0});
}else if(opt==='caught'){
  camera.position.copy(ctx.P(.95,2.36,4));camera.lookAt(ctx.P(.72,2.35,3.8));camera.updateMatrixWorld();
  b.visible=false;b.caught(variant,.22,variant);b.update(0)
}else{
  b.setPhase('situp',variant);b.set({turn:+process.argv[4]||0})
}
scene.updateMatrixWorld();
const out=[],meta=[];
scene.traverseVisible(o=>{
 if(!o.isMesh)return;
 const a=o.geometry.attributes,p=a.position.clone().applyMatrix4(o.matrixWorld),n=p.count,m=o.material;
 const c=m.color,ix=o.geometry.index.array,idx=new Uint32Array(ix);
 const vec=[p.array,idx,a.color?.array??new Float32Array(n*3).fill(1),a.uv?.array??new Float32Array(n*2)];
 meta.push({name:o.name,n,k:idx.length,c:c.toArray(),map:m.map?.name??'',cut:m.alphaTest,rough:m.roughness,metal:m.metalness});
 out.push(...vec.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength)));
 if(m.map?.isDataTexture){
   const {width,height,data}=m.map.image;
   meta.at(-1).raw=[width,height];out.push(Buffer.from(data));
 }
});
await writeFile('tmp/nana/'+opt+'.mesh',Buffer.concat(out));await writeFile('tmp/nana/'+opt+'.manifest',JSON.stringify(meta));
console.log(opt,meta.length);
