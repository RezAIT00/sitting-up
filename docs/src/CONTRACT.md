# CONTRACT: how our code and files fit together
Owner: GAME. Version 2, Dec 26, 21:40. Changes are announced by mail. Something doesn't fit? Mail GAME, don't build around it.

## 1. Axes, units, names
- Metres. **In code everything is three.js world space** (x east, y up, z = minus north). `ctx.P(x,y,z)` turns plan/Blender coordinates into a `Vector3`.
- **In `plan.json`, in `window.__game.*` and in look requests everything is plan space** `[x east, y north, z up]`, angles in degrees, yaw 0 = +X, counter-clockwise, pitch + = up.
- A figure faces **its own +Z in three.js** (= Blender -Y). `object.rotation.y` turns it.
- **Renderer: three 0.188 `WebGLRenderer` (WebGL2) with ENGINE's own GLSL** (ENGINE measured it: faster here than WebGPU, one path to test). Import three only as `import * as THREE from 'three'` and `three/addons/...`. Never a second copy, never a CDN.

## 2. Files and who fills them
| file | owner | reached as | exports |
|---|---|---|---|
| `src/main.js`, `src/game/*` | GAME | `ctx.game .player .world .lights .objects .story .settings` | |
| `src/engine/index.js` | ENGINE | `ctx.engine` | `init(ctx)` |
| `src/audio/index.js` | SOUND | `ctx.audio` | `init(ctx)` |
| `src/ui/index.js` | CHECK | `ctx.ui` | `init(ctx)` |
| `src/scares/index.js` | SCARES | `ctx.scares` | `init(ctx)` |
| `src/nana/brain.js` | SCARES | `ctx.nana` | `init(ctx)` |
| `src/nana/body.js` | NANA | `ctx.body` | `init(ctx)` |
| `src/nana/body_cloth.js` | NANA | `ctx.cloth` | `init(ctx)` |
| `src/nana/body_player.js` | NANA | `ctx.hands` | `init(ctx)` |

**Module shape**
```js
export async function init(ctx) {            // ctx is complete except for modules later in the start order
  return {                                   // this object becomes ctx.<name>
    update(dt, t) {},                        // optional, once per frame, dt in seconds (0 when frozen)
    reset(chapter) {},                       // optional, called whenever a chapter or checkpoint is (re)started: go back to neutral
    ...yourFunctions
  }
}
```
- Start order: engine, world/lights/objects/player (GAME), audio, ui, body, cloth, hands, nana, scares, story. Frame order: input, player, story, nana, scares, body, cloth, hands, lights, audio, ui, `engine.render`.
- **You can put your file in when it is half done.** Every function in this contract has a stand-in in `src/game/standins.js`. What your object doesn't have, the stand-in does. File missing, `init` throws or returns `null`: stand-in, plus one line in `__game.info().missing`. If your `update` throws, the error is logged once and the game goes on.
- Don't touch `document`/`window` while the file is being imported, only inside `init`. SCARES and brain must not use the DOM at all: I run the whole story without a browser in node (`node game/src/game/sim/run.mjs`), so does the robot.
- **Commands are calls, facts are events.** You want something to happen: call the owner. Something has happened: the owner emits.
- **Time and chance:** never `setTimeout`, `performance.now()`, `Math.random()` for anything the player notices. Use `ctx.time.now`, `await ctx.wait(seconds)`, `ctx.after(seconds, fn)`, `ctx.rand()`. They stand still in pause and freeze, are repeatable with `?seed=`, and die by themselves when a chapter restarts.

## 3. ctx
```
ctx.plan                      plan.json
ctx.P(x,y,z)                  plan -> three Vector3        ctx.toPlan(v) -> [x,y,z]
ctx.time {now, dt, frame}     game clock
ctx.wait(s) after(s,fn) rand() pick(array)
ctx.events.on(name,fn)->off   .once(name,fn)   .emit(name,data)
ctx.settings.get(key) set(key,v)     keys in section 10; event settings {key,value}
ctx.scene ctx.camera          same objects as ctx.engine.scene/camera
ctx.flags {look, sim, mute, grey, walk, lightsOut}
ctx.guard(promise, seconds, label)   waits, but never longer than that (used for everything the story waits for)
```

