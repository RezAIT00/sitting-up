# Opal

The browser entry point is `game/src/nana/body.js`. It creates a light stand-in immediately. Await `ctx.body.ready` for captures. The actor uses metres, faces its own positive Z, and receives Three vectors at floor level. A bed pose adds the height of the plan mattress on the upper floor. Its centre is the hip pivot. The dent in the pillow is at plan coordinates (0.72, 2.35, 3.645).

## Controls

- `play(name, {at, fade, duration, speed, from, to})` accepts the CONTRACT states and resolves at the end of a one-shot. `setSpeed(metresPerSecond)` controls stride. `speed` in play options is a playback rate.
- `set({turn, breath, sit, phase, lean, reveal, lidL, lidR, jaw})` accepts radians for turn, 0 to 1 for the others. `setPhase(name, fraction)` scrubs. Phase zero is left contact. The brain owns movement. The viewer moves only inside the test page.
- `freeze(true)` stops the gait, with 0.6 seconds of diminishing hem motion. The brain can still drive `breathe(amount)`. A closed lid is zero and the resting opening is .35. `face(amount)` uncovers her. `penny(1, true)` covers her right eye.
- `eyes(0)` shuts both eyes. They reopen over 1.26 seconds after holding for 0.92 seconds. A penny holds the lid under it closed. This timing is independent of the walk freeze. Set separate openings with `set({lidL, lidR})`.
- `caught(kind)` puts one of four heads in front of the camera in the room's light. SCARES controls how long the face stays. `caught(null)` returns the head to the body, puts the torch back and restores the previous light level. For a still, `caught(kind, seconds, studyIndex)` picks a pose from 0 to 7 and freezes its clock.
- `body_cloth.js` attaches the medicine cabinet sheet. `ctx.cloth.cover('bath', progress)` and `ctx.cloth.pressPose('bath', {press, mouth, hollow, sway, t, dy})` scrub the continuous surface. `ctx.cloth.facePress('bath')` runs a default 1.8 second cycle. UP supplies the mirror covers, laundry and bed linen. The hand fold tracks the bottom edge of that cloth.
- `double()` returns a second independently posed shrouded body for the vanity. Its caller updates and disposes it. The compressed cache is fetched once.
- The illustrated identity sheet is `opal.png`. Use the three living panels only for family photographs. The illustrated bed panel there has the living mole. The corrected texture source is `opal-bed.png`. It places the mole on Opal's right cheek. The right hand and band use the right wrist and ring joints. Image prompts are in `portrait-prompts.md`.

## First-person hands and reflection

`game/src/nana/body_player.js` owns the first-person rig on camera layer 1 and the player's reflection on mirror layer 2. GAME supplies arm sway and trigger timing. `hold('phone')` raises the screen in 0.35 s and `hold(null)` blanks it immediately and clears the view in 0.25 s, completing the 0.35 s motion below the frame. The printed card turns over in 0.55 s. Both can coexist with the right-hand light. The lamp transform is the centre of the lens, pointing towards local negative Z. Grip targets are in world space during contact.

`act(name, progress, {id, target, grip})` and `done()` use the hooks in CONTRACT. `coinAnchor(1)` returns the position and orientation of the first penny, on her right. The moving penny is a copy of the minted prop when it is loaded. The reflected body can be held in place with `hands.body.detach(seconds)` and made to look round by up to 20 degrees with `hands.body.turnHead(1, seconds)`. A second head can take `smile` from 0 to 1 in the settings passed to `sample`.

Rebuild and test the player separately from Opal's cloth. The generated hand skin is stored in cold.png. The original procedural normal field in dermis.webp models pores and fine crossing creases. The runtime WebP uses the same dimensions, framing and orientation. The phone has its own palm chart. The chart join at the thumb follows the joint crease and the four finger pads continue around the glass. The paper grip leaves the ring finger and little finger flexed behind the lower margin. The shared packed topology keeps normals continuous at both sets of chart boundaries.

