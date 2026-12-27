// Lightweight synchronous fallbacks while the cloth caches stream in.
import * as T from 'three';

const {sin,cos,exp,pow,PI,abs,max,min}=Math;
const bell=(a,b,w)=>exp(-(((a-b)/w)**2));
const sat=x=>max(0,min(1,x));
function patch(parent,name,U,V,material,sample) {
  const geo=new T.BufferGeometry(), n=(U+1)*(V+1);
  const p=new T.BufferAttribute(new Float32Array(n*3),3).setUsage(T.DynamicDrawUsage);
  const uv=new T.BufferAttribute(new Float32Array(n*2),2), idx=[];
  const rgb=new T.BufferAttribute(new Float32Array(n*3),3);
  for(let v=0,i=0;v<=V;v++)for(let u=0;u<=U;u++,i++){
    uv.setXY(i,u/U,1-v/V);
    if(u<U && v<V)idx.push(i,i+U+1,i+1,i+1,i+U+1,i+U+2);
  }
  geo.setIndex(idx);geo.setAttribute('uv',uv);geo.setAttribute('position',p);geo.setAttribute('color',rgb);
  const mesh=new T.Mesh(geo,material);
  mesh.name=name;mesh.castShadow=true;mesh.receiveShadow=true;mesh.frustumCulled=false;
  parent.add(mesh);
  return {mesh,pose(state) {
    for(let v=0,i=0;v<=V;v++)for(let u=0;u<=U;u++,i++){
      const [x,y,z,c]=sample(u/U,v/V,state);
      p.setXYZ(i,x,y,z);rgb.setXYZ(i,c,c*.986,c*.952);
    }
    p.needsUpdate=rgb.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
  }};
}
function curve(y,points) {
  let i=1;while(i<points.length-1 && points[i][0]<y)i++;
  const [a,x,z,q]=points[i-1],[b,X,Z,Q]=points[i],s=sat((y-a)/(b-a));
  return [x+(X-x)*s,z+(Z-z)*s,q+(Q-q)*s];
}
const outline=[
  [0,.312,.32,-.093],[.18,.279,.233,-.029],[.63,.257,.176,.007],[.84,.237,.142,.018],
  [1.12,.233,.146,.009],[1.26,.216,.147,-.012],[1.3,.196,.131,-.013],[1.326,.164,.116,-.004],
  [1.35,.119,.113,.006],[1.389,.086,.11,.018],[1.429,.081,.114,.031],
  [1.47,.078,.108,.03],[1.52,.071,.091,.028],[1.554,.055,.067,.021],
  [1.574,.029,.042,.017],[1.58,.0,.0,.02]];
function upright(u,t,{phase,walk,stair,breath,turn,reach,chair}) {
  const a=2*PI*(u-.5), k=cos(a), l=sin(a), front=max(0,k),y=1.58*(1-pow(t,1.3));
  let [w,d,b]=curve(y,outline);
  const fall=sat((1.53-y)*3.8), wave=sin(phase), move=walk*wave;
  const f=a+.09*sin(3*a+y*2.2)+.057*sin(7*a+3*y)+.085*y+.09*move*(1-t);
  let dr=(.019*sin(12*f+1.1)+.011*sin(18*f+4*y)+.006*cos(31*f-5*y)+.003*sin(48*f+6*y))*fall;
  let x=l*(w+dr), z=b+k*(d+dr), h=y;
  z+=front**8*(.026*bell(x,0,.018)*bell(y,1.435,.024)-breath*.029*bell(x,0,.023)*bell(y,1.399,.021));
  const yaw=turn*sat((y-1.23)*5);
  const zh=z*cos(yaw)-x*sin(yaw);x=x*cos(yaw)+z*sin(yaw);z=zh;
  h+=.038*front**3*sat(1-y*5)+.018*(1-cos(5*a))*sat(1-y*6);
  const lift=bell(y,.22,.34)*front;
  z+=.16*move*l*lift+.09*abs(move)*lift;
  h+=(.04+.14*stair)*walk*max(0,l*cos(phase))*lift;
  x+=.019*move*sat(y*2);
  z+=reach*.47*bell(x,-.143,.116)*bell(y,1.12,.19)*front;
  z+=chair*.39*sat((.88-y)*2.65);
  h-=chair*.37*sat((y-.34)*1.9);
  return [x,h,z,.86+dr*3-.22*fall*(1-sat(y*3))];
}
const recline=[[-.91,.11,.009,0],[-.8,.135,.105,0],[-.748,.147,.235,0],[-.685,.155,.283,0],[-.63,.149,.297,0],[-.551,.131,.244,0],[-.48,.203,.205,0],[-.35,.257,.218,0],[-.27,.261,.241,0],[-.13,.265,.213,0],[.02,.259,.214,0],[.21,.213,.173,0],[.375,.203,.145,0],[.614,.175,.12,0],[.732,.156,.16,0],[.81,.15,.21,0]];
function lying(u,v,{sit,reveal}){
  const x=(u-.5)*1.11;
  const edge=-.905+.58*reveal+.018*sin(u*17),z=edge+(1.656-(edge+.905))*v;
  const [w,h]=curve(z,recline),side=abs(x),g=sat((w*1.65-side)/w);
  const ridge=.012*sin(43*x+8*z+2*sin(17*z+11*x))+.005*sin(91*x+sin(z*23))+.005*cos(148*x-9*z);
  let y=.005+g*h*exp(-.31*((x/w)**2))+(.7+.3*g)*ridge;
  y+=.066*bell(z,-.655,.227)*sat(1.2-side*3)*(1-g)+.022*bell(v,.014,.019);
  y=max(.003,y);
  const a=sit*1.41*sat((.15-z)/.26);
  return [x,.115+(y-.115)*cos(a)-z*sin(a),z*cos(a)+(y-.115)*sin(a),.76+ridge*5+.12*g];
}
export function preview(parent,mat){
  return {up:patch(parent,'nana_stand',96,104,mat,upright),
    bed:patch(parent,'nana_bed',76,108,mat,lying)};
}
