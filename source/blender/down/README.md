# Downstairs furniture

Run commands at the project root on the shared PC. The supplied texture files are sufficient for a geometry build.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File blender/down/run.ps1 hall kitchen living
python tools/bake.py check hall kitchen living
python tools/bake.py status
python -I blender/down/verify.py --new
node blender/down/prints.mjs --new
```

With no room arguments the build writes all three files. Each file is saved next to its destination under a temporary name, then replaced atomically. LIGHT watches the publish directory. Run verify after the new GLBs have landed. Use --new for the newest geometry and omit it to check the default game after LIGHT has refreshed all three bakes. It checks material names, clock axes, lamp, card and recliner hierarchy, key pivots, texture files and the individual file size cap. It reads the exported assets without writing to them. The Node check decodes the compressed photo meshes and confirms that the glTF image coordinates run from 0 at the top to 1 at the bottom.

## Sources and updates

- The shared primitive and material library and main room assemblies are in build.py. Additional helpers are in detail.py. Room-specific work lives in hall.py, kitchen.py, visitors.py, living.py and parlor.py. For a private iteration set DOWN_TRIAL=1 in the shell that starts Blender. Both the builder and the proof rig will use review/DOWN/work/try. Leave the variable unset when publishing.
- Run `python -I blender/down/surfaces.py` for new offline Principled texture bakes, including the crack overlay for the mirror ending. Inputs are the read-only CC0 library and original procedural artwork. Set SITTING_UP_CC0 to a library containing ph/ and other/ambientcg/ when regenerating from the raw scans. The geometry builder needs only scans.npz. Regenerate that archive with Blender and scans.py through the build gate. The CC0 models are listed in downloads/CREDITS.md. That script finishes with finish.py, which makes separate finishes for ceramic glazes, moulded plastic, chipped enamel, wood, wool and terracotta. If only the hard finishes changed, run `python -I blender/down/finish.py` by itself.
- Run `python -I blender/down/paper.py` for the telephone legends, calendar, TV weekly and crossword. Run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File blender/down/pack.ps1` to repack art, UP's five photos and the card from game/assets/paper. The printed card and photos use the exact contract material names. Recopy the two tape PNGs from UP to tex when labels change.
- After regenerating sources run `python -I blender/down/parcel.py` for the label sheet, curtain lace and doily. Then run `python -I blender/down/atlas.py` to pack the enamel, hardware and timber atlases. Packing is deterministic and uses edge padding to reduce colour bleed in distant mip levels.
- Run `python -I blender/down/notes.py` after finish.py for the fridge print, shaker shelf plate, stove spatters, film and hand wear. Run `python -I blender/down/settee.py` last for the sofa pressure marks, vinyl, yarn and wool plaid. The generated textures are already present. The new geometry is in round3.py, tailor.py and parlor.py. Rebuilding a room uses those textures without regenerating them.
- The cardigan and coat use a saved 40-frame Blender cloth simulation over chair collision geometry. Use the build gate with `-P blender/down/drape_sim.py` to replace the two saved .npy surfaces. tailor.py uses them for the lining, hems, lapels, sleeves, buttons and scarf.
- The chair on the east side of the kitchen table is dy_chair_1. dy_phone_cord is separate from dy_receiver so it can move at both ends. dy_recliner_seat and dy_recliner_blanket follow dy_recliner. The cushion can sink on its local vertical axis. Only the convex screen is la_tv_1. The cracked silver is a transparent overlay texture in tex/cracks.png for SCARES.
- The full latest checks use `python -I blender/down/verify.py --new --round3`, `node blender/down/prints.mjs --new` and `node tools/checkrooms.mjs --new`. Omit --new for the canonical baked rooms. The co_footstool box, TV screen, label materials, fridge labels, garment sleeves, seat plaid, yarn and sofa audio have explicit checks. The seat plaid moves with dy_recliner_seat.
- Clock hands at twelve are intentional. The preview animates them to a static time and adds temporary household lights. No preview lights are published.
- Generated art sources and the night contact sheet are in reference/DOWN. The asset register is in downloads/CREDITS.md.

## Cycles proofs

```powershell
python tools/gate.py preview -- blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/look.py -- start 8 1220
```

