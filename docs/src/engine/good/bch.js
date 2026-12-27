// .bch = block-compressed texture (BC6H light, BC7 directions), written by tools/bake/bch.py. A file may also be packed small (BLT1, blt.js beside this file): it is turned into the same blocks in workers
// parse: const {format,width,height,scale,mips:[{data,width,height}]} = await loadBch(url)
// WebGL2: gl.getExtension('EXT_texture_compression_bptc'); format 6 -> COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT (0x8E8F), 7 -> COMPRESSED_RGBA_BPTC_UNORM_EXT (0x8E8C)
export async function loadBch(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const buf = await r.arrayBuffer(), h = new DataView(buf);
  if (h.getUint32(0, true) === 0x31544c42) return unpack(buf);
  if (h.getUint32(0, true) !== 0x31484342) throw new Error(`${url}: not a BCH1 file`);
  const format = h.getUint32(4, true), width = h.getUint32(8, true), height = h.getUint32(12, true), n = h.getUint32(16, true), scale = h.getFloat32(20, true);
  const raw = new Uint8Array(await new Response(new Blob([new Uint8Array(buf, 32)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  const mips = []; let o = 0, w = width, hh = height;
  for (let i = 0; i < n; i++) { const b = Math.ceil(w / 4) * Math.ceil(hh / 4) * 16; mips.push({ data: raw.subarray(o, o + b), width: w, height: hh }); o += b; w = Math.max(1, w >> 1); hh = Math.max(1, hh >> 1); }
  return { format, width, height, scale, mips };
}
// three.js, one texture: new CompressedTexture(mips, w, h, RGB_BPTC_UNSIGNED_Format, HalfFloatType)
// three.js, all layers of a room: concatenate the mips of every layer level by level -> CompressedArrayTexture(mips, w, h, layers, RGB_BPTC_UNSIGNED_Format, HalfFloatType)
export function toArray(list) {   // list of loadBch results of equal size -> mips for CompressedArrayTexture
  return list[0].mips.map((m, i) => { const d = new Uint8Array(m.data.length * list.length); list.forEach((t, k) => d.set(t.mips[i].data, k * m.data.length)); return { data: d, width: m.width, height: m.height }; });
}

// small packing: up to 4 workers, about half a second for a 2048 map each, never on the main thread
let crew = null, nr = 0; const open = new Map();
function unpack(buf) {
  if (typeof Worker === 'undefined') return import('./blt.js').then((m) => m.decodeBlt(buf));
  crew ??= Array.from({ length: Math.min(4, Math.max(1, (navigator.hardwareConcurrency ?? 4) >> 1)) }, () => { const w = new Worker(new URL('./blt.js', import.meta.url), { type: 'module' }); w.jobs = 0;
    w.onmessage = ({ data: { id, r, error } }) => { const [ok, no] = open.get(id); open.delete(id); w.jobs--; if (error) no(new Error(error)); else ok(r); }; w.onerror = (e) => { for (const [, no] of open.values()) no(new Error('blt.js: ' + (e.message ?? 'worker failed'))); open.clear(); }; return w; });
  return new Promise((ok, no) => { const w = crew.reduce((a, b) => (b.jobs < a.jobs ? b : a)), id = ++nr; w.jobs++; open.set(id, [ok, no]); w.postMessage({ id, buf }, [buf]); });
}
