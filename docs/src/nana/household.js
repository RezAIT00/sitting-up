// Household textiles. Mirror coordinates are metres from the middle of the glass.
// Tangent U goes to the viewer's right and the first row runs along the top edge.
import * as T from 'three';
import {preloadFall} from './fallen.js';
const {sin,cos,abs,exp,min,max,PI}=Math, tau=PI*2;
const clamp=x=>max(0,min(1,x)), ease=x=>(x=clamp(x),x*x*(3-2*x)), bell=x=>exp(-x*x);
const mix=(a,b,k)=>a+(b-a)*k,vec=(...a)=>new T.Vector3(...a);
function cloth(w,h,n,m,material,name){
  const geo=new T.PlaneGeometry(w,h,n,m);
  const {position:p,normal,uv}=geo.attributes;
  const color=new T.BufferAttribute(new Float32Array(p.count*3).fill(1),3);
  geo.setAttribute('color',color);
  for(const a of [p,normal,color])a.setUsage(T.DynamicDrawUsage);
  for(let i=0;i<p.count;i++)uv.setXY(i,uv.getX(i)*w*3.46,uv.getY(i)*h*3.46);
  const mesh=new T.Mesh(geo,material);
  mesh.castShadow=mesh.receiveShadow=true;mesh.name=name;
  // The bounds follow the new pose. Compute normals from the two cloth tangents.
  function commit(tint=false){
    const row=3*(n+1),a=p.array,N=normal.array;
    for(let j=0,k=0;j<=m;j++)for(let i=0;i<=n;i++,k+=3){
      const l=i?k-3:k,r=i<n?k+3:k,t=j?k-row:k,b=j<m?k+row:k;
      const x=a[r]-a[l],y=a[r+1]-a[l+1],z=a[r+2]-a[l+2];
      const u=a[t]-a[b],v=a[t+1]-a[b+1],w=a[t+2]-a[b+2];
      const X=y*w-z*v,Y=z*u-x*w,Z=x*v-y*u,f=1/Math.sqrt(X*X+Y*Y+Z*Z+1e-24);
      N[k]=X*f;N[k+1]=Y*f;N[k+2]=Z*f;
    }
    normal.needsUpdate=p.needsUpdate=true;if(tint)color.needsUpdate=true;
    geo.boundingBox=null;geo.computeBoundingSphere();
  }
  return {mesh,p,color,n,m,commit};
}
function nominal(id,s){
  const [w,h]=s.size;
  const border=id==='mantel'||id==='hall'?.073:.023;
  // The vanity includes two frames and three gaps outside its nominal silver width.
  const W=id==='vanity'?1.196:w+2*border;
  const H=h+2*border;
  return {w:W,h:H,front:border>.05?.091:.038,tail:({vanity:.015,mantel:.023,hall:.077,cheval:.102,bath:.086})[id]};
}
function stitch(a,b){return .82+.18*ease(a/.009)-.13*bell((a-.014)/.002)-.08*bell((b-.022)/.003)}
function wire(nodes,r,mat){
  const tube=new T.TubeGeometry(new T.CatmullRomCurve3(nodes.map(a=>vec(...a))),nodes.length*4,r,6);
  return new T.Mesh(tube,mat);
}
function safetyPin(material){
  const pin=new T.Group();pin.name='fastener';
  pin.add(wire([[-.018,0,.0005],[-.014,.0035,.0008],[.012,.003,.0019],[.018,.003,.001],[.019,0,.001],[.017,-.002,.002],[.014,.001,.002],[.013,.002,.001],[.011,-.002,.001],[.002,-.002,-.001],[-.009,-.002,.0001],[-.018,-.001,.001]],.00059,material));
  const clasp=new T.Mesh(new T.SphereGeometry(.003,10,6),material);clasp.position.set(-.0175,0,.0015);clasp.scale.set(1.42,.95,.64);pin.add(clasp);
  return pin;
}
function fallPoint(x,v,t,h,front,p,id,tear){
  // Let each row fall under gravity until it meets the floor. Gather the slack
  // in alternating ridges and put the lower edge furthest from the skirting.
  const u=x+.033*sin(7*v+5*x),y=p.y+h;
  const drop=t*t*(2*h+.68),contact=ease((drop-y+.105)/.138);
  const offset=front+.153+.18*(1-v)+.065*sin(15*v+3*u)+.037*cos(12*u-6*v);
  const ripple=.022*cos(43*v+9*u)+.018*sin(19*v+21*u)+.009*sin(96*v);
  const z=mix(p.z,offset+.034*cos(36*v+22*u),ease(t*4+contact*.4));
  p.set(mix(x,u*(.69+.19*sin(3*v+.5))+.103*sin(6*v),contact),max(y-drop,.0008+.018*(1-v)+max(0,.027+ripple))-h,z);
  if(tear){
    const f=ease((tear-.09*v)/.91);
    p.lerp(vec(.05*sin(6*v),.095*cos(9*v),.006),f);
    p.y+=.22*sin(PI*f);
  }
}
function mirror(ctx,s,mat,metal,seed,bath){
  const id=s.id,{w,h,front,tail}=nominal(id,s),[x,y,z]=s.pos,zFloor=z;
  const dir=Math.atan2(s.normal[0],-s.normal[1]),base=z+ctx.plan.rooms[s.room].z;
  const root=new T.Group();root.position.copy(ctx.P(x,y,base));root.rotation.y=dir;
  root.name='veil_'+id;
  const nx=id==='vanity'?108:88,ny=Math.ceil(h*80),over=.087;
  const sheet=cloth(w+.13,h+tail+over,nx,ny,mat,'household_'+id);
  const {mesh,p,color,commit}=sheet;
  root.add(mesh);
  const pin=safetyPin(metal);root.add(pin);
  const a=vec(),b=vec(),q=vec(),matrix=new T.Matrix4();
  const folded=new Float32Array(p.count*3),f=folded;
  // Shape of the return around the upper and side rails, and converging diagonal
  // wrinkles from the pinned corners. The three-panel glass has an asymmetric hinge.
  for(let j=0,k=0;j<=ny;j++)for(let i=0;i<=nx;i++,k++){
    const u=i/nx,v=j/ny,d=v*(h+tail+over)-over;
    const xx=(u-.5)*(w+.128),e=abs(xx)-w/2,side=ease((e+.008)/.072);
    const wing=id==='vanity'?max(0,-xx-.224):0,along=xx-.006*sin(seed+3*v)*sin(v*PI);
    const fold=sin(xx*24+sin(v*5+seed)+seed)+.41*sin(xx*49+v*6+2*seed)+.18*sin(xx*88-v*5);
    const width=abs(xx),edge=ease((width-w*.24)/(w*.27));
    const loop=ease(-d/over),atTop=ease((.089-d)/.1);
    const crease=bell((xx+.009*sin(v*4)-w*.18)/.010)-.65*bell((xx+w*.24)/.009);
    const press=.0059*crease+.0057*bell((v-.364-.009*u)/.009)-.005*bell((v-.675+.011*u)/.011);
    const diagonal=.009*sin(68*width+14*d+seed)*edge*exp(-d*3);
    const ripple=(.013+.012*edge+.017*v)*fold+diagonal+.004*sin(19*xx+16*d+seed);
    const a0=front+(id==='vanity'?.531*wing:0);
    const wrapY=loop>.72?.021*(loop-.72)/.28:.003*cos(loop*PI);
    const crest=id==='hall'?.129*exp(-((width/.234)**3)):0;
    const corner=ease((width-w/2+.14)/.091);
    const arch=crest*(1-ease((d+.01)/.52));
    const rail=ease((.122-min(d,h-d))/.085);
    const ridge=max(corner,rail);
    const around=ease((e-.013)/.05);
    const tension=.006*sin(66*(xx+.22*d+.046*cos(5*d+seed)))*corner*exp(-d*2);
    let depth=a0+.013+(1-atTop)*(.016+ripple+press+tension);
    // The hem rides over both bottom corner rosettes. Only the last few
    // centimetres turn back towards the wall, beyond the carved frame.
    depth=max(depth,a0-.011+.019*ridge+.004*fold);
    depth-=(.093+front*.32)*loop+.058*around*(1-loop);
    let y0=h/2+.009+arch-max(0,d)-wrapY+.01*atTop*sin(loop*PI)
      -.051*side*(.13+.87*v)+min(.027,tail*.4)*v**4*(.57*cos(10*xx+seed)+.4*sin(19*xx+seed));
    if(id==='mantel'){
      // A short, doubled lower hem tucked into the narrow gaps behind the
      // clock, the little picture and the vase. Expose the bottom moulding.
      const tuck=ease((v-.584)/.308);
      const mid=ease((.28-width)/.111),photo=ease((-xx-.331)/.082),flowers=ease((xx-.14)/.104);
      const caught=max(mid,photo,flowers)*(1-ease((width-.486)/.045));
      depth=mix(depth,.018+.004*fold,tuck*caught);
      y0+=v**3*(.128+.037*side+.007*cos(18*xx)+.028*corner);
    }
    if(id==='vanity'){
      // Gather a little fabric on the shoulders of the perfume stoppers.
      const gathered=ease((v-.71)/.27);
      depth+=gathered*(.066*bell((xx+.39)/.174)+.087*bell((xx+.219)/.17)+.04*bell((xx+.522)/.077));
      y0+=gathered*(.089*bell((xx+.418)/.157)+.019*bell((xx+.102)/.116));
    }
    if(id==='cheval')depth+=ease((v-.78)/.12)*.055;
    const x0=along-Math.sign(xx)*side*(id==='cheval'?.046:.023)+.008*v*v*sin(6*xx+seed);
    f[3*k]=x0;f[3*k+1]=y0;f[3*k+2]=max(id==='hall'?-.016:-.026,depth);
    const edgeDist=min(u,1-u)*(w+.128),hem=(1-v)*(h+tail);
    const shade=(.814+.079*fold+.021*cos(v*8+seed)-.062*side-.045*crease)*
       stitch(edgeDist,hem)*stitch(hem,edgeDist);
    color.setXYZ(k,shade,shade*.964,shade*.897);
  }
  let amount=0,elapsed=-1,release=null,heap=false,tear=false,settle=0;
  function current(k,u,v,t,target){
    const x=f[3*k],y=f[3*k+1],z=f[3*k+2];
    const lifting=sin(PI*t),edge=ease((abs(x)-.146)/(.5*w-.096));
    const pinch=bell((abs(x)-.146)/.053);
    // The hands compress the loose yardage into a single turn. The middle
    // bows under its own weight and the two unsupported corners trail below.
    const sag=.034*bell(x/.113)+(.085+.027*sin(seed+6*x))*edge;
    const bottom=h/2+.004-(h+tail)*t-sag*lifting;
    const slack=max(0,bottom-y),gather=ease(slack*12);
    let X=x,Y=y,Z=z+.112*lifting*ease(v*2);
    if(slack>0){
      const crease=.0049*sin(37*x+2.6*v+seed)+.0023*sin(83*x-5*v);
      const radius=.043+.013*edge-.016*pinch+.007*sin(13*x+seed)+crease;
      const arc=PI*(1-exp(-slack/(PI*radius)));
      const turn=radius*(1-cos(arc)),tuck=gather*ease((1-t)*12);
      // Follow the wrist at each grip, with a shallow hollow between them.
      const draw=.010*sin(11*x+5*v+seed)+.0037*cos(29*x-3*v);
      X+=tuck*(draw-.038*Math.sign(x)*edge);
      Y=bottom-radius*sin(arc)+tuck*(.008*sin(12*x+seed)+crease-.025*v);
      Z+=turn*(1-.27*tuck)+tuck*(crease+draw-.38*(z-front-.03));
    }
    target.set(X,Y,Z);
    if(settle>0)target.z+=.018*v*v*settle*sin(13*(1-settle)+x*6);
    if(heap||elapsed>=0)fallPoint(x,v,heap||tear?1:elapsed,zFloor,front,target,id,tear?ease(elapsed):0);
    return target;
  }
  function render(){
    if(bath?.mesh&&elapsed<0&&!heap){
      mesh.visible=false;
      root.visible=amount>.05;
      if(root.visible)attach(bath.mesh.geometry);
      return;
    }
    root.visible=mesh.visible=amount>0||heap||elapsed>=0;
    if(!root.visible)return;
    for(let j=0,k=0;j<=ny;j++)for(let i=0;i<=nx;i++,k++){
      current(k,i/nx,j/ny,amount,q);
      p.setXYZ(k,q.x,q.y,q.z);
    }
    commit(true);attach(mesh.geometry);
  }
  function attach(g){
    const nx=g.parameters.widthSegments,ny=g.parameters.heightSegments;
    const k=Math.round(nx*(seed%2?.19:.77))+(nx+1)*Math.round(ny*.125);
    const pos=g.attributes.position;
    q.fromBufferAttribute(pos,k);a.fromBufferAttribute(pos,k+1).sub(q).normalize();
    b.fromBufferAttribute(g.attributes.normal,k);if(b.z<0)b.negate();
    pin.position.copy(q);if(bath&&g!==mesh.geometry)pin.position.z+=.066;
    pin.position.addScaledVector(b,.002);
    matrix.makeBasis(a,vec().crossVectors(b,a).normalize(),b);
    pin.quaternion.setFromRotationMatrix(matrix);pin.rotateZ(seed%2?.48:-.42);
    pin.visible=amount>.16||heap;
  }
  function finish(){release?.();release=null;elapsed=-1;tear=false}
  function cover(t,opts){
    t=clamp(t);
    if(t===amount&&!opts?.instant&&!heap&&elapsed<0)return;
    finish();heap=false;settle=t===1&&!opts?.instant&&amount<1?1:0;amount=t;render();
  }
  function slip(o={},rip=false){
    finish();tear=rip;heap=!!o.instant;elapsed=heap?-1:0;settle=0;
    amount=1;render();
    if(heap)return Promise.resolve();
    return new Promise(resolve=>{release=resolve});
  }
  function update(dt){
    if(elapsed>=0){
      elapsed=min(1,elapsed+dt/(tear?.39:.87));render();
      if(elapsed>=1){heap=!tear;amount=tear?0:1;finish();render()}
    }else if(settle>0){settle=max(0,settle-dt*1.92);render()}
  }
  function grip(t){
    const k=ny*(nx+1)+nx/2;
    current(k,.5,1,clamp(t),q);
    return root.localToWorld(q.clone());
  }
  return {root,cover,slip,grip,update,attach,get amount(){return amount},get loose(){return heap||elapsed>=0},dispose:finish};
}


