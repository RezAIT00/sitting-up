// Builds ctx, loads the nine modules (or their stand-ins), owns one tick of the game. Used by main.js and by the node simulator.
import * as THREE from 'three';
import { makeEvents, makeRandom, makeClock, makeSettings, P, toPlan } from './core.js';
import { buildWorld } from './world.js';
import { makePlayer } from './player.js';
import { makeInput } from './input.js';
import { makeLights } from './lights.js';
import { makeFilm } from './film.js';
import { makeObjects } from './objects.js';
import { makeStory } from './story.js';
import { buildGrey } from './greybox.js';
import { makeHandles } from './handles.js';
import { makeRooms } from './rooms.js';
import { makeProps } from './props.js';
import * as SI from './standins.js';

const FILES = { engine: '../engine/index.js', audio: '../audio/index.js', ui: '../ui/index.js', body: '../nana/body.js', cloth: '../nana/body_cloth.js', hands: '../nana/body_player.js', nana: '../nana/brain.js', scares: '../scares/index.js' };

export async function boot({ canvas = null, plan, flags = {}, load, skip = [] }) {
  const errors = [], missing = [], seenErr = new Map();
  const report = (where, e) => { const m = `${where}: ${e?.message ?? e}`, n = (seenErr.get(m) ?? 0) + 1; seenErr.set(m, n); if (n === 1) { errors.push(m); console.error('[game]', where, e); } };
  const events = makeEvents(report), clock = makeClock(report), rand = makeRandom(flags.seed ?? 1), settings = makeSettings(events, !flags.look && (!flags.sim || flags.saves));
  if (flags.quality) settings.get('quality') !== flags.quality && settings.set('quality', flags.quality);
  const ctx = { plan, P, toPlan, canvas, flags, events, clock, time: clock.time, wait: clock.wait, after: clock.after, keep: clock.keep, rand, pick: (a) => a[Math.floor(rand() * a.length)], settings, errors, missing, report, stats: { fps: 0, frameMs: 0 },
    // waits for somebody else's promise, but never longer than that; a restart silently ends it
    guard(p, seconds, label) { const g = clock.generation; return new Promise((res) => { let open = true; const fin = (v) => { if (open && g === clock.generation) { open = false; res(v); } }; Promise.resolve(p).then(fin, (e) => { report(label ?? 'guard', e); fin(undefined); }); clock.after(seconds, () => { if (open) { if (label && !/subtitle|title|ending/.test(label)) (ctx.late ??= []).push(label); fin(undefined); } }); }); } };

  async function module(name) { let real = null, why = 'not delivered yet'; if (!skip.includes(name)) try { const m = await load(FILES[name]); real = (await m.init?.(ctx)) ?? null; } catch (e) { why = e?.message ?? String(e); if (!flags.sim || !/document|window|fetch|location|self/i.test(why)) report(name + ' init', e); }
    if (!real) missing.push(`${name}: ${why}`); const stand = SI[name](ctx, real); ctx[name] = SI.fill(real, stand); if (real) ctx[name].standin = false; return ctx[name]; }

  await module('engine'); ctx.scene = ctx.engine.scene; ctx.camera = ctx.engine.camera; if (ctx.camera && !ctx.camera.parent) ctx.scene.add(ctx.camera);
  ctx.world = buildWorld(ctx); ctx.input = makeInput(ctx); ctx.lights = makeLights(ctx); ctx.objects = makeObjects(ctx); ctx.player = makePlayer(ctx); ctx.film = makeFilm(ctx);
  ctx.rooms = makeRooms(ctx, buildGrey(ctx));
  for (const n of ['audio', 'ui', 'body', 'cloth', 'hands', 'nana', 'scares']) await module(n);
  ctx.story = makeStory(ctx); const S = ctx.story;

  let paused = false, frozen = false, booted = false;
  const unpause = () => { if (paused) { paused = false; events.emit('pause', { on: false }); } };
  // He may be quicker than the house: then a clock on black until the rooms are there. Nobody ever sees a grey room.
  // A new game needs only the rooms he can look into (core) and waits at most 8 s more for the others; everything else needs the whole house.
  let coming = null; const whole = (go, soon = false) => { if (flags.auto || flags.sim || !ctx.rooms || (ctx.rooms.whole && ctx.rooms.done !== null)) return go(); if (coming) return coming; ctx.input.lock(); ctx.audio.unlock(); ctx.ui.menu(false); ctx.ui.fade(1, 0.25); const tick = setInterval(() => ctx.ui.loading?.(ctx.rooms.progress), 120);
    return (coming = (async () => { try { await ctx.firstRoom; if (soon) { await ctx.rooms.core; await Promise.race([ctx.rooms.done, new Promise((r) => setTimeout(r, 8000))]); } else await ctx.rooms.done; } finally { clearInterval(tick); ctx.ui.loading?.(null); coming = null; } ctx.ui.fade(0, 0.4); return go(); })()); };
  const game = ctx.game = {
    running: false,
    start(ch = 0, cp = 0) { return whole(() => game.startNow(ch, cp), ch < 1); }, resume() { return whole(() => game.resumeNow()); }, mode(m, o = {}) { return m === 'walk' || m === 'lightsout' ? whole(() => game.modeNow(m, o)) : game.modeNow(m, o); },
    startNow(ch = 0, cp = 0) { game.running = true; unpause(); S.mode = ctx.flags.lightsOut ? 'lightsout' : 'story'; ctx.ui.menu(false); ctx.ui.pause(false); ctx.input.lock(); ctx.audio.unlock(); if (ch === 0) { S.enter({ ...S.goto.fresh() }); return ctx.wait(0.05); } return S.goto(ch, cp); },
    resumeNow() { ctx.input.lock(); ctx.audio.unlock(); ctx.ui.menu(false); ctx.ui.pause(false); unpause(); game.running = true; const sv = S.saves(); ctx.flags.walk = false; ctx.flags.lightsOut = sv?.mode === 'lightsout'; S.mode = ctx.flags.lightsOut ? 'lightsout' : 'story'; if (!S.load()) game.start(0); },
    pause(on) { if (on === paused || (!S.playing && on)) return; paused = on; events.emit('pause', { on }); ctx.ui.pause(on); if (on) ctx.input.unlock(); else ctx.input.lock(); ctx.input.clear(); },
    get paused() { return paused; },
    toMenu() { game.running = false; unpause(); ctx.input.unlock(); S.playing = false; clock.cancelAll(); game.backdrop(); ctx.ui.fade(0, 0); ctx.ui.menu(true); events.emit('menu', {}); },
    backdrop() { S.enter(S.goto.fresh(), { backdrop: true }); clock.cancelAll(); S.playing = false; ctx.nana.setMode('bed'); ctx.lights.set('hall', 'lamps', 1); ctx.world.doors.set('nana', 0.5, { instant: true }); ctx.player.control(false); ctx.player.cameraFree = true; const c = ctx.camera; c.position.copy(P(5.35, 1.3, 1.35)); c.rotation.set(12 * Math.PI / 180, (82 - 90) * Math.PI / 180, 0, 'YXZ'); c.fov = 60; c.updateProjectionMatrix(); ctx.ui.fade(0, 0); },
    async firstScreen() { game.backdrop(); if (!settings.get('seenWarning')) { try { await ctx.ui.warning(); } catch (e) { report('warning', e); } settings.set('seenWarning', true); } ctx.ui.menu(true); },
    modeNow(m, o = {}) { ctx.flags.lightsOut = m === 'lightsout'; ctx.flags.walk = m === 'walk'; if (m === 'walk') { game.running = true; ctx.ui.menu(false); ctx.input.lock(); ctx.audio.unlock(); S.walkHouse(o.light); S.playing = true; } else if (m === 'lightsout') game.start(0); else S.mode = 'story'; },
    saves: () => S.saves(), save: () => S.save(),
  };
  if (canvas && typeof document !== 'undefined') { canvas.addEventListener('click', () => { if (flags.auto || ctx.ui.open) return; if (paused) game.pause(false); else if (S.playing) ctx.input.lock(); else if (ctx.ui.standin) game.start(0); }); events.on('pointer', ({ locked }) => { if (!locked && S.playing && !paused && !flags.auto && !ctx.ui.open && !S.ended) game.pause(true); }); document.addEventListener('visibilitychange', () => { if (document.hidden && S.playing && !flags.auto && !paused) game.pause(true); }); }

  const safe = (name, fn) => { try { fn(); } catch (e) { report(name + '.update', e); } };
  ctx.logic = (dt) => { clock.tick(dt); const t = clock.time.now;
    safe('input', () => ctx.input.update(dt)); if (ctx.input.pressed('clip')) events.emit('clip', {}); if (ctx.input.pressed('pause') && S.playing && !S.ended && !ctx.ui.open) game.pause(true); safe('world', () => ctx.world.update(dt)); safe('player', () => ctx.player.update(dt)); if (S.playing) safe('objects', () => ctx.objects.update(dt)); else ctx.ui.dot(null); safe('story', () => S.update(dt));
    for (const n of ['nana', 'scares', 'body', 'cloth', 'hands']) if (ctx[n].update) safe(n, () => ctx[n].update(dt, t)); safe('lights', () => ctx.lights.update(dt)); safe('film', () => ctx.film.update(dt));
    const p = ctx.player; ctx.engine.torch?.set?.({ on: p.torchLevel > 0.01, intensity: p.torchLevel, pose: ctx.hands.torchPose }); ctx.input.endFrame(); };
  ctx.tick = (dt) => { if (paused && ctx.input.pressed('pause')) { /* CHECK's pause screen closes itself */ } if (!paused && !frozen) ctx.logic(dt); else { ctx.input.update(0); ctx.input.endFrame(); }
    if (ctx.audio.update) safe('audio', () => ctx.audio.update(dt, clock.time.now)); if (ctx.ui.update) safe('ui', () => ctx.ui.update(dt, clock.time.now)); upright(); try { ctx.engine.render(paused || frozen ? 0 : dt); } catch (e) { report('render', e); } try { ctx.ui.clip?.frame?.(); } catch (e) { report('clip', e); } };
  // somebody may have told the graphics card "top line first" behind three's back: then the next canvas (phone, card, prints) lands upside down. Say it again, both ways, before every picture
  const upright = () => { const r = ctx.engine.renderer, g = r?.getContext?.(), s = r?.state; if (!g || !s?.pixelStorei) return; s.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); s.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false); };
  ctx.freeze = (b) => { frozen = !!b; }; ctx.isFrozen = () => frozen;
  ctx.handles = makeHandles(ctx);
  ctx.firstRoom = ctx.rooms.load(); await makeProps(ctx).catch((e) => report('props', e)); booted = true; void booted; void THREE;
  return ctx;
}
