// Main menu, pause, chapters, settings. Text on the living picture, a pencil line under the chosen word.
import { pencil } from './index.js';
import { credits } from './credits.js';
export const penny = (on, style = '') => `<svg viewBox="-10 -10 20 20" style="${style}">${on ? '<defs><radialGradient id="cu" cx=".34" cy=".28" r=".9"><stop offset="0" stop-color="#cf9468"/><stop offset=".4" stop-color="#8d5738"/><stop offset="1" stop-color="#341d13"/></radialGradient></defs><circle r="9.3" fill="url(#cu)"/><circle r="7.7" fill="none" stroke="#2a160d" stroke-opacity=".55" stroke-width=".8"/><path d="M-6.9-4.2A8.1 8.1 0 0 1 3-7.5" fill="none" stroke="#f0c29c" stroke-opacity=".6" stroke-width=".8" stroke-linecap="round"/>' : '<circle r="8.7" fill="none" stroke="#eadfca" stroke-opacity=".4" stroke-width=".9"/>'}</svg>`;
export const CHAPTERS = ['The house', 'The clocks', 'The mirrors', 'The pennies', 'She’s up', 'The pictures', 'The message', 'Till it’s light'];
const ago = (t) => { const m = Math.round((Date.now() - t) / 60000); return m < 2 ? 'a moment ago' : m < 60 ? `${m} minutes ago` : m < 1440 ? (m < 90 ? 'an hour ago' : `${Math.round(m / 60)} hours ago`) : m < 2880 ? 'yesterday' : `${Math.round(m / 1440)} days ago`; };
const integrated = (s) => /Radeon\(TM\) Graphics|Radeon Graphics|Vega \d+ Graphics|Intel.*(UHD|Iris|HD Graphics)|SwiftShader|Basic Render/i.test(s ?? '');