function washing(ctx,material,pine,metal){
  const root=new T.Group();root.name='laundry';
  const pieces=[];
  let feet=null,time=0,last=-1,visible=true;
  // HOUSE runs a braided cord between the ceiling hooks. Its centre is 40 mm lower.
  function height(y){const t=(y-1.2)/3.2;return ctx.plan.levels.basement+2-.16*t*(1-t)}
  for(const [line,start,end,len] of [[1,1.257,2.587,1.623],[1,2.729,4.324,1.785],
      [2,1.283,4.196,1.712],[3,1.36,2.872,1.773],[3,2.946,4.343,1.605]]){
    const origin=ctx.world.lines[line-1].x,span=end-start,seed=pieces.length+.42;
    const sheet=cloth(span,len,Math.ceil(span*64),44,material,'wash_'+line+'_'+pieces.length);
    const {mesh,n,m,p,color,commit}=sheet;
    // A doubled fold of the middle sheet falls around the ankles. Its
    // return shares the outer hem's side seams and upper row, closing
    // the fold from the reverse side of the line as well.
    const skirt=line===2?cloth(span*62/n,len*23/m,62,23,material,'linen_return'):null;
    if(skirt){
      root.add(skirt.mesh);skirt.mesh.visible=false;
      for(let j=0;j<=23;j++)for(let i=0;i<=62;i++){
        const shade=.64+.036*cos(.43*i-.082*j)-.079*ease((j-21)/2);
        skirt.color.setXYZ(63*j+i,shade,shade*.97,shade*.912);
      }
    }
    const pegs=line===2?[.025,.41,.745,.97]:[.027,.54+.092*sin(seed*5),.968];
    const rest=new Float32Array(3*p.count),flutter=new Float32Array(p.count);
    const push={x:0,z:0,y:0,force:0,start:-1e3};
    let pass=0,dir=0;
    root.add(mesh);
    for(const u of pegs){
      const y=start+span*u;
      const peg=new T.Group();peg.position.set(origin,height(y),-y);
      peg.rotation.z=.098*sin(y*24);peg.rotation.y=.18*cos(y*31);
      for(const side of [-1,1]){
        const leg=new T.Mesh(new T.BoxGeometry(.007,.073,.011),pine);
        leg.position.set(side*.006,.02,0);leg.rotation.z=-side*.042;peg.add(leg);
      }
      const spring=new T.Mesh(new T.CylinderGeometry(.0053,.0053,.014,9),metal);
      spring.rotation.x=PI/2;spring.position.y=.021;peg.add(spring);
      for(const s of [-1,1]){
        const hook=wire([[.009*s,.023,0],[.013*s,.024,0],[.013*s,.012,0],[.011*s,.011,0]],.00072,metal);
        peg.add(hook);
      }
      root.add(peg);
    }
    for(let j=0,k=0;j<=m;j++)for(let i=0;i<=n;i++,k++){
      const u=i/n,v=j/m,y=start+u*span;
      const pin=pegs.reduce((a,b)=>abs(a-u)<abs(b-u)?a:b),delta=(u-pin)*span;
      const bay=pegs.findIndex(g=>g>u);
      const slack=bay>0?sin(PI*(u-pegs[bay-1])/(pegs[bay]-pegs[bay-1])):.18;
      const run=sin(13*y+seed+v*2.4)+.54*cos(25*y+v*4+seed)+.165*sin(46*y+v*4);
      const fan=sin(delta*36/(.31+v*1.3))*exp(-abs(delta)*3.6-v*3.1);
      const ochre=line===2&&pin===.41?clamp(1.83*bell((delta+.009*sin(v*259))/.03)*bell((v-.046)/.043)+.64*bell((delta+.009)/.019)*bell((v-.088)/.050)):0;
      // First short row turns over the line. Vary the drop and the two drawn corners.
      const drop=max(0,v-.022)*len+.041*slack*exp(-v*1.8)+(.04*sin(6*u+seed)+.016*run)*v*v;
      const wave=(.071*run+.067*sin(6*u+seed+v*2))*(.43+.57*v)*ease(v*9)+.022*fan;
      const turn=j===m?-.005:j===m-1?.003:0;
      rest[k*3]=origin+wave+(j===0?-.012:.008)+turn;
      rest[k*3+1]=height(y)-drop+(j===0?.006:.0013);
      rest[k*3+2]=-y+.027*sin(5*v+seed+u*7)*v;
      flutter[k]=.016*sin(seed*3+u*8)*v;
      const edge=min(u,1-u)*span;
      const c=(.765+.037*run+.062*fan-.04*slack-.078*v**4)*stitch(edge,(1-v)*len)*(j===m||j<2?.745:1);
      color.setXYZ(k,c*(1-.27*ochre),c*(.968-.67*ochre),c*(.894-.8*ochre));
    }
    function pose(t,dt){
      const eye=ctx.player.eye,depth=eye.x-origin,y=-eye.z;
      const opening=clamp((.35-abs(depth))/.208)*clamp((min(y-start,end-y)+.30)/.27);
      if(pass<.05)dir=y<(start+end)*.5?1:-1;
      pass=max(opening,pass-dt*2.2);
      const age=t-push.start,impulse=push.force*exp(-2.55*age)*sin(9*age);
      const swing=.036*sin(t*1.48+seed)+.013*sin(t*2.19+seed*3.7);
      const hang=line===feet;
      if(skirt)skirt.mesh.visible=hang;
      for(let j=0,k=0;j<=m;j++)for(let i=0;i<=n;i++,k++){
        const v=j/m,u=i/n,b=k*3,z=rest[b+2],yy=rest[b+1];
        const wave=(swing+.031*sin(5*u+1.72*t+v*4+seed))*v+flutter[k]*cos(t*1.8);
        const load=impulse*bell((z-push.z)/.41)*bell((yy-push.y)/.54)*ease(v*5);
        const body=hang?.19*bell((z+1.79)/.32)*ease(v*5):0;
        const step=ease(v*7)*pass;
        const side=dir>0?max(0,y+.235+z):-max(0,-z-y+.235);
        const fixed=hang&&skirt?ease((v-.33)/.34)*ease((.82-abs(z+1.8))/.34):0;
        const deflect=step*side*(1-fixed);
        let x=rest[b]+wave+load+body+step*.071*sin(u*23+seed);
        let height=yy+v*(wave*wave+load*load*.6)+.06*abs(deflect),depth=z-deflect;
        if(hang&&skirt&&j>=m-23&&i<=62){
          // A player approaches from x < 3.90. The forward layer hangs
          // in front of the knees and can swing only beyond the calves.
          const k0=j-(m-23),side=ease(min(i,62-i)/14),amount=side*ease(k0/11);
          const thread=sin(23*z+3.1*v+.38*sin(2*t))+.4*cos(39*z-6*v);
          // Bias the hem along the line of her toes (plan yaw -128).
          // At the heel lift the left knee moves towards the cloth. A
          // small fold above the hem makes room for that rotation.
          const knee=.063*ease((m-j)/4)*bell((z+1.679)/.221);
          const fore=origin+max(-.207,min(.092,1.256*(z+1.8)-.154))+.011*thread+.12*wave-knee;
          const back=origin+.211+.016*cos(18*z+v*4)+.18*wave;
          const hem=ctx.plan.levels.basement+.159+.008*thread+.009*sin(9*z);
          height=mix(height,hem+(1-v)*1.82,amount);
          depth=mix(depth,z,amount);
          skirt.p.setXYZ(k0*63+i,mix(x,back,amount),height,depth);
          x=mix(x,fore,amount);
        }
        p.setXYZ(k,x,height,depth);
      }
      commit();
      if(skirt&&hang)skirt.commit();
    }
    pieces.push({origin,start,end,pose,push,skirt});
    pose(0,0);
  }
  function update(dt){
    time+=dt;
    const near=ctx.player.eye.y<-.1||ctx.player.room==='basement';
    if(!visible||(!near&&time-last<.45)||time-last<1/36)return;
    const step=min(.48,time-last);last=time;
    for(const p of pieces)p.pose(time,step);
  }
  return {root,update,get visible(){return visible},set visible(b){root.visible=visible=!!b},
    feet(line){
      feet=line;last=-1;
      for(const p of pieces)if(p.skirt)p.pose(time,0);
    },
    push(v,strength=1){
      if(!v)return;
      let best=Infinity,chosen;
      for(const p of pieces){
        const d=(v.x-p.origin)**2+max(0,p.start+v.z,-v.z-p.end)**2;
        if(d<best){best=d;chosen=p}
      }
      if(chosen)Object.assign(chosen.push,{z:v.z,y:v.y+.35*(v.y<ctx.plan.levels.basement+.2),force:(v.x>chosen.origin?-1:1)*.49*strength,start:time});
    },reset(){this.visible=true;for(const p of pieces)p.push.force=0;this.feet(null)}};
}