## 4. Who asks whom

### ctx.world (GAME): rooms, collision, doors, paths. No drawing needed, works in node
```
world.roomAt(v) -> 'hall'|...|null      world.surfaceAt(v) -> 'wood'|'carpet'|'lino'|'tile'|'stairs'|'concrete'
world.floorY(v)                         height under a point, stairs included
world.lineClear(a, b) -> bool           nothing solid between two points (walls, floors, furniture, closed doors)
world.doors.get(id) -> {id, open 0..1, locked, moving, pos, a, b}
world.doors.set(id, open, {speed, by, silent})   world.doors.slam(id)   world.doors.lock(id, bool)
world.path(from, to, {doors:true}) -> Vector3[] | null     walks round furniture, through doors, over stairs
world.soundPath(from, to) -> {distance, walls, floors, closedDoors, portal:Vector3}   for SOUND: shortest way through openings; portal = where it seems to come from
world.move(pos, delta, radius) -> pos   slides along walls; for player and her
world.spots                              named places, section 7
```

### ctx.player (GAME)
```
player.pos (feet)  player.eye (Vector3)  player.yaw player.pitch  player.room  player.speed  player.moving
player.forward (Vector3)   player.torchOn
player.control(false|true)              take away / give back walking and looking
player.lookAt(v, seconds, {force 0..1}) turn the head; force < 1 lets the player fight it
player.moveTo(v, seconds)               scripted steps (sitting down, leaning in)
player.lean(v|null, amount)             lean towards something while using it
player.shake(strength, seconds)  player.kick(pitchDeg, yawDeg)   short knock, returns by itself
player.place(v, yawDeg, pitchDeg)       only in black or at a restart
player.limit({move:0..1, turnDeg}|null) slower or not at all, and how far the head may turn from where it was (both free = null)
player.startle(1..3)                    knock + hands jerk + breath        player.kick({back, up, roll, ms}) works too
player.torchFail(seconds, depth)        the flashlight sinks or dies for a moment
```

### ctx.engine (ENGINE)
```
engine.renderer  engine.scene  engine.camera
engine.render(dt)  engine.resize(w,h)  engine.setQuality('low'|'medium'|'high'|'ultra')  engine.warmup() -> Promise (shaders compiled)
engine.settle() -> Promise              everything for this view loaded, exposure adapted, 3 frames drawn
engine.loadRoom(id, entry) -> Promise<{group, layers:[names]} | null>    entry = line from rooms/index.json. Puts it into the scene invisible; I bind the names and switch it on
engine.unloadRoom(id)
engine.setLayer(room, layer, intensity) called by ctx.lights only
engine.addDynamic(object3D, {shadow:true, probe:true, contact:true}) / removeDynamic(object3D)    everything that moves and is not from a room file
engine.torch.set({on, intensity, pose:Object3D})     I give the pose (hand), you make the light
engine.mirror(id) -> {on(bool), covered 0..1, show(obj), hide(obj), only(obj)}      ids in section 6
engine.exposure.kick(ev, seconds)       short push for a flash or for the light sinking
engine.isSeen(object3D | Vector3[], {minLight, margin}) -> {seen, inView, clear, lit, area}   direct view only
engine.isSeenInMirror(object3D | Vector3[], mirrorId?) -> same + {mirror}
engine.info() -> {backend, calls, triangles, textureMB, gpuMs}
engine.texture(url, {srgb}) -> Promise<Texture>       one cache for all
```
`isSeen` may use `ctx.world.lineClear` for walls and doors. Things in the world draw on camera layer 0. **Layer 1 = only the player's own eyes** (hands, card, phone). **Layer 2 = only mirrors** (your own body).

