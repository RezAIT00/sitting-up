"""Inspect the middle sheet from just next to the torch after the drop."""
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
frames=np.load(root/'tmp/up/fall_motion.npy')
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.threads_mode='FIXED';s.render.threads=4
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=5;s.cycles.use_denoising=True
s.render.resolution_percentage=100;s.render.resolution_x=1216;s.render.resolution_y=684
s.world=bpy.data.worlds.new('Window');s.world.color=(.016,.023,.037)
def material(name,base,norm,rough,scale=1):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    nodes=mat.node_tree.nodes;link=mat.node_tree.links.new;b=nodes['Principled BSDF']
    for f,n in [(base,False),(norm,True)]:
        t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(root/f))
        if n:
            t.image.colorspace_settings.name='Non-Color'
            q=nodes.new('ShaderNodeNormalMap');q.inputs[0].default_value=.46
            link(t.outputs[0],q.inputs['Color']);link(q.outputs[0],b.inputs['Normal'])
        else:
            k=nodes.new('ShaderNodeMixRGB');k.blend_type='MULTIPLY';k.inputs[0].default_value=1
            k.inputs[2].default_value=(scale,.968*scale,.894*scale,1)
            link(t.outputs[0],k.inputs[1]);link(k.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough
    return mat
bpy.ops.mesh.primitive_plane_add(size=9,location=(0,1.5,0))
slab=bpy.context.object
slab.data.materials.append(material('Slab','blender/house/maps/concrete_c.jpg','blender/house/maps/concrete_n.png',.88))
for v in slab.data.uv_layers.active.data:v.uv*=3.2
n,h,w,_=frames.shape
g=bpy.data.meshes.new('Line two')
g.from_pydata(frames[-1].reshape(-1,3).tolist(),[],[(i,i+w,i+w+1,i+1) for i in (r*w+c for r in range(h-1) for c in range(w-1))])
g.polygons.foreach_set('use_smooth',np.ones(len(g.polygons),dtype=bool))
v,u=np.mgrid[0:1:complex(h),0:1:complex(w)]
uv=g.uv_layers.new();idx=np.empty(len(g.loops),dtype='i');g.loops.foreach_get('vertex_index',idx)
uv.data.foreach_set('uv',(np.stack((u*2.913,(1-v)*1.712),-1).reshape(-1,2)[idx]*3.46).astype('f').ravel())
o=bpy.data.objects.new('Heap',g);s.collection.objects.link(o)
o.modifiers.new('Folds','SUBSURF').render_levels=1
g.materials.append(material('Damp','game/assets/nana/cotton.webp','game/assets/nana/cotton-n.webp',.76,.74))
def look(ob,p,q):
    ob.location=p;ob.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Eye',bpy.data.cameras.new('Eye'));s.collection.objects.link(cam);s.camera=cam
cam.data.lens=26
look(cam,(-1.62,.30,1.39),(0,1.35,.08))
for i,(loc,target,color,power,width) in enumerate([((-.9,.76,.97),(0,.69,0),(1,.91,.76),17,.038),((-.91,2.15,2.04),(0,1,0),(1,.57,.28),26,1.25),((1.36,1.03,.86),(0,1.34,0),(.44,.6,1),9,.72)]):
    l=bpy.data.lights.new('Beam','AREA' if i else 'SPOT');l.energy=power;l.color=color
    if i:l.size=width
    else:l.shadow_soft_size=.031;l.spot_size=1;l.spot_blend=.80
    a=bpy.data.objects.new('Light',l);s.collection.objects.link(a);look(a,loc,target)
for j,name in [(-1,'heap'),(10,'fall'),(-1,'hem')]:
    if name=='hem':
        look(cam,(-.59,.85,.38),(-.075,.98,.075));cam.data.lens=31
    g.vertices.foreach_set('co',frames[j].ravel());g.update()
    s.render.filepath=str(root/'review/UP'/('fall7-'+name+'.png'))
    bpy.ops.render.render(write_still=True)
