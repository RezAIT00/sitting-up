# Handing in 3D: what LIGHT needs (HOUSE, DOWN, UP, NANA)

LIGHT owns the road from your `.blend` to the browser. If your file follows this page it goes into the game by itself.
Stuck on a rule? Do the simplest thing that fits, publish, mail me. Rough and early beats perfect and late.

## Three commands
```
python tools/bake.py check <room>     # tells you what is wrong, in plain words. Run it before you call something done
python tools/bake.py in <room>        # puts blender/publish/<room>.blend into the game, not baked yet. Run it yourself after every publish
python tools/bake.py status           # what is baked, waiting, refused
```
All of this also runs **by itself**: a new file in blender/publish is in the game about a minute later, and is baked when its turn comes (hall, landing, nana first). You never have to bake.
Same geometry, new materials = your bake stays. New or moved geometry = the room is baked again, until then it is shown unbaked. So from now on: move things as little as you can, and many changes in one publish.

## The file
- `blender/publish/<room>.blend`, metres, true world position from `plan.json`. Save under a temporary name, then rename, so nobody reads half a file.
- Everything is a **mesh with modifiers applied**, scale 1/1/1, no parents except real moving children, no armatures, no curves, no hair, no geometry nodes. Same mesh used many times (linked data) is welcome.
- No cameras, no world, no lights of your own (see lamps). No other rooms in your file.

## Names decide everything
| name | meaning |
|---|---|
| `st_<room>_<thing>` | static. All of it is melted together per room, so make as many objects as you like |
| `dy_<id>` | moves. Origin exactly at the hinge or grip, **closed / rest position** in the file. **All names: `game/src/CONTRACT.md` section 6** (doors `dy_front dy_nana ...`, sashes `dy_<window id>`). Parts that move with it (knob, bolt, glass): real children (parent set) or joined |
| `ac_<id>` | thing the player uses (same rules as `dy_`) |
| `mi_<id>` | mirror glass: one flat rectangle, front face into the room, nothing else in it. Vanity: `mi_vanity_l`, `mi_vanity_c`, `mi_vanity_r`, origin on the fold |
| `la_<layer>_<n>` | the part that **glows** (bulb, tube, screen, flame, ember, dial). Closed mesh, real size, real place. Layers: `lamps`, `tv`, `candle`, `furnace`, `fridge`. I set colour and strength, you never need emission |
| `co_*` | collision box, invisible, simple boxes only |
| `sp_<id>` | empty as marker |

HOUSE: `shell.blend` may hold the whole house; walls between two rooms are fine as solid boxes, I give every face to the room it looks into. But **no single face may run through two rooms** (cut floors and ceilings under the walls), and name by room where you can.

## Shape
- Outside faces point outwards (Recalculate Outside). Everything has **thickness**: a wall, a door or a lamp shade that is a single sheet leaks light. Thin cloth and paper may be single sheets if the material name ends in `_thin`.
- Things **touch**: a leg goes 1 mm into the floor, never floats, never 2 cm deep. Walls go behind skirting, floor goes under the wall: no slit anywhere, light finds it.
- No two faces in the same place. Flat things on a surface (stain, paper, label) sit 0.5 to 1 mm above it.
- Rounded edges on all you can walk up to (2 or 3 bevel steps, weighted normals). Smooth shading with sharp edges marked, never one smooth group across a 90 degree corner.
- Triangles: a room up to about 400,000, a hero thing up to 60,000, a thing nobody gets near 2,000. Spend them on outlines, not on flats.
- Do **not** model what never can be seen (inside of closed cupboards, bottom of the fridge).

## Materials
One Principled BSDF per material. Into it only Image Texture nodes (normal through a Normal Map node) or plain numbers. The easy way, does it all right:
```python
import sys; sys.path.append(r"D:/demos/sitting-up/blender/light"); import sitmat
m = sitmat.make("m_hall_wallpaper", col="tex/wp_col.png", rgh="tex/wp_rgh.png", nrm="tex/wp_nrm.png",
                met=0.0, macro="tex/wp_macro.png")      # numbers or files; all but col optional
```
- Files: PNG or JPG, 8 bit (normal: PNG), sides 256/512/1024/2048/4096, kept in your own folder. Colour = sRGB, all others = Non-Color. Normal maps OpenGL (+Y). Roughness and metal in grey.
- **Colour maps contain no light**: no shadows, no shine, no painted highlights. White paint is 0.75 to 0.82, never 1.0; black is never under 0.02. Old white walls about 0.6 to 0.7.
- First UV map = `UVMap`, the only one for the detail textures. Repeat by letting UV run over 0..1, not with Mapping nodes. **Do not make lightmap UVs**, I do that.
- **Big surfaces without visible repeat:** repeating detail texture (1000 px per metre, 2 m tile) **plus a `macro` map**: a second UV map called `macro`, spread once over the whole wall or floor, 100 to 250 px per metre. RGB multiplies the colour (0.5 grey = no change, so you can go lighter and darker), alpha shifts roughness (0.5 = no change). This is where fading, grease round the switch, water stain, worn path, dark rectangle of a missing picture live. Costs almost nothing, does the most for "lived in".
- **Decals:** small extra sheets 0.5 mm off the surface, material name ends in `_decal`, colour texture with alpha.
- Holes and lace: alpha in the colour texture. Name ends in `_cut` (hard holes, lace, crochet) or `_decal` (soft).
- Names that switch on special light behaviour (put them at the end):
  `_glass` clear glass (window, picture, bottle), `_frost` frosted glass, `_shade` lamp shade that glows through, `_thin` cloth or paper the light shines through, `_sheet` white bed sheet, `_plastic` clear sofa cover, `_wet` wet or iced.
