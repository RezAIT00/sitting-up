// Reads a PNG (8 bit RGB/RGBA) just far enough to say how bright it is and whether it is blank.
import zlib from 'node:zlib';
export function pngStats(buf) {
  let o = 8, w = 0, h = 0, ct = 2; const idat = [];
  while (o < buf.length) { const n = buf.readUInt32BE(o), t = buf.toString('latin1', o + 4, o + 8); if (t === 'IHDR') { w = buf.readUInt32BE(o + 8); h = buf.readUInt32BE(o + 12); ct = buf[o + 17]; } else if (t === 'IDAT') idat.push(buf.subarray(o + 8, o + 8 + n)); o += 12 + n; }
  const bpp = ct === 6 ? 4 : 3, raw = zlib.inflateSync(Buffer.concat(idat)), st = w * bpp; let prev = new Uint8Array(st); const hist = new Uint32Array(256);
  for (let y = 0, p = 0; y < h; y++) {
    const f = raw[p++], cur = raw.subarray(p, p + st); p += st;
    if (f === 1) for (let i = bpp; i < st; i++) cur[i] += cur[i - bpp];
    else if (f === 2) for (let i = 0; i < st; i++) cur[i] += prev[i];
    else if (f === 3) for (let i = 0; i < st; i++) cur[i] += ((i >= bpp ? cur[i - bpp] : 0) + prev[i]) >> 1;
    else if (f === 4) for (let i = 0; i < st; i++) { const a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0, q = a + b - c, pa = Math.abs(q - a), pb = Math.abs(q - b), pc = Math.abs(q - c); cur[i] += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
    if (y % 2 === 0) for (let i = 0; i < st; i += bpp * 2) hist[(cur[i] * 54 + cur[i + 1] * 183 + cur[i + 2] * 19) >> 8]++;
    prev = cur;
  }
  let n = 0, s = 0, s2 = 0; for (let i = 0; i < 256; i++) { n += hist[i]; s += i * hist[i]; s2 += i * i * hist[i]; }
  const pct = (q) => { let c = 0; for (let i = 0; i < 256; i++) { c += hist[i]; if (c >= q * n) return i; } return 255; };
  const mean = s / n; return { w, h, mean: +mean.toFixed(1), std: +Math.sqrt(Math.max(0, s2 / n - mean * mean)).toFixed(1), p5: pct(.05), p50: pct(.5), p95: pct(.95), black: +(100 * (hist[0] + hist[1] + hist[2]) / n).toFixed(1), white: +(100 * (hist[254] + hist[255]) / n).toFixed(1) };
}
