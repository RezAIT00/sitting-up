"""Four registered angular panorama passes. Transparent sky. Write full-float linear EXRs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from winterphoto import *
from district import district,windowlamp
import time
DEST=REVIEW/'sky';DEST.mkdir(exist_ok=True)
setup(sc,int(opt('s',32)),opt('device','GPU'))
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=1
sc.cycles.adaptive_threshold=.021
sc.cycles.use_denoising=True
sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'
sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='32'
sc.render.image_settings.exr_codec='ZIP'
sc.view_layers[0].use_pass_z=True
sc.render.resolution_x=int(opt('w',8192));sc.render.resolution_y=sc.render.resolution_x*3//16
cam=camview()
cam.location=CAM
cam.rotation_euler=(radians(90),0.,0.)
cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR'
cam.data.latitude_min=radians(-22.5);cam.data.latitude_max=radians(45.)
cam.data.longitude_min=-pi;cam.data.longitude_max=pi
sc.render.use_persistent_data=True
def capture(name):
    file=DEST/(opt('tag','')+name+'.exr')
    sc.render.filepath=str(file)
    start=time.time()
    bpy.ops.render.render(write_still=True)
    print('Captured',name,sc.render.resolution_x,'seconds',round(time.time()-start,1),flush=True)
if 'dawn' in args and 'gold' in args and 'arc' in args and 'depth' not in args:
    # A complete set always shares one actual render scene and an identical matte.
    args[:0]=['depth','night']
if 'targets' in args:
    # Green north, red east, blue zenith sample +30 degrees and white west.
    dims=sc.render.resolution_x,sc.render.resolution_y,sc.cycles.samples
    sc.render.resolution_x=1024;sc.render.resolution_y=192;sc.cycles.samples=1
    markers=[]
    for xyz,color in [((0,12,0),(0.,1.,0.,1.)),((12,0,0),(1.,0.,0.,1.)),((0,12,6.9282),(0.,0.,1.,1.)),((-12,0,0),(1.,1.,1.,1.))]:
        bpy.ops.mesh.primitive_cube_add(size=.41,location=Vector(CAM)+Vector(xyz))
        ob=bpy.context.object;markers.append(ob)
        m=bpy.data.materials.new('show');m.use_nodes=True
        e=m.node_tree.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=color
        m.node_tree.links.new(e.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
        ob.data.materials.append(m)
    capture('axes')
    for ob in markers:bpy.data.objects.remove(ob,do_unlink=True)
    sc.render.resolution_x,sc.render.resolution_y,sc.cycles.samples=dims
if 'dry' in args or any(k in args for k in STOPS):
    loadscene('shell',lambda n: n.startswith(('st_outside','st_hall_walls','st_nana_walls','st_living_walls','st_kitchen_walls','st_sewing_walls','st_mudroom_walls')))
    # Avoid the second, invisible ground casting a blanket shadow on the first.
    loadscene('outside',lambda n:n not in ('st_outside_drifts','st_outside_road','st_outside_blow','st_outside_stoop'))
    for o in sc.objects:
        if o.type=='MESH':o.visible_camera=False
    district(sc)
    if 'depth' in args:
        layer=sc.view_layers[0];m=bpy.data.materials.new('distance');m.use_nodes=True
        n=m.node_tree.nodes;l=m.node_tree.links
        p=n.new('ShaderNodeCameraData');e=n.new('ShaderNodeEmission')
        l.new(p.outputs['View Distance'],e.inputs[0]);l.new(e.outputs[0],n.get('Material Output').inputs[0])
        layer.material_override=m
        S=sc.cycles.samples;sc.cycles.samples=5;sc.cycles.use_denoising=False
        capture('depth')
        layer.material_override=None;sc.cycles.samples=S;sc.cycles.use_denoising=True
    for k in args:
        if k in STOPS:
            sky(sc,k);windowlamp(sc,k=='night');capture(k)
