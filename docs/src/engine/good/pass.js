// Full-screen passes.
import * as THREE from 'three';
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
const mesh = new THREE.Mesh(geo, null); mesh.frustumCulled = false; const scene = new THREE.Scene(); scene.add(mesh); scene.matrixWorldAutoUpdate = false;
export const FSV = 'out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }';
export function fsMaterial(frag, uniforms, o = {}) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: FSV, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...o });
}
export function run(renderer, material, target = null, layer = 0, mip = 0) {
  mesh.material = material; const old = renderer.autoClear; renderer.autoClear = false;
  renderer.setRenderTarget(target, layer, mip); renderer.render(scene, cam); renderer.autoClear = old;
}
export function custom(renderer, sc, target, clear = false) { const old = renderer.autoClear; renderer.autoClear = clear; renderer.setRenderTarget(target); renderer.render(sc, cam); renderer.autoClear = old; }
