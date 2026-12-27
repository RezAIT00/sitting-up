// Exercise the production actor loader and the real SCARES portrait path.
import * as T from 'three';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {init} from '../../game/src/nana/body.js';
import {makeProps} from '../../game/src/scares/props.js';
import beats from '../../game/src/scares/beats.js';
globalThis.document={};
let reads=0;
T.TextureLoader.prototype.loadAsync=async url=>{reads++;await readFile(new URL(url));return new T.Texture()};
globalThis.fetch=async url=>{reads++;return new Response(await readFile(new URL(url)),{status:200})};
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,16/9,.015,120),holder=new T.Group();
scene.add(camera);camera.add(holder);
const light={free:false};
const ctx={camera,scene,flags:{},player:{torchLevel:.431},hands:{torchPose:holder},
  scares:{beats},engine:{torch:{light},addDynamic(o){if(!o.parent)scene.add(o)},removeDynamic(o){o.removeFromParent()}}};
ctx.body=init(ctx);
await ctx.body.ready;
const warm=scene.getObjectByName('opal_standby');
assert(warm&&!warm.visible&&warm.getObjectByName('opal_gown'));
const geometry=new Set(),materials=new Set();
warm.traverse(o=>{if(o.isMesh){geometry.add(o.geometry);materials.add(o.material)}});
assert(geometry.size>=60);
const loaded=reads;
const props=makeProps(ctx,{});
let first;
for(let i=0;i<3;i++){
  const t=performance.now(),p=props.portrait();
  await p.ready;
  if(first)assert.equal(p.head,first);
  first=p.head;
  assert(!p.cage.visible);
  p.place(new T.Vector3(6.48,1.43,-.72));p.yaw=.1;p.look.smile=.3;p.update();
  const time=performance.now()-t;
  let used=0;
  p.cage.traverse(m=>{
    if(m.isMesh){
      assert(geometry.has(m.geometry)&&materials.has(m.material),m.name);
      assert(m.geometry.attributes.position.array.every(Number.isFinite));
      used++;
    }
  });
  assert(used>=60&&reads===loaded);
  console.log('Attempt',i+1,'reused',used,'meshes, no asset loads, first pose',time.toFixed(2),'ms');
  p.dispose();
}
const main=ctx.body.root.getObjectByName('opal_face').material;
const original=main.color.clone();
for(const t of [0,.157,.399,.45,.561]){
  ctx.body.caught(0,t);ctx.body.update(0);
  assert(light.free&&ctx.hands.torchPose!==holder);
  assert(main.color.equals(original));
  const ev=Math.log2(ctx.player.torchLevel/.029)+beats.caught.faceEv;
  if(t<.4)assert(Math.abs(ev-3.5)<1e-5);
  if(t>.55)assert(ctx.player.torchLevel===0);
}
ctx.body.caught(null);
assert(main.color.equals(original)&&ctx.player.torchLevel===.431&&ctx.hands.torchPose===holder&&!light.free);
ctx.body.dispose();
console.log('Caught flash, fade, torch pose, candle skin and return passed.');
