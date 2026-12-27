// CHECK: one short number for the shape of a room: corners, light coordinates and the place of every part, never materials or pictures. Same number = the baked light still fits.
import fs from 'node:fs'; import { createHash } from 'node:crypto'; import { fileURLToPath } from 'node:url';
export function shape(file) {
  const b = fs.readFileSync(file), n = b.readUInt32LE(12), J = JSON.parse(b.subarray(20, 20 + n).toString()), body = b.subarray(28 + n), h = createHash('sha1');
  const acc = (i) => { if (i === undefined) return h.update('none'); const a = J.accessors[i], v = J.bufferViews[a.bufferView], c = v.extensions?.EXT_meshopt_compression ?? v.extensions?.KHR_meshopt_compression ?? v, o = c.byteOffset ?? 0; h.update(`${a.count} ${a.componentType} ${a.type} ${a.byteOffset ?? 0} `); h.update(body.subarray(o, o + c.byteLength)); };
  for (const node of J.nodes ?? []) { h.update(JSON.stringify([node.name, node.translation, node.rotation, node.scale, node.matrix, node.children])); if (node.mesh === undefined) continue;
    for (const p of J.meshes[node.mesh].primitives) { acc(p.attributes.POSITION); acc(p.attributes.TEXCOORD_1); acc(p.indices); } }
  return h.digest('hex').slice(0, 12);
}
if (process.argv[1] === fileURLToPath(import.meta.url)) for (const f of process.argv.slice(2)) console.log(shape(f), f);
