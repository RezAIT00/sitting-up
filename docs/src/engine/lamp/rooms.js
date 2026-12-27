// Loads what LIGHT publishes: geometry, light layers, directions, probes. Format: blender/light/FORMAT.md
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { MAXL } from './house.js';
import { loadBch } from './bch.js';

const ROOT = new URL('../../../assets/', import.meta.url), LIBS = new URL('../../../vendor/three/jsm/libs/', import.meta.url);
const half = THREE.DataUtils.fromHalfFloat, LATE = /^(arc|dawn|gold|via_(?!living).+)$/;      // come after the start: weather, and light through doors that are still shut

export class RoomLoader {
  constructor(renderer) {
    this.renderer = renderer; this.gltf = new GLTFLoader(); this.exr = new EXRLoader(); this.exr.setDataType(THREE.HalfFloatType);
    this.ktx = new KTX2Loader().setTranscoderPath(new URL('basis/', LIBS).href).detectSupport(renderer); this.gltf.setKTX2Loader(this.ktx); this.gltf.setDRACOLoader(new DRACOLoader().setDecoderPath(new URL('draco/gltf/', LIBS).href)); this.gltf.setMeshoptDecoder(MeshoptDecoder);
    const shared = new Map(); this.gltf.pluginCallbacks.unshift((parser) => ({ name: 'SIT_shared', loadTexture(i) {   // the same picture in two rooms is on the card once
      const j = parser.json, t = j.textures[i], ktx = t.extensions?.KHR_texture_basisu, src = ktx ? ktx.source : t.source, im = j.images?.[src]; if (!im?.uri || im.uri.startsWith('data:')) return null;
      const key = new URL(im.uri, parser.options.path).href + JSON.stringify(j.samplers?.[t.sampler] ?? 0); if (!shared.has(key)) { const p = parser.loadTextureImage(i, src, ktx || /\.ktx2$/.test(im.uri) ? parser.options.ktx2Loader : parser.textureLoader); shared.set(key, p); p.then((x) => { if (!x) shared.delete(key); }, () => shared.delete(key)); } return shared.get(key); } }));
    this.cache = new Map(); this.aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy()); this.pending = 0; this.ups = []; this.sent = 0; this.maxLight = () => 4096; this.maxPicture = 4096; this.directions = true; this.bptc = !!renderer.getContext().getExtension('EXT_texture_compression_bptc');
  }
  url(f, v) { return new URL(f, ROOT).href + (v !== undefined ? `?v=${v}` : ''); }
  texture(url, { srgb = true, flipY = true, repeat = true } = {}) {
    const abs = new URL(url, document.baseURI).href, key = abs + srgb + flipY; if (this.cache.has(key)) return this.cache.get(key);
    const p = (/\.ktx2(\?|$)/.test(abs) ? this.ktx.loadAsync(abs) : this.picture(abs, flipY)).then((t) => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (!t.isCompressedTexture) t.flipY = t.userData.turned ? false : flipY; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = this.aniso; t.needsUpdate = true; return t; });
    this.cache.set(key, p); return p;
  }
  // unpacked beside the game: an <img> is only unpacked when it goes to the card, in the middle of a frame (30 ms for 1536 x 1536)
  async picture(abs, flipY) {
    try { const r = await fetch(abs); if (!r.ok) throw new Error(`${r.status}`); const im = await createImageBitmap(await r.blob(), { imageOrientation: flipY ? 'flipY' : 'from-image', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(im); t.userData.turned = true; return t; }
    catch { return new THREE.TextureLoader().loadAsync(abs); }
  }
  async load(room, entry) {
    this.pending++;
    try {
      const v = entry.v, dir = (f) => this.url(`rooms/${f}`, v), gltf = await this.gltf.loadAsync(dir(entry.file)), group = gltf.scene; group.name = `room_${room.id}`;
      const macros = []; group.traverse((o) => { if (!o.isMesh) return; for (const m of [].concat(o.material)) { for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap']) if (m[k]) m[k].anisotropy = this.aniso; if (m.userData.macro && !m.userData.macroMap && !m.userData.macroP) { m.userData.macroP = 1; macros.push(this.texture(dir(m.userData.macro), { srgb: true, flipY: false }).then((t) => { Object.defineProperty(m.userData, 'macroMap', { value: t, enumerable: false }); })); } } });
      const layers = (entry.layers ?? []).slice(0, MAXL), lm = entry.lm && layers.length && entry.state !== 'unbaked' ? await this.lightmaps(room, entry, layers, dir) : null, probes = entry.probes ? await this.probes(entry, layers, dir) : null;
      await Promise.all(macros); if (this.maxPicture < 4096) group.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap']) this.shrink(m[k]); }); return { group, layers, lm, probes, animations: gltf.animations };
    } finally { this.pending--; }
  }
  // weak cards: the largest step of a picture stays at home (only before it was ever sent)
  shrink(t) { if (!t?.isCompressedTexture || t.userData.cut) return; t.userData.cut = true; while (t.mipmaps.length > 1 && Math.max(t.mipmaps[0].width, t.mipmaps[0].height) > this.maxPicture) { t.mipmaps.shift(); t.image.width = t.mipmaps[0].width; t.image.height = t.mipmaps[0].height; } }
  // light maps go to the card in strips, so many bytes per frame. flush is called once per frame by the engine
  flush(left) {
    const gl = this.renderer.getContext(), st = this.renderer.state;
    while (this.ups.length && left > 0) { const u = this.ups[0], m = u.m, rows = Math.ceil(m.height / 4), line = Math.ceil(m.width / 4) * 16, n = Math.min(rows - u.y, Math.max(1, Math.floor(left / line))), h = this.renderer.properties.get(u.tex).__webglTexture;
      if (h) { st.activeTexture(gl.TEXTURE0); st.bindTexture(gl.TEXTURE_2D_ARRAY, h); st.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.compressedTexSubImage3D(gl.TEXTURE_2D_ARRAY, u.k, 0, u.y * 4, u.i, m.width, Math.min(n * 4, m.height - u.y * 4), 1, u.fmt, m.data.subarray(u.y * line, (u.y + n) * line)); st.unbindTexture(); }
      left -= n * line; this.sent += n * line; u.y += n; if (u.y >= rows) { this.ups.shift(); u.ok?.(); } }
    return left; }
  async lightmaps(room, entry, layers, dir) {
    if (this.bptc && entry.files && layers.every((l) => entry.files[l]?.bch)) return this.blocks(room, entry, layers, dir);
    const name = (l, s) => dir(`${room.id}_${l}${s}`), files = await Promise.all(layers.map((l) => this.exr.loadAsync(name(l, '.exr')))), { width: w, height: h } = files[0].image, n = layers.length;
    const E = new Uint16Array(w * h * 4 * n), row = w * 4;
    files.forEach((t, i) => { const d = t.image.data; if (t.image.width !== w || t.image.height !== h) throw new Error(`${room.id}: light layer ${layers[i]} has another size`); for (let y = 0; y < h; y++) E.set(d.subarray((h - 1 - y) * row, (h - y) * row), i * w * h * 4 + y * row); t.dispose(); });   // EXR rows come bottom first, glTF counts v from the top
    const tE = new THREE.DataArrayTexture(E, w, h, n); Object.assign(tE, { format: THREE.RGBAFormat, type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true });
    let tW = null; if (entry.lm.dir) { const im = await Promise.all(layers.map((l) => this.pixels(name(l, `_dir.${entry.lm.dirExt ?? 'webp'}`)).catch(() => null))), a = im.find(Boolean); if (a) { const D = new Uint8Array(a.width * a.height * 4 * n).fill(128); im.forEach((p, i) => { if (p) D.set(p.data, i * a.width * a.height * 4); }); tW = new THREE.DataArrayTexture(D, a.width, a.height, n); Object.assign(tW, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true }); } }
    return { count: n, tLmE: { value: tE }, tLmW: { value: tW ?? flat(n) }, uLw: { value: new Float32Array(MAXL) }, uHasW: { value: tW ? entry.lm.dirScale ?? 2 : 0 }, bytes: w * h * 8 * n };
  }
  // block-compressed layers: 1 byte per texel on the card, no copy kept in memory. Lightning, dawn and gold come later (late), unless somebody turns them on.
  // A room far away or a weak card gets the same maps at half size (the largest step is left out); resize() changes that while the game runs
  async blocks(room, entry, layers, dir) {
    const gl = this.renderer.getContext(), ext = gl.getExtension('EXT_texture_compression_bptc'), n = layers.length, late = new Set(layers.map((l, i) => (LATE.test(l) ? i : -1)).filter((i) => i >= 0)); if (late.size === n) late.delete(0);
    const can = layers.every((l) => entry.files[l].dirbch), get = (i, d) => Promise.all([loadBch(dir(entry.files[layers[i]].bch)), d ? loadBch(dir(entry.files[layers[i]].dirbch)) : null]);      // d: with directions (fine relief in the light), the weakest level does without
    const out = { count: n, scale: new Array(n).fill(1), late, busy: null, tLmE: { value: null }, tLmW: { value: flat(n) }, uLw: { value: new Float32Array(MAXL) }, uHasW: { value: 0 }, bytes: 0, size: 0, least: 0, full: entry.lm.size ?? 0 };
    const cut = (t, max) => { let s = 0; while (s < t.mips.length - 1 && t.mips[s].width > max) s++; return t.mips.slice(s); };
    const make = (mips, format, type) => { const x = new THREE.CompressedArrayTexture(mips.map((m) => ({ data: null, width: m.width, height: m.height })), mips[0].width, mips[0].height, n, format, type); Object.assign(x, { magFilter: THREE.LinearFilter, minFilter: mips.length > 1 ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, needsUpdate: true }); x.source.dataReady = false; this.renderer.initTexture(x); return x; };
    const send = (tex, i, mips, fmt) => new Promise((ok) => mips.forEach((m, k) => this.ups.push({ tex, i, k, m, fmt, y: 0, ok: k === mips.length - 1 ? ok : null }))), sum = (mips) => mips.reduce((a, m) => a + m.data.length, 0);
    const put = async (T, i, [e, d], max) => {
      const me = cut(e, max), md = d ? cut(d, Math.max(4, max * d.width / e.width)) : null; if (!T.E) { T.full = e.width; T.least = e.mips.at(-1).width; T.w = me[0].width; T.n = me.length; T.E = make(me, THREE.RGB_BPTC_UNSIGNED_Format, THREE.HalfFloatType); T.bytes = (sum(me) + (md ? sum(md) : 0)) * n; if (md) T.W = make(md, THREE.RGBA_BPTC_Format, THREE.UnsignedByteType); }
      if (me[0].width !== T.w || me.length !== T.n) throw new Error(`${room.id}: light layer ${layers[i]} has another size`);
      await Promise.all([send(T.E, i, me, ext.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT), md ? send(T.W, i, md, ext.COMPRESSED_RGBA_BPTC_UNORM_EXT) : null]); out.scale[i] = e.scale || 1; };
    const all = async (T, list, max) => { for (let k = 0; k < list.length; k += 4) { const part = list.slice(k, k + 4), data = await Promise.all(part.map((i) => get(i, T.d))); await Promise.all(part.map((i, j) => put(T, i, data[j], max))); } };      // four at a time: a 4096 map unpacks to 22 MB
    const use = (T) => { const a = out.tLmE.value, b = out.tLmW.value; out.tLmE.value = T.E; out.T = T; out.bytes = T.bytes; out.size = T.w; out.full = T.full; out.least = T.least; out.d = T.d; out.tLmW.value = T.W ?? flat(n); out.uHasW.value = T.W ? 4 : 0; a?.dispose(); b?.dispose(); };
    const T0 = { d: can && this.directions }, max0 = this.maxLight(room); await all(T0, layers.map((_, i) => i).filter((i) => !late.has(i)), max0); use(T0); out.max = max0;
    let line = Promise.resolve(); const queue = (job) => { const p = line.then(job); line = p.catch(() => {}); return p; };
    out.fetch = (i) => queue(async () => { await put(out.T, i, await get(i, out.T.d), out.max); late.delete(i); return i; });
    out.resize = (max) => queue(async () => { out.max = max; const T = { d: can && this.directions }; await all(T, layers.map((_, i) => i).filter((i) => !late.has(i)), max); if (out.gone) { T.E.dispose(); T.W?.dispose(); return; } use(T); });
    out.right = (max) => { const w = Math.max(out.least, Math.min(max, out.full)); return out.size <= w && (out.size === w || out.size * 2 > w) && out.d === (can && this.directions); };
    return out;
  }
  async pixels(url) { const r = await fetch(url); if (!r.ok) throw new Error(url); const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = new OffscreenCanvas(b.width, b.height), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, 0); return x.getImageData(0, 0, b.width, b.height); }
  // plan axes -> three axes, half -> float
  async probes(entry, layers, dir) {
    const p = entry.probes, buf = new Uint16Array(await (await fetch(dir(p.file))).arrayBuffer()), [bx, by, bz] = p.n ?? p.dims, L = Math.min(layers.length, Math.floor(buf.length / (bx * by * bz * 18))), out = new Float32Array(L * bx * by * bz * 18), F = [0, 1, 4, 5, 3, 2]; let o = 0;
    for (let l = 0; l < L; l++) for (let z = 0; z < by; z++) for (let y = 0; y < bz; y++) for (let x = 0; x < bx; x++) { const s = (((l * bz + y) * by + (by - 1 - z)) * bx + x) * 18; for (let f = 0; f < 6; f++) for (let c = 0; c < 3; c++) out[o++] = half(buf[s + F[f] * 3 + c]); }
    return { data: out, n: [bx, bz, by], min: new THREE.Vector3(p.min[0], p.min[2], -p.max[1]), max: new THREE.Vector3(p.max[0], p.max[2], -p.min[1]) };
  }
}
const flat = (n) => { const t = new THREE.DataArrayTexture(new Uint8Array(4 * n).fill(128), 1, 1, n); t.needsUpdate = true; return t; };