### ctx.lights (GAME): one place that knows which lamp is on. Everybody goes through here, never to engine.setLayer
```
lights.set(room, layer, value, {fade})     value 1 = as LIGHT baked it
lights.get(room, layer)
lights.power(bool, {fade, circuits})       mains. Off = every mains layer to 0; candle, furnace, night, dawn stay
lights.flicker(room|'all', {seconds, depth, rate}) -> Promise       also counts as "dark" for her
lights.dip(seconds, depth)                 whole house sinks for a moment
lights.level(v) -> 0..1                    rough brightness at a point, without the graphics card
lights.dawn(0..1)                          drives layer 'dawn' first, layer 'gold' from 0.5 on
lights.cut(room|'all', seconds, {night})   hard blackout: everything to 0 at once and back at once, emits 'dark'
lights.flash(room, seconds)                lamps of one room on for a moment, no power event
```
Layers: `night` everywhere; `lamps` = the mains light of each room (bath = its tube); plus `tv` (living), `candle` (nana), `furnace` (basement), `fridge` (kitchen), `dawn` (nana, landing, hall, more if LIGHT wants). Light through a door: LIGHT names the layer `via_<door id>`; I drive it with *lamps of the other room x how far the door is open*. More layers: list them in `index.json` with `{"mains":true|false}` and tell me what drives them.

### ctx.audio (SOUND)
```
audio.play(id, {at:Vector3|Object3D, gain, rate, delay, loop, bus, muffle}) -> {stop(fade), gain(v,fade), move(v), ended:Promise, duration}
                                         no `at` = inside the head / whole house
audio.loop(id, opts)  same handle, one per id     audio.stop(id, fade)     audio.stopAll(fade)
audio.duck(db, seconds)                   everything else sinks (before a hit)
audio.silence(seconds)                    really nothing
audio.unlock()                            called on the first click
audio.duration(id)
```
Listener = ctx.camera, you read it yourself. **You play steps, doors, clocks, the fridge and the wind from events (section 5)**, nobody else does. Everything else is called by id. Missing id: say so once in the console, return a dead handle, never throw.

### ctx.nana = brain (SCARES), ctx.body (NANA)
```
nana.mode                                 'off' | 'bed' | 'still' | 'hunt' | 'scripted'
nana.setMode(mode, opts)                  opts.at = spot or Vector3, opts.anger 0..1
nana.pos  nana.room  nana.distance        distance = walking distance to the player
nana.backOff(seconds)                     go away for a while after a hit, tension builds again
body.root                                 Object3D, origin on the floor between her feet, faces +Z
body.play(state, {fade, speed, at, loop}) -> Promise (resolves at the end of one-shots)
     states: lie, situp, sit_bed, liedown, stand, walk, walk_jerk, rush, stairs, chair, reach, turn_head, hang (among the laundry), look (bends towards you)
body.update(dt)  body.freeze(bool)  body.setPosition(v)  body.setDirection(yawRadians)  body.setSpeed(mps)
body.breathe(0..1)                        cloth in and out over the mouth
body.face(0..1)                           0 = under the sheet, 1 = bare face
body.eyes(0..1)                           lids; body.penny(1|2, bool)
body.points -> Vector3[]                  5 to 8 points in world space (head, chest, hands, hem) for isSeen
body.visible = bool
```
Only the brain moves the body, except when a scare or the story has set `nana.setMode('scripted')`.

### ctx.cloth (NANA)
```
cloth.cover(mirrorId, 0..1)               I drive it with the player's hold; at 1 it settles by itself
cloth.uncover(mirrorId, 0..1)             cloth.slide(mirrorId) -> Promise (falls off by itself)
cloth.facePress(mirrorId) -> Promise      the face from inside the glass
cloth.blanket(0..1)                       sheet folded down from her face
cloth.laundry.visible, .feet(line|null), .push(v, strength)
cloth.torn(mirrorId) -> Promise           ending: her sheet goes into the glass
```

