# Upstairs rooms and family papers

Run in PowerShell at the project root. The supplied textures and photographs are ready to use. Only regenerate the relevant inputs when the art changes.

## Publishing and checking

```powershell
$blender=(Get-Command blender.exe).Source
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/build.py -- nana landing closet bath sewing
python tools/bake.py check nana landing closet bath sewing
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/audit.py
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/sheet_check.py
python -I blender/up/clearance.py
node blender/up/cloth_check.mjs
python -I blender/up/web_check.py --new
python tools/bake.py status
```

Pass just one room to the builder to replace one file. It writes a temporary file and renames it. LIGHT picks the rooms up automatically. Keep the maps in place beside these scripts. Round spectacles and the sewing basket come from the local Poly Haven files in downloads/UP/ph. Other furnishing meshes are built here.

The builder reads plan.json, uses metres above the upper floor, then adds its height on export. The audit writes world coordinates in pivots.json. It opens the files independently, checks the mirror planes and planned collision volumes, and tests the cabinet at −105° and the vigil chair at 110°. The chair and throw turn together, with the seat as a child. The bed sheet over the body and the feet belong to NANA.

## CPU proofs

```powershell
$env:UP_WIDTH='1440'
$env:UP_SAMPLES='13'
$env:UP_EXPOSURE='2.93'
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/look.py -- nana whole
```

Use `nana close` at 2.57 EV or `nana coins` at 2.22 EV for the bedside, `nana vanity` for the stool, and `bath cabinet` for the open cupboard. Set `$env:UP_EMPTY='1'` for `nana emptychair` and clear it afterwards. The preview loads HOUSE's shell and exterior, approximates the lighting and uses the first frame of NANA's animation. No preview lamp, camera or body is saved in a room. The browser exposure and light bakes belong to LIGHT. Once each room is current, run `python -I blender/up/web_check.py` to verify the actual exported files and photo sets.

## Rebuilding material and paper inputs

Python needs Pillow, NumPy and SciPy. To rebuild cloth and wear maps, set UP_SCAN_ROOT to the local CC0 library containing ph and other/ambientcg subdirectories. Pillow resolves the printed type from Windows fonts by family file name. See downloads/CREDITS.md and reference/UP/SOURCES.md for provenance.

```powershell
python -I blender/up/surfaces.py
python -I blender/up/details.py
python -I blender/up/wear.py
python -I blender/up/mint.py
python -I blender/up/fittings.py
python -I blender/up/care.py
python -I blender/up/guest.py
python -I blender/up/quilting.py
python -I blender/up/pen.py
python -I blender/up/pencil.py
python -I blender/up/textiles3.py
python -I blender/up/textiles4.py
python -I blender/up/bath3maps.py
python -I blender/up/cabinet.py
foreach ($i in 1..7) {
    powershell.exe -NoProfile -File blender/up/print.ps1 "p$i" "reference/UP/proof$i.png" 2 2 0 4
}
powershell.exe -NoProfile -File blender/up/print.ps1 p7 reference/UP/p7.png
python -I blender/up/index.py
```

The second pass is in round2.py, executed by build.py. Mint.py needs reference/UP/mint.png and writes maps/die.npy. Care.py uses the bird print in maps. The close-up comparison notes are in reference/UP/round2.md. The shared game camera batch is lookgame.json. Use it only for requested reviews and read tools/lanes.json first.

Pen.py draws Opal's strokes, including the five-item card with two strike lines for task five. Wear.py uses the same strokes for the linen tag. Each invented family photograph has four versions. The unchanged 2019 print uses its full-size source. In p7_3 the place between the two relatives is empty as requested by SCARES. The built-in image tool prompts are in reference/UP/prompts.md.

The head test defaults to the baked room set. To test the same geometry as ?new=1 use `python tools/gate.py build -- node blender/up/head-new.mjs --seconds 15`. This wrapper redirects only reads of the room index in its own process. Use `python -I blender/up/curtain_check.py` for the bounds of the shower fabric during the motion in early.js.


