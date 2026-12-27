// Check that the actual moving doorway, rather than the shared reference
// material on the bathroom window or street light, got the private map.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { MeshoptDecoder } from '../../game/vendor/three/jsm/libs/meshopt_decoder.module.js'
const folder = new URL('../../game/assets/rooms/', import.meta.url)
const infos = { hall:['dy_front','iris',.475,1.4895,-.54116,.784845],landing:['dy_bath','reed',.375,1.4715,.464,.879] }
await MeshoptDecoder.ready
const match = process.argv.includes('--new')?'index_new.json':'index.json'
const index = JSON.parse(fs.readFileSync(new URL(match,folder),'utf8'))
for (const [room,[door,plate,x,z,w,h]] of Object.entries(infos)) {
  if (process.argv.some(x=>x in infos)&&!process.argv.includes(room)) continue
  const file = index[room].file, buf = fs.readFileSync(room==='hall' && process.argv.includes('--staged') ? new URL('./doortry/hall.glb', import.meta.url) : new URL(file,folder))
  const jsonLength = buf.readUInt32LE(12)
  const g = JSON.parse(buf.toString('utf8',20,20+jsonLength)), bin=buf.subarray(28+jsonLength)
  const attrs=(key,size)=>{
    const a=g.accessors[key],v=g.bufferViews[a.bufferView]
    const c=v.extensions?.EXT_meshopt_compression
    let bytes
    if (c) {
      bytes = new Uint8Array(v.byteLength)
      MeshoptDecoder.decodeGltfBuffer(bytes,c.count,c.byteStride,bin.subarray(c.byteOffset,c.byteOffset+c.byteLength),c.mode,c.filter)
    } else bytes=bin.subarray(v.byteOffset,v.byteOffset+v.byteLength)
    assert.equal(a.componentType,5126)
    assert.equal(v.byteStride??size*4,size*4)
    return new Float32Array(bytes.buffer,bytes.byteOffset+(a.byteOffset??0),size*a.count)
  }
  const name='house_'+plate+'_frost'
  const k=g.materials.findIndex(m=>m.name===name)
  assert(k!==-1,'Waiting for '+name+' in '+file)
  const mat=g.materials[k]
  assert.equal(mat.extras?.kind,'frost')
  let total=0
  for(const t of [mat.pbrMetallicRoughness.baseColorTexture,mat.pbrMetallicRoughness.metallicRoughnessTexture,mat.normalTexture]) {
    const a=g.textures[t.index]
    const uri=g.images[a.source??a.extensions.KHR_texture_basisu.source].uri
    const bytes=fs.statSync(new URL(uri,folder)).size
    console.log(name,uri,bytes)
    total+=bytes
  }
  const isPane=p=>p.material===k
  const nodes=g.nodes.filter(n=>n.mesh!==undefined&&g.meshes[n.mesh].primitives.some(isPane))
  assert.deepEqual(nodes.map(n=>n.name),[door])
  let count=0,err=0
  for (const p of g.meshes[nodes[0].mesh].primitives.filter(isPane)) {
    const pos=attrs(p.attributes.POSITION,3),uv=attrs(p.attributes.TEXCOORD_0,2)
    for(let j=0;j<pos.length/3;j++){
      err=Math.max(err,Math.abs(.5+(pos[3*j]-x)/w-uv[j*2]),Math.abs(.5-(pos[3*j+1]-z)/h-uv[j*2+1]))
      count++
    }
  }
  assert(count>=4 && err<.001,'Wrong position / UV, max error '+err)
  console.log('PASS',file,index[room].state,door,count,'vertices',err,'worst UV drift',total,'texture bytes')
}