function folded(ctx,material){
  const root=new T.Group();root.name='hand_linen';
  const cam=ctx.camera;
  for(let k=0;k<5;k++){
    const {mesh,n,m,p,color,commit}=cloth(.327,.458,30,26,material,'bundle_'+k);
    mesh.layers.set(1);mesh.renderOrder=9;mesh.castShadow=false;
    for(let j=0,i=0;j<=m;j++)for(let a=0;a<=n;a++,i++){
      const u=a/n,v=j/m,b=(v-.5)*2;
      const x=(u-.5)*(.314+.011*sin(k))+.009*cos(6*v+3*k)+.002*sin(37*v);
      const z=.114-.239*abs(b)**1.47+.004*sin(8*u+k);
      const y=.0102*Math.tanh(b*7)+.005*sin(7*u+3*v)+.0017*cos(29*u+4*k)+.004*u*k;
      p.setXYZ(i,x,.021*k+y,z);
      const c=(.63+.047*k+.094*cos(7*u+2*v))*(abs(b)<.07?.93:1)*(a===1||a===n-1?.75:1);
      color.setXYZ(i,c,c*(k===3?.96:.98),c*(k===1?.789:.91));
    }
    commit(true);mesh.rotation.y=.029*cos(k*1.46);root.add(mesh);
  }
  cam.add(root);
  function update(t,progress){
    const show=ctx.hands?.held==='sheets'&&progress<.49;
    root.visible=show;
    if(!show)return;
    // GAME's temporary box survives until NANA finishes the fingers.
    if(ctx.hands?.standin)for(const obj of cam.children)
      if(obj.geometry?.type==='BoxGeometry'&&obj.geometry.parameters.width===.34)obj.visible=false;
    const count=max(1,5-Object.values(ctx.story?.state?.mirrors||{}).filter(Boolean).length);
    root.children.forEach((c,i)=>c.visible=i<count);
    const fov=Math.tan(cam.fov*PI/360);
    root.position.set(-.105+.003*cos(2*t),-.151-.021*count-.146*ease(progress/.48)+.004*sin(3*t),-.437*.55431/fov);
    root.rotation.set(-.13,.13,-.09+.012*cos(t*2));
  }
  return {root,update};
}


