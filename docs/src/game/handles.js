// window.__game: test handles. Everything in plan metres and degrees.
import { P } from './core.js';
import { play } from './robot.js';
const D = Math.PI / 180;
export function makeHandles(ctx) {
  const W = ctx.world, PL = ctx.player, O = ctx.objects, frame = () => ctx.wait(0.034); let walker = null;
  const cam = ({ pos, yaw = 90, pitch = 0, fov }) => { const c = ctx.camera, p = P(...pos); PL.cameraFree = true; ctx.hands?.hold?.(null); c.position.copy(p); c.rotation.set(pitch * D, (yaw - 90) * D, 0, 'YXZ'); if (fov) c.fov = fov; else c.fov = ctx.settings.get('fov'); c.updateProjectionMatrix(); c.updateMatrixWorld(true); const f = p.clone(); f.y -= 1.62; PL.pos.copy(f).setY(W.floorY(f.clone().setY(f.y + 0.3))); PL.eye.copy(p); PL.yaw = (yaw - 90) * D; PL.pitch = pitch * D; PL.forward.set(-Math.sin(PL.yaw) * Math.cos(PL.pitch), Math.sin(PL.pitch), -Math.cos(PL.yaw) * Math.cos(PL.pitch)); PL.controlled = false; const r = W.roomAt(p.clone().setY(p.y - 1.0)) ?? W.roomAt(p); if (r) PL.room = r; };
  const H = {
    ctx,
    teleport(a, yaw, pitch) { if (typeof a === 'string') { const s = W.spots.get(a); if (!s) throw new Error('no spot ' + a); H.release(); PL.place(s.pos, yaw ?? s.yaw, pitch ?? 0); return; } if (Array.isArray(a)) a = { pos: a, yaw, pitch }; cam(a); },
    release() { PL.cameraFree = false; PL.controlled = true; },
    async goto(ch, cp = 0) { H.release(); ctx.game.start(/^7/.test(String(ch)) ? String(ch) : +ch, +cp || 0); await frame(); return H.info(); },
    trigger(id, args) { return (ctx.scares.trigger ?? ctx.scares.run).call(ctx.scares, id, args ?? {}); },
    setLayer(name, v) { const [r, l] = name.includes('.') ? name.split('.') : ['all', name]; if (l === 'dawn') ctx.lights.dawn(+v, { instant: true }); ctx.lights.set(r, l, +v); ctx.lights.snap(); },
    // the robot plays the real game as fast as it can: play({from:0, to:3}) or play({from:6, end:'show'}). Stops the picture loop meanwhile.
    async play(o = {}) { ctx.freeze(true); H.release(); const job = play(ctx, { budget: 40, ...o, breathe: (n) => (n % 40 ? null : new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); })) }); H.goto(o.from ?? 0, o.checkpoint ?? 0); try { return await job; } finally { ctx.freeze(false); } },
    freeze(b = true) { ctx.freeze(b); },
    step(seconds = 1 / 60) { const n = Math.max(1, Math.round(seconds * 60)); for (let i = 0; i < n; i++) ctx.logic(1 / 60); },
    async run(seconds = 1) { const n = Math.max(1, Math.round(seconds * 60)); for (let i = 0; i < n; i++) { ctx.logic(1 / 60); await Promise.resolve(); await Promise.resolve(); if (i % 30 === 29) await new Promise((r) => setTimeout(r, 0)); } },
    async settle() { await ctx.firstRoom; await ctx.rooms.done; await ctx.engine.settle(); },
    info() { const e = ctx.engine.info(), p = ctx.toPlan(ctx.camera.position), S = ctx.story.state; return { ...e, room: PL.room, chapter: S.chapter, checkpoint: S.checkpoint, pos: p.map((v) => +v.toFixed(3)), yaw: +(ctx.camera.rotation.y / D + 90).toFixed(1), pitch: +(ctx.camera.rotation.x / D).toFixed(1), fps: ctx.stats.fps, frameMs: ctx.stats.frameMs, missing: [...ctx.missing], errors: [...ctx.errors], late: [...(ctx.late ?? [])], layers: ctx.lights.layers(), rooms: ctx.rooms.state(), playing: ctx.story.playing, near: O.near, nana: { mode: ctx.nana.mode, pos: ctx.toPlan(ctx.nana.pos).map((v) => +v.toFixed(2)), room: ctx.nana.room, distance: +(ctx.nana.distance ?? 0).toFixed(2) }, state: S }; },
    input(o) { ctx.input.robot(o); }, objective: () => ctx.story.objective,
    use: (id) => O.use(id), save: () => ctx.story.save(), load: () => ctx.story.load(), seed(n) { ctx.rand.seed(n); },
    spots: () => Object.fromEntries([...W.spots].map(([k, s]) => [k, { pos: ctx.toPlan(s.pos), yaw: s.yaw }])),
    pos: (id) => ctx.toPlan(O.pos(id)),
    // walks like a person: along the path, through doors, eyes ahead
    async walkTo(t, o = {}) { const goal = typeof t === 'string' ? W.spots.get(t)?.pos ?? O.pos(t) : P(...t); return ctx.walker(goal, o); },
  };
  const wrapA = (a) => ((a + 540) % 360) - 180;
  // steering shared by the simulator and walkTo: returns robot input for this instant
  ctx.steer = (goal, mem, o = {}) => { mem.t = (mem.t ?? 0) - ctx.time.dt; if (!mem.path || mem.t <= 0) { mem.path = W.path(PL.pos, goal); mem.i = 1; mem.t = 1.2; } if (!mem.path) return { lost: true, forward: 0 }; while (mem.i < mem.path.length - 1 && Math.hypot(mem.path[mem.i].x - PL.pos.x, mem.path[mem.i].z - PL.pos.z) < 0.22) mem.i++; const q = mem.path[Math.min(mem.i, mem.path.length - 1)], dx = q.x - PL.pos.x, dz = q.z - PL.pos.z, dist = Math.hypot(dx, dz), end = mem.i >= mem.path.length - 1; if (end && dist < (o.near ?? 0.15)) return { arrived: true, forward: 0 };
    const want = Math.atan2(-dx, -dz) / D, err = wrapA(want - PL.yaw / D), pit = -PL.pitch / D; for (const d of W.doors.all()) if (!d.locked && d.goal < 0.5 && !d.moving && d.pos.distanceTo(PL.eye) < 1.3) { const s = W.lineHit(PL.eye, q.clone().setY(PL.eye.y)); if (s?.what === d) { O.useDoor(d); mem.t = 0; } }
    return { forward: Math.abs(err) < 50 ? (end ? Math.min(1, dist * 2 + 0.25) : 1) : 0, yaw: Math.max(-240, Math.min(240, err * 7)), pitch: Math.max(-90, Math.min(90, pit * 4)), run: !!o.run }; };
  ctx.aim = (target) => { const v = target.clone().sub(PL.eye), y = wrapA(Math.atan2(-v.x, -v.z) / D - PL.yaw / D), p = Math.atan2(v.y, Math.hypot(v.x, v.z)) / D - PL.pitch / D; return { yaw: Math.max(-260, Math.min(260, y * 9)), pitch: Math.max(-200, Math.min(200, p * 9)), off: Math.hypot(y, p) }; };
  ctx.walker = async (goal, o) => { H.release(); const mem = {}, me = (walker = {}); let t = 0; while (walker === me && t < (o.max ?? 60)) { const r = ctx.steer(goal, mem, o); if (r.arrived || r.lost) { ctx.input.robot(null); return !r.lost; } ctx.input.robot(r); await ctx.wait(0.016); t += 0.016; } ctx.input.robot(null); return false; };
  return H;
}
