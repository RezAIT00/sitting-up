"""Raking light study of the unlit pressure data. Nothing added behind the cloth."""
from pathlib import Path
import sys,os,bpy,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.threads_mode='FIXED';sc.render.threads=4
sc.render.engine='CYCLES'
sc.cycles.samples=4;sc.cycles.device='CPU';sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.render.resolution_x=1104;sc.render.resolution_y=826
sc.world=bpy.data.worlds.new("Overcast")
sc.world.color=(.078,.094,.121)
def look(o,pos,target):
    o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
sc.collection.objects.link(cam);sc.camera=cam
cam.data.lens=39
near='--' in sys.argv and 'near' in sys.argv
cam.location=(.054,-.018,.813)
cam.rotation_euler=(.027,.082,-.01)
for i,pos,power,size,color in [(0,(-.425,.372,.289),6.2,.222,(1,.86,.69)), (1,(.55,.074,.41),1.6,.32,(.57,.73,1.))]:
    l=bpy.data.lights.new('Sconce','AREA');l.energy=power;l.size=size;l.color=color
    ob=bpy.data.objects.new('Light',l);sc.collection.objects.link(ob)
    look(ob,pos,(0,0,.093))
if near:
    sc.render.resolution_x=1280;sc.render.resolution_y=720
    cam.location=(.005,.028,.411);cam.rotation_euler=(0,0,0);cam.data.lens=17
    for o in sc.objects:
        if o.type=='LIGHT':
            if o.data.energy>3:
                look(o,(0,.491,.226),(0,0,.061))
                o.data.shape='RECTANGLE';o.data.size=.46;o.data.size_y=.043
                o.data.color=(.81,.92,.71);o.data.energy=2.2
            else:o.data.energy=.15
frames=np.load(root/'tmp/up/veil_frames.npy')
_,_,h,w=frames.shape
mesh=bpy.data.meshes.new('Cotton')
mesh.from_pydata(frames[0,:3].reshape(3,-1).T.tolist(),[],[(i,i+w,i+w+1,i+1) for i in (j*w+k for j in range(h-1) for k in range(w-1))])
mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
uv=mesh.uv_layers.new()
idx=np.empty(len(mesh.loops),dtype='i');mesh.loops.foreach_get('vertex_index',idx)
uv.data.foreach_set('uv',(((frames[0,:2].reshape(2,-1).T[idx]+[.344,.43])*3.46).astype('f')).ravel())
o=bpy.data.objects.new('opal_cabinet',mesh);sc.collection.objects.link(o)
mat=bpy.data.materials.new('Worn cotton');mat.use_nodes=True
nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
main=nodes['Principled BSDF'];main.inputs['Roughness'].default_value=.82
for file,n in [('cotton.webp',False),('cotton-n.webp',True)]:
    t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(root/'game/assets/nana'/file))
    if n:
        t.image.colorspace_settings.name='Non-Color'
        nr=nodes.new('ShaderNodeNormalMap');nr.inputs[0].default_value=.38;link(t.outputs[0],nr.inputs[1]);link(nr.outputs[0],main.inputs['Normal'])
    else:link(t.outputs[0],main.inputs['Base Color'])
mesh.materials.append(mat)
for i,s in ([(2,'close-open'),(1,'close-shut')] if near else [(2,'open'),(1,'closed'),(3,'return'),(0,'still')]):
    mesh.vertices.foreach_set('co',np.ascontiguousarray(frames[i,:3].reshape(3,-1).T).ravel());mesh.update()
    sc.render.filepath=str(root/'review/UP'/('bath-'+s+'.png'))
    bpy.ops.render.render(write_still=True)
