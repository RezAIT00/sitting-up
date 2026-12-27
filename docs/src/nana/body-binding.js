// Torn cotton from a bed sheet. Geometry and fit calculations are in mm.
import * as T from 'three';
import {movingPatch} from './body-normals.js';
const {abs,max,min,sqrt,sin,cos,PI,exp,atan2}=Math;
const smooth=t=>(t=max(0,min(1,t)),t*t*(3-2*t));
const bell=(x,c,w)=>exp(-(((x-c)/w)**2));
const pivot=18,columns=256,rows=30;
function width(a){
  return 10.3+3.6*smooth((abs(a)-.19)/.74)+.73*sin(3.6*a+.8)+.52*cos(11*a+.32)-5*smooth((abs(a)-2.28)/.7);
}
function path(a){
  const d=abs(a);
  return 59.5-(4.12+.96*sin(2*a))*bell(d,.449,.184)-15.1*smooth((d-.13)/1.46)-25.4*smooth((d-1.39)/1.3)
    +1.45*sin(2*a)+1.14*sin(5*a);
}
// Slight depression beneath the cloth and a soft roll of skin where it lifts.
export function underBinding(x,y,z){
  if(z<13||z>83||y>36)return [x,y,z];
  const a=atan2(x,-y-pivot),d=abs(a),s=abs(z-path(a))/width(a);
  if(d>2.31||s>1.8)return [x,y,z];
  const dent=(1.12*smooth((1.24-s)/.41)-.194*bell(s,1.185,.19))*smooth((2.31-d)/.53);
  const roll=.52*smooth((d-.19)/.65);
  return [x-sin(a)*dent,y+cos(a)*dent,z-roll*dent];
}

// Bin the actual triangles into radial sections of the face. For each
// material point, intersect a ray with the closed and open jaw in its
// section. The outermost crossing is the skin, even at the lip seam.
function sections(geo){
  const p=geo.attributes.position.array,id=geo.index.array;
  const bins=Array.from({length:columns+1},()=>[]);
  const a=new Float64Array(p.length/3),turn=columns/(2*PI);
  for(let k=0;k<a.length;k++){
    const i=3*k;
    a[k]=columns/2+turn*atan2(p[i],-p[i+1]-pivot*.001);
  }
  for(let i=0;i<id.length;i+=3){
    const j=id[i],k=id[i+1],l=id[i+2];
    if(max(p[3*j+2],p[3*k+2],p[3*l+2])<.003)continue;
    const first=Math.ceil(min(a[j],a[k],a[l])),end=Math.floor(max(a[j],a[k],a[l]));
    if(end-first>columns/2)continue;
    for(let b=first;b<=end;b++)bins[b].push(3*j,3*k,3*l);
  }
  return bins.map((indices,i)=>{
    const angle=(i/columns-.5)*2*PI||1e-7,dx=sin(angle),dy=-cos(angle);
    const lines=[];
    for(let k=0;k<indices.length;k+=3){
      const cut=[];
      for(let e=0;e<3;e++){
        const j=indices[k+e],m=indices[k+(e+1)%3];
        const x=p[j]*1000,y=p[j+1]*1000+pivot,z=p[j+2]*1000;
        const h=x*dy-y*dx,g=p[m]*1e3*dy-(p[m+1]*1e3+pivot)*dx;
        if((h>0)===(g>0))continue;
        const f=h/(h-g);
        const r=(x+(p[m]*1e3-x)*f)*dx+(y+(p[m+1]*1e3+pivot-y)*f)*dy;
        cut.push(z+(p[m+2]*1000-z)*f,r);
      }
      if(cut.length===4)lines.push(...cut);
    }
    return z=>{
      let radius=0;
      for(let j=0;j<lines.length;j+=4){
        const x=lines[j],m=lines[j+2];
        if(z<min(x,m)||z>max(x,m)||x===m)continue;
        radius=max(radius,lines[j+1]+(lines[j+3]-lines[j+1])*(z-x)/(m-x));
      }
      return radius;
    };
  });
}

