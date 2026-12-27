"""Read the actual game buffers, including vertex colours, into the published room for inspection."""
import bpy,numpy as np,math,sys,os,json,runpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:]
opt,name=args[:2]
os.environ.update(UP_EMPTY='1',UP_WIDTH=args[2] if len(args)>2 else '852',UP_SAMPLES='4')
sys.argv=['preview','--','bath' if opt=='press' else 'nana']
stage=runpy.run_path(str(root/'blender/up/look.py'))
sc=stage['sc'];cam=sc.camera
if opt=='caught':
    stage['lamp']('light carried',(1.102,2.446,3.976),(.98,.977,.861),.103,.031)
    sc.view_settings.exposure=3.55
src=root/'tmp/nana'
with (src/(opt+'.mesh')).open('rb') as f:
 for info in json.loads((src/(opt+'.manifest')).read_text()):
    n=info['n']
    pts=np.fromfile(f,'f4',n*3).reshape(n,3)[:,[0,2,1]]*[1,-1,1]
    tri=np.fromfile(f,'u4',info['k']).reshape(-1,3)
    col=np.fromfile(f,'f4',3*n).reshape(-1,3)*info['c']
    uv=np.fromfile(f,'f4',n*2).reshape(-1,2)
    g=bpy.data.meshes.new(info['name'])
    g.from_pydata(pts.tolist(),[],tri.tolist());g.update()
    g.polygons.foreach_set('use_smooth',[True]*len(tri))
    attr=g.color_attributes.new(name='fabric',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.c_[col,np.ones(n)].astype('f').ravel())
    layer=g.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',uv[tri].astype('f').ravel())
    m=bpy.data.materials.new(info['name']);m.use_nodes=True
    nodes=m.node_tree.nodes;wire=m.node_tree.links.new;bs=nodes.get('Principled BSDF')
    vc=nodes.new('ShaderNodeAttribute');vc.attribute_name='fabric'
    base=vc.outputs['Color']
    bs.inputs['Roughness'].default_value=info['rough'];bs.inputs['Metallic'].default_value=info['metal']
    if info.get('raw'):
        w,h=info['raw']
        hair=bpy.data.images.new('wisps',width=w,height=h,alpha=True,float_buffer=True)
        hair.pixels.foreach_set((np.fromfile(f,'u1',w*h*4).astype('f')/255))
        im=nodes.new('ShaderNodeTexImage');im.image=hair;wire(im.outputs['Alpha'],bs.inputs['Alpha'])
    if info['map'] and (root/'game/assets/nana'/info['map']).exists():
        im=nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(root/'game/assets/nana'/info['map']),check_existing=True)
        mult=nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
        wire(base,mult.inputs[1]);wire(im.outputs[0],mult.inputs[2]);base=mult.outputs[0]
        if info['cut']:wire(im.outputs['Alpha'],bs.inputs['Alpha'])
    wire(base,bs.inputs['Base Color'])
    g.materials.append(m);o=bpy.data.objects.new(info['name'],g);sc.collection.objects.link(o)
looks={'sit':((1.95,3.67,4.41),(1.45,2.35,3.956),70),'stand':((4.177,1.742,4.46),(1.25,.895,3.75),46),
'face':((.79,2.4,4.069),(.726,2.35,3.802),69),'press':((5.51,8,4.558),(4.8,8,4.548),64),
'caught':((.95,2.36,4),(.72,2.35,3.8),81.8)}
eye,to,fov=looks[opt];cam.location=eye;cam.rotation_euler=(Vector(to)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
cam.data.angle=math.radians(fov)
sc.render.resolution_y=int(sc.render.resolution_x*(1.19 if opt=='stand' else .76))
sc.render.filepath=str(root/f'review/nana/{name}.png')
bpy.ops.render.render(write_still=True)
