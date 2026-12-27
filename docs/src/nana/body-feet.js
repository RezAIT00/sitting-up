import * as T from 'three';
const {min,max,abs,sin,cos,exp,PI,pow}=Math;
const clamp=x=>min(1,max(0,x)),smooth=x=>(x=clamp(x),x*x*(3-2*x));
const bell=(x,c,w)=>exp(-(((x-c)/w)**2));
// Centreline (mm), half width, end, arc height, chart centre and nail row.
const digits=[[-25,11.9,175,11.9,1253,562],[-3,9.9,174,10,1304,562],[14,8.67,167,9.5,1337,577],
  [29,7.83,157,8.7,1362,609],[42,7.2,146,8.1,1382,651]];
let shapes,pores;
export function footNormal(){
  return pores??=new T.TextureLoader().loadAsync(new URL('../../assets/nana/dermis.webp',import.meta.url).href).then(tex=>{tex.anisotropy=8;return tex});
}
export function footData(){
  return shapes??=fetch(new URL('../../assets/nana/feet.bin',import.meta.url)).then(r=>{
    if(!r.ok)throw Error('feet.bin '+r.status);
    return r.arrayBuffer();
  });
}
function mesh(parent,name,geo,mat){
  const o=new T.Mesh(geo,mat);o.name='opal_'+name;
  o.castShadow=o.receiveShadow=true;o.frustumCulled=false;
  parent?.add(o);return o;
}
function toe(x,z){
  let choice=0,best=Infinity;
  for(let j=0;j<5;j++){
    const [cx,w,end]=digits[j],q=((x-cx-1+.93*j)/w)**2+(max(0,z-end)/w)**2;
    if(q<best){best=q;choice=j}
  }
  return choice;
}
// On the real toe triangles find the highest point beneath a nail. A rolled
// rim rides just above this layer, with a little more length on the big toe.
function nails(foot,side,xyz,indices){
  const points=[],uv=[],cols=[],tri=[];
  const n=18,h=16;
  const list=[];
  for(let i=0;i<indices.length;i+=3){
    const a=indices[i]*3,b=indices[i+1]*3,c=indices[i+2]*3;
    if(xyz[a+2]<.118||xyz[a+1]<.005)continue;
    const x=side*xyz[a]*1000,z=xyz[a+2]*1000,y=xyz[a+1]*1000;
    const bx=side*xyz[b]*1000-x,bz=xyz[b+2]*1000-z,cx=side*xyz[c]*1000-x,cz=xyz[c+2]*1000-z;
    const det=bx*cz-cx*bz;if(abs(det)<.00001)continue;
    list.push([x,z,y,bx,bz,cx,cz,xyz[b+1]*1000-y,xyz[c+1]*1000-y,1/det]);
  }
  function top(x,z){
    let r=0;
    for(let k=0;k<list.length;k++){
      const t=list[k],dx=x-t[0],dz=z-t[1];
      if(abs(dx)>7||abs(dz)>7)continue;
      const a=(dx*t[6]-dz*t[5])*t[9],b=(dz*t[3]-dx*t[4])*t[9];
      if(a>=0&&b>=0&&a+b<=1)r=max(r,t[2]+a*t[7]+b*t[8]);
    }
    return r;
  }
  for(let j=0;j<digits.length;j++){
    const [cx,w,end,h0,px,py]=digits[j],start=points.length/3;
    for(let v=0;v<=h;v++)for(let u=0;u<=n;u++){
      const t=v/h,a=2*u/n-1;
      const sit=-.73-.011*cx+.48*sin(j*1.64+side);
      const x=cx+1-.93*j+sit+w*(j?.588:.683)*a*(.81+.19*sin(PI*(.19+.74*t)));
      const z=end-w*((j?1.41:1.53)-(j?1.12:1.34)*t+.229*a*a*(2*t-1))+.18*sin(5*a+j)*t;
      const shell=top(x,z);
      const y=max(shell,h0*1.17)+.19+.43*(1-a*a)+.33*smooth((t-.76)/.18)+.042*sin(14*a+j);
      points.push(.001*side*x,.001*y,.001*z);
      const edge=smooth((t-.82)/.12),yellow=.047*sin(7*a+2*j);
      const shade=.89+.104*(1-a*a)-.2*bell(t,0,.086)+.15*edge;
      cols.push(shade,shade*(.94+yellow+.07*edge),shade*(.914+.11*edge));
      uv.push((px+a*w*1.05)/1536,1-(py-(t-.49)*w*1.14)/1024);
      if(v<h&&u<n){const k=start+v*(n+1)+u;tri.push(k,k+n+1,k+1,k+1,k+n+1,k+n+2)}
    }
  }
  const g=new T.BufferGeometry();
  for(const [id,a,k] of [['position',points,3],['color',cols,3],['uv',uv,2]])g.setAttribute(id,new T.Float32BufferAttribute(a,k));
  if(side<0)tri.reverse();
  g.setIndex(tri);g.computeVertexNormals();
  const mat=new T.MeshStandardMaterial({map:foot.material.map,side:T.DoubleSide,roughness:.416,vertexColors:true,color:0xece3cf});
  return mesh(foot,'nails',g,mat);
}
export function bareFeet(bytes,map,normalMap=null){
  let offset=0;
  return [-1,1].map(side=>{
    const [n,k]=new Uint32Array(bytes.slice(offset,offset+8));offset+=8;
    const p=new Float32Array(bytes.slice(offset,offset+n*12));offset+=n*12;
    const idx=new Uint16Array(bytes.slice(offset,offset+k*2));offset+=k*2;
    const parts=new Uint8Array(bytes,offset,n*2);offset+=n*2;
    const c=new T.BufferAttribute(new Float32Array(n*3),3);
    const uv=new T.BufferAttribute(new Float32Array(n*2),2);
    for(let i=0;i<n;i++){
      const x=1000*side*p[3*i],y=1000*p[3*i+1],z=1000*p[3*i+2];
      p[3*i+2]-=.037*smooth((y-136)/85);
      const digit=toe(x,z),[cx,w,end,ht,px,py]=digits[digit];
      const across=x-cx-1+.93*digit;
      const sole=1-smooth((y-7)/26);
      const ball=bell(z,103-.19*x,18)*sole,heelPad=bell(z,-11,29)*sole;
      const tip=smooth((z-end+28)/21);
      const skin=clamp(.858+.155*smooth(y/16))*(1-.14*smooth((y-110)/150));
      const fold=bell(z,end-1.83*w,2.45)*smooth((y-6)/14);
      const pad=bell(z,end-5,14);
      const mark=parts[2*i]/255;
      const calf=smooth((y-53)/61);
      const ankle=bell(y,74,39)*smooth((z+13)/59);
      // Pale instep and blue branch vessels. Ease raised veins into the
      // underlying skin before they reach the toe web or run under the ankle.
      const top=smooth((y-15)/18)*smooth((z+35)/53)*(1-smooth((z-118)/23));
      const vein=(bell(x,-18+.139*z+.054*y+2.3*sin(.114*z+.068*y+side),1.88)
        +.89*bell(x,22-.148*z+2.48*sin(.097*z-.062*y),1.45)
        +.68*bell(z,96-.43*x+3.1*cos(.137*x+side),1.31)
        +.54*bell(x,-32+.27*y+2*cos(y*.14+side),1.22)*calf)*top;
      const tendon=top*(bell(x,3-.167*z,2.47)+.69*bell(x,17-.044*z,2.86));
      p[3*i+1]+=(.67*vein+.84*tendon-.34*fold)*.001*(1-calf);
      p[3*i+2]+=.00053*vein*calf;
      const mottled=.033*sin(.17*x+.28*y+.37*z)*cos(.14*z-.13*y);
      const furrow=.038*bell(z,end-2.52*w,3.6)+.017*bell(z,end-1.93*w,1.7);
      // The dry pressure pads and the underside of the arch face the
      // window on the bed. Keep the blue at the thin ends of the toes.
      const root=bell(z,119-.31*x+.027*across*across,2.32);
      const roll=bell(z,100-.17*x+.011*x*x,2.07);
      const instep=bell(x,-4-.28*z+2*sin(z*.089+side),1.86)*bell(z,63,40);
      const pleat=.63*bell(z,63+.29*x+3.2*sin(.1*x),1.68)+.56*bell(z,56+.19*x,1.93);
      const toeFold=bell(z,end-1.45*w+.043*across*across,1.42);
      const crease=sole*(.24*root+.11*roll+.139*instep+.11*pleat+.22*toeFold);
      const arch=bell(x,-21,26)*bell(z,43,35);
      p[3*i+1]+=.0028*crease+.0052*arch*sole;
      const warm=heelPad+.74*ball+.34*pad;
      const dark=.114*fold+.173*ankle+.028*pad+.218*mark+furrow+crease;
      c.setXYZ(i,skin*(.944-.263*vein-dark+mottled+.065*warm-.201*tip+.047*sole),
        skin*(.962-.138*vein-dark+.48*mottled-.054*warm-.091*tip),
        skin*(1.019-.027*vein-dark+.17*mottled-.149*warm+.226*tip-.086*sole));
      const separate=smooth((z-114)/22);
      const x0=1299+min(70,max(-74,x*1.77))+4*sin(.043*z+side);
      const y0=873-1.64*z+.57*(y-43);
      // The nail has its own UVs. Run the toe skin over the knuckle
      // and underneath the pad, picking up no nail or background colour.
      const x1=1300+max(-71,min(68,x*1.46))+.24*across+.21*(y-ht);
      const y1=708+1.13*(end-z)+.94*(ht-y);
      const tx=x0+(x1-x0)*separate,ty=y0+(y1-y0)*separate;
      // Use a different area for the plantar surface than the instep.
      // Smoothly narrow the projection at the ankle, never clamp the sides.
      const footY=ty>916?916+68*Math.tanh((ty-916)/68):ty;
      const heel=smooth((footY-752)/110);
      const center=1298-22*heel;
      const width=78-25*heel;
      const footX=center+width*Math.tanh((tx-1299)*1.05/width);
      const seat=1-smooth((y-6)/19);
      const soleY=866-1.11*z+.093*x+2.3*sin(.19*x+side)+4.1*sin(.142*z+side);
      const soleX=1276+51*Math.tanh(x*.027)+6.1*sin(z*.08+side);
      const U=footX+(soleX-footX)*seat,Y=footY+(soleY-footY)*seat;
      uv.setXY(i,(side<0?2360-U:U)/1536,1-Y/1024);
    }
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));
    g.setAttribute('color',c);g.setAttribute('uv',uv);
    g.setIndex(new T.BufferAttribute(idx,1));g.computeVertexNormals();
    const mat=new T.MeshStandardMaterial({map,color:0xf6ecd9,normalMap,normalScale:new T.Vector2(.34,.34),vertexColors:true,roughness:.682});
    mat.userData.kind='skin';mat.userData.translucency=.055;
    const foot=mesh(null,side<0?'foot_R':'foot_L',g,mat);
    const plates=nails(foot,side,p,idx);
    const nailsBase=plates.geometry.attributes.color.array.slice();
    const surfaces=[foot,plates].map(m=>[m.geometry,m.geometry.attributes.position.array.slice()]);
    let raised=false;
    foot.userData.setHem=hang=>{
      hang=!!hang;if(hang===raised)return;raised=hang;
      for(const [geometry,rest] of surfaces){
        const a=geometry.attributes.position.array;
        a.set(rest);
        if(hang)for(let j=0;j<a.length;j+=3){
          const toe=smooth((a[j+2]-.066)/.076);
          a[j]*=1+(side>0?.061:.024)*toe;
          a[j+1]=a[j+1]*(1-(side>0?.064:.012)*toe)+.086*smooth((a[j+1]-.169)/.072);
        }
        if(geometry===plates.geometry){
          // Only the feet appearing under the laundry have this growth.
          // The distal third clears the toe, then curves down to the lip.
          const colour=geometry.attributes.color;
          colour.array.set(nailsBase);
          if(hang)for(let i=0;i<colour.count;i++){
            const digit=Math.floor(i/(19*17)),row=Math.floor(i/19)%17;
            const across=(i%19)/9-1,free=smooth((row-9)/6);
            const length=[7.81,8.12,7.52,6.65,6.47][digit]+.17*side;
            const irregular=.16*sin(7*across+digit)+.09*cos(16*across+side);
            const extension=free*(length-.73*across*across+irregular);
            a[3*i+2]+=.001*extension;
            a[3*i+1]-=.001*(.221*extension+.51*free*across*across+(row===16?.82:0));
            colour.array[3*i]*=1+.217*free;
            colour.array[3*i+1]*=1+.14*free;
            colour.array[3*i+2]*=1-.231*free;
          }
          colour.needsUpdate=true;
        }
        geometry.attributes.position.needsUpdate=true;geometry.computeVertexNormals();
      }
    };
    return foot;
  });
}
