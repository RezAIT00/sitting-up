// CHECK: who else is on the graphics card. The shared queue lives outside this folder, so its place is not written here:
// environment CARD_TURN, or the file tmp/check/turn.txt. Without either the answer is empty and everything goes on.
import fs from 'node:fs'; import path from 'node:path'; import { spawnSync } from 'node:child_process'; import { ROOT } from '../serve.mjs';
const where = () => { try { return process.env.CARD_TURN || fs.readFileSync(path.join(ROOT, 'tmp/check/turn.txt'), 'utf8').trim(); } catch { return ''; } };
export const cardStatus = () => { const w = where(); return w ? spawnSync(process.execPath, [w, '--status'], { encoding: 'utf8', windowsHide: true }).stdout ?? '' : ''; };
