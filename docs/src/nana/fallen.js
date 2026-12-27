// Middle line in the cellar. The cotton, its stain and hem follow one surface
// from the clothesline down to the floor. Motion and two-sided ambient visibility
// come from the Blender solve in blender/up/fall7.py and fall_visibility.py.
import * as T from 'three';

let data, loading;
export function preloadFall(){
  return loading ??= load().catch(e=>{loading=null;throw e});
}

// One subdivision of each quadrilateral. Retain boundary points at the hems.
function refine(src,w,h){
  const cols=2*w-1,rows=2*h-1,stride=cols*4;
  const dst=new Float32Array(stride*rows);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)for(let k=0;k<4;k++){
    const i=(y*w+x)*4+k, j=y*2*stride+x*8+k;
    dst[j]=x&&x<w-1?(src[i-4]+6*src[i]+src[i+4])*.125:src[i];
    if(x<w-1)dst[j+4]=(src[i]+src[i+4])*.5;
  }
  for(let k=0;k<stride;k++){
    let up=dst[k];
    for(let y=0;y<h-1;y++){
      const i=2*y*stride+k, a=dst[i], b=dst[i+2*stride];
      dst[i+stride]=(a+b)*.5;
      if(y)dst[i]=(up+6*a+b)*.125;
      up=a;
    }
  }
  return dst;
}
async function load(){
  const res=await fetch(new URL('../../assets/nana/fallen.bin',import.meta.url));
  if(!res.ok)throw Error('basement cotton '+res.status);
  let raw=await res.arrayBuffer();
  if(new Uint8Array(raw)[0]===31)
    raw=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [count,w,h,scale]=new Uint16Array(raw,0,4),size=w*h,offset=8+count*2;
  if(count!==21||w!==96||h!==57||offset+count*size*7!==raw.byteLength)throw Error('basement cotton dimensions');
  const times=new Uint16Array(raw,8,count);
  const keys=new Int16Array(raw,offset,count*size*3),ao=new Uint8Array(raw,offset+count*size*6);
  const values=new Float32Array(4*size),frames=[];
  for(let f=0;f<count;f++){
    for(let c=0;c<3;c++){
      let delta=0;
      for(let i=0;i<size;i++){
        if(i%w===0)delta=0;
        delta+=keys[(3*f+c)*size+i];
        values[4*i+c]+=delta/scale;
      }
    }
    for(let i=0;i<size;i++)values[4*i+3]=ao[f*size+i]/255;
    frames.push(refine(values,w,h));
  }
  data={frames,times,n:2*w-2,m:2*h-2};
}

// Interpolate the actual hanging pose and yarn colours at the instant of release.
function transfer(layer,n,m,cols,rows){
  const a=layer.array,out=new Float32Array((n+1)*(m+1)*3);
  for(let v=0,k=0;v<=m;v++)for(let u=0;u<=n;u++){
    const x=u*cols/n,y=v*rows/m,r=Math.min(cols-1,Math.floor(x)),s=Math.min(rows-1,Math.floor(y));
    const t=x-r,f=y-s;
    for(let c=0;c<3;c++,k++){
      const i=(s*(cols+1)+r)*3+c,j=i+(cols+1)*3;
      out[k]=(a[i]*(1-t)+a[i+3]*t)*(1-f)+(a[j]*(1-t)+a[j+3]*t)*f;
    }
  }
  return out;
}

