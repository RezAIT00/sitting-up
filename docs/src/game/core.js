// Core services: events, game clock, repeatable chance, settings. Runs in node and in the browser.
import * as THREE from 'three';

export class Cancelled extends Error { constructor(why = 'cancelled') { super(why); this.name = 'Cancelled'; } }

export function makeEvents(onError) {
  const map = new Map();
  const on = (name, fn) => { if (!map.has(name)) map.set(name, new Set()); map.get(name).add(fn); return () => map.get(name)?.delete(fn); };
  return {
    on,
    once(name, fn) { const off = on(name, (d) => { off(); fn(d); }); return off; },
    emit(name, data = {}) {
      for (const key of [name, '*']) for (const fn of [...(map.get(key) ?? [])]) {
        try { key === '*' ? fn(name, data) : fn(data); } catch (e) { onError?.(`event ${name}`, e); }
      }
    },
  };
}

export function makeRandom(seed) {
  let s = seed >>> 0;
  const f = () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  f.seed = (n) => { s = n >>> 0; };
  return f;
}

// Everything that waits, waits here. A new generation (chapter restart) silently drops all older waits,
// so a half-finished scene can never reach into the next one.
export function makeClock(onError) {
  const time = { now: 0, dt: 0, frame: 0 };
  let list = [], gen = 0;
  const add = (seconds, fn, keep) => { const it = { at: time.now + Math.max(0, seconds), fn, gen, keep }; list.push(it); return () => { it.fn = null; }; };
  return {
    time,
    after: (s, fn) => add(s, fn),
    wait: (s) => new Promise((res) => add(s, res)),
    keep: (s, fn) => add(s, fn, true),              // survives a restart (interface)
    get generation() { return gen; },
    cancelAll() { gen++; list = list.filter((i) => i.keep); },
    tick(dt) {
      time.dt = dt; time.now += dt; time.frame++;
      if (!list.length) return;
      const due = list.filter((i) => i.at <= time.now).sort((a, b) => a.at - b.at);
      if (!due.length) return;
      list = list.filter((i) => i.at > time.now);
      for (const i of due) { if (!i.fn) continue; try { i.fn(); } catch (e) { onError?.('timer', e); } }
    },
  };
}

export const DEFAULTS = {
  quality: 'auto', qualityFound: null, resolution: 1, fov: 58, sensitivity: 1, invertY: false,
  volume: 1, volumeVoice: 1, volumeEffects: 1, subtitles: true, reducedFlashing: false, reducedLoudness: false, headSway: 1, brightness: 0, soundCaptions: false,
  bindings: { forward: ['KeyW', 'ArrowUp'], back: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'],
    use: ['KeyE', 'Mouse0'], run: ['ShiftLeft', 'ShiftRight'], light: ['KeyF', 'Mouse2'], card: ['Tab', 'KeyC'], phone: ['KeyT'], pause: ['Escape'], clip: ['F9', 'KeyV'] },
  gamepad: true, seenWarning: false, endings: { sit: false, show: false },
};
const STORE = 'sittingup.settings.v1';
export function storage() { try { return globalThis.localStorage ?? null; } catch { return null; } }
export function makeSettings(events, persist = true) {
  let v = structuredClone(DEFAULTS);
  try { const raw = persist && storage()?.getItem(STORE); if (raw) v = { ...v, ...JSON.parse(raw) }; v.fov = Math.min(75, Math.max(50, +v.fov || DEFAULTS.fov)); } catch { /* broken store: defaults */ }
  return {
    get: (k) => v[k], all: () => structuredClone(v),
    set(k, value) { v[k] = value; if (persist) try { storage()?.setItem(STORE, JSON.stringify(v)); } catch { /* full or private */ } events.emit('settings', { key: k, value }); },
  };
}

export const P = (x, y, z = 0) => new THREE.Vector3(x, z, -y);
export const toPlan = (v) => [v.x, -v.z, v.y];
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, t) => a + (b - a) * t;
export const damp = (a, b, rate, dt) => lerp(a, b, 1 - Math.exp(-rate * dt));
export const wrap = (a) => { a = (a + Math.PI) % (2 * Math.PI); if (a < 0) a += 2 * Math.PI; return a - Math.PI; };
