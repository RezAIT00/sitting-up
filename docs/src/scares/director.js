// The pacing director: counts tension, holds her leash in the hunt, and decides when a small wrong thing may happen.
// Curve: build 60 to 100 s, peak, 20 to 35 s of real peace. Numbers in PACE, all seconds.
import { clamp, lerp } from './kit.js';
export const PACE = {
  peace: [20, 35], build: [58, 95], peakMax: 34, buildAnger: 0.55,       // at full anger the build is only 55 % as long
  leashFar: 7, leashNear: 2.6, afterHitQuiet: 45, smallEvery: [50, 105], smallEarly: [32, 62], smallMax: 100, mediumGap: 100, mediumMax: 3, afterCheckpoint: 6, beforeBig: 25,
  loiter: 8, loiterRate: 6,
};
export function makeDirector(ctx, k) {
  let tension = 10, phase = 'build', t = 0, len = 70, lastHit = -99, readTill = -99, lastSmall = 0, lastMedium = -99, mediums = 0, nextSmall = 40, startAt = 0, log = [], still = 0;
  const now = () => ctx.time.now, r = (a) => k.rnd(a[0], a[1]);
  const hunting = () => ctx.nana?.mode === 'hunt';
  function enter(p) { phase = p; t = 0; const a = ctx.nana?.anger ?? 0; len = p === 'peace' ? r(PACE.peace) * (1 - 0.35 * a) : p === 'build' ? r(PACE.build) * lerp(1, PACE.buildAnger, a) : PACE.peakMax; ctx.nana && (ctx.nana.pressure = p); log.push([+now().toFixed(1), p, +tension.toFixed(0)]); if (log.length > 60) log.shift(); }
  const d = {
    get tension() { return tension; }, get phase() { return phase; }, get log() { return log; }, PACE,
    hit(size = 1) { lastHit = now(); tension = Math.min(tension, 100) * (1 - 0.75 * clamp(size)); if (size >= 0.6) enter('peace'); },
    small(n = 8) { tension = clamp(tension + n, 0, 100); if (n > 1) lastSmall = now(); },      // work done (1) is no event: the house still owes him one
    // may something unscripted happen now?
    allowed(medium) { const n = now(); if (ctx.flags.look || ctx.flags.walk || ctx.story?.mode === 'walk' || n < readTill) return false; if (n - startAt < PACE.afterCheckpoint + 4 || n - lastHit < PACE.afterHitQuiet * (medium ? 1 : 0.5) || k.big()) return false; if (medium && (mediums >= PACE.mediumMax || n - lastMedium < PACE.mediumGap)) return false; return true; },
    tookMedium() { mediums++; lastMedium = now(); },
    reset() { startAt = now(); lastSmall = now(); nextSmall = r(PACE.smallEarly); tension = 10; enter('build'); },
    fresh() { mediums = 0; lastMedium = -99; },
    update(dt) {
      // whoever stands still in the open is not left in peace: after `loiter` seconds the curve runs much faster (looking at her still holds her)
      const pl = ctx.player; still = hunting() && pl.speed < 0.15 && !ctx.objects?.holding ? still + dt : Math.max(0, still - dt * 6); const idler = hunting() && still > PACE.loiter, hurry = idler && phase !== 'peak' ? PACE.loiterRate : 1;
      t += dt * hurry; const N = ctx.nana, lamp = ctx.lights?.level?.(ctx.player.eye) ?? 0.5, quiet = now() - lastSmall;
      let up = 0.12 + 0.35 * clamp(quiet / 60) + 0.5 * clamp(1 - lamp * 2); if (hunting()) up += 1.6 * clamp(1 - N.straight / 6); if (phase === 'peace') up = -1.4; tension = clamp(tension + up * dt, 0, 100); k.dread(clamp((tension - 35) / 65) * 0.8);
      if (hunting() && !k.flags.ownLeash) {
        if (phase === 'peace') { N.setLeash(PACE.leashFar); if (t > len) enter('build'); }
        else if (phase === 'build') { N.setLeash(lerp(PACE.leashFar - 1, PACE.leashNear, clamp(t / len))); if (t > len) enter('peak'); }
        else { N.setLeash(0); if (t > len && !idler && !N.seen && N.straight > 1.6) { N.backOff(r(PACE.peace)); enter('peace'); } }
      }
      if (quiet > nextSmall && d.allowed(false)) { const got = k.pool.draw(phase !== 'peace' && d.allowed(true)); if (got) { lastSmall = now(); nextSmall = r((ctx.story?.state?.chapter ?? 0) <= 2 ? PACE.smallEarly : PACE.smallEvery); } else nextSmall += 4; }
    },
  };
  ctx.events.on('nana:reach', () => { }); ctx.events.on('respawn', () => { startAt = now(); enter('peace'); });
  ctx.events.on('phone', (e) => { readTill = now() + 5 + (e?.text?.length ?? 40) * 0.05; });   // he reads: nothing small meanwhile, it would be wasted
  ctx.events.on('nana:near', () => { tension = clamp(tension + 0.6, 0, 100); });
  return d;
}
