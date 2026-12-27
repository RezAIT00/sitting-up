// Who and what this house is made of. Short list first, the licence texts that have to come along below. CHECK owns this; sources: downloads/CREDITS.md
const ROOT = new URL('../../', import.meta.url);
const A = [
  ['The house', 'Built, lit, voiced and haunted for this game. Every face, every voice and every photograph on the walls is invented. Nobody in it has ever lived.'],
  ['Her body', 'Uses modified data from Meta Momentum Human Rig (MHR) by Meta Platforms, Inc. and affiliates, Reality Labs. Apache License 2.0, text below. Meta does not endorse this game.'],
  ['Surfaces and small things', 'Poly Haven and ambientCG (Lennart Demes), CC0'],
  ['Carpet and pictures', 'The Metropolitan Museum of Art and the Cleveland Museum of Art, Open Access, CC0. Among them paintings by Lovis Corinth and Gustave Courbet.'],
  ['Recordings', 'Joseph Sardin (BigSoundBank), and SpliceSound, Yuval, mlsulli, PandaKub, knufds, Breviceps and taure (Freesound), CC0'],
  ['Voices, breath and the little music', 'Generated for this game. They belong to no real person.'],
  ['Lettering', 'Medio and Aileron by Sora Sagano (dotcolon), CC0'],
  ['Engine', 'three.js, MIT License, text below. With the decoders meshoptimizer (Arseny Kapoulkine, MIT License), Basis Universal (Binomial LLC, Apache License 2.0) and Draco (Google, Apache License 2.0).'],
];
const FILES = [['Meta Momentum Human Rig', 'assets/nana/MHR-NOTICE.txt'], ['three.js, MIT License', 'vendor/three/LICENSE'], ['Apache License 2.0', 'assets/nana/MHR-LICENSE.txt']];

export function credits(backRow) {
  const c = document.createElement('div'); c.className = 'set on cred'; const h = document.createElement('h3'); h.textContent = 'Made of'; const s = document.createElement('div'); s.className = 'scroll'; s.tabIndex = -1;
  for (const [a, b] of A) { const d = document.createElement('div'); d.className = 'c'; const l = document.createElement('b'), t = document.createElement('p'); l.textContent = a; t.textContent = b; d.append(l, t); s.append(d); }
  for (const [name, f] of FILES) { const d = document.createElement('div'); d.className = 'law'; const l = document.createElement('b'), t = document.createElement('pre'); l.textContent = name; t.textContent = 'game/' + f; d.append(l, t); s.append(d); fetch(new URL(f, ROOT)).then((r) => (r.ok ? r.text() : Promise.reject(new Error(r.status)))).then((x) => (t.textContent = x.trim())).catch(() => {}); }
  c.append(h, s, backRow); return { el: c, scroll: (n) => s.scrollBy({ top: n * innerHeight * .3, behavior: 'smooth' }) };
}
