# Upstairs rooms and family papers

Run in PowerShell at the project root. The supplied textures and photographs are ready to use. Only regenerate the relevant inputs when the art changes.

## Publishing and checking

```powershell
$blender='D:/Blender/blender-5.2.0-windows-x64/blender.exe'
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/build.py -- nana landing closet bath sewing
python tools/bake.py check nana landing closet bath sewing
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/audit.py
python tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 -P blender/up/sheet_check.py
python -I blender/up/clearance.py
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

Python needs Pillow, NumPy and SciPy. The source maps for wear, cloth and art are under D:/Blender Videos/backyard-pov/assets. See downloads/CREDITS.md and reference/UP/SOURCES.md for provenance.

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

