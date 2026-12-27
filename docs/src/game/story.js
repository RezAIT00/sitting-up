// The night, chapter by chapter. S is everything that has happened; every chapter can be entered from any S,
// what can be used follows from S alone. So nothing can get lost and nobody can get stuck.
import * as THREE from 'three';
import { P, clamp, storage } from './core.js';
import { RUTH, SAID, TASK, NUDGE, AGAIN } from './texts.js';

const SAVE = 'sittingup.save.v1', CLOCKS = ['kitchen', 'mantel', 'grandfather'], MIRRORS = ['hall', 'mantel', 'bath', 'cheval', 'vanity'], PHOTOS = ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7'];
const fresh = () => ({ v: 1, chapter: 0, checkpoint: 0, card: false, clocks: {}, machine: false, sheets: false, passed: false, cabinet: false, mirrors: {}, vanity: false, pennies: false, blanket: false, eyes: false, penny: 0, quiet: false, ringing: false, call: false, bed: false, stairs: false, breakers: 0, hunt: false, photos: {}, message: false, back: false, exam: false, ending: null, dawn: false, deaths: 0, msgs: [], seconds: 0 });
const all = (list) => Object.fromEntries(list.map((k) => [k, true]));
function preset(ch) { const s = fresh(); s.chapter = ch;
  if (ch >= 1) Object.assign(s, { card: true, msgs: ['arrive'] });
  if (ch >= 2) Object.assign(s, { clocks: all(CLOCKS) });
  if (ch >= 3) Object.assign(s, { sheets: true, passed: true, cabinet: true, mirrors: all(MIRRORS), vanity: true });
  if (ch >= 4) Object.assign(s, { pennies: true, blanket: true, eyes: true, penny: 1, quiet: true, ringing: true, call: true });
  if (ch >= 5) Object.assign(s, { bed: true, stairs: true, breakers: 10 });
  if (ch >= 6) Object.assign(s, { hunt: true, photos: all(PHOTOS) });
  return s; }
const CP = { // checkpoints: [chapter][n] -> what is done on top of the preset, and where you stand
  1: [{}, { clocks: { kitchen: true } }, { clocks: { kitchen: true, mantel: true } }],
  2: [{}, { sheets: true, passed: true }, { sheets: true, passed: true, mirrors: { hall: true, mantel: true } }, { sheets: true, passed: true, mirrors: { hall: true, mantel: true, bath: true, cheval: true }, cabinet: true }],
  3: [{}, { pennies: true, blanket: true }, { pennies: true, blanket: true, eyes: true, penny: 1, quiet: true }, { pennies: true, blanket: true, eyes: true, penny: 1, quiet: true, ringing: true }],
  4: [{}, { bed: true }, { bed: true, stairs: true }, { bed: true, stairs: true, breakers: 8 }],
  5: [{}, { hunt: true, photos: all(['p1', 'p2', 'p3']) }, { hunt: true, photos: all(['p1', 'p2', 'p3', 'p4', 'p5', 'p6']) }],
  6: [{}, { message: true }, { message: true, back: true, exam: true }],
};
const SPOT = { 0: ['start'], 1: ['card', 'clock_kitchen', 'clock_mantel'], 2: ['clock_grandfather', 'closet', 'landing_end', 'nana_door'], 3: ['nana_door', 'bedside', 'bedside', 'bedside'], 4: ['phone', 'bed_foot', 'basement_door', 'fusebox'], 5: ['basement_door', 'landing_end', 'bed_foot'], 6: ['bed_foot', 'machine', 'machine'] };

