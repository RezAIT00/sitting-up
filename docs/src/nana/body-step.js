// The navigation surface follows a softened line over the nosings. The
// cotton's root rides this line. Soles contact the hard horizontal treads.
const {sin,cos,PI,max,min,floor,abs}=Math;
const smooth=t=>(t=min(1,max(0,t)),t*t*(3-2*t));
export function locateStairs(s,root,plan){
  s.steps=null;
  if(s.stair<.001||!plan?.stairs||!root)return;
  const pos=root.position,yaw=root.rotation.y;
  let best=.321;
  for(const stair of plan.stairs){
    const {x,going,z0,z1,risers,y_bottom}=stair;
    if(pos.x<x[0]-.08||pos.x>x[1]+.08)continue;
    const step=(-pos.z-y_bottom)/going+1;
    if(step<-.33||step>risers+.62)continue;
    const rise=(z1-z0)/risers;
    const dist=abs(pos.y-(z0+rise*min(risers,max(0,step))));
    if(dist>best)continue;
    best=dist;
    const dir=s.stairsDir,turn=(dir>0?PI:0)-yaw;
    const track=(step-.5)*dir;
    // Left contact on even numbered treads. The planted interval runs
    // from the previous nosing to the following one.
    const phase=track+.5;
    const index=floor(phase),t=phase-index;
    s.steps={id:stair.id,rise,going,base:z0-pos.y,risers,step,dir,turn,
      track,index,t,lateral:sin(yaw)/going,forward:-cos(yaw)/going};
    s.phase=phase*PI+PI/2;
  }
}
function tread(g,n){return g.base+min(g.risers,max(0,n*g.dir))*g.rise}
export function stairFoot(g,side){
  const {index,t,going,turn,dir}=g;
  const planted=(index%2===0)===(side>0);
  let n=index,y=tread(g,index),pitch=0;
  if(!planted){
    // Lift the toes well before a riser and clear it with the heel.
    // Run the same clearance arc in reverse for the descent.
    const r=dir>0?t:1-t;
    const across=smooth((r-.26)/.74);
    n=index+dir*(2*across-1);
    const rear=tread(g,index-dir),mid=tread(g,index);
    // The first and last stride span a single rise at the landing.
    y=rear+(mid-rear)*smooth(r/.317)+(tread(g,index+dir)-mid)*smooth((r-.212)/.39)+.05*sin(PI*r)**2;
    pitch=-.105*sin(2*PI*r)*sin(PI*r);
  }
  const z=(n-g.track)*going-.060;
  const x=side*.064;
  return [x*cos(turn)+z*sin(turn),y,z*cos(turn)-x*sin(turn),pitch,turn];
}
export function treadAt(g,x,z){
  const q=g.step+x*g.lateral+z*g.forward;
  // Above the moulding, round the corner over 21 mm to keep the cloth
  // from snapping across the height change on a single frame.
  const i=floor(q),n=min(g.risers,max(0,i));
  const rise=i>=0&&i<g.risers?smooth((q-i-.858)/.09):0;
  return g.base+g.rise*(n+rise);
}
