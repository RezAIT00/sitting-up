// The television in the living room: a silent black-and-white film. It takes a while until you see which house it was shot in.
import * as THREE from 'three';
const W = 512, H = 384, CW = 400, CH = 300;
// place in the sheet, mean brightness, where the slow zoom ends (0..1), snow in front of the lens
const SHOTS = { house: { at: [0, 0], k: 0.3, to: [0.3, 0.12], snow: 0.95 }, window: { at: [1, 0], k: 0.41, to: [0.72, 0.4], snow: 0.3 }, landing: { at: [2, 0], k: 0.33, to: [0.52, 0.4] }, table: { at: [3, 0], k: 0.29, to: [0.4, 0.6] }, hall: { at: [0, 1], k: 0.27, to: [0.46, 0.45] }, door: { at: [1, 1], k: 0.27, to: [0.48, 0.62] }, bed: { at: [2, 1], k: 0.28, to: [0.42, 0.45] } };
const REEL = [['house', 7], ['table', 5], ['window', 5], ['landing', 6.5], ['house', 4], ['door', 5.5], ['table', 3], ['hall', 7]];   // the bed is not in the reel: it comes when he has watched for a while
export function makeFilm(ctx) {
  const F = { on: false, shot: 'house', level: null, cut() {}, hiss() {}, update() {} }; if (typeof document === 'undefined' || ctx.flags.sim) return F;
  const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }, c = cv(W, H), g = c.getContext('2d', { alpha: false }), sheet = new Image(); sheet.src = new URL('../../assets/film/film.jpg', import.meta.url).href;
  F.canvas = c; const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
  // the glass: lines of the picture, darker towards the corners
  const mask = cv(W, H); { const m = mask.getContext('2d'), v = m.createRadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.72); v.addColorStop(0, '#fff'); v.addColorStop(0.7, '#d4d4d4'); v.addColorStop(1, '#4a4a4a'); m.fillStyle = v; m.fillRect(0, 0, W, H); m.fillStyle = 'rgba(0,0,0,0.34)'; for (let y = 0; y < H; y += 3) m.fillRect(0, y, W, 1.2); }
  const grain = [0, 1, 2].map((n) => { const q = cv(256, 192), x = q.getContext('2d'), d = x.createImageData(256, 192); let s = 77 + n; for (let i = 0; i < d.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = s % 256; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); return q; });
  const flakes = Array.from({ length: 90 }, () => [Math.random(), Math.random(), 0.3 + Math.random()]);
  let reel = 0, from = 0, till = 0, drawn = -1, hiss = 0, roll = 0, rollAt = 40, watched = 0, was = 0, ready = false; sheet.onload = () => { ready = true; };
  const go = (id, s) => { F.shot = id; from = ctx.time.now; till = from + s; };
  F.cut = (id, seconds = 5) => { if (SHOTS[id]) go(id, seconds); }; F.hiss = (s = 0.5) => { hiss = ctx.time.now + s; };
  function snow(k, t) { g.fillStyle = '#fff'; for (const [x, y, z] of flakes) { const s = z * 2.6; g.globalAlpha = k * (0.35 + z * 0.4); g.fillRect((((x + t * 0.05 * z + 0.01 * Math.sin(t + y * 9)) % 1) + 1) % 1 * W, ((y + t * 0.16 * z) % 1) * H, s, s * 1.3); } g.globalAlpha = 1; }
  function draw(t) {
    const s = SHOTS[F.shot], p = Math.min(1, (t - from) / Math.max(1, till - from)), still = ctx.flags.look; g.globalCompositeOperation = 'source-over';
    if (t < hiss) { g.drawImage(grain[Math.floor(t * 30) % 3], Math.random() * -40, Math.random() * -30, W * 1.2, H * 1.2); }
    else { if (ready) { const z = 1 - 0.13 * p, w = CW * z, h = CH * z, x = s.at[0] * CW + (CW - w) * s.to[0], y = s.at[1] * CH + (CH - h) * s.to[1], jy = still ? 0 : Math.sin(t * 31) * 0.7, r = Math.round(roll * H); g.drawImage(sheet, x, y, w, h, 0, r + jy, W, H + 1); if (r) { g.drawImage(sheet, x, y, w, h, 0, r - H - 22 + jy, W, H); g.fillStyle = '#050505'; g.fillRect(0, r - 22, W, 22); } } else { g.fillStyle = '#111'; g.fillRect(0, 0, W, H); }
      if (s.snow) snow(s.snow, t);
      if (!still) { g.globalCompositeOperation = 'overlay'; g.globalAlpha = 0.3; g.drawImage(grain[Math.floor(t * 15) % 3], (Math.floor(t * 15) * 37) % 60 - 60, (Math.floor(t * 15) * 23) % 40 - 40, W * 1.25, H * 1.25); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; if (Math.sin(Math.floor(t * 15) * 12.9) > 0.86) { g.fillStyle = 'rgba(220,220,220,0.22)'; g.fillRect((Math.floor(t * 3) * 131) % W, 0, 1.5, H); } } }
    g.globalCompositeOperation = 'multiply'; g.drawImage(mask, 0, 0); tex.needsUpdate = true; }
  // the screen itself: dark glass that mirrors the room when it is off. A shape and a material of its own, so the engine takes it out of the merged room
  const glass = new THREE.MeshStandardMaterial({ name: 'tv_film', color: new THREE.Color(0.012, 0.014, 0.014), roughness: 0.13, metalness: 0, emissive: new THREE.Color(0.66, 0.84, 1), emissiveIntensity: 1.9, emissiveMap: tex }); glass.userData.kind = 'opaque';
  F.fit = () => { let n = 0; ctx.scene?.traverse((o) => { if (!o.isMesh || o.userData.film || !/^la_tv/.test(o.name)) return; const src = o.material?.src ?? o.material; if (!/tv_screen/.test(src?.name ?? '')) return;
    const a = o.geometry.clone(); a.computeBoundingBox(); const b = a.boundingBox, q = a.attributes.position, uv = new Float32Array(q.count * 2); for (let i = 0; i < q.count; i++) { uv[i * 2] = (q.getX(i) - b.min.x) / (b.max.x - b.min.x); uv[i * 2 + 1] = (q.getY(i) - b.min.y) / (b.max.y - b.min.y); }
    a.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); o.geometry = a; o.material = glass; o.userData.film = true; n++; }); F.on = F.on || n > 0; return n; };
  ctx.events.on('room:ready', ({ id }) => { if (id === 'living') F.fit(); });
  F.update = (dt) => { const t = ctx.time.now, on = ctx.lights.get('living', 'tv'), p = ctx.player; if (ctx.flags.look) { if (F.shot !== 'hall') go('hall', 1e9); if (ready && drawn !== 1e9) { draw(from + 1); drawn = 1e9; } F.level = 0.8; return; }
    if (from > t + 1) { from = till = 0; hiss = 0; drawn = -1; rollAt = t + 40; } if (on > 0.01 && was <= 0.01 && t > 3 && !ctx.settings.get('reducedFlashing')) hiss = Math.max(hiss, t + 0.45); was = on;
    if (t >= till) { const [id, s] = REEL[reel++ % REEL.length]; go(id, s); }
    F.level = 0.55 + 1.1 * SHOTS[F.shot].k; const r = p.room, near = on > 0.01 && (r === 'living' || r === 'hall' || r === 'kitchen'); if (!near) { watched = 0; return; }
    const at = F.at ??= ctx.P(1.63, 4.34, 0.72), dx = at.x - p.eye.x, dy = at.y - p.eye.y, dz = at.z - p.eye.z, d = Math.hypot(dx, dy, dz), sees = (dx * p.forward.x + dy * p.forward.y + dz * p.forward.z) / d > 0.9; watched = sees && d < 2.6 ? watched + dt : Math.max(0, watched - dt);
    if (watched > 9 && ctx.story?.state?.chapter >= 1) { watched = -60; go('bed', 6.5); }        // he really watches: then it shows her
    if (t > rollAt) { roll += dt * 1.5; if (roll >= 1) { roll = 0; rollAt = t + 25 + 50 * Math.random(); } }
    const f = Math.floor(t * 15); if (f !== drawn) { drawn = f; draw(t); } };
  return F; }
