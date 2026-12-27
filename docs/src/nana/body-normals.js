// Compile the triangle neighbourhood that can change with a set of facial
// controls. A normal needs the full fan of each affected vertex, including
// unchanged triangles on the edge of a lip or eyelid.
export function movingPatch(geometry,changes){
  const {normal,position}=geometry.attributes;
  const idx=geometry.index.array,p=position.array,n=normal.array;
  const fan=new Uint8Array(position.count),moved=[],faces=[],ring=[];
  for(let i=0;i<changes.length;i++)if(changes[i])moved.push(i);
  for(let j=0;j<idx.length;j+=3){
    const a=idx[j],b=idx[j+1],c=idx[j+2];
    if(changes[a]||changes[b]||changes[c])fan[a]=fan[b]=fan[c]=1;
  }
  for(let i=0;i<fan.length;i++)if(fan[i])ring.push(i*3);
  for(let j=0;j<idx.length;j+=3){
    const a=idx[j],b=idx[j+1],c=idx[j+2];
    if(fan[a]||fan[b]||fan[c])faces.push(a*3,b*3,c*3);
  }
  const points=Uint32Array.from(moved),active=Uint32Array.from(ring),tri=Uint32Array.from(faces);
  const first=active[0],length=active[active.length-1]+3-first;
  const sum=new Float32Array(n.length);
  function upload(attribute){
    // The game may update twice before drawing. Keep the union pending
    // so that a small blink cannot cancel an earlier jaw or wrist pose.
    const ranges=attribute.updateRanges;
    if(ranges.length){
      const r=ranges[0],end=Math.max(r.start+r.count,first+length);
      r.start=Math.min(first,r.start);r.count=end-r.start;
    }else attribute.addUpdateRange(first,length);
    attribute.needsUpdate=true;
  }
  function refresh(){
    sum.fill(0,first,first+length);
    for(let j=0;j<tri.length;j+=3){
      const a=tri[j],b=tri[j+1],c=tri[j+2];
      const vx=p[c]-p[b],vy=p[c+1]-p[b+1],vz=p[c+2]-p[b+2];
      const wx=p[a]-p[b],wy=p[a+1]-p[b+1],wz=p[a+2]-p[b+2];
      const x=vy*wz-vz*wy,y=vz*wx-vx*wz,z=vx*wy-vy*wx;
      sum[a]+=x;sum[a+1]+=y;sum[a+2]+=z;
      sum[b]+=x;sum[b+1]+=y;sum[b+2]+=z;
      sum[c]+=x;sum[c+1]+=y;sum[c+2]+=z;
    }
    for(let j=0;j<active.length;j++){
      const i=active[j],x=sum[i],y=sum[i+1],z=sum[i+2];
      const w=1/(Math.sqrt(x*x+y*y+z*z)||1);
      n[i]=x*w;n[i+1]=y*w;n[i+2]=z*w;
    }
    upload(position);upload(normal);
  }
  return {points,refresh};
}
