# HOUSE publications

Everything runs from the sitting-up project root in PowerShell. The mesh build reads plan.json each time. Select one or more of shell, mudroom, basement and outside. Passing test keeps the result in blender/house, leaving other people's lights alone. Passing draft makes the placement version. The normal build saves in the destination directory and renames on success.

```powershell
$blender = 'D:/Blender/blender-5.2.0-windows-x64/blender.exe'
Get-Content tools/lanes.json
python -I tools/gate.py build -- (Get-Command python).Source -I blender/house/surfaces.py
python -I tools/gate.py build -- (Get-Command python).Source -I blender/house/layers.py wood metal paper graphite oak plaster casing edge ceramic
python -I tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/build.py -- outside mudroom basement shell
python -I tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/audit.py
python -I tools/bake.py check shell mudroom basement outside
```

The texture steps require NumPy and OpenCV. They can be skipped while the image sets in maps/ are unchanged. The colour sources and scans in downloads/HOUSE are logged in downloads/CREDITS.md. Raw and reduced sets are both retained so the generator can reproduce either. The grime masks use LIGHT's macro UV and neutral grey convention. The published materials use sitmat. Standard image paths are relative. LIGHT also stores an absolute path for macro sampling.

## Review

```powershell
Get-Content tools/lanes.json
python -I tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/look.py -- entry s=17 w=1408 tag=proof_
python -I tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/look.py -- brass door=0 s=18 w=1080 h=1080 tag=proof_ rooms=shell,hall,landing,nana,outside
```

look.py renders Cycles within the CPU thread share from tools/lanes.json into review/house. Use a short batch on the shared machine. It adds local preview lights, invokes the large scale colour and roughness masks, and appends the latest furniture from UP and DOWN. Lamp power and exposure are preview settings. LIGHT determines the game lighting. The renders contain no play-mode actors or scripted scares. The two production renders above use the plan's eye position in the hall and a 30 cm normal distance from the door skin respectively.

## Interfaces

* build.py provides metric mesh functions, plan openings, slab cutouts and the two flights. finish.py and hardware.py build the surfaced room shells. rooms.py builds the basement, mudroom and visible exterior.
* Doors use the plan id directly after dy_. The handles and basement bolt are real children of their leaves. dy_nana_s is the lower west sash. Furniture, wall pictures, lamp fixtures and the upper guard are the other builders' publications.
* The three real ropes run north at x = 5.38, 3.90, 2.42 from y = 1.20 to 4.40. Pins are 2.00 m from the floor, line sag 4 cm. NANA adds the moving sheets. The trunk bars the easy south bypass. The 10 breaker levers are up, rotating on local X. The sixth coat has initially_hidden set to 1 for the game.
* audit.py checks the Blender publications directly. It opens all nine doors to 87 degrees in memory, sweeps a grid through each opening, probes headroom and support across each run, and checks image links, hinge placement, sash offsets and gameplay names.
* The shared web pipeline watches blender/publish. The shell is divided into the real rooms automatically. Manually requesting a separate in shell job is not supported.

## Second surface pass

The published shell uses the paint and material assignments in second.py. All distances are metres. The last-loaded boards function builds strip oak with eased edges, cupping and nails. Hall and bedroom floors use independent age maps. The original oak, brass and enamel names remain available for the existing basement, mudroom and exterior files. All these sets have been regenerated without the horizontal scratch scan.

The nine layers.py switches select independently seeded passes. The script uses the first-generation paper stock from surfaces.py. Rebuild both scripts in the order above to regenerate the maps from downloads/HOUSE. The staged test mode uses published files for any adjoining rooms without a test file. The audit now includes 30 under-stair foundation tests, 52 checks of the handrail's crown, ENGINE's ray from the right and wall and floor normals, twenty rays toward the casing in the adjoining room and twenty tile face checks under the cabinet.

The Cycles preview uses the same local lights for both builds. The extra rake setting adds a wide sidelight to expose surface relief. The album setting uses only the night lights for the wide shots and knob, and the extra side light for the plaster detail. The HTML reference sheet uses external links for study only. No site photographs are in game assets.

```powershell
Get-Content tools/lanes.json
python -I tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/look.py -- rake paper planks blister missing w=1056 h=862 s=12 tag=detail_ rooms=shell,hall,landing,nana
python -I tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/look.py -- album brass ceiling entry landing nana floor door=0 s=12 rooms=shell,hall,landing,nana,living,kitchen,outside,closet
.\blender\house\compare.ps1
Get-Content tools/lanes.json
node tools/look.mjs --as HOUSE --batch blender/house/round2.json
```

The archived game batch was submitted before the 58 degree lens decision. Keep its lenses for comparisons only. Use the new default lens for future batches. The game batch requests the team's preview index with new=1. This index shows the latest geometry, even when the normal game is using a previously lit version.

Run `node blender/house/verify-export.mjs` to test the fresh GLBs after the hall, landing, Nana, closet and bath exports. It checks the closet pivot on both sides, knob location and parent, wall and ceiling normal strengths, the surface and wear references and each image link. Pass `--live` to check the regular index once LIGHT has baked this version. The two indices may differ during a bake window.