## The cabinet cloth and the bed at rest

NANA supplies the recumbent collision body in `tmp/nana/bed_collision.npz` from `blender/nana/opal_rig.py`. The portrait, posed right hand, open palms and bed topology are in `tmp/nana/for_up.npz`. NANA's `handoff.mjs` and `handoff.py` regenerate this file. The open hand is the high resolution hand from the player rig, mirrored for the other side and scaled to Opal. The bed uses her resting right hand and its reflected mate. The pressure and cloth solves have no runtime physics dependency.

Read the current lanes before each job. With the room files and the character handoff in place, run these commands from the project root.

```powershell
$blender=(Get-Command blender.exe).Source
$python=(Get-Command python.exe).Source
Get-Content tools/lanes.json
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/sim4.py -- veil
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/press4.py
Get-Content tools/lanes.json
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/tube6.py
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/strike6.py
python -I blender/up/pressure_check.py
Get-Content tools/lanes.json
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/proof6.py
Get-Content tools/lanes.json
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/veil-look.py
Copy-Item -LiteralPath tmp/up/pressure.bin -Destination game/assets/nana/pressure.bin
Get-Content tools/lanes.json
python tools/gate.py build -- node blender/up/cloth_check.mjs
Get-Content tools/lanes.json
python tools/gate.py build -- node blender/up/tube_check.mjs
Get-Content tools/lanes.json
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/sim4.py -- bed
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/bed4.py
python -I blender/up/drape_check.py
Get-Content tools/lanes.json
$env:UP_REST='1'
$env:UP_RAKE='1'
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/look.py -- nana profile4 fingers4 rd3
Remove-Item Env:UP_RAKE,Env:UP_REST
```

Both Blender simulations use the clothing solver at 50 frames per second and collision surfaces projected from the actor. The cabinet uses 6 frames out, 15 held and 9 back with a separate mouth track. The elapsed time in the game comes from SCARES. The CPU finishing passes resample the Blender caches, relax tension against the detailed collision surfaces and form the narrow folds and hems. The cabinet has 207 columns and 231 rows. The gzip stream contains three little-endian uint16 values for width, height and pose count. Then each pose has planar X, Y, Z and lighting multiplier arrays quantized to signed int16 at 24000 units per metre. Rest is absolute. Closed, open, return and sway are displacements from rest. The runtime reconstructs normals after blending.

The cabinet has a second pass. `press4.py` exports the original drape for the raking-light study in `veil-look.py`. Keep that intermediate file local. `tube6.py` moves the pressed patch 94 mm closer while the pinned edges stay put. It bakes direct and indirect Cycles light from a 396 by 38 mm overhead diffuser into all five poses. A separate area light represents the glazed tile beside the basin for a second transfer on both pressed poses. `strike6.py` mixes 70% of the tube and 30% of the local bounce at contact, adds tile fill at the heel of the palm and beneath the chin, accounts for the lower wall of the mouth and writes the final `tmp/up/pressure.bin`. The fill mask is zero through the nose, eyes and mouth. `pressure_check.py` checks the compressed file for projection, fold detail, hand and jaw shading, the open cavity and the pinned surface. `tube_check.mjs` uses the gameplay simulation to test the lamp and sound timing, including cancellation and a manual switch change during the scare. The game applies this as vertex colour before the room lights. `proof6.py` shows that multiplier in isolation on the game cotton. The still in `review/UP/bath-after-lit.png` uses the same camera as `bath-after.png` and a lamp setting of 0.30.

The bed output `bed_rest.npy` has 164 rows by 126 columns of XYZ triples in Opal's local space, exactly matching the order from the handoff. NANA's `pack.py` handles the motion and generates `game/assets/nana/bed.bin`. For an unpublished study pass `--draft` to `bed4.py` and use `UP_REST=draft`. The full-size comparisons are in `review/UP/round4.html`.


