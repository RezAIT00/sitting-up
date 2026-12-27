// ENGINE: the door. Everybody gets good/ = the last version that passed the picture test in the real game.
// New work lives in next/ and is only loaded with ?engine=next, so one bad shader never stops the others. ?engine=last = the good version before this one. Promote: tmp/engine/promote.sh
const pick = () => (/[?&]engine=(next|last|lamp)\b/.exec(globalThis.location?.search ?? '')?.[1] ?? 'good');
export async function init(ctx) { const v = pick(), m = await import(`./${v}/index.js`), e = await m.init(ctx); if (e) e.version = v; return e; }
