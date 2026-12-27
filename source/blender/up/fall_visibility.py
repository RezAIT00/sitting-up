"""Visibility of both faces of the moving cloth within 18 cm of each sample."""
from pathlib import Path
import bpy,numpy as np
root=Path(__file__).resolve().parents[2]
tmp=root/'tmp/up'
frames=np.load(tmp/'fall_motion.npy')
n,h,w,_=frames.shape
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU'
s.render.threads_mode='FIXED';s.render.threads=4
s.cycles.samples=12;s.cycles.use_adaptive_sampling=False
bpy.ops.mesh.primitive_plane_add(size=9,location=(0,1.5,0))
bpy.context.object.select_set(False)
g=bpy.data.meshes.new('Scatter')
g.from_pydata(frames[0].reshape(-1,3).tolist(),[],[(i,i+w,i+w+1,i+1) for i in (r*w+c for r in range(h-1) for c in range(w-1))])
g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool))
o=bpy.data.objects.new('Drop',g);s.collection.objects.link(o)
mat=bpy.data.materials.new('Bounce');mat.use_nodes=True
g.materials.append(mat)
node=mat.node_tree.nodes;link=mat.node_tree.links.new
bright=node.new('ShaderNodeMath');bright.operation='MAXIMUM'
for i in range(2):
    b=node.new('ShaderNodeAmbientOcclusion');b.inside=bool(i);b.samples=8
    b.inputs['Distance'].default_value=.18
    link(b.outputs['AO'],bright.inputs[i])
emit=node.new('ShaderNodeEmission');link(bright.outputs[0],emit.inputs[0]);link(emit.outputs[0],node['Material Output'].inputs[0])
a=g.color_attributes.new(name='AO',type='FLOAT_COLOR',domain='POINT');g.color_attributes.active_color=a
bpy.context.view_layer.objects.active=o;o.select_set(True)
s.render.bake.target='VERTEX_COLORS'
result=[]
for i,p in enumerate(frames):
    g.vertices.foreach_set('co',p.ravel());g.update()
    bpy.context.view_layer.update()
    bpy.ops.object.bake(type='EMIT',target='VERTEX_COLORS')
    rgba=np.zeros((h*w,4),np.float32);a.data.foreach_get('color',rgba.ravel())
    result.append(rgba[:,0].reshape(h,w))
    print(i,np.percentile(result[-1],[0,10,50,90,100]),flush=True)
np.save(tmp/'fall_visibility.npy',np.stack(result))