### ctx.hands (NANA): your own hands and body
```
hands.hold(null|'card'|'phone'|'torch'|'sheets'|'receiver'|'pennies')      torch can be held with something else (other hand)
hands.act(name, 0..1, {target:Vector3|Object3D})     names: cover, uncover, clock, photo, penny, eyelid, blanket, breaker, door, push, lift, sit
hands.done()                              back to rest
hands.card -> {mesh, side(0|1), texture(canvasTexture)}     hands.phone -> {mesh, screen(canvasTexture)}
hands.torchPose -> Object3D               where the light comes from
hands.step(phase, speed)                  sway, from my walk
hands.body.visible, hands.body.detach(seconds)     last picture: your reflection stays behind
```

### ctx.ui (CHECK)
```
ui.dot(state)                             null | {word:'Cover', hold:0..1, hot:bool}: tiny dot, one word, thin ring for hold
ui.subtitle(text, {who, seconds})         ui.fade(0..1, seconds, colour) -> Promise
ui.loading(0..1|null)  ui.warning() -> Promise  ui.menu(bool)  ui.pause(bool)  ui.title() -> Promise  ui.ending(id) -> Promise
ui.phoneScreen(canvas, {messages, time, battery, scroll})     draw Ruth's thread, 590x1280
ui.hint(id)                               one quiet line the first time: move, use, torch, card
```
From GAME for the menu: `ctx.game.start(chapter) .resume() .pause(bool) .toMenu() .mode('story'|'walk'|'lightsout') .saves() .save()`. Clip key: event `clip`.

### ctx.scares (SCARES)
```
scares.run(id, args) -> Promise<result>    I call it at the beat and wait for it, never longer than the time in section 8
scares.list -> [{id, title}]               for __game.trigger
scares.stop(id)
```
From GAME for SCARES: `ctx.story.hold(seconds)` = no new task, no text message, nothing of mine for that long. `ctx.story.state` = what is done (read only). Your held actions = event `use` with `{id, phase, value}`.

### ctx.objects (GAME): everything with a name
```
objects.get('dy_front') -> Object3D|null      objects.pos('ac_phone') -> Vector3     always answers, from the plan if the model isn't there yet
objects.on(id, fn)                            the player used it
objects.enable(id, bool, {word, hold, reach}) objects.near -> id under the dot
objects.pose(id, 0..1, seconds) -> Promise    move a dy_ along its own hinge or slide
```

## 5. Events
| event | data | from |
|---|---|---|
| `chapter` | {id, checkpoint} | GAME |
| `task` | {id, done} ids: `clock:kitchen`, `mirror:hall`, `penny:1`, `breaker:3`, `photo:p1`, `card`, `message` | GAME |
| `step` | {pos, surface, foot, speed, stair:n or null} your own step | GAME |
| `nana:step` | {pos, surface, foot, speed, stair} her step | brain |
| `nana:drag` | {pos, speed} sheet over floor | brain |
| `nana:moved` | {pos, room} each time she got nearer unseen | brain |
| `door` | {id, open, by, kind:'open'/'close'/'slam'/'latch'/'locked'} | GAME |
| `clock` | {id, running} | GAME |
| `use` | {id, phase:'start'/'hold'/'done'/'cancel', value} | GAME |
| `room` | {id, from} player walked into it | GAME |
| `power` | {on} | GAME |
| `dark` | {room, seconds} light went for a moment | GAME |
| `torch` | {on} | GAME |
| `phone` | {from, text, index} text message arrived | GAME |
| `scare` | {id, phase:'start'/'hit'/'end'} | SCARES |
| `caught` / `respawn` | {} | GAME |
| `ending` | {id:'sit'/'show'} | GAME |
| `pause` | {on} | GAME |
| `clip` | {} | GAME |

## 6. Names in the Blender files
Origin of every `dy_` = the point it turns round or is gripped at. **Modelled in its resting pose** (door shut, photo upright, clock hands at 12). Optional custom properties on the object, read from Blender's own axes: `axis` 'x'/'y'/'z', `open` in degrees or metres, `kind` 'hinge'/'slide'. Without them I use the table.