function reclinerThrow(ctx,mat){
  const chair=new T.Group();chair.name='after_the_creak';
  const {mesh,p,n,m,color,commit}=cloth(.49,1.39,56,86,mat,'chair_afghan');
  chair.add(mesh);
  // The same worn spot is pulled up over the knee, then drops onto the empty cushion.
  const rail=[[.48,.815],[.463,.961],[.36,1.035],[.201,1.048],[.092,1.038],
      [.038,.996],[.013,.927],[.01,.83],[.012,.732],[-.038,.58],[-.086,.51],[-.215,.494],[-.365,.486],[-.442,.445],[-.462,.315]];
  const palette=[[.3,.125,.071],[.45,.298,.151],[.159,.101,.075],[.183,.208,.15],[.544,.43,.276]];
  let last=-1,hidden=null,clock=0;
  function shape(drop){
    for(let j=0,k=0;j<=m;j++)for(let i=0;i<=n;i++,k++){
      const u=i/n,v=j/m,t=v*(rail.length-1),l=min(rail.length-2,Math.floor(t));
      const d=ease((v-.53)/.37);
      const fold=.014*sin(27*u+v*5)+.009*sin(12*u-6*v)+.004*sin(58*u+7*v);
      const x=(u-.5)*(.5-.087*d)+.065*(1-d)+.021*sin(7*v+3*u);
      const y=mix(rail[l][0],rail[l+1][0],t-l)-.052*d*sin(PI*u)-fold;
      let z=mix(rail[l][1],rail[l+1][1],t-l)+.011*cos(7*u+v)+fold*.47;
      z+=d*(.011+.13*bell((u-.49)/.31)*(1-drop)+.034*sin(7*u+v)*drop*(1-drop));
      const dx=.098;
      p.setXYZ(k,x*cos(dx)+y*sin(dx),z,x*sin(dx)-y*cos(dx));
      const edge=min(min(i,n-i),min(j,m-j)),border=edge<3||j%18===2;
      const tile=max(abs((i+1)%9-4),abs((j+3)%9-4));
      const c=palette[border?2:tile<2?1:tile===2?4:tile===3?3:0];
      const ao=(.92+fold*6)*(i%2?.92:1);
      color.setXYZ(k,c[0]*ao,c[1]*ao,c[2]*ao);
    }
    commit(true);
  }
  function update(dt){
    const state=ctx.story?.state,live=state?.chapter===5;
    const o=ctx.objects?.get?.('dy_recliner'),flat=ctx.objects?.get?.('dy_recliner_blanket');
    if(hidden&&(!live||hidden!==flat)){hidden.visible=true;hidden=null}
    chair.visible=!!(live&&o);
    if(!chair.visible){last=-1;clock=0;return}
    if(flat){hidden=flat;flat.visible=false}
    o.updateWorldMatrix(true,false);o.matrixWorld.decompose(chair.position,chair.quaternion,chair.scale);
    if(state.photos.p3)clock=min(1,clock+dt*1.2);
    const drop=ease(clock);
    if(last!==drop){last=drop;shape(drop)}
  }
  return {root:chair,update,dispose(){if(hidden)hidden.visible=true}};
}

