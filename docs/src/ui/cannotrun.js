// CHECK: when the game cannot draw: no WebGL 2, drawing with the processor, card lost, start failed. Works without anything else of the game.
//   import { problem, show } from './ui/cannotrun.js';
//   const p = problem(); if (p) await show(p);            before boot; 'software' comes back when the player wants to go on anyway, 'nogl' never comes back
//   canvas.addEventListener('webglcontextlost', () => show('lost'));      Enter loads the page again, the night is saved
const TEXT = {
  nogl: ['This house needs a graphics card.', 'The game draws with WebGL 2, and this browser does not offer it. Switch on hardware acceleration in the settings of the browser and start it again. The newest Chrome, Edge or Firefox on a computer will do.', null],
  software: ['Your graphics card is asleep.', 'The browser is drawing with the processor, so the night would only come in single pictures. Switch on hardware acceleration in the settings of the browser and start it again.', 'Press Enter to go in anyway'],
  lost: ['The picture is gone.', 'The graphics card dropped this page. That can happen when other programs need it. Your night is saved.', 'Press Enter to go back in'],
  failed: ['The door did not open.', 'Something went wrong while the house was loading.', 'Press Enter to try again'],
};
export function problem() {
  let g = null; try { g = document.createElement('canvas').getContext('webgl2', { powerPreference: 'high-performance' }); } catch { /* none */ } if (!g) return 'nogl';
  const e = g.getExtension('WEBGL_debug_renderer_info'), name = String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER)); g.getExtension('WEBGL_lose_context')?.loseContext();
  return /swiftshader|llvmpipe|softpipe|basic render|software/i.test(name) ? 'software' : null;
}
let open = null;
export function show(kind = 'failed') {
  if (open) return open; const [head, text, key] = TEXT[kind] ?? TEXT.failed;
  return (open = new Promise((go) => {
    if (![...document.styleSheets].some((s) => s.href?.endsWith('/ui/style.css'))) { const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = new URL('./style.css', import.meta.url).href; document.head.append(css); }
    const root = document.createElement('div'); root.id = 'ui'; root.dataset.ui = ''; root.style.zIndex = 999; root.style.background = '#000'; root.style.pointerEvents = 'auto'; const page = document.createElement('div'); page.className = 'page full warn live on'; page.style.opacity = 1; const c = document.createElement('div'); c.className = 'c'; const h = document.createElement('h2'), p = document.createElement('p'); h.textContent = head; p.textContent = text; c.append(h, p); page.append(c); root.append(page);
    document.exitPointerLock?.(); document.body.append(root); if (!key) return; const k = document.createElement('div'); k.className = 'go on'; k.style.cursor = 'pointer'; k.textContent = key; page.append(k);
    const done = () => { removeEventListener('keydown', on, true); if (kind !== 'software') return location.reload(); root.remove(); open = null; go(); }, on = (e) => { if (e.code === 'Enter' || e.code === 'NumpadEnter') { e.preventDefault(); e.stopPropagation(); done(); } }; addEventListener('keydown', on, true); k.onclick = done;
  }));
}
