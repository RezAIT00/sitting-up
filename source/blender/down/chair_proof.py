"""Cycles contact sheet of the actual kitchen chair and sampled cloth positions."""
from pathlib import Path
import bpy,bmesh,numpy as np,sys
from math import *
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[2];out=root/'review'/'DOWN'
args=sys.argv[sys.argv.index('--')+1:];label=args[0];shots=list(map(int,args[1].split(',')))
facing=float(args[2]) if len(args)>2 else 29
data=np.load(out/'work'/(label+'_drop.npy'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(args[3]) if len(args)>3 else 4
sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Bounce');sc.world.color=(.045,.036,.032)
def put(o):sc.collection.objects.link(o);return o
def plain(name,color):
    a=bpy.data.materials.new(name);a.use_nodes=True
    b=a.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=.83
    return a
linen=plain('Laundered cotton',(.73,.665,.56));floor=plain('Linoleum',(.104,.068,.036))
b=linen.node_tree.nodes.get('Principled BSDF');b.inputs['Sheen Weight'].default_value=.22
n=linen.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=360.
bump=linen.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.0005
linen.node_tree.links.new(n.outputs['Fac'],bump.inputs['Height']);linen.node_tree.links.new(bump.outputs['Normal'],b.inputs['Normal'])
for key,tag in [('hem','Base Color'),('hem_n','Normal')]:
    sample=linen.node_tree.nodes.new('ShaderNodeTexImage')
    sample.image=bpy.data.images.load(str(out/'work'/(key+'.webp')))
    color=sample.outputs['Color']
    if tag=='Normal':
        sample.image.colorspace_settings.name='Non-Color'
        nm=linen.node_tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.82
        linen.node_tree.links.new(color,nm.inputs['Color'])
        color=nm.outputs['Normal']
    linen.node_tree.links.new(color,b.inputs[tag])
with bpy.data.libraries.load(str(root/'blender'/'publish'/'kitchen.blend'),link=False) as (src,dst):dst.objects=['dy_chair_1']
chair=dst.objects[0];chair.data.transform(Matrix.Rotation(pi/2-.119,4,'Z'));chair.location=(0,0,0)
bm=bmesh.new();bm.from_mesh(chair.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if 'timber' not in chair.data.materials[f.material_index].name],context='FACES')
bm.to_mesh(chair.data);bm.free();chair.data.update()
print('chair',len(chair.data.polygons),'faces',flush=True)
assert len(chair.data.polygons)>0
check=BVHTree.FromPolygons([v.co for v in chair.data.vertices],[p.vertices[:] for p in chair.data.polygons])
_,h,w,_=data.shape
faces=[(i,i+1,i+w+1,i+w) for i in range(w*(h-1)) if i%w!=w-1]
def collision(q):
    hits=BVHTree.FromPolygons(q.reshape(-1,3).tolist(),faces).overlap(check)
    if hits:
        points=np.array([q.reshape(-1,3)[list(faces[i])].mean(0) for i,j in hits])
        print('hit range',points.min(0).round(3),points.max(0).round(3),'examples',points[::max(1,len(points)//3)][:3].round(3).tolist(),flush=True)
    return len(hits)
def area(p,energy,size,col):
    d=bpy.data.lights.new('Room key','AREA');o=put(bpy.data.objects.new('Light',d));o.location=p;d.shape='DISK';d.size=size
    d.energy=energy;d.color=col
    return o
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.0008));bpy.context.object.data.materials.append(floor)
if 'check' in args:
    # Evaluate precisely what the two rendered triangles of each cloth cell cover.
    tris=[triangle for a,b,c,d in faces for triangle in ((a,b,c),(a,c,d))]
    if 'packed' in args:
        data=np.fromfile(out/'work'/'chair_exact.raw',dtype='<f4').reshape(28,-1,3)
        tris=np.fromfile(out/'work'/'chair_indices.raw',dtype='<u4').reshape(-1,3).tolist()
    hits=[];between=int(args[args.index('check')+1])
    for q in range((len(data)-1)*between+1):
        i=min(q//between,len(data)-2);t=q/between-i
        verts=((1-t)*data[i]+t*data[i+1]).reshape(-1,3)
        if verts[:,2].min()<0:raise ValueError('Floor crossing')
        contact=BVHTree.FromPolygons(verts.tolist(),tris,all_triangles=True).overlap(check)
        if contact:
            pts=np.array([verts[list(tris[f])].mean(0) for f,j in contact])
            hits.append([q/between,len(contact),pts.min(0),pts.max(0)])
    print('test count',q+1,'intersections',len(hits),flush=True)
    for t,c,a,b in hits[::max(len(hits)//8,1)]:print('hit',t,c,a.round(4),b.round(4),flush=True)
    if hits:raise ValueError('Chair crossing')
    sys.exit(0)
for i,f in enumerate(shots):
    q=data[f]
    print(f,'bounds',q.min((0,1)).round(3),q.max((0,1)).round(3),'penetration',collision(q),flush=True)
    x=(i-(len(shots)-1)*.5)*1.82
    o=put(chair.copy());o.rotation_euler[2]=radians(facing);o.location=(x,0,0)
    m=bpy.data.meshes.new('Sheet');m.from_pydata(q.reshape(-1,3).tolist(),[],faces);m.update();m.materials.append(linen)
    uv=m.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv',[x for face in faces for i in face for x in (.002+.996*(i%w)/(w-1),.002+.996*(i//w)/(h-1))])
    m.polygons.foreach_set('use_smooth',[True]*len(faces))
    cloth=put(bpy.data.objects.new('Linen',m));cloth.location=o.location;cloth.rotation_euler=o.rotation_euler
    area((x-.65,-.48,2.16),48,.63,(1,.78,.57))
    area((x+.53,.62,1.76),21,.64,(.62,.78,1))
d=bpy.data.cameras.new('Proof');o=put(bpy.data.objects.new('Camera',d));sc.camera=o;d.type='ORTHO';d.ortho_scale=1.82*len(shots)
o.location=(0,-3.1,1.76 if len(args)<6 else float(args[5]));o.rotation_euler=(Vector((0,0,.56))-o.location).to_track_quat('-Z','Y').to_euler()
size=int(args[4]) if len(args)>4 else 470
sc.render.resolution_x=len(shots)*size;sc.render.resolution_y=round(size*1.1);sc.render.resolution_percentage=100
name='sheet_'+label+'_'+str(round(facing))
if 'detail' in args:
    # A camera the player can take right up to the settled cloth.
    assert len(shots)==1
    name+='_detail'
    d.type='PERSP';d.lens=31
    focus=Vector((-.042,-.012,.527))
    o.location=focus+Vector((.024,-.081,.288))
    o.rotation_euler=(focus-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_y=round(size*.74)
    sc.cycles.use_denoising=False
sc.render.filepath=str(out/'cycles'/(name+'.png'));bpy.ops.render.render(write_still=True)

