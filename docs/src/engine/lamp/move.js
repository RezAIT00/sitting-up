// Places: only what moved is worked out again (three does all of it anew in every frame). Somebody may also have moved a thing, asked for its place and put it back: the result is compared too
import * as THREE from 'three';
const plain = THREE.Object3D.prototype.updateMatrixWorld;
export const counted = { seen: 0, done: 0 };      // objects looked at and worked out in this frame
export function move(o, force) {
  if (o.updateMatrixWorld !== plain && !o.userData.house && !o.isScene) { o.updateMatrixWorld(force); return; }
  if (!force && ((o.still !== undefined && o.children.length === o.still) || o.userData.batches)) return;      // a finished room; the melted shapes, whose places are in batch.js's own table
  counted.seen++; const e = o.matrixWorld.elements;
  if (o.matrixAutoUpdate) {
    const p = o.position, q = o.quaternion, s = o.scale; let w = o.eWas;
    if (force || !w || o.matrixWorldNeedsUpdate || o.eUnder !== o.parent || w[0] !== p.x || w[1] !== p.y || w[2] !== p.z || w[3] !== q.x || w[4] !== q.y || w[5] !== q.z || w[6] !== q.w || w[7] !== s.x || w[8] !== s.y || w[9] !== s.z || w[10] !== e[12] || w[11] !== e[13] || w[12] !== e[14] || w[13] !== e[0] || w[14] !== e[5] || w[15] !== e[10]) {
      counted.done++; o.updateMatrix(); if (o.matrixWorldAutoUpdate) { if (o.parent) o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix); else o.matrixWorld.copy(o.matrix); } o.matrixWorldNeedsUpdate = false; force = true;
      w = o.eWas ??= new Float64Array(16); w[0] = p.x; w[1] = p.y; w[2] = p.z; w[3] = q.x; w[4] = q.y; w[5] = q.z; w[6] = q.w; w[7] = s.x; w[8] = s.y; w[9] = s.z; w[10] = e[12]; w[11] = e[13]; w[12] = e[14]; w[13] = e[0]; w[14] = e[5]; w[15] = e[10]; o.eUnder = o.parent;
    }
  } else if (o.matrixWorldNeedsUpdate || force) { if (o.matrixWorldAutoUpdate) { if (o.parent) o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix); else o.matrixWorld.copy(o.matrix); } o.matrixWorldNeedsUpdate = false; force = true; }
  const c = o.children; for (let i = 0; i < c.length; i++) move(c[i], force);
}