The grip comparisons in `review/nana/hand2-proof.html` link to the unaltered captures. The two comparison photos from [PxHere](https://pxhere.com/en/photo/971207) and [Sittikan Raingkun](https://pxhere.com/en/photo/1601890) are CC0. They are used only for review.

```powershell
$env:OPENBLAS_NUM_THREADS=1
python -I blender/nana/grips.py
python -I blender/nana/mourner.py
python -I blender/nana/dermis.py
python -I blender/nana/grip_contact.py
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/verify-grips.mjs
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/verify-eyes.mjs
```

The contact test measures mesh vertices, edge midpoints and triangle centres against the collision surfaces in millimetres. The JavaScript tests exercise card reversal, release, both pennies, the co-moving knob and the reflected pose. The close-up test checks the cheek and eyelid surface at seven points through release on each eye and one point on each thumb stroke, with a camera 15.5 cm from the right penny. `round3Faces.json` checks the new catch order through the game camera.

## Rebuilding from the project root

Use Blender 5.2 on your shell path for the commands below. The local rig under `downloads/NANA` is the modified compact Meta MHR rig from the licensed local library described in `downloads/CREDITS.md`. The derived posed data, feet and hand are covered by the included Apache 2.0 licence. NumPy, SciPy, scikit-image and Pillow are used for mesh, volume and new material generation. The WebP portrait is a format conversion of the generated source. No online data are needed.

```powershell
$env:OPENBLAS_NUM_THREADS=1
python -I blender/nana/opal_rig.py
foreach ($motion in 'walk','stairs','bed','chair','reach') {
  python tools/gate.py build -- blender -b --factory-startup -Y --python-exit-code 1 -P blender/nana/weave.py -- $motion
}
python -I blender/nana/pack.py
python -I blender/nana/lace.py
python -I blender/nana/ring.py
# UP publishes the bathroom pressure clip. See blender/up/README.md.
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/verify.mjs
node tools/look.mjs --as NANA --batch blender/nana/stage.json
```

Use `node blender/nana/contact.mjs` to compare the moving sheet to the compressed bedroom model. It checks 65 samples across the sit-up against the fitted linen, the pillow and its lace on a 2 mm grid. The script applies the same between-frame cushion contact correction as the browser.

`stage.json` uses the neutral review page with a warm key, cold backlight and an approximate contact shadow. Its audio cues use SOUND's shipped files. `bedroom.json` uses the actual game. CHECK's look runner handles the shared GPU queue. For a separate geometry inspection use `python tools/gate.py preview -- blender -b --factory-startup -Y --python-exit-code 1 -P blender/nana/sit_preview.py`. This uses UP's published bedroom and light rig and the final sit sample. The cotton material in this CPU view comes from UP's linen.

## Reproduction notes

`opal_rig.py` animates the posed human surface using the rig's skin weights and contact targets. `weave.py` adds collision modifiers to the animated mesh and floor, and runs Blender Cloth on a pre-pleated sheet with small guided areas. `pack.py` filters and resamples the simulations and adds shallow creases, stabilizes the brow and removes mattress penetrations. There are 17 samples in bed and 57 upright. The first upright sample is the resting state followed by two 16-sample cycles, 12 chair samples and 12 reach samples. The walk and stairs each crossfade two successive cycles at matching contacts. The ascent reuses the stair cloth and adjusts feet and hem for uphill travel. Head rotation, jaw and lid adjustments, breath, pace, reach interpolation, and the last hem motion are runtime controls. There is no live cloth solver in the game.

The packed format is gzip with four little-endian uint16 header fields (width, height, frames, version) followed by int16 temporal deltas for X, Y, Z and cavity occlusion, in planes. The unit is 1/20000 m. `body-cache.js` handles interframe blending, dynamic smooth normals, lace, toe geometry, and the small cloth patch that moves while she breathes. `body-head.js` builds the first sculpt with modelled eye sockets, brow, nose, jaw, fine swept hair, binding, gown and copper coins. The facial grid splits at the lips and lid margins. The lids wrap two independent corneas with radial iris pigment. Flyaways are strips with generated hair alpha. The eye and mouth apertures exclude the corresponding parts of the portrait. When the UP pennies are loaded, the binding code copies their stamped geometry. The fallback penny is plain.
 
## Inspecting round two

Open `review/nana/comparison.html` for browser captures beside two published sheet photographs. The external photographs load from their publishers and are not shipped. The local portrait is a generated reference for this character.

To reproduce one study, run `node tools/look.mjs --as NANA --batch blender/nana/second.json` from the project root with the desired batch filename. CHECK handles the shared GPU queue.

| Batch | What it shows |
| --- | --- |
| `second.json` | The sloping shoulders, loose hem and mouth at three metres and one metre. |
| `finalRise.json` | The end pose and 3.65 s video. The 0.9 s rise uses the normal speed. A 0.47 s hold and 0.31 s head turn give more time for inspection. SCARES controls the shorter pause and turn in play. |
| `bathProof.json` | Face and both hands under the cabinet sheet, first at impact and then with the mouth open. |
| `profiles.json` | The resting face in candlelight. |
| `lids.json` | Resting eyes, closed lids, then a penny on her anatomical right. |
| `catchProof.json` | All eight studies at 157 ms. This sheet preserves round two. The four in play now use studies 4, 1, 2 and 0, counting from zero in reading order. |

The film and stills use the game camera. The gallery and eye batches copy the live canvas to a plate for comparison. Give each plate a fresh scene so no previous capture overlaps the next one.

Use the included `mesh_preview.mjs` and `pose_preview.py` together for a CPU inspection. For example, run the following from the project root.

```powershell
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/mesh_preview.mjs sit 1 1.16
python -I blender/nana/ankle.py
python tools/gate.py preview -- blender -b --factory-startup -Y --python-exit-code 1 -P blender/nana/pose_preview.py -- sit upright-check 880
```

Other poses are `face lid jaw`, `caught studyIndex`, `stand yaw breath` and `press mouth`. CPU inspections are for geometry only. All final light decisions use the browser.

## Full-body portrait and contact checks

The layer-two player uses the closed MHR surface in `mourner-coat.bin`. The UV seams share the positions, normals and four bone weights of the underlying vertices. `mourner.webp` is the unaltered fictional portrait from `mourner.png` transcoded to WebP. The first-person sleeve and the reflection share this texture. The mirrored prop grips are the actual layer-one meshes sharing geometry. The elbow solver follows their world-space wrists.

The last portrait calls `await q.dress()` on the result from `makeHead` before registering with the engine. The posed hands come from `fingers.bin`. The long nightdress, hands, and feet share `lawn.webp`. The ring is on Opal's anatomical right. Her body and the SCARES portrait handle mirror reversal separately.

Run from the project root in the shared local build checkout. The drape packer uses UP's latest `blender/up/bed_rest.npy` together with the original 17-sample motion. Keep the cloth caches in `tmp/nana` for rebuilds. The original contact meshes handed to UP are in `tmp/nana/for_up.npz`. Regenerate from `handoff.mjs` and `handoff.py` only if a new reference is needed. The current pack includes the fitted rest pose, so it differs from the original handoff.

```powershell
$env:OPENBLAS_NUM_THREADS=1
python -I blender/nana/ring.py
python -I blender/nana/percale.py
python -I blender/nana/pack.py bed up feet
node blender/nana/contact.mjs
node blender/nana/verify-steps.mjs
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/verify-stride.mjs
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/verify-feet.mjs
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/verify-dress.mjs
```

The level path test projects every foot vertex into world space through two cycles at each gait. It measures stance drift, sole clearance, the height of the trailing hem and both swing arcs. The stair tests move over both flights at a hundred positions per tread in both directions. They cover support through each planted phase plus the toe, forefoot and heel during swing. The bed test compares all 17 frames and three intermediate positions per pair with the published mattress and pillow. The bath test compares every pressure vertex with UP's actual bake at 96% mouth opening. The old pressure exporter writes only a local study.

## Upright cloth and face updates

Run `python -I blender/nana/standing.py` after exporting the animated collision surfaces and before sending them to UP. It makes `tmp/nana/standing.npz` with the rest mesh, a sixteen-frame walk that drags one foot, twelve frames of a single-arm reach and their common triangles. UP publishes the fitted `standing_rest.npy`, `standing_walk.npy` and `standing_reach.npy` in `blender/up`. Keep these three together. The packer maps the original stair and chair simulations onto the denser face grid. It keeps the simulated lap, train and raised hem. Run `python -I blender/nana/pack.py up` to publish. Use `up draft` to read the alternative data in `tmp/up` and write only to `tmp/nana`.

In upright version 2 the fourth channel holds crease occlusion in the low byte. Bits 8 through 13 encode how far the sheet hangs from the nearest point on the body. Zero means skin immediately behind the cloth. One means a fully backlit loose fold. `body-cache.js` interpolates this field and adds diffuse light returned by the skin and upper folds before assigning `cottonTransmission`. The sheet still receives ordinary room light and crease shading with a renderer that lacks the attribute. The close-up breath deforms the cloth about 20 mm at the mouth and updates neighbouring normals. The head turn carries the hollow with it. `hollow` is a second scalar attribute for the soft room light. It ranges from 0.205 under the brow to 1 on open cloth. A narrower zone follows the mouth as it draws air. Neither mask changes the torch direction.

The lid, coin and jaw updates in `body-normals.js` use precomputed moving vertices and all incident triangles. Attribute uploads merge between draws. The controls still use the same timeline. Run `node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/time-face.mjs` for local medians and 95th percentiles. Run it with `--save` on a baseline and `--check` on a candidate to test every position and normal of the face across eight poses. The comparison file is local to `tmp/nana`.

The player's articulated leather boots in `body-boots.js` sit over the closed stocking mesh. Each foot has a ground shadow on mirror layer 2. The sides of the coat, head and turned ear use separate projections. Run `python -I blender/nana/mourner.py --test` for an offline fit check, and omit the option to publish the coat.

For shared game captures use the `finalHands.json`, `mirrors.json`, `sleeves.json`, `finalCloth.json` and `finalRise.json` batches through the team's look tool. The `transmission.json` batch uses ENGINE's next renderer to check transmitted room and torch light. `bounce.json`, `under.json` and `soles.json` check the final approach, catches, candle portrait and bed with that renderer.

## Close-up checks

All measurements below use the runtime geometry and the same pose functions as the game. From the root, run each with `node --no-warnings --experimental-loader ./blender/nana/mapping.mjs` followed by the script path.

- `blender/nana/verify-cotton.mjs` covers 65 gait and 25 breath samples from 1 m. It checks triangle winding, continuity, normals and the matte material. In the pinched fold over the lower ribs, the two sides used to trade places at toe-off. On loading the 160 by 177 version 2 bake, the actor redistributes 13 lateral samples in this pleat during the walk. Vertical motion, depth, rest, arm and stair frames stay as baked.
- `blender/nana/verify-wrap.mjs` casts rays against the actual face under the torn strip at nine jaw openings. The centre of the strip presses the skin down by about a millimetre. The cheek fit, knot, loose threads and cotton weave are generated in `body-binding.js`. Five drapes are fitted once per load and shared between the two portraits. Only the changing areas are updated as the jaw opens.
- `blender/nana/time-face.mjs` independently compares the moving normal patches against a full recomputation at each of eight poses. The optional saved position baseline is specific to a sculpt.
- `blender/nana/verify-grips.mjs` checks both card faces at 52, 58, 70 and 80 degrees. The player dips his wrist to change grip during the original 0.55 second turn. The card stock rotates continuously. A second set of UVs on each sleeve carries the work jacket threads at about one millimetre pitch.
- `blender/nana/verify-finale.mjs` visits the ending three times. It checks that the geometry and materials for all 65 meshes were prepared during startup. It also tests the catch light at the original 3.5 exposure, its fade and restoration of the torch after a cut.
- `blender/nana/verify-laundry.mjs` checks both sides of the linen fold as the heel lifts 20 degrees. It traces 960 sight lines to the covered shins and 24 to the toes from the breaker. The leg vertices above the ankle are compared with both layers of moving cloth. `verify-feet.mjs` checks the 4 to 6 mm free nail edges and restores the feet for the bed and stairs.
- `hands8.json` records the accepted phone in lamp light and darkness. `repair9.json` records the relaxed card pose, 20 degree reflection, upright face, candle portrait, stare and all four catches. `laundry10.json` puts the camera at the height of the penny pickup.
- `joint5.json` records the same 3 metre to 60 centimetre approach twice in the hall. The first pass uses the lamp. At 5.8 seconds the second starts with the torch. `style5.json` uses the same page for the back of the card, phone sleeve, mirror cuffs and penny. Both batches select the next renderer with the explicit material controls.