export function makeStory(ctx) {
  const { objects: O, world: W, lights: L, player: PL, events: E } = ctx, spot = (id) => W.spots.get(id).pos; let S = fresh(), held = 0, objective = { id: 'none', text: '', targets: [] }, busy = false, dying = false, sheetsLeft = 0, lookFor = null, cardUp = false, phoneUp = 0, phoneFrom = 0;
  const st = { get state() { S.photosLeft = PHOTOS.filter((p) => !S.photos[p]); return S; }, playing: false, mode: 'story', hold(s) { held = Math.max(held, ctx.time.now + s); }, get objective() { return objective; }, MIRRORS, PHOTOS, CLOCKS, enter, goto: go, save, load, caught, message, saves: () => { try { return JSON.parse(storage()?.getItem(SAVE) ?? 'null'); } catch { return null; } }, receiverDown, showCard, showPhone, update, canUse, get cardUp() { return cardUp; }, inbox: [], ended: false };
  const run = (id, args, max) => ctx.guard(Promise.resolve().then(() => ctx.scares.run(id, args ?? {})).catch((e) => { ctx.report('scare ' + id, e); }), max, 'scare ' + id);
  const fade = (to, s) => ctx.guard(ctx.ui.fade(to, s), s + 0.3);   // the screen fades on its own clock, the story never waits longer than that
  const until = async (f) => { while (!f()) await ctx.wait(0.05); };
  const quiet = async () => { await until(() => ctx.time.now >= held && !busy); };
  const say = (id, seconds) => { const [who, text] = SAID[id]; if (ctx.settings.get('subtitles')) ctx.ui.subtitle(text, { who, seconds: seconds ?? 1.5 + text.length * 0.065 }); };
  st.say = say;
  const snd = (id, at, o) => ctx.audio.play(id, { ...(at ? { at } : {}), ...o });
  const done = (id, strike = true) => { E.emit('task', { id, done: true }); if (strike) snd('pencil_strike', null, { gain: 0.6 }); st.card?.draw(S); save(); };
  // a line of the list is finished: the card comes up by itself, the pencil goes through the line, and the next line is what he reads
  const unstruck = new Set(); st.unstruck = unstruck;
  async function strike(n) { if (!unstruck.has(n)) return; if (ctx.flags.look || st.mode === 'walk' || O.holding || !PL.controlled || PL.cameraFree || noPhone()) { unstruck.delete(n); st.card?.draw(S); return; } const was = cardUp; showCard(true, 0); await ctx.wait(0.75); snd('pencil_strike', null, { gain: 0.75 }); const T0 = ctx.time.now; while (ctx.time.now - T0 < 0.7) { st.card?.draw(S, { line: n, k: (ctx.time.now - T0) / 0.7 }); await ctx.wait(0.07); } unstruck.delete(n); st.card?.draw(S); await ctx.wait(2.8); if (cardUp && !was) showCard(false); await ctx.wait(0.4); }
  const setObj = (id, targets) => { objective = { id, text: TASK[id] ?? '', targets: targets.map((t) => (typeof t === 'string' ? { id: t, pos: ctx.toPlan(O.pos(t)) } : t)) }; };

  function save() { if (ctx.flags.look || (ctx.flags.sim && !ctx.flags.saves) || st.mode === 'walk' || !st.playing) return; try { storage()?.setItem(SAVE, JSON.stringify({ ...S, at: Date.now(), reached: Math.max(S.chapter, st.saves()?.reached ?? 0, ctx.settings.get('reached') ?? 0), mode: st.mode })); } catch { /* no store */ } }
  function load() { const s = st.saves(); if (!s) return false; enter({ ...fresh(), ...s }); return true; }

  // ---- what the hand may do now ----
  const ch = (n) => S.chapter === n;
  // the old messages on her machine: whenever Hal has had his turn, nothing else is speaking, and she is not up
  let memoryUntil = 0;
  const memories = () => ctx.time.now > memoryUntil && !busy && (st.mode === 'walk' || (S.chapter > 0 && S.chapter < 3 && S.machine) || (ch(6) && S.exam && !S.ending));
  const RULE = {
    card: () => !S.card, machine: () => (S.chapter < 3 && S.card && !S.machine) || (S.chapter >= 6 && !S.message && !S.ending) || memories(), sheets: () => ch(2) && !S.sheets, cabinet_bath: () => ch(2) && S.sheets && !S.cabinet && !W.doors.get('bath').locked,
    pennies: () => ch(3) && !S.pennies, blanket: () => ch(3) && S.pennies && !S.blanket, eyes: () => ch(3) && S.blanket && !S.eyes, penny_1: () => ch(3) && S.eyes && S.penny === 0, penny_2: () => ch(3) && S.penny === 1 && S.quiet, phone: () => ch(3) && S.ringing && !S.call,
    breaker: () => ch(4) && S.bed && S.breakers < 10, vigil_chair: () => ch(6) && !S.ending && !busy,
    mirror_basement: () => S.chapter >= 5 && !S.mirrors.basement && !S.ending,
  };
  for (const c of CLOCKS) RULE['clock_' + c] = () => ch(1) && !S.clocks[c];
  for (const p of PHOTOS) RULE['photo_' + p] = () => ch(5) && S.hunt && !S.photos[p];
  for (const m of MIRRORS) RULE['mirror_' + m] = () => (ch(2) && S.sheets && !S.mirrors[m] && (m !== 'bath' || S.cabinet)) || (m === 'hall' && ch(6) && S.message && S.exam && !S.ending);
  function canUse(id) { return !!RULE[id]?.(); }
  function refresh() { for (const id in RULE) { const t = O.things.get(id), on = st.playing && !dying && (st.mode === 'walk' ? id === 'machine' && memories() : canUse(id)); if (t.enabled !== on) t.enabled = on; } const h = O.things.get('mirror_hall'); h.word = ch(6) ? 'Uncover' : 'Cover'; }

  // ---- what happens when it is done ----
  const go1 = (f) => (...a) => { const g = ctx.clock.generation; Promise.resolve(f(...a)).catch((e) => { if (g === ctx.clock.generation) ctx.report('story', e); }); };
  O.on('card', () => { S.card = true; O.show('dy_card', false); snd('card_take', O.pos('dy_card')); showCard(true); done('card', false); });
  for (const c of CLOCKS) O.on('clock_' + c, go1(async () => { if (S.clocks[c]) return; S.clocks[c] = true; stopClock(c); snd('clock_stop_' + c, O.pos('clock_' + c)); E.emit('clock', { id: c, running: false }); if (CLOCKS.every((k) => S.clocks[k])) unstruck.add(1); done('clock:' + c, false); const left = CLOCKS.filter((k) => !S.clocks[k]).length; await run('clock_stopped', { id: c, left }, 8); }));
  O.on('machine', go1(async () => { snd('machine_press', O.pos('machine')); if (memories()) { memoryUntil = ctx.time.now + 3; const h = ctx.audio.playMemory?.(null, O.pos('machine')); memoryUntil = ctx.time.now + (h?.seconds ?? 12) + 1; return; } if (S.chapter < 3) { S.machine = true; O.show('la_machine_led_1', false); await run('machine_dies', {}, 8); return; } if (S.message) return; S.message = true; busy = true; O.show('la_machine_led_1', false); await run('message', {}, 40); done('message', false); await ctx.wait(1.2); snd('card_flip'); S.back = true; st.card?.draw(S); showCard(true, 1); await ctx.wait(4.2); showCard(false); await ctx.wait(0.8); showPhone(9); run('kitchen_chair', {}, 30).then(() => { S.exam = true; save(); }); message('after', [0, 2.4, 5]); await ctx.wait(7.4); busy = false; await ctx.wait(11); S.exam = true; }));
  O.on('sheets', () => { S.sheets = true; O.show('dy_sheets_pile', false); snd('sheet_take', spot('closet')); ctx.hands.hold('sheets'); done('sheets', false); });
  O.on('cabinet_bath', go1(async () => { S.cabinet = true; O.pose('dy_cabinet_bath', 0, 0.7); await ctx.wait(0.55); snd('cabinet_shut', O.pos('mirror_bath')); await run('bath_cabinet', {}, 8); }));
  for (const m of [...MIRRORS, 'basement']) { const t = O.things.get('mirror_' + m);
    t.progress = (k, phase) => { if (ch(6) && m === 'hall') { ctx.cloth.uncover(m, k); if (phase === 'cancel') ctx.cloth.uncover(m, 0); return; } if (phase === 'start') { snd('sheet_throw', t.pos); run('mirror_hold', { id: m }, 6); } ctx.cloth.cover(m, k); if (phase === 'cancel') ctx.cloth.cover(m, 0); };
    O.on('mirror_' + m, go1(async () => { if (ch(6) && m === 'hall') { finale(); return; } if (S.mirrors[m]) return; S.mirrors[m] = true; ctx.cloth.cover(m, 1); ctx.engine.mirror(m)?.on?.(false); const left = MIRRORS.filter((k) => !S.mirrors[k]).length; if (left === 0) unstruck.add(2); done('mirror:' + m, false); if (left === 0) ctx.hands.hold(null); if (m === 'bath') await run('bath_face', {}, 15); await run('mirror_done', { id: m, left }, 5); })); }
  O.on('pennies', () => { S.pennies = true; O.show('dy_penny_1', false); O.show('dy_penny_2', false); snd('penny_take', O.pos('pennies')); ctx.hands.hold('pennies'); done('pennies', false); });
  O.things.get('blanket').progress = (k, ph) => { if (ph === 'start') snd('blanket_fold', O.pos('blanket')); ctx.cloth.blanket(ph === 'cancel' ? 0 : k); ctx.body.face(ph === 'cancel' ? 0 : k); };
  O.on('blanket', () => { S.blanket = true; ctx.cloth.blanket(1); ctx.body.face(1); ctx.body.eyes(0.45); done('blanket', false); });
  O.things.get('eyes').progress = (k, ph) => ctx.body.eyes(ph === 'cancel' ? 0.45 : 0.45 * (1 - k)); O.on('eyes', () => { S.eyes = true; done('eyes', false); });
  O.on('penny_1', go1(async () => { S.penny = 1; ctx.body.penny(1, true); snd('penny_lay', O.pos('penny_1')); done('penny:1', false); await run('penny_first', {}, 14); S.quiet = true; }));
  const p2 = O.things.get('penny_2'); let ringAt = 0.55; p2.progress = (k, ph) => { if (ph === 'start') ringAt = 0.45 + ctx.rand() * 0.2; if (k >= ringAt && !S.ringing) ring(); };
  O.on('penny_2', () => { S.penny = 2; ctx.body.penny(2, true); snd('penny_lay', O.pos('penny_2')); ctx.hands.hold(null); if (!S.ringing) ring(); done('penny:2'); });
  function ring() { S.ringing = true; save(); run('phone_ring', {}, 2); }
  O.on('phone', go1(async () => { S.call = true; ctx.audio.stop('phone_ring', 0); ctx.audio.stop('phone_bell_kitchen', 0); ctx.audio.stop('phone_bell_ext', 0); ctx.scares.stop('phone_ring'); snd('receiver_up', O.pos('phone')); ctx.hands.hold('receiver'); O.show('dy_receiver', false); receiver = true; busy = true; PL.limit({ move: 0.35 }); ctx.after(22, receiverDown); await run('phone_call', {}, 48); receiverDown(); busy = false; save(); }));
  let receiver = false; function receiverDown() { if (!receiver) return; receiver = false; PL.limit(null); ctx.hands.hold(null); O.show('dy_receiver', true); snd('receiver_down', O.pos('phone')); }
  O.on('breaker', go1(async () => { if (S.breakers >= 10) return; const n = ++S.breakers; O.pose('dy_breaker_' + n, 1, 0); O.pose('dy_breaker_' + n, 0, 0.09); snd('breaker_throw', O.pos('breaker')); PL.kick({ pitch: 0.35, ms: 180 }); done('breaker:' + n, false); if (n === 9) await run('feet', { n }, 14); else if (n < 10) await run('breaker', { n }, 6); }));
  for (const p of PHOTOS) { O.things.get('photo_' + p).progress = (k, ph) => { O.pose('dy_photo_' + p, ph === 'cancel' ? 0 : k * 0.92); }; O.on('photo_' + p, go1(async () => { if (S.photos[p]) return; S.photos[p] = true; O.pose('dy_photo_' + p, 1, 0.1); snd('photo_down', O.pos('photo_' + p)); const left = PHOTOS.filter((k) => !S.photos[k]).length; if (left === 0) unstruck.add(4); done('photo:' + p, false); changePhotos(); await run('photo', { id: p, left }, 6); })); }
  O.on('vigil_chair', go1(() => endSit()));
  E.on('nana:reach', () => { caught(); });
  let hinted = false; E.on('scare', ({ phase }) => { if (phase === 'hit' && !hinted && st.playing) { hinted = true; ctx.keep(7, () => ctx.ui.hint?.('clip')); } });
  E.on('room', ({ id }) => { if (id === 'landing' && ch(6) && S.exam && !S.ending && !busy) sheToBed = true; }); let sheToBed = false;

  function stopClock(c) { const C = O.clocks; if (C.running[c]) { C.running[c] = false; C.stoppedAt[c] = S.chapter === 1 ? C.now : 78800 + 40 * CLOCKS.indexOf(c) /* a later chapter started directly: about 9:54 */; } }
  // the night has its hours: 9:41, 9:52, 10:18, 10:52, 11:37, 12:14, 1:26, then dawn
  const HOURS = [78060, 78710, 80280, 82320, 85020, 87240, 91560, 110700]; E.on('chapter', ({ id }) => { const C = O.clocks, t = HOURS[id] ?? 0; C.now = id === 0 ? t : Math.max(C.now, t); if (id > 0 && C.now > (HOURS[id + 1] ?? 1e9)) C.now = t; });
  function changePhotos() { const n = Object.keys(S.photos).length; E.emit('photos:change', { step: ch(5) || S.chapter > 5 ? (n >= 5 ? 3 : n >= 2 ? 2 : 1) : 0 }); }
  st.photoStep = () => (S.chapter < 5 ? 0 : Object.keys(S.photos).length >= 5 ? 3 : Object.keys(S.photos).length >= 2 ? 2 : 1);

  // ---- phone and card ----
  // A scare begins, or she is close: the phone is gone at once, and nothing buzzes until six seconds after it is over. Only the scenes in CALM leave it alone (in kitchen_chair the dark phone is the mirror).
  const CALM = /^(arrive|clock_stopped|message_waiting|mirror_done|dawn_call|kitchen_chair|breaker|breakers_done|steps_above)$/, scary = new Map(); let phoneFree = 0, post = [], lastPost = -9;
  // a scene that forgets to say it is over must not hold the night: after a while (SCARES gave the longest times) it counts as over
  const scared = () => { for (const [id, t] of scary) if (ctx.time.now - t > ({ stairs_mirror: 250, mirror_finale: 130 }[id] ?? 75)) { scary.delete(id); ctx.report?.('scene never ended: ' + id, new Error(id)); } return scary.size > 0; };
  E.on('scare', ({ id, phase }) => { if (CALM.test(id)) return; const now = ctx.time.now; if (/^pool:/.test(id)) { phoneFree = Math.max(phoneFree, now + 3); return; } /* a small noise in the house: only no buzzing over it */ if (phase === 'end') { if (scary.delete(id)) phoneFree = Math.max(phoneFree, now + 6); } else if (phase === 'start') { scary.set(id, now); phoneDown(); } else if (phase === 'soon') { phoneFree = Math.max(phoneFree, now + 2); phoneDown(); } else if (phase === 'hit') { phoneFree = Math.max(phoneFree, now + 6); phoneDown(); } });
  const close = () => ctx.nana.mode === 'hunt' && ((ctx.nana.straight ?? ctx.nana.distance ?? 99) < 7 || !!ctx.nana.seen);
  const noPhone = () => scared() || ctx.time.now < phoneFree || close() || dying;
  function phoneDown() { if (!phoneUp) return; phoneUp = 0; ctx.hands.hold(cardUp ? 'card' : rest()); }
  function message(key, delays = null) { const list = RUTH[key]; if (S.msgs.includes(key) && key !== 'after') return; if (!S.msgs.includes(key)) S.msgs.push(key); list.forEach((text, i) => post.push({ at: ctx.time.now + (delays ? delays[i] : i * 3.2), text, key, ch: S.chapter, anyway: key === 'after' })); }
  function deliver(m, quietly) { st.inbox.push({ from: 'Aunt Ruth', text: m.text, key: m.key }); lastPost = ctx.time.now; if (quietly) return; snd('phone_buzz', null, { gain: 0.8 }); E.emit('phone', { from: 'Aunt Ruth', text: m.text, index: st.inbox.length - 1 }); showPhone(3.4 + m.text.length * 0.042); st.phone?.draw(); }
  function mail() { if (close()) { phoneFree = Math.max(phoneFree, ctx.time.now + 2.5); if (!scary.size) phoneDown(); } if (!post.length) return; while (post.length && post[0].ch < S.chapter) deliver(post.shift(), true); /* too late to matter: it is simply there when he looks */ const m = post[0]; if (!m || ctx.time.now < m.at || (!m.anyway && (noPhone() || ctx.time.now < lastPost + 2.3))) return; m.ready ??= ctx.time.now; if (PL.air < 0.6 && ctx.time.now < m.ready + 4) return; /* not with his nose at a wall */ post.shift(); deliver(m); }
  // Lost in the first minutes: somebody opens the fridge and shuts it again, and its cold light falls into the hall. Nobody is there.
  function fridge() { if (!ch(0) || S.card) return; if (PL.room === 'kitchen') return; const at = O.pos('card'); snd('fridge_open', at, { gain: 1.6 }); L.set('kitchen', 'fridge', 1, { fade: 0.25 }); L.set('kitchen', 'lamps', 0.25, { fade: 0.3 }); ctx.after(3.2, () => { snd('fridge_close', at, { gain: 1.5 }); L.set('kitchen', 'fridge', 0, { fade: 0.12 }); L.set('kitchen', 'lamps', 1, { fade: 1.6 }); }); ctx.after(45, fridge); }
  // ---- standing about for a good minute: the one who writes as Aunt Ruth knows what is still missing ----
  let idleT = 0, idleKey = '', since = 0; const nudged = new Set();
  function nudge(step) { since += step; if (since < 0.25) return; const dt = since; since = 0; const k = S.chapter + objective.id + objective.targets.map((t) => t.id); if (k !== idleKey) { idleKey = k; idleT = 0; return; }
    if (ctx.flags.look || st.mode === 'walk' || S.ending || busy || dying || cardUp || phoneUp || post.length || noPhone() || O.holding || !PL.controlled || ctx.time.now < held || (ctx.nana.mode === 'hunt' && ctx.nana.distance < 6)) return; idleT += dt; if (idleT < (S.chapter === 0 ? 28 : S.chapter === 1 ? 50 : 75)) return; idleT = 0;
    const word = (id) => NUDGE[ch(6) && id === 'mirror_hall' ? 'mirror_hall_late' : id], l = objective.targets.filter((t) => word(t.id)).map((t) => ({ t: word(t.id), d: PL.pos.distanceTo(ctx.P(...t.pos)) + (nudged.has(t.id) ? 99 : 0), id: t.id })).sort((a, b) => a.d - b.d)[0]; if (!l) return;
    if (nudged.has(l.id) && AGAIN[l.id] && !nudged.has(l.id + '+') && S.seconds > 95) { nudged.add(l.id + '+'); l.t = AGAIN[l.id]; }
    else if (nudged.has(l.id)) { snd('phone_buzz', null, { gain: 0.8 }); showPhone(6); return; } nudged.add(l.id); // everything said: it only buzzes again
    st.inbox.push({ from: 'Aunt Ruth', text: l.t, key: S.msgs.at(-1) }); snd('phone_buzz', null, { gain: 0.8 }); E.emit('phone', { from: 'Aunt Ruth', text: l.t, index: st.inbox.length - 1, nudge: l.id }); showPhone(5 + l.t.length * 0.05); }
  function showPhone(seconds = 6) { if (PL.cameraFree || (noPhone() && !busy)) return; if (O.holding) { ctx.after(1, () => showPhone(seconds)); return; } if (cardUp) showCard(false); if (!phoneUp) phoneFrom = ctx.time.now; phoneUp = Math.max(phoneUp, ctx.time.now + seconds); ctx.hands.hold('phone'); st.phone?.draw(); }
  function showCard(on, side = S.back ? 1 : 0) { if (on && !S.card) return; cardUp = on; if (on) { phoneUp = 0; st.card?.draw(S); const c = ctx.hands.card; if (c) c.side?.(side); ctx.hands.hold('card'); } else ctx.hands.hold(rest()); snd('card_take', null, { gain: 0.35 }); }
  let phoneOut = false; const pocket = () => { const o = phoneUp > 0; if (o !== phoneOut) { phoneOut = o; E.emit('phone:hand', { out: o }); } };
  E.on('noise', (n) => { if (ctx.nana.mode === 'hunt' && n.level >= 0.25) ctx.nana.hear?.(n.pos, n.level, n.what); });
  const rest = () => (receiver ? 'receiver' : ch(2) && S.sheets && MIRRORS.some((m) => !S.mirrors[m]) ? 'sheets' : ch(3) && S.pennies && S.penny < 2 && !S.call ? 'pennies' : null);
  st.rest = rest; st.noPhone = noPhone; st.phoneIsUp = () => phoneUp > ctx.time.now;

  // ---- she gets you ----
  async function caught() { if (dying || !st.playing || S.ending || st.mode === 'walk') return; dying = true; E.emit('caught', {}); const g = ctx.clock.generation; const r = await run('caught', { deaths: S.deaths }, 6); if (g !== ctx.clock.generation) return; if (r === 'saved') { dying = false; ctx.nana.backOff?.(20); return; } S.deaths++; await fade(1, 0.05); await ctx.wait(0.15); if (g !== ctx.clock.generation) return; if (S.finale) { S.finale = false; } enter(S, { wake: true }); E.emit('respawn', { deaths: S.deaths }); }

  // ---- set the house to S ----
  function apply() { O.resetPoses(); W.doors.reset(); O.disableAll(); L.evening(); const D = W.doors;
    if (ctx.flags.lightsOut) for (const r of L.rooms) L.set(r, 'lamps', r === 'kitchen' || r === 'landing' ? 0.35 : 0);
    D.set('nana', 0.55, { instant: true }); D.set('kitchen', true, { instant: true }); L.set('bath', 'lamps', 1);
    O.show('dy_card', !S.card); for (const c of CLOCKS) { O.clocks.running[c] = true; if (S.clocks[c]) stopClock(c); }
    if (S.sheets) { O.show('dy_sheets_pile', false); D.set('closet', true, { instant: true }); }
    O.pose('dy_cabinet_bath', S.cabinet ? 0 : 1); O.pose('dy_fusebox_door', 1); for (const m of [...MRS]) { const on = !!S.mirrors[m]; ctx.cloth.cover(m, on ? 1 : 0, { instant: true }); ctx.engine.mirror(m)?.on?.(!on); }
    if (S.chapter < 2 || MIRRORS.filter((m) => S.mirrors[m]).length < 2) D.lock('bath', true); else if (S.chapter >= 2) D.set('bath', 0.09, { instant: true });
    if (S.pennies) { O.show('dy_penny_1', false); O.show('dy_penny_2', false); }
    const inBed = S.chapter < 4 || (S.chapter === 6 && !S.message); O.show('dy_bed_hollow', true); ctx.body.penny(1, inBed && S.penny >= 1 && S.chapter < 4); ctx.body.penny(2, inBed && S.penny >= 2 && S.chapter < 4); ctx.cloth.blanket(S.blanket && S.chapter < 4 ? 1 : 0); ctx.body.face(S.blanket && S.chapter < 4 ? 1 : 0); ctx.body.eyes(S.eyes ? 0 : 0.45);
    ctx.nana.setMode(inBed || (S.chapter === 4 && !S.bed) ? 'bed' : 'off'); if (S.chapter === 4 && !S.bed) ctx.body.visible = false; else if (inBed) ctx.body.visible = true;
    if (S.machine && S.chapter < 5) O.show('la_machine_led_1', false); if (S.message) O.show('la_machine_led_1', false);
    if (S.chapter === 4 && S.bed) L.power(false, { instant: true }); if (S.bed) L.set('nana', 'candle', S.chapter >= 6 ? 0.8 : 0);
    if (S.chapter >= 5) { L.power(true, { circuits: PART, instant: true }); ctx.cloth.slide?.('hall', { instant: true }); ctx.engine.mirror('hall')?.on?.(true); S.hallBare = true; } if (S.stairs && S.chapter === 4) { ctx.cloth.slide?.('hall', { instant: true }); ctx.engine.mirror('hall')?.on?.(true); }
    if (S.chapter === 6) { ctx.cloth.cover('hall', 1, { instant: true }); ctx.engine.mirror('hall')?.on?.(false); }
    for (let i = 1; i <= 10; i++) O.pose('dy_breaker_' + i, S.chapter < 4 || i <= S.breakers ? 0 : 1); for (const p of PHOTOS) O.pose('dy_photo_' + p, S.photos[p] ? 1 : 0);
    O.pose('dy_candle_nana', 0); ctx.engine.exposure?.reset?.(); L.dawn(S.dawn ? 1 : 0, { instant: true }); L.snap(); changePhotos(); st.card?.draw(S); refresh(); }
  const MRS = [...MIRRORS, 'basement'], PART = ['hall', 'kitchen', 'basement', 'bath', 'landing']; st.PART = PART;

  // a state may have been saved in the middle of a scene: bring it back to a point from which the story goes on
  function mend(s) { s.ending = null; s.finale = false; s.dawn = false; if (s.chapter === 3 && s.penny === 1 && !s.quiet) s.penny = 0; /* lay the first penny again */ if (s.chapter === 3 && s.penny >= 2 && !s.call) s.ringing = true; if (s.chapter >= 6 && s.message) s.back = s.exam = true; return s; }
  function enter(s, o = {}) { S = mend(s); objective = { id: 'none', text: '', targets: [] }; dying = false; busy = false; held = 0; receiver = false; phoneUp = 0; cardUp = false; sheToBed = false; memoryUntil = 0; idleT = 0; nudged.clear(); scary.clear(); post = []; phoneFree = 0; lastPost = -9; ctx.clock.cancelAll(); st.playing = true; st.ended = false; lookFor = null; unstruck.clear(); seated = null;
    for (const m of ['nana', 'scares', 'body', 'cloth', 'hands', 'audio', 'ui']) try { ctx[m]?.reset?.(S.chapter, S.checkpoint); } catch (e) { ctx.report(m + '.reset', e); }
    PL.control(true); PL.limit(null); PL.release(); ctx.hands.hold(null); apply(); ctx.audio.stop('phone_ring', 0);
    if (S.chapter > 0) st.inbox = S.msgs.filter((k) => k !== 'after').flatMap((k) => RUTH[k].map((text) => ({ from: 'Aunt Ruth', text, key: k })));
    else st.inbox = [];
    if (o.wake) { PL.place(spot('vigil_chair'), W.spots.get('vigil_chair').yaw, -18); PL.pos.copy(spot('vigil_chair')).setY(2.95); PL.sitting = true; PL.stance(1.16, 0.01); PL.height = 1.16; } else { const id = o.spot ?? SPOT[S.chapter]?.[S.checkpoint] ?? SPOT[S.chapter]?.[0] ?? 'start', q = W.spots.get(id); PL.place(q.pos, q.yaw, { fusebox: -8, bedside: -34, card: -8, machine: -14 }[id] ?? -4); }
    if (S.chapter >= 4) PL.torch(S.chapter === 4 && S.bed ? true : PL.torchOn); else PL.torch(false);
    ctx.hands.hold(rest()); E.emit('chapter', { id: S.chapter, checkpoint: S.checkpoint, wake: !!o.wake, state: S });
    if (o.wake) { ctx.ui.fade(0, 1.4); ctx.after(1.5, () => { PL.stance(1.62, 0.9); PL.moveTo(P(1.65, 3.98, 2.95), 0.9); }); ctx.after(2.45, () => { PL.sitting = false; }); }
    else if (S.chapter > 0) ctx.ui.fade(0, 0.4); go1(chapters[S.chapter])(); }
  function go(c, checkpoint = 0) { let end = null; if (typeof c === 'string' && /^7/.test(c)) { end = c.slice(1) || 'sit'; c = 7; } c = +c; if (c === 7) { const s = preset(6); s.checkpoint = 0; if ((end ?? 'sit') === 'show') Object.assign(s, { message: true, back: true, exam: true }); enter(s, { spot: end === 'show' ? 'hall_mirror' : 'bed_foot' }); if (end === 'show') { ctx.cloth.uncover('hall', 1); finale(); } else endSit(); return ctx.wait(0.1); }
    const s = Object.assign(preset(c), structuredClone(CP[c]?.[checkpoint] ?? {})); s.checkpoint = +checkpoint || 0; enter(s); return ctx.wait(0.1); }

  const next = (n) => { if (n > (ctx.settings.get('reached') ?? 0) && !ctx.flags.look && (!ctx.flags.sim || ctx.flags.saves)) ctx.settings.set('reached', n); S.chapter = n; S.checkpoint = 0; E.emit('chapter', { id: n, checkpoint: 0, state: S }); refresh(); save(); go1(chapters[n])(); };
  const stairs = () => W.stairAt(PL.pos);

  const chapters = {
    async 0() { if (!ctx.flags.look) { ctx.ui.fade(1, 0); PL.control(false); snd('door_close', spot('front_door')); run('arrive', {}, 9); /* its board creaks at second 5: then he can see the stairs already */ /* behind the black the phone and the card are held up once: the first picture of a new thing costs a long frame, here nobody sees it */ st.phone?.draw(); ctx.hands.hold('phone'); await ctx.wait(0.9); ctx.hands.hold('card'); await ctx.wait(0.7); ctx.hands.hold(null); await ctx.wait(0.6); await fade(0, 1.8); PL.control(true); } else run('arrive', {}, 6); setObj('card', ['card']); await ctx.wait(0.8); message('arrive'); ctx.after(2, () => ctx.ui.hint?.('move')); if (!ctx.flags.look) ctx.after(80, fridge); await until(() => S.card); await ctx.wait(1); next(1); },
    async 1() { ctx.ui.hint?.('card'); ctx.after(9, () => { if (ch(1) && !Object.keys(S.clocks).length) message('clocks'); }); await until(() => { setObj('clocks', CLOCKS.filter((c) => !S.clocks[c]).map((c) => 'clock_' + c)); return CLOCKS.every((c) => S.clocks[c]); }); await ctx.wait(1); await run('house_silent', {}, 10); await quiet(); phoneFree = 0; await strike(1); next(2); },
    async 2() { ctx.after(2.5, () => { if (!S.sheets) message('mirrors'); }); if (!S.sheets) { setObj('sheets', ['sheets']); }
      go1(async () => { await until(() => S.passed || (PL.room === 'landing' && -PL.pos.z < 4.6 && W.lineClear(PL.eye, P(2.3, 2.15, 3.7)))); if (!S.passed) { S.passed = true; run('nana_door', {}, 4); } })();
      go1(async () => { await until(() => MIRRORS.filter((m) => S.mirrors[m]).length >= 2); const d = W.doors.get('bath'); if (!d.locked) return; const t0 = ctx.time.now, away = () => { const v = d.pos.clone().sub(PL.eye).normalize(); return v.dot(PL.forward) < 0.5; }; /* he may simply stand there: then behind his back, and in the end before his eyes */ await until(() => PL.pos.distanceTo(d.pos) > 3 || !W.lineClear(PL.eye, d.pos) || (ctx.time.now - t0 > 9 && away()) || ctx.time.now - t0 > 20); await ctx.wait(1.2); W.doors.lock('bath', false); W.doors.set('bath', 0.09, { speed: 0.3, silent: true, by: 'nana' }); snd('door_latch_bath', d.pos); E.emit('door', { id: 'bath', open: 0.09, by: 'nana', kind: 'unlock' }); })();
      go1(async () => { await until(() => S.vanity || S.mirrors.vanity || (S.sheets && PL.room === 'nana' && (PL.pos.distanceTo(spot('vanity')) < 1.7 || O.holding === 'mirror_vanity'))); if (!S.vanity && !S.mirrors.vanity) { S.vanity = true; run('vanity', {}, 60); } })();
      await until(() => S.sheets); await until(() => { const d = W.doors.get('bath').locked; setObj('mirrors', MIRRORS.filter((m) => !S.mirrors[m]).map((m) => (m === 'bath' ? (d ? null : S.cabinet ? 'mirror_bath' : 'cabinet_bath') : 'mirror_' + m)).filter(Boolean)); return MIRRORS.every((m) => S.mirrors[m]); }); await ctx.wait(3); await quiet(); await until(() => !scared()); phoneFree = 0; await strike(2); next(3); },
    async 3() { if (!S.pennies) { ctx.after(1.5, () => message('pennies')); setObj('pennies', ['pennies']); await until(() => S.pennies); } if (S.ringing && !S.call) run('phone_ring', {}, 2);
      await until(() => { const t = !S.blanket ? 'blanket' : !S.eyes ? 'eyes' : S.penny === 0 ? 'penny_1' : 'penny_2'; if (S.ringing) setObj('phone', ['phone']); else setObj('eyes', S.penny === 1 && !S.quiet ? [] : [t]); return S.call; }); setObj('phone', []); await until(() => !receiver && !busy); next(4); },
    async 4() { ctx.body.visible = false; if (!S.bed) { setObj('look', [{ id: 'bed', pos: ctx.toPlan(spot('bed_foot')) }]); await until(() => PL.room === 'nana'); await run('bed_empty', {}, 18); if (L.mains) L.power(false); L.set('nana', 'candle', 0); S.bed = true; PL.torch(true); ctx.ui.hint?.('torch'); save(); ctx.after(3.5, () => message('breakers')); }
      setObj('breakers', ['breaker']); if (!S.stairs) go1(async () => { await until(() => { const q = stairs(); return q?.id === 'main' && q.n < 15; }); S.stairs = true; await run('stairs_mirror', {}, 245); W.doors.lock('basement', false); /* the scene lets it stick, never longer than itself */ save(); })();
      await until(() => S.breakers >= 10); L.power(true, { circuits: PART }); run('breakers_done', {}, 8); setObj('back', [{ id: 'hall', pos: ctx.toPlan(spot('basement_door')) }]); await until(() => PL.pos.y > -0.3 && PL.room !== 'basement'); next(5); },
    async 5() { if (!S.hunt) { setObj('pictures', []); await run('hunt_start', {}, 16); S.hunt = true; save(); } ctx.after(2, () => message('pictures')); const mode = () => ctx.nana.setMode('hunt', { anger: clamp(PHOTOS.filter((p) => S.photos[p]).length / 7 + (ctx.flags.lightsOut ? 0.25 : 0)) }); await ctx.wait(S.deaths ? 6 : 1.5); let n = -1; await until(() => { const left = PHOTOS.filter((p) => !S.photos[p]); if (left.length !== n) { n = left.length; if (n) mode(); setObj('pictures', left.map((p) => 'photo_' + p)); } return !n; }); setObj('pictures', []); await until(() => !dying); await run('hunt_end', {}, 9); ctx.nana.setMode('off'); await quiet(); phoneFree = 0; await strike(4); next(6); },
    async 6() { if (!S.message) { ctx.nana.setMode('bed'); ctx.body.visible = true; ctx.body.face(0); ctx.cloth.blanket(0); L.set('nana', 'candle', 0.8, { fade: 2 }); O.show('la_machine_led_1', true); run('message_waiting', {}, 2); ctx.cloth.cover('hall', 1, { instant: true }); }
      for (;;) { if (S.ending) return; setObj(S.exam ? 'choice' : 'sit', [...(!S.message && canUse('machine') ? ['machine'] : []), ...(S.exam ? ['mirror_hall'] : []), 'vigil_chair']); if (sheToBed && !ctx.engine.isSeen(ctx.body.points).seen) { sheToBed = false; ctx.nana.setMode('bed'); ctx.body.visible = true; ctx.body.face(0); } await ctx.wait(0.2); } },
  };

  // ---- the two endings ----
  async function endSit() { if (S.ending) return; S.ending = 'sit'; refresh(); setObj('sit', []); PL.control(false); ctx.hands.hold(null); PL.torch(false); const c = spot('vigil_chair'); ctx.nana.setMode('bed'); ctx.body.visible = true; ctx.body.face(0); snd('chair_sit', c); PL.sitting = true; PL.moveTo(c.clone().setY(2.95), 1.6, { raw: true }); PL.stance(1.16, 1.6); PL.lookAt(P(1.0, 2.2, 3.75), 1.8); await ctx.wait(1.9); PL.control(true); PL.limit({ move: 0, turnDeg: 75 }); E.emit('vigil', {});
    await run('vigil', {}, 130); await run('bed_sits_up', {}, 18); await finish('sit'); }
  async function finale() { if (S.ending && !S.finale) return; S.ending = 'show'; S.finale = true; refresh(); ctx.engine.mirror('hall')?.on?.(true); setObj('finale', [{ id: 'mark', pos: [6.45, 1.15, 0] }]); let r = await run('mirror_finale', {}, 900); if (r === 'caught') { S.ending = null; S.deaths++; await fade(1, 0.1); await ctx.wait(1); const s = { ...S, ending: null, finale: false, chapter: 6, message: true, back: true, exam: true }; enter(s, { spot: 'hall_mirror' }); ctx.cloth.uncover('hall', 1); finale(); return; }
    S.finale = false; await ctx.wait(3); await fade(1, 2.5); ctx.nana.setMode('off'); ctx.body.visible = false; O.show('dy_bed_hollow', false); S.dawn = true; L.power(false, { instant: true }); L.set('nana', 'candle', 0); L.dawn(1, { instant: true }); O.pose('dy_nana_s', 1); W.doors.set('nana', true, { instant: true }); PL.torch(false); PL.place(spot('bed_foot'), 200, -8); await ctx.wait(1.5); E.emit('dawn', {}); await fade(0, 4); await run('dawn_call', {}, 25); W.doors.lock('front', false); const door = O.things.get('door_front'); setObj('front', ['door_front']); const off = O.on('door_front', () => { S.atDoor = true; }); door.enabled = true; await until(() => S.atDoor); off(); PL.control(false); await run('reflection_stays', {}, 14); await finish('show'); }
  async function finish(id) { E.emit('ending', { id }); const e = ctx.settings.get('endings'); ctx.settings.set('endings', { ...e, [id]: true }); PL.control(false); st.ended = id; try { storage()?.removeItem(SAVE); } catch { /* no store */ } ctx.ui.fade(1, id === 'sit' ? 0 : 1.2); await ctx.wait(1.45); await ctx.guard(ctx.ui.title(), 12, 'title'); await ctx.guard(ctx.ui.ending(id), 60, 'ending'); st.playing = false; ctx.game?.toMenu?.(); }

  function walkHouse(light = 'lamps') { enter(Object.assign(preset(0), { card: false }), {}); ctx.clock.cancelAll(); st.mode = 'walk'; ctx.nana.setMode('off'); ctx.body.visible = false; W.doors.lock('bath', false); PL.control(true); ctx.ui.fade(0, 1); O.disableAll(); setObj('none', []); for (const r of L.rooms) L.set(r, 'lamps', light === 'lamps' ? 1 : 0); if (light === 'dawn') { L.dawn(1, { instant: true }); } }
  st.walkHouse = walkHouse;
  // sitting on the sofa: any step gets him up again
  let seated = null; O.on('sofa', go1(async () => { if (seated || PL.sitting || !PL.controlled || st.ended) return; const back = PL.pos.clone(); seated = { back, t: ctx.time.now }; E.emit('sofa', { seated: true }); PL.sitting = true; PL.moveTo(P(clamp(ctx.toPlan(back)[0], 1.75, 2.85), 1.28, 0), 0.9, { raw: true }); PL.stance(1.12, 0.9); PL.lookAt(P(1.7, 4.45, 0.75), 1.1, { force: 0.6 }); }));
  function rise() { const s = seated; seated = null; E.emit('sofa', { seated: false }); PL.stance(1.62, 0.7); PL.moveTo(s.back, 0.75).then(() => { PL.sitting = false; }); }
  // tiny key hints, each once, when they are needed for the first time
  function teach() { const h = ctx.ui.hint, n = O.near; if (!h || !n || O.holding) return; if (n === 'card' || (S.chapter === 1 && /^clock_/.test(n))) h('use'); else if (/^door_/.test(n) && S.chapter > 0 && !st.taughtDoor) { const d = W.doors.get(n.slice(5)); if (!d.locked && d.open < 0.1) { st.taughtDoor = true; h('door'); } } }
  function update() { if (!st.playing) return; S.seconds += ctx.time.dt; refresh();
    if (O.grip?.active) { phoneDown(); phoneFree = Math.max(phoneFree, ctx.time.now + 1.2); }   // his hand is on a door: no phone in it, and none comes
    if (phoneUp && PL.speed > 0.8 && ctx.time.now > phoneFrom + 3.5) phoneUp -= ctx.time.dt * 1.5;   // who walks on has read it
    mail(); pocket(); teach(); nudge(ctx.time.dt); if (seated) { const q = ctx.input.state; O.things.get('sofa').enabled = false; if (dying) seated = null; else if (ctx.time.now > seated.t + 1 && (Math.hypot(q.forward, q.right) > 0.3 || ctx.input.pressed('use')) && PL.controlled) rise(); } else O.things.get('sofa').enabled = st.mode === 'walk' || !S.ending; const I = ctx.input; if (I.pressed('light') && PL.controlled) PL.torch(!PL.torchOn); if (I.pressed('card') && st.mode !== 'walk' && !O.holding) showCard(!cardUp, S.back ? 1 : 0); if (I.pressed('phone') && !O.holding) { if (phoneUp > ctx.time.now) phoneUp = 0; else if (!noPhone()) showPhone(8); if (!phoneUp) ctx.hands.hold(cardUp ? 'card' : rest()); }
    if (phoneUp && O.near && objective.targets.some((t) => t.id === O.near)) phoneUp = Math.min(phoneUp, ctx.time.now + 0.25); // the phone goes down when the hand is needed
    if (phoneUp && ctx.time.now > phoneUp) { phoneUp = 0; if (S.chapter < 2 && !ctx.flags.look) ctx.ui.hint?.('phone'); ctx.hands.hold(cardUp ? 'card' : rest()); } if (cardUp && O.holding) showCard(false); }
  go.fresh = fresh;
  return st;
}
