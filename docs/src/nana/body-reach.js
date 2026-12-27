// Interaction targets in world space. GAME advances the progress, then the
// arms are solved from the prop back to the elbows, even when the door moves.
import * as T from 'three';
import {mesh} from './body-grips.js';
const {sin,cos,PI,exp,min,max,abs}=Math;
const sat=v=>min(1,max(0,v)),smooth=v=>(v=sat(v),v*v*(3-2*v));
const V=(...a)=>new T.Vector3(...a),Q=()=>new T.Quaternion();
const up=V(0,1,0),basis=V(),matrix=new T.Matrix4(),tmp=V(),world=Q(),inv=Q();
const child=(parent,name)=>{const o=new T.Group();o.name=name;parent.add(o);return o};
const bell=(x,c,r)=>exp(-(((x-c)/r)**2));
function drape(parent,map){
  // A tensioned fold over both hands, wrapping away from the viewer onto
  // the moving lower edge supplied by the household cloth module.
  // The analytic contact surface is also used to form the thumb and
  // fingertips in grips.py. Carry the pleats from each pinch up into the
  // moving sheet, then tuck the two selvages fully inside it.
  const w=252,h=62,pts=[],uv=[],col=[],tri=[];
  for(let j=0;j<=h;j++)for(let i=0;i<=w;i++){
    const u=i/w,t=j/h,x=.644*(u-.5),dx=abs(x)-.145;
    const side=Math.tanh(39*x),wing=smooth((abs(x)-.196)/.119);
    const hand=bell(dx,-.023,.066),mid=bell(x,0,.076);
    const fall=.041*mid+.03*wing+.011*side*(1-hand);
    const low=-.042-fall+.0016*sin(56*x)+.004*sin(14*x);
    const H=.184*(1-t)+low*t;
    const spread=smooth((H+.011)/.09);
    const fold=(dx+.028)/(1+18*max(0,H+.020));
    const ridge=(.0033*sin(fold*248+.37)+.00105*cos(fold*371+.19))*smooth(abs(x)/.046);
    const hem=-.0017*bell(H,low+.006,.0037);
    const pinch=bell(dx,-.028,.038);
    const pucker=bell(dx,-.028,.055)*bell(H,-.023,.028);
    const loose=.0071*sin(103*x+1.94*sin(6*t))+.0028*cos(144*x-7*t);
    // Turn the end of the insert under the main sheet even with the
    // hem doubled up at the beginning of a lift. Leave the grips fixed.
    const tuck=smooth((H-.094)/.09);
    const y=.048-.001*side+H+.003*sin(15*x+7*t)*spread+tuck*(.012*cos(29*x-1)+.005*sin(51*x));
    const z=.0172-.006*pinch+ridge*(.27+.73*spread)+hem-.074*spread
      -.126*smooth((H-.054)/.125)-.056*tuck-.186*wing+loose*(1-hand)*(.3+.7*spread);
    pts.push(x,y,z);uv.push(u*1.71,t*.537);
    const shade=.907+.043*sin(61*x+7*t)+ridge*13-.21*pucker-.14*bell(H,low+.006,.0023)-.094*mid;
    col.push(shade,shade*.977,shade*.934);
    if(j<h&&i<w){const k=j*(w+1)+i;tri.push(k,k+w+1,k+1,k+1,k+w+1,k+w+2)}
  }
  const g=new T.BufferGeometry();g.setIndex(tri);
  for(const [id,b,size] of [['position',pts,3],['uv',uv,2],['color',col,3]])g.setAttribute(id,new T.Float32BufferAttribute(b,size));
  g.computeVertexNormals();
  const m=new T.MeshPhysicalMaterial({map,roughness:1,specularIntensity:0,side:T.DoubleSide,vertexColors:true});
  m.userData.specular=0;
  m.userData.translucency=.52;return mesh(parent,'carried_fold',g,m);
}
// Get the right rail in the actual rotating frame, including the tilt UP gave
// the bedside print. Cache the grip in frame coordinates once per interaction.
function followFrame(ctx,id,action,p,q){
  const name='dy_'+id,node=ctx.objects.get(name),item=ctx.objects.things.get(id);
  if(!item)return;
  const [nx,ny]=item.normal??[0,-1];
  q.setFromAxisAngle(up,Math.atan2(nx,-ny));
  if(!node)return;
  node.updateWorldMatrix(true,true);
  if(!action.rail){
    const rest=ctx.objects.nodes?.get(name)?.find(r=>r.node===node)?.rest;
    if(id==='photo_p7')q.multiply(Q().setFromAxisAngle(up,-.089)).multiply(Q().setFromAxisAngle(V(1,0,0),-.13));
    const local=(rest?.q??node.quaternion).clone().invert().multiply(q),from=node.matrixWorld.clone().invert();
    const railQ=local.clone().invert(),v=V(),m=new T.Matrix4();
    const bounds=new T.Box3();
    node.traverse(o=>{
      if(!o.isMesh)return;
      const position=o.geometry.attributes.position;
      m.multiplyMatrices(from,o.matrixWorld);
      for(let i=0;i<position.count;i++)bounds.expandByPoint(v.fromBufferAttribute(position,i).applyMatrix4(m).applyQuaternion(railQ));
    });
    if(bounds.isEmpty())return;
    const rail=V(bounds.max.x,bounds.max.y-.048,bounds.max.z-.012);
    action.rail={q:local,p:rail.applyQuaternion(local)};
  }
  node.getWorldQuaternion(q).multiply(action.rail.q);p.copy(action.rail.p).applyMatrix4(node.matrixWorld);
}
function followKnob(ctx,id,a,p,q){
  const d=ctx.world.doors.get(id?.replace(/^door_/,''))??ctx.objects.grip?.door;
  if(!d){q.copy(ctx.camera.quaternion);return}
  const o=ctx.objects.get('dy_'+d.id+'_knob'),angle=d.a0+d.angle;
  if(o)o.getWorldPosition(p);
  else ctx.objects.knob(d,p).addScaledVector(up,-.026);
  basis.set(-sin(angle),0,-cos(angle));
  a.side??=Math.sign(tmp.copy(ctx.camera.position).sub(p).dot(basis))||1;
  basis.multiplyScalar(a.side);
  p.addScaledVector(basis,.066);
  q.setFromUnitVectors(V(0,0,1),basis);
  q.multiply(world.setFromAxisAngle(V(0,0,1),-.61*min(1,a.time/.16)));
}
export function reaches(ctx,root,model){
  const layer=child(root,'contacts'),cam=ctx.camera;
  const objects={};
  for(let n of ['penny','frame','knob','knob_glass','open','press','cover']){
    const mount=child(layer,n);mount.visible=false;
    const palm=n==='cover'?child(mount,'right_grip'):mount;
    const primary=model.place(palm,n==='cover'?'hem':n);
    objects[n]={mount,primary};
    if(n==='cover'){
      palm.position.set(.145,.047,-.023);
      const other=child(mount,'left_grip');other.position.set(-.145,.049,-.023);other.scale.x=-1;
      objects[n].left=model.place(other,'hem');
      objects[n].fold=drape(mount,model.cotton);
    }
  }
  const cash=child(objects.penny.mount,'in_transit');
  const coins=[null,null];
  const closed=model.poses.penny.g,spread=model.poses.release.g;
  const geometry=closed.clone(),hand=objects.penny.primary.skinMesh;
  hand.geometry=geometry;
  const P=V(),rot=Q(),approach=V(),toward=V(),elbow=V(),offset=V();
  let last=-1,current=null;
  function open(k){
    if(last===k)return;last=k;
    for(let s of ['position','normal','color']){
      const attr=geometry.attributes[s],a=closed.attributes[s].array,b=spread.attributes[s].array;
      for(let i=0;i<a.length;i++)attr.array[i]=a[i]+k*(b[i]-a[i]);
      attr.needsUpdate=true;
    }
  }
  function mint(i,anchor){
    if(!coins[i]){
      const c=child(cash,'penny_'+(i+1));
      // The anchor itself may be hidden until release.
      anchor.updateWorldMatrix(true,true);
      const frame=anchor.matrixWorld.clone().invert();
      anchor.traverse(o=>{
        if(!o.isMesh||!o.visible)return;
        const m=o.material.src??o.material.userData?.sit?.src??o.material;
        const clone=mesh(c,o.name,o.geometry,m.isMeshStandardMaterial?m.clone():new T.MeshStandardMaterial({color:0x995636,roughness:.41,metalness:.76}));
        clone.applyMatrix4(frame.clone().multiply(o.matrixWorld));clone.userData.noShadow=true;
      });
      coins[i]=c;
    }
    coins.forEach((o,j)=>{if(o)o.visible=i===j});
  }
  function step(a,t,fear){
    const eye=a?.name==='penny'?(a.options.id==='penny_2'?2:1):0;
    for(let i=1;i<=2;i++)ctx.body?.lidLoad?.(i,i===eye?smooth((a.value-.89)/.11)*(1-smooth((a.end??0)/.18)):0);
    if(!a){if(current)current.mount.visible=false;current=null;return 0}
    const {name,options:opt,value:v}=a,{target,id}=opt;
    const kind=({door:'knob',penny:'penny',eyelid:'press',photo:'frame',cover:'cover',uncover:'cover'})[name]??'open';
    const glass=kind==='knob'&&/^(?:door_)?(?:kitchen|nana)$/.test(id);
    const item=objects[glass?'knob_glass':kind],o=item.mount;
    if(current&&item!==current)current.mount.visible=false;
    current=item;o.visible=true;
    let k=smooth(a.time/(kind==='knob'?.132:.26));
    if(a.end!=null)k*=1-smooth(a.end/(a.tap?.12:.3));
    if(!k){o.visible=false;return 0}
    P.copy(target?.isObject3D?target.getWorldPosition(P):target??ctx.player.eye);
    cam.getWorldQuaternion(rot);
    let arc=0,back=.095;
    if(kind==='penny'||kind==='press'){
      const i=kind==='penny'?+(id==='penny_2'):+(v>.5);
      const anchor=ctx.body.coinAnchor?.(i+1);
      if(!anchor){o.visible=false;return 0}
      anchor.getWorldPosition(P);anchor.getWorldQuaternion(rot);
      if(kind==='penny'){
        mint(i,anchor);
        const fall=smooth((v-.21)/.75),q=1-fall;
        const tremble=fear*.0017*q*sin(67*t+sin(5*t));
        const range=min(.14,.48*P.distanceTo(cam.position));
        offset.set(.047*q+.012*sin(v*PI)+tremble,-.033*q,range*q+.003*exp(-(((v-.72)/.14)**2))+.003*(1-smooth((v-.945)/.055)));
        P.add(offset.applyQuaternion(rot));
        rot.multiply(world.setFromEuler(new T.Euler(-.43*q,.21*q,-.31*q,'YXZ')));
        const wrist=-.67+.10*q;
        rot.multiply(world.setFromAxisAngle(V(0,0,1),wrist));
        cash.rotation.z=-wrist;
        open(smooth((v-.94)/.06));
        cash.visible=!(a.end!=null&&v>.997);
        back=.028;
      }else{
        const local=v*2-i,stroke=smooth((local-.12)/.72);
        const lift=smooth((.17-local)/.13)+smooth((local-.78)/.22);
        offset.set(.001,.008-.012*stroke,.00002+.025*lift);
        P.add(offset.applyQuaternion(rot));back=.034;
        rot.multiply(world.setFromAxisAngle(V(0,0,1),-.18));
      }
    }else if(kind==='frame'){
      followFrame(ctx,id,a,P,rot);
      back=.056;
    }else if(kind==='knob'){
      followKnob(ctx,id,a,P,rot);back=.055;
    }else if(kind==='cover'){
      const which=id?.replace(/^mirror_/,'')??'hall',m=ctx.plan.mirrors.find(m=>m.id===which);
      if(m){
        const [x,y]=m.normal;
        rot.setFromAxisAngle(up,Math.atan2(x,-y));
        const edge=ctx.cloth.grip?.(which,v);
        if(edge&&edge.lengthSq()>.003&&which!=='bath')P.copy(edge);
        else P.y+=m.size[1]*(.5-v);
        P.addScaledVector(basis.set(x,0,-y),.032+.03*(1-v));
        P.y-=.024;
      }
      arc=.09;back=.165;
      item.fold.visible=v<.991;
    }else{
      const look=tmp.copy(cam.position).sub(P).normalize();
      rot.setFromUnitVectors(V(0,0,1),look);
      if(name==='blanket'){
        P.copy(ctx.body.root.localToWorld(offset.set(.102,.252,-.55+.56*v)));
        rot.copy(ctx.body.root.quaternion).multiply(world.setFromAxisAngle(V(1,0,0),-PI/2));
      }
    }
    // Pin the object at full reach and only let the elbow inherit look sway.
    layer.updateWorldMatrix(true,false);
    layer.worldToLocal(P);
    layer.getWorldQuaternion(inv).invert();
    rot.premultiply(inv);
    approach.set(kind==='cover'?0:.184,-.344,-.265);
    o.position.lerpVectors(approach,P,k);
    o.position.y+=arc*sin(k*PI);
    toward.set(0,0,back*sin(k*PI)).applyQuaternion(rot);o.position.add(toward);
    o.quaternion.copy(rot);
    item.primary.reach(root.localToWorld(kind==='press'?elbow.set(.346,.189,-.032):elbow.set(.285,-.319,.078)));
    if(item.left)item.left.reach(root.localToWorld(elbow.set(-.285,-.319,.078)));
    return k;
  }
  return {step,layer};
}
