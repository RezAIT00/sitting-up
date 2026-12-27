// Read the same GLBs as the game without launching a second browser.
import fs from 'node:fs';
import assert from 'node:assert/strict';
const project = new URL('../../',import.meta.url);
const folder = new URL('game/assets/rooms/',project);
const preview = !process.argv.includes('--live');
const index = JSON.parse(fs.readFileSync(new URL(preview?'index_new.json':'index.json',folder),'utf8'));
const plan = JSON.parse(fs.readFileSync(new URL('plan.json',project),'utf8').replace(/^\uFEFF/,''));
const closet = plan.doors.find(d=>d.id==='closet');
const near = (a,b) => Math.abs(a-b)<.0002;
let problem=false;
for (const room of ['hall','landing','nana','closet','bath']) {
  const {file,state}=index[room];
  const buf=fs.readFileSync(new URL(file,folder));
  const g=JSON.parse(buf.toString('utf8',20,20+buf.readUInt32LE(12)));
  const check=(v,msg)=>{if (!v){console.error(file,msg);problem=true}};
  const m=new Map(g.materials.map(a=>[a.name,a]));
  const n=new Map(g.nodes.map(a=>[a.name,a]));
  const links=new Set([...g.images.map(a=>a.uri),...g.materials.map(a=>a.extras?.macro)].filter(Boolean));
  for (let uri of links) check(fs.existsSync(new URL(uri,folder)),uri+' missing');
  const keys={hall:['palm','pressed','fissure_decal','pencil_decal','toggle','oak','plaster'],landing:['pressed','toggle','oakup','skim'],nana:['pressed','toggle','oakup','skim'],closet:['pressed','oakup'],bath:['bath','tiled','skim']}[room];
  for (let id of keys) check(m.has('house_'+id),'missing '+id);
  if (room==='hall'||room==='landing'||room==='nana') {
    const paper=m.get('house_'+room);
    check(paper?.extras?.macro,'missing paper macro');
    check(near(paper?.normalTexture?.scale,.217),'unexpected paper normal strength');
    check(m.get('house_'+(room==='hall'?'oak':'oakup'))?.extras?.macro,'missing traffic wear');
  }
  if (room==='hall')check(near(m.get('house_plaster')?.normalTexture?.scale,.182),'unexpected ceiling normal strength');
  if (room==='bath')check(near(m.get('house_bath')?.normalTexture?.scale,.96),'unexpected wall tile normal strength');
  if (room==='closet'||room==='landing') {
    const leaf=n.get('dy_closet'),handle=n.get('dy_closet_knob');
    check(near(leaf?.translation?.[0],closet.hinge[0]),'wrong hinge');
    check(near(handle?.translation?.[0],closet.span[0]+.091-closet.hinge[0]),'wrong knob side');
    check(leaf?.children?.some(i=>g.nodes[i]===handle),'detached knob');
    check(leaf?.extras?.house_swing_sign===-1,'wrong swing');
  }
  console.log(file,state,links.size,'image references',n.get('dy_closet')?.translation?.[0]??'');
}
assert(!problem,'The current export has not passed all HOUSE checks.');
console.log('PASS. Hardware, wear maps, paper and plaster strengths, image links.');
