"""Cycles proof of the game multiplier in flat light, at the eye and farther back."""
import bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=3
s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_percentage=100;s.render.resolution_x=1280;s.render.resolution_y=720
s.world=bpy.data.worlds.new('Black');s.world.color=(.006,.009,.006)
s.view_settings.view_transform='Standard'
frames=np.load(root/'tmp/up/strike_frames.npy')
_,_,h,w=frames.shape
g=bpy.data.meshes.new('Cotton')
g.from_pydata(frames[0,:3].reshape(3,-1).T.tolist(),[],[(i,i+w,i+w+1,i+1) for i in (j*w+k for j in range(h-1) for k in range(w-1))])
uv=g.uv_layers.new()
idx=np.empty(len(g.loops),dtype='i');g.loops.foreach_get('vertex_index',idx)
uv.data.foreach_set('uv',(((frames[0,:2].reshape(2,-1).T[idx]+[.344,.43])*3.46).astype('f')).ravel())
a=g.color_attributes.new(name='Tube',type='FLOAT_COLOR',domain='POINT')
o=bpy.data.objects.new('Cover',g);s.collection.objects.link(o)
m=bpy.data.materials.new('Receiver');m.use_nodes=True;g.materials.append(m)
nodes=m.node_tree.nodes;link=m.node_tree.links.new
cotton=nodes.new('ShaderNodeTexImage');cotton.image=bpy.data.images.load(str(root/'game/assets/nana/cotton.webp'))
att=nodes.new('ShaderNodeVertexColor');att.layer_name=a.name
mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
link(cotton.outputs[0],mix.inputs[1]);link(att.outputs[0],mix.inputs[2])
d=nodes.new('ShaderNodeEmission');d.inputs[1].default_value=.32
link(mix.outputs[0],d.inputs[0]);link(d.outputs[0],nodes['Material Output'].inputs[0])
cam=bpy.data.objects.new('Eye',bpy.data.cameras.new('Eye'))
s.collection.objects.link(cam);s.camera=cam
for i,name,depth in [(2,'peak',.456),(1,'hit',.456),(2,'far',.671)]:
    g.vertices.foreach_set('co',np.ascontiguousarray(frames[i,:3].reshape(3,-1).T).ravel())
    a.data.foreach_set('color',(frames[i,3].reshape(-1,1)*np.array([[.88,1,.72,1]],dtype='f')).ravel())
    g.update()
    cam.location=(.003,.022,depth)
    cam.data.lens=16.33 if depth<.5 else 19.45
    s.render.filepath=str(root/'review/UP'/('proof6-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
