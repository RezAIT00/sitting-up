# HOUSE publications

Everything runs from the sitting-up project root in PowerShell. The mesh build reads plan.json each time. Select one or more of shell, mudroom, basement and outside. Passing test keeps the result in blender/house, leaving other people's lights alone. Passing draft makes the placement version. The normal build saves in the destination directory and renames on success.

```powershell
$blender = (Get-Command blender).Source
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

## Cellar and mudroom

Run the following from the project root after the shared surface generation above. The utility scripts use the existing HOUSE scans, DOWN's wool and knit maps and UP's lettering. The six hanging*.npy grids are the cached results of the cloth simulation. Run hang.py to regenerate them if changing the tailoring or simulation. The room builds use the cached grids.

```powershell
Get-Content tools/lanes.json
python -I tools/gate.py build -- (Get-Command python).Source -I blender/house/utility.py walls slab other
foreach ($pass in 'printshop','soot','salt','weave') {
    python -I tools/gate.py build -- (Get-Command python).Source -I "blender/house/$pass.py"
}
python -I tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/hang.py
python -I tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/build.py -- shell basement mudroom test
python -I tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/audit.py -- test
python -I tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/look.py -- test tungsten gravity ticket shop w=1600 h=1024 s=18 tag=cb3_ rooms=shell,basement
python -I tools/gate.py preview -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/look.py -- test tungsten sleeve winter laundry w=1120 h=816 s=12 tag=um3_ rooms=shell,mudroom
```

Remove test on the build command to publish the chosen files once LIGHT is ready. The damp masonry and slab use the shell. Mechanical equipment, canning shelves, furnace pilot, drain and stored objects use basement. Laundry, coats and the meltwater are in mudroom. The closet press belongs to UP. The audit includes three wall-side clearance rays per tread on the upper flight to catch the nosing tips that used to show above the stair skirt.

```powershell
python -I tools/bake.py check shell basement mudroom
python -I tools/bake.py in basement
python -I tools/bake.py in mudroom
python -I tools/gate.py build -- (Get-Command node).Source blender/up/head-new.mjs --seconds 25
node tools/look.mjs --as HOUSE --batch blender/house/cellar.json
node tools/look.mjs --as HOUSE --batch blender/house/utility.json
```

The two browser batches use the fresh geometry index. Each includes a still at default brightness. The other wide views request the room lamp layer. The layer has no effect until a matching bake exists. Cycles work lights are local to look.py.

Run `node blender/house/verify-utility.mjs` to check the utility room and cellar exports, or pass `--live` after lighting matches the current geometry. It checks relative image links, the hidden coat, coat pivots, breaker count, firebox placement, decal materials and cobweb clearance.

When updating coats after LIGHT has frozen the static room, build the mudroom with `test` first and run `compare-cloth.py`. It compares the staged and published files. Small rounding differences in bevel UVs are restored from the frozen mesh. Adding `-- publish` commits only the coat changes after comparing the saved geometry and image paths again. For a complete rebuild from source, use the regular build command.

```powershell
python -I tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/compare-cloth.py
python -I tools/gate.py build -- $blender -b --factory-startup -Y --python-exit-code 1 --python blender/house/compare-cloth.py -- publish
```

## Trim and utility revisions

Run the regular surface scripts, then run `flakes.py` and `crystal.py` through the build gate before rebuilding all interiors. Both scripts live in blender/house. The finial uses a projection through the walnut stock and the oval door surround uses a continuous planar mapping. The mortar, brick fragments, worn nickel plate, boot straps and revised garments are part of normal builds. The previous cloth-only patch is unnecessary for full builds.

The branch grids are generated with the [Blender Foundation Sapling generator](https://github.com/blender/blender-addons/tree/main/add_curve_sapling). Authoring uses the archived add-on's utils.py and the presets small_maple.py, japanese_maple.py and white_birch.py under downloads/HOUSE/sapling. Run sapling-grid.py in background Blender through the build gate. The five tree*.npz files contain centerline coordinates and radii. No add-on code is needed in the game.

### Winter exterior

The playable geometry comes from winter.py, loaded by build.py. The house shares its existing clapboards and roof with the new porch, yard, road and trees. Tree 4 is the close maple. The route from the southeast verge is in drifts.py. It stores both pressure fields as relief geometry with the same UV coordinates used for the compressed-snow colour and roughness. Stage each change by passing `outside test` to build.py. The final call takes `outside` without the test flag.

Run these ordinary Python sources in order through the build gate to regenerate the new geometry data and texture tiers.

1. `drifts.py` creates the surface triangles and maps for the yard, porch and prints.
2. `road.py` generates the icy surface of the road, including ruts and traction sand.
3. `wind.py` and `wintertiers.py` create the spatial variation masks and filtered normal and roughness maps. `autumn.py` creates the dry leaf material.
4. Run `build.py -- outside test` in background Blender through the build gate. Use Blender's `--` separator between the source file and its arguments for every Blender job. Use `stagecheck.py -- outside` to run the production checks against the unpublished file.
5. `sightlines.py -- test` checks the path through the southern sash from 252 eye positions. It excludes the pane and frost, so a photograph is still needed to judge legibility.

The separate Cycles exposures use winterlight.py for the world and lamps, district.py for the distant houses and trees and panorama.py for the camera. The shared origin is (5.4, 6, 3) metres. Forward is +Y and east is +X. The crop spans -22.5 to 45 degrees in elevation. The matte is transparent wherever the live sky shows through. Only the house, trees and features above the drifts in the near yard cast shadows on the far ground. A second ground directly above it would fill the view with shadow.

Run panorama.py through tools/card.mjs, using the current bake lane in tools/lanes.json and a maximum of 15 minutes per turn. Use `test` to select staged geometry, or omit it for published files. The arguments `depth night` render distance in metres and then just the night light. The remaining layers are `arc`, `dawn` and `gold`. Use `targets` to check camera direction. Output defaults to 8192 by 1536 scene-linear float EXR in review/house/sky. There is no film transform in the layers.

Use tools/bake/venv/Scripts/python.exe via the build gate to run farpack.py with the same layer names. The additional argument `live` publishes only after the alpha round trip and size check. The `packed` argument reuses already encoded WebP files. Each colour channel is premultiplied by the coverage in scene-linear space, then divided by the layer scale and raised to 1/2.2. The files include LIGHT's calibration gains, with RGB 0.13, 0.12, 0.11 for night, 2 for arc, 3 for dawn and 1.5 for gold. The live weights and display curve are applied in the game. Keep every EXR when re-encoding, including depth.exr.

Run `node blender/house/verify-winter.mjs` against the unbaked index or add `--live` for the normal game. Use `--near` to validate the yard while work on the panorama continues. Run winterphoto.py on the card for full camera comparisons, with arguments `distance door up east down trail heel` to include the district in the Cycles views.

### Reproducing the December street

For the accepted plate layout, render every exposure in one session so all stems, branches and camera samples share the same silhouette. Run these commands at the project root in PowerShell. Set `$blender` to the Blender 5.2 executable. The last Python command checks the common mask and strips its redundant copies while retaining the original colour bitstreams. The `live` flag writes the four files and then replaces the JSON index. Omit that flag when staging. This packaging requires the renderer with support for `"alpha": "night"`.

```powershell
$lane = (Get-Content tools/lanes.json -Raw | ConvertFrom-Json).bake
$py = (Resolve-Path tools/bake/venv/Scripts/python.exe).Path
node tools/card.mjs --name $lane -- $blender -b --factory-startup -t 4 -Y --python-exit-code 1 --python blender/house/panorama.py -- depth night dawn gold arc w=8192 s=44
python -I tools/gate.py build -- $py -I blender/house/farpack.py night dawn gold arc qnight=82 q=88
python -I tools/gate.py build -- $py -I blender/house/farpack.py night dawn gold arc rgbcopy shared dest=share_ live
node blender/house/verify-winter.mjs
```

For the Cycles comparisons, decode the full-precision exposures including depth haze. The camera shader projects these at the same height, ground plane and radius as the player renderer. The radius is 17.2 m, near the porch of the house across the street. A radius of 45 m puts the door and half the siding on the ground plane from the upstairs landing. The export check exercises this case and checks the footprint vertices against the colour mask within 1.5 mm. The `raw` option reads the linear EXRs. Omit it to test the per-state WebP encodes. The footpath is also rendered from above the threshold at close range.

```powershell
python -I tools/gate.py build -- $py -I blender/house/skyplate.py raw night dawn
$lane = (Get-Content tools/lanes.json -Raw | ConvertFrom-Json).bake
node tools/card.mjs --name $lane -- $blender -b --factory-startup -t 4 -Y --python-exit-code 1 --python blender/house/winterphoto.py -- skyplate door up east down trail heel feet front tag=w10_ w=1600 h=1040 s=24
node tools/look.mjs --as HOUSE --batch blender/house/yardfinal.json
```

The five corresponding eye positions for the browser use vertical field of view. The first opens the front door and sets dawn and gold to full strength. The others use the opening night state. The gallery at [review/house/winter.html](../../review/house/winter.html) compares these with the Cycles views and linked ice-storm photographs. Only the gallery contacts the weather archive.
