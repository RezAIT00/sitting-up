// BLT1 = light maps packed small (tools/bake/blt.py). decodeBlt(arrayBuffer) -> {format, width, height, scale, mips:[{data,width,height}]}, data = finished BC6H (6) or BC7 (7) blocks.
// Runs in a worker (about half a second per 2048 map); bch.js starts the workers by itself.
const ZZ = [...Array(64).keys()].sort((a, b) => ((a >> 3) + (a & 7)) - ((b >> 3) + (b & 7)) || (a >> 3) - (b >> 3));
const C = new Float32Array(64); for (let u = 0; u < 8; u++) for (let x = 0; x < 8; x++) C[u * 8 + x] = (u ? 0.5 : Math.sqrt(1 / 8)) * Math.cos((2 * x + 1) * u * Math.PI / 16);
const inflate = async (u8) => new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());

function planes(raw, esc, list, slope) {
  let o = 0, e = 0; return list.map(([w, h, q]) => {
    const bw = w >> 3, n = bw * (h >> 3), lo = raw.subarray(o, o + n), hi = raw.subarray(o + n, o + 2 * n), ac = new Int8Array(raw.buffer, raw.byteOffset + o + 2 * n, 63 * n); o += 65 * n;
    const co = new Float32Array(64 * n), used = new Uint8Array(n); let dc = 0; for (let b = 0; b < n; b++) { dc += ((hi[b] << 8 | lo[b]) << 16) >> 16; co[b * 64] = dc * q; }
    for (let k = 1; k < 64; k++) { const z = ZZ[k], s = q * (1 + slope * ((z >> 3) + (z & 7))), r = 1 << (z >> 3); for (let b = 0, i = (k - 1) * n; b < n; b++, i++) { let v = ac[i]; if (v) { if (v === 127 || v === -127) v = esc[e++]; co[b * 64 + z] = v * s; used[b] |= r; } } }
    const out = new Float32Array(w * h), t = new Float32Array(64);
    for (let b = 0; b < n; b++) { const p = b * 64, x0 = (b % bw) * 8, y0 = ((b / bw) | 0) * 8; let m = used[b];
      if (!m) { const v = co[p] / 8; for (let y = 0; y < 8; y++) out.fill(v, (y0 + y) * w + x0, (y0 + y) * w + x0 + 8); continue; }
      m |= 1; for (let v = 0; v < 8; v++) if (m >> v & 1) for (let x = 0; x < 8; x++) { let s = 0; for (let u = 0; u < 8; u++) s += co[p + v * 8 + u] * C[u * 8 + x]; t[v * 8 + x] = s; }
      for (let y = 0; y < 8; y++) { const d = (y0 + y) * w + x0; for (let x = 0; x < 8; x++) { let s = 0; for (let v = 0; v < 8; v++) if (m >> v & 1) s += t[v * 8 + x] * C[v * 8 + y]; out[d + x] = s; } } }
    return out; });
}
// ---- block encoders: one line per block through 16 colours, like tools/bake/bch.py
const X = new Float32Array(48), M = new Float32Array(3), V = new Float32Array(3), IX = new Int32Array(16), A = new Int32Array(4), B = new Int32Array(4), UA = new Float32Array(3), UB = new Float32Array(3); let T0 = 0, T1 = 0;
function axis() {                        // X -> M mean, V direction, T0..T1 range
  let r = 0, g = 0, b = 0; for (let i = 0; i < 48; i += 3) { r += X[i]; g += X[i + 1]; b += X[i + 2]; } M[0] = r /= 16; M[1] = g /= 16; M[2] = b /= 16;
  let a = 0, c = 0, d = 0, e = 0, f = 0, h = 0; for (let i = 0; i < 48; i += 3) { const x = X[i] - r, y = X[i + 1] - g, z = X[i + 2] - b; a += x * x; c += x * y; d += x * z; e += y * y; f += y * z; h += z * z; }
  let x = 1, y = 1.01, z = 1.02; for (let k = 0; k < 5; k++) { const p = a * x + c * y + d * z, q = c * x + e * y + f * z, s = d * x + f * y + h * z, l = Math.sqrt(p * p + q * q + s * s); if (l < 1e-12) { x = y = z = 0.57735; break; } x = p / l; y = q / l; z = s / l; }
  V[0] = x; V[1] = y; V[2] = z; T0 = 1e30; T1 = -1e30; for (let i = 0; i < 48; i += 3) { const t = (X[i] - r) * x + (X[i + 1] - g) * y + (X[i + 2] - b) * z; if (t < T0) T0 = t; if (t > T1) T1 = t; }
}
let W = null, wp = 0, bit = 0; const put = (v, n) => { v = n === 32 ? v >>> 0 : v & ((1 << n) - 1); W[wp + (bit >> 5)] |= v << (bit & 31); if ((bit & 31) + n > 32) W[wp + (bit >> 5) + 1] |= v >>> (32 - (bit & 31)); bit += n; };
const MODES = [[16, 4, 15], [12, 8, 11], [11, 9, 7], [10, 0, 3]], unq = (q, b) => (q === 0 ? 0 : q === (1 << b) - 1 ? 65535 : ((q * 65536 + 32768) / (1 << b)) | 0);
function bc6() {
  axis(); for (const [bits, db, mode] of MODES) { let ok = true, L = 0, k = 65536 / (1 << bits);
    for (let c = 0; c < 3; c++) { const lo = Math.min(31743, Math.max(0, M[c] + V[c] * T0)), hi = Math.min(31743, Math.max(0, M[c] + V[c] * T1)); A[c] = Math.min((1 << bits) - 1, (lo * 64 / 31 / k) | 0); B[c] = Math.min((1 << bits) - 1, (hi * 64 / 31 / k) | 0); if (db && Math.abs(B[c] - A[c]) >= (1 << (db - 1)) - 1) ok = false; }
    if (!ok) continue; for (let c = 0; c < 3; c++) { UA[c] = unq(A[c], bits); UB[c] = unq(B[c], bits) - UA[c]; L += UB[c] * UB[c]; } if (L < 1) L = 1;
    for (let i = 0; i < 16; i++) { let s = 0; for (let c = 0; c < 3; c++) s += (X[i * 3 + c] * 64 / 31 - UA[c]) * UB[c]; IX[i] = Math.min(15, Math.max(0, Math.round(s / L * 15))); }
    if (IX[0] > 7) { for (let c = 0; c < 3; c++) { const t = A[c]; A[c] = B[c]; B[c] = t; } for (let i = 0; i < 16; i++) IX[i] = 15 - IX[i]; }
    bit = 0; put(mode, 5); for (let c = 0; c < 3; c++) put(A[c] & 1023, 10); const ex = bits - 10;
    for (let c = 0; c < 3; c++) { if (!db) { put(B[c], 10); continue; } put(B[c] - A[c], db); const h = A[c] >> 10; let r = 0; for (let j = 0; j < ex; j++) r |= ((h >> j) & 1) << (ex - 1 - j); put(r, ex); }
    put(IX[0], 3); for (let i = 1; i < 16; i++) put(IX[i], 4); return; }
}
function bc7() {
  axis(); const P = [0, 0]; for (const [e, T, Q] of [[0, T0, A], [1, T1, B]]) { let best = 1e30; for (let p = 0; p < 2; p++) { let er = 0; const q = [0, 0, 0]; for (let c = 0; c < 3; c++) { const v = Math.min(255, Math.max(0, M[c] + V[c] * T)); q[c] = Math.min(127, Math.max(0, Math.round((v - p) / 2))); er += (q[c] * 2 + p - v) ** 2; } if (er < best) { best = er; P[e] = p; Q[0] = q[0]; Q[1] = q[1]; Q[2] = q[2]; } } Q[3] = 127; }
  let L = 0; for (let c = 0; c < 3; c++) { UA[c] = A[c] * 2 + P[0]; UB[c] = B[c] * 2 + P[1] - UA[c]; L += UB[c] * UB[c]; } if (L < 1) L = 1;
  for (let i = 0; i < 16; i++) { let s = 0; for (let c = 0; c < 3; c++) s += (X[i * 3 + c] - UA[c]) * UB[c]; IX[i] = Math.min(15, Math.max(0, Math.round(s / L * 15))); }
  let a = A, b = B, pa = P[0], pb = P[1]; if (IX[0] > 7) { a = B; b = A; pa = P[1]; pb = P[0]; for (let i = 0; i < 16; i++) IX[i] = 15 - IX[i]; }
  bit = 0; put(64, 7); for (let c = 0; c < 4; c++) { put(a[c], 7); put(b[c], 7); } put(pa, 1); put(pb, 1); put(IX[0], 3); for (let i = 1; i < 16; i++) put(IX[i], 4);
}
export async function decodeBlt(buf) {
  const h = new DataView(buf); if (h.getUint32(0, true) !== 0x31544c42) throw new Error('not a BLT1 file');
  const format = h.getUint32(4, true), w = h.getUint32(8, true), hh = h.getUint32(12, true), floor = h.getFloat32(16, true), qy = h.getFloat32(20, true), qc = h.getFloat32(24, true), slope = h.getFloat32(28, true), ne = h.getUint32(32, true);
  const raw = await inflate(new Uint8Array(buf, 48)), esc = new Int16Array(raw.slice(raw.length - ne * 2).buffer), hdr = format === 6, list = hdr ? [[w, hh, qy], [w >> 1, hh >> 1, qc], [w >> 1, hh >> 1, qc]] : [[w, hh, qy], [w, hh, qy], [w, hh, qy]], [p0, p1, p2] = planes(raw, esc, list, slope);
  const out = new Uint32Array(w * hh / 4); W = out;
  const LO = -26, N = 40 * 2048, EX = new Float32Array(N); for (let i = 0; i < N; i++) EX[i] = 2 ** (LO + i / 2048); const f1 = new Float32Array(1), i1 = new Int32Array(f1.buffer);
  const half = (L) => { let i = ((L - LO) * 2048 + 0.5) | 0; i = i < 0 ? 0 : i >= N ? N - 1 : i; let e = EX[i] - floor; if (e <= 0) return 0; if (e < 6.1035e-5) return e * 16777216; f1[0] = e; const v = i1[0]; return (v - 0x38000000) / 8192; };
  let blk = 0; const cw = w >> 1;
  for (let y = 0; y < hh; y += 4) for (let x = 0; x < w; x += 4, blk++) {
    for (let j = 0, i = 0; j < 4; j++) for (let k = 0; k < 4; k++, i += 3) { const o = (y + j) * w + x + k;
      if (hdr) { const q = ((y + j) >> 1) * cw + ((x + k) >> 1), Y = p0[o], co = p1[q] / 2, cg = p2[q] / 2, t = Y - cg; X[i] = half(t + co); X[i + 1] = half(Y + cg); X[i + 2] = half(t - co); }
      else { X[i] = Math.min(255, Math.max(0, p0[o] + 128)); X[i + 1] = Math.min(255, Math.max(0, p1[o] + 128)); X[i + 2] = Math.min(255, Math.max(0, p2[o] + 128)); } }
    wp = blk * 4; if (hdr) bc6(); else bc7(); }
  return { format, width: w, height: hh, scale: 1, mips: [{ data: new Uint8Array(out.buffer), width: w, height: hh }] };
}
if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) self.onmessage = async ({ data: { id, buf } }) => { try { const r = await decodeBlt(buf); self.postMessage({ id, r }, [r.mips[0].data.buffer]); } catch (e) { self.postMessage({ id, error: String(e) }); } };
