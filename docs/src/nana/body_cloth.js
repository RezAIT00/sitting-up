// The medicine cabinet. Its cover and the stretched face are the same piece of cotton.
import * as T from 'three';
import {cloth as pendingCloth} from '../game/standins.js';
const asset=file=>new URL('../../assets/nana/'+file,import.meta.url).href;
const unit=x=>Math.max(0,Math.min(1,x)),smooth=x=>{x=unit(x);return x*x*(3-2*x)};
async function pressure(){
  const res=await fetch(asset('pressure.bin'));
  if(!res.ok)throw Error('bath pressure field '+res.status);
  let bytes=await res.arrayBuffer();
  if(new Uint8Array(bytes)[0]===31)bytes=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [w,h,keys]=new Uint16Array(bytes,0,3),n=w*h,p=new Int16Array(bytes,6);
  if(p.length!==n*(3+keys*2))throw Error('bath pressure size');
  const planes=Array.from({length:3+keys*2},(_,j)=>Float32Array.from(p.subarray(n*j,n*j+n),v=>v/24000));
  return {w,h,n,keys,planes};
}
async function makeCover(){
  const loader=new T.TextureLoader();
  const [{w,h,n,keys,planes},map,normalMap]=await Promise.all([pressure(),loader.loadAsync(asset('cotton.webp')),loader.loadAsync(asset('cotton-n.webp'))]);
  map.colorSpace=T.SRGBColorSpace;
  for(const m of [map,normalMap]){m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=4}
  const mat=new T.MeshStandardMaterial({map,normalMap,normalScale:new T.Vector2(.38,.38),vertexColors:true,roughness:.82,side:T.DoubleSide});
  mat.userData.translucency=.54;
  const geo=new T.PlaneGeometry(.688,.86,w-1,h-1);
  const {uv,position:p,normal}=geo.attributes;
  const col=new T.BufferAttribute(new Float32Array(3*n),3);geo.setAttribute('color',col);
  for(const a of [col,p,normal])a.setUsage(T.DynamicDrawUsage);
  const [x,y,rest]=planes,curve=new Float32Array(n),warp=new Float32Array(n),edge=new Float32Array(n);
  for(let i=0;i<n;i++){
    const a=x[i],b=y[i];
    const top=smooth((b-.346)/.084),side=smooth((Math.abs(a)-.262)/.082),tail=smooth((-.288-b)/.14);
    curve[i]=-.115*top*top-.097*side*side+.012*tail;
    warp[i]=b+.014*Math.sin(17*a+24*b)*tail-.016*a+.1*side*(b-.226);
    edge[i]=1-.21*(Math.abs(b+.417)<.003||Math.abs(a)>.332?.8:0)-.028*Math.cos(17*a+11*b);
    uv.setXY(i,(a+.344)*3.46,(b+.43)*3.46);
  }
  const mesh=new T.Mesh(geo,mat);mesh.name='opal_cabinet';mesh.frustumCulled=false;
  mesh.castShadow=mesh.receiveShadow=true;
  function sample(cover,act){
    const {press=0,mouth=0,hollow=0,sway=0,t=0,dy=0}=act;
    const r=unit(press),f=unit(mouth)*(keys-1),j=Math.min(keys-2,Math.floor(f)),v=f-j;
    const z0=planes[3+j*2],z1=planes[5+j*2],a0=planes[4+j*2],a1=planes[6+j*2];
    const a=p.array,d=col.array,bottom=.43-.86*cover;
    for(let i=0,k=0;i<n;i++,k+=3){
      const xx=x[i],yy=warp[i],fold=Math.max(0,bottom-yy),wrinkle=.017*Math.sin(xx*24+yy*7);
      a[k]=xx-.036*Math.sign(xx)*smooth((Math.abs(xx)-.265)/.079);
      a[k+1]=yy+fold*.97+smooth(fold*13)*wrinkle+dy*r*smooth((.409-Math.abs(yy))/.34);
      a[k+2]=curve[i]+rest[i]*(1-r)+r*(z0[i]+(z1[i]-z0[i])*v)+sway*.039*(.44-yy)*Math.sin(8*t+xx*5);
      if(fold||cover<1)a[k+2]+=.036*smooth(fold*32)+.013*Math.sin(fold*44+xx*10)*smooth(fold*64)+.16*Math.sin(cover*Math.PI)*smooth((.36-yy)*2.1);
      if(hollow)a[k+2]-=hollow*.046*Math.exp(-64*xx*xx-51*yy*yy);
      const weight=(1-r+r*(a0[i]+v*(a1[i]-a0[i])))*edge[i];
      d[k]=weight;d[k+1]=weight*.967;d[k+2]=weight*.902;
    }
    // Differences are valid for the folded hem too, unlike a heightfield normal.
    const nn=normal.array;
    for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i+=3){
      const l=k?i-3:i,e=k<w-1?i+3:i,s=j<h-1?i+w*3:i,b=j?i-w*3:i;
      const ax=a[e]-a[l],ay=a[e+1]-a[l+1],az=a[e+2]-a[l+2];
      const bx=a[b]-a[s],by=a[b+1]-a[s+1],bz=a[b+2]-a[s+2];
      const x=ay*bz-by*az,y=az*bx-bz*ax,z=ax*by-bx*ay;
      const m=1/Math.sqrt(x*x+y*y+z*z+1e-22);nn[i]=x*m;nn[i+1]=y*m;nn[i+2]=z*m;
    }
    p.needsUpdate=col.needsUpdate=normal.needsUpdate=true;
  }
  return {mesh,sample,dispose(){geo.dispose();mat.dispose();map.dispose();normalMap.dispose()}};
}
export function init(ctx){
  // Keep GAME's fallback for laundry and the other mirrors until their animations are delivered.
  const other=ctx.world?pendingCloth(ctx,false):null;
  const spec=ctx.plan.mirrors.find(m=>m.id==='bath'),n=spec.normal,pt=spec.pos;
  let pct=0,pose={},now=-1,rig,disposed=false,changed=true,finish;
  function end(){if(finish)finish();finish=null;now=-1}
  function show(){
    if(!rig||!changed)return;
    rig.mesh.visible=pct>0;
    if(pct>0)rig.sample(pct,pose);
    changed=false;
  }
  function cover(id,a,opts={}){
    if(id!=='bath')return other?.cover(id,a,opts);
    a=unit(a);
    if(!a||opts.instant){end();pose={};changed=true}
    if(a!==pct){pct=a;changed=true}
    show();
  }
  function pressPose(id,state={}){
    if(id!=='bath')return;
    if(now>=0)end();
    pct=1;pose={...state};changed=true;show();
  }
  function update(dt){
    if(now<0)return show();
    now+=dt;
    const back=smooth((now-.42)/.18),settle=smooth((now-.60)/1.2);
    pose={t:now,press:(1-(1-unit(now/.12))**3)*(1-back),mouth:smooth((now-.055)/.125)*(1-back*.52),
      hollow:back*(1-smooth((now-.6)/.28)),sway:back*(1-settle)};
    if(now>=1.8){end();pose={}}
    changed=true;show();
  }
  const api={cover,uncover:(id,a,o)=>cover(id,1-a,o),pressPose,update,
    blanket(a){ctx.body?.face(a)},
    facePress(id){
      if(id!=='bath')return Promise.resolve();
      end();pct=1;now=0;update(0);
      return new Promise(resolve=>{finish=resolve});
    },
    reset(){end();pct=0;pose={};changed=true;show()},
    dispose(){disposed=true;end();if(rig){ctx.engine.removeDynamic?.(rig.mesh);rig.mesh.removeFromParent();rig.dispose()}}};
  if(other){api.laundry=other.laundry;api.slide=other.slide;api.torn=other.torn}
  api.ready=ctx.flags.sim?Promise.resolve():makeCover().then(r=>{
    if(disposed){r.dispose();return}
    rig=r;const o=r.mesh;
    o.position.copy(ctx.P(pt[0]+.066*n[0],pt[1]+.066*n[1],pt[2]+ctx.plan.rooms[spec.room].z));
    o.rotation.y=Math.atan2(n[0],-n[1]);
    changed=true;show();ctx.scene.add(o);ctx.engine.addDynamic(o,{shadow:true,probe:true,contact:false});
  }).catch(e=>{console.warn('Medicine cabinet cloth',e);other?.cover('bath',pct)});
  return api;
}
