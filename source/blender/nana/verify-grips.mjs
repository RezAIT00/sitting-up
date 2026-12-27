// Traverse the same poses and assets as the live browser, with no renderer.
import * as T from 'three';
import {init} from '../../game/src/nana/body_player.js';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
T.TextureLoader.prototype.loadAsync=async function(url){assert((await readFile(new URL(url))).length);return new T.Texture()};
globalThis.fetch=async url=>new Response(await readFile(new URL(url)),{status:200});
const plan=JSON.parse(await readFile('game/plan.json','utf8'));
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,1.6,.015,100);
camera.position.set(0,1.62,0);scene.add(camera);
const anchor=new T.Group();anchor.add(new T.Mesh(new T.CylinderGeometry(.0095,.0095,.0015),new T.MeshStandardMaterial()));
anchor.position.set(.02,1.59,-.164);anchor.rotation.set(-.3,.2,.15);scene.add(anchor);
const door={id:'test',a0:0,angle:0},knob=new T.Group();
knob.position.set(.12,1.1,-.37);scene.add(knob);
const frame=new T.Group();frame.position.set(.15,1.12,-.3);frame.add(new T.Mesh(new T.BoxGeometry(.13,.21,.024)));scene.add(frame);
const objects={things:new Map([['photo_p7',{normal:[0,-1]}]]),get(id){return id==='dy_photo_p7'?frame:knob}};
const body={coinAnchor(){return anchor}},cloth={grip:()=>new T.Vector3(0,1.5,-.38)};
const ctx={scene,camera,plan,player:{eye:camera.position,torchOn:false,torchLevel:1},body,flags:{},time:{now:0},
  events:{on(){}},engine:{},objects,world:{doors:new Map([['test',door]])},cloth};
const h=await init(ctx);
const o=n=>h.root.getObjectByName(n),v=new T.Vector3();
function step(dt){
  ctx.time.now+=dt;h.update(dt);scene.updateMatrixWorld();
  h.root.traverseVisible(m=>{
    assert(m.matrixWorld.elements.every(Number.isFinite),m.name);
    if(m.isMesh){assert.equal(m.layers.mask,2);assert(m.geometry.attributes.position.array.every(Number.isFinite),m.name)}
  });
  assert(!o('phone_hand').visible||!o('card_hand').visible);
}
h.body.root.traverse(m=>{if(m.isMesh)assert.equal(m.layers.mask,4)});
h.torch(true);h.hold('phone');step(.35);
assert(o('phone_hand').visible&&o('torch_hand').visible);
h.torchPose.getWorldPosition(v);assert(v.z<-.45&&v.x>.1&&v.y<1.55);
h.hold('card');for(let t=0;t<40;t++)step(.016);
assert(o('card_hand').visible&&!o('phone_hand').visible);
h.card.side(1);for(let t=0;t<36;t++)step(.016);assert.equal(h.card.which,1);
assert(o('reverse').getWorldDirection(v).z>.8);
const stock=o('paper'),grip=o('knuckles_card'),wrist=o('card_hand');
const free=new T.Matrix4(),projected=new T.Vector3();
function upperBound(){
  let maxY=-Infinity;
  wrist.traverseVisible(m=>{
    if(!m.isMesh||m.name==='stock'||m.name==='front'||m.name==='reverse')return;
    const a=m.geometry.attributes.position;
    free.copy(camera.projectionMatrix).multiply(camera.matrixWorldInverse).multiply(m.matrixWorld);
    for(let i=0;i<a.count;i++){
      projected.fromBufferAttribute(a,i).applyMatrix4(free);
      if(projected.z>0&&projected.z<1&&Math.abs(projected.x)<1)maxY=Math.max(maxY,projected.y);
    }
  });
  return maxY;
}
const knuckle=grip.geometry.attributes.position,base=knuckle.array.slice();
for(const fov of [52,58,70,80]){
  camera.fov=fov;camera.updateProjectionMatrix();
  for(const side of [0,1]){
    h.card.side(side);
    step(.27499);const before=upperBound();step(.00002);const after=upperBound();
    console.log('card regrip',fov,side,before.toFixed(3),after.toFixed(3));
    assert(Math.max(before,after)<-1,'regrip visible above the lower edge');
    step(.28);
    assert.equal(h.card.which,side);
    assert(o(side?'reverse':'front').getWorldDirection(v).z>.8);
    assert(grip.parent===wrist&&stock.parent===wrist);
    let exposed=0,behind=0;
    for(let i=0;i<knuckle.count;i++){
      const x=knuckle.getX(i),y=knuckle.getY(i),z=knuckle.getZ(i);
      if(Math.abs(x)<.105&&Math.abs(y)<.07){
        assert(Math.abs(z)>.00035,'hand passed through card stock');
        assert(Math.abs(z-base[3*i+2])<.0001);
        if(z>0){exposed++;assert(x<-.088&&y<-.034)}else behind++;
      }
    }
    assert(exposed>4&&behind>exposed);
  }
}
camera.fov=58;camera.updateProjectionMatrix();
h.hold(null);h.torch(false);step(.35);
h.hold('phone');step(.35);h.hold(null);step(.25);assert(!o('phone_hand').visible);
for(const [name,id,key] of [['penny','penny_1','penny'],['penny','penny_2','penny'],['eyelid','eyes','press'],['photo','photo_p7','frame'],['cover','mirror_hall','cover'],['door','test','knob']]){
  h.fear(.96);
  for(let t=1;t<=38;t++){
    door.angle=t*.015;knob.position.x+=.0008;frame.rotation.x=.026*t;
    h.act(name,t/38,{id,grip:true,target:anchor.position});step(.024);
    assert(o(key).visible);
    if(t>12&&key==='knob')assert(Math.abs(o(key).getWorldPosition(v).distanceTo(knob.position)-.066)<1e-5);
  }
  if(name==='penny')assert(o('in_transit').getWorldPosition(v).distanceTo(anchor.position)<.0001);
  h.done();step(.31);assert(!o(key).visible);
}
h.act('door',1,{id:'nana',tap:true,target:knob.position});
step(.14);assert(o('knob_glass').visible);step(.17);assert(!o('knob_glass').visible);
const winter=h.body.root.getObjectByName('winter_coat'),head=h.body.root.getObjectByName('look');
const pos=winter.position.clone();h.body.detach(1.8);camera.position.x+=.26;step(.3);
assert(pos.equals(winter.position));h.body.turnHead(1,.35);step(.36);assert(Math.abs(head.rotation.y-20*Math.PI/180)<1e-6);
h.body.turnHead(-2,.35);step(.36);assert(Math.abs(head.rotation.y+20*Math.PI/180)<1e-6);
const sleeve=o('storm_cuff').material,mirror=winter.getObjectByName('mourner').material;
assert(sleeve.color.equals(mirror.color)&&sleeve.map===mirror.map);
for(const m of [sleeve,mirror])assert(m.userData.specular===0&&m.roughness===1&&m.specularIntensity===0);
assert(o('knuckles_phone').material.normalScale.x<.06);
step(1.6);assert(!pos.equals(winter.position));
h.reset();h.dispose();assert(!h.body.root.parent);assert(!h.root.parent);
console.log('Passed both layers, phone and torch, card switch and turn, seven contacts, live door, both eyes, frozen reflection and reset.');
