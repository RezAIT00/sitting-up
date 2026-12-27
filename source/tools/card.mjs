#!/usr/bin/env node
// SITTING UP's share of the graphics card (MANAGER owns this file).
//   node tools/card.mjs --name <lane> [--max-minutes N] -- <command>      same arguments and exit codes as D:/demos/_gpu/turn.mjs
//   node tools/card.mjs --status
// While tools/lanes.json has "share" ({"turnMinutes":2,"restPerRun":2,"minRestSeconds":60}) only one of our jobs is in the PC's queue,
// for at most turnMinutes, and afterwards the card gets restPerRun times as long without us. Pictures and bakes alternate.
// Without "share" every call goes straight to turn.mjs.
import fs from 'node:fs'; import path from 'node:path'; import { spawn, spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), DIR = path.join(HERE, 'card'), Q = path.join(DIR, 'waiting'), STATE = path.join(DIR, 'state.json'), LOCK = path.join(DIR, 'claim.lock'), TURN = 'D:/demos/_gpu/turn.mjs';
fs.mkdirSync(Q, { recursive: true });
const read = (f, d) => { try { return JSON.parse(fs.readFileSync(f, 'utf8').replace(/^\uFEFF/, '')); } catch { return d; } };
const write = (f, v) => { const t = `${f}.${process.pid}.tmp`; fs.writeFileSync(t, JSON.stringify(v)); fs.renameSync(t, f); };
const alive = (p) => { if (!p) return false; try { process.kill(p, 0); return true; } catch (e) { return e.code === 'EPERM'; } }, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const share = () => read(path.join(HERE, 'lanes.json'), {}).share ?? null;
const waiting = () => fs.readdirSync(Q).filter((f) => f.endsWith('.json')).map((f) => ({ f: path.join(Q, f), ...read(path.join(Q, f), {}) })).filter((t) => { if (alive(t.pid)) return true; if (t.pid) try { fs.unlinkSync(t.f); } catch {} return false; }).sort((a, b) => a.at - b.at);
const next = (ts, st) => { const other = ts.find((t) => t.kind !== st.last); return other ?? ts[0]; };
if (process.argv[2] === '--status') { const st = read(STATE, {}); console.log('share', JSON.stringify(share()), '| running', alive(st.pid) ? `${st.last} since ${Math.round((Date.now() - st.from) / 1000)} s` : 'nothing', '| free again in', Math.max(0, Math.round(((st.until ?? 0) - Date.now()) / 1000)), 's'); for (const t of waiting()) console.log('  wait', t.kind, Math.round((Date.now() - t.at) / 1000) + ' s', t.cmd); process.exit(0); }
const a = process.argv.slice(2), dd = a.indexOf('--'); if (dd < 0 || !a[dd + 1]) { console.error('usage: node tools/card.mjs --name <lane> [--max-minutes N] -- <command>'); process.exit(2); }
const opts = a.slice(0, dd), cmd = a.slice(dd + 1), mi = opts.indexOf('--max-minutes'); let max = mi >= 0 ? parseFloat(opts[mi + 1]) : 15; const name = opts[opts.indexOf('--name') + 1], kind = cmd.join(' ').includes('worker.mjs') ? 'look' : 'bake';
const file = path.join(Q, `${Date.now()}-${process.pid}.json`); let child = null; const clean = () => { try { fs.unlinkSync(file); } catch {} }; process.on('exit', clean);
for (const s of ['SIGINT', 'SIGTERM', 'SIGBREAK', 'SIGHUP']) process.on(s, () => { if (child) spawnSync('taskkill', ['/PID', String(child.pid), '/T', '/F'], { stdio: 'ignore', windowsHide: true }); process.exit(130); });
let mine = false;
if (share()) {
  write(file, { pid: process.pid, at: Date.now(), kind, cmd: cmd.join(' ').slice(-90) }); let said = 0; const t0 = Date.now();
  while (share() && !mine) {
    let got = false; try { fs.mkdirSync(LOCK); got = true; } catch { try { if (Date.now() - fs.statSync(LOCK).mtimeMs > 10000) fs.rmdirSync(LOCK); } catch {} }
    if (got) try { const st = read(STATE, {}); if (!alive(st.pid) && Date.now() >= (st.until ?? 0) && next(waiting(), st)?.pid === process.pid) { write(STATE, { last: kind, pid: process.pid, from: Date.now(), until: Date.now() + 6e4 }); mine = true; } } finally { try { fs.rmdirSync(LOCK); } catch {} }
    if (!mine) { if (Date.now() - said > 60000) { const st = read(STATE, {}); console.error(`[turn] ${name}: waiting ${Math.round((Date.now() - t0) / 1000)} s for our share of the card (another project goes first; free again in ${Math.max(0, Math.round(((st.until ?? 0) - Date.now()) / 1000))} s)`); said = Date.now(); } await sleep(1500 + Math.random() * 500); }
  }
  clean(); const s = share(); if (s) max = Math.min(max, s.turnMinutes);
}
const c = [...cmd]; if (mine && /blender/i.test(c[0]) && !c.includes('--threads') && !c.includes('-t')) c.splice(1, 0, '--threads', '4');
child = spawn(process.execPath, [TURN, '--name', name, '--max-minutes', String(max), '--', ...c], { stdio: ['inherit', 'inherit', 'pipe'], windowsHide: true }); let ran = 0;
child.stderr.on('data', (d) => { if (!ran && /your turn/.test(String(d))) ran = Date.now(); process.stderr.write(d); });
const code = await new Promise((r) => child.on('close', (x) => r(x ?? 1)));
if (mine) { const s = share() ?? {}, ms = ran ? Date.now() - ran : 0; write(STATE, { last: kind, pid: 0, from: ran, ran: Math.round(ms / 1000), until: s.turnMinutes ? Date.now() + Math.max((s.minRestSeconds ?? 60) * 1000, ms * (s.restPerRun ?? 2)) : 0 }); fs.appendFileSync(path.join(DIR, 'turns.log'), `${new Date().toISOString()} ${kind} ran ${Math.round(ms / 1000)} s code ${code}\n`); }
process.exit(code);