// Repeated in the direction of the warp. The warp ends at two different
// broken weft lines so the ragged edge holds up in profile.
let yarn;
function plainWeave(){
  if(yarn)return yarn;
  const w=1024,h=192,data=new Uint8Array(w*h*4);
  let seed=503;
  const rnd=()=>(seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296;
  for(let i=0;i<w;i++){
    const t=2*PI*i/w;
    const e=3+2*sin(13*t)+sin(18*t)+3.45*rnd(),f=4+1.8*sin(16*t+.8)+3.15*rnd();
    const weft=.82+.22*rnd();
    for(let j=0;j<h;j++){
      const g=2*PI*j/h,l=(j*w+i)*4;
      const warp=cos(g*44+.28*sin(6*t)),cross=sin(t*236+.31*sin(5*g));
      const edge=min(j-e,h-f-j);
      const k=193+9*sin(2*t+3*g)+13*warp*cross+12*cross+10*warp+13*(rnd()-.5)+12*(weft-1);
      data[l]=min(255,k+7);data[l+1]=min(255,k+4);data[l+2]=k-3;
      data[l+3]=edge<0&&(!((j%4)===0)||rnd()>.45)?0:255;
    }
  }
  yarn=new T.DataTexture(data,w,h);
  yarn.colorSpace=T.SRGBColorSpace;yarn.wrapS=T.RepeatWrapping;
  yarn.magFilter=T.LinearFilter;yarn.minFilter=T.LinearMipmapLinearFilter;
  yarn.generateMipmaps=true;yarn.anisotropy=8;yarn.needsUpdate=true;
  return yarn;
}
function cloth(){
  const m=new T.MeshPhysicalMaterial({map:plainWeave(),side:T.DoubleSide,color:0xe8deca,
    roughness:1,specularIntensity:0,vertexColors:true,alphaTest:.48});
  m.userData.kind='sheet';m.userData.translucency=.29;m.userData.specular=0;
  return m;
}
function crown(a,z){
  const d=abs(a),sx=sin(a),sy=-cos(a);
  // The turn around the back of the temples compresses the loose hair.
  const w=83.4-8.1*bell(d,2.12,.24);
  const y=113.9,off=13,b=sy*off/(y*y),k=sx*sx/(w*w)+sy*sy/(y*y);
  return (b+sqrt(b*b+k*(1-off*off/(y*y)-(z-4)**2/10700)))/k+1.2*cos(7*a);
}
function drape(mesh,opening=0){
  const support=sections(mesh.geometry),p=new Float32Array((columns+1)*(rows+1)*3);
  for(let i=0;i<=columns;i++){
    const u=i/columns,a=(u-.5)*2*PI,d=abs(a);
    const dx=sin(a),dy=-cos(a),onHair=smooth((d-1.91)/.62);
    const turn=smooth((d-2.48)/.59);
    for(let j=0;j<=rows;j++){
      const s=1-j*2/rows,k=(j*(columns+1)+i)*3;
      const w=s*width(a);
      const nick=.58*sin(79*a+1.3*s)+.31*sin(34*a+6*s)+.35*cos(93*a-3*s);
      // The rear selvage curls a little towards the chin as the jaw
      // opens, just before the skin turns away into the throat.
      const curl=1.32*smooth((-s-.63)/.37)*bell(d,.457,.18)*smooth((opening-.44)/.56);
      // The strip turns behind the temple before it reaches the knot.
      // Draw the forward selvage back under the overlapping hair.
      const tuck=smooth((d-1.885)/.254);
      const z=path(a)+w-tuck*(5.7+3.1*s)-2.88*max(0,s)*bell(d,.464,.206)+abs(s)**4*nick+turn*5.5*sin(s*2.9+2*a)+curl
        -opening*(6.3+9.4*bell(d,.43,.25))*smooth((1.22-d)/.61);
      let skin=support[i](z);
      // Bridge the sub-millimetre opening at the last ring under the chin.
      if(!skin)for(let step=.25;step<=4&&!skin;step+=.25)skin=max(support[i](z-step),support[i](z+step));
      const line=crown(a,z);
      if(i===columns/2&&(!skin||skin<78)){
        skin=.5*(support[i-1](z)+support[i+1](z));
      }
      const base=!skin?line:skin+(line-skin)*onHair;
      const twist=.5+.5*sin(7*a+.87);
      const gathers=(.35+.54*twist+.89*onHair)*(.51+.31*sin(w*.96+sin(8*a))+.18*sin(w*1.66-3*a));
      const rim=bell(abs(s),.90,.102)*(.34+.24*cos(a*29));
      const r=base+.69+gathers+rim+.17*nick-2.3*tuck*smooth((2.6-d)/.28);
      p[k]=r*dx+turn*8.4;p[k+1]=r*dy-pivot;p[k+2]=z;
    }
  }
  // The edge cannot turn in as sharply as the fold of skin under the jaw.
  // A taut strip bridges that crease. Bound the radial slope on both sides.
  for(let i=columns/2-42;i<=columns/2+42;i++){
    const a=PI*(i*2/columns-1),dx=sin(a),dy=-cos(a);
    const reach=smooth((1.01-abs(a))/.34);
    for(const dir of [-1,1]){
      let prev=0;
      for(let k=0;k<=rows/2;k++){
        const idx=((columns+1)*(rows/2+k*dir)+i)*3;
        const r=p[idx]*dx+(p[idx+1]+pivot)*dy;
        const lift=max(0,prev-r-.92)*reach;
        p[idx]+=dx*lift;p[idx+1]+=dy*lift;
        prev=r+lift;
      }
    }
  }
  // Limit strain along the strip too. At full opening one end of a
  // short run can reach the throat while the rest is still on the jaw.
  // Lift that end, keeping its ray and the outermost skin contact.
  const da=2*PI/columns;
  for(let j=0;j<=rows;j++)for(const dir of [-1,1]){
    let prev=0;
    for(let u=-42;u<=42;u++){
      const i=columns/2+u*dir,k=((columns+1)*j+i)*3;
      const a=u*dir*da,dx=sin(a),dy=-cos(a);
      const r=p[k]*dx+(p[k+1]+pivot)*dy;
      const dz=p[k+2]-p[k+2-3*dir];
      const limit=sqrt(max(0,6.55**2-dz*dz-(prev*sin(da))**2));
      const lift=max(0,prev*cos(da)-r-limit);
      p[k]+=dx*lift;p[k+1]+=dy*lift;
      prev=r+lift;
    }
  }
  return p;
}

function knot(band,grid,linen){
  // One end is doubled under the other. The shorter tail falls forward
  // and the longer one lies in the direction of the combed hair.
  grid(band,'knot',linen,48,22,(u,v)=>{
    const a=2*PI*u-.37,t=v*2-1,w=1.18*cos(4*a+3*t)+.61*sin(7*a+1.7*t);
    const r=7.8+1.57*t*t+w;
    return [8.4+t*9.6+cos(a)*3.96,109.7+r*sin(a)-1.32*t,18.5+r*cos(a)+t*1.63,u*.31,v,.87+.061*w];
  });
  for(const side of [-1,1])grid(band,'tie_end',linen,36,18,(u,v)=>{
    const s=v*2-1,t=u*(1+.058*sin(14*v)+.027*cos(42*v));
    const along=side*(side>0?37:29)*t;
    const w=s*(7.8+3.3*t);
    const fold=sin(5*s+1.17*sin(t*4))+1.12*cos(1.63*s-.76*t)+.38*sin(14*s+9*t);
    const x=8.4+along+2.67*sin(w*.33-t)+s*t*5.5;
    const y=110.7+7.43*sin(t*PI)-.011*x*x+2.23*fold-.46*s*t;
    const z=18.9+w+side*(2.5+8.6*t)+t*8.2+3.8*sin(4*t+s);
    return [x,y,z,u*.27,v,.92+.045*fold];
  });
}
function looseEnds(band,build,points,source){
  const p=[],origins=[],weights=[],tint=[],tri=[],uv=[];
  let seed=8701;
  const rnd=()=>(seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296;
  for(let thread=0;thread<482;thread++){
    const tail=thread%2,sign=tail?-1:1;
    const u=rnd(),col=min(columns-1,Math.floor(columns*u)),row=tail?rows:0;
    const i=(row*(columns+1)+col)*3,m=columns*u-col;
    origins.push(i);weights.push(m);
    const d=PI*(2*u-1),a=rnd()*6.28,length=.46+2.88*rnd()**3;
    const w=.038+rnd()*.061,k=.68+.245*rnd(),bend=.24+rnd()*.72;
    for(let j=0;j<=4;j++){
      const s=j/4,f=length*s-.53,l=p.length/3;
      const drift=sin(a+s*2.96)*s*bend;
      const dx=f*cos(a)+drift,dy=f*sin(a)-.29*s+d*.005;
      const offset=[dx,dy,sign*(.79*f+.21*drift)];
      for(const side of [-1,1]){
        for(let v=0;v<3;v++){
          const rest=points[i+v]*(1-m)+points[i+v+3]*m;
          const edge=side*w*(1-.81*s)*(v===0?sin(d+.86):v===1?-cos(d+.86):.18);
          p.push(.001*(rest+offset[v]+edge));
        }
        tint.push(k,k*.91,k*.78);uv.push(s,side);
      }
      if(j)tri.push(l-2,l,l-1,l-1,l,l+1);
    }
  }
  const geometry=new T.BufferGeometry();
  geometry.setIndex(tri);
  for(const [name,array,size] of [['position',p,3],['uv',uv,2],['color',tint,3]])
    geometry.setAttribute(name,new T.Float32BufferAttribute(array,size));
  geometry.computeVertexNormals();
  const mat=new T.MeshStandardMaterial({color:0xdacfba,roughness:1,side:T.DoubleSide,vertexColors:true});
  mat.userData.specular=0;
  const m=build(band,'unravelling',geometry,mat);
  m.castShadow=false;m.frustumCulled=false;
  const start=Float32Array.from(p),att=geometry.attributes.position,delta=new Float32Array(3);
  return ()=>{
    for(let j=0;j<origins.length;j++){
      const i=origins[j],m=weights[j];
      for(let k=0;k<3;k++)delta[k]=(source.array[i+k]-.001*points[i+k])*(1-m)
        +(source.array[i+k+3]-.001*points[i+k+3])*m;
      for(let k=30*j;k<30*(j+1);k+=3){
        att.array[k]=start[k]+delta[0];att.array[k+1]=start[k+1]+delta[1];att.array[k+2]=start[k+2]+delta[2];
      }
    }
    att.needsUpdate=true;
  };
}
let fitted;
export function chin(parent,model,grid,build){
  const band=new T.Group();band.name='opal_chin';parent.add(band);
  const linen=cloth();
  const rest={lidL:0,lidR:0,jaw:0};
  model.animate(rest);
  // The jaw rotates inside the wrap. Interpolating just the two extremes
  // cuts the corner of the mandible. Fit the intermediate openings too.
  if(!fitted){
    fitted=[0,.25,.5,.75,1].map(jaw=>{
      model.animate({...rest,jaw});
      return drape(model.mesh,jaw);
    });
    model.animate(rest);
  }
  const points=fitted[0];
  const binding=grid(band,'binding',linen,columns,rows,(u,v,i,j)=>{
    const k=((columns+1)*j+i)*3;
    const shade=.96+.063*sin(31*u+2*v)-.105*cos(11*v+sin(26*u))-.19*bell(abs(v-.5),.466,.062);
    return [points[k],points[k+1],points[k+2],u*4.34+.008*cos(6*v),v,shade];
  });
  const p=binding.geometry.attributes.position;
  const changed=new Uint8Array(p.count);
  for(const pose of fitted)for(let i=0;i<pose.length;i++){
    if(abs(pose[i]-points[i])>.0001)changed[Math.floor(i/3)]=1;
  }
  const patch=movingPatch(binding.geometry,changed);
  const ends=looseEnds(band,build,points,p);
  knot(band,grid,linen);
  let last=0;
  return jaw=>{
    if(jaw===last)return;
    last=jaw;
    const t=4*min(1,max(0,jaw)),key=min(3,Math.floor(t)),f=t-key;
    const a=fitted[key],b=fitted[key+1];
    for(let j=0;j<patch.points.length;j++){
      const i=3*patch.points[j];
      for(let v=i;v<i+3;v++)p.array[v]=.001*(a[v]+(b[v]-a[v])*f);
    }
    patch.refresh();ends();
  };
}
