// Soft tissue between the lid margins and the globe, and the lips and oral cavity.
import * as T from 'three';
const {PI,abs,sin,min,max}=Math;
const smooth=x=>(x=min(1,max(0,x)),x*x*(3-2*x));
export function margins(parent,grid,vertices,rest,n,eyes,mouth,eyeX,eyeZ){
  const updates=[];
  function margin(eye,row,cx,sign){
    const line=[];
    for(let k=row*(n+1);k<(row+1)*(n+1);k++)
      if(rest[3*k+2]>.032&&abs(rest[3*k]*1000-cx)<(eye?14.7:26.5))line.push(k);
    const material=new T.MeshStandardMaterial({color:eye?0xca9383:0x9a594e,roughness:eye?.38:.54,side:T.DoubleSide,vertexColors:true});
    if(eye){material.userData.kind='skin';material.userData.translucency=.14}
    const o=grid(parent,eye?'canthus':'labial_fold',material,line.length-1,5,(u,t)=>{
      const shade=eye?.87-.31*t:.51-.45*t;
      return [0,0,0,u,t,shade,shade*.88,shade*.84]
    });
    o.castShadow=false;o.frustumCulled=false;
    updates.push(jaw=>{
      o.visible=eye||jaw>.004;
      if(!o.visible)return;
      const pos=o.geometry.attributes.position;
      for(let j=0;j<=5;j++)for(let i=0;i<line.length;i++){
        const k=line[i],x=vertices.getX(k),y=vertices.getY(k),z=vertices.getZ(k);
        const t=j/5,dx=x-cx*.001;
        if(eye){
          // At the inner end roll the edge into the duct. The full lower
          // margin otherwise turns up through the visible surface of the eye.
          const welt=smooth((abs(x)-abs(cx)*.001+.0084)/.0054);
          pos.setXYZ(j*line.length+i,x-(.032+.238*welt)*dx*t,
            y*(1-.71*t)-sign*.00056*welt*sin(PI*t),z+t*(eyeZ*.001-z)*(.56+.44*t));
        }
        else{
          const arch=smooth((.025-abs(x))/.011),curl=min(.0024,jaw*.013)*arch;
          pos.setXYZ(j*line.length+i,x*(1-.044*t),y-sign*curl*(1-(1-t)**4),z-.009*t*t);
        }
      }
      pos.needsUpdate=true;o.geometry.computeVertexNormals();
    });
  }
  // The caruncle and thin wet fold at each inner corner span the moving
  // margins all the way to the sclera. Preserve their actual convex profile
  // at oblique camera angles and collapse them when the lids meet.
  for(const side of [-1,1]){
    const line=[];
    for(let k=(eyes-1)*(n+1);k<eyes*(n+1);k++){
      const x=rest[k*3]*side*1000;
      if(x>=eyeX-14&&x<=eyeX-4.5&&rest[k*3+2]>.036)line.push(k);
    }
    const inner=new T.MeshStandardMaterial({color:0xffffff,roughness:.267,side:T.DoubleSide,vertexColors:true});
    inner.userData.kind='skin';inner.userData.translucency=.21;
    const fold=grid(parent,'tear_duct',inner,line.length-1,12,(u,v,i)=>{
      const t=(Math.abs(rest[3*line[i]])*1000-eyeX+14)/9.5;
      const pink=1-smooth((t-.15+sin(v*PI)*.053)/.36);
      const tint=.73+.24*sin(v*PI)-.08*smooth(t);
      return [0,0,0,u,v,tint*(.213+.421*pink),tint*(.191+.048*pink),tint*(.174+.022*pink)]
    });
    fold.frustumCulled=false;fold.castShadow=fold.receiveShadow=false;
    updates.push(()=>{
      const p=fold.geometry.attributes.position;
      let gap=0;
      for(let i=0;i<line.length;i++){
        const a=line[i],b=a+n+1,x=vertices.getX(a);
        const top=vertices.getY(a),bottom=vertices.getY(b);
        const k=smooth((Math.abs(x)*1000-eyeX+13.45)/8.6);
        gap=max(gap,top-bottom);
        for(let j=0;j<=12;j++){
          const t=j/12,y=top+(bottom-top)*t;
          const wet=sin(PI*t)*(.00025+.00073*sin(PI*smooth(k/.62)))+.00038*sin(t*PI)*smooth((.92-k)/.54);
          const depth=vertices.getZ(a)*(1-t)+vertices.getZ(b)*t;
          // Overlap the globe by only a fraction of a millimetre at the
          // conjunctiva. A deep recess here casts a triangular black patch.
          const dx=Math.abs(x)-eyeX*.001;
          const sphere=eyeZ*.001+Math.sqrt(max(0,.01328**2-dx*dx-y*y));
          const joint=smooth((k-.24)/.59)*sin(t*PI);
          const z=depth+wet+joint*(sphere-depth-.00073)-.000015;
          p.setXYZ(j*line.length+i,x,y,z);
        }
      }
      fold.visible=gap>.00016;
      p.needsUpdate=true;fold.geometry.computeVertexNormals();
    });
  }
  for(const s of [-1,1]){
    for(const x of [-eyeX,eyeX])margin(true,s>0?eyes-1:eyes,x,s);
    margin(false,s>0?mouth-1:mouth,0,s);
  }
  return jaw=>{for(const update of updates)update(jaw)};
}