Set SITTING_UP_BLENDER or place Blender on PATH. The arguments are a comma-separated shot list, sample count and width. All current Cycles checks use a 70 degree horizontal field of view. The second browser review uses the new 58 degree vertical field of view at 960 by 540. The first browser review used 70 degrees vertically. Both browser batches show a wider picture than the Cycles review. The proofs in review/DOWN/cycles use local Cycles lighting with the published shell. They are separate from LIGHT's in-game illumination. Look at start, dial30, coat, wool, photos, kitchen, table, phoneclose, machine, card30, living, sofa, tv and sweets30. Run `python -I blender/down/compare.py` to write review/DOWN/compare.html and its shorter companion side-by-side.html. The latest completed browser requests can be compared with Cycles in review/DOWN/in-game.html. Run stats.py to record the current browser counters while the original request reports are still present. The photos are linked from the original sites without copying the images into game assets. See differences.md for the initial inspection.

## Photographic comparisons

Reference photographs were viewed only. No source photographs from these pages are used as game assets.

- [Touch-Tone wall telephone](https://www.prc68.com/I/WE2554.html) for the handset profile, fork, spring cord and written number slip.
- [Virginia entry hall](https://www.jamesedition.com/real_estate/madison-heights-va-usa/1765-winesap-16419410) for dial diameter, swan neck pediment and case proportions.
- [Spokane entry and stairs](https://sweethousedreams.blogspot.com/2020/04/1899-victorian-in-spokane-washington.html) for stair photo spacing, turned wood, old wallpaper and textiles.
- [1948 kitchens](https://retrorenovation.com/2017/10/24/two-1948-kitchens-mary-duanes-time-capsule-house/) for the sink, enamel cabinets, corners and pulls.
- [Glen Burnie living room](https://www.redfin.com/MD/Glen-Burnie/1217-Kimberly-Ln-21061/home/10423181) and [Monroe sitting room](https://www.zillow.com/homedetails/240-Ruff-Dr-Monroe-MI-48162/24241901_zpid/) for proportions of upholstered furniture, china, cables and worn seating.

## Ground floor revision of December 27

Room files are rebuilt with `powershell.exe -NoProfile -ExecutionPolicy Bypass -File blender/down/run.ps1 kitchen` or `living`. Run `python tools/bake.py check <room>` and then `python tools/bake.py in <room>` after each publish. LIGHT freezes a copy for the final. The live rooms and the preview can therefore show different furniture.

Use the shared camera through `node tools/look.mjs --as DOWN --batch blender/down/new3.json --json` for the authoring pass. The k3, l3 and h3 batches use the default rooms and sit.json records the sofa action. Save the JSON output to the matching .result.json in review/DOWN/work, then `python -I blender/down/report.py k3 l3 h3` and `python -I blender/down/board3.py` produce the comparison sheets. `python -I blender/down/wait_for_light.py hall kitchen living` submits and records each batch when that room is final. The script reads the canonical index and never switches the active game assets. The source photographs load from Sweet House Dreams, Blooming Artistry and Ideal Home Upholstery. No reference photograph is part of the game.

The shorter capture command is `python -I blender/down/capture.py new3`. When a long browser queue times out, the same requests are resumed by id. The raw reports, private trials and preview logs stay in review/DOWN/work. The published files can be audited for missing or off-project images by running resources.py in Blender. clean_publish.py is a one-time migration for the previous scan library. The regular rebuild has no dependencies on linked libraries.

## The chair at the kitchen table

SCARES moves dy_chair_1, takes the cardigan off, sets the transform of fx_sinking in chair-local space and holds the first shape for 1.0 second. The mesh from game/src/down/chair.js then sinks for 0.90 seconds and remains in its last shape. The game never runs a cloth solver. Its single two-sided draw interpolates the two adjacent position and normal targets. The hem map and its normal use the room texture cache.

seat.npy contains only the 87 by 97 cloth points at the end of the occupied solve. NANA supplied a seated collision sample. That surface stays out of the game files. Append refit to the first command for a fresh initial drape and a gathered fold over the seated collision surface in tmp/nana/chair_collision.npz. The 44-frame empty solve can also start from the supplied cloth alone. Use the following commands at project root with Blender on PATH. The scratch outputs go in review/DOWN/work.

```powershell
python tools/gate.py build -- blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/chair_sim.py -- chair 87
python -I -B blender/down/chair_finish.py chair 32
python -I -B blender/down/chair_linen.py
python -I -B blender/down/chair_glb.py chairF
node blender/down/chair_check.mjs
python tools/gate.py build -- blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/chair_proof.py -- chairF 0 0 1 110 check 10 packed
python tools/gate.py preview -- blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/chair_proof.py -- chairF 0,7,14,27 37 7 516 2.35
python tools/gate.py preview -- blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/chair_proof.py -- chairF 0,6,15,27 162 7 520 4.1
```

Inspect both directions. The packed check uses Three's decoded index order and positions. It tests all 28 shapes and nine subdivisions of each interval against the wood from the published kitchen chair and the floor, 271 samples in all. Keep the simulation cache until the tests pass. To publish the inspected result repeat the linen and GLB commands with --publish, run `node blender/down/chair_check.mjs --game` to exercise the loader and sampling, and repeat the packed check. Use `python -I -B blender/down/capture.py fall` for the in-game strip. The development strips under review/DOWN/cycles use the label test9F.

## Daylight in the front room

The chimney breast, millwork, firebrick, grate and remains of the last fire are in grate.py. The ash and char use separate normal and roughness maps. The net is coloured through its open texels to keep a dark fringe out of the mipmaps. Regenerate the surface maps with `python -I -B blender/down/grate_maps.py` and `python -I -B blender/down/parcel.py --net`, then rebuild living. Use the preview command above with `-- grate,grate30,fireplace,plaster,net 9 1090` to see that room in a temporary daylight rig. [Firebox before restoration](https://chimneymonkey.com/firebox-rebuild-des-plaines/) was a visual reference only.

To check the moving triangles between samples, run `node blender/down/chair_check.mjs --game` followed by `python -I -B blender/down/clearance.py 2`. This second test compares the packed game sheet to the packed game chair. It removes the same cardigan parts as SCARES. A separating plane between a rigid face and all six endpoints of a moving triangle covers the whole interval, including every interpolated pose. The script rejects an interval if subdivision cannot prove the requested gap in millimetres. With --new on the Node command it reads the preview chair.

The read-only `node blender/down/distance.mjs --new` estimates triangle savings and generation cost for lower detail in secondary passes. It does not change game geometry or drawing.

## Close views after the independent walk-through

The last living and kitchen revisions retain the existing pivots and the kitchen chair used for the fall. The lamp, pin, figures and tucked vinyl are in turning.py. The rolled cushion edge and folded foil are in touch.py. `python -I -B blender/down/aluminium.py` regenerates only the latter surface's maps. The current cover uses the original upholstery and the same overlay on each arm and cushion.

Set DOWN_TRIAL=1 for a private rebuild in review/DOWN/work/try. Before replacing the final room, run delta.py in Blender with room names after -- to compare part names, matrices, face counts and mapping changes with the published files. It fails if the pulled chair or its cardigan changes. wires.py in the same build lane checks the phone cord against both sockets and the answering machine. Clear DOWN_TRIAL for a normal build.

The newer Cycles shots are aluminium, magnets, wire, pad, ginger, angels, pinion, fitted and sofa. Use `python -I -B blender/down/verify.py --new --round3 --second` to check the second pass in the preview, including the new bag, firebox surfaces, net and folded foil. After LIGHT puts all three rooms live, omit --new. walk.html uses the first final bake with the newer renderer, detail.html compares close-ups with the second modelling pass and sheet.html covers the chair. Rebuild them with board3.py after the corresponding shots are available.

## Fabric and play checks

The chair sheet now uses NANA's percale and percale-n maps as inputs. chair_linen.py filters the thread relief into a single UV domain with a 20 mm turned hem, joining seam, fold lines and smaller pressure creases. The colour and normal maps can be rebuilt independently of chair.glb. Run this once without --publish before rendering the proof from the work folder.

The newer proof label is repeatF. Use chair_proof.py in the same preview lane with `-- repeatF 0,7,14,27 37 7 560 2.35`, `-- repeatF 0,9,17,27 162 7 640 4.2`, and `-- repeatF 27 0 16 840 1.5 detail`. The last places the camera 30 cm from the seated cloth. Use `python -I -B blender/down/capture.py fall2` for the new browser strip and `python -I -B blender/down/capture.py sit` for the sofa clip. actions.py checks the turn, timing, final chair position and shape, both sofa state changes and both audio cues from these camera results. board3.py updates the comparison pages.

