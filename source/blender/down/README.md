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

- The shared primitive and material library and main room assemblies are in build.py. Additional helpers are in detail.py. Room-specific work lives in hall.py, kitchen.py, visitors.py, living.py and parlor.py. For a private iteration set DOWN_TRIAL=1 in the shell that starts Blender. Both the builder and the proof rig will use blender/down/try. Leave the variable unset when publishing.
- Run `python -I blender/down/surfaces.py` for new offline Principled texture bakes, including the crack overlay for the mirror ending. Inputs are the read-only CC0 library and original procedural artwork. The library paths are fixed to this PC. That script finishes with finish.py, which makes separate finishes for ceramic glazes, moulded plastic, chipped enamel, wood, wool and terracotta. If only the hard finishes changed, run `python -I blender/down/finish.py` by itself.
- Run `python -I blender/down/paper.py` for the telephone legends, calendar, TV weekly and crossword. Run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File blender/down/pack.ps1` to repack art, UP's five photos and the card from game/assets/paper. The printed card and photos use the exact contract material names. Recopy the two tape PNGs from UP to tex when labels change.
- After regenerating sources run `python -I blender/down/parcel.py` for the label sheet, curtain lace and doily. Then run `python -I blender/down/atlas.py` to pack the enamel, hardware and timber atlases. Packing is deterministic and uses edge padding to reduce colour bleed in distant mip levels.
- The cardigan and coat use a saved 40-frame Blender cloth simulation over chair collision geometry. Use the build gate with `-P blender/down/drape_sim.py` to replace the two saved .npy surfaces. tailor.py uses them for the lining, hems, lapels, sleeves, buttons and scarf.
- The chair on the east side of the kitchen table is dy_chair_1. dy_phone_cord is separate from dy_receiver so it can move at both ends. dy_recliner_seat and dy_recliner_blanket follow dy_recliner. The cushion can sink on its local vertical axis. Only the convex screen is la_tv_1. The cracked silver is a transparent overlay texture in tex/cracks.png for SCARES.
- Clock hands at twelve are intentional. The preview animates them to a static time and adds temporary household lights. No preview lights are published.
- Generated art sources and the night contact sheet are in reference/DOWN. The asset register is in downloads/CREDITS.md.

## Cycles proofs

```powershell
python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup -Y --python-exit-code 1 -P blender/down/look.py -- start 8 1220
```

The arguments are a comma-separated shot list, sample count and width. All current Cycles checks use a 70 degree horizontal field of view. The second browser review uses the new 58 degree vertical field of view at 960 by 540. The first browser review used 70 degrees vertically. Both browser batches show a wider picture than the Cycles review. The proofs in look use local Cycles lighting with the published shell. They are separate from LIGHT's in-game illumination. Look at start, dial30, coat, wool, photos, kitchen, table, phoneclose, machine, card30, living, sofa, tv and sweets30. Run `python -I blender/down/compare.py` to write review/DOWN/compare.html and its shorter companion side-by-side.html. The latest completed browser requests can be compared with Cycles in review/DOWN/in-game.html. Run stats.py to record the current browser counters while the original request reports are still present. The photos are linked from the original sites without copying the images into game assets. See differences.md for the initial inspection.

## Photographic comparisons

Reference photographs were viewed only. No source photographs from these pages are used as game assets.

- [Touch-Tone wall telephone](https://www.prc68.com/I/WE2554.html) for the handset profile, fork, spring cord and written number slip.
- [Virginia entry hall](https://www.jamesedition.com/real_estate/madison-heights-va-usa/1765-winesap-16419410) for dial diameter, swan neck pediment and case proportions.
- [Spokane entry and stairs](https://sweethousedreams.blogspot.com/2020/04/1899-victorian-in-spokane-washington.html) for stair photo spacing, turned wood, old wallpaper and textiles.
- [1948 kitchens](https://retrorenovation.com/2017/10/24/two-1948-kitchens-mary-duanes-time-capsule-house/) for the sink, enamel cabinets, corners and pulls.
- [Glen Burnie living room](https://www.redfin.com/MD/Glen-Burnie/1217-Kimberly-Ln-21061/home/10423181) and [Monroe sitting room](https://www.zillow.com/homedetails/240-Ruff-Dr-Monroe-MI-48162/24241901_zpid/) for proportions of upholstered furniture, china, cables and worn seating.

