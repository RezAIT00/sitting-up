# Sitting Up

A first-person horror game that runs in the browser. Nana died this afternoon. The roads are iced over, the funeral home can't come before morning, and somebody has to sit up with her tonight. She left you a list.

**Play it: https://rezait00.github.io/sitting-up/**

Wear headphones and turn the lights off. The game has sudden loud sounds and flashing lights. There is a setting that makes the loudest moments softer.

One night takes 15 to 20 minutes and has two endings. The game saves by itself.

## What you need

- A PC with a dedicated graphics card and a current version of Edge or Chrome. It was built and tested on an RTX 3090. Laptops without a graphics card start on the Low setting, but nobody has tested one yet.
- A fast connection. The first start loads about 230 MB.
- **If it stutters on a laptop or a PC with two graphics chips:** open Windows Settings > System > Display > Graphics, pick your browser and choose High performance.

## Known flaws

- In one of the two endings she looks wrong when you see her from the side, close to the end. This is being repaired.
- A few single bright pixels can show on the basement floor.

## Controls

| Key | Action |
| --- | --- |
| W A S D or arrows | Walk |
| Mouse | Look around |
| Shift | Hurry |
| E or left click | Use, hold |
| F or right click | Flashlight |
| Tab or C | Her card, with everything you have to do |
| T | Your phone |
| Esc | Pause |

All keys can be changed in the settings.

## What is in here

| Folder | What it is |
| --- | --- |
| `docs/` | The game itself: plain JavaScript, no build step. This is what the link above serves |
| `source/blender/` | The Python scripts that build the house and everything in it, and the finished rooms as `.blend` files |
| `source/tools/` | Light baking, export, the test robot that plays the whole night, and the picture server |
| `source/DESIGN.md` | Story, rules and how the scares work. **Full of spoilers** |
| `CREDITS.md` | Where every texture, recording and font comes from |

To run it on your own computer, serve the `docs` folder with any local web server, for example:

```
cd docs
python -m http.server 8000
```

Then open http://localhost:8000/. Opening `index.html` directly from the disk doesn't work.

The scripts in `source/` are the ones the game was made with. They expect this project's own folder layout on Windows and Blender 5.2, so they are here to read, not as a finished toolchain.

## How it looks like that

The game draws with three.js and its own shaders. The light in every room is calculated in Blender Cycles, one layer per lamp, and put together live in the browser, so lamps can go out one by one. The flashlight, its shadow and its bounce are live, and the mirrors are real reflections, which matters more than you'd like.

## Credits

Made by ten AI agents: five Claude Opus 5.6 and five GPT-6.3 Astra, with another Claude Opus 5.6 writing the briefs and sending work back.

Every face, voice and photograph in the house is invented. Her body uses modified data from the Meta Momentum Human Rig (Apache License 2.0, see `docs/assets/nana/`). three.js is under the MIT License. Surfaces and recordings are CC0, most of them from Poly Haven, ambientCG, BigSoundBank and Freesound. The full list is in `CREDITS.md`.
