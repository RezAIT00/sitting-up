"""Transfer the real cabinet tube's diffuse field to each wet-cotton pose.
Run in Blender with the preview lane. Coordinates are in metres, +Z to the eye.
"""
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
tmp=Path(__file__).resolve().parents[2]/'tmp/up'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.threads_mode='FIXED';s.render.threads=4
s.render.engine='CYCLES';s.cycles.device='CPU'
s.cycles.samples=24;s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=3
s.cycles.diffuse_bounces=2;s.cycles.seed=846
s.world=bpy.data.worlds.new('Ceramic bounce');s.world.color=(.006,)*3
frames=np.load(tmp/'veil_frames.npy')
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
# The hands and head advance as a unit. Keep the impression itself unchanged.
# Remaining slack comes from the returns at the sides, suspenders and apron.
for i in (1,2):
    x,y,z,v=frames[i]
    z+=.094*smooth((.305-abs(x))/.076)*smooth((y+.326)/.154)*smooth((.368-y)/.13)
np.save(tmp/'strike6.npy',frames)
n,_,h,w=frames.shape
g=bpy.data.meshes.new('Cotton')
g.from_pydata(frames[0,:3].reshape(3,-1).T.tolist(),[],[(i,i+w,i+w+1,i+1) for i in (j*w+k for j in range(h-1) for k in range(w-1))])
g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool))
ob=bpy.data.objects.new('Cover',g);s.collection.objects.link(ob)
m=bpy.data.materials.new('White diffuse receiver')
m.use_nodes=True;nodes=m.node_tree.nodes
diff=nodes.new('ShaderNodeBsdfDiffuse');diff.inputs[0].default_value=(.78,.78,.78,1.)
m.node_tree.links.new(diff.outputs[0],nodes['Material Output'].inputs[0]);g.materials.append(m)
bpy.context.view_layer.objects.active=ob;ob.select_set(True)
attr=g.color_attributes.new(name='Tube',type='FLOAT_COLOR',domain='POINT')
g.color_attributes.active_color=attr
s.render.bake.target='VERTEX_COLORS'
tube=bpy.data.lights.new('Fluorescent diffuser','AREA')
tube.shape='RECTANGLE';tube.size=.396;tube.size_y=.038;tube.energy=2.2
lamp=bpy.data.objects.new('Strip',tube);s.collection.objects.link(lamp)
lamp.location=(-.103,.493,.322)
lamp.rotation_euler=(Vector((0,.003,.170))-lamp.location).to_track_quat('-Z','Y').to_euler()
rgba=np.zeros((w*h,4),np.float32)
def transfer(i,label):
    g.vertices.foreach_set('co',np.ascontiguousarray(frames[i,:3].reshape(3,-1).T).ravel());g.update()
    bpy.context.view_layer.update()
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS')
    attr.data.foreach_get('color',rgba.ravel())
    value=rgba[:,:3].mean(1).reshape(h,w)
    print(label,'pose',i,'range',np.percentile(value,[0,1,10,50,80,95,100]),flush=True)
    assert np.isfinite(value).all() and np.ptp(value)>.008
    np.save(tmp/(label+'%d.npy'%i),value)

for i in (2,1,0,3,4):transfer(i,'tube')
# A secondary transfer from a broad piece of glazed wall next to
# the basin. This is a proxy for light reflected from the ceramic.
lamp.location=(-.514,-.217,.38)
lamp.rotation_euler=(Vector((0,-.098,.18))-lamp.location).to_track_quat('-Z','Y').to_euler()
tube.size=.235;tube.size_y=.282;tube.energy=1.35
for i in (2,1):transfer(i,'tile')

