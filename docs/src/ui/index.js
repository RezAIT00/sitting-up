// CHECK owns this file. It becomes ctx.ui. Functions: see src/CONTRACT.md section 4.
import { makeMenu, penny } from './menu.js';
import { drawPhone } from './phone.js';

import { makeClip } from './clip.js';
import { makeBackdrop } from './backdrop.js';
import { makeCaptions } from './captions.js';

const KEY = { KeyW: 'W', KeyA: 'A', KeyS: 'S', KeyD: 'D', Mouse0: 'left mouse button', Mouse1: 'middle mouse button', Mouse2: 'right mouse button', ShiftLeft: 'Shift', ShiftRight: 'right Shift', ControlLeft: 'Ctrl', ControlRight: 'right Ctrl', AltLeft: 'Alt', AltRight: 'right Alt', Space: 'Space', Escape: 'Esc', ArrowUp: 'Up', ArrowDown: 'Down', ArrowLeft: 'Left', ArrowRight: 'Right', Backquote: 'the key left of 1', Minus: 'Minus', Equal: 'Equals', Comma: 'Comma', Period: 'Period', Slash: 'Slash', Semicolon: 'Semicolon', Quote: 'Quote', BracketLeft: 'Left bracket', BracketRight: 'Right bracket', Backslash: 'Backslash' };
export const keyName = (c) => KEY[c] ?? String(c ?? '').replace(/^Key|^Digit/, '').replace(/^Numpad/, 'Numpad ') ?? '';

