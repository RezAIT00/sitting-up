import * as T from 'three';
import {init} from '../../game/src/nana/body_player.js';
import {init as nana} from '../../game/src/nana/body.js';
import {readFile,writeFile} from 'node:fs/promises';
globalThis.document={};T.TextureLoader.prototype.loadAsync=async function(url){return new T.Texture()};
globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const plan=JSON.parse(await readFile('game/plan.json','utf8')),P=(x,y,z)=>new T.Vector3(x,z,-y);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,1.6,.03,100);scene.add(camera);
camera.position.copy(P(.754,2.312,3.968));camera.rotation.set(-74*Math.PI/180,103*Math.PI/180,0,'YXZ');
const ctx={scene,camera,plan,P,player:{eye:camera.position,torchOn:false,torchLevel:1},flags:{},
  events:{on(){}},engine:{addDynamic(){},removeDynamic(){}},objects:{get(){}}};
const b=ctx.body=nana(ctx);await b.ready;b.play('lie',{pos:P(1.37,2.35,2.95),yaw:Math.PI/2,fade:0});b.face(1);b.eyes(0);b.update(0);ctx.time={now:1};
const {handsModel}=await import('../../game/src/nana/body-grips.js');
const {poses}=await handsModel();
const store=[];
async function save(key,g,mat){
 const p=g.attributes.position.clone();if(mat)p.applyMatrix4(mat);
 const f=Uint32Array.from(g.index.array);
 await writeFile('tmp/nana/'+key+'_v.dat',Buffer.from(p.array.buffer));
 await writeFile('tmp/nana/'+key+'_f.dat',Buffer.from(f.buffer));store.push(key)
}
b.face(0);b.update(0);scene.updateMatrixWorld(true);
const sheet=b.root.getObjectByName('opal_coverlet');
await save('bed',sheet.geometry);
b.face(1);b.eyes(0);b.update(0);
for(let jaw of [0,1]){
 b.set({jaw});b.update(0);scene.updateMatrixWorld(true);
 const mask=b.root.getObjectByName('opal_face');
 const local=sheet.matrixWorld.clone().invert().multiply(mask.matrixWorld);
 await save('face'+jaw,mask.geometry,local);
}
await save('palm',poses.open.g);
const hand=b.root.getObjectByName('opal_hand_R');
await save('hand',hand.geometry,sheet.matrixWorld.clone().invert().multiply(hand.matrixWorld));
await writeFile('tmp/nana/handoff.json',JSON.stringify(store));
