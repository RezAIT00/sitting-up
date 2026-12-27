// The key that keeps the last 20 seconds. Picture and sound are encoded all the time by the graphics card into a ring
// in memory; on the key press the last 20 seconds are written into an MP4 and downloaded. Nothing leaves the computer.
import { writeMp4 } from './mp4.js';
const KEEP = 20;
// the file is called after what was in it: the last scare of these 20 seconds, else the chapter. "Sitting Up - she sits up - 23.14.05.mp4"
const SCENE = { bed_sits_up: 'she sits up', bath_face: 'the face in the bath', stairs_mirror: 'the stairs in the mirror', mirror_finale: 'the last mirror', caught: 'caught', vanity: 'the vanity', feet: 'her feet', sheet_over: 'under the sheet', kitchen_chair: 'the chair in the kitchen', sheet_hand: 'her hand' };
const HOUR = ['the house', 'the clocks', 'the mirrors', 'the pennies', 'she is up', 'the pictures', 'the message', 'till it is light'];
let lastScare = null;
const clipName = (ctx, d) => { const s = lastScare && performance.now() - lastScare.at < KEEP * 1000 ? SCENE[lastScare.id] ?? String(lastScare.id).replace(/_/g, ' ') : ctx.flags?.walk ? 'walking the house' : HOUR[parseInt(ctx.story?.state?.chapter ?? 0)] ?? 'the house', n = (v) => String(v).padStart(2, '0'); return `Sitting Up - ${s} - ${n(d.getHours())}.${n(d.getMinutes())}.${n(d.getSeconds())}.mp4`; };

