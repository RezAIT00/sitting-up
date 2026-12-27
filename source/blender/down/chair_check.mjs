// Decode with the same GLTF and meshopt versions as the game. Write a local,
 // uncompressed series for the Blender intersection check after packing.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { readFile, writeFile } from 'node:fs/promises';
import { strict as assert } from 'node:assert';
const local = new URL('../../review/DOWN/work/', import.meta.url);
const path = process.argv.includes('--game') ? new URL('../../game/assets/down/chair.glb', import.meta.url) : new URL('chair.glb', local);
const bytes = await readFile(path);
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const { scene } = await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
const mesh = scene.getObjectByName('fx_sinking');
assert(mesh?.isMesh);
assert.equal(mesh.material.side, THREE.DoubleSide);
assert.equal(mesh.morphTargetInfluences.length, 28);
assert.equal(mesh.geometry.morphAttributes.normal.length, 28);
assert.deepEqual(mesh.position.toArray(), [0, 0, 0]);
assert.deepEqual(mesh.scale.toArray(), [1, 1, 1]);
const g = mesh.geometry;
const uv = g.attributes.uv, p = new THREE.Vector3();
const xyz = new Float32Array(uv.count * 3 * 28);
const index = new Uint32Array(g.index.array);
const r = Math.PI / 2 - .119, c = Math.cos(r), s = Math.sin(r);
for (let frame = 0; frame < 28; ++frame) {
  mesh.morphTargetInfluences.fill(0);
  mesh.morphTargetInfluences[frame] = 1;
  for (let j = 0; j < uv.count; ++j) {
    mesh.getVertexPosition(j, p);
    const offset = 3 * (frame * uv.count + j);
    xyz[offset] = c * p.x + s * p.z;
    xyz[offset + 1] = s * p.x - c * p.z;
    xyz[offset + 2] = p.y;
    assert(p.y > 0 && p.y < 1.35 && Math.abs(p.x) < 1.36 && Math.abs(p.z) < 1.36);
  }
}
await writeFile(new URL('chair_exact.raw', local), new Uint8Array(xyz.buffer));
await writeFile(new URL('chair_indices.raw', local), new Uint8Array(index.buffer));
console.log('Decoded', uv.count, 'vertices,', index.length / 3, 'triangles, 28 morphs with normals, double sided.', bytes.length, 'bytes');

// Exercise the loader and its two-frame blend without a GPU. Intercept only
// the local GLB read. Browsers transport the same bytes from the asset server.
if (process.argv.includes('--game')) {
  const original = globalThis.fetch;
  globalThis.fetch = async req => {
    assert.equal(req.url ?? req, path.href);
    return new Response(bytes, { headers: { 'Content-Type': 'model/gltf-binary', 'Content-Length': String(bytes.length) } });
  };
  globalThis.ProgressEvent ??= class { constructor(type, fields) { Object.assign(this, fields, { type }); } };
  try {
    const { load } = await import('../../game/src/down/chair.js');
    const textures = [];
    const drop = await load({ engine: { async texture(url, opts) {
      const tex = new THREE.Texture();
      assert.equal(opts.flipY, false);
      assert.equal(opts.repeat, false);
      const bytes = await readFile(new URL(url));
      assert.equal(bytes.toString('ascii', 8, 12), 'WEBP');
      textures.push({ url, srgb: opts.srgb });
      return tex;
    } } });
    assert.equal(textures.length, 2);
    assert(textures.some(t => t.url.endsWith('hem.webp') && t.srgb));
    assert(textures.some(t => t.url.endsWith('hem_n.webp') && !t.srgb));
    assert.equal(drop.mesh.visible, false);
    assert.equal(drop.mesh.parent, null);
    assert.equal(drop.mesh.material.side, THREE.DoubleSide);
    assert.equal(drop.mesh.morphTargetInfluences[0], 1);
    for (let k = -1; k <= 271; k++) {
      drop.sample(k / 270);
      const w = drop.mesh.morphTargetInfluences;
      assert(w.every(x => x >= 0 && x <= 1));
      assert(w.filter(x => x > 0).length <= 2);
      assert.equal(w.reduce((a, b) => a + b), 1);
      const index = w.reduce((a, b, i) => a + i * b, 0);
      assert(Math.abs(index - Math.max(0, Math.min(27, k / 10))) < 1e-6);
    }
    let disposed = false;
    drop.mesh.material.addEventListener('dispose', () => { disposed = true; });
    drop.mesh.geometry.dispose();
    assert(disposed);
    console.log('Playback, texture options, initial visibility, interpolation and release OK.');
  } finally { globalThis.fetch = original; }
}

// As in SCARES, remove the garment, buttons and elbow patch. Check against
// the actual triangles supplied to the renderer, in the same space as the sheet.
const { decode } = await import('./room_mesh.mjs');
const parts = decode('kitchen', n => {
  if (n.name !== 'dy_chair_1') return false;
  assert(!n.rotation && !n.scale, 'Recheck the chair transform');
  return true;
}).filter(p => !/knit|enamel|hardware|elbow/.test(p.name));
assert.deepEqual(parts.map(p => p.name), ['down_timber']);
const [{ ix, pos }] = parts;
const timber = new Float32Array(ix.length * 3);
for (let i = 0; i < ix.length; ++i) {
  const k = ix[i] * 3;
  timber[3 * i] = c * pos[k] + s * pos[k+2];
  timber[3 * i + 1] = s * pos[k] - c * pos[k+2];
  timber[3 * i + 2] = pos[k+1];
}
await writeFile(new URL('chair_wood.raw', local), new Uint8Array(timber.buffer));
console.log(ix.length / 3, 'chair triangles extracted from the game.');
