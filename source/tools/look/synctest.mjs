// CHECK: does the clip recorder keep picture and sound together? White flash and click in the same instant, five times, through the recorder of worker.mjs.
//   node tools/look/synctest.mjs            processor only (no graphics card), prints the offset
import { chromium } from 'playwright-core'; import fs from 'node:fs'; import path from 'node:path'; import { spawnSync } from 'node:child_process'; import { ROOT } from '../serve.mjs';
const src = fs.readFileSync(path.join(ROOT, 'tools/look/worker.mjs'), 'utf8'), a = src.indexOf('function inPage('), code = src.slice(a, src.indexOf('\n}\n', a) + 2);
const out = path.join(ROOT, 'tmp/check/synctest.mp4'), b = await chromium.launch({ channel: 'msedge', headless: true, args: ['--disable-gpu', '--autoplay-policy=no-user-gesture-required', '--mute-audio'] });
try {
  const p = await b.newPage({ viewport: { width: 640, height: 360 } }); await p.route('**/*', (r) => r.fulfill({ contentType: 'text/html', body: '<canvas width=640 height=360></canvas>' }));
  await p.addInitScript(`${code}; inPage(false)`); await p.goto('http://localhost/'); await p.evaluate(async () => {
    const c = document.querySelector('canvas').getContext('2d'), ac = new AudioContext(), g = ac.createGain(); g.gain.value = 0; const o = ac.createOscillator(); o.frequency.value = 900; o.connect(g); g.connect(ac.destination); o.start(); await ac.resume();
    let until = 0; const draw = (t) => { c.fillStyle = t < until ? '#fff' : `rgb(${10 + (t >> 4) % 6},8,8)`; c.fillRect(0, 0, 640, 360); requestAnimationFrame(draw); }; requestAnimationFrame(draw);
    window.hit = () => { until = performance.now() + 200; g.gain.setValueAtTime(.7, ac.currentTime); g.gain.setValueAtTime(0, ac.currentTime + .2); }; window.lat = () => [ac.baseLatency, ac.outputLatency]; });
  const r = await p.evaluate(() => window.__look.record({ seconds: 8, fps: 60, mbps: 6, act: 'for (let i = 0; i < 5; i++) setTimeout(hit, 1000 + i * 1300)' })); fs.writeFileSync(out, Buffer.from(r.b64, 'base64'));
  console.log(`recorded ${r.ext}, sound ${r.sound}, median frame ${r.medianMs} ms, worst ${r.worstMs} ms, sound latency`, (await p.evaluate(() => lat())).map((x) => Math.round(x * 1000) + ' ms').join(' / '));
} finally { await b.close(); }
console.log(spawnSync('python', [path.join(ROOT, 'tools/look/sync.py'), out], { encoding: 'utf8' }).stdout);
