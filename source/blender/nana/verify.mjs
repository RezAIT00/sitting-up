// Exercise packed playback with the shipped Three build. No renderer or GPU is used.
import * as T from 'three';
import {init} from '../../game/src/nana/body.js';
import {init as cloth} from '../../game/src/nana/body_cloth.js';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {gunzipSync} from 'node:zlib';
T.TextureLoader.prototype.loadAsync=async function(url){assert((await readFile(new URL(url))).length>0);return new T.Texture()};
globalThis.document={};
globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const plan=JSON.parse(await readFile('game/plan.json','utf8'));
const scene=new T.Scene();
const camera=new T.PerspectiveCamera(67,16/9,.015,100);
const torchPose=new T.Object3D(),player={torchLevel:.42},hands={torchPose};
const engine={addDynamic(){},removeDynamic(){}},P=(x,y,z)=>new T.Vector3(x,z,-y);
const context={scene,plan,camera,player,hands,engine,P,flags:{}};
const b=init(context);await b.ready;
const obj=name=>b.root.getObjectByName('opal_'+name),position=name=>obj(name).geometry.attributes.position.array;
assert(obj('face'));assert(obj('percale'));assert(obj('wedding_band_R'));assert(obj('foot_R'));
b.setPosition(new T.Vector3(1.37,plan.levels.upper,-2.35));assert(Math.abs(b.root.position.y-3.57)<1e-5);
b.face(1);b.eyes(.35);b.penny(1,true);assert(obj('hand_R').visible);assert(obj('face').parent.visible);
b.face(0);assert(!obj('face').parent.visible);
function delta(x,y){let v=0;for(let i=0;i<x.length;i+=3)v=Math.max(v,Math.hypot(x[i]-y[i],x[i+1]-y[i+1],x[i+2]-y[i+2]));return v}
function stats(state){
  scene.updateMatrixWorld();const bb=new T.Box3();let t=0,c=0;
  b.root.traverseVisible(m=>{if(m.isMesh){
    const g=m.geometry;g.computeBoundingBox();bb.union(g.boundingBox.clone().applyMatrix4(m.matrixWorld));
    for(const a of Object.values(g.attributes))assert(a.array.every(Number.isFinite),state);
    t+=g.index.count/3;c++;
  }});
  assert(b.points.every(pt=>pt.toArray().every(Number.isFinite)));
  console.log(state,c,t,...[bb.min,bb.max].map(v=>v.toArray().map(x=>+x.toFixed(3))));
}
for(const name of ['lie','situp','sit_bed','liedown','stand','walk','stairs','rush','walk_jerk','chair','chair_rise','reach','turn_head','lunge','look']){
  const once=b.play(name,{fade:0,at:new T.Vector3(0,0,0),yaw:0});b.update(1.2);await once;stats(name);
}
b.play('stand',{fade:0});const foot=position('foot_L').slice();
b.play('hang',{fade:0});
const edge=position('percale').slice(-160*3).filter((_,i)=>i%3===1);
assert(Math.min(...edge)>.19&&Math.max(...edge)>.236);
assert(delta(foot,position('foot_L'))>.02);
b.play('stand',{fade:0});assert.equal(delta(foot,position('foot_L')),0);
b.breathe(0);const lip=position('percale').slice();b.breathe(1);
// At full inhalation the cloth travels about 20 mm. More exposes the lip contour.
const draw=delta(lip,position('percale'));
console.log('mouth excursion mm',draw*1000);assert(draw>.019&&draw<.022);
for(const clip of ['walk','stairs','rush']){
  b.play(clip,{fade:0});b.setPhase(clip,0);
  const v=position('percale').slice();b.setPhase(clip,.999999);assert(delta(v,position('percale'))<.0001);
  b.setPhase(clip,.25);assert(delta(v,position('percale'))>.02);
}
b.play('walk',{restart:true,fade:0});b.update(.31);b.freeze(true);b.update(.7);
const frozen=position('percale').slice();b.update(3.62);assert.equal(delta(frozen,position('percale')),0);
b.freeze(false);b.update(.12);assert(delta(frozen,position('percale'))>.02);
b.play('situp',{restart:true,fade:0});b.setPhase('situp',.37);const mid=position('coverlet').slice();b.setPhase('situp',.81);b.setPhase('situp',.37);assert.equal(delta(mid,position('coverlet')),0);
for(const state of ['stand','walk','lie']){
  b.play(state,{fade:0});const t=performance.now();for(let i=0;i<60;i++){b.breathe(.5+.5*Math.sin(i/15));b.update(1/60)}
  console.log(state,((performance.now()-t)/60).toFixed(2),'ms per tick with brain');
}
b.reset();b.setPosition(new T.Vector3(1.37,2.95,-2.35));
const other=b.double();await other.ready;
other.setPosition(new T.Vector3(1.37,2.95,-2.35));other.play('sit_bed',{fade:0});other.set({turn:.27,sit:1});
assert.equal(b.state,'lie');
assert(Math.abs(other.root.position.y-3.57)<1e-5);
assert(other.points[0].y>b.points[0].y+.5);
assert(!other.root.getObjectByName('opal_head'));
other.dispose();
assert.equal(scene.children.length,2);
assert(scene.children.includes(b.root));
const standby=scene.getObjectByName('opal_standby');
assert(standby&&!standby.visible&&standby.getObjectByName('opal_head'));
b.play('stand',{fade:0});b.set({turn:.45,breath:.7});const hold=position('percale').slice();
b.play('walk',{fade:.4});assert(delta(hold,position('percale'))<.00001);
b.update(.44);assert(delta(hold,position('percale'))>.02);
b.play('stairs_up',{fade:0});b.setPhase('stairs_up',0);
const high=obj('foot_L').position.y;
b.play('stairs_down',{fade:0});b.setPhase('stairs_down',0);
assert(Math.abs(high-obj('foot_L').position.y-.184)<.00001);
b.reset();
b.freeze(true);b.update(1);b.face(1);b.eyes(.35);
const opened=position('face').slice();
b.eyes(0);const closed=position('face').slice();
b.update(.89);assert.equal(delta(position('face'),closed),0);
b.penny(1,true);b.update(1.4);
const openedLeft=position('face').slice();
assert(delta(openedLeft,closed)>.002);
assert(delta(openedLeft,opened)>.002);
b.penny(1,false);assert(delta(position('face'),opened)<1e-6);
const portrait=obj('head');
b.penny(1,true);b.penny(2,true);
const anchors=portrait.children.filter(o=>o.getObjectByName('opal_penny'));
assert.equal(anchors.length,2);
for(const coin of anchors){
  const inv=coin.quaternion.clone().invert(),p=obj('face').geometry.attributes.position;
  let nearest=Infinity;
  const v=new T.Vector3();
  for(let i=0;i<p.count;i++){
    v.fromBufferAttribute(p,i).sub(coin.position).applyQuaternion(inv);
    if(Math.hypot(v.x,v.y)<.009525)nearest=Math.min(nearest,-v.z-.000775);
  }
  assert(nearest>0&&nearest<.0005,'Penny must rest within half a millimetre of the lid');
}
b.penny(1,false);b.penny(2,false);
b.visible=false;
for(let i=0;i<8;i++){
  b.caught(i%4,.157,i);scene.updateMatrixWorld();
  assert.equal(hands.torchPose.parent,camera);
  assert.equal(portrait.parent.parent,scene);
  assert(portrait.matrixWorld.elements.every(Number.isFinite));
  assert(portrait.position.z<-.15);
  assert(portrait.getObjectByName('opal_face').geometry.attributes.position.array.every(Number.isFinite));
}
b.caught(0);
const initial=portrait.quaternion.clone();b.update(.134);assert(initial.angleTo(portrait.quaternion)>.01);
b.visible=true;b.caught(null);assert.equal(portrait.parent.parent,b.root);
assert.equal(player.torchLevel,.42);assert.equal(hands.torchPose,torchPose);
assert.equal(camera.children.length,0);
b.reset();
let last=position('coverlet').slice(),step=0;
for(let i=0;i<=90;i++){
  b.setPhase('situp',Math.min(1,i/54));
  b.set({turn:Math.max(0,i-72)/18*1.16});
  b.breathe((i%11)/10);b.update(1/60);
  const v=position('coverlet');
  step=Math.max(step,delta(v,last));last=v.slice();
  assert.equal(obj('coverlet').geometry.attributes.position.updateRanges.length,0);
  assert(v.every(Number.isFinite));
}
console.log('Max cloth movement during 60 fps sit and turn (mm)',(step*1000).toFixed(2));
assert(step<.1);
b.dispose();
assert.equal(scene.children.length,0);
const bathroom=cloth(context);await bathroom.ready;
const fabric=scene.getObjectByName('opal_cabinet');
bathroom.cover('bath',1);
const field=fabric.geometry.attributes.position,rest=field.array.slice();
bathroom.pressPose('bath',{press:1,mouth:.96});
// UP's fitted pressure bake can vary in depth. Verify the whole blended
// shape at native precision, including the moving lips, against that bake.
const raw=await readFile('game/assets/nana/pressure.bin'),bin=raw[0]===31?gunzipSync(raw):raw;
const size=field.count;
assert.equal(bin.readUInt16LE(0)*bin.readUInt16LE(2),size);
assert.equal(bin.readUInt16LE(4),5);
let travel=0,opening=0;
for(let i=0;i<size;i++)for(let j=0;j<3;j++){
  const x=bin.readInt16LE(6+2*((4+j)*size+i))/24000,y=bin.readInt16LE(6+2*((8+j)*size+i))/24000;
  const actual=field.array[i*3+j]-rest[i*3+j];
  assert(Math.abs(actual-(.04*x+.96*y))<1e-6);
  travel=Math.max(travel,Math.abs(actual));opening=Math.max(opening,Math.abs(y-x));
}
assert(travel>.15&&opening>.005);
console.log('Bath cloth excursion and opening, mm',Math.round(1000*travel),Math.round(1000*opening));
assert(fabric.geometry.attributes.normal.array.every(Number.isFinite));
const strike=bathroom.facePress('bath');
for(let i=0;i<115;i++)bathroom.update(1/60);
await strike;
assert(delta(field.array,rest)<1e-5);
bathroom.reset();assert.equal(fabric.visible,false);
bathroom.dispose();assert.equal(scene.children.length,0);
console.log('Lids, pennies, all eight catches, light restoration, sit-up + breathing and cabinet passed.');
const bot=init({scene,plan,flags:{sim:true}});await bot.ready;
assert(!bot.root.getObjectByProperty('isMesh',true));
const base=bot.points[0].y;
const rise=bot.play('situp',{fade:0});
for(let i=0;i<75;i++)bot.update(1/60);
await rise;assert(bot.points[0].y>base+.5);
bot.play('stairs',{fade:0});const start=performance.now();
for(let i=0;i<30000;i++){bot.breathe(i%2);bot.update(1/60)}
console.log('30k simulation ticks in ms',(performance.now()-start).toFixed(1));
bot.dispose();assert.equal(scene.children.length,0);
console.log('OK');
