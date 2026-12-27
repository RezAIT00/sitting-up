// A door in your hand. Short press: it opens, a normal creak. Hold: you move it yourself with the mouse, in the direction the knob goes,
// as slowly or as hard as you like, and you can stop at a gap and look through. Held without moving the mouse it eases open by itself.
// Every movement of a door, whoever pushes it, has a speed at the knob: slow creaks, fast is loud, and she hears it.
import { clamp, damp, smooth, P } from './core.js';
const TAP = 0.22, PER_RAD = 1.75;                                  // s; metres at the knob for one radian of mouse
export function makeGrip(ctx) {
  const w = ctx.world, p = ctx.player, E = ctx.events, swing = new Map(), track = new Map(); let g = null, soundT = 0;
  const width = (d) => d.len * d.max;                               // metres the knob travels from shut to wide open
  const way = (d) => { const a = d.a0 + d.angle; return P(-Math.sin(a) * d.sign, Math.cos(a) * d.sign, 0); };   // where the knob goes when it opens
  const loud = (v) => (v < 0.12 ? 0 : 0.08 + 0.92 * smooth(clamp((v - 0.25) / 1.7)));
  function push(d, metres, dt) { if (!metres) return true; const was = d.open, r = w.doors.hand(d, d.open + metres / width(d), Math.abs(metres) / dt);
    // it may push you back, but never through you: if you cannot give way it stops at you
    if (w.doors.leafDistance(d, p.pos) < 0.135 && Math.abs(p.pos.y - d.z) < 1) { const q = w.move(p.pos, new p.pos.constructor(0, 0, 0)); if (w.doors.leafDistance(d, q) < 0.12) { d.open = d.goal = was; return false; } p.pos.copy(q); }
    if (r === 'stop' && Math.abs(metres) / dt > 0.8) { if (ctx.audio?.foley?.has?.('door:drag')) E.emit('door', { id: d.id, open: 1, by: 'player', kind: 'bump' }); else { ctx.audio?.play?.('door_close', { at: d.pos, rate: 0.72, gain: 1.5 }); E.emit('noise', { pos: d.pos, level: 0.85, what: 'door', by: 'player' }); } }
    return !r; }
  const G = {
    get door() { return g?.d ?? null; }, get active() { return !!g; }, loud,
    start(d) { if (g) G.end(); swing.delete(d); g = { d, t: 0, v: 0, moved: 0, dir: d.open < 0.3 ? 1 : -1, began: d.open, click: d.open < 0.004 }; d.held = true; d.moving = false; d.goal = d.open; p.lookScale = 0.3; },
    end() { if (!g) return; const { d, v } = g; g = null; d.held = false; p.lookScale = 1; ctx.hands?.done?.(); if (Math.abs(v) > 0.05) swing.set(d, v); else if (d.open < 0.03) w.doors.hand(d, 0, 0.1); },
    drop() { if (g) { g.d.held = false; g = null; p.lookScale = 1; } swing.clear(); track.clear(); },
    update(dt) { if (dt <= 0) return; const I = ctx.input.state;
      if (g) { const d = g.d; g.t += dt;
        if (!I.use) { const tap = g.t < TAP && g.moved < 0.02 && Math.abs(d.open - g.began) < 0.02; if (tap) { g.v = 0; const x = g.d; G.end(); ctx.objects.useDoor(x); } else G.end(); }
        else if (!p.controlled || d.moving || d.locked || d.pos.distanceTo(p.eye) > 2.4) G.end();
        else { const n = way(d), rx = Math.cos(p.yaw), rz = -Math.sin(p.yaw), fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw), mouse = I.lookX * (n.x * rx + n.z * rz) - I.lookY * (n.x * fx + n.z * fz); g.moved += Math.abs(I.lookX) + Math.abs(I.lookY);
          let v = (mouse * PER_RAD) / dt + (p.state.vx * n.x + p.state.vz * n.z) * 0.8;                // your own steps pull it along
          if (g.moved < 0.02 && g.t > TAP + 0.1) v += g.dir * (0.16 + 0.42 * smooth((g.t - 0.8) / 2)); // nobody has to know about the mouse
          g.v = damp(g.v, clamp(v, -4, 4), 16, dt); if (g.t > 0.09 || g.moved > 0.02) { if (g.click && g.v > 0.02) { g.click = false; ctx.audio?.play?.('door_latch', { at: d.pos, gain: 0.55 }); } if (!push(d, g.v * dt, dt)) g.v = 0; }
          ctx.hands?.act?.('door', d.open, { target: ctx.objects.knob(d), id: d.id, grip: true, speed: g.v }); } }
      for (const [d, v0] of swing) { if (d.moving || d.held) { swing.delete(d); continue; } const v = v0 * Math.exp(-(Math.abs(v0) < 0.6 ? 6.5 : 2.4) * dt); if (!push(d, v * dt, dt) || Math.abs(v) < 0.04) { swing.delete(d); if (d.open < 0.03 && d.open > 0) w.doors.hand(d, 0, 0.1); } else swing.set(d, v); }
      // what it sounds like: ten times a second, for every door that moves without a goal
      soundT += dt; if (soundT < 0.1) return; const T = soundT; soundT = 0; for (const d of w.doors.all()) { let k = track.get(d); if (!k) track.set(d, (k = { o: d.open, v: 0, h: null, till: 0 })); const v = d.moving ? 0 : (Math.abs(d.open - k.o) * width(d)) / T; k.o = d.open; if (d.put) { d.put = false; k.v = 0; continue; } /* put there, not moved */ if (v < 0.015 && k.v < 0.015) { k.v = 0; continue; } k.v = v;
        E.emit('door:drag', { id: d.id, pos: d.pos, speed: v < 0.015 ? 0 : v, open: d.open, by: 'player' }); const l = loud(v); if (l > 0.02) E.emit('noise', { pos: d.pos, level: l, what: 'door', by: 'player' });
        if (ctx.audio?.foley?.has?.('door:drag')) continue; const now = ctx.time.now; if (v > 0.03 && now > k.till) { k.rate = 0.82 + 0.3 * clamp(v) + 0.1 * ctx.rand(); k.h = ctx.audio?.play?.('door_creak', { at: d.pos, rate: k.rate, gain: 0.1 }); k.till = now + 1.25 / k.rate; } k.h?.gain?.(v < 0.03 ? 0 : clamp(0.16 + 0.5 * v, 0, 0.9), 0.08); } },
  };
  E.on('door', (e) => { if (e.by !== 'player') return; const d = w.doors.get(e.id), l = { open: 0.35, close: 0.35, slam: 1, bump: 0.85, locked: 0.4, latch: 0.15 }[e.kind]; if (d && l) E.emit('noise', { pos: d.pos, level: l, what: 'door', by: 'player' }); });
  return G;
}
