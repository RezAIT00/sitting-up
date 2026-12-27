// A small MP4 writer: one H.264 track, one AAC (or Opus) track, index in front so that phones and X play it at once.
const te = new TextEncoder(), u32 = (n) => [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255], u16 = (n) => [(n >> 8) & 255, n & 255], str = (s) => [...te.encode(s)], zero = (n) => new Array(n).fill(0);
const box = (t, ...p) => { const b = p.flatMap((x) => (x instanceof Uint8Array ? [...x] : x)); return [...u32(b.length + 8), ...str(t), ...b]; };
const full = (t, v, f, ...p) => box(t, [v, (f >> 16) & 255, (f >> 8) & 255, f & 255], ...p);
const MAT = [0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000].flatMap(u32);
const runs = (a) => { const r = []; for (const v of a) { const l = r.at(-1); if (l && l[1] === v) l[0]++; else r.push([1, v]); } return r; };

export function writeMp4({ width, height, avcC, video, audio }) {
  const VT = 90000, tracks = [], mdur = (d, ts) => Math.round((d / ts) * 1000);
  const vt = video.map((s) => Math.round((s.ts * VT) / 1e6)), vd = vt.map((t, i) => (i + 1 < vt.length ? Math.max(1, vt[i + 1] - t) : Math.max(1, t - (vt[i - 1] ?? t - 1500))));
  tracks.push({ id: 1, kind: 'vide', ts: VT, dur: vd, s: video, sync: video.flatMap((s, i) => (s.key ? [i + 1] : [])), entry: box('avc1', zero(6), u16(1), zero(16), u16(width), u16(height), u32(0x480000), u32(0x480000), u32(0), u16(1), zero(32), u16(24), [255, 255], box('avcC', avcC), box('colr', str('nclx'), u16(1), u16(1), u16(1), [0])) });
  if (audio?.samples.length) {
    const r = audio.rate, opus = audio.codec === 'opus', ts = opus ? 48000 : r, n = opus ? 960 : 1024, d = audio.samples.map((s) => (opus ? Math.round((s.dur * ts) / 1e6) : n));
    const head = [zero(6), u16(1), zero(8), u16(audio.channels), u16(16), zero(4), u32((ts & 65535) * 65536)]; let sub;
    if (opus) sub = box('dOps', [0, audio.channels], u16(312), u32(r), u16(0), [0]); else { const c = [...audio.desc], dsi = [5, c.length, ...c], dec = [4, 13 + dsi.length, 0x40, 0x15, 0, 0, 0, ...u32(192000), ...u32(192000), ...dsi]; const es = [0, 1, 0, ...dec, 6, 1, 2]; sub = full('esds', 0, 0, [3, es.length, ...es]); }
    tracks.push({ id: 2, kind: 'soun', ts, dur: d, s: audio.samples, offset: Math.round((audio.samples[0].ts / 1e6) * 1000), entry: box(opus ? 'Opus' : 'mp4a', ...head, sub) });
  }
  // samples in half-second chunks, tracks interleaved
  const order = []; for (const t of tracks) { t.chunks = []; let c = null; t.s.forEach((s) => { if (!c || s.ts - c.ts > 5e5) { c = { t, ts: s.ts, n: 0, size: 0, parts: [] }; t.chunks.push(c); order.push(c); } c.n++; c.size += s.d.length; c.parts.push(s.d); }); } order.sort((a, b) => a.ts - b.ts || a.t.id - b.t.id);
  const ftyp = box('ftyp', str('isom'), u32(512), str('isomiso2avc1mp41'));
  const moov = (base) => {
    let o = base; for (const c of order) { c.at = o; o += c.size; } const total = Math.max(...tracks.map((t) => mdur(t.dur.reduce((a, b) => a + b, 0), t.ts) + (t.offset ?? 0)));
    return box('moov', full('mvhd', 0, 0, u32(0), u32(0), u32(1000), u32(total), u32(0x10000), u16(256), zero(10), MAT, zero(24), u32(tracks.length + 1)), ...tracks.map((t) => {
      const sum = t.dur.reduce((a, b) => a + b, 0), v = t.kind === 'vide', ms = mdur(sum, t.ts), stts = runs(t.dur), stsc = []; t.chunks.forEach((c, i) => { if (!i || c.n !== t.chunks[i - 1].n) stsc.push([i + 1, c.n, 1]); });
      return box('trak', full('tkhd', 0, 3, u32(0), u32(0), u32(t.id), u32(0), u32(ms + (t.offset ?? 0)), zero(8), u16(0), u16(0), u16(v ? 0 : 256), u16(0), MAT, u32(v ? width * 65536 : 0), u32(v ? height * 65536 : 0)),
        t.offset > 0 ? box('edts', full('elst', 0, 0, u32(2), u32(t.offset), u32(0xffffffff), u32(0x10000), u32(ms), u32(0), u32(0x10000))) : [],
        box('mdia', full('mdhd', 0, 0, u32(0), u32(0), u32(t.ts), u32(sum), u16(0x55c4), u16(0)), full('hdlr', 0, 0, u32(0), str(t.kind), zero(12), str(v ? 'Video' : 'Sound'), [0]),
          box('minf', v ? full('vmhd', 0, 1, zero(8)) : full('smhd', 0, 0, zero(4)), box('dinf', full('dref', 0, 0, u32(1), full('url ', 0, 1))),
            box('stbl', full('stsd', 0, 0, u32(1), t.entry), full('stts', 0, 0, u32(stts.length), stts.flatMap(([n, d]) => [...u32(n), ...u32(d)])), t.sync ? full('stss', 0, 0, u32(t.sync.length), t.sync.flatMap(u32)) : [], full('stsc', 0, 0, u32(stsc.length), stsc.flatMap((e) => e.flatMap(u32))), full('stsz', 0, 0, u32(0), u32(t.s.length), t.s.flatMap((s) => u32(s.d.length))), full('stco', 0, 0, u32(t.chunks.length), t.chunks.flatMap((c) => u32(c.at)))))));
    }));
  };
  const size = order.reduce((s, c) => s + c.size, 0), m0 = moov(0), m = moov(ftyp.length + m0.length + 8), out = new Uint8Array(ftyp.length + m.length + 8 + size); out.set(ftyp, 0); out.set(m, ftyp.length); let o = ftyp.length + m.length; out.set([...u32(size + 8), ...str('mdat')], o); o += 8;
  for (const c of order) for (const p of c.parts) { out.set(p, o); o += p.length; } return out;
}
