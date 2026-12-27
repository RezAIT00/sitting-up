// Opal. Measured frontal landmarks in the generated texture, 0.19 mm per pixel at the eyes.
// Sculpt in millimetres with a free back of skull, temples, orbital sockets, nose, mouth and jaw.
import * as T from 'three';
const {PI,sin,cos,sqrt,abs,max,min,pow,exp}=Math;
const clamp=x=>max(0,min(1,x)),smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
const g=(x,c,w)=>exp(-(((x-c)/w)**2));
function profile(v,table){
  let i=1;
  while(i<table.length-1&&table[i][0]<v)i++;
  const [a,...p]=table[i-1],[b,...q]=table[i],t=clamp((v-a)/(b-a));
  return p.map((x,k)=>x+(q[k]-x)*t);
}
function build(parent,name,geo,mat){
  const m=new T.Mesh(geo,mat);m.name='opal_'+name;m.castShadow=m.receiveShadow=true;
  parent.add(m);return m;
}
function grid(parent,name,mat,n,m,fn){
  const geo=new T.BufferGeometry(),pts=[],uv=[],rgb=[],idx=[];
  for(let j=0,i=0;j<=m;j++)for(let k=0;k<=n;k++,i++){
    const [x,y,z,u=k/n,v=1-j/m,r=1,g=r,b=g]=fn(k/n,j/m,k,j);
    pts.push(x*.001,y*.001,z*.001);uv.push(u,v);rgb.push(r,g,b);
    if(k<n&&j<m)idx.push(i,i+n+1,i+1,i+1,i+n+1,i+n+2);
  }
  geo.setIndex(idx);geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  geo.computeVertexNormals();return build(parent,name,geo,mat);
}
const rings=[
  // pixel y, half width, front, nape, centre depth at ears
  [-19,.1,3,3,3],[0,25,34,-29,1],[45,45,56,-55,0],[118,58,69,-73,-1],
  [195,64,76,-83,-2],[290,66,80,-88,-2],[370,67,81,-90,-2],[435,66,79,-92,-3],
  [486,66,77,-91,-4],[555,67,79,-90,-5],[626,66,80,-85,-4],[706,63,81,-77,-4],
  [778,60,82,-65,-1],[852,57,81,-49,4],[912,54,80,-36,11],[956,50,81,-16,18],
  [988,45,81,3,30],[1013,36,80,22,42],[1038,25,76,39,54],[1054,14,71,53,61],[1060,.2,63,63,63]];
