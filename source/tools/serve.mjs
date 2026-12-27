#!/usr/bin/env node
// Plain static server for the project folder. No GPU, may run outside the queue.
//   node tools/serve.mjs [--port 8147] [--root D:/demos/sitting-up]
// The game: http://127.0.0.1:8147/game/     test pages: http://127.0.0.1:8147/<path in the project>
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.wasm': 'application/wasm', '.map': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.svg': 'image/svg+xml', '.ico': 'image/x-icon',
  '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream', '.ktx2': 'image/ktx2', '.hdr': 'application/octet-stream', '.exr': 'application/octet-stream',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.opus': 'audio/ogg', '.wav': 'audio/wav', '.m4a': 'audio/mp4', '.mp4': 'video/mp4', '.webm': 'video/webm', '.txt': 'text/plain; charset=utf-8', '.md': 'text/plain; charset=utf-8',
};

export function startServer({ root = ROOT, port = 0, onMissing } = {}) {
  const server = http.createServer((req, res) => {
    let p;
    try { p = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch { res.writeHead(400).end(); return; }
    let file = path.normalize(path.join(root, p));
    if (file !== root && !file.startsWith(root + path.sep)) { res.writeHead(403).end(); return; }
    let st;
    try { st = fs.statSync(file); if (st.isDirectory()) { if (!p.endsWith('/')) { res.writeHead(302, { location: p + '/' }).end(); return; } file = path.join(file, 'index.html'); st = fs.statSync(file); } }
    catch { if (p === '/favicon.ico') { res.writeHead(204).end(); return; } onMissing?.(p); res.writeHead(404, { 'content-type': 'text/plain' }).end('missing: ' + p); return; }
    const etag = `"${st.mtimeMs.toString(36)}-${st.size.toString(36)}"`;
    const h = { 'content-type': MIME[path.extname(file).toLowerCase()] ?? 'application/octet-stream', 'cache-control': 'no-cache', etag, 'accept-ranges': 'bytes' };
    if (req.headers['if-none-match'] === etag) { res.writeHead(304, h).end(); return; }
    const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range ?? '');
    let a = 0, b = st.size - 1, code = 200;
    if (m && (m[1] || m[2])) {
      if (m[1]) { a = +m[1]; if (m[2]) b = Math.min(+m[2], b); } else a = Math.max(0, st.size - +m[2]);
      if (a > b) { res.writeHead(416, { 'content-range': `bytes */${st.size}` }).end(); return; }
      code = 206; h['content-range'] = `bytes ${a}-${b}/${st.size}`;
    }
    h['content-length'] = st.size ? b - a + 1 : 0;
    res.writeHead(code, h);
    if (req.method === 'HEAD' || !st.size) { res.end(); return; }
    fs.createReadStream(file, { start: a, end: b }).on('error', () => res.destroy()).pipe(res);
  });
  return new Promise((ok, no) => { server.once('error', no); server.listen(port, '127.0.0.1', () => ok({ server, port: server.address().port, url: `http://127.0.0.1:${server.address().port}` })); });
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : d; };
  const s = await startServer({ root: path.resolve(arg('root', ROOT)), port: +arg('port', 8147), onMissing: (p) => console.log('404', p) });
  console.log(`${s.url}/game/   (Ctrl+C stops it)`);
}
