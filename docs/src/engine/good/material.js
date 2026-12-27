// Turns any MeshStandard/Basic/Lambert/Phong material into ours. The original stays the master: whoever changes its colour, map or
// emissive later sees the change in the picture (sync runs every frame).
import * as THREE from 'three';
import { VERT, FRAG, loose } from './glsl.js';

// how much of the mirroring part of a surface is left: cloth has next to none, skin little. material.userData.specular overrides it
const DULL = { thin: 0.2, sheet: 0.2, skin: 0.55 };
const KIND = /_(glass|frost|shade|thin|sheet|plastic|wet|decal|cut|skin)$/;
export const kindOf = (m) => m.userData?.kind ?? KIND.exec(m.name ?? '')?.[1] ?? null;

const one = (r, g, b) => { const t = new THREE.DataTexture(new Uint16Array([r, g, b, 1].map(THREE.DataUtils.toHalfFloat)), 1, 1, THREE.RGBAFormat, THREE.HalfFloatType); t.needsUpdate = true; return t; }, WHITE = one(1, 1, 1), FLAT = one(0.5, 0.5, 1);   // no picture = neutral picture, so all share one shader

export class Materials {
  constructor(shared, defs) { this.shared = shared; this.block = [shared.block]; this.loose = loose(shared); this.defs = defs; this.cache = new Map(); this.list = []; }
  // o: {lm: room (baked), mesh}   returns {main, depth, rsm}
  get(src, o = {}) {
    const g = o.mesh.geometry, key = [src.uuid, o.lm ? o.lm.id : '', o.own ?? '', g.attributes.uv1 ? 1 : 0, g.attributes.uv2 ? 1 : 0, g.attributes.cottonTransmission ? 1 : 0, g.attributes.hollow ? 1 : 0, o.mesh.layers.mask === 2 ? 1 : 0, o.solid ? 1 : 0].join('|');
    let e = this.cache.get(key); if (e) return e;
    e = this.build(src, o); this.cache.set(key, e); this.list.push(e); this.sync(e); return e;
  }
  build(src, o) {
    const g = o.mesh.geometry, kind = kindOf(src), glass = ['glass', 'plastic'].includes(kind) || (src.transmission ?? 0) > 0.2;
    const own = { uColor: { value: new THREE.Color(1, 1, 1) }, uEmissive: { value: new THREE.Color(0, 0, 0) }, uOpacity: { value: 1 }, uRough: { value: 1 }, uMetal: { value: 0 }, uCut: { value: 0.5 }, uEmW: { value: 1 }, uTrans: { value: src.userData?.translucency ?? ({ thin: 0.6, sheet: 0.45, shade: 0.8, frost: 0.6, skin: 0.3 }[kind] ?? 0) }, uSpec: { value: 1 }, uNrmS: { value: new THREE.Vector2(1, 1) }, uMapM: { value: new THREE.Matrix3() },
      tMap: { value: null }, tAlpha: { value: null }, tNrm: { value: null }, tOrm: { value: null }, tMacro: { value: null }, tEmap: { value: null }, uRoom: { value: o.lm?.index ?? 0 }, uHasW: { value: 0 } };
    const e = { src, kind, side: null, glass, room: o.lm ?? null, own, layer: null, live: o.own !== 'dead', emScale: 1, uv1: !!g.attributes.uv1, uv2: !!g.attributes.uv2, cotton: !!g.attributes.cottonTransmission && !o.lm, hollow: !!g.attributes.hollow && !o.lm, hand: o.mesh.layers.mask === 2 && !o.lm, defs: {} };
    const cut = kind === 'cut' || (src.alphaTest ?? 0) > 0, soft = kind === 'decal' || glass || (src.transparent && !cut && kind !== 'frost'); e.cut = cut; e.soft = soft;
    const uniforms = { ...this.loose, ...own }; if (o.lm?.lm) { uniforms.tLmE = o.lm.lm.tLmE; uniforms.tLmW = o.lm.lm.tLmW; uniforms.uLw = o.lm.lm.uLw; uniforms.uHasW = o.lm.lm.uHasW; uniforms.uLN = { value: o.lm.lm.count }; }
    const mk = (PASS, extra = {}) => new THREE.ShaderMaterial({ name: `${src.name || 'm'}:${PASS}`, glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, uniforms, defines: { PASS, ...this.defs }, side: e.side ?? src.side, vertexColors: !!src.vertexColors, toneMapped: false, ...extra });
    e.main = mk(0, { transparent: soft, depthWrite: soft ? false : src.depthWrite !== false, depthTest: src.depthTest !== false, alphaToCoverage: cut, polygonOffset: kind === 'decal' || src.polygonOffset, polygonOffsetFactor: kind === 'decal' ? -1 : src.polygonOffsetFactor, polygonOffsetUnits: kind === 'decal' ? -2 : src.polygonOffsetUnits,
      ...(glass ? { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } : {}) });
    e.main.userData.sit = e; e.main.src = src; const opt = { transparent: false, alphaToCoverage: cut, polygonOffset: !!src.polygonOffset, polygonOffsetFactor: src.polygonOffsetFactor, polygonOffsetUnits: src.polygonOffsetUnits };
    // the same three once more for batch.js: a program of its own, the same values
    e.batch = () => { if (e.b) return e.b; const b = e.b = { main: mk(0, opt), depth: cut ? mk(1, { side: THREE.DoubleSide }) : null, rsm: cut ? mk(2) : null }; b.main.uniformsGroups = this.block; if (b.rsm) b.rsm.uniformsGroups = this.block; b.main.side = e.main.side; e.ball = Object.values(b).filter(Boolean); for (const m of e.ball) { m.defines = { ...e.main.defines, PASS: m.defines.PASS }; e.all.push(m); } return b; };
    if (soft) { e.depth = e.rsm = this.none ??= Object.assign(new THREE.MeshBasicMaterial(), { visible: false }); }
    else { e.depth = mk(1, { side: THREE.DoubleSide }); e.rsm = mk(2); }
    e.main.uniformsGroups = this.block; if (!soft) e.rsm.uniformsGroups = this.block;
    e.all = soft ? [e.main] : [e.main, e.depth, e.rsm];
    for (const a of ['color', 'emissive', 'emissiveIntensity', 'roughness', 'metalness']) Object.defineProperty(e.main, a, { get: () => src[a], set: (v) => { src[a] = v; }, configurable: true });
    Object.defineProperty(e.main, 'map', { get: () => null, set: (v) => { src.map = v; }, configurable: true });
    return e;
  }
  sync(e) {
    const s = e.src, u = e.own;
    if (s.color) u.uColor.value.copy(s.color); if (s.emissive) u.uEmissive.value.copy(s.emissive).multiplyScalar(s.emissiveIntensity ?? 1); else if (s.isMeshBasicMaterial) { u.uEmissive.value.copy(s.color); u.uColor.value.setRGB(0, 0, 0); }
    u.uOpacity.value = s.opacity ?? 1; u.uRough.value = s.roughness ?? (s.isMeshBasicMaterial ? 1 : 0.8); u.uMetal.value = s.metalness ?? 0; u.uCut.value = s.alphaTest || 0.5; if (s.normalScale) u.uNrmS.value.copy(s.normalScale);
    if (s.userData.translucency !== undefined) u.uTrans.value = s.userData.translucency; u.uSpec.value = s.userData.specular ?? (s.specularIntensity !== undefined && s.specularIntensity !== 1 ? s.specularIntensity : DULL[e.kind] ?? 1);
    e.main.transparent = e.soft || (s.transparent && !e.cut); e.main.visible = s.visible; e.main.side = e.side ?? s.side; if (e.b) { e.b.main.side = e.main.side; e.b.main.visible = e.main.visible; }
    const map = s.map ?? null, orm = s.roughnessMap ?? s.metalnessMap ?? null, em = s.emissiveMap ?? (s.isMeshBasicMaterial ? map : null), macro = e.uv2 ? s.userData.macroMap ?? null : null;
    if (map) { if (map.matrixAutoUpdate) map.updateMatrix(); u.uMapM.value.copy(map.matrix); }
    u.tMap.value = map ?? WHITE; u.tNrm.value = s.normalMap ?? FLAT; u.tOrm.value = orm ?? WHITE; u.tEmap.value = em ?? WHITE; u.tAlpha.value = s.alphaMap ?? WHITE; u.tMacro.value = macro;
    const lm = !!(e.uv1 && e.room?.lm), k = (macro ? 1 : 0) | (lm ? 2 : 0); if (k === e.key) return; e.key = k;
    const d = { HAS_MACRO: !!macro, CUT: e.cut, GLASS: e.glass, FROST: e.kind === 'frost', PLASTIC: e.kind === 'plastic', SKIN: e.kind === 'skin', HAS_UV1: lm, HAS_UV2: !!macro, LM: lm, HAS_COTTON: e.cotton, HAS_HOLLOW: e.hollow, OWN: e.hand };
    for (const m of e.all) { for (const [n, v] of Object.entries(d)) if (v) m.defines[n] = v === true ? '' : v; else delete m.defines[n]; m.needsUpdate = true; }
  }
  // things from the room files hardly ever change: a twelfth of them per frame. Everything else (lamps, hands, card, scares) every frame
  syncAll(all = true) { this.turn = ((this.turn ?? 0) + 1) % 12; const L = this.list; for (let i = 0; i < L.length; i++) if (all || L[i].live || i % 12 === this.turn) this.sync(L[i]); }
}
