// Start: puts everybody's part together, runs the loop. GAME owns this file.
import * as THREE from 'three';
import { boot } from './game/boot.js';
import { problem, show } from './ui/cannotrun.js';

const q = new URLSearchParams(location.search), has = (k) => q.has(k) && q.get(k) !== '0';
let done; window.__game = { ready: new Promise((r) => { done = r; }) };
const flags = { look: has('look') || has('bot'), bot: has('bot'), sim: false, mute: has('mute'), grey: has('grey'), walk: q.get('mode') === 'walk', lightsOut: q.get('mode') === 'lightsout', seed: q.has('seed') ? +q.get('seed') : has('look') || has('bot') ? 7 : (Math.random() * 1e9) | 0, quality: q.get('q'), gpu: q.get('gpu'), air: has('air'), fresh: has('new') };
if (flags.bot) { flags.look = false; flags.auto = true; } if (flags.look) flags.auto = true;
if (has('real')) flags.look = flags.bot = flags.auto = false; // the start as a player sees it, also inside look.mjs
const canvas = document.getElementById('view');
// a computer that cannot draw this gets a page that says so, never a black window. ?cannot=nogl|software|lost|failed shows one of them
const forced = q.get('cannot'), trouble = forced && forced !== 'lost' && forced !== 'failed' ? forced : flags.look || flags.bot ? null : problem(); if (trouble) await show(trouble);
canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); if (!flags.look && !flags.bot) { try { window.__game.ctx?.story?.save(); } catch { /* nothing to keep */ } show('lost'); } });
const load = (p) => import(new URL(p, new URL('./game/boot.js', import.meta.url)).href);
let ctx; try { const plan = await fetch(new URL('../plan.json', import.meta.url)).then((r) => r.json()); if (forced === 'failed') throw new Error('asked for'); ctx = await boot({ canvas, plan, flags, load, base: new URL('./', import.meta.url) }); if (ctx.engine.standin && !flags.look && !flags.bot && !flags.grey) throw new Error('no picture: ' + (ctx.missing.find((m) => m.startsWith('engine')) ?? '')); } catch (e) { console.error('[game] start', e); show('failed'); throw e; }
const G = window.__game; Object.assign(G, Object.fromEntries(Object.entries(Object.getOwnPropertyDescriptors(ctx.handles)).filter(([k]) => !('get' in Object.getOwnPropertyDescriptor(ctx.handles, k) && false)).map(([k, d]) => [k, d.value ?? undefined])));

const size = () => { try { ctx.engine.resize(innerWidth, innerHeight); } catch (e) { ctx.report('resize', e); } }; addEventListener('resize', size); size();
let last = performance.now(), acc = [], frameMs = 0;
function frame(now) {
  requestAnimationFrame(frame); let dt = Math.min(0.1, (now - last) / 1000); last = now; acc.push(dt); if (acc.length > 60) acc.shift();
  const t0 = performance.now(); ctx.tick(dt); frameMs += (performance.now() - t0 - frameMs) * 0.05; ctx.stats = { fps: Math.round(acc.length / acc.reduce((a, b) => a + b, 1e-6)), frameMs: +frameMs.toFixed(2) };
}
requestAnimationFrame(frame); if (forced === 'lost') setTimeout(() => ctx.engine.renderer.forceContextLoss(), 3000);

const chapter = q.get('chapter');
if (flags.walk) ctx.game.mode('walk', { light: q.get('light') ?? 'lamps' });
else if (chapter !== null) ctx.game.start(/^7/.test(chapter) ? chapter : +chapter, +(q.get('checkpoint') ?? 0));
else if (flags.look) ctx.game.start(1, 0);
else if (flags.auto) ctx.game.start(0);
else ctx.game.firstScreen();
await ctx.firstRoom; await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
done(true); void THREE;