export function fallenSheet(ctx,src,add,drop){
  if(!data||ctx.flags.sim||!src.name.startsWith('wash_2_'))return null;
  const {frames,times,n,m}=data;
  src.updateWorldMatrix(true,false);
  const {width,height,widthSegments:cols,heightSegments:rows}=src.geometry.parameters;
  const g=new T.PlaneGeometry(width,height,n,m),p=g.attributes.position,uv=g.attributes.uv;
  const start=transfer(src.geometry.attributes.position,n,m,cols,rows);
  const yarn=transfer(src.geometry.attributes.color,n,m,cols,rows);
  const col=new T.BufferAttribute(new Float32Array(yarn.length),3);
  g.setAttribute('color',col);
  for(const a of [p,g.attributes.normal,col])a.setUsage(T.DynamicDrawUsage);
  for(let i=0;i<p.count;i++)uv.setXY(i,uv.getX(i)*width*3.46,uv.getY(i)*height*3.46);
  new T.BufferAttribute(start,3).applyMatrix4(src.matrixWorld);
  const floor=ctx.plan.levels.basement, x0=ctx.world.lines[1].x;
  const mesh=new T.Mesh(g,src.material);
  mesh.name='fx_fallen';mesh.frustumCulled=false;mesh.castShadow=mesh.receiveShadow=true;
  const box=g.boundingBox=new T.Box3(), sphere=g.boundingSphere=new T.Sphere();
  const N=g.attributes.normal;
  // Centered warp and weft tangents avoid summing every triangle at the hit.
  function finish(){
    const stride=(n+1)*3,A=p.array,D=N.array;
    for(let y=0,i=0;y<=m;y++)for(let x=0;x<=n;x++,i+=3){
      const l=x?i-3:i,r=x<n?i+3:i,t=y?i-stride:i,b=y<m?i+stride:i;
      const ax=A[r]-A[l],ay=A[r+1]-A[l+1],az=A[r+2]-A[l+2];
      const bx=A[t]-A[b],by=A[t+1]-A[b+1],bz=A[t+2]-A[b+2];
      const X=ay*bz-by*az,Y=az*bx-bz*ax,Z=ax*by-bx*ay;
      const length=1/Math.sqrt(X*X+Y*Y+Z*Z+1e-22);
      D[i]=X*length;D[i+1]=Y*length;D[i+2]=Z*length;
    }
    N.needsUpdate=true;
  }
  function pose(ms){
    let j=1;
    while(j<times.length-1&&times[j]<ms)j++;
    const a=frames[j-1],b=frames[j],u=Math.min(1,(ms-times[j-1])/(times[j]-times[j-1])),v=1-u;
    const r=Math.max(0,1-ms/280),wind=r*r*(3-2*r);
    const q=frames[0],xyz=p.array,tint=col.array;
    let xMin=Infinity,xMax=-Infinity,yMin=Infinity,yMax=-Infinity,zMin=Infinity,zMax=-Infinity;
    for(let i=0,k=0;i<xyz.length;i+=3,k+=4){
      xyz[i]=x0+v*a[k]+u*b[k]+wind*(start[i]-x0-q[k]);
      xyz[i+1]=Math.max(floor+.002,floor+v*a[k+2]+u*b[k+2]+wind*(start[i+1]-floor-q[k+2]));
      xyz[i+2]=-1.283-v*a[k+1]-u*b[k+1]+wind*(start[i+2]+1.283+q[k+1]);
      xMin=Math.min(xMin,xyz[i]);xMax=Math.max(xMax,xyz[i]);
      yMin=Math.min(yMin,xyz[i+1]);yMax=Math.max(yMax,xyz[i+1]);
      zMin=Math.min(zMin,xyz[i+2]);zMax=Math.max(zMax,xyz[i+2]);
      const light=wind+(1-wind)*(v*a[k+3]+u*b[k+3]);
      tint[i]=light*yarn[i];tint[i+1]=light*yarn[i+1];tint[i+2]=light*yarn[i+2];
    }
    p.needsUpdate=col.needsUpdate=true;
    box.min.set(xMin,yMin,zMin);box.max.set(xMax,yMax,zMax);
    box.getBoundingSphere(sphere);finish();
  }
  pose(0);add(mesh,{contact:true});
  return {mesh,*run(){
    let ms=0;
    while(ms<1100){
      ms=Math.min(1100,ms+1000*ctx.time.dt);pose(ms);yield 'frame';
    }
  },dispose(){drop(mesh)}};
}
