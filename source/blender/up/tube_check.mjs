// Timing and camera measurements use the game player, lights and scare scheduler.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {withScares} from '../../game/src/scares/test/scenes.mjs'
// The real mixer listens for 'hit_cloth_face' and 'tube_on'. The sim
// records those triggers. Audio synchrony is measured on the browser clip.
const bank=JSON.parse(fs.readFileSync('game/assets/sound/sounds.json','utf8'))
for(const id of ['hit_cloth_face','tube_drop','tube_restart']){
  for(const f of bank[id].files)assert(fs.statSync('game/assets/sound/'+f).size>1024)
}
for (const mode of ['normal','reset','switch','reduced','quiet']) {
  const s=await withScares({seed:3}), {ctx:c}=s
  c.story.state.chapter=2
  if(mode==='reduced')c.settings.set('reducedFlashing',true)
  let hit,dim,bright,peak,tubeOn,bang,empty,deep,minimum=Infinity,press=0,mouth=0
  const original=c.audio.play
  c.audio.play=(id,o)=>{
    const voice=original(id,o)
    if(id==='hit_cloth_face')bang=c.time.now
    assert(!(id==='tv_hum'&&o?.loop===false),'old tube placeholder would double the mixer cue')
    return voice
  }
  c.cloth.pressPose=(_,p)=>{press=p.press??0;mouth=p.mouth??0}
  c.events.on('scare',e=>{
    if(e.id!=='bath_face')return
    if(e.phase==='hit')hit=c.time.now
    if(e.phase==='tube_on')tubeOn=c.time.now
  })
  const scene=c.scares.trigger('bath_face')
  if(mode==='quiet')s.look(0,0)
  for(let j=1;j<=366;j++){
    s.step(1/60)
    if(mode==='reset'&&j===88)c.scares.reset(2)
    if(mode==='switch'&&j===90)c.lights.set('bath','lamps',0)
    const lamp=c.lights.goal('bath','lamps')
    if(lamp===.3)dim??=c.time.now
    if(dim&&lamp===1)bright??=c.time.now
    if(peak&&press<=.001)empty??=c.time.now
    if(press>.995&&mouth>.995){
      if(c.time.now>hit+.26)deep??=c.lights.get('bath','lamps')
      peak??=c.time.now
      minimum=Math.min(minimum,c.player.eye.x-4.786)
    }
  }
  const lamp=c.lights.goal('bath','lamps')
  console.log(mode,{hit,dim,peak,bang,deep,tubeOn,empty,bright,lamp,minimum})
  assert.equal(s.errors.length,0)
  if(mode==='quiet'){assert(!hit&&!dim&&!bang&&!tubeOn);c.scares.reset(2);continue}
  assert.equal(lamp,mode==='switch'?0:1)
  assert(hit&&dim&&tubeOn&&bang)
  assert(Math.abs(bang-hit)<.018)
  assert(Math.abs(deep-.3)<.025)
  assert(Math.abs(hit-dim)<.02)
  assert((minimum>.43&&minimum<.49))
  if(mode==='reset'){assert(press===0&&tubeOn<1.5);continue}
  assert(Math.abs(peak-hit)<.20)
  assert(Math.abs(peak-bang)<.10)
  assert(Math.abs(empty-tubeOn)<.025)
  assert(Math.abs(hit+.72-tubeOn)<.025)
  if(mode!=='switch')assert(Math.abs(bright-tubeOn)<.017)
  await scene
}
