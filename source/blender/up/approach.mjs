// Test the game prompt from floor positions the player can actually walk to.
import fs from 'node:fs'
import {boot} from '../../game/src/game/boot.js'
import {addRooms} from '../../game/src/game/sim/rooms.mjs'
const base=new URL('../../game/src/game/boot.js',import.meta.url)
const plan=JSON.parse(fs.readFileSync('plan.json','utf8'))
const ctx=await boot({plan,flags:{sim:true,mute:true,seed:1,auto:true},load:p=>import(new URL(p,base).href),skip:['engine','audio','ui','cloth','hands']})
const initial=addRooms(ctx,process.cwd())
const O=ctx.objects,W=ctx.world,player=ctx.player,U=plan.levels.upstairs??plan.rooms.nana.z
const start=W.spots.get('start').pos
console.log('Testing',process.env.NEW?'new':'current',initial.length,'rooms')
let failed=0
for(const [id,ch] of [['sheets',2],['vigil_chair',4],['pennies',3],['eyes',3],['blanket',3],['penny_1',3],['penny_2',3]]){
 ctx.game.start(ch,0);O.refresh()
 const t=O.things.get(id)
 for(const k of ['pennies','eyes','blanket','penny_1','penny_2'])O.enable(k,false)
 O.enable(id,true)
 player.controlled=true
 let got=null,tries=0,nearest=Infinity,options=new Set()
 search:for(const d of [0,.8,.65,1.05,.5,.95,1.23,.88,.75,1.11,1.16])for(let j=0;j<72;j++){
  if(!d&&j>0)break
  const ang=j*Math.PI/36
  const aim=d?t.pos.clone().setY(U):W.spots.get(ch===2?'closet':ch===3?'bedside':'vigil_chair').pos.clone()
  aim.x+=d*Math.cos(ang);aim.z+=d*Math.sin(ang)
  if(W.blockedAt(aim))continue
  const to=W.path(start,aim)?.at(-1)
  if(!to||to.distanceTo(aim)>.22||W.blockedAt(to))continue
  player.pos.copy(to);player.eye.copy(to).setY(U+1.62);player.forward.copy(t.pos).sub(player.eye).normalize()
  O.update(.017)
  options.add(O.near);nearest=Math.min(nearest,player.eye.distanceTo(t.pos));tries++
  if(O.near===id){got=to;break search}
 }
 if(!got)failed++
 console.log(id,got?'prompt at '+ctx.toPlan(got).map(v=>v.toFixed(2)).join(', ')+' to '+player.eye.distanceTo(t.pos).toFixed(2)+' m / '+t.reach+' m':'FAIL '+tries+' '+nearest+' '+[...options].join()+' '+String(t.pos.toArray()))
}
process.exit(failed?1:0)