export function makeMenu(ctx, root, ui) {
  const box = document.createElement('div'); box.className = 'menu'; root.append(box);
  let screen = null, base = null, items = [], sel = 0, wait = null, page = null;
  const S = ctx.settings, game = () => ctx.game ?? {};
  const card = () => { try { const gl = ctx.engine?.renderer?.getContext?.(); if (gl?.getParameter) { const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; } return ctx.engine?.info?.().adapter ?? ''; } catch { return ''; } };

  function saves() { let s = null; try { s = game().saves?.(); } catch { /* none */ } if (!s) return null; const l = Array.isArray(s) ? s : s.last ? [s.last] : s.chapter != null ? [s] : []; return l.filter((x) => x && x.chapter != null).sort((a, b) => (b.at ?? 0) - (a.at ?? 0))[0] ?? null; }
  const reached = () => { let s = null; try { s = game().saves?.(); } catch { /* none */ } return Math.min(7, Math.max(s?.reached ?? 0, parseInt(saves()?.chapter ?? 0) || 0)); };
  function list(which) {
    const e = S.get('endings') ?? {}, last = saves(), g = game(), did = e.sit || e.show;
    if (which === 'main') return [
      last && { t: 'Go on', s: [CHAPTERS[parseInt(last.chapter)], last.at && ago(last.at)].filter(Boolean).join(', '), f: () => { show(null); g.resume?.(); } },
      { t: last ? 'Begin again' : 'Sit up with her', f: () => { show(null); g.mode?.('story'); g.start?.(0); } },
      reached() > 0 && { t: 'Chapters', f: () => show('chapters') },
      { t: 'Walk the house', s: 'nothing will happen', f: () => show('walk') },
      did && { t: 'Lights out', s: 'the hard night', f: () => { show(null); g.mode?.('lightsout'); } },
      { t: 'Settings', f: () => show('settings') },
      { t: 'Made of', f: () => show('credits') },
    ].filter(Boolean);
    if (which === 'pause') return [{ t: 'Go on', f: back }, { t: 'Back a little', s: 'to the last safe place', f: () => { show(null); g.resume?.(); } }, { t: 'Settings', f: () => show('settings') }, { t: 'Leave the house', f: () => { show(null); g.toMenu?.(); } }];
    if (which === 'walk') return [['By lamplight', 'lamps'], ['In the dark', 'night'], ['When it gets light', 'dawn']].map(([t, light]) => ({ t, f: () => { show(null); g.mode?.('walk', { light }); } })).concat({ t: 'Back', f: back });
    return [...CHAPTERS.slice(0, reached() + 1).map((t, i) => ({ t, f: () => { show(null); g.mode?.('story'); g.start?.(i); } })), { t: 'Back', f: back }];
  }

  // ---- settings, one line each
  const pct = (v) => `${Math.round(v * 100)}%`;
  const ROWS = [
    { h: 'Settings' },
    { k: 'quality', l: 'Picture', o: ['auto', 'low', 'medium', 'high', 'ultra'] }, { k: 'resolution', l: 'Sharpness', a: .5, b: 1, st: .05, n: pct }, { k: 'fov', l: 'Field of view', a: 50, b: 75, st: 1, n: (v) => `${v}` },
    { l: 'Brightness', go: 'light', w: 'change' }, { k: 'headSway', l: 'Movement of the head', a: 0, b: 1, st: .1, n: pct }, { k: 'reducedFlashing', l: 'Flashing light', o: ['as it is', 'reduced'], m: [false, true] },
    { k: 'volume', l: 'Everything you hear', a: 0, b: 1, st: .05, n: pct, gap: 1 }, { k: 'volumeVoice', l: 'Voices', a: 0, b: 1, st: .05, n: pct }, { k: 'volumeEffects', l: 'Noises', a: 0, b: 1, st: .05, n: pct }, { k: 'subtitles', l: 'Subtitles', o: ['on', 'off'], m: [true, false] }, { k: 'soundCaptions', l: 'Noises in words', o: ['on', 'off'], m: [true, false], def: false }, { k: 'reducedLoudness', l: 'Loudest moments', o: ['full', 'softer'], m: [false, true] },
    { k: 'sensitivity', l: 'Mouse and stick', a: .2, b: 3, st: .1, n: (v) => v.toFixed(1), gap: 1 }, { k: 'invertY', l: 'Up and down', o: ['normal', 'turned round'], m: [false, true] }, { l: 'Keys', go: 'keys', w: 'change' },
    { l: 'Back', go: 'back', gap: 1 },
  ];
  // brightness is set on the living picture, without the dark behind the words
  const LIGHT = () => [{ h: 'Brightness' }, { p: base === 'pause' ? 'Turn it until you can just make out the darkest corner.' : 'Turn it until you can just make out the small pictures at the top of the stairs. It is meant to be dark.' }, { k: 'brightness', l: 'Brightness', a: -1, b: 1, st: .1, def: 0, n: (v) => `${Math.round((v + 1) * 50)}%` }, { l: 'Back', go: 'back', gap: 1 }];
  const ACT = [['forward', 'Walk forward'], ['back', 'Walk back'], ['left', 'Step left'], ['right', 'Step right'], ['run', 'Hurry'], ['use', 'Use, hold'], ['light', 'Flashlight'], ['card', 'Her card'], ['phone', 'Your phone'], ['clip', 'Keep the last 20 seconds'], ['pause', 'Pause']];
  const names = (a) => { const b = S.get('bindings')?.[a]; return (Array.isArray(b) ? b : [b]).filter(Boolean).map(ui.keyName).join(' or '); };
  function rows(which) {
    const R = which === 'keys' ? [{ h: 'Keys' }, ...ACT.map(([a, l]) => ({ l, key: a })), { l: 'As they were', go: 'defaults', gap: 1 }, { l: 'Back', go: 'back' }] : which === 'light' ? LIGHT() : ROWS; const get = (r) => S.get(r.k) ?? r.def;
    const c = document.createElement('div'); c.className = 'set on'; let n = 0; items = [];
    for (const r of R) {
      if (r.h) { const h = document.createElement('h3'); h.textContent = r.h; c.append(h); continue; }
      if (r.p) { const h = document.createElement('p'); h.className = 'say'; h.textContent = r.p; c.append(h); continue; }
      const d = document.createElement('div'); d.className = 'r' + (r.gap ? ' gap' : ''); const it = { r, d, i: n++ }; let right = '';
      if (r.o) right = `<span class="opts">${r.o.map((o, i) => `<span class="opt" data-i="${i}">${o}${pencil(n * 7 + i)}</span>`).join('')}</span>`;
      else if (r.st) right = `<span class="track">${penny(1)}</span><span class="num"></span>`; else if (r.key) right = '<span class="num"></span>'; else if (r.w) right = `<span class="num">${r.w}</span>`;
      d.innerHTML = `<span class="l">${r.l}</span>${right ? '<span class="d"></span>' + right : ''}`; it.draw = () => {
        if (r.o) { const v = get(r), at = r.m ? r.m.indexOf(v) : r.o.indexOf(v); d.querySelectorAll('.opt').forEach((o, i) => o.classList.toggle('is', i === at)); }
        else if (r.st) { const v = +get(r); d.querySelector('.track svg').style.left = `${100 * (v - r.a) / (r.b - r.a)}%`; d.querySelector('.num').textContent = r.n(v); }
        else if (r.key) d.querySelector('.num').textContent = wait === r.key ? 'press a key' : names(r.key); d.classList.toggle('wait', !!r.key && wait === r.key);
      };
      it.step = (s) => { if (r.o) { const m = r.m ?? r.o, at = m.indexOf(get(r)); S.set(r.k, m[Math.min(m.length - 1, Math.max(0, at + s))]); } else if (r.st) S.set(r.k, +Math.min(r.b, Math.max(r.a, Math.round((+get(r) + s * r.st) / r.st) * r.st)).toFixed(3)); it.draw(); };
      it.f = () => { if (r.go === 'back') back(); else if (r.go === 'keys' || r.go === 'light') show(r.go); else if (r.go === 'defaults') { S.set('bindings', { ...S.get('bindings'), ...DEF }); items.forEach((i) => i.draw()); } else if (r.key) { wait = r.key; it.draw(); } else if (r.o) { const m = r.m ?? r.o; S.set(r.k, m[(m.indexOf(get(r)) + 1) % m.length]); it.draw(); } };
      if (r.st) { const tr = d.querySelector('.track'); const at = (e) => { const q = tr.getBoundingClientRect(), u = Math.min(1, Math.max(0, (e.clientX - q.left) / q.width)); S.set(r.k, +(Math.round((r.a + u * (r.b - r.a)) / r.st) * r.st).toFixed(3)); it.draw(); }; d.onpointerdown = (e) => { if (e.clientX < tr.getBoundingClientRect().left - 12) return; d.setPointerCapture(e.pointerId); at(e); d.onpointermove = at; }; d.onpointerup = () => (d.onpointermove = null); }
      d.onclick = (e) => { const o = e.target.closest?.('.opt'); if (o) { S.set(r.k, (r.m ?? r.o)[+o.dataset.i]); it.draw(); } else if (!r.st) it.f(); }; d.onmousemove = () => pick(it.i); it.draw(); items.push(it); c.append(d);
    }
    return c;
  }
  const DEF = { forward: ['KeyW', 'ArrowUp'], back: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'], use: ['KeyE', 'Mouse0'], run: ['ShiftLeft', 'ShiftRight'], light: ['KeyF', 'Mouse2'], card: ['Tab', 'KeyC'], phone: ['KeyT'], pause: ['Escape'], clip: ['F9', 'KeyV'] };

  function pick(i) { sel = (i + items.length) % items.length; items.forEach((it, k) => it.d.classList.toggle('sel', k === sel)); }
  function show(which) {
    wait = null; screen = which; if (!which) { base = null; box.classList.remove('on'); return; }
    if (which === 'main' || which === 'pause') base = which; const paused = base === 'pause', sub = which === 'settings' || which === 'keys' || which === 'credits' || which === 'light'; page = null;
    box.className = `menu on${paused ? ' paused' : ''}${which === 'light' ? ' clear' : sub ? ' solid' : ''}`; box.innerHTML = '<div class="shade"></div>';
    if (which === 'credits') { const d = document.createElement('div'); d.className = 'r gap sel'; d.innerHTML = '<span class="l">Back</span>'; d.onclick = back; items = [{ d, f: back, i: 0 }]; page = credits(d); box.append(page.el); }
    else if (sub) { box.append(rows(which)); }
    else {
      if (which === 'main') { const e = S.get('endings') ?? {}; box.insertAdjacentHTML('beforeend', `<h1 class="title">Sitting Up</h1>${e.sit || e.show ? `<div class="pennies">${penny(1)}${penny(e.sit && e.show ? 1 : 0)}</div>` : ''}`); }
      const ul = document.createElement('ul'); if (which === 'chapters') ul.style.top = '34vh'; if (which === 'walk') ul.style.top = '40vh'; items = list(which).map((o, i) => { const d = document.createElement('li'); d.innerHTML = `${o.t}${o.s ? `<small>${o.s}</small>` : ''}${pencil(i + which.length)}`; d.onclick = o.f; d.onmousemove = () => pick(i); ul.append(d); return { d, f: o.f, i }; }); box.append(ul);
    }
    const small = ctx.engine?.small ?? integrated(card()); // the engine knows best, the list of names only helps until it does
    if (small && (which === 'main' || which === 'settings')) box.insertAdjacentHTML('beforeend', `<div class="foot">Best on a computer with a graphics card.${/Win/.test(navigator.platform) ? ' If this one has a second, faster card: Windows Settings, Display, Graphics, add this browser and choose High performance, then restart it.' : ''}</div>`);
    pick(0);
  }
  let byEsc = false;
  function back() { if (screen === 'keys' || screen === 'light') { const k = screen; show('settings'); pick(Math.max(0, items.findIndex((i) => i.r?.go === k))); } else if (screen === 'settings' || screen === 'chapters' || screen === 'walk' || screen === 'credits') { const b = base ?? 'main'; show(b); } else if (screen === 'pause') { if (byEsc && ui.wantsMouse?.()) { byEsc = false; ui.askClick(); return; } show(null); game().pause?.(false); } }
  function key(e) {
    if (!screen) return; const c = e.code;
    if (wait) { if (c !== 'Escape') { const b = { ...S.get('bindings') }; for (const k in b) if (k !== wait && Array.isArray(b[k])) b[k] = b[k].filter((x) => x !== c); b[wait] = [c, ...(Array.isArray(b[wait]) ? b[wait].filter((x) => x.startsWith('Mouse')) : [])]; S.set('bindings', b); } wait = null; items.forEach((i) => i.draw?.()); }
    else if (page && /^(ArrowUp|KeyW|PageUp|ArrowDown|KeyS|PageDown)$/.test(c)) page.scroll(/Up|KeyW/.test(c) ? -1 : 1); else if (c === 'ArrowUp' || c === 'KeyW') pick(sel - 1); else if (c === 'ArrowDown' || c === 'KeyS') pick(sel + 1); else if (c === 'ArrowLeft' || c === 'KeyA') items[sel].step?.(-1); else if (c === 'ArrowRight' || c === 'KeyD') items[sel].step?.(1);
    else if (c === 'Enter' || c === 'Space' || c === 'KeyE') { if (!e.repeat) items[sel].f(); } else if (c === 'Escape' || c === 'Backspace') { if (!e.repeat) { byEsc = c === 'Escape'; back(); byEsc = false; } } else if (c === 'Tab') pick(sel + (e.shiftKey ? -1 : 1)); else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }
  addEventListener('keydown', key, true);
  return { show, get isOpen() { return !!screen; }, get screen() { return screen; }, get base() { return base; }, pad(p) { if (!items.length) return; if (page && p.dy) return page.scroll(p.dy); if (p.dy) pick(sel + p.dy); if (p.dx) items[sel].step?.(p.dx); if (p.a) items[sel].f(); else if (p.b || p.start) back(); } };
}
