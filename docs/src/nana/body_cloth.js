// The medicine cabinet. Its cover and the stretched face are the same piece of cotton.
import * as T from 'three';
import {household} from './household.js';
const asset=file=>new URL('../../assets/nana/'+file,import.meta.url).href;
const unit=x=>Math.max(0,Math.min(1,x)),smooth=x=>{x=unit(x);return x*x*(3-2*x)};
async function pressure(){
  const res=await fetch(asset('pressure.bin'));
  if(!res.ok)throw Error('bath pressure field '+res.status);
  let bytes=await res.arrayBuffer();
  if(new Uint8Array(bytes)[0]===31)bytes=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [w,h,keys]=new Uint16Array(bytes,0,3),n=w*h,p=new Int16Array(bytes,6);
  if(keys!==5||p.length!==n*4*keys)throw Error('bath pressure size');
  const planes=Array.from({length:4*keys},(_,j)=>Float32Array.from(p.subarray(n*j,n*j+n),v=>v/24000));
  return {w,h,n,planes};
}
async function makeCover(){
  const loader=new T.TextureLoader();
  const [{w,h,n,planes},map,normalMap]=await Promise.all([pressure(),loader.loadAsync(asset('cotton.webp')),loader.loadAsync(asset('cotton-n.webp'))]);
  map.colorSpace=T.SRGBColorSpace;
  for(const m of [map,normalMap]){m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=4}
  const mat=new T.MeshStandardMaterial({map,normalMap,normalScale:new T.Vector2(.38,.38),vertexColors:true,roughness:.82,side:T.DoubleSide});
  mat.userData.translucency=.54;
  const geo=new T.PlaneGeometry(.688,.86,w-1,h-1);
  const {uv,position:p,normal}=geo.attributes;
  const col=new T.BufferAttribute(new Float32Array(3*n),3);geo.setAttribute('color',col);
  for(const a of [col,p,normal])a.setUsage(T.DynamicDrawUsage);
  // Rest, then four displacement fields. Their fourth channel is the local
  // visibility of the weave at that pose. All five share one continuous UV set.
  const [x,y,z,shade,cx,cy,cz,ca,ox,oy,oz,oa,hx,hy,hz,ha,sx,sy,sz,sa]=planes;
  for(let i=0;i<n;i++)uv.setXY(i,(x[i]+.344)*3.46,(y[i]+.43)*3.46);
  const mesh=new T.Mesh(geo,mat);mesh.name='opal_cabinet';mesh.frustumCulled=false;
  mesh.castShadow=mesh.receiveShadow=true;
  function sample(cover,act){
    const {press=0,mouth=0,hollow=0,sway=0,t=0,dy=0}=act;
    const r=1-(1-unit(press))**2.5,open=unit(mouth)*r,closed=r-open;
    const dent=(1-r)*unit(hollow),wave=(1-r-dent)*unit(sway)*Math.sin(8*t);
    const a=p.array,d=col.array,bottom=.43-.86*cover;
    for(let i=0,k=0;i<n;i++,k+=3){
      const xx=x[i]+closed*cx[i]+open*ox[i]+dent*hx[i]+wave*sx[i];
      const yy=y[i]+closed*cy[i]+open*oy[i]+dent*hy[i]+wave*sy[i];
      a[k]=xx;
      // The gaze offset can reach 20 cm. Spread that displacement over
      // enough rows to keep the cotton in order even at its steepest point.
      a[k+1]=yy+dy*r*smooth((.412-Math.abs(yy))/.347);
      a[k+2]=z[i]+closed*cz[i]+open*oz[i]+dent*hz[i]+wave*sz[i];
      if(cover<1){
        const fold=Math.max(0,bottom-yy);
        a[k+1]+=fold*.97+smooth(fold*13)*.017*Math.sin(xx*24+yy*7);
        a[k+2]+=.036*smooth(fold*32)+.013*Math.sin(fold*44+xx*10)*smooth(fold*64)+.16*Math.sin(cover*Math.PI)*smooth((.36-yy)*2.1);
      }
      const weight=shade[i]+closed*ca[i]+open*oa[i]+dent*ha[i]+wave*sa[i];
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
  const other=ctx.world?.lines&&ctx.camera?household(ctx):null;
  const spec=ctx.plan.mirrors.find(m=>m.id==='bath'),n=spec.normal,pt=spec.pos;
  let pct=0,pose={},now=-1,rig,disposed=false,changed=true,finish;
  function end(){if(finish)finish();finish=null;now=-1}
  function show(){
    if(!rig||!changed)return;
    rig.mesh.visible=pct>0;
    if(pct>0){rig.sample(pct,pose);other?.bathPin()}
    changed=false;
  }
  function cover(id,a,opts={}){
    other?.cover(id,a,opts);
    if(id!=='bath')return;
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
    other?.update(dt);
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
    reset(){other?.reset();end();pct=0;pose={};changed=true;show()},
    dispose(){other?.dispose();disposed=true;end();if(rig){ctx.engine.removeDynamic?.(rig.mesh);rig.mesh.removeFromParent();rig.dispose()}}};
  if(other){api.laundry=other.laundry;api.slide=other.slide;api.torn=other.torn;api.grip=other.grip}
  api.ready=ctx.flags.sim?Promise.resolve():makeCover().then(r=>{
    if(disposed){r.dispose();return}
    rig=r;const o=r.mesh;
    o.position.copy(ctx.P(pt[0]+.066*n[0],pt[1]+.066*n[1],pt[2]+ctx.plan.rooms[spec.room].z));
    o.rotation.y=Math.atan2(n[0],-n[1]);
    other?.bathMesh(o);changed=true;show();ctx.scene.add(o);ctx.engine.addDynamic(o,{shadow:true,probe:true,contact:false});
  }).catch(e=>{console.warn('Medicine cabinet cloth',e);other?.cover('bath',pct)});
  api.ready=Promise.all([api.ready,other?.ready]);
  return api;
}
