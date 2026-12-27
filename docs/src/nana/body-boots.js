// Worn leather lace-ups over the closed stocking feet, attached to the tibiae.
// Longitudinal sections in mm. z, centre x, half width, height at the tongue.
import * as T from 'three';
const {cos,sin,PI,abs,pow,min,max,exp}=Math;
const last=[
 [-126,118,1,44],[-122,118,29,89],[-111,119,45,115],[-97,120,51,126],
 [-77,122,55,140],[-46,123,57,145],[-22,126,56,141],[-8,128,55,134],
 [9,130,55,124],[28,132,56,112],[44,134,58,102],[60,137,61,93],
 [78,139,63,86],[93,140,63,78],[109,141,62,73],[125,142,59,72],
 [142,142,54,70],[155,141,46,65],[166,140,33,58],[173,139,20,46],[177,138,1,29]
];
function at(z){
  let j=1;while(j<last.length-1&&last[j][0]<z)j++;
  const a=last[j-1],b=last[j],t=min(1,max(0,(z-a[0])/(b[0]-a[0])));
  return [a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2]),a[3]+t*(b[3]-a[3])];
}
const square=x=>x*x;
function crown(q,z,height){
  const a=abs(q);
  const seam=111-11*q*q;
  const breakIn=1.7*sin(z*.42+2*q)*exp(-square((z-84)/17));
  const lip=2.8*exp(-square((z-seam)/1.6))-1.4*exp(-square((z-seam+2.6)/1.65));
  const lace=exp(-square((z-28)/51));
  const eyelet=3.6*exp(-square((a-.47)/.093))*lace;
  return 28+(height-28+lip+breakIn+eyelet)*pow(max(0,1-a**2.54),.48);
}
export function boot({s,shin}){
  const pos=[],color=[],idx=[],base=shin.userData.bind;
  const point=(x,y,z,r,g,b)=>{
    pos.push(s*x*.001-base.x,y*.001-base.y,(z+38*s)*.001-base.z);
    color.push(r,g,b);
  };
  function patch(m,n,fn){
    const start=pos.length/3;
    for(let i=0;i<=m;i++)for(let j=0;j<=n;j++){
      const k=start+i*(n+1)+j;
      fn(i/m,j/n);
      if(i<m&&j<n)idx.push(k,k+n+1,k+1,k+1,k+n+1,k+n+2);
    }
  }
  const band=[[0,2,.12],[4,3,.215],[11,3,.283],[14,2,.19],[16,3,.77],[19,4,1.26],
    [21,4,1.03],[22,2,.475],[24,0,.416],[28,0,.63]];
  for(const side of [1,-1]){
    patch(54,band.length-1,(u,t)=>{
      const z=303*u-126,[x,w]=at(z),[h,out,k]=band[Math.round(t*(band.length-1))];
      const flex=6*exp(-square((z+21)/37))+7*pow(u,14);
      const shade=k*(1+.106*sin(z*1.41+s));
      point(x+side*(w+out),h+flex*(1-t),z,.111*shade,.059*shade,.032*shade);
    });
  }
  // Return the welt across the toe and heel, including the narrow
  // end of the vamp, so the reflection never sees daylight through it.
  for(const z of [-126,177]){
    const [x,w,h]=at(z),outward=z>0?1:-1;
    const flex=6*exp(-square((z+21)/37))+(z>0?7:0);
    patch(8,band.length-1,(u,t)=>{
      const [y,out,k]=band[Math.round(t*(band.length-1))];
      const dz=outward*sin(PI*u)*(.47+.31*out);
      point(x+(2*u-1)*(w+out),y+flex*(1-t),z+dz,.111*k,.059*k,.032*k);
    });
    patch(8,6,(u,t)=>{
      const q=sin((u-.5)*PI),y=28+(crown(q,z,h)-28)*t;
      point(x+q*w,y,z+outward*.47*sin(PI*u),.082,.046,.025);
    });
  }
  patch(54,4,(u,t)=>{
    const z=303*u-126,[x,w]=at(z),q=t*2-1;
    point(x+q*(w+2),6*exp(-square((z+21)/37))+7*pow(u,14),z,.008,.005,.004);
  });
  patch(112,32,(u,t)=>{
    const z=303*u-126,[x,w,h]=at(z),q=sin((t-.5)*PI),y=crown(q,z,h);
    const seam=111-11*q*q;
    const thread=exp(-square((z-seam-3)/1.65))*(.6+.4*sin(q*78));
    const dry=.46*exp(-square((z-147)/18))*(.71+.29*sin(32*q+z*.25+s));
    const wear=.83+dry+.045*cos(.912*z+41*t)+.021*sin(81*q-z*.54)
      -.37*exp(-square((z-seam+2)/2.1))+.46*thread-.279*abs(q)**6;
    point(x+w*q,y,z,.109*wear,.056*wear,.031*wear);
  });
  for(let k=0;k<5;k++)for(const side of [-1,1])patch(17,5,(u,t)=>{
    const a=t*PI*2,z=-7+k*14+side*(u-.5)*13,q=(u-.5)*1.16,[x,w,h]=at(z);
    const y=crown(q,z,h)+1.8+side*.97;
    const gain=.64+.3*cos(a)+.1*sin(u*31);
    point(x+w*q,y+1.6*cos(a),z+1.81*sin(a),.051*gain,.032*gain,.019*gain);
  });
  const g=new T.BufferGeometry();
  g.setIndex(idx);g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  g.setAttribute('color',new T.Float32BufferAttribute(color,3));
  g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(pos.length/3*2),2));
  g.computeVertexNormals();
  const material=new T.MeshStandardMaterial({roughness:.426,side:T.DoubleSide,vertexColors:true});
  const mesh=new T.Mesh(g,material);mesh.layers.set(2);mesh.name='leather_boot';
  mesh.receiveShadow=true;
  shin.add(mesh);
  return mesh;
}
