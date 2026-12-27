// CHECK: runs a page WITHOUT WebGL and without the graphics card (sound tests, tables, 2D), outside the queue. One small browser, closes itself after at most 100 s.
//   node tools/nogpu.mjs --page downloads/SOUND/stage.html?print=1 --js "window.printMix()" [--after "window.result"] [--out downloads/SOUND/print.png] [--size 640x360] [--seconds 0]
// Waits for window.__ready (if the page has one) and for whatever --js returns, then --seconds, then prints --after (or what --js returned) as JSON. A page that needs WebGL fails here: use look.mjs.
import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { chromium } from 'playwright-core'; import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), A = process.argv, arg = (k, d) => (A.includes('--' + k) ? A[A.indexOf('--' + k) + 1] : d); if (!arg('page')) { console.log('--page is missing'); process.exit(2); }
const srv = await startServer({ port: 0 }), port = srv.port ?? srv.server.address().port, [width, height] = arg('size', '640x360').split('x').map(Number), log = [];
const b = await chromium.launch({ channel: 'msedge', headless: true, args: ['--disable-gpu', '--disable-webgl', '--disable-3d-apis', '--disable-software-rasterizer', '--autoplay-policy=no-user-gesture-required', '--disable-background-timer-throttling', '--mute-audio'] });
const stop = async (code) => { await b.close().catch(() => {}); srv.server.close(); process.exit(code); }; setTimeout(() => { console.log('GAVE UP after 100 s', log.slice(0, 8)); stop(1); }, 100000).unref();
try {
  const p = await b.newPage({ viewport: { width, height } }); p.on('console', (m) => log.push(`${m.type()}: ${m.text()}`)); p.on('pageerror', (e) => log.push('EXCEPTION ' + e)); p.on('response', (r) => r.status() >= 400 && log.push(r.status() + ' ' + r.url()));
  await p.goto(`http://127.0.0.1:${port}/${arg('page').replace(/^\//, '')}`); await p.evaluate(async () => { for (let i = 0; i < 40 && !window.__ready; i++) await new Promise((r) => setTimeout(r, 50)); await window.__ready; });
  const run = (s) => p.evaluate((code) => (0, eval)(code), s); let v = arg('js') ? await run(arg('js')) : undefined; await p.waitForTimeout(+arg('seconds', 0) * 1000); if (arg('after')) v = await run(arg('after'));
  if (v !== undefined) console.log(typeof v === 'string' ? v : JSON.stringify(v)); if (arg('out')) { await p.screenshot({ path: path.resolve(arg('out')) }); console.log('picture', arg('out')); }
  for (const l of log.slice(0, 12)) console.log('  ', l.slice(0, 300)); await stop(0);
} catch (e) { console.log('FAILED', String(e).slice(0, 600)); for (const l of log.slice(0, 12)) console.log('  ', l.slice(0, 300)); await stop(1); }
