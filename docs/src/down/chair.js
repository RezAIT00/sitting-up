// SCARES owns the one-second hold, the 0.90 s drop and the pulled chair's transform.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const source = name => new URL('../../assets/down/' + name, import.meta.url).href;
const frames = 28;

// Keep the mouse and the torch responsive. The cloth solver runs offline in Blender.
export async function load(ctx) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const [asset, map, normalMap] = await Promise.all([
    loader.loadAsync(source('chair.glb')),
    ctx.engine.texture(source('hem.webp'), { srgb: true, flipY: false, repeat: false }),
    ctx.engine.texture(source('hem_n.webp'), { srgb: false, flipY: false, repeat: false })
  ]);
  const mesh = asset.scene.getObjectByName('fx_sinking');
  const weights = mesh?.morphTargetInfluences;
  if (!mesh?.isMesh || weights?.length !== frames || mesh.geometry.morphAttributes.normal?.length !== frames) {
    throw new Error('Incomplete kitchen chair animation');
  }
  mesh.removeFromParent();
  mesh.visible = false;
  mesh.frustumCulled = false;
  const material = mesh.material;
  material.name = 'fx_linen_sheet';
  material.side = THREE.DoubleSide;
  material.map = map;
  material.normalMap = normalMap;
  material.normalScale.set(.82, .82);
  material.userData.translucency = .25;
  material.needsUpdate = true;
  // Maps belong to the room texture cache. SCARES disposes each shot's geometry.
  mesh.geometry.addEventListener('dispose', () => material.dispose());
  let last = -1;
  function sample(t) {
    const frame = Math.min(1, Math.max(0, t)) * (frames - 1);
    if (frame === last) return;
    last = frame;
    const i = Math.min(Math.floor(frame), frames - 2);
    weights.fill(0);
    weights[i] = 1 - (frame - i);
    weights[i + 1] = frame - i;
  }
  sample(0);
  return { mesh, sample };
}