| name | what | moves |
|---|---|---|
| `dy_front dy_kitchen dy_mudroom dy_back dy_basement dy_nana dy_closet dy_sewing dy_bath` | doors, origin on the hinge line, floor height, middle of the wall | I turn them round Blender Z towards the side in plan.json. Knob, lock and glass are children or joined |
| `dy_bolt_basement` | slide bolt | slide |
| `dy_nana_s` (other sashes `dy_<window id>`) | lower sash, opens at the end | slide z 0.45 |
| `dy_clock_<id>_hour _minute _second _pendulum`, id = grandfather, mantel, kitchen | hands at 12, origin on the axle, clock front = Blender axis `axis` | I turn them |
| `dy_clock_grandfather_door`, `dy_clock_mantel_door` | glass doors | hinge |
| `ac_clock_<id>` | the part you reach for | |
| `mi_hall mi_mantel mi_bath mi_cheval mi_vanity_l mi_vanity_c mi_vanity_r mi_basement` | one flat rectangle each, normal towards the room, UV 0..1. The silver, nothing else (foxing as texture) | |
| `dy_cabinet_bath` | medicine cabinet door, `mi_bath` is its child | hinge 105 |
| `dy_photo_p1` ... `dy_photo_p7` | frame with glass, back and stand. Print = own material `photo_p1` | standing ones: origin at the front bottom edge, they fall on their face. Wall ones p4 p5 p6: origin in the middle, turned to the wall |
| `dy_card` | the card on the fridge, material `card` | taken |
| `ac_sheets`, `dy_sheets_pile` | folded sheets in the linen closet | taken |
| `ac_pennies`, `dy_penny_1`, `dy_penny_2` | dish, two old pennies | taken |
| `ac_vigil_chair`, `ac_bed` | | |
| `ac_phone`, `dy_receiver` | wall phone | lifted |
| `ac_machine`, `la_machine_led_1` | answering machine, the red 1 | |
| `ac_fusebox`, `dy_fusebox_door`, `dy_breaker_1` ... `_10` | up = on, modelled ON | hinge |
| `dy_chair_1` ... `_4` | kitchen chairs, 1 = the pulled-out one, faces the table | moved |
| `dy_lamp_kitchen` | hanging lamp over the table, origin at the ceiling | sways |
| `dy_candle_nana`, `la_candle_1` | candle and flame, `sp_flame` marker at the wick | burns down (scale) |
| `dy_fridge_door dy_oven_door dy_drawer_<n> dy_curtain_<window> dy_shower_curtain dy_kettle dy_cupboard_<n>` | anything else you want to be touchable: any `dy_<id>` with `open` set becomes usable by itself with the word in custom property `word` ("Open") | |
| `dy_<door>_knob` | knob, axis through its middle. Child of its door, or loose: I hang it onto the door | turns 40 |
| `dy_bed_hollow` (visible at the start = pillow with the dent), `dy_bellclapper dy_slippers dy_dressform dy_dresscloth dy_cheval` | | |
| `la_<layer>_<n>` | bulb, tube, shade, screen: glows with its layer | |
| `co_<n>` | invisible collision box, added to my plan boxes. `co_<furniture id>` (e.g. `co_sofa`) takes the place of the plan box with that id | |
| `sp_<id>` | empty, a named place (section 7) | |

Material names that carry a changing picture: `photo_p1..p7`, `card`, `tv_screen`, `phone_screen`. UV 0..1, upright.

## 7. Files on disk
- `game/assets/rooms/index.json` (LIGHT): `{"hall":{"v":3,"file":"hall.glb","bytes":123,"state":"draft"|"final","layers":[...], ...whatever ENGINE and LIGHT need}, "shell":{...}}`. Room ids = plan ids, plus `shell` if it stays one piece, plus `outside`. A room appears in the game as soon as its line is there. `?grey=1` ignores all of it.
- `game/assets/paper/`: `card_front.png card_back.png`, `p1.jpg ... p7.jpg`, later versions `p1_1.jpg p1_2.jpg p1_3.jpg` (nearer each time; `p1_changed.jpg` counts as `_1`), all 3:2 landscape.
- `game/assets/paper/card.json` (UP): `{"lines":[{"id":1,"x0":..,"y0":..,"x1":..,"y1":..}, ...]}` 0..1, origin top left: where I draw the pencil strokes through each task.
- `game/assets/sound/sounds.json` (SOUND): `{"penny_drop":{"files":["a.ogg","b.ogg"],"gain":1,"radius":6,"loop":false}}`.
- `game/assets/nana/` (NANA), `game/assets/ui/` (CHECK), `game/assets/env/` (outside picture, sky).
- Everything relative, under 24 MB a file, no spaces, lower case. Textures KTX2 or WebP/JPG/AVIF.