## Standing, dragging and reaching

The upright delivery uses one 177 by 160 material grid from crown to hem. Positions use local Three coordinates in metres with +Z forward. Column 0 is at the back, 80 at the face. `standing_rest.npy` contains a single pose. The 16 samples in `standing_walk.npy` wrap. The 12 samples in `standing_reach.npy` start at rest and end with the right arm raised. NANA owns the packing, lights, materials, stairs, head turns and runtime pose blending.

The source actor comes from `tmp/nana/standing.npz` with rest, walk, reach and triangle indices f. The detailed face is from `tmp/nana/for_up.npz`. The first stage runs the cloth over animated collision surfaces at 30 fps with a pinned crown. The second samples the moving material grid, fits the smaller face, restores the pressure ridges and carries the lag from the two simulated strides into the loop. The last stage fits the fabric to the arm with nearest triangle tests, checks gait continuity and verifies clearance at the outstretched hand.

```powershell
$blender=(Get-Command blender.exe).Source
$python=(Get-Command python.exe).Source
foreach ($pose in @('rest','walk','reach')) {
    Get-Content tools/lanes.json
    python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/hang5.py -- $pose
}
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/standing5.py --draft
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/standing5.py motion --draft
Get-Content tools/lanes.json
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/upright_check.py -- --draft --skin --fit
Get-Content tools/lanes.json
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/torch5.py -- --draft 1m 2m5 5m side back jaw walk0 walk8 walk12 reach5 reach8 reach11
```

For delivery copy the three fitted arrays from `tmp/up` into `blender/up` together. To verify the delivered arm independently, use `upright_check.py` without flags. The Cycles test uses household cotton and a light blocker inside the sheet. Only the browser shows NANA's final light transmission, lace, ageing, intake and turn.


After NANA runs the packing step, `game5_check.py` decodes the browser files and compares the 29 supplied upright poses and the resting bed against the source arrays. The largest allowed position change from quantization is 0.0251 mm per coordinate.

```powershell
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/game5_check.py
```


## The sheet that falls from the middle washing line

`fall_source.mjs` samples the 188 by 45 hanging grid in the game, keeping the material order. It exports metres in Blender coordinates relative to the start of line two and the basement floor. `fall7.py` runs a cloth simulation with the concrete slab and self-collisions. `fall_finish.py --mesh` selects 21 samples along the 1.1 second arc. `fall_visibility.py` bakes Cycles visibility within 18 cm on both sides of the fabric. The last pass packs changes in position and one byte of visibility per vertex into `fallen.bin`.

```powershell
$blender=(Get-Command blender.exe).Source
$python=(Get-Command python.exe).Source
Get-Content tools/lanes.json
python tools/gate.py build -- node blender/up/fall_source.mjs
Get-Content tools/lanes.json
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/fall7.py
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/fall_finish.py --mesh
Get-Content tools/lanes.json
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/fall_visibility.py
Get-Content tools/lanes.json
python tools/gate.py build -- $python -I blender/up/fall_finish.py
Get-Content tools/lanes.json
python tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/fall_look.py
Copy-Item -LiteralPath tmp/up/fallen.bin -Destination game/assets/nana/fallen.bin
Get-Content tools/lanes.json
python tools/gate.py build -- node blender/up/fall_check.mjs
```

The room preloads the file with the household textiles. In `props.js`, `fall(src)` transfers the live position, yarn colour, stain and cotton material. The motion begins at the current wind deflection, settles to the exact floor height, and retains a 2 mm minimum gap for the surface of the slab. `fall_check.mjs` exercises this path at 24, 60 and 120 Hz, tests the floor contacts and verifies that removing the pile leaves the original sheet intact. The separate Cycles study uses the game cotton weave and a neutral tint. The stain and stitched edging are supplied by the hanging sheet in the game.
