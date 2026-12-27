// No hitch the first time something is seen. Every new thing gets its shaders built in the background and is then drawn once, one picture point
// large, into the same kind of target it will be drawn into later: after that its shaders, its shape and its pictures are on the card.
// Work comes in small bites: a few milliseconds per frame while somebody plays, much more behind the loading screen.
import * as THREE from 'three';

const MAPS = ['tMap', 'tNrm', 'tOrm', 'tMacro', 'tEmap', 'tAlpha'], now = () => performance.now();
export const bytesOf = (t) => { if (!t) return 0; if (t.userData.bytes) return t.userData.bytes; const i = t.image, d = t.isCompressedTexture ? (t.mipmaps ?? []).reduce((s, m) => s + (m.data?.byteLength ?? 0), 0) : (i?.width ?? 0) * (i?.height ?? 0) * (t.generateMipmaps ? 5.33 : 4); if (d) t.userData.bytes = d; return d; };

const free = (t) => { for (const m of t.mipmaps) m.data = null; t.source.dataReady = false; };
export class Warm {
  constructor(E) { this.E = E; this.q = []; this.frames = []; this.root = new THREE.Scene(); this.root.matrixWorldAutoUpdate = false; this.cam = new THREE.PerspectiveCamera(60, 1, 0.1, 100); this.cam.layers.enableAll(); this.drawn = 0; this.on = new WeakSet(); }
  get busy() { return this.q.length > 0; }
  // how much time and how many bytes one frame may spend on getting ready
  get ms() { return this.E.look ? 80 : this.E.playing() ? 2.5 : 14; }
  get mb() { return this.E.look ? 256 : this.E.playing() ? 3 : 24; }
  nextFrame() { return new Promise((ok) => { let open = true; const f = () => { if (open) { open = false; ok(); } }; this.frames.push(f); setTimeout(f, 120); }); }
  slice() { let t = now(); return async () => { if (now() - t > this.ms) { await this.nextFrame(); t = now(); } }; }      // await it now and then in long work on the main thread
  stand(mesh, material, more) { const o = Object.create(mesh); return Object.assign(o, { parent: null, children: [], visible: true, frustumCulled: false, layers: this.cam.layers, material, onBeforeRender() {}, onAfterRender() {} }, more); }
  whole(x, material) { const n = x.geometry.index.count; return this.stand(x, material, { _multiDrawStarts: new Int32Array(1), _multiDrawCounts: new Int32Array([n]), _multiDrawCount: 1 }); }
  // list: [{ mesh (from stand/whole), target: 'main' | 'shadow' | 'rsm', maps: [entries of material.js] }]
  async run(list) {
    if (!list.length) return; const { renderer: r, camera, post } = this.E, breathe = this.slice(), mats = new Set(), g = new THREE.Group();
    for (let i = 0; i < list.length; i += 6) { g.children = list.slice(i, i + 6).map((x) => x.mesh); const old = r.getRenderTarget(); r.setRenderTarget(post.main); this.root.children = []; r.compile(g, camera, this.root).forEach((m) => mats.add(m)); r.setRenderTarget(old); await breathe(); }
    const ready = () => { for (const m of mats) { const p = r.properties.get(m).currentProgram; if (!p || p.isReady()) mats.delete(m); } return !mats.size; }; for (let t = now(); !ready() && now() - t < 20000;) await new Promise((ok) => setTimeout(ok, 12));
    await new Promise((ok) => { this.q.push(...list); this.q.push({ ok }); setTimeout(ok, 30000); });
  }
  // a room's pictures go to the card a few megabytes per frame, and then need no second copy in memory
  async pictures(list) { const set = [...new Set(list)].filter((t) => t && !this.on.has(t)); if (!set.length) return; await new Promise((ok) => { for (const tex of set) { this.on.add(tex); if (tex.isCompressedTexture) { bytesOf(tex); tex.onUpdate = free; } this.q.push({ tex }); } this.q.push({ ok }); setTimeout(ok, 30000); }); }
  // once per frame, before anything else is drawn
  tick() {
    const { renderer: r, post, torch } = this.E, t0 = now(), ms = this.ms; let left = this.mb * 1048576;
    if (this.q.length) { const at = { main: post.main, shadow: torch.shadow, rsm: torch.rsm }, ac = r.autoClear; r.autoClear = false;
      while (this.q.length && left > 0 && now() - t0 < ms) { const x = this.q[0]; if (x.ok) { this.q.shift(); x.ok(); continue; } if (x.tex) { this.q.shift(); r.initTexture(x.tex); left -= bytesOf(x.tex); continue; }
        const next = x.maps?.length ? x.maps.pop() : null; if (next) { for (const k of MAPS) { const t = next.own[k].value; if (t && !this.on.has(t)) { this.on.add(t); r.initTexture(t); left -= bytesOf(t); } } continue; }
        this.q.shift(); const rt = at[x.target], keep = rt.scissorTest, s = rt.scissor.clone(); rt.scissorTest = true; rt.scissor.set(0, 0, 1, 1); this.root.children = [x.mesh]; r.setRenderTarget(rt); try { r.render(this.root, this.cam); } catch (e) { console.warn('[engine] warm-up:', e.message); } rt.scissorTest = keep; rt.scissor.copy(s); this.drawn++; }
      this.root.children = []; r.autoClear = ac; r.setRenderTarget(null); }
    const f = this.frames; if (f.length) { this.frames = []; for (const g of f) g(); } return left;
  }
}