export function household(ctx){
  const loader=new T.TextureLoader(),maps=[];
  const white=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.86,normalScale:new T.Vector2(.38,.38)});
  white.userData.translucency=.5;
  const damp=white.clone();damp.userData.translucency=.42;damp.roughness=.76;
  const afghan=white.clone();afghan.userData.translucency=.08;
  const metal=new T.MeshStandardMaterial({color:0xc3bfb0,roughness:.25,metalness:.71});
  const wood=new T.MeshStandardMaterial({color:0xb69266,roughness:.71});
  const mats=[white,damp,afghan,metal,wood];
  const roots=[],mirrors=new Map(),bath={mesh:null},sim=ctx.flags.sim;
  let disposed=false,time=0,usingBath=false;
  const add=(o,held=false)=>{
    roots.push(o);o.visible=false;
    if(!sim)ctx.engine.addDynamic(o,{shadow:!held,probe:true,contact:false});
  };
  for(const [i,s] of ctx.plan.mirrors.entries()){
    if(s.id==='basement')continue; // This one stays uncovered by design.
    const g=mirror(ctx,s,white,metal,i+1,s.id==='bath'?bath:null);
    mirrors.set(s.id,g);add(g.root);
  }
  const laundry=washing(ctx,damp,wood,metal),pile=folded(ctx,white),chair=reclinerThrow(ctx,afghan);
  add(laundry.root);add(pile.root,true);add(chair.root);
  laundry.visible=true;
  const textures=sim?Promise.resolve():Promise.all(['cotton.webp','cotton-n.webp'].map(async(file,i)=>{
    const m=await loader.loadAsync(new URL('../../assets/nana/'+file,import.meta.url).href);
    if(disposed){m.dispose();return}
    maps.push(m);m.anisotropy=4;m.wrapS=m.wrapT=T.RepeatWrapping;if(!i)m.colorSpace=T.SRGBColorSpace;
    for(const mat of [white,damp,afghan]){mat[i?'normalMap':'map']=m;mat.needsUpdate=true}
  })).catch(e=>ctx.report('household cotton',e));
  const ready=sim?textures:Promise.all([textures,preloadFall().catch(e=>ctx.report('falling sheet',e))]);
  function cover(id,t,opts){mirrors.get(id)?.cover(t,opts)}
  function drop(id,opts,rip){
    if(id==='bath'&&bath.mesh)bath.mesh.visible=false;
    return mirrors.get(id)?.slip(opts,rip)??Promise.resolve();
  }
  return {ready,laundry,cover,slide:(id,o)=>drop(id,o,false),torn:id=>drop(id,{},true),
    bathMesh(mesh){bath.mesh=mesh;usingBath=true;const r=mirrors.get('bath');r.cover(r.amount,{instant:true})},
    bathPin(){if(usingBath&&bath.mesh.visible)mirrors.get('bath').attach(bath.mesh.geometry)},
    grip(id,t){return mirrors.get(id)?.grip(t)??vec()},
    update(dt){
      time+=dt;let k=0;
      for(const r of mirrors.values()){r.update(dt);if(r.amount>0&&r.amount<1)k=r.amount}
      if(!sim){laundry.update(dt);chair.update(dt);pile.update(time,k)}
    },
    reset(){laundry.reset();for(const r of mirrors.values())r.cover(0,{instant:true});chair.update(0)},
    dispose(){disposed=true;for(const m of mirrors.values())m.dispose();chair.dispose();
      for(const o of roots){ctx.engine.removeDynamic?.(o);o.removeFromParent();o.traverse(m=>m.geometry?.dispose())}
      for(const m of [...mats,...maps])m.dispose();
    }
  };
}
