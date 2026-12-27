# Pictures and clips of the game: `node tools/look.mjs`
One hidden Edge on the RTX 3090 takes everybody's waiting requests in one turn. Your command waits until your picture is there (first picture after the turn starts: a few seconds; stop reading at `OK` or `FAILED`). Never start a browser yourself. Don't wrap this in `turn.mjs`, it does that itself (lane from `lanes.json`).

```
node tools/look.mjs --as DOWN --room kitchen                       from the kitchen door, 1920x1080
node tools/look.mjs --as DOWN --room kitchen --from middle --to phone
node tools/look.mjs --as DOWN --near fridge                        30 cm from it (--dist 0.6 = 60 cm)
node tools/look.mjs --as UP   --near door:nana   (also mirror:hall  clock:mantel  window:nana_s, or a point x,y,z)
node tools/look.mjs --as LIGHT --at 5.4,1.0,1.62 --yaw 90 --pitch -5 --layers lamps=1,night=0.5    # the lens is 58 degrees by itself (MANAGER)
node tools/look.mjs --as SCARES --chapter 2 --checkpoint 1 --spot vanity --trigger vanity --lead 1.2     still 1.2 s after the trigger
node tools/look.mjs --as SCARES --clip 8 --chapter 2 --spot vanity --trigger vanity --lead 2        8 s video WITH SOUND
node tools/look.mjs --as HOUSE --clip 6 --move "5.4,0.6,1.62,90,-4; 5.4,5.5,1.62,90,-4"       camera move x,y,z,yaw,pitch;…
node tools/look.mjs --as NANA --page game/src/nana/body-stage.html --query "state=walk" --clip 5   any page of your own
node tools/look.mjs --as DOWN --batch mine.json                    many at once: [{"near":"fridge"},{"room":"hall","from":"nw"}]
```
**Ask for many in one `--batch`**: they share one page load and one turn. A loaded page is used again for every request that was made before it loaded, so pictures WITHOUT `--trigger`, `--js`, `--layers` are nearly free (1 s instead of 9). Everybody gets a turn, short things first. Everything is in **plan** metres and degrees (yaw 0 = +X, counter-clockwise). `--from` door | door:<id> | middle | start | sw se nw ne.

| more options | |
|---|---|
| `--out review/DOWN/x.png` | where to; without it `review/<ROLE>/<time>_<what>.png` |
| `--size 2560x1440` | clips default to 1280x720 |
| `--wait 2` | extra seconds before the picture |
| `--js "…"` / `--after "…"` | run code in the page before / after the picture, the result is printed. `--act "…"` runs during a clip |
| `--query "q=high&grey=1"` | adds to the address; the game always gets `look=1` |
| `--ui` | show the interface too (stills) · `--freeze` · `--fresh` (new page load) · `--keep-save` · `--json` |
| `--bot` | the real game with `bot=1` instead of `look=1`: menu, saves and story run as for a player, without mouse lock |
| `--afterTimeout 90` | longest time for `--after` in seconds (default 60). Jobs over 24 s only run when nobody else waits, or after 5 minutes |
| `--nowait`, then `--resume <id>` | ask now, fetch later. Also when your shell gave up waiting: the request is not lost |

**The answer** says which graphics card drew it, how bright the picture is, `__game.info()`, missing files, console errors, load time. Clips also give a sheet of frames (`.frames.png`, `--strip 24` for more) and the loudness every half second, so you can judge them without playing. Exit code 0 = fine, 1 = failed. After a failure there is **no** old picture left at that path. A blank picture counts as failed. Read the WARNING lines.

**Your own test page** must set `window.__ready` (true or a promise) or `__game.ready`; for cameras `window.__camera({pos,yaw,pitch,fov})`; optional `window.__info()`. Sound is recorded from whatever is connected to `AudioContext.destination`. Sound only: a page with any canvas, then `--clip`.

**Watch it yourself:** `node tools/serve.mjs` serves the project at http://127.0.0.1:8147/game/ (no graphics card, needs no turn).

Careful: without flags Edge and Chrome on this PC take the small AMD chip, not the RTX 3090. Frame times measured any other way than through `look.mjs` are worth nothing.

## Several scripts on one page
Requests of one role with `--js` or `--trigger` and a `--chapter` follow each other on one loaded page (goto resets the night, everything a script put over the page is removed first). If the same picture comes out twice, the second is taken again on a new page. `--fresh` always loads new: use it when a picture must prove that something works from the start.

## Without the graphics card, no turn needed
- `node tools/ui.mjs out-folder "s=menu&save=1" "s=pause"`: pictures of the interface alone (menu, settings, keys, credits, phone, endings), 5 s.
- More robots, real keys and mouse, the browser night: `tools/robot/README.md`
- `node tools/robot.mjs --only story`: the whole night to both endings in the real rooms, plus 160 walks into every corner, 20 s.
- `node tools/robot/saves.mjs [--end sit|show] [--seed 1]`: continues from every save of a night, menu + continue, menu + new night, about 1 minute. Run it after every change to the story.
- **`node tools/robot/all.mjs`: all of these in one go, 50 s, no card. Before every build and after every big publish.**
- `node tools/robot/monkey.mjs --seeds 1,2,3`: a player who does not obey, the night must still reach its ending (5 s for 3 nights, no card).
- `node tools/robot/head.mjs`: does the player's head go through anything? Nearest real triangle to the eyes on 400 walks, 15 s, no card. Run it after every publish of a room.
- `node tools/robot/sight.mjs`: is everything he has to use in plain sight, through the real triangles? 8 s, no card.