export async function init(ctx) {
  if (typeof document === 'undefined' || ctx.flags?.sim) return null;
  const el = (cls, html = '', parent = root) => { const d = document.createElement('div'); d.className = cls; d.innerHTML = html; parent?.append(d); return d; };
  const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = new URL('./style.css', import.meta.url).href;
  const cssIn = new Promise((r) => { css.onload = r; css.onerror = r; }); document.head.append(css);
  const root = document.createElement('div'); root.id = 'ui'; root.dataset.ui = ''; root.style.visibility = 'hidden';
  const fadeEl = el('fade'), dotEl = el('dot', '<svg viewBox="-20 -20 40 40"><circle r="13" pathLength="1" stroke-dasharray="0 1"/></svg><i></i><span></span>'), subEl = el('sub'), hintEl = el('hint');
  const loadEl = el('page full load', '<p><span>In some families somebody has to sit up with the dead through the first night.</span><span>Tonight it is you.</span></p><svg viewBox="-12 -12 24 24"><circle r="11" stroke-width=".8" opacity=".55"/><path d="M0-9.4V-8M9.4 0H8M0 9.4V8M-9.4 0H-8" stroke-width=".8" opacity=".7"/><path class="h" d="M0 0V-5.2" stroke-width="1.25"/><path class="m" d="M0 0V-8" stroke-width=".85"/></svg>');
  const warnEl = el('page full warn live'), endEl = el('page full end');
  document.body.append(root);
  await Promise.race([cssIn.then(() => Promise.all([document.fonts.load('20px Medio'), document.fonts.load('20px Aileron'), document.fonts.load('600 20px Aileron'), document.fonts.load('300 20px Aileron')])), new Promise((r) => setTimeout(r, 4000))]);
  root.style.visibility = '';

  // ---- last used input decides which keys we name
  let pad = false; const onPad = (v) => { if (pad !== v) { pad = v; if (hintNow) showHint(hintNow, true); } };
  addEventListener('keydown', () => onPad(false), true); addEventListener('mousemove', (e) => { if (Math.abs(e.movementX) + Math.abs(e.movementY) > 6) onPad(false); }, true);
  const padState = { b: [], t: 0, axis: 0 };
  const pollPad = () => { const g = [...(navigator.getGamepads?.() ?? [])].find(Boolean); if (!g || ctx.settings.get('gamepad') === false) return null; const b = g.buttons.map((x) => x.pressed), hit = b.map((x, i) => x && !padState.b[i]); padState.b = b; if (b.some(Boolean) || g.axes.some((a) => Math.abs(a) > .5)) onPad(true); const y = b[12] ? -1 : b[13] ? 1 : Math.abs(g.axes[1]) > .6 ? Math.sign(g.axes[1]) : 0, x = b[14] ? -1 : b[15] ? 1 : Math.abs(g.axes[0]) > .6 ? Math.sign(g.axes[0]) : 0, now = performance.now(); let dx = 0, dy = 0; if (x || y) { if (now > padState.t) { dx = x; dy = y; padState.t = now + (padState.axis ? 120 : 360); padState.axis = 1; } } else { padState.t = 0; padState.axis = 0; } return { a: hit[0], b: hit[1], start: hit[9], any: hit.some(Boolean), dx, dy }; };
  const bind = (a) => { const b = ctx.settings.get('bindings')?.[a]; return keyName(Array.isArray(b) ? b[0] : b); };

  // ---- fade: real time, so a scene can never hang on it, but it waits while the game is paused
  const F = { v: 0, from: 0, to: 0, t: 0, len: 0, done: null };
  function fade(to, seconds = 0, colour = '#000') {
    F.done?.(); fadeEl.style.background = typeof colour === 'number' ? '#' + colour.toString(16).padStart(6, '0') : colour; F.from = F.v; F.to = Math.min(1, Math.max(0, to)); F.t = 0; F.len = Math.max(0, seconds);
    if (!F.len) { F.v = F.to; fadeEl.style.opacity = F.v; return Promise.resolve(); } return new Promise((r) => { F.done = () => { F.done = null; r(); }; });
  }

  // ---- dot
  const D = { key: '', ring: dotEl.querySelector('circle'), svg: dotEl.querySelector('svg'), word: dotEl.querySelector('span'), hold: -1 };
  function dot(s) {
    if (!s) { if (D.key) { D.key = ''; dotEl.className = 'dot'; } return; }
    const key = `${s.word ?? ''}|${!!s.hot}`; if (key !== D.key) { D.key = key; dotEl.className = `dot on${s.hot ? ' hot' : ''}`; D.word.textContent = s.word ?? ''; }
    const h = Math.min(1, Math.max(0, s.hold ?? 0)); if (h !== D.hold) { D.hold = h; D.ring.setAttribute('stroke-dasharray', `${h} 1`); D.svg.style.opacity = h > .002 ? 1 : 0; }
  }

  // ---- subtitles. who = '' or null for sounds, a name for voices
  let subUntil = 0;
  function subtitle(text, { who, seconds } = {}) {
    if (!text || ctx.settings.get('subtitles') === false) { subEl.classList.remove('on'); subUntil = 0; return; }
    subEl.textContent = ''; if (who) { const b = document.createElement('b'); b.textContent = who === who.toUpperCase() ? who.toLowerCase().replace(/(^|\s)\S/g, (c) => c.toUpperCase()) : who; subEl.append(b); } subEl.append(document.createTextNode(text)); subEl.classList.add('on'); subUntil = clock + (seconds ?? Math.max(1.6, .9 + text.length * .055));
  }

  // ---- one quiet line, each only once
  const HINT = {
    move: () => pad ? 'Left stick to walk, right stick to look' : `<em>${bind('forward')} ${bind('left')} ${bind('back')} ${bind('right')}</em> to walk, <em>${bind('run')}</em> to hurry`,
    use: () => pad ? 'Hold <em>A</em>' : `Hold <em>${bind('use')}</em> or the left mouse button`,
    door: () => pad ? '<em>A</em> opens a door. Hold it and pull with the right stick to open it quietly' : `<em>${bind('use')}</em> opens a door. Hold it and pull with the mouse to open it quietly`,
    torch: () => pad ? '<em>X</em> for the flashlight' : `<em>${bind('light')}</em> for the flashlight`,
    card: () => pad ? '<em>Y</em> to read her card' : `<em>${bind('card')}</em> to read her card`,
    phone: () => pad ? '<em>B</em> for your phone' : `<em>${bind('phone')}</em> for your phone`,
    clip: () => `<em>${bind('clip')}</em> keeps the last 20 seconds as a video`,
  };
  let hintNow = null, hintUntil = 0, said = new Set(); const hintQueue = [];
  function showHint(id, again) { const h = HINT[id]; hintNow = id; hintEl.innerHTML = h ? h() : id; hintEl.classList.add('on'); if (!again) hintUntil = clock + 6; }
  function hint(id) { if (!id) { hintUntil = 0; return; } if (HINT[id]) { if (said.has(id)) return; said.add(id); } if (hintNow) hintQueue.push(id); else showHint(id); }
  const note = (text, seconds = 4) => { hintNow = 'note'; hintEl.textContent = text; hintEl.classList.add('on'); hintUntil = clock + seconds; };

  // ---- loading: a clock whose hand goes round once and stops
  const L = { lines: [...loadEl.querySelectorAll('span')], m: loadEl.querySelector('.m'), h: loadEl.querySelector('.h'), shown: 0, target: null, since: 0 };
  function loading(v) {
    if (v == null) { if (L.target != null) { L.target = null; loadEl.classList.remove('on'); } return; }
    if (L.target == null) { L.since = clock; L.shown = 0; loadEl.classList.add('on'); L.lines.forEach((l) => l.classList.remove('on')); } L.target = Math.min(1, Math.max(0, v));
  }

  // ---- first launch
  function warning() {
    return new Promise((res) => {
      const red = () => !!ctx.settings.get('reducedFlashing');
      const draw = () => { warnEl.querySelectorAll('.opt').forEach((o, i) => o.classList.toggle('is', (i === 1) === red())); };
      warnEl.innerHTML = `<div class="c"><h2>Put your headphones on.<br>Turn off the light.</h2><p>This game has sudden, loud noises and flashing light. If flashing light can hurt you, choose reduced flashing. It is still frightening.</p><div class="r row" style="display:flex;gap:1.6em;cursor:pointer"><span class="opt">Flashing as it is${pencil(1)}</span><span class="opt">Reduced flashing${pencil(2)}</span></div></div><div class="go"></div>`;
      const go = warnEl.querySelector('.go'); go.textContent = pad ? 'Press A' : 'Press Enter, or click here'; go.style.cursor = 'pointer'; draw(); warnEl.classList.add('on'); setTimeout(() => go.classList.add('on'), 1400); const t0 = performance.now(); let over = false;
      const set = (v) => { ctx.settings.set('reducedFlashing', v); draw(); };
      const end = () => { if (over || performance.now() - t0 < 500) return; over = true; removeEventListener('keydown', key, true); warnEl.classList.remove('on'); modal = null; ctx.settings.set('seenWarning', true); res(); };
      const key = (e) => { if (/Arrow(Left|Right)|Key[AD]/.test(e.code)) set(!red()); else if (/Enter|Space|Escape|KeyE/.test(e.code)) end(); else return; e.preventDefault(); e.stopImmediatePropagation(); };
      warnEl.querySelectorAll('.opt').forEach((o, i) => (o.onclick = () => set(i === 1))); go.onclick = end; addEventListener('keydown', key, true); modal = { pad(p) { if (p.dx) set(!red()); if (p.a || p.start) end(); } };
    });
  }

  // ---- a browser gives the mouse back only after a click, and not within a good second after Esc. Without it the keys are dead, so the night waits.
  const grabEl = el('page full grab live', '<p>Click to go on</p>'); let grab = false, lost = 0, tries = 0;
  const wantsMouse = () => !!ctx.canvas && !ctx.flags?.auto && !ctx.flags?.look && !pad && ctx.input && 'locked' in ctx.input;
  function askClick() { if (grab) return; grab = true; menu.show(null); ctx.game?.pause?.(true); menu.show(null); grabEl.firstChild.textContent = tries > 3 ? 'The browser keeps the mouse. Open the game in its own window' : 'Click to go on'; grabEl.classList.add('on'); }
  function gotClick() { if (!grab) return; grab = false; tries++; lost = 0; grabEl.classList.remove('on'); ctx.game?.pause?.(false); }
  grabEl.onclick = gotClick; addEventListener('keydown', (e) => { if (!grab) return; if (/^(Enter|Space|KeyE)$/.test(e.code)) gotClick(); else if (e.code === 'Escape' && !e.repeat) { grab = false; grabEl.classList.remove('on'); menu.show('pause'); } else return; e.preventDefault(); e.stopImmediatePropagation(); }, true);

  // ---- title and endings
  const page = (html) => { endEl.innerHTML = html; endEl.classList.add('on'); return [...endEl.children]; };
  const pause = (s) => new Promise((r) => setTimeout(r, s * 1000));
  async function title(seconds = 5.5) { const [t] = page('<div class="t big">Sitting Up</div>'); await pause(.9); t.classList.add('on'); await pause(seconds); t.classList.remove('on'); await pause(1.9); endEl.classList.remove('on'); }
  const END = { sit: ['You sat with her till it was light.', 'It wasn’t her.'], show: ['You showed her herself.', 'Who let you in?'] };
  async function ending(id) {                                 // the title has already been shown
    const e = { ...ctx.settings.get('endings') }; if (!e[id]) { e[id] = true; ctx.settings.set('endings', e); } const l = END[id] ?? END.sit, big = 'width:1.5em;height:1.5em;margin:0 .35em;vertical-align:middle';
    const [a, b, c] = page(`<div class="t">${l[0]}</div><div class="t">${l[1]}</div><div class="t">${penny(1, big)}${penny(e.sit && e.show ? 1 : 0, big)}</div>`);
    await pause(.8); for (const [d, s] of [[a, 3.6], [b, 3.2], [c, 2.6]]) { d.classList.add('on'); await pause(s); d.classList.remove('on'); await pause(1.8); } endEl.classList.remove('on');
  }

  const ui = {
    root, dot, subtitle, fade, loading, warning, title, ending, hint, note, keyName: bind,
    phoneScreen(canvas, o = {}) { drawPhone(canvas, o); },
    get open() { return !!modal || menu.isOpen || grab; },          // true while a menu or note has the keyboard
    get usesPad() { return pad; },
    menu: (on) => menu.show(on ? 'main' : null), pause: (on) => menu.show(on ? 'pause' : null), settings: () => menu.show('settings'),
    reset() { dot(null); subtitle(null); hintNow && (hintUntil = 0); },
    update(dt) {
      const now = performance.now(), real = Math.min(.1, (now - last) / 1000); last = now; const still = menu.isOpen || grab; if (!still) clock += real;
      if (F.done && !still) { F.t += real; const u = Math.min(1, F.t / F.len); F.v = F.from + (F.to - F.from) * u; fadeEl.style.opacity = F.v; if (u >= 1) F.done(); }
      if (subUntil && clock > subUntil) { subUntil = 0; subEl.classList.remove('on'); }
      if (hintNow && clock > hintUntil) { hintEl.classList.remove('on'); hintNow = null; if (hintQueue.length) { const n = hintQueue.shift(); setTimeout(() => showHint(n), 1100); } }
      if (L.target != null) { L.shown += (L.target - L.shown) * Math.min(1, real * 5); const a = L.shown * 360; L.m.setAttribute('transform', `rotate(${a})`); L.h.setAttribute('transform', `rotate(${270 + a / 12})`); const s = clock - L.since; if (s > .5) L.lines[0].classList.add('on'); if (s > 3.4) L.lines[1].classList.add('on'); }
      if (!grab && !menu.isOpen && !modal && ctx.game?.running && !ctx.game.paused && ctx.story?.playing && !ctx.story.ended && wantsMouse()) { if (ctx.input.locked) { lost = 0; tries = 0; } else if ((lost += real) > .7) askClick(); } else lost = 0;
      const p = pollPad(); if (p && grab && (p.a || p.start)) gotClick(); else if (p) { if (modal) modal.pad(p); else if (menu.isOpen) menu.pad(p); }
      clip.update(real); if (!still) cap.update(real); back.update(real, menu.isOpen && menu.base === 'main' && !ctx.game?.running);
    },
  };
  let modal = null, clock = 0, last = performance.now();
  const menu = makeMenu(ctx, root, { bind, keyName, title, askClick, wantsMouse, get pad() { return pad; } });
  const clip = makeClip(ctx, note, () => menu.isOpen || grab); ui.clip = clip;
  const back = makeBackdrop(ctx), cap = makeCaptions(ctx, root); ui.backdrop = back; ui.captions = cap;
  // brightness of the player's own screen, in stops, on top of what the camera decides
  const bright = () => { const x = ctx.engine?.exposure; if (x) try { x.user = +(ctx.settings.get('brightness') ?? 0); } catch { /* older engine */ } }; bright(); ctx.events?.on('settings', ({ key }) => { if (key === 'brightness') bright(); });
  // the first key or click of the visit wakes the sound, so the clocks tick behind the menu
  const wake = () => { try { ctx.audio?.unlock?.(); } catch { /* later */ } }; for (const e of ['keydown', 'pointerdown']) addEventListener(e, wake, { once: true, capture: true });
  ctx.events?.on('clip', () => clip.save()); ctx.events?.on('settings', ({ key }) => { if (key === 'subtitles' && !ctx.settings.get('subtitles')) subtitle(null); });
  return ui;
}
// a pencil line, drawn a little differently each time
export function pencil(n = 1) { const r = (k) => (Math.sin(n * 12.9898 + k * 78.233) * 43758.5453) % 1; const y = (k) => (5 + r(k) * 2.4).toFixed(1); return `<svg class="pen" viewBox="0 0 100 10" preserveAspectRatio="none"><path class="pencil" d="M0 ${y(1)}C18 ${y(2)} 34 ${y(3)} 52 ${y(4)}S86 ${y(5)} 100 ${y(6)}"/></svg>`; }