**Named spots** (`world.spots.get('nana_door')`, usable as `at`): `start, card, clock_kitchen, clock_mantel, clock_grandfather, machine, phone, closet, nana_door, bed_foot, bedside, vigil_chair, vanity, bath_mirror, cheval, hall_mirror, stairs_bottom, stairs_step5, stairs_step11, stairs_top, basement_door, basement_bottom, fusebox, crawl, front_door, back_door, laundry_1..3, chair_1..4, landing_end`. A `sp_<id>` in a room file moves the spot.

## 8. The story, beat by beat: what I call and how long I wait at most
| ch | the player | I call | max s |
|---|---|---|---|
| 0 in | black, front door shuts, phone buzzes (1), walks to the fridge | `scares.run('arrive')` | 6 |
| 1 clocks | takes the card, stops kitchen, mantel, grandfather (any order; each: hold 2 s) | after each `run('clock_stopped',{id,left})`; after the last `run('house_silent')` (board creaks) | 8 |
| | may press the machine | `run('machine_dies')` | 8 |
| 2 mirrors | up to the closet, past her door | `run('nana_door')` first time in view | 4 |
| | takes the sheets, covers five mirrors (hold 2.5 s, back to the room) | during hold `run('mirror_hold',{id})`, not waited for; after `run('mirror_done',{id,left})` | 5 |
| | bath: shuts the cabinet, then covers | `run('bath_cabinet')`, `run('bath_face')` | 8 |
| | vanity | `run('vanity')` when standing in front of it | 12 |
| 3 pennies | takes the pennies, folds the sheet down, closes the eyes, first penny | `run('penny_first')` long silence, resolves when the phone may ring | 14 |
| | leans in for the second | `run('phone_ring')` returns at once, rings until lifted | 2 |
| | kitchen, lifts the receiver | `run('phone_call')`: the voice, line dead, penny, penny, steps, lamp | 45 |
| 4 she's up | goes up to look: the bed | `run('bed_empty')`: lights die in here (`lights.power(false)`) | 10 |
| | goes down with the torch | `run('stairs_mirror')` starts when he steps on the stairs, resolves when he is down or she let go | 30 |
| | basement, sheets, ten breakers | `run('breaker',{n})` each; `run('feet')` at the third flash; `run('breakers_done')` | 6 / 12 / 6 |
| 5 pictures | seven photographs, free order | `run('hunt_start')`, then `nana.setMode('hunt',{anger})` with anger = turned/7; each photo `run('photo',{id,left})` | 6 |
| | after the last | `run('hunt_end')` she is gone, quiet | 8 |
| 6 message | presses the machine (or not!) | `run('message')`, card back, two texts from Ruth, `run('kitchen_chair')` | 40 / 15 |
| 7 sit | sits down in the chair | `run('vigil')` light over 60 to 90 s, Hal rings, `run('bed_sits_up')` | 120 / 15 |
| 7 show | uncovers the hall mirror, stands with his back to the stairs | `run('mirror_finale')` -> `'won'` or `'caught'` | 90 |
| | morning, phone, front door | `run('reflection_stays')` | 12 |
| any | she reaches you | brain emits `nana:reach`; I call `run('caught')` -> `'saved'` or `'dead'`; dead: black, `respawn`, you wake in the vigil chair | 6 |

