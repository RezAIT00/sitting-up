// The phone's screen: Aunt Ruth's thread on a plain canvas, 590 x 1280. An invented phone, dark mode, battery running down.
import { HISTORY, WHEN } from './messages.js';
const F = (w, s) => `${w} ${s}px Aileron, "Helvetica Neue", Arial, sans-serif`;
const real = new Set(HISTORY);   // everything the game adds later comes from something that only says it is Ruth

function wrap(g, text, max) {
  const out = []; let line = '';
  for (const w of text.split(' ')) { const t = line ? line + ' ' + w : w; if (g.measureText(t).width > max && line) { out.push(line); line = w; } else line = t; }
  if (line) out.push(line); return out;
}
export function drawPhone(canvas, { messages = [], time, battery, scroll = 0, typing = false, brightness = 1 } = {}) {
  messages = messages.map((m) => (m.time || !WHEN[m.key] ? m : { ...m, time: WHEN[m.key][0] })); const w = WHEN[messages.at(-1)?.key] ?? WHEN.arrive; time ??= w[0].replace(/ .M/, ''); battery ??= w[1];
  if (canvas.width !== 590) { canvas.width = 590; canvas.height = 1280; }
  const g = canvas.getContext('2d'), W = 590, H = 1280, all = [...HISTORY, ...messages];
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#060607'; g.fillRect(0, 0, W, H); g.textBaseline = 'alphabetic';
  // the thread, laid out from the bottom up
  g.save(); g.beginPath(); g.rect(0, 196, W, H - 196 - 118); g.clip();
  let y = H - 150 + scroll; const LH = 46, PX = 25, PY = 21, MAX = 430;
  if (typing) { g.fillStyle = '#26262a'; g.beginPath(); g.roundRect(26, y - 62, 104, 62, 30); g.fill(); for (let i = 0; i < 3; i++) { g.fillStyle = `rgba(200,200,206,${.35 + .4 * ((i + Math.floor(typing)) % 3 === 0)})`; g.beginPath(); g.arc(56 + i * 22, y - 31, 6.5, 0, 7); g.fill(); } y -= 80; }
  for (let i = all.length - 1; i >= 0 && y > 120; i--) {
    const m = all[i], next = all[i + 1], prev = all[i - 1]; g.font = F(400, 37); const lines = wrap(g, m.text.replace(/'/g, '’'), MAX), w = Math.max(...lines.map((l) => g.measureText(l).width)) + PX * 2, h = lines.length * LH + PY * 2 - 6;
    const fake = !m.me && (m.fake ?? !real.has(m)), last = !next || !!next.me !== !!m.me || next.day || next.time !== m.time;
    const x = m.me ? W - 24 - w : 24, top = y - h; g.fillStyle = m.me ? '#2f5d50' : '#26262a'; const R = 31, r = [R, R, R, R];
    if (last) r[m.me ? 2 : fake ? 2 : 3] = 7;                     // the little corner sits on the wrong side for her
    g.beginPath(); g.roundRect(x, top, w, h, r); g.fill();
    g.fillStyle = m.me ? '#eef4f0' : '#ececee'; lines.forEach((l, k) => g.fillText(l, x + PX, top + PY + 33 + k * LH)); y = top - (prev && !!prev.me === !!m.me && !m.day ? 9 : 22);
    if (m.time && (!prev || prev.time !== m.time || m.day)) { g.font = F(400, 25); g.fillStyle = '#85858b'; const s = m.day ? `${m.day}  ${m.time}` : m.time; g.textAlign = 'center'; g.fillText(s, W / 2, y - 6); g.textAlign = 'left'; y -= m.day ? 54 : 46; }
  }
  g.restore();
  // header
  g.fillStyle = '#0c0c0e'; g.fillRect(0, 0, W, 196); g.fillStyle = '#1e1e21'; g.fillRect(0, 195, W, 1);
  g.fillStyle = '#f1f1f3'; g.font = F(600, 30); g.fillText(time, 46, 54);
  const bx = W - 92; g.strokeStyle = '#8d8d92'; g.lineWidth = 2; g.beginPath(); g.roundRect(bx, 32, 44, 22, 6); g.stroke(); g.fillStyle = '#8d8d92'; g.beginPath(); g.roundRect(bx + 47, 39, 4, 8, 2); g.fill(); g.fillStyle = battery < .2 ? '#d8574a' : '#e9e9ec'; g.beginPath(); g.roundRect(bx + 3.5, 35.5, Math.max(4, 37 * battery), 15, 3); g.fill();
  for (let i = 0; i < 4; i++) { g.fillStyle = i < 1 ? '#e9e9ec' : '#3b3b40'; g.beginPath(); g.roundRect(bx - 50 + i * 9, 48 - i * 5, 6, 6 + i * 5, 1.5); g.fill(); }
  g.strokeStyle = '#8fb8a8'; g.lineWidth = 4; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(42, 112); g.lineTo(28, 127); g.lineTo(42, 142); g.stroke();
  const wrong = messages.some((m) => !m.me && (m.fake ?? true));   // the letter on her picture turns round, too
  g.fillStyle = '#5b4a53'; g.beginPath(); g.arc(98, 127, 33, 0, 7); g.fill(); g.save(); g.translate(98, 127); if (wrong) g.scale(-1, 1); g.fillStyle = '#efe6ea'; g.font = F(600, 32); g.textAlign = 'center'; g.fillText('R', 0, 11.5); g.restore();
  g.fillStyle = '#f1f1f3'; g.font = F(600, 35); g.fillText('Aunt Ruth', 150, 125); g.fillStyle = '#85858b'; g.font = F(400, 25); g.fillText('mobile', 150, 158);
  // the line you never write in
  g.fillStyle = '#0c0c0e'; g.fillRect(0, H - 118, W, 118); g.strokeStyle = '#303035'; g.lineWidth = 2; g.beginPath(); g.roundRect(24, H - 100, W - 48, 58, 29); g.stroke(); g.fillStyle = '#6c6c72'; g.font = F(400, 30); g.fillText('Message', 50, H - 62);
  g.fillStyle = '#77777c'; g.beginPath(); g.roundRect(W / 2 - 88, H - 20, 176, 6, 3); g.fill();
  if (brightness < 1) { g.fillStyle = `rgba(0,0,0,${1 - brightness})`; g.fillRect(0, 0, W, H); }
}
