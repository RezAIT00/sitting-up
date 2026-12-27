// Samples exported from Blender. Each frame is a delta in 50-micron units, plus crease occlusion.
import * as T from 'three';
import {clearPillow} from './body-contact.js';
const {sin,cos,PI,exp,abs,min,max,floor}=Math,clamp=x=>max(0,min(1,x));
const asset=name=>new URL('../../assets/nana/'+name,import.meta.url).href;
const bell=(x,c,w)=>exp(-(((x-c)/w)**2));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
const meshOf=(geo,mat,name)=>{
  const o=new T.Mesh(geo,mat);o.name=name;o.castShadow=o.receiveShadow=true;
  o.frustumCulled=false;return o;
};
async function data(name){
  const r=await fetch(asset(name));
  if(!r.ok)throw Error('Nana '+name+' '+r.status);
  return r.arrayBuffer();
}
async function frames(file){
  let b=await data(file+'.bin');
  if(new Uint8Array(b)[0]===31)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [w,h,count,version]=new Uint16Array(b,0,4),n=w*h,raw=new Int16Array(b,8);
  if(version!==1||raw.length!==n*4*count)throw Error('incomplete '+file+' cloth');
  for(let i=n*4;i<raw.length;i++)raw[i]+=raw[i-n*4];
  return {w,h,n,raw};
}
function binding(base,w,h,bed,lace){
  const segments=bed?w-1:w,m=segments+1;
  const geo=new T.BufferGeometry(),uv=[],index=[],off=[.012,.009,.0025,0,-.0015,-.008];
  const points=new T.BufferAttribute(new Float32Array(m*off.length*3),3).setUsage(T.DynamicDrawUsage);
  for(let i=0;i<m;i++)for(let k=0;k<off.length;k++){
    const j=i*off.length+k,r=j+off.length;
    uv.push(i*(bed?28:50)/segments,1-(.012-off[k])/.02);
    if(i<segments&&k<off.length-1)index.push(j,j+1,r,r,j+1,r+1);
  }
  geo.setIndex(index);geo.setAttribute('position',points);geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  const tape=meshOf(geo,new T.MeshStandardMaterial({map:lace,roughness:.94,side:T.DoubleSide,alphaTest:.54}),'drawn_work');
  tape.material.userData.translucency=.31;
  base.add(tape);
  const start=new T.Vector3(),dir=new T.Vector3(),n=new T.Vector3(),p=new T.Vector3();
  return ()=>{
    for(let i=0,j=0;i<m;i++){
      const index=(h-1)*w+(i%w);
      start.fromBufferAttribute(base.geometry.attributes.position,index);
      dir.fromBufferAttribute(base.geometry.attributes.position,index-w).sub(start).normalize();
      n.fromBufferAttribute(base.geometry.attributes.normal,index);
      for(let k=0;k<off.length;k++,j++){
        p.copy(start).addScaledVector(dir,off[k]).addScaledVector(n,k===1||k===3?.00136:.00065);
        if(!bed)p.y=max(.001,p.y);
        points.setXYZ(j,p.x,p.y,p.z);
      }
    }
    points.needsUpdate=true;geo.computeVertexNormals();
  };
}
// The regular cloth grid has known neighbours. Central differences also let us update
// just the rows covering the lips while the body is still.
function gridNormals(p,n,w,h,bed,lo,hi){
  for(let j=lo;j<hi;j++)for(let k=0,i=j*w*3;k<w;k++,i+=3){
    const east=k+1<w?i+3:bed?i:i-3*(w-1);
    const west=k?i-3:bed?i:i+3*(w-1);
    const south=j+1<h?i+w*3:i,north=j?i-w*3:i;
    const x1=p[south]-p[north],y1=p[south+1]-p[north+1],z1=p[south+2]-p[north+2];
    const x2=p[east]-p[west],y2=p[east+1]-p[west+1],z2=p[east+2]-p[west+2];
    const x=y1*z2-z1*y2,y=z1*x2-x1*z2,z=x1*y2-y1*x2;
    const q=1/Math.sqrt(x*x+y*y+z*z+1e-24);
    n[i]=x*q;n[i+1]=y*q;n[i+2]=z*q;
  }
}
function surface(cache,material,bed,lace) {
  const {w,h,n,raw:a}=cache;
  const geo=new T.BufferGeometry(),index=[],uv=new T.BufferAttribute(new Float32Array(n*2),2);
  const pos=new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage);
  const dye=new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage);
  const wear=new Float32Array(n),mask=new Float32Array(n),lip=new Float32Array(n),lower=new Float32Array(n);
  for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i++){
    const u=k/(bed?w-1:w),v=j/(h-1);
    uv.setXY(i,u*(bed?3.3:4),1-v*5);
    if(j<h-1&&(!bed||k<w-1)){
      const b=k===w-1?i-k:i+1;index.push(i,i+w,b,b,i+w,b+w);
    }
    const stain=bell(u,.615,.045)*bell(v,.672,.078)*(.65+.24*sin(u*133+v*82)+.1*cos(u*51-v*40));
    wear[i]=stain+.025*sin(u*36+sin(v*12))+.019*sin(37*v+u*87);
    const x=a[i]/2e4,y=a[n+i]/2e4,z=a[2*n+i]/2e4;
    mask[i]=smooth((y-1.23)/.19);
    // Follow the oblique line of her mouth. The damp thread only darkens on the intake.
    const mx=x+.021,my=y-1.393-.159*mx+.002*Math.cos(mx*122);
    lip[i]=bed?bell((u-.5)*.996,0,.022)*bell(v,.181,.0077):
      Math.exp(-((mx/.023)**4)-(my/.0108)**2)*smooth((z-.171)/.047);
    lower[i]=smooth((v-.42)/.55);
  }
  // The polar simulation keeps a tiny opening at the crown for the solver.
  // Close it with the first ring when viewed from above a standing body.
  if(!bed)for(let i=1;i<w-1;i++)index.push(0,i,i+1);
  geo.setIndex(index);geo.setAttribute('position',pos);geo.setAttribute('color',dye);geo.setAttribute('uv',uv);
  const mesh=meshOf(geo,material,bed?'opal_coverlet':'opal_percale');
  const normal=new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage);
  geo.setAttribute('normal',normal);
  const trim=binding(mesh,w,h,bed,lace);
  let key='',lastBreath=-1,source=null;
  const transition=()=>{if(key)source=pos.array.slice()};
  const sines=new Float32Array(h),cosines=new Float32Array(h);
  function pose(s){
    // The first sample is neutral. Walk and stair cycles run from left contact to left contact.
    const f=(s.phase-PI/2)/(2*PI),phase=(f-floor(f))*16;
    let j=0,k=0,q=0,weight=1;
    if(bed){const u=clamp(s.sit)*16;j=floor(u);k=min(16,j+1);q=u-j}
    else if(s.chair>.0001||s.reach>.0001){
      const u=12*clamp(max(s.chair,s.reach)),b=s.chair>s.reach?32:44;
      j=floor(u);q=u-j;k=b+min(12,j+1);if(j)j+=b;
    } else if(s.walk>.0001){
      const start=s.stair>.5?17:1;j=start+floor(phase);k=start+(floor(phase)+1)%16;q=phase-floor(phase);weight=smooth(s.walk);
    }
    const poseKey=[j,k,q,weight,s.turn,s.lean,s.tail,s.reveal,s.blend,s.settle,s.fast,s.stair,s.stairsDir,s.hang].join(',');
    const partial=poseKey===key;
    if(partial&&((bed&&s.sit<.01)||lastBreath===s.breath))return;
    key=poseKey;lastBreath=s.breath;
    const lo=partial?Math.floor(h*.105):0,hi=partial?Math.ceil(h*.26):h;
    const A=j*4*n,B=k*4*n,r=1-weight,g=weight*q,b=weight-g;
    for(let y=0;y<h;y++){
      const t=y/(h-1);
      const w=bed?smooth((.36-t)/.22):smooth((.30-t)/.17);
      sines[y]=sin(w*s.turn);cosines[y]=cos(w*s.turn);

    }
    const pull=clamp(s.reveal),tilt=1.543*smooth(s.sit);
    const cx=(a[A]+(a[B]-a[A])*q)*weight/2e4;
    const az=cos(tilt),ay=sin(tilt);
    for(let v=lo,i=lo*w;v<hi;v++){
      const sy=sines[v],cy=cosines[v],t=v/(h-1);
      const edge=bed?min(t,1-t):1-t,welt=edge<=.013?.876:edge<=.019?1:.97;
      for(let u=0;u<w;u++,i++){
        let x=(b*a[A+i]+g*a[B+i]+r*a[i])/2e4;
        let y=(b*a[A+n+i]+g*a[B+n+i]+r*a[n+i])/2e4;
        let z=(b*a[A+2*n+i]+g*a[B+2*n+i]+r*a[2*n+i])/2e4;
        let ao=(b*a[A+3*n+i]+g*a[B+3*n+i]+r*a[3*n+i])/255*welt;
        if(bed){
          if(s.sit>.01){const draw=lip[i]*s.sit*s.breath;y-=.027*draw*az;z-=.027*draw*ay;ao*=1-.52*draw}
          if(s.settle)y+=s.settle*.009*smooth((y-.026)/.09)*smooth((.68-t)/.36)*sin(x*11+t*6);
          if(pull>0){
            // Gather the top section into soft rolls on the sternum.
            const limit=-.925+pull*(.553+.016*sin(12*x)+.009*cos(32*x));
            const q=limit-z,contact=smooth((q+.075)/.134);
            const fall=smooth((.37-abs(x))/.235);
            z+=contact*(q+.044+.052*sin(q*15));
            y+=contact*((.025+.22*fall+.024*cos(16*q+3*x)+.009*sin(45*x+10*q))-y);
          }
          if(s.turn!==0&&t<.36){
            const center=.12+.65*ay+.035*az,depth=.035*ay-.65*az;
            const d=(y-center)*az+(z-depth)*ay;
            const axial=(y-center)*ay-(z-depth)*az;
            const turn=s.turn*smooth((axial+.235)/.158);
            const sn=sin(turn),cs=cos(turn);
            const dz=d*(cs-1)-x*sn;x=x*cs+d*sn;y+=dz*az;z+=dz*ay;
          }
        }else{
          const hole=lip[i];
          const wet=hole*smooth(s.breath);
          z-=.031*wet;y+=.006*wet;ao*=1-.47*wet;
          const pivot=.124,axis=cx-.04;
          const tx=(x-axis)*cy+(z-pivot)*sy;
          z=(z-pivot)*cy-(x-axis)*sy+pivot;x=tx+axis;
          if(s.hang&&t>.51){
            // The same standing pose with the front edge caught up at the shins.
            const edge=(h-1)*w+u,at=a[A+n+edge]/2e4;
            const lift=.201+.038*smooth((a[A+2*n+edge]/2e4+.13)/.197)+.008*sin(u*.17);
            y+=smooth((t-.51)/.49)*(lift-at);
          }
          z+=s.tail*lower[i];
          if(s.stair<.01)y=max(.001,y);
          else if(t>.57){
            // Bend the train up over the next tread. Feet still use their own contact curves.
            const slope=.736*(z+.035)*s.stairsDir;
            const w=smooth((t-.57)/.35)*s.stair;
            y+=(max(slope+.005,y+.46*slope)-y)*w;
          }
          if(s.fast&&t>.63)z+=.135*lower[i]*smooth((z+.012)/.237)*s.walk;
          if(s.lean){
            let dy=max(0,y-.82),alpha=.57*s.lean*smooth(dy/.45);
            z+=sin(alpha)*dy;y+=dy*(cos(alpha)-1);
          }
          if(pull>0){y-=.385*pull*mask[i];z-=.225*pull*mask[i]}
        }
        if(s.blend>0&&source){
          const a=s.blend,l=i*3;x+=(source[l]-x)*a;y+=(source[l+1]-y)*a;z+=(source[l+2]-z)*a;
        }
        if(bed)y=clearPillow(x,y,z);
        pos.setXYZ(i,x,y,z);
        const stain=wear[i];dye.setXYZ(i,ao*(1-.071*stain),ao*(.975-.188*stain),ao*(.909-.35*stain));
      }
    }
    gridNormals(pos.array,normal.array,w,h,bed,max(0,lo-1),min(h,hi+1));
    for(const attrib of [pos,dye,normal]){
      // Several controls can change between draws. A breath after a full pose
      // must never replace the pending upload with only the rows at the mouth.
      attrib.needsUpdate=true;
    }
    if(!partial)trim();
  }
  return {mesh,pose,transition};
}
function feet(bytes) {
  const mat=new T.MeshStandardMaterial({color:0xd3bcb3,vertexColors:true,roughness:.74});
  let offset=0;
  return [-1,1].map(side=>{
    const [n,k]=new Uint32Array(bytes.slice(offset,offset+8));offset+=8;
    const p=new Float32Array(bytes.slice(offset,offset+n*12));offset+=n*12;
    const idx=new Uint16Array(bytes.slice(offset,offset+k*2));offset+=k*2;
    const parts=new Uint8Array(bytes,offset,n*2);offset+=n*2;
    const c=new T.BufferAttribute(new Float32Array(n*3),3);
    for(let i=0;i<n;i++){
      const [x,y,z]=p.subarray(i*3,i*3+3);
      // Taper the cropped shin into the leg under the coverlet.
      p[3*i+2]-=.037*smooth((y-.136)/.085);
      const toe=smooth((z-.088)/.055),shade=(.55+.33*smooth(y/.035))*(1-.4*smooth((y-.086)/.16));
      const varicose=bell(x,.02*sin(33*y+13*z),.0035)*bell(y,.075,.048);
      const nail=parts[i*2]/255,veins=1-.064*sin(250*x+223*y+137*z)*cos(236*z-73*x);
      c.setXYZ(i,veins*shade*(.94-.12*varicose+nail*.16),shade*(.96-.14*toe+.18*nail),shade*(1.04-.09*toe-.11*nail));
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('color',c);
    geo.setIndex(new T.BufferAttribute(idx,1));geo.computeVertexNormals();
    const mesh=meshOf(geo,mat,side<0?'opal_foot_R':'opal_foot_L');
    const rest=p.slice();let raised=false;
    mesh.userData.setHem=hang=>{
      hang=!!hang;if(hang===raised)return;
      raised=hang;
      p.set(rest);
      if(hang)for(let i=0;i<n;i++){
        const x=p[3*i],y=p[3*i+1],z=p[3*i+2];
        const toe=smooth((z-.066)/.076);
        p[3*i]=x*(1+(side>0?.16:.054)*toe);
        p[3*i+1]=y*(1-(side>0?.161:.043)*toe)+.086*smooth((y-.169)/.072);
      }
      geo.attributes.position.needsUpdate=true;geo.computeVertexNormals();
    };
    return mesh;
  });
}
function advance(q,s,side){
  const t=q-floor(q),u=max(0,(t-.5)*2),stairs=s.stair*s.stairsDir;
  const stride=.42+.28*s.fast-.17*s.stair;
  const dy=-stairs*.184*(2*t-.5)+stairs*.368*smooth(u);
  return [(dy+(.056+.094*s.stair+.031*s.fast)*sin(PI*u)**2)*s.walk,
    ((.5-2*t+2*smooth(u))*stride)*s.walk];
}
let shared;
export async function loadCloth(){
  const loader=new T.TextureLoader();
  const [beddata,standdata,footdata,map,normalMap,lace]=await(shared??=Promise.all([
    frames('bed'),frames('upright'),data('feet.bin'),loader.loadAsync(asset('cotton.webp')),loader.loadAsync(asset('cotton-n.webp')),loader.loadAsync(asset('eyelet.webp'))]));
  map.colorSpace=lace.colorSpace=T.SRGBColorSpace;lace.wrapS=T.RepeatWrapping;lace.anisotropy=4;
  for(const tex of [map,normalMap]){tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=4}
  const mat=new T.MeshStandardMaterial({map,normalMap,normalScale:new T.Vector2(.55,.55),roughness:.91,
    vertexColors:true,side:T.DoubleSide,shadowSide:T.BackSide});
  mat.userData.translucency=.46;
  const up=surface(standdata,mat,false,lace),bed=surface(beddata,mat,true,lace),pair=feet(footdata);
  const group=new T.Group();group.name='opal_cotton';group.add(up.mesh,bed.mesh,...pair);
  function sample(lying,s){
    up.mesh.visible=!lying;bed.mesh.visible=lying;
    (lying?bed:up).pose(s);
    for(let i=0;i<2;i++){
      const m=pair[i],side=i*2-1;
      m.userData.setHem(s.hang);
      m.rotation.set(lying?-PI/2+(i?.089:.033):0,s.hang?-side*.072:0,lying?-side*(i?.356:.465):0,'ZXY');
      const [dy,dz]=advance((s.phase-PI/2)/(2*PI)+(i?0:.5),s,side);
      if(lying)m.position.set(side*.079,.062,.808+(i?.008:-.022));
      else m.position.set(side*.074,dy,-.038+.38*s.chair+dz);
    }
  }
  return {group,sample,transition:lying=>(lying?bed:up).transition()};
}