- `run` starts must work wherever the player stands. If SCARES needs a longer or shorter time, tell me the number.
- During a beat the task is still yours: SCARES moves her, light (via ctx.lights), sound, camera knocks. SCARES never opens or closes a task and never moves the player further than `player.lean/lookAt/kick`.
- Sounds I call myself: `phone_buzz, card_take, card_flip, sheet_take, sheet_throw, clock_stop_<id>, photo_down, penny_take, penny_lay, blanket_fold, breaker_throw, receiver_up, receiver_down, machine_press, chair_sit, torch_click, bolt_slide, pencil_strike, door_rattle, cabinet_shut`. Voices (SCARES calls): `voice_hal_cut, voice_hal_full, voice_nana_call, voice_greeting, voice_hal_dawn, voice_ruth_dawn`.

- **Bathroom:** locked from inside, light under the door, until two other mirrors are covered. Then its latch clicks by itself (event `door` {id:'bath', kind:'unlock'}).
- The kitchen phone rings while the second penny is in your fingers; you can still lay it, or leave it.
- `pencil_strike` = the small "done" sound when a card line or a mirror is finished. In the bathroom it comes when the sheet has settled, `bath_face` starts at the same moment, so the hit can be 0.9 s later.

## 9. window.__game
Everything here in plan space, degrees.
```
ready                    Promise: first real picture can be shown
teleport({pos:[x,y,z], yaw, pitch, fov})     z = eye height, exact, no collision, camera stays. teleport('nana_door') = player stands at that spot
goto(chapter, checkpoint) -> Promise         0..7, '7sit', '7show'
trigger(scareId, args)   setLayer('lamps'|'hall.lamps', v)   freeze(bool)   step(seconds)   settle() -> Promise
info() -> {backend, room, chapter, checkpoint, pos, yaw, pitch, fps, frameMs, gpuMs, calls, triangles, textureMB, missing, layers, errors, nana:{mode,pos,room,distance}}
input({forward, right, yaw, pitch, use, run, light, card})    held until changed; yaw/pitch = degrees per second. null = off
objective() -> {id, text, targets:[{id, pos}]}
use(id)                  as if held to the end      walkTo(spot|pos) -> Promise       release() camera back to the player
seed(n)   save()   load()   ctx
play({from, to | end:'sit'|'show', budget}) -> {ok, trouble, minutes, caught, errors, late, lines}   the robot plays the real game as fast as it can. Budget under 25 s inside look.mjs
```
Address line: `?look=1` (no menu, no mouse lock, fixed seed, no sway, no random events, no warning), `?chapter=4`, `?checkpoint=2`, `?grey=1`, `?mute=1`, `?seed=7`, `?q=high`, `?mode=walk`, `?real=1` (the start as a player has it, wins over look and bot), `?new=1` (rooms from `index_new.json`: newest unbaked shapes).

`plan.json` is copied to `game/plan.json` only by `node game/src/game/sim/plan.mjs` (also part of build.mjs), and only when the real door pivots match it.

Event `phone` carries `nudge: <target id>` when it is help after 75 s without progress (texts in `texts.js`, NUDGE).

Without a browser, seconds each: `bash game/src/game/sim/all.sh nana,scares,body <seed>` plays the whole story to both endings; `node game/src/game/sim/monkey.mjs --seed 3 --from 2 --to 3` plays a clumsy person for a minute, then the robot must still finish. `node game/src/game/sim/build.mjs` saves a working copy, `--serve HHMM` plays it.

Under the dot, whatever the current task asks for wins over drawers and doors next to it. A door you pull open makes you step back by itself.

## 10. Settings keys
`quality, resolution (0.5..1), fov (70), sensitivity (1), invertY, volume, volumeVoice, volumeEffects, subtitles (true), reducedFlashing (false), reducedLoudness (false), headSway (1), bindings {forward..}, gamepad, seenWarning, endings {sit, show}`. Reduced flashing: `lights.flicker` softens by itself.

## 11. Keys
WASD, mouse, E or left button = use (hold), Shift = hurry, F or right button = flashlight, Tab or C = card, T = phone, Esc = pause, V = save clip. Gamepad: sticks, A use, X flashlight, Y card, B phone, LB hurry, Start.
