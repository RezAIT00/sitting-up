// The one place that knows which lamp is on. Writes the final strength of every light layer to the engine.
import { clamp, damp, P } from './core.js';
const MAINS = new Set(['lamps', 'tv', 'fridge', 'tube', 'bulb']);   // arc = transformer outside, not ours
export function makeLights(ctx) {
  const rooms = Object.keys(ctx.plan.rooms), want = new Map(), cur = new Map(), sent = new Map(), info = new Map(); let mains = 1, mainsGoal = 1, mainsRate = 20, circuits = new Set(rooms), flick = [], dips = [], cuts = [], flashes = [], dawn = 0, dawnGoal = 0, master = 1, adapt = 0;
  const eyes = (v) => { adapt = v; const x = ctx.engine?.exposure; if (x) x.bias = v * v * (3 - 2 * v); };   // eyes getting used to the first daylight, one stop in 7 s
  const key = (r, l) => `${r}.${l}`;
  const layersOf = new Map(rooms.map((r) => [r, new Set(['night', 'lamps'])]));
  layersOf.get('living').add('tv'); layersOf.get('nana').add('candle').add('dawn').add('gold').add('arc'); layersOf.get('landing').add('gold').add('arc'); layersOf.get('hall').add('gold').add('arc'); layersOf.get('basement').add('furnace'); layersOf.get('kitchen').add('fridge'); layersOf.get('landing').add('dawn'); layersOf.get('hall').add('dawn');
  // the ordinary evening: which lamps burn when you come in
  const EVENING = { 'hall.lamps': 1, 'living.lamps': 1, 'living.tv': 1, 'kitchen.lamps': 1, 'mudroom.lamps': 0, 'landing.lamps': 1, 'closet.lamps': 0, 'nana.lamps': 0, 'nana.candle': 1, 'sewing.lamps': 0, 'bath.lamps': 0, 'basement.lamps': 0, 'basement.furnace': 1, 'kitchen.fridge': 0 };
  // a late film without sound: slow changes, now and then a hard cut
  let shot = 0.8, shotTo = 0.8, cutAt = 0; const tube = () => { if (ctx.flags.look) return 0.8; if (ctx.film?.level) return ctx.film.level * (0.985 + 0.015 * Math.sin(ctx.time.now * 23)); const t = ctx.time.now; if (t > cutAt || cutAt > t + 9) { cutAt = t + 1.2 + 5 * ctx.rand(); shotTo = 0.5 + 0.6 * ctx.rand(); if (ctx.rand() < 0.45) shot = shotTo; } shot += (shotTo - shot) * 0.03; return shot * (0.97 + 0.03 * Math.sin(t * 23)); };
  const L = {
    rooms, EVENING,
    addLayers(room, list) { for (const e of list ?? []) { const l = typeof e === 'string' ? e : e.id ?? e.name; if (!l) continue; if (!layersOf.has(room)) layersOf.set(room, new Set()); layersOf.get(room).add(l); if (typeof e === 'object') info.set(key(room, l), { ...info.get(key(room, l)), ...e }); } },
    setInfo(room, layersInfo) { for (const [l, i] of Object.entries(layersInfo ?? {})) { if (!layersOf.has(room)) layersOf.set(room, new Set()); layersOf.get(room).add(l); info.set(key(room, l), { ...info.get(key(room, l)), ...i }); } },
    set(room, layer, v, o = {}) { if (room === 'all') { for (const r of layersOf.keys()) L.set(r, layer, v, o); return; } if (!layersOf.has(room)) return; layersOf.get(room).add(layer); want.set(key(room, layer), { v, rate: o.fade ? 3 / o.fade : 30 }); },
    get: (room, layer) => cur.get(key(room, layer)) ?? 0,
    goal: (room, layer) => want.get(key(room, layer))?.v ?? (layer === 'night' ? 1 : 0),
    get mains() { return mainsGoal > 0.5; }, get circuits() { return circuits; },
    power(on, o = {}) { const was = mainsGoal; if (o.circuits) circuits = new Set(o.circuits); else if (on && !o.keepCircuits) circuits = new Set(rooms); mainsGoal = on ? 1 : 0; mainsRate = o.fade ? 3 / o.fade : 24; if (o.instant) mains = mainsGoal; if (was !== mainsGoal) ctx.events.emit('power', { on: !!on, circuits: [...circuits] }); },
    flicker(room = 'all', o = {}) { const seconds = o.seconds ?? 0.8, soft = ctx.settings.get('reducedFlashing'); flick.push({ room, t: 0, d: seconds, depth: (o.depth ?? 0.85) * (soft ? 0.45 : 1), rate: (o.rate ?? 13) * (soft ? 0.35 : 1), seed: ctx.rand() * 100 }); if ((o.depth ?? 0.85) > 0.6) ctx.events.emit('dark', { room, seconds }); return ctx.wait(seconds); },
    dip(seconds = 0.6, depth = 0.6) { dips.push({ t: 0, d: seconds, k: depth }); if (depth > 0.75) ctx.events.emit('dark', { room: 'all', seconds }); return ctx.wait(seconds); },
    // one room lit for a moment although the mains are off, no power event
    flash(room, seconds = 0.45, o = {}) { flashes.push({ room, t: 0, d: seconds, v: o.value ?? 1 }); return ctx.wait(seconds); },
    // hard black: at once off, at once back. night = how much of the window light stays
    cut(room = 'all', seconds = 0.5, o = {}) { cuts.push({ room, t: 0, d: seconds, night: o.night ?? 0.25, arc: o.arc ?? 1 }); ctx.events.emit('dark', { room, seconds }); return ctx.wait(seconds); },
    dawn(v, o = {}) { dawnGoal = v; if (o.instant) dawn = v; L.dawnRate = o.fade ? 3 / o.fade : 0.6; }, get dawnValue() { return dawn; },
    master(v) { master = v; },
    evening() { want.clear(); for (const [k, v] of Object.entries(EVENING)) { const [r, l] = k.split('.'); L.set(r, l, v); } mains = mainsGoal = 1; circuits = new Set(rooms); flick = []; dips = []; cuts = []; flashes = []; dawn = dawnGoal = 0; eyes(0); },
    snap() { L.update(0, true); },
    layers() { const o = {}; for (const [k, v] of sent) o[k] = +v.toFixed(3); return o; },
    // rough brightness at a point: is it light enough to see her there?
    level(v) { const r = ctx.world.roomAt(v); if (!r) return 0.05; let e = 0.03 + 0.05 * L.get(r, 'night') + 0.75 * L.get(r, 'lamps') + 0.3 * L.get(r, 'tv') + 0.8 * L.get(r, 'dawn') + 0.25 * L.get(r, 'fridge') + 0.35 * L.get(r, 'arc');
      if (r === 'nana') e += L.get(r, 'candle') * 0.55 / (1 + Math.max(0, v.distanceTo(CANDLE) - 1.2)); if (r === 'basement') e += L.get(r, 'furnace') * 0.3 / (1 + v.distanceTo(FURNACE) * 0.7);
      for (const q of ctx.world.doors.all()) { const o = q.a === r ? q.b : q.b === r ? q.a : null; if (o && o !== 'outside' && q.open > 0.1) e += (0.4 * q.open * L.get(o, 'lamps')) / (1 + v.distanceTo(q.pos)); } if (r === 'living') e += 0.35 * L.get('hall', 'lamps') / (1 + v.distanceTo(OPENING)); if (r === 'hall') e += 0.35 * L.get('living', 'lamps') / (1 + v.distanceTo(OPENING));
      if (r === 'hall' || r === 'landing') e += 0.25 * L.get(r === 'hall' ? 'landing' : 'hall', 'lamps');
      const p = ctx.player; if (p?.torchLevel > 0.05) { const dx = v.x - p.eye.x, dy = v.y - p.eye.y, dz = v.z - p.eye.z, d = Math.hypot(dx, dy, dz) || 1, c = (dx * p.forward.x + dy * p.forward.y + dz * p.forward.z) / d; if (c > 0.86) e += (p.torchLevel * 2.6 * clamp((c - 0.86) / 0.08)) / (1 + d * d * 0.12); }
      return clamp(e * master); },
    update(dt, force) { mains = force ? mainsGoal : damp(mains, mainsGoal, mainsRate, dt); if (mains < 0.002) mains = 0; dawn = force ? dawnGoal : damp(dawn, dawnGoal, L.dawnRate ?? 0.6, dt); { const g = dawnGoal > 0.3 ? 1 : 0; if (adapt !== g) eyes(ctx.flags.look ? g : g ? Math.min(1, adapt + dt / 7) : 0); } let dip = 1; for (const d of dips) { d.t += dt; dip *= 1 - d.k * Math.sin(Math.PI * clamp(d.t / d.d)); } dips = dips.filter((d) => d.t < d.d); for (const f of flashes) f.t += dt; flashes = flashes.filter((f) => f.t < f.d); for (const c of cuts) c.t += dt; cuts = cuts.filter((c) => c.t < c.d); for (const f of flick) f.t += dt; flick = flick.filter((f) => f.t < f.d);
      const roomK = (r) => { let k = 1; for (const f of flick) if (f.room === 'all' || f.room === r) { const x = f.t * f.rate + f.seed, n = Math.sin(x * 6.28) * 0.5 + Math.sin(x * 15.1 + 1.3) * 0.35 + Math.sin(x * 2.2) * 0.4; k *= 1 - f.depth * clamp(0.5 + n) * clamp((f.d - f.t) * 8); } return k; };
      const E = ctx.engine, lampNow = (r) => cur.get(key(r, 'lamps')) ?? 0;
      for (const pass of [0, 1]) for (const [r, set] of layersOf) for (const l of set) { const k = key(r, l), i = info.get(k), via = l.startsWith('via_') || i?.door; if (!!via !== !!pass) continue; let v;
        if (via) { const door = i?.door ?? l.slice(4), d = ctx.world.doors.get(door), src = i?.src ?? other(door, r); const [sr, sl] = src.includes('.') ? src.split('.') : [src, 'lamps']; const o = d ? clamp(d.open / d.rest) : 1; v = (cur.get(key(sr, sl)) ?? 0) * Math.pow(o, 0.8); }
        else { const w = want.get(k), goal = l === 'dawn' ? Math.min(1, dawn * 1.5) : l === 'gold' ? clamp((dawn - 0.5) / 0.5) ** 1.4 : l === 'night' ? (w?.v ?? 1) * (1 - 0.8 * dawn) : w?.v ?? 0; const b = cur.has('raw.' + k) ? cur.get('raw.' + k) : goal, n = force ? goal : damp(b, goal, w?.rate ?? 30, dt); cur.set('raw.' + k, n); v = n;
          if (i?.mains ?? MAINS.has(l)) { v *= mains * (circuits.has(r) ? 1 : 0) * dip * roomK(r); if (l === 'tv' && v > 0) v *= tube(); } else if (l === 'furnace' && !ctx.flags.look) { const t = ctx.time.now; v *= 0.975 + 0.05 * Math.sin(t * 5.1) * Math.sin(t * 1.9) + 0.025 * Math.sin(t * 13.3); } else if (l === 'candle') { const t = ctx.time.now; v *= ctx.flags.look ? 1 : 0.93 + 0.05 * Math.sin(t * 7.3) * Math.sin(t * 2.9) + 0.03 * Math.sin(t * 17.7); v *= 1 - (1 - dip) * 0.4; } }
        if (l === 'lamps') for (const f of flashes) if (f.room === r || f.room === 'all') v = Math.max(v, f.v); for (const c of cuts) if (c.room === 'all' || c.room === r) v *= l === 'night' ? c.night : l === 'arc' ? c.arc : l === 'dawn' ? 1 : 0; cur.set(k, v); const f = v * master; if (sent.get(k) === undefined || Math.abs(sent.get(k) - f) > 0.0015 || (f === 0 && sent.get(k) !== 0)) { sent.set(k, f); try { E?.setLayer?.(r, l, f); } catch (e) { ctx.report('setLayer', e); } } } },
    resend(room) { for (const k of [...sent.keys()]) if (!room || k.startsWith(room + '.')) sent.delete(k); },
  };
  const other = (door, r) => { const d = ctx.plan.doors.find((q) => q.id === door); return d ? (d.a === r ? d.b : d.a) : r; };
  const CANDLE = P(0.565, 3.111, 3.75), FURNACE = P(1.5, 4.25, -1.7), OPENING = P(4.63, 3.35, 1.5);
  L.evening();
  return L;
}
