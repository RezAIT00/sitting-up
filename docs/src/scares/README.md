# Scares: how to fire, tune and test them

**Fire one:** `__game.trigger('<id>')` puts house and player in place and plays it. Small ones: `__game.trigger('pool:<id>')`.
Picture or clip: `node tools/look.mjs --as <ROLE> --clip 8 --chapter 2 --trigger bath_face --lead 1`

| scream | id | chapter | when it hits after the trigger |
|---|---|---|---|
| 1 face through the cloth, bathroom mirror | `bath_face` | 2 | 1.1 s |
| 2 the telephone, and her eye | `phone_ring` | 3 | at once |
| 3 second pair of feet in the stairs mirror | `stairs_mirror` | 4 | needs a walk down: `test/drive.js` stairs |
| 4 the sheet comes down over YOU | `sheet_over` | 4 | 1.25 s |
| 5 the black phone screen | `kitchen_chair` | 6 | screen off 1.6 s, she rises 3.4 s, hit 4.3 s |
| 6 she sits up in the sun | `bed_sits_up` | 6 | 3.5 s |

Others: `vanity feet bed_empty phone_call hunt_start caught mirror_finale reflection_stays ice_slab machine_dies penny_first vigil breaker breakers_done photo hunt_end mirror_hold mirror_done bath_cabinet nana_door house_silent clock_stopped message message_waiting dawn_call arrive`
`caught` takes `{deaths: 0..3}` (four different ways to go), `photo` takes `{id: 'p1'..'p7'}`, `mirror_hold` takes `{id: 'mantel'|'cheval'}`.

**Tune:** every number is in `beats.js`, in milliseconds. Live: `__game.ctx.scares.beats.bath_face.hitAfterDone = 900`, then trigger again.
Pacing: `PACE` in `director.js`. Her speeds and patience: `CFG` in `../nana/brain.js`.

**Test** (node, no graphics card, in `test/`):
| command | what it proves | time |
|---|---|---|
| `node scenes.mjs all` | every scene runs to its end, cleans up, gives control back | 2 s |
| `node corners.mjs 0.25` | about 2000 places where he could hide with his back to her: none is safe | 8 s |
| `bash chaos.sh 1 12` | 12 players who do what they like: she never pops up, jumps or vanishes in view | 10 s |
| `bash all.sh 1,2 300` | hunt bots: never moves while seen, never stuck | 4 s |
| `node night.mjs 3 5` | director and small things over a whole night | 4 s |
| `bash ../../game/sim/all.sh nana,body,scares 5` | the whole story, both endings (GAME's) | 4 s |

## Three frames for judging a scare
`node tools/look.mjs --as SCARES --chapter 2 --js "import('/game/src/scares/test/drive.js').then(m=>m.strip(__game.ctx,'bath_face'))"` plays the scare in the real game and shows, exact to the frame, the last quiet picture, the 2nd frame after the hit, +0.5 s and +1.2 s as one screen. Then `python game/src/scares/test/strip.py <picture> bath_face` writes `review/SCARES/bath_face.png` (three side by side) and `_4.png`. Other moments: `{phase:'hand'}`, `{second:2, third:3.6}`, other scare id: `{event:'...'}`.

`all.sh` and `chaos.sh` end with ALL CLEAN (exit 0) or BAD (exit 1). Before Dec 26, 22:54 both returned 0 whatever happened: read the lines of older runs, not their exit code.
