# Opal

The browser entry point is `game/src/nana/body.js`. It creates a light stand-in immediately. Await `ctx.body.ready` for captures. The actor uses metres, faces its own positive Z, and receives Three vectors at floor level. A bed pose adds the height of the plan mattress on the upper floor. Its centre is the hip pivot. The dent in the pillow is at plan coordinates (0.72, 2.35, 3.645).

## Controls

- `play(name, {at, fade, duration, speed, from, to})` accepts the CONTRACT states and resolves at the end of a one-shot. `setSpeed(metresPerSecond)` controls stride. `speed` in play options is a playback rate.
- `set({turn, breath, sit, phase, lean, reveal, lidL, lidR, jaw})` accepts radians for turn, 0 to 1 for the others. `setPhase(name, fraction)` scrubs. Phase zero is left contact. The brain owns movement. The viewer moves only inside the test page.
- `freeze(true)` stops the gait, with 0.6 seconds of diminishing hem motion. The brain can still drive `breathe(amount)`. A closed lid is zero and the resting opening is .35. `face(amount)` uncovers her. `penny(1, true)` covers her right eye.
- `eyes(0)` shuts both eyes. They reopen over 1.26 seconds after holding for 0.92 seconds. A penny holds the lid under it closed. This timing is independent of the walk freeze. Set separate openings with `set({lidL, lidR})`.
- `caught(kind)` puts one of four heads in front of the camera in the room's light. SCARES controls how long the face stays. `caught(null)` returns the head to the body, puts the torch back and restores the previous light level. For a still, `caught(kind, seconds, studyIndex)` picks a pose from 0 to 7 and freezes its clock.
- `body_cloth.js` attaches the medicine cabinet sheet. `ctx.cloth.cover('bath', progress)` and `ctx.cloth.pressPose('bath', {press, mouth, hollow, sway, t, dy})` scrub the continuous surface. `ctx.cloth.facePress('bath')` runs a default 1.8 second cycle. GAME still supplies the other mirror covers and laundry.
- `double()` returns a second independently posed shrouded body for the vanity. Its caller updates and disposes it. The compressed cache is fetched once.
- The illustrated identity sheet is `opal.png`. Use the three living panels only for family photographs. The illustrated bed panel there has the living mole. The corrected texture source is `opal-bed.png`. It places the mole on Opal's right cheek. The right hand and band use the right wrist and ring joints. Image prompts are in `portrait-prompts.md`.

## Rebuilding from the project root

The local rig under `downloads/NANA` is the modified compact Meta MHR rig from the licensed local library described in `downloads/CREDITS.md`. The derived posed data, feet and hand are covered by the included Apache 2.0 licence. NumPy, SciPy, scikit-image and Pillow are used for mesh, volume and new material generation. The WebP portrait is a format conversion of the generated source. No online data are needed.

```powershell
$env:OPENBLAS_NUM_THREADS=1
python -I blender/nana/opal_rig.py
foreach ($motion in 'walk','stairs','bed','chair','reach') {
  python tools/gate.py build -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/nana/weave.py -- $motion
}
python -I blender/nana/pack.py
python -I blender/nana/lace.py
python -I blender/nana/ring.py
python -I blender/nana/pressure.py
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/verify.mjs
node tools/look.mjs --as NANA --batch blender/nana/stage.json
```

Use `node blender/nana/contact.mjs` to compare the moving sheet to the compressed bedroom model. It checks 65 samples across the sit-up against the fitted linen, the pillow and its lace on a 2 mm grid. The script applies the same between-frame cushion contact correction as the browser.

`stage.json` uses the neutral review page with a warm key, cold backlight and an approximate contact shadow. Its audio cues use SOUND's shipped files. `bedroom.json` uses the actual game. CHECK's look runner handles the shared GPU queue. For a separate geometry inspection use `python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/nana/sit_preview.py`. This uses UP's published bedroom and light rig and the final sit sample. The cotton material in this CPU view comes from UP's linen.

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
| `catchProof.json` | All eight studies at 157 ms. The released variants use studies 1, 3, 0 and 2, counting from zero along the top row. |

The film and stills use the game camera. The gallery and eye batches copy the live canvas to a plate for comparison. Give each plate a fresh scene so no previous capture overlaps the next one.

Use the included `mesh_preview.mjs` and `pose_preview.py` together for a CPU inspection. For example, run the following from the project root.

```powershell
node --no-warnings --experimental-loader ./blender/nana/mapping.mjs blender/nana/mesh_preview.mjs sit 1 1.16
python -I blender/nana/ankle.py
python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/nana/pose_preview.py -- sit upright-check 880
```

Other poses are `face lid jaw`, `caught studyIndex`, `stand yaw breath` and `press mouth`. CPU inspections are for geometry only. All final light decisions use the browser.