function faceDepth(x,y){
  // local Z offsets in millimetres from the cranial envelope
  const u=abs(x),e=g(u,30,17),l=g(u,28,25);
  let z=3*g(u,30,27)*g(y,360,72);                     // brows
  z-=10.4*e*g(y,470,71);
  z+=7.9*g(u,29.7,15)*g(y,503,44);                  // upper lids
  z+=2.8*e*g(y,548,33)-1.8*e*g(y,585,25);
  z+=6.3*g(u,39,20)*g(y,609,83)-1.3*g(u,49,9)*g(y,518,54);
  z+=12*g(x,.4,9.4)*g(y,548,119)+22*g(x,1.8,11.8)*g(y,654,51);
  z+=5*g(x,.9,5.4)*g(y,698,24)+9*g(u,13.7,6)*g(y,678,27);
  z-=4.1*g(u,10.7,3.2)*g(y,696,12)+2.5*g(x,0,14)*g(y,738,16);
  z+=2.1*g(u,3.6,2.6)*g(y,782,41);
  const furrow=18+.067*(y-665)+1.3*sin((y-655)*.021);
  z-=3.4*g(u,furrow,2.9)*g(y,775,137);
  z+=3.9*g(u,furrow+8,8)*g(y,728,154);
  z+=3.8*g(x,0,23)*g(y,824,25)+4*g(x,0,21)*g(y,860,21);
  z-=2.3*g(x,0,24)*g(y,844+x*x*.016,6)+2.7*g(u,23,6)*g(y,855,28);
  z-=2.8*g(x,0,22)*g(y,889,24);
  z+=4.1*g(x,0,22)*g(y,963,62)-2.1*g(u,29,3)*g(y,940,77);
  z+=.85*g(x,-50,2.17)*g(y,594,10);
  return z;
}
function skull(u,v){
  let [w,zf,zb,side]=profile(v,rings);
  const a=(u-.5)*2*PI,co=cos(a),x=w*sin(a);
  const front=co>=0;
  const z=side+(front?(zf-side)*pow(co,.83):(zb-side)*(-co))
    +(front?faceDepth(x,v)*smooth(co*3.1):0);
  const y=(501-v)*.19;
  const texX=638+x/.19;
  const edge=smooth((.39-co)/.48);
  const k=.97-.21*edge-.35*smooth((v-981)/82);
  return [x,y,z,texX/1254,1-max(3,v)/1254,k,k*1.015,k*1.026];
}
// Keep distinct rows above and below the two cuts. The painted pupils and gap
// between her lips never reach the surface. Lid margins travel along the sclera.
const eyeX=30.05,eyeZ=55.75,eyeRadius=13.28;
const coinX=30.68,coinY=.21,coinZ=72.75,coinYaw=.263,coinPitch=-.042;
function features(parent,mat){
  const n=312, rows=[];
  function strip(a,b,count){for(let j=0;j<=count;j++)rows.push(a+(b-a)*j/count)}
  strip(-19,427,68);strip(430,501,26);const eyes=rows.length;
  strip(501,584,25);strip(587,808,50);strip(810,844,13);const mouth=rows.length;
  strip(844,898,18);strip(901,1060,35);
  const num=rows.length*(n+1),lid=new Float32Array(num),socket=new Float32Array(num);
  const lip=new Float32Array(num),drop=new Float32Array(num),cheek=new Float32Array(num);
  const index=[];
  const mesh=grid(parent,'face',mat,n,rows.length-1,(s,t,i,j)=>{
    // Concentrate geometry over the width of the actual face.
    const u=s-.087*sin((s-.5)*2*PI),v=rows[j];
    let [x,y,z,tx,ty,k]=skull(u,v);
    const l=j*(n+1)+i,front=z>32,e=abs(x)-eyeX;
    const upper=j<eyes;
    const ridge=pow(max(0,1-(e/12.25)**2),.73);
    const onLid=front&&abs(e)<17&&abs(v-501)<90;
    if(onLid){
      const w=g(v,501,37);
      const skew=-.19-e*.072+.27*sin(e*.26);
      const rim=skew-1.53*ridge;
      const cx=abs(x)<30?1.05:1;
      // Sample skin outside the original eye aperture, even when fully closed.
      const vTex=(501-v)*.19+(skew+(upper?3.38:-2.86)*ridge*cx)*w;
      ty=1-(501-vTex/.19)/1254;
      y+=rim*w;
      lid[l]=ridge*(upper?9.08:-2.49)*w;
      socket[l]=smooth((17-abs(e))/4.8)*g(v,501,71);
      if(j===eyes||j===eyes-1)k*=1-.33*ridge;
    }
    const below=j>=mouth;
    if(front&&v>695){
      const r=smooth((25-abs(x))/6),arch=pow(max(0,1-(x/24)**2),.56);
      const seam=g(v,844,37);
      const crease=(.49-.0091*x*x+.295*sin(x*.29))*seam;
      y+=crease*r;
      ty=1-(v-crease*r/.19+(below?3.2:-3.2)*seam*r)/1254;
      // Both margins meet on the same falling arc at the corners. Beyond
      // the commissure the fold tapers out along the loose cheek.
      const corner=18*(1-arch)*smooth((43-abs(x))/14);
      lip[l]=seam*(arch*(below?-4.6:6.2)-corner);
      drop[l]=below?smooth((61-abs(x))/32)*(1-.29*smooth((v-921)/120)):0;
      if(below&&seam>.001)drop[l]*=1-seam*(1-arch);
      cheek[l]=smooth((v-696)/128)*g(abs(x),31,11);
    }
    if(i<n&&j+1<rows.length&&j!==eyes-1&&j!==mouth-1)index.push(l,l+n+1,l+1,l+1,l+n+1,l+n+2);
    return [x,y,z,tx,ty,k,k*1.011,k*1.019]
  });
  mesh.geometry.setIndex(index);
  const vertices=mesh.geometry.attributes.position,rest=vertices.array.slice();
  const eyeballs=[-1,1].map(side=>globe(parent,side));
  const inside=new T.Group();parent.add(inside);
  const lining=new T.MeshStandardMaterial({color:0x542220,roughness:.866,metalness:.846,side:T.DoubleSide,vertexColors:true});
  const throat=grid(inside,'mouth',lining,74,43,(u,v)=>{
    const x=2*u-1,y=2*v-1;
    const inset=6*(1-x*x)*(1-y*y);
    const width=26.2*(1-.27*smooth((y-.15)/.85));
    const ridges=.62*sin(30*y+4*x*x)*g(y,-.61,.25);
    const soft=.035+.47*y*y+.149*abs(x)+.08*ridges;
    return [x*width,-y*36,65-12*x*x-10*smooth((y-.34)/.58)-inset+ridges,u,v,soft,soft*.81,soft*.71];
  });
  // A little raking torch light hits the tongue, the lower gum and a wet edge.
  // They descend with the lower jaw. The back of the mouth stays in deep shade.
  const base=new T.Group();inside.add(base);base.position.y=-.065;
  const flesh=new T.MeshStandardMaterial({color:0x6b3530,roughness:.46,metalness:.48,side:T.DoubleSide,vertexColors:true});
  for(const side of [-1,1])grid(base,'inner_cheek',flesh,25,40,(u,v)=>{
    const k=sin(v*PI),x=side*(23.4-5.74*sin(PI*u)-8.0*v*v);
    const y=1-v*57+.64*cos(11*v+3*u);
    const z=50+14.8*u+1.03*sin(18*v+3*u)*k-4*smooth((v-.44)/.31);
    const shade=(.026+.19*u*u)*k;
    return [x,y,z,u,v,shade,shade*.73,shade*.68];
  });
  grid(base,'tongue',flesh,88,26,(u,v)=>{
    const s=u*2-1,x=s*16.6;
    const lobe=1.4*g(abs(x),6.4,5.6)-.84*g(x,.36,1.2);
    const y=-37.9+3.4*sin(v*PI)+lobe-9*s*s-18*v+.6*sin(7*s+3*v);
    const z=58.7+10.3*sin(v*PI*.76)-5*s*s+.17*sin(66*s+77*v)*sin(108*v);
    const shade=.094+.48*sin(PI*v)**2*(1-s*s);
    return [x,y,z,u,v,shade,shade*.85,shade*.81];
  });
  grid(base,'gum',flesh,70,15,(u,v)=>{
    const x=(u-.5)*32,k=.3+.32*sin(v*PI);
    return [x,-54+.023*x*x-6*v+.41*sin(x*1.13),68.5-.024*x*x+1.48*sin(v*PI),u,v,k,k*.81,k*.74];
  });
  const saliva=new T.MeshStandardMaterial({color:0x803f37,roughness:.216,metalness:.38,side:T.DoubleSide,vertexColors:true});
  grid(base,'moisture',saliva,51,5,(u,v)=>{
    const x=-13+18.3*u;
    return [x,-53.8+.023*x*x-.78*v+.4*sin(x*1.13),69.37-.024*x*x+.28*sin(v*PI),u,v,.39];
  });
  const bone=new T.MeshStandardMaterial({color:0xb09f85,roughness:.55,vertexColors:true,side:T.DoubleSide});
  const teeth=[];
  for(const [cx,w,h,angle] of [[-17,4.8,3.3,-.23],[-10.8,5.74,4,.14],[-3.7,7.9,5.09,-.1],[3.9,6.6,4.48,.19],[10.61,5,3.63,.05],[18.7,4,2.68,.35]]){
    const tooth=grid(inside,'enamel',bone,18,14,(u,v)=>{
      const a=2*PI*(u-.5),k=.98-.18*v-.17*v**8;
      const x=cx+w*.53* Math.sign(sin(a))*abs(sin(a))**.59*k;
      const z=72.7-.027*x*x+1.73*cos(a)-.82*v*v;
      const y=-62-h*v+angle*(cx-x)-.41*cos(a)-.34*sin(5*a+cx)*v**4;
      return [x,y,z,u,v,.35+.18*v-.1*g(v,.06,.15)];
    });
    teeth.push(tooth);
  }
  let prev='';
  function animate(cfg){
    const jaw=clamp(cfg.jaw),left=cfg.coin2?0:clamp(cfg.lidL),right=cfg.coin1?0:clamp(cfg.lidR);
    const key=[left,right,jaw,!!cfg.coin1,!!cfg.coin2].join();
    for(let i=0;i<2;i++){
      const side=i?1:-1;
      const lock=cfg.gaze??0;
      eyeballs[i].rotation.set(-((cfg.gazeY??0)+.089*(1-lock)),(cfg.gazeX??0)-side*(.015+lock*.073),0,'YXZ');
    }
    if(prev===key)return;
    prev=key;
    for(let l=0,i=0;i<rest.length;l++,i+=3){
      if(!socket[l]&&!drop[l]&&!lip[l]&&!cheek[l])continue;
      let x=rest[i]*1e3,y=rest[i+1]*1e3,z=rest[i+2]*1e3;
      if(socket[l]){
        const e=abs(x)-eyeX;
        y+=lid[l]*(x<0?right:left);
        const r2=eyeRadius**2-e*e-y*y;
        const surface=eyeZ+sqrt(max(0,r2))+1.20;
        const w=socket[l]*smooth((r2+19)/50);
        // Keep the inner corner attached to the bridge. Forcing all of the
        // surrounding skin onto the globe leaves a circular crease in side light.
        const rim=smooth((13-abs(e))/7.2)*smooth(abs(lid[l])/2.15);
        z+=(max(surface,z-2.4*rim)-z)*w;
        if(r2>0)z=max(z,surface-.32);
        if(x<0?cfg.coin1:cfg.coin2){
          // Press the closed lid underneath the stamped coin. Round the edge
          // back into the eyebrow and tear duct, which are higher than the lid.
          const dx=abs(x)-coinX,dy=y-coinY,dz=z-coinZ;
          const axial=dx*sin(coinYaw)+cos(coinYaw)*(dz*cos(coinPitch)-dy*sin(coinPitch));
          const radial=sqrt(max(0,dx*dx+dy*dy+dz*dz-axial*axial));
          const band=smooth((14.72-radial)/4.13);
          z-=band*max(0,axial+1.16)/(cos(coinYaw)*cos(coinPitch));
        }
      }
      x+=jaw*.93*Math.sign(x)*cheek[l];
      y+=jaw*(lip[l]-53*drop[l]);z-=jaw*(6*drop[l]+5*cheek[l]+.32*abs(lip[l]));
      vertices.setXYZ(l,.001*x,.001*y,.001*z);
    }
    vertices.needsUpdate=true;mesh.geometry.computeVertexNormals();
    inside.visible=jaw>.002;
    throat.scale.y=.07+.91*jaw;throat.position.y=-.065-.026*jaw;
    base.visible=jaw>.18;base.scale.y=jaw;
    for(const tooth of teeth)tooth.visible=jaw>.17;
  }
  return {animate,mesh};
}
function globe(parent,side){
  const group=new T.Group();parent.add(group);group.position.set(side*eyeX*.001,0,eyeZ*.001);
  const mat=new T.MeshStandardMaterial({color:0xffffff,vertexColors:true,roughness:.225,metalness:.021,side:T.DoubleSide});
  mat.userData.translucency=.12;
  // The pupil is recessed below the optically smooth corneal cap. Pigment lives in radial fibres.
  grid(group,'eye',mat,161,70,(u,v)=>{
    const a=2*PI*u,b=v**1.27*PI,r=eyeRadius*sin(b),iris=b<.482;
    const x=r*cos(a),y=r*sin(a),z=eyeRadius*cos(b)+.61*g(b,.01,.36);
    const thread=.19*sin(92*a+1.24*sin(6*r+3*a))+.13*sin(162*a-1.8*r)+.051*cos(31*a+6*r);
    const rim=.52+.48*smooth((6.08-r)/.73),sap=(.68+thread+.24*g(r,3.48,.61))*rim;
    const pupil=smooth((r-2.17)/.42);
    const wet=.438+.244*cos(b*1.96)+.041*sin(14*b+3*a),vein=.102*pow(abs(sin(a*23+sin(8*a+11*b))),19)*smooth((b-.38)/.21);
    const rgb=iris?[.003+.115*sap*pupil,.002+.133*sap*pupil,.002+.122*sap*pupil]:
      [wet*.53+vein*.42,wet*.474-vein,wet*.433-vein*.68];
    return [x,y,z,u,v,...rgb];
  });
  return group;
}
function hair(parent,map){
  // Hairline at the visible border in the portrait. Each curved clump overlaps
  // the opaque scalp, ending on its own row of soft flyaways.
  const capMat=new T.MeshStandardMaterial({map,roughness:.76,side:T.DoubleSide,vertexColors:true});
  const cap=(a,t)=>{
    const k=cos(a),q=sin(a);
    const rim=1.94-1.04*k+.074*sin(4*a+.8)+.127*g(a,.063,.172);
    const b=rim*t,drift=1+.042*sin(9*a+3*b)*sin(b)+.03*cos(6*a-4*b)*sin(b);
    const sweep=smooth((t-.682)/.318);
    const x=(82.5-13*sweep)*q*sin(b)*drift;
    const y=111*cos(b)-6+3.7*sin(9*a-5*b)*sin(b);
    const z=(110-25*sweep)*k*sin(b)*drift-5;
    return [x,y,z];
  };
  grid(parent,'scalp',capMat,135,51,(u,t)=>{
    const a=PI*2*(u-.5),[x,y,z]=cap(a,t);
    const k=.78+.09*sin(142*u+14*t)+.051*cos(207*u-33*t);
    // Keep the part continuous even as the two waves curl in opposite directions.
    return [x,y,z,(640+4.92*x)/1254,1-max(3,Math.min(92,448-y*4.66))/1254,k,k,k*1.016];
  });
  let seed=8183;const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
  const width=512,height=128,alpha=new Uint8Array(width*height*4);
  for(let i=0;i<96;i++){
    const a=random()*width,b=1+random()*7,p=2*PI*random(),bend=random()*32-16;
    for(let j=0;j<height;j++){
      const v=j/(height-1),x=a+sin(p+5.7*v)*b+bend*v*v;
      for(let l=-2;l<=2;l++){
        const ix=Math.round(x)+l;if(ix<0||ix>=width)continue;
        const q=(j*width+ix)*4;
        const opa=207*g(ix,x,1.01)*smooth((1-v)/.21)*smooth(v/.163)*smooth(a/48)*smooth((width-a)/49);
        if(opa>alpha[q+3]){alpha[q]=245;alpha[q+1]=240;alpha[q+2]=228;alpha[q+3]=opa}
      }
    }
  }
  const tex=new T.DataTexture(alpha,width,height);
  tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;
  const hairMat=new T.MeshStandardMaterial({map:tex,roughness:.87,side:T.DoubleSide,transparent:true,depthWrite:false,vertexColors:true});
  const pts=[],idx=[],rgb=[],uv=[];
  for(let j=0;j<260;j++){
    const s=j%2?1:-1,a=.084+s*(j<210?random()*1.965:random()*.28),w=.08+.201*random();
    const drift=s*(.39+random()*.89),t0=.73+random()*.292;
    const lift=3.6+random()*(j%9?5.7:12.6),curl=.26+random()*.4;
    const k=.206+random()*.35,frizz=.058*random();
    for(let i=0;i<=16;i++)for(let m=0;m<=3;m++){
      const t=i/16,q=m/3,theta=a+drift*t+w*(q-.5)+frizz*sin(11*t);
      const [x,y,z]=cap(theta,t0-curl*sin(t*1.823)+.023*sin(t*8+j)*sin(PI*t));
      const h=lift*sin(t*PI)+.96;
      const l=pts.length/3;
      pts.push(x*.001*(1+h/84),y*.001*(1+h/97),z*.001*(1+h/92));
      rgb.push(k,k*.974,k*.955);uv.push(q,t);
      if(m&&i)idx.push(l-5,l-1,l,l-5,l,l-4);
    }
  }
  const geo=new T.BufferGeometry();geo.setIndex(idx);
  for(const [key,values,count] of [['position',pts,3],['color',rgb,3],['uv',uv,2]])geo.setAttribute(key,new T.Float32BufferAttribute(values,count));
  geo.computeVertexNormals();const clumps=build(parent,'cotton_fine_hair',geo,hairMat);clumps.castShadow=false;
  // Separate, tapered flyaways catch the warm rim past the edge of the cards.
  const strand=new T.MeshStandardMaterial({color:0xcfbfa8,roughness:.76,side:T.DoubleSide,vertexColors:true});
  const verts=[],tones=[],tris=[];
  for(let i=0;i<216;i++){
    const side=i%2?1:-1,a=side*(random()*1.74+.03),drift=side*(.19+random()*.94);
    const t0=.74+.26*random(),turn=random()*PI*2,curve=.14+random()*.46;
    const length=8+random()*14,shade=.31+random()*.58;
    for(let j=0;j<=19;j++){
      const t=j/19,d=a+drift*t+.036*sin(turn+t*8);
      const [x,y,z]=cap(d,t0-curve*sin(1.93*t)+.032*cos(8*t+turn));
      const h=length*(sin(t*PI)**.7)+1.12*sin(turn+16*t)-1.3;
      const width=.082*(1-t*t);
      for(const s of [-1,1]){
        verts.push(.001*(x*(1+h/80)+width*s*sin(d+turn)),.001*(y*(1+h/98)+width*s*cos(d+turn)),.001*z*(1+h/90));
        tones.push(shade,shade,shade);
      }
      const l=verts.length/3-1;
      if(j)tris.push(l-3,l-1,l-2,l-2,l-1,l);
    }
  }
  const fringe=new T.BufferGeometry();fringe.setIndex(tris);
  fringe.setAttribute('position',new T.Float32BufferAttribute(verts,3));
  fringe.setAttribute('color',new T.Float32BufferAttribute(tones,3));
  fringe.setAttribute('uv',new T.BufferAttribute(new Float32Array(verts.length/3*2),2));
  fringe.computeVertexNormals();build(parent,'flyaways',fringe,strand).castShadow=false;
}
function chin(parent,map){
  const band=new T.Group();band.name='opal_chin';parent.add(band);
  const linen=new T.MeshStandardMaterial({map,side:T.DoubleSide,color:0xe0d3b5,roughness:.92,vertexColors:true});
  linen.userData.translucency=.29;
  const shape=[[0,0,-108,74],[.08,15,-107,73],[.15,29,-103,70],[.21,41,-96,61],[.30,51,-80,48],[.39,57,-63,39],
    [.51,64,-38,29],[.65,68,-8,21],[.79,66,20,12],[.94,63,48,3],[1,61,59,-15]];
  const binding=grid(band,'binding',linen,212,23,(u,v)=>{
    const a=2*u-1,d=abs(a),[x,y,z]=profile(d,shape),w=v-.5;
    const front=smooth((.39-d)/.31);
    const strand=1.27*sin(14*v+2*u+1.6*sin(19*u))+.45*sin(31*v+11*u);
    const roll=.8*g(abs(w),.442,.042),wear=.96+.066*sin(v*14+u*8)-.14*g(abs(w),.43,.053)+.04*cos(63*u);
    const k=wear*(.82+.16*front);
    const fit=4.2*g(d,.343,.142)+1.89*g(d,.62,.21);
    // The tape wraps from the jaw angle onto the cheek, through the hair.
    return [Math.sign(a)*(x-fit+(8.6*w+strand+.91*roll+1.22*sin(26*u))*(1-front)),
      y+(strand+roll)*front+2.2*sin(14*u+v)-w*(front*13+3)+1.7*front,z+6.8*front-22*w+1.2*sin(7*u+10*v)+.7*strand,u*2.8,.37+.116*v,k]
  });
  const tips=[];
  for(let i of [-1,1]){
    const end=grid(band,'tie',linen,19,43,(u,v)=>{
      const x=20*(u-.5)+i*(10+15*v)+8*sin(4*v-i*.51),y=-101-v*(54+9*i)+.8*sin(u*14+v);
      const z=51+16*cos(6*v+.82*i)-v*14+2*sin(u*11+i*2*v);
      return [x,y,z,.3+.146*u,.43*v,.76+.096*sin(u*11+i*2*v)]
    });
    tips.push(end)
  }
  const rest=binding.geometry.attributes.position.array.slice(),p=binding.geometry.attributes.position;
  let last=-1;
  return (jaw)=>{
    if(jaw===last)return;last=jaw;
    for(let i=0;i<p.count;i++){
      const a=1-Math.abs((i%213)/106-1),bend=smooth((a-.48)/.44)*jaw;
      p.setXYZ(i,rest[3*i],rest[3*i+1]-.037*bend,rest[3*i+2]-.005*bend);
    }
    p.needsUpdate=true;binding.geometry.computeVertexNormals();
    for(const end of tips)end.position.y=-.045*jaw;
  };
}
function copper(parent){
  const coin=new T.Group();
  const metal=new T.MeshStandardMaterial({color:0xae5c37,metalness:.69,roughness:.38});
  const blank=build(coin,'penny',new T.CylinderGeometry(.009525,.009525,.0015,48),metal);
  blank.rotation.x=PI/2;
  const rim=build(coin,'rim',new T.TorusGeometry(.00903,.00022,6,48),metal);rim.position.z=.00077;
  const relief=build(coin,'relief',new T.SphereGeometry(.004,16,10),metal);relief.scale.set(.74,1.25,.095);relief.position.z=.00083;
  parent.add(coin);return coin;
}
async function herRightHand(root,map){
  const bytes=await (await fetch(new URL('../../assets/nana/hand.bin',import.meta.url))).arrayBuffer();
  const [n,k]=new Uint32Array(bytes,0,2), xyz=new Float32Array(bytes,8,6);
  const p=new Float32Array(bytes,32,3*n);
  const geo=new T.BufferGeometry(),uv=new T.BufferAttribute(new Float32Array(n*2),2);
  const col=new T.BufferAttribute(new Float32Array(n*3),3);
  for(let i=0;i<n;i++){
    const x=p[3*i],y=p[3*i+1],z=p[3*i+2];
    const line=.05*g(z+.48*x,-.447,.0022)+.076*g(z+.69*x,-.455,.0014);
    const a=.76+.19*smooth((y-.212)/.029);
    // Lateral forehead and temple skin contain the same small freckles as her hands.
    uv.setXY(i,.475+x*1.18,.812+(z+.39)*.87);
    col.setXYZ(i,a-line,a-.045,a-.018);
  }
  geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('color',col);geo.setAttribute('uv',uv);
  geo.setIndex(new T.BufferAttribute(new Uint16Array(bytes,32+n*12,k),1));geo.computeVertexNormals();
  const hand=build(root,'hand_R',geo,new T.MeshStandardMaterial({map,roughness:.72,side:T.DoubleSide,vertexColors:true}));
  const gold=new T.MeshStandardMaterial({color:0xd2a147,metalness:.69,roughness:.28});
  const ring=build(hand,'wedding_band_R',new T.TorusGeometry(.0082,.0015,10,40),gold);
  ring.position.fromArray(xyz);
  ring.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),new T.Vector3().fromArray(xyz,3).normalize());
  hand.position.y=.027;
  return hand;
}
// Angle, jaw, left and right lid, line of sight, pitch, yaw, roll, framing,
// horizontal and vertical offset, coin position and the strip drawn into her mouth.
const studies=[
  [.92,.86,.83,-.13,.645,-.111,.13,-.075,.849,.014,.029,0,0],
  [.79,.54,.74,.28,-.08,-.09,.19,.21,.84,-.019,.031,1,0],
  [.96,.93,.75,.064,.12,.029,-.13,3.05,.87,-.013,.022,0,0],
  [.90,.58,.29,.33,.09,-.147,-.11,-.184,.84,.008,.022,0,1],
  [.045,.96,.94,-.31,.14,.034,.27,-.061,.79,.046,-.002,0,0],
  [.80,.05,.05,.0,.0,.077,-.15,-.16,.967,.019,.026,2,0],
  [.28,.88,.90,.0,-.063,.15,-.28,.45,.73,-.021,.008,0,0],
  [.88,.89,.5,-.14,.63,-.035,.24,2.81,.92,.031,.024,0,1],
];
// Penny left on her right eye, wet cotton, eyes rolled up, then upside down.
const releaseOrder=[1,3,0,2];
function drawnIn(parent,tex){
  const wet=new T.MeshStandardMaterial({map:tex,roughness:.67,side:T.DoubleSide,vertexColors:true});
  wet.userData.translucency=.27;
  const fold=grid(parent,'wet_fold',wet,124,88,(u,v)=>{
    const t=2*u-1,r=.59*t+.41*t*t*t;
    const x=r*156;
    const y=-51.4-.213*x-.006*x*x+3*sin(.04*x)-v*179;
    // The upper lip and incisors support the flat selvedge. Only the loose
    // cotton below them can move into the opening, even at maximum jaw drop.
    const radius=Math.hypot((x-.073*(y+91))/20,(y+92)/25);
    const gate=smooth((1.04-radius)/.66);
    const pulled=gate*(.851+.13*g(x+.23*(y+91),0,8)+.033*sin(.53*x+.31*y));
    const across=x+.15*(y+86)+6*sin(.034*x+.017*y);
    const lift=sin(.24*across+.044*y)*3.8+1.7*cos(.41*across+.049*y);
    const rest=94.5-(.0053-.0038*smooth((-y-96)/69))*x*x;
    const pinch=5.4*g(y+.38*x,-91,5)-3.9*g(y+.32*x,-98,5);
    const z=rest-29*pulled+pinch*smooth((abs(x)-11)/11)*g(x,0,63)+lift*(.4+smooth((-y-80)/72));
    const wet=.827-.51*pulled-.117*g(y,-90,26)*g(x,0,29)-.113*g(v,.023,.009);
    return [x,y,z,u*1.1,v*.61,wet];
  });
  fold.visible=false;return fold;
}
function closer(group,fold,model,strap,coins,penny,shoulders){
  const look=new T.Quaternion(),euler=new T.Euler();
  // The model is in camera space only for placement. It stays in the light field
  // and shadow pass. There is no approach animation or scaling of the face.
  return (camera,kind,t,index)=>{
    const [open,L,R,dx,dy,pitch,yaw,roll,frame,px,py,coin,cloth]=studies[index??releaseOrder[kind]];
    const step=smooth((t-.061)/.032),second=smooth((t-.207)/.024),third=smooth((t-.297)/.027);
    const convulse=.72*step-.86*second+.48*third;
    const jaw=clamp(open+(.028+open*.079)*convulse);
    group.visible=true;shoulders.visible=true;fold.visible=!!cloth;
    model.animate({lidL:L+.062*convulse,lidR:R-.045*step+.114*second,jaw,gaze:1,
      gazeX:dx-.104*step+.187*second,gazeY:dy+.104*second-.071*third,coin1:coin>0,coin2:coin===2});
    strap(jaw);
    for(let i=0;i<2;i++){
      coins[i].visible=coin>i;if(coin>i)penny(i);
    }
    camera.updateWorldMatrix(true,false);
    const z=.079+frame*(.109+.012*open)/Math.tan(camera.fov*PI/360);
    group.position.set(px+.0021*convulse,py*(cos(roll)>0?1:-1)+.0017*second,-z);
    group.position.applyMatrix4(camera.matrixWorld);
    camera.getWorldQuaternion(look);
    euler.set(pitch+.033*convulse,yaw-.042*step+.055*second,roll+.023*second,'YXZ');
    group.quaternion.setFromEuler(euler).premultiply(look);
  };
}
let texture;
export async function makeHead(ctx={}){
  const map=await(texture??=new T.TextureLoader().loadAsync(new URL('../../assets/nana/opal.webp',import.meta.url).href));
  map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
  const outer=new T.Group(),group=new T.Group();group.name='opal_head';outer.add(group);
  const hand=await herRightHand(outer,map);
  hand.visible=false;
  const skin=new T.MeshStandardMaterial({map,color:0xdaebf5,roughness:.77,vertexColors:true,side:T.DoubleSide});
  skin.userData.translucency=.184;
  const model=features(group,skin);
  const muslin=await new T.TextureLoader().loadAsync(new URL('../../assets/nana/cotton.webp',import.meta.url).href);
  muslin.colorSpace=T.SRGBColorSpace;muslin.wrapS=muslin.wrapT=T.RepeatWrapping;
  const neck=grid(group,'neck',skin,70,38,(u,v)=>{
    const a=(u-.5)*2*PI,r=45+1.3*cos(v*8)+1.2*sin(4*v+a*6)+26*smooth(v),d=33+24*v;
    return [r*sin(a),-66-v*125,d*cos(a)-2-4*smooth(v),(638+sin(a)*224)/1254,1-(974+Math.min(v,.566)*456)/1254,.69+.188*sin(v*PI)];
  });
  for(const side of [-1,1])grid(group,'ear',skin,30,42,(u,v)=>{
    const a=(u-.5)*2*PI;
    return [side*(58+(16+4*cos(v*PI))*sin(a)*sin(v*PI)),-3-v*60,7+14*cos(a)*sin(v*PI)+1.5*sin(v*PI*3),
      (638+side*(354+36*sin(a)))/1254,1-(546+245*v)/1254,.79];
  });
  hair(group,map);const strap=chin(group,muslin);
  // Scalloped nightdress and its gathered neckline disappear under the top fold.
  const lawn=new T.MeshStandardMaterial({color:0xc8c0ae,roughness:.96,side:T.DoubleSide,vertexColors:true});
  const shoulders=grid(group,'nightdress',lawn,122,60,(u,v)=>{
    const theta=(u-.5)*2*PI,f=sin(theta),c=cos(theta);
    const k=smooth(v*2.3),amp=2+6*k;
    const width=56+k*137,depth=61+37*k+amp*(.41*cos(theta*19+v*4)+.31*sin(27*theta-7*v)+.24*cos(45*theta+v*2));
    const x=f*width,y=-105-16*max(0,c)**2*(1-v)-v*205-4*cos(7*theta+v*3),z=depth*c-13-22*k;
    return [x,y,z,u,v,.82+.08*cos(27*theta+3*v)+.045*sin(53*theta-6*v)];
  });
  grid(group,'gathers',lawn,174,11,(u,v)=>{
    const t=(u-.5)*2*PI,c=cos(t);
    const r=57+v*12+cos(33*t)*1.5;
    return [sin(t)*r,-103-16*max(0,c)**2-13*v-2*sin(t*33)-4*cos(7*t),r*c-13+1.2*sin(73*t),u,v,.89+.07*cos(21*v+t*5)];
  });
  const fold=drawnIn(group,muslin);
  const coins=[copper(group),copper(group)];
  for(let i=0;i<2;i++){
    const s=i?1:-1;coins[i].position.set(coinX*.001*s,coinY*.001,coinZ*.001);
    coins[i].rotation.set(coinPitch,s*coinYaw,0);coins[i].visible=false;
  }
  const minted=[false,false];
  function penny(i){
    if(minted[i])return;
    const node=ctx.objects?.get?.('dy_penny_'+(i+1));
    if(!node||!node.getObjectByProperty('isMesh',true))return;
    const coin=new T.Group();
    node.updateWorldMatrix(true,true);
    const local=node.matrixWorld.clone().invert();
    node.traverse(o=>{
      if(!o.isMesh)return;
      const m=o.material.src??o.material.userData?.sit?.src??o.material;
      const copy=m?.isMeshStandardMaterial?m.clone():new T.MeshStandardMaterial({color:0x9e512d,metalness:.72,roughness:.43});
      const stamp=build(coin,'wheat_'+(i+1),o.geometry.clone(),copy);
      stamp.applyMatrix4(local.clone().multiply(o.matrixWorld));
    });
    coin.rotation.set(PI/2,0,i?-.41:.47,'ZXY');
    coins[i].children.forEach(o=>o.visible=false);coins[i].add(coin);
    minted[i]=true;
  }
  function sample(bed,s,settings) {
    fold.visible=false;
    group.visible=s.reveal>.02;
    hand.visible=bed&&s.reveal>.42&&s.sit<.08;
    if(!group.visible)return;
    const a=s.sit*1.49;
    shoulders.visible=bed;
    neck.visible=true;
    if(bed) {
      group.position.set(0,.12+.054*cos(a)+.65*sin(a),-.65*cos(a)+.054*sin(a));
      group.rotation.set(a-PI/2,s.turn,0,'XYZ');
    }else{
      group.position.set(0,1.475-.332*s.chair-.112*s.lean,.059+.35*s.lean);
      group.rotation.set(.48*s.lean,s.turn,0,'XYZ');
    }
    coins[0].visible=!!settings.coin1;coins[1].visible=!!settings.coin2;
    if(settings.coin1)penny(0);if(settings.coin2)penny(1);
    model.animate(settings);strap(settings.jaw);
  }
  const close=closer(group,fold,model,strap,coins,penny,shoulders);
  function caught(kind,t,index){
    hand.visible=false;
    close(ctx.camera,kind,t,index);
  }
  return {group:outer,sample,caught,model:group};
}
