# Light data format, LIGHT <-> ENGINE (final, Dec 26 22:05; this is what the files really look like)
Everything lies in `game/assets/rooms/`. Only `tools/bake.py` writes there. All files are already in three.js axes (x, z, -y) except the probes (plan axes, see below).

## index.json, one line per room
`{ v, state: "unbaked|draft|good|final", file: "<room>.glb", files: { "<layer>": { bch: "...", dirbch: "..." } }, layers: [ids in order], layersInfo: { "<layer>": { mains, src: "room.layer", door } }, lm: { size, dirScale }, probes: { file, min, step, dims, layers }, box: { min, max }, lights: [...], bytes, triangles }`. Load with `?v=<v>`.
Layers: `night lamps tv candle furnace fridge arc dawn gold via_<door> via_stairs via_living_tv via_nana_candle via_basement_furnace`. At most 10 per room, all the same size and mip count.

## <room>.glb (meshopt)
- `st_<room>` all static things, one primitive per material. `dy_* ac_* mi_* la_* co_* sp_*` = own nodes, origin at the hinge. `extras.lm` = 1 if the node has its light in the room's atlas.
- `TEXCOORD_0` detail, `TEXCOORD_1` lightmap, `TEXCOORD_2` macro. Pictures: `tex/<hash>.ktx2` (shared by all rooms; `tex/q_*` = quick JPG/PNG stand-ins until the KTX2 is ready).
- `extras.kind` of a material: glass frost shade thin sheet plastic wet decal cut. `extras.macro` = big-scale map on TEXCOORD_2: `col * macro.rgb / 0.2140`, roughness + (a - 0.5).
- **Doors are twins**: `dy_nana` exists in landing.glb (landing side) AND in nana.glb (room side), same hinge, each half lit by its own room. Turn both.

## Light
`E_l` = irradiance / pi, linear = the radiance of a white matt surface. **Outgoing diffuse = albedo * sum_l( I_l * E_l(uv1) * k_l )**, `I_l` = live strength (1 = as in the Cycles picture).
`W_l(uv1)` = world-space vector in three axes, stored `W/8 + 0.5` (BC7, half size). `k_l = clamp(1 + dot(W_l, N - Ng), 0, 3)`, N = with normal map, Ng = smooth vertex normal. `normalize(W)` = main light direction for a soft baked highlight.
Light through a door is its own layer `via_<door>`, baked with that door at 90 degrees: strength = strength of `src` x how far it is open.

## .bch (BC6H or BC7, with mips)
`uint32 'BCH1'`, `uint32 format (6 = BC6H ufloat, 7 = BC7 unorm, 16 = RGBA16F)`, `uint32 width, height, mips`, `float32 scale`, 8 bytes free, then one zlib stream with all mips one after the other. Multiply with `scale`. Loader: `blender/light/web/bch.js`.

## Probes (all that moves)
float16 `[layer][z][y][x][+x -x +y -y +z -z][rgb]` in PLAN axes (z up), ambient cube, same units as E. Probes inside walls are filled from good neighbours.

## The test that stays
`node tools/look.mjs --as LIGHT --page game/src/engine/proof.html --size 2880x1698 [--query room=<id>]`: baked room in the browser next to Cycles, per layer, with numbers. Needs `game/assets/light/<id>.json` and `<id>_<layer>.exr` (made by `tools/bake/truth.py`).

## Since 22:45 (26 Dec)
- **One size only**: light and direction maps have no smaller sizes (mips): these would mix pieces that lie side by side.
- **Packed small**: files keep the name `.bch` but start with `BLT1` (tools/bake/blt.py). `bch.js` notices it and lets `blt.js` make the same BC6H / BC7 blocks in workers. About 2.5 times smaller, typical error under 1 %.
- **Cells**: every piece of the light map (chart) owns whole 4x4 blocks. Order of the finishing step (tools/bake/post.py): cut lucky samples, fill rims from the same piece, noise filter, give back light the filter swallowed, hold one-texel pieces against what lies around them in the room, colour and strength from `gains.json`, shadow lift, pack.
- **index_new.json**: newest shapes of rooms whose older shape is already baked (`?new=1`).
- **state** in index.json: `unbaked`, `quick` (processor only, coarse), `draft`, `final`.
- Final: hall, landing, nana at 4096, the rest at 2048; all three directions in one picture (red, green, blue).


## Since midnight (27 Dec)
- **Sun, lightning, snow light and dawn are baked in two parts**: `<layer>_s` = the light that comes straight from the source (sharp, no bounces), `<layer>_i` = what the room makes of it (small picture, 16 times the samples). The game gets the sum. `bounce` in gains.json turns only the second part up or down, without a new bake.
- **Lamp shades are lights**: materials ending in `_shade` / `_frost` near a lamp glow as a source of their own (tools/bake/shades.py), so shades no longer make noise.
- **What a bake remembers**: `geo.hash` = shape + layout of the light map, `layers.json` = one hash per layer. Same shape: only the layers whose lights changed are baked again. **Light files and model belong together**: never copy a raw.glb with another `geo.hash` under an existing bake, the light then sits on the wrong faces.
- **Any change in lights.json gives every room a new prep** (a few minutes of processor in all), so collect changes.
- **Hidden faces**: a quick or draft bake writes `hidden/<room>.npz` (pieces no light ever reaches: behind mouldings, under cupboards). The final gives them next to no room on the map, all the rest gets 35 to 50 % finer. Mouldings that run once around a room are cut into straight pieces.
- **Brightness without a new bake**, `gains.json`: factor per source; `lift` = dark parts of the room up, contact shadows stay; `bounce` = see above; `floor` = this share of the room's usual light (middle value of everything any light reaches) goes everywhere, so nothing is pure black. Then `python tools/bake.py develop <room>` (1 to 2 minutes, no card).
- **Dress rehearsal** of a bake outside the game: `SIT_BASE=<folder>` (holds `<room>/bake.blend, tasks.json, uv_in.npz, uv_out.npz`) and `SIT_SPPX=0.02` (share of the samples) for `cyc.py` and `post.py`.
- **Look at a bake in the game before it goes live**: `SIT_TRY=1 python tools/gate.py build -- tools/bake/venv/Scripts/python.exe tools/bake/web.py <room> final fast` puts it beside the game as `zt_<room>*`; `python review/LIGHT/shots.py <room> --try` + `node tools/look.mjs --as LIGHT --batch review/LIGHT/batch_fin.json` photographs it. Delete the `zt_` files afterwards.
- **bake.blend holds absolute picture paths** (it is moved from `work/fin` to `work`). cyc.py refuses to bake when pictures are missing.
- 4096: hall, landing, nana, living. 2048: the rest.
