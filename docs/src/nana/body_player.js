// Layer one is seen through the player's eyes. Layer two belongs to his reflection.
import * as T from 'three';
import {reflection} from './body-reflection.js';
import {reaches} from './body-reach.js';
import {handsModel,torch,phoneRig,cardRig} from './body-grips.js';
const {sin,cos,PI,max,min}=Math,clamp=x=>max(0,min(1,x));
const curve=x=>(x=clamp(x),x*x*(3-2*x));
const mount=(parent,name)=>{const o=new T.Group();parent.add(o);o.name=name;return o};
function simulation(ctx){
  let held=null;
  return {hold(n){held=n},get held(){return held},act(){},done(){},step(){},fear(){},torch(){},reset(){held=null},
    card:{texture(){},side(){}},phone:{off(){},screen(){}},body:{visible:false,detach:t=>ctx.wait(t)}};
}
export async function init(ctx){
  if(ctx.flags.sim)return simulation(ctx);
  const cam=ctx.camera,root=mount(cam,'player_hands');
  const model=await handsModel(),l=mount(root,'left'),r=mount(root,'right');
  const note=mount(l,'card_hand'),mobile=mount(l,'phone_hand'),lamp=mount(r,'torch_hand');
  const light=torch(lamp),card=cardRig(note),phone=phoneRig(mobile);
  const cardHand=model.place(note,'card'),phoneHand=model.place(mobile,'phone'),lightHand=model.place(lamp,'torch');
  const contacts=reaches(ctx,root,model);
  const body=await reflection(ctx,root,model.canvas);
  let held=null,phoneK=0,cardK=0,lampK=0,flip=1,from=0,side=0,strain=0,lightOn=ctx.player.torchOn;
  let phase=0,speed=0,action=null;
  const elbow=new T.Vector3();
  card.side=i=>{
    i=i?1:0;if(i===side)return;
    from=side;side=i;
    if(held==='card'&&cardK>.72)flip=0;
    else{card.set(i);flip=1}
  };
  function hold(name){
    if(name==='torch'){lightOn=true;return}
    if(held===name)return;
    if(held==='phone')phone.show(false);
    held=name;
    if(name==='phone'){phone.off(false);phone.show(true)}
  }
  function act(name,value,options={}){
    if(name==='startle'||(name==='door'&&!options.target&&!options.id))return;
    if(action?.name!==name||action.options?.id!==options.id||action.end!=null)action={name,time:0};
    Object.assign(action,{value,options});
  }
  function done(){if(action&&action.end==null)action.end=0}
  function update(dt){
    const a=ctx.player.arm;
    if(a){
      root.position.set(a.x,a.y,a.z);
      root.rotation.set(a.pitch,a.yaw,a.roll,'YXZ');
    }
    root.visible=!ctx.body?.inCloseUp;
    if(action){
      action.time+=dt;
      if(action.name==='door'&&!action.options.grip&&action.time>=.18&&action.end==null){
        action.tap=true;action.end=action.time-.18-dt;
      }
      if(action.end!=null&&(action.end+=dt)>=(action.tap?.12:.3))action=null;
    }
    const active=contacts.step(action,ctx.time.now,strain);
    const t=ctx.time.now,wide=Math.tan(cam.fov*PI/360),size=.55431/wide;
    // A switch takes the same left hand down past the bottom of frame first.
    const swap=(held==='phone'&&cardK>0)||(held==='card'&&phoneK>0);
    const lower=swap?.134:.35,move=swap?max(0,dt-lower*(held==='phone'?cardK:phoneK)):dt;
    phoneK=clamp(phoneK+(held==='phone'?move/.35:-dt/lower));
    cardK=clamp(cardK+(held==='card'?move/.4:-dt/(swap?lower:.25)));
    lampK=clamp(lampK+dt*(lightOn?1/.35:-4));
    flip=clamp(flip+dt/.55);
    const n=1-curve(cardK),m=1-curve(phoneK),f=curve(flip),pulse=sin(PI*f);
    const turn=from+(side-from)*f;
    // Follow the card down. At edge-on the wrist drops below the field of
    // view and picks up the opposite edge. Each side uses the same pinch.
    const grip=turn<.5?0:1;
    card.set(grip);
    card.o.rotation.x=-PI*grip;
    note.visible=cardK>0;
    const dip=pulse*pulse,carry=dip*dip;
    note.position.set(.029-.073*n-.029*pulse,-.019-.39*n-.045*dip-.274*carry,
      -.285*size-.021*dip+.063*n);
    note.rotation.set(-.217-.84*n-PI*(turn-grip),.065-.083*pulse,-.044+.23*n-.073*pulse,'YXZ');
    cardHand.bounce(0);
    phoneHand.bounce(phone.scr.visible?.003:0);
    lightHand.bounce(0);
    // At 250 ms on the way down the top of the case has cleared the
    // frustum. The wrist completes the remaining 100 ms out of shot.
    mobile.visible=phoneK>0&&(held==='phone'||phoneK>.286);
    mobile.position.set(-.019-.076*m,-.031-.38*m,-.264*size+.078*m);
    mobile.rotation.set(-.21-.83*m,.14-.33*m,.042+.19*m,'YXZ');
    const h=1-curve(lampK);
    lamp.visible=lampK>0&&active<.58;
    lamp.position.set(.163+.035*h+.121*active,-.114-.43*h-.39*active,-.381*size+.081*h);
    lamp.rotation.set(.044-.75*h+.035*active,.062+.031*active,-.627+.19*h,'YXZ');
    if(!lamp.visible){lamp.position.set(.16,-.14,-.31);lamp.rotation.set(.052,.055,-.46,'YXZ')}
    cam.updateWorldMatrix(true,false);
    if(mobile.visible||note.visible){
      root.localToWorld(elbow.set(-.268,-.342,.054));
      if(mobile.visible)phoneHand.reach(elbow);
      if(note.visible)cardHand.reach(elbow);
    }
    if(lamp.visible)lightHand.reach(root.localToWorld(elbow.set(.291,-.262,.048)));
    light.lens.updateWorldMatrix(true,false);
    body.update(dt,phase,speed);
  }
  const api={root,body,hold,act,done,update,phone,card,torchPose:light.lens,get held(){return held},get action(){return action?.name??null},
    torch(on){lightOn=!!on},fear(k){strain=clamp(k)},step(p,v){phase=p;speed=v},
    reset(){body.reset();held=action=null;phoneK=cardK=lampK=from=side=strain=0;flip=1;card.o.rotation.x=0;card.set(0);phone.off(false);lightOn=ctx.player.torchOn;update(0)},
    dispose(){body.dispose();ctx.engine.removeDynamic?.(root);root.removeFromParent()}};
  ctx.events.on('torch',({on})=>api.torch(on));
  update(0);
  ctx.engine.addDynamic?.(root,{probe:true,shadow:false,contact:false});
  return api;
}
