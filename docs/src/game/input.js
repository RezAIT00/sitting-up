// Keyboard, mouse, gamepad and the robot end up in the same small state. Runs without a DOM too.
export function makeInput(ctx) {
  const state = { forward: 0, right: 0, lookX: 0, lookY: 0, use: false, run: false };
  const keys = new Set(), edges = new Set(); let mx = 0, my = 0, robot = null, robotPrev = {}, padPrev = [], useLatch = false;
  const inp = {
    state, locked: false, device: 'mouse',
    pressed: (n) => edges.has(n),
    robot(o) { robot = o; if (!o) robotPrev = {}; },
    get isRobot() { return !!robot; },
    clear() { keys.clear(); mx = my = 0; state.use = false; useLatch = true; },
    key(code, down) { const b = ctx.settings.get('bindings'); if (down) { if (keys.has(code)) return; keys.add(code); for (const [n, l] of Object.entries(b)) if (l.includes(code)) edges.add(n); } else { keys.delete(code); if (b.use.includes(code)) useLatch = false; } },
    mouse(dx, dy) { mx += dx; my += dy; inp.device = 'mouse'; },
    update(dt) { const b = ctx.settings.get('bindings'), on = (n) => b[n]?.some((c) => keys.has(c)), k = 0.0021 * ctx.settings.get('sensitivity'), inv = ctx.settings.get('invertY') ? -1 : 1;
      state.forward = (on('forward') ? 1 : 0) - (on('back') ? 1 : 0); state.right = (on('right') ? 1 : 0) - (on('left') ? 1 : 0); state.run = !!on('run'); state.use = !!on('use') && !useLatch;
      state.lookX = mx * k; state.lookY = my * k * inv; mx = my = 0;
      const pad = ctx.settings.get('gamepad') && globalThis.navigator?.getGamepads ? [...navigator.getGamepads()].find((g) => g?.connected) : null;
      if (pad) { const dz = (v) => (Math.abs(v) < 0.14 ? 0 : (v - Math.sign(v) * 0.14) / 0.86), lx = dz(pad.axes[0]), ly = dz(pad.axes[1]), rx = dz(pad.axes[2]), ry = dz(pad.axes[3]);
        if (lx || ly || rx || ry || pad.buttons.some((q) => q.pressed)) inp.device = 'gamepad';
        if (lx || ly) { state.right = lx; state.forward = -ly; } state.lookX += rx * Math.abs(rx) * 2.7 * dt; state.lookY += ry * Math.abs(ry) * 1.9 * dt * inv;
        const B = pad.buttons.map((q) => q.pressed); if (B[0]) state.use = true; if (B[4] || B[10]) state.run = true;
        for (const [i, n] of [[0, 'use'], [2, 'light'], [3, 'card'], [1, 'phone'], [9, 'pause'], [8, 'clip']]) if (B[i] && !padPrev[i]) edges.add(n); padPrev = B; }
      if (robot) { const r = robot; if (r.forward !== undefined) state.forward = r.forward; if (r.right !== undefined) state.right = r.right; state.run = !!r.run; state.use = !!r.use; const d = Math.PI / 180; state.lookX = -(r.yaw ?? 0) * d * dt; state.lookY = -(r.pitch ?? 0) * d * dt;
        for (const n of ['use', 'light', 'card', 'phone', 'pause', 'clip']) { if (r[n] && !robotPrev[n]) edges.add(n); robotPrev[n] = !!r[n]; } } },
    endFrame() { edges.clear(); },
  };
  if (typeof document !== 'undefined' && ctx.canvas) {
    const c = ctx.canvas, game = () => inp.locked;
    addEventListener('keydown', (e) => { if (e.code === 'Tab' && game()) e.preventDefault(); if (!e.repeat && (game() || e.code === 'Escape')) inp.key(e.code, true); });
    addEventListener('keyup', (e) => inp.key(e.code, false));
    addEventListener('blur', () => inp.clear());
    addEventListener('mousedown', (e) => { if (game()) inp.key('Mouse' + e.button, true); }); addEventListener('mouseup', (e) => inp.key('Mouse' + e.button, false));
    addEventListener('contextmenu', (e) => { if (game()) e.preventDefault(); });
    addEventListener('mousemove', (e) => { if (game() && Math.abs(e.movementX) < 500 && Math.abs(e.movementY) < 500) inp.mouse(e.movementX, e.movementY); });
    document.addEventListener('pointerlockchange', () => { const was = inp.locked; inp.locked = document.pointerLockElement === c; if (was && !inp.locked) { inp.clear(); ctx.events.emit('pointer', { locked: false }); } else if (inp.locked) ctx.events.emit('pointer', { locked: true }); });
    inp.lock = () => { if (ctx.flags.look || inp.locked) return; try { const q = c.requestPointerLock({ unadjustedMovement: true }); q?.catch?.(() => { try { c.requestPointerLock()?.catch?.(() => {}); } catch { /* no mouse lock here */ } }); } catch { /* no mouse lock here */ } };
    inp.unlock = () => { if (document.pointerLockElement) document.exitPointerLock(); };
  } else { inp.lock = inp.unlock = () => {}; }
  return inp;
}
