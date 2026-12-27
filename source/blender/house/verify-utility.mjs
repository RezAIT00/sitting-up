// Check game-facing contracts after either an unbaked export or the lighting pass.
import fs from 'node:fs'
import assert from 'node:assert/strict'
const dir = new URL('../../game/assets/rooms/', import.meta.url)
const live = process.argv.includes('--live')
const src = JSON.parse(fs.readFileSync(new URL(live ? 'index.json' : 'index_new.json', dir)))
const index = src.rooms || src
for (const room of ['mudroom', 'basement']) {
  const {file, state} = index[room]
  const path = new URL(file, dir)
  const bytes = fs.readFileSync(path)
  assert.equal(bytes.toString('ascii', 0, 4), 'glTF')
  const g = JSON.parse(bytes.toString('utf8', 20, 20 + bytes.readUInt32LE(12)))
  const nodes = new Map(g.nodes.map(node => [node.name, node]))
  const materials = new Map(g.materials.map(m => [m.name, m]))
  const links = new Set([...g.images.map(t => t.uri), ...g.materials.map(t => t.extras?.macro)].filter(Boolean))
  for (const uri of links) {
    assert(!/^([a-z]+:|[/\\])/i.test(uri), 'Absolute path in ' + file)
    assert(fs.existsSync(new URL(uri, path)), 'Missing image ' + uri)
  }
  const node = id => {
    assert(nodes.has(id), 'Missing ' + id)
    return nodes.get(id)
  }
  const bounds = (id, material) => {
    const n = node(id)
    const p = g.meshes[n.mesh].primitives.find(p => g.materials[p.material].name === material)
    assert(p, id + ' missing ' + material)
    return g.accessors[p.attributes.POSITION]
  }
  const decal = name => {
    const m = materials.get(name)
    assert.equal(m?.alphaMode, 'BLEND')
    assert.equal(m.extras.kind, 'decal')
    assert(m.pbrMetallicRoughness.baseColorTexture)
  }
  if (room === 'basement') {
    for (const name of ['ac_fusebox', 'dy_fusebox_door', 'mi_basement', 'co_basement_sled', 'co_basement_chair']) node(name)
    for (let i = 1; i <= 10; ++i) node('dy_breaker_' + i)
    // Keep the route from the breaker aisle to the silvering unobstructed.
    const obstacle = id => {
      const p = g.meshes[node(id).mesh].primitives[0]
      return g.accessors[p.attributes.POSITION]
    }
    const sled = obstacle('co_basement_sled')
    const shelf = obstacle('co_basement_shelves')
    assert(sled.min[0] - shelf.max[0] > .45, 'Sled blocks mirror approach')
    assert(-shelf.max[2] - 1.05 > .23, 'Canning shelf obstructs the mirror spot')
    const fire = bounds('la_furnace_1', 'house_fire')
    assert(fire.min[0] > 1.44 && fire.max[0] < 1.49)
    assert.equal(materials.get('house_mica_glass').extras.kind, 'glass')
    decal('house_web_decal')
    decal('house_lampblack_decal')
    const webs = bounds('st_basement_decals', 'house_web_decal')
    assert(webs.min[1] >= -.646, 'Cobweb inside head clearance')
  } else {
    node('co_mudroom_salt')
    node('dy_back_knob')
    node('dy_mudroom_knob')
    decal('house_thaw_decal')
    for (let i = 1; i <= 6; ++i) {
      const coat = node('dy_coat' + i)
      assert(coat.extras.wanders)
      assert.equal(!!coat.extras.initially_hidden, i === 6)
      assert(Math.abs(coat.translation[1] - 1.754) < .0003)
      assert(Math.abs(coat.translation[2] + 7.195 + .256 * (i - 1)) < .0003)
    }
  }
  assert(materials.has('house_label_thin'))
  console.log('PASS', file, state, nodes.size, 'nodes,', links.size, 'images')
}
