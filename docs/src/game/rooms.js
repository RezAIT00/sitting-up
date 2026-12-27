// Grey rooms first; as soon as a room is in assets/rooms/index.json the real one is loaded and takes its place.
export function makeRooms(ctx, grey) {
  const E = ctx.engine, O = ctx.objects, live = new Map(), ORDER = ['shell', 'hall', 'outside', 'landing', 'nana', 'kitchen', 'living', 'closet', 'bath', 'sewing', 'mudroom', 'basement'];
  for (const [room, g] of grey.groups) { ctx.scene.add(g); O.bind(room, g, { grey: true }); try { E.addGrey?.(room, g); } catch (e) { ctx.report('addGrey', e); } }
  function swap(room, handle) { const g = handle.group; if (!g.parent) ctx.scene.add(g); const old = live.get(room); if (old) O.unbind(old.group); O.bind(room, g); g.visible = true; live.set(room, handle);
    const gr = grey.groups.get(room); if (gr) for (const c of gr.children) if (!c.name || /^st_/.test(c.name) || !hasName(c)) c.visible = false;
    if (handle.layers) ctx.lights.addLayers(room, handle.layers); O.refresh(); O.reapply(); ctx.lights.resend(); ctx.refreshPrints?.(); ctx.events.emit('room:ready', { id: room }); }
  const hasName = (o) => { let n = false; o.traverse((q) => { if (/^(dy|ac|mi|la)_/.test(q.name)) n = true; }); return n; };
  async function load() { if (ctx.flags.grey || ctx.flags.sim) return; let idx = null; try { const r = await fetch(new URL(`../../assets/rooms/${ctx.flags.fresh ? 'index_new' : 'index'}.json`, import.meta.url), { cache: 'no-cache' }); if (r.ok) idx = await r.json(); } catch { /* no rooms yet */ } if (!idx) return; idx = idx.rooms ?? idx;
    const ids = Object.keys(idx).filter((k) => typeof idx[k] === 'object' && ORDER.includes(k)).sort((a, b) => (ORDER.indexOf(a) + 99) % 99 - (ORDER.indexOf(b) + 99) % 99); let n = 0; const one = async (id) => { try { if (idx[id].layersInfo) ctx.lights.setInfo(id, idx[id].layersInfo); const h = await E.loadRoom(id, idx[id]); if (h?.group) swap(id, h); } catch (e) { ctx.report('room ' + id, e); } if (n < 2) ctx.ui.loading?.(++n >= Math.min(2, ids.length) ? null : n / 2); };
    const first = ids.slice(0, 2); await Promise.all(first.map(one)); rest = (async () => { for (const id of ids.slice(2)) await one(id); })(); if (ctx.flags.auto) await rest; }
  let rest = null;
  return { load, swap, live, grey, get done() { return rest; }, state: () => Object.fromEntries(ctx.lights.rooms.map((r) => [r, live.has(r) ? 'real' : 'grey'])) };
}
