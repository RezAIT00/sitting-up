// Samples exported from Blender. Each frame is a delta in 50-micron units, plus crease occlusion.
import * as T from 'three';
import {stairFoot,treadAt} from './body-step.js';
import {bareFeet,footData,footNormal} from './body-feet.js';
import {lawn} from './body-lawn.js';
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
  if((version!==1&&version!==2)||raw.length!==n*4*count)throw Error('incomplete '+file+' cloth');
  for(let i=n*4;i<raw.length;i++)raw[i]+=raw[i-n*4];
  // Narrow tucked pleat over the lower ribs. In the contact frames at
  // toe-off the inside and outside of this pleat trade places. Interpolating
  // across them inverts individual triangles. Spread the lateral samples
  // across the pinched interval, retaining vertical motion and fold depth.
  if(file==='upright'&&version===2&&w===160&&h===177){
    for(let f=1;f<=16;f++)for(let row=66;row<=108;row++){
      const centre=f*4*n+row*w+85;
      const k=smooth((row-66)/8)*smooth((108-row)/11);
      const left=raw[centre-7],right=raw[centre+7];
      for(let x=-6;x<=6;x++){
        const index=centre+x;
        const target=left+(right-left)*(x+7)/14;
        raw[index]=Math.round(raw[index]+(target-raw[index])*k*smooth((7-abs(x))/4));
      }
    }
  }
  return {w,h,n,raw,version};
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
  const tape=meshOf(geo,new T.MeshPhysicalMaterial({map:lace,roughness:1,specularIntensity:0,side:T.DoubleSide,alphaTest:.54}),'drawn_work');
  tape.material.userData.specular=0;
  tape.material.userData.translucency=.31;
  base.add(tape);
  const start=new T.Vector3(),dir=new T.Vector3(),n=new T.Vector3(),p=new T.Vector3();
  return steps=>{
    for(let i=0,j=0;i<m;i++){
      const index=(h-1)*w+(i%w);
      start.fromBufferAttribute(base.geometry.attributes.position,index);
      dir.fromBufferAttribute(base.geometry.attributes.position,index-w).sub(start).normalize();
      n.fromBufferAttribute(base.geometry.attributes.normal,index);
      for(let k=0;k<off.length;k++,j++){
        p.copy(start).addScaledVector(dir,off[k]).addScaledVector(n,k===1||k===3?.00136:.00065);
        if(!bed)p.y=max(steps?treadAt(steps,p.x,p.z)+.001:.001,p.y);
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
  const {w,h,n,raw:a}=cache,shaped=!bed&&cache.version===2;
  const geo=new T.BufferGeometry(),index=[],uv=new T.BufferAttribute(new Float32Array(n*2),2);
  const pos=new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage);
  const dye=new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage);
  const transmission=shaped?new T.BufferAttribute(new Float32Array(n),1).setUsage(T.DynamicDrawUsage):null;
  const hollow=shaped?new T.BufferAttribute(new Float32Array(n),1).setUsage(T.DynamicDrawUsage):null;
  const depressions=shaped?new Float32Array(n):null;
  if(shaped){
    geo.setAttribute('cottonTransmission',transmission);
    geo.setAttribute('hollow',hollow);
  }
  const chin=shaped?new Float32Array(n):null,lipShade=shaped?new Float32Array(n):null;
  const wear=new Float32Array(n),mask=new Float32Array(n),lip=new Float32Array(n),lower=new Float32Array(n);
  for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i++){
    const u=k/(bed?w-1:w),v=j/(h-1);
    if(shaped){
      // The grid is much denser at her brow. Ease the chart toward the
      // crown without a seam at the back so the weave keeps its scale.
      const front=sin((u-.5)*2*PI)/(2*PI);
      // The free end pulls to one side below the jaw. Allow the weave
      // to follow that bias so its sharp transverse laundry crease does
      // not meet the deep vertical tuck at a right angle on the chest.
      const bias=.282*smooth((v-.192)/.224);
      uv.setXY(i,3*u-1.96*front*smooth((.412-v)/.191)+bias,1-(.589*v+.411*v*v)*3.04);
    }else uv.setXY(i,u*(bed?3.3:4),1-v*5);
    if(j<h-1&&(!bed||k<w-1)){
      const b=k===w-1?i-k:i+1;index.push(i,i+w,b,b,i+w,b+w);
    }
    const stain=bell(u,.615,.045)*bell(v,.672,.078)*(.65+.24*sin(u*133+v*82)+.1*cos(u*51-v*40));
    const halo=shaped?.117*bell(v,.383+.016*sin(24*u),.066)*bell(u,.623,.139)
      +.089*bell(u,.374,.074)*bell(v,.593+.022*cos(40*u),.04)
      +.248*smooth((v-.94)/.06)*(.66+.23*sin(u*71)+.11*cos(u*119)):0;
    wear[i]=stain+halo+.025*sin(u*36+sin(v*12))+.019*sin(37*v+u*87);
    const x=a[i]/2e4,y=a[n+i]/2e4,z=a[2*n+i]/2e4;
    mask[i]=smooth((y-1.23)/.19);
    // Follow the oblique line of her mouth. The damp thread only darkens on the intake.
    const mx=x+(shaped?.015:.021),my=y-(shaped?1.402:1.393)-(shaped?.061:.159)*mx+.002*Math.cos(mx*122);
    // Diffuse the baked contact below the nose. The hollow itself still
    // moves into shadow with every breath under the actual room lights.
    if(shaped){
      chin[i]=smooth((z-.112)/.05)*bell(mx,0,.061)*bell(my,-.021,.042);
      // Follow the same material points as the eyelid impressions in
      // the bake. Leave the bridge of the nose and both cheeks clear.
      const tx=x+.017,front=smooth((z-.108)/.047);
      // The brow occludes the dome of the orbit. The lower eyelid
      // leaves a longer falloff. The bridge and cheek stay in the light.
      const dx=abs(tx)-.028;
      const dy=y-(1.468+.063*tx-8.2*dx*dx+.071*dx);
      const eye=bell(dx,0,dx<0?.0135:.0176)*bell(dy,0,dy>0?.00515:.0159);
      const ny=y-1.422-.14*abs(tx);
      const nostril=bell(tx,0,.0145)*bell(ny,0,ny>0?.00445:.0058);
      const cleft=bell(mx,0,.018)*bell(my,0,my>0?.00485:.0063);
      depressions[i]=front*min(1,1.28*eye+.406*nostril+.24*cleft);
      lipShade[i]=front*bell(mx,0,.0187)*bell(my,0,my>0?.0066:.0086);
    }
    lip[i]=bed?bell((u-.5)*.996,0,.022)*bell(v,.181,.0077):
      Math.exp(-((mx/(shaped?.026:.023))**4)-(my/(shaped?.015:.0108))**2)*(shaped?smooth((z-.144)/.028):smooth((z-.171)/.047));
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
    const poseKey=[j,k,q,weight,s.turn,s.lean,s.tail,s.reveal,s.blend,s.settle,s.fast,s.stair,s.stairsDir,s.hang,s.steps?.step,s.steps?.turn,s.steps?.base].join(',');
    const partial=poseKey===key;
    if(partial&&((bed&&s.sit<.01)||lastBreath===s.breath))return;
    key=poseKey;lastBreath=s.breath;
    const lo=partial?Math.floor(h*.105):0,hi=partial?Math.ceil(h*(shaped?.315:.26)):h;
    const A=j*4*n,B=k*4*n,r=1-weight,g=weight*q,b=weight-g;
    for(let y=0;y<h;y++){
      const t=y/(h-1);
      const w=bed?smooth((.36-t)/.22):shaped?smooth((.356-t)/.103):smooth((.30-t)/.17);
      sines[y]=sin(w*s.turn);cosines[y]=cos(w*s.turn);

    }
    const pull=clamp(s.reveal),tilt=1.543*smooth(s.sit);
    const cx=(a[A]+(a[B]-a[A])*q)*weight/2e4;
    const az=cos(tilt),ay=sin(tilt);
    const weightShift=s.walk*sin(2*PI*f);
    const drop=.012*abs(weightShift)+.004*s.walk*(1-cos(4*PI*f));
    for(let v=lo,i=lo*w;v<hi;v++){
      const sy=sines[v],cy=cosines[v],t=v/(h-1);
      const edge=bed?min(t,1-t):1-t,welt=edge<=.013?.876:edge<=.019?1:.97;
      for(let u=0;u<w;u++,i++){
        let x=(b*a[A+i]+g*a[B+i]+r*a[i])/2e4;
        let y=(b*a[A+n+i]+g*a[B+n+i]+r*a[n+i])/2e4;
        let z=(b*a[A+2*n+i]+g*a[B+2*n+i]+r*a[2*n+i])/2e4;
        const ca=a[A+3*n+i],cb=a[B+3*n+i],cc=a[3*n+i];
        let ao=(shaped?b*(ca&255)+g*(cb&255)+r*(cc&255):b*ca+g*cb+r*cc)/255*welt;
        if(shaped){
          const pass=(b*(ca>>>8)+g*(cb>>>8)+r*(cc>>>8))/63;
          // A narrow gap above pale skin returns light to the fabric even
          // in contact. The crown is the most strongly backlit part.
          const scatter=.34*smooth((y-.27)/.48);
          transmission.setX(i,pass+(1-pass)*scatter);
          hollow.setX(i,1-.795*min(1,depressions[i]+.776*lipShade[i]*smooth(s.breath)));
          ao+=.69*chin[i]*(welt-ao);
          ao*=.942+.058*pass;
        }
        if(bed){
          if(s.sit>.01){const draw=lip[i]*s.sit*s.breath;y-=.027*draw*az;z-=.027*draw*ay;ao*=1-.52*draw}
          if(s.settle)y+=s.settle*.009*smooth((y-.026)/.09)*smooth((.68-t)/.36)*sin(x*11+t*6);
          if(pull>0){
            // Gather the top section into soft rolls on the sternum.
            const limit=-.925+pull*(.553+.016*sin(12*x)+.009*cos(32*x));
            const q=limit-z,contact=smooth((q+.075)/.134)*smooth((.633-abs(x))/.198);
            const fall=smooth((.37-abs(x))/.235);
            z+=contact*(q+.044+.052*sin(q*15));
            y+=contact*((.025+.22*fall+.024*cos(16*q+3*x)+.009*sin(45*x+10*q))-y);
          }
          if(s.turn!==0&&t<.36){
            const center=.12+.65*ay+.035*az,depth=.035*ay-.65*az;
            const d=(y-center)*az+(z-depth)*ay;
            const axial=(y-center)*ay-(z-depth)*az;
            // At rest the cotton outside the pillow is supported by the
            // mattress. Only the folds around the head turn with her face.
            const lifted=smooth((s.sit-.32)/.56);
            const held=smooth((.278-abs(x))/.189);
            const turn=s.turn*smooth((axial+.225)/.162)*(held+lifted*(1-held));
            const sn=sin(turn),cs=cos(turn);
            const dz=d*(cs-1)-x*sn;x=x*cs+d*sn;y+=dz*az;z+=dz*ay;
          }
        }else{
          const hole=lip[i];
          const wet=hole*smooth(s.breath);
          z-=(shaped?.0205:.031)*wet;y+=(shaped?.0028:.006)*wet;ao*=1-(shaped?.096:.47)*wet;
          const pivot=shaped?.093:.124,axis=shaped?cx:cx-.04;
          const tx=(x-axis)*cy+(z-pivot)*sy;
          z=(z-pivot)*cy-(x-axis)*sy+pivot;x=tx+axis;
          if(s.walk){
            // Weight passes over the supporting hip. A smaller component
            // reaches the shoulder, with the head held remarkably level.
            const atHip=smooth((y-.16)/.575)*smooth((1.59-y)/.62);
            x+=.023*weightShift*atHip;
            y-=(drop+weightShift*x*.061)*atHip;
            z+=.013*weightShift*atHip*x/.19;
          }
          if(s.hang&&t>.51){
            // The same standing pose with the front edge caught up at the shins.
            const edge=(h-1)*w+u,at=a[A+n+edge]/2e4;
            const lift=.201+.038*smooth((a[A+2*n+edge]/2e4+.13)/.197)+.008*sin(u*.17);
            y+=smooth((t-.51)/.49)*(lift-at);
          }
          z+=s.tail*lower[i];
          if(s.stair<.01){
            const hem=smooth((t-.768)/.172);
            const part=hem*smooth((z+.034)/.173);
            y=max(.001,y+s.walk*part*(.069+.014*cos(24*x+2*PI*f)));
            // Let the heavy back corners brush the ground as her foot drags.
            if(s.walk&&t>.94)y-=min(.052,y-.001)*smooth((t-.94)/.06)*(1-part)*s.walk;
          }else if(s.steps&&t>.566){
            const support=treadAt(s.steps,x,z);
            const sole=smooth((t-.758)/.224);
            const exposed=smooth((z+.042)/.164)*.091*sole;
            const drag=smooth((t-.917)/.083)*smooth((.07-z)/.216);
            const height=max(support+.004+exposed,y+support*.5*sole+.047*sole-.039*drag);
            y+=(height-y)*smooth((t-.566)/.244)*s.stair;
          }else if(t>.57){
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
    if(transmission)transmission.needsUpdate=hollow.needsUpdate=true;
    for(const attrib of [pos,dye,normal]){
      // Several controls can change between draws. A breath after a full pose
      // must never replace the pending upload with only the rows at the mouth.
      attrib.needsUpdate=true;
    }
    if(!partial)trim(s.steps);
  }
  return {mesh,pose,transition};
}
function advance(q,s,side){
  const t=q-floor(q),u=max(0,(t-.5)*2),stairs=s.stair*s.stairsDir;
  const stride=.42+.28*s.fast-.17*s.stair;
  const dy=-stairs*.184*(2*t-.5)+stairs*.368*smooth(u);
  const dragging=side<0&&!s.stair&&!s.fast;
  return [(dy+((dragging?.009:.056)+.094*s.stair+.031*s.fast)*sin(PI*u)**2)*s.walk,
    ((.5-2*t+2*smooth(u))*stride)*s.walk];
}
let shared;
export async function loadCloth(){
  const loader=new T.TextureLoader();
  const [beddata,standdata,footdata,dermis,skin,map,normalMap,lace]=await(shared??=Promise.all([
    frames('bed'),frames('upright'),footData(),footNormal(),lawn(),loader.loadAsync(asset('percale.webp')),loader.loadAsync(asset('percale-n.webp')),loader.loadAsync(asset('eyelet.webp'))]));
  map.colorSpace=lace.colorSpace=T.SRGBColorSpace;lace.wrapS=T.RepeatWrapping;lace.anisotropy=4;
  for(const tex of [map,normalMap]){tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=4}
  const mat=new T.MeshPhysicalMaterial({map,normalMap,color:0xfdfdfd,normalScale:new T.Vector2(.92,.92),roughness:1,specularIntensity:0,
    vertexColors:true,side:T.DoubleSide,shadowSide:T.BackSide});
  mat.userData.kind='sheet';mat.userData.translucency=.41;mat.userData.specular=0;
  const over=mat.clone();
  over.normalScale.set(.61,.61);over.userData.translucency=.594;
  const up=surface(standdata,over,false,lace),bed=surface(beddata,mat,true,lace),pair=bareFeet(footdata,skin,dermis);
  const group=new T.Group();group.name='opal_cotton';group.add(up.mesh,bed.mesh,...pair);
  function sample(lying,s){
    up.mesh.visible=!lying;bed.mesh.visible=lying;
    (lying?bed:up).pose(s);
    for(let i=0;i<2;i++){
      const m=pair[i],side=i*2-1;
      m.userData.setHem(s.hang);
      m.rotation.set(lying?-PI/2+(i?.089:.033):0,s.hang?-side*.072:0,lying?-side*(i?.356:.465):0,'ZXY');
      const [dy,dz]=advance((s.phase-PI/2)/(2*PI)+(i?0:.5),s,side);
      if(!lying&&s.steps){
        const [x,y,z,pitch,yaw]=stairFoot(s.steps,side);
        m.position.set(x,y,z);
        m.rotation.set(pitch,yaw,0,'YXZ');
      }else if(lying)m.position.set(side*.079,.062,.808+(i?.008:-.022));
      else{
        const phase=(s.phase-PI/2)/(2*PI)+(i?0:.5),t=phase-floor(phase);
        const u=max(0,2*t-1),arc=sin(PI*u)**2;
        const drag=side<0&&!s.fast&&!s.stair;
        const angle=s.walk*arc*(drag?.043:.202)*cos(PI*u);
        m.rotation.x=angle;
        const lift=max(0,angle*.174,-angle*.053);
        m.position.set(side*(.074+.012*arc*s.walk),dy+lift,-.038+.38*s.chair+dz);
      }
    }
  }
  return {group,sample,transition:lying=>(lying?bed:up).transition()};
}
