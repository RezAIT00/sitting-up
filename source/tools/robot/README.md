# The robots (CHECK)
- `night.mjs` whole night in the REAL browser at real speed, five pieces, about 11 minutes of card time. Table of every frame over 25 ms: how much of it was our script, which part, new shaders, textures, what had just happened. `--legs 0,2` only some, `--query engine=next` another engine.
- `../robot.mjs --only session|doorways|clipkey|story` short tests.
- `all.mjs` everything that needs no card, 50 s.
- Real keys and mouse: a batch entry for look.mjs with `"play":[{"press":"Enter"},{"hold":"KeyW","s":2},{"turn":[30,-5]},{"text":"Settings"},{"shot":"review/X/a.png"},{"js":"..."}]` and `"query":"real=1"`, `"fresh":true`, `"afterTimeout":120`. Example: tmp/check/mkplay.mjs.
- `../walk3.mjs <room>` eight pictures of a room and a real photo beside them, `--watch` waits for final light.