export function makeClip(ctx, note, blocked) {
  ctx.events?.on('scare', (e) => { if (e?.id && e.phase !== 'end') lastScare = { id: e.id, at: performance.now() }; });
  const V = [], A = []; let venc = null, aenc = null, vcfg = null, acfg = null, scratch = null, g = null, state = 'off', t0 = 0, lastFrame = -1, lastKey = -1e9, W = 0, H = 0, reader = null, a0 = null, fps = 60, busy = false, audioTries = 0, hold = false;
  const canvas = () => ctx.engine?.renderer?.domElement ?? document.querySelector('canvas');
  const drop = () => { const end = V.length ? V.at(-1).ts : 0; let cut = 0; for (let i = 0; i < V.length; i++) if (V[i].key && end - V[i].ts > (KEEP + .1) * 1e6) cut = i; if (cut) V.splice(0, cut); const s = V[0]?.ts ?? 0; let n = 0; while (n < A.length && A[n].ts < s - 1e5) n++; if (n) A.splice(0, n); };
  async function start() {
    state = 'starting';
    try {
      if (!globalThis.VideoEncoder) throw new Error('no VideoEncoder'); const c = canvas(); if (!c?.width) { state = 'off'; return; }
      const k = Math.min(1, 1080 / c.height); W = Math.round(c.width * k / 2) * 2; H = Math.round(c.height * k / 2) * 2; const base = { width: W, height: H, bitrate: 16e6, framerate: 60, latencyMode: 'realtime', avc: { format: 'avc' } }; let cfg = null;
      for (const codec of ['avc1.64002a', 'avc1.4d002a', 'avc1.42002a']) for (const hardwareAcceleration of ['prefer-hardware', 'no-preference']) { if (cfg) continue; const q = { ...base, codec, hardwareAcceleration }; if ((await VideoEncoder.isConfigSupported(q).catch(() => null))?.supported) cfg = q; }
      if (!cfg) throw new Error('no H.264 encoder'); scratch = new OffscreenCanvas(W, H); g = scratch.getContext('2d', { alpha: false, desynchronized: true });
      venc = new VideoEncoder({ output(ch, m) { if (m?.decoderConfig?.description) vcfg = { codec: m.decoderConfig.codec, avcC: new Uint8Array(m.decoderConfig.description.slice?.(0) ?? m.decoderConfig.description) }; const d = new Uint8Array(ch.byteLength); ch.copyTo(d); V.push({ ts: ch.timestamp, key: ch.type === 'key', d }); if (ch.type === 'key') drop(); }, error(e) { console.warn('clip: ' + e.message); state = 'broken'; } });
      venc.configure(cfg); V.length = A.length = 0; t0 = performance.now(); lastFrame = -1; lastKey = -1e9; state = 'on';
    } catch (e) { state = 'broken'; console.info('clip: not available here (' + e.message + ')'); }
  }
  // Sound and picture share one clock, t0, which stands still while a menu is open: a pause is not in the clip. The encoder squeezes every gap out of the
  // sound, so its place is counted here (E = what it was fed) and put right with silence, or by leaving some out, whenever the sound stopped or started.
  async function startAudio() {
    audioTries++; const st = ctx.audio?.stream, tr = st?.getAudioTracks?.()[0]; if (!tr || !globalThis.MediaStreamTrackProcessor || !globalThis.AudioEncoder) return;
    try {
      reader = new MediaStreamTrackProcessor({ track: tr.clone() }).readable.getReader(); let cfgd = false, first = null, fed = 0, rate = 48000, chans = 2, stamp = null, check = 0, lag = 1e15, skip = 0, n = 0; a0 = null;
      const E = () => first + fed * 1e6 / rate, look = () => { check = 10; lag = 1e15; };
      const silence = async (us) => { if (us > 21e6) { await aenc.flush().catch(() => {}); A.length = 0; a0 += us - 21e6; us = 21e6; } for (let left = Math.round(us * rate / 1e6); left > 0;) { const k = Math.min(left, rate), q = new AudioData({ format: 'f32-planar', sampleRate: rate, numberOfFrames: k, numberOfChannels: chans, timestamp: Math.round(E()), data: new Float32Array(k * chans) }); aenc.encode(q); q.close(); fed += k; left -= k; } };
      for (;;) {
        const { value: d, done } = await reader.read(); if (done) break;
        if (!cfgd) { cfgd = true; rate = d.sampleRate; chans = d.numberOfChannels; const q = { codec: 'mp4a.40.2', sampleRate: rate, numberOfChannels: chans, bitrate: 192000 }; if (!(await AudioEncoder.isConfigSupported(q)).supported) q.codec = 'opus'; aenc = new AudioEncoder({ output(ch, m) { if (m?.decoderConfig) acfg = { codec: q.codec, rate: q.sampleRate, channels: q.numberOfChannels, desc: m.decoderConfig.description ? new Uint8Array(m.decoderConfig.description.slice?.(0) ?? m.decoderConfig.description) : null }; const b = new Uint8Array(ch.byteLength); ch.copyTo(b); A.push({ ts: ch.timestamp + a0, dur: ch.duration, d: b }); }, error(e) { console.warn('clip sound: ' + e.message); aenc = null; } }); aenc.configure(q); }
        if (!aenc || state !== 'on' || hold || blocked()) { if (state !== 'on') a0 = null; stamp = null; d.close(); continue; }
        const wall = (performance.now() - t0) * 1000 - d.duration; first ??= d.timestamp; if (a0 == null) { a0 = wall - E(); look(); }
        if (stamp == null || Math.abs(d.timestamp - stamp) > 6e4) { look(); stamp = d.timestamp; } stamp += d.duration; if (++n % 3000 === 0 && !check) look();
        if (check) { lag = Math.min(lag, wall - a0 - E()); if (--check === 0) { if (lag > 4e4) await silence(lag); else if (lag < -4e4) skip = -lag; } }
        if (skip > 0) skip -= d.duration; else if (aenc.encodeQueueSize < 40) { aenc.encode(d); fed += d.numberOfFrames; } else look(); d.close();
      }
    } catch (e) { console.info('clip sound: ' + e.message); reader = null; }
  }
  return {
    get state() { return state; }, get seconds() { return V.length ? (V.at(-1).ts - V[0].ts) / 1e6 : 0; }, get bytes() { return V.reduce((s, v) => s + v.d.length, 0); },
    // called after the picture of this frame was drawn (ui runs last before engine.render, so this takes the previous one)
    update() {
      if (ctx.flags?.look && !ctx.flags.clip || ctx.flags?.sim || ctx.settings.get('quality') === 'low' || state === 'broken') return; if (state === 'off') { if (ctx.game?.running ?? !blocked()) start(); return; } if (state !== 'on') return;
      if (!reader && audioTries < 400 && ctx.audio?.stream) startAudio();
    },
    // ENGINE or GAME calls this right after render(): the canvas still holds the picture
    frame() {
      if (state !== 'on') return; if (blocked()) { hold = true; return; } if (hold) { hold = false; if (lastFrame >= 0) t0 = performance.now() - lastFrame - 1000 / fps; } const now = performance.now() - t0; if (now - lastFrame < 1000 / fps * .8) return; if (venc.encodeQueueSize > 4) return; const c = canvas(); lastFrame = now;
      try { g.drawImage(c, 0, 0, W, H); const f = new VideoFrame(scratch, { timestamp: Math.round(now * 1000) }), key = now - lastKey > 1000; if (key) lastKey = now; venc.encode(f, { keyFrame: key }); f.close(); } catch (e) { state = 'broken'; console.info('clip: ' + e.message); }
    },
    async blob() { if (state !== 'on') return null; await venc.flush(); if (aenc) await aenc.flush().catch(() => {}); drop(); lastKey = -1e9; if (V.length < 2 || !vcfg) return null; const s = V[0].ts; return new Blob([writeMp4({ width: W, height: H, avcC: vcfg.avcC, video: V.map((v) => ({ ...v, ts: v.ts - s })), audio: acfg && A.length ? { ...acfg, samples: A.filter((a) => a.ts >= s).map((a) => ({ ...a, ts: a.ts - s })) } : null })], { type: 'video/mp4' }); },
    async save() {
      if (busy) return; busy = true;
      try { const b = await this.blob(); if (!b) { note(state === 'broken' ? 'This browser can’t keep videos' : 'Nothing to keep yet'); return; } const a = document.createElement('a'), d = new Date(); a.href = URL.createObjectURL(b); a.download = clipName(ctx, d); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); note('The last 20 seconds are in your downloads'); return b; }
      catch (e) { console.warn('clip: ' + e.message); note('That one didn’t work'); } finally { busy = false; }
    },
  };
}