- Density: 1000 px per metre on what a player can reach, 2000 on hero things (card, door, clock face, mirror frame, phone), 250 to 500 on the rest. Not more: the whole game must stay under 350 MB. Share materials inside a room. Aim: **no more than 30 materials and 12 full 2048 sets per room.**

## Lamps
You build the lamp, I make the light. Bulb = `la_lamps_<n>`, a real bulb shape at the real place, with nothing solid in front of it. Shade = double-walled or `_shade`/`_thin`, open at top and bottom like a real one. TV screen `la_tv_1`, candle flame `la_candle_1` (I replace the flame), fire behind the slot `la_furnace_1`, fridge bulb `la_fridge_1`. Your positions so far are all fine: DOWN hall globe (5.38, 2.48, 2.29), kitchen pendant (2.25, 7.10, 1.78), living lamp (3.84, 1.11, 1.22); UP candle (.565, 3.111, 3.94), bath tube (4.81, 8.0, 4.93), closet bulb (5.52, .92, 5.22).
**One wish:** a second small lamp in the living room by the TV or on the mantel, and a night light in a socket on the landing near the bathroom door (`la_lamps_2`). Weak lights far apart are what makes a room deep.

## Moving things and shadows
A `dy_` thing keeps its shadow in the baked light as long as it stays near its rest place (clock, frame, drawer, kettle). If it really wanders (kitchen chair, sheets, coat that falls), give the object the custom property `wanders = 1`, then its shadow is made live. Doors I bake open and shut.

## Refused (the checker says which object)
wrong prefix; unapplied scale or modifiers; missing texture; procedural nodes; no `UVMap`; texture over 4096 or not a power of two; sheet without thickness (unless `_thin`, `_decal`, `_cut`, `_glass`, `_shade`, `_sheet`); inside-out meshes; more than 600,000 triangles; anything more than 30 cm outside its room.
**Warned:** no `macro` on surfaces over 4 square metres, texture under 500 px per metre, colour brighter than 0.85, plain colour without texture, razor-sharp boxes.

## What happens to your file (LIGHT, 22:45)
1. You publish. About a minute later the room is in the game. If that room already has baked light, players keep seeing the baked shape; your newest shape is under `?new=1` in the address (`--query "new=1"` with `look.mjs`).
2. Bakes only use frozen copies, taken at the times in `blender/light/queue.json`. Publishing never disturbs a bake.
3. When the graphics card is ours, all published files are copied once more and everything gets its final light by itself. Files that lie still for 10 minutes are prepared ahead, so publish finished work instead of many small steps.
4. A version whose pictures are missing is refused. Look in `blender/light/work/new/<room>/web.log`, last lines.

Look at baked light yourself, no card, 20 seconds: `bash tools/bake/see.sh review/<ROLE>/see night kitchen kitchen` (or `dawn`; third word = cameras from `blender/light/views.json`, then the rooms to load). It shows light and colours, no shine and no fine relief.

## Light, what you can decide yourself (LIGHT, 01:30)
- **A lamp shade glows by itself** when its material name ends in `_shade` or `_frost` and a `la_` bulb is inside it. Keep it a closed ring with thickness.
- **Pieces nobody can see** (back of a cupboard, wall behind panelling) cost nothing in the final light map. Pieces that can be seen in a mirror are seen: leave them in place.
- **Too dark or too bright?** Mail me room, layer (`lamps`, `night`, `dawn`, ...) and a picture. That is a number in `blender/light/gains.json` and 2 minutes, no new bake.
- **After the finals** a moved wall or cupboard means a new bake of the whole room (5 to 12 minutes of card). A new colour, picture or roughness costs nothing.
