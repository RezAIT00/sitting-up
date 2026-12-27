"""Registered scene-linear passes for the street. Constants agreed with LIGHT."""
from pathlib import Path
from mathutils import Vector
from math import radians,pi
import bpy,sys,numpy as np,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
REVIEW=ROOT/'review/house'
CAM=(5.4,6.,3.)
STOPS={
    'night':[(0,(.030,.042,.066)),(.2,(.060,.085,.130)),(.5,(.034,.050,.085)),(1,(.016,.026,.052))],
    'arc':[(0,(.05,.10,.11)),(.3,(.10,.21,.22)),(1,(.03,.07,.08))],
    'dawn':[(0,(.30,.33,.42)),(.17,(.62,.52,.50)),(.3,(.42,.46,.58)),(1,(.13,.21,.40))],
    'gold':[(0,(0.,0.,0.)),(1,(0.,0.,0.))],
}
LAMP={'night':((11.,2.75,5.4),(.72,.96,1.),95.,.1),'arc':((24.,1.2,9.5),(.5,1.,.96),9000.,.25)}
def setup(sc,samples,device='CPU'):
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.max_bounces=5
    sc.cycles.diffuse_bounces=3
    sc.cycles.glossy_bounces=2
    sc.cycles.transparent_max_bounces=12
    sc.cycles.caustics_reflective=False
    sc.cycles.caustics_refractive=False
    sc.cycles.use_denoising=True
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.025
    sc.render.resolution_percentage=100
    sc.render.threads_mode='FIXED'
    sc.render.threads=4
    sc.view_settings.exposure=0.
    sc.render.image_settings.file_format='OPEN_EXR'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='32'
    sc.render.image_settings.exr_codec='ZIP'
    sc.render.film_transparent=True
    if device=='GPU':
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='OPTIX'
        p.get_devices()
        assert any(d.type=='OPTIX' for d in p.devices)
        for d in p.devices:d.use=d.type=='OPTIX'
    sc.cycles.device=device
def point(sc,name,p,c,power,radius):
    d=bpy.data.lights.new(name,'POINT')
    d.energy=power;d.color=c;d.shadow_soft_size=radius
    o=bpy.data.objects.new(name,d)
    sc.collection.objects.link(o);o.location=p
    return o
def sky(sc,kind,add_sun=False):
    for o in list(sc.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
    w=bpy.data.worlds.new('winter '+kind)
    w.use_nodes=True
    sc.world=w
    nodes=w.node_tree.nodes
    links=w.node_tree.links
    def node(k):return nodes.new('ShaderNode'+k)
    u=node('TexCoord');z=node('SeparateXYZ')
    links.new(u.outputs['Generated'],z.inputs[0])
    t=node('Math');t.operation='MULTIPLY_ADD';t.inputs[1].default_value=1/1.2;t.inputs[2].default_value=.2/1.2
    links.new(z.outputs['Z'],t.inputs[0])
    ramp=node('ValToRGB')
    links.new(t.outputs[0],ramp.inputs[0])
    stops=STOPS[kind]
    cr=ramp.color_ramp;cr.interpolation='LINEAR'
    cr.elements[0].color=(*stops[0][1],1);cr.elements[1].color=(*stops[-1][1],1)
    for f,c in stops[1:-1]:cr.elements.new(f).color=(*c,1)
    links.new(ramp.outputs[0],nodes.get('Background').inputs[0])
    if kind in LAMP:point(sc,'street '+kind,*LAMP[kind])
    if kind=='gold' or add_sun:
        d=bpy.data.lights.new('first sun','SUN');d.energy=4.5;d.color=(1.,.58,.27);d.angle=radians(1.2)
        o=bpy.data.objects.new('first sun',d)
        sc.collection.objects.link(o)
        o.rotation_euler=Vector((-.64,.77,-.17)).to_track_quat('-Z','Y').to_euler()
    return w
def calibration():
    # Two independent diffuse 0.8 patches, equal incidence angles and
    # distances to the point source. One in the yard and one beyond it.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    setup(sc,64)
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False
    sc.render.resolution_x=sc.render.resolution_y=48
    cam=bpy.data.objects.new('photometer',bpy.data.cameras.new('photometer'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.81
    m=bpy.data.materials.new('0.8 diffuse')
    m.use_nodes=True
    d=m.node_tree.nodes.new('ShaderNodeBsdfDiffuse')
    d.inputs[0].default_value=(.8,.8,.8,1.)
    m.node_tree.links.new(d.outputs[0],m.node_tree.nodes['Material Output'].inputs['Surface'])
    pieces=[]
    for i in range(2):
        bpy.ops.mesh.primitive_plane_add(size=1.1)
        obj=bpy.context.object;obj.data.materials.append(m);pieces.append(obj)
    data={}
    for name in STOPS:
        sky(sc,name)
        x,y,_=LAMP.get(name,LAMP['night'])[0]
        result=[]
        for obj,(a,b) in zip(pieces,[(2.2,-.1),(2*x-2.2,2*y+.1)]):obj.location=(a,b,-.26)
        for i,obj in enumerate(pieces):
            cam.location=obj.location+Vector((0,0,2.))
            file=REVIEW/('testpatch_%s_%s.exr'%(name,i))
            sc.render.filepath=str(file)
            bpy.ops.render.render(write_still=True)
            im=bpy.data.images.load(str(file),check_existing=False)
            vals=np.array(im.pixels[:]).reshape(-1,4)
            result.append(vals[:,:3].mean(0))
            bpy.data.images.remove(im)
        a,b=result
        err=float(np.max(abs(a-b)/np.maximum(a,1.e-6)))
        data[name]=dict(near=a.tolist(),far=b.tolist(),max_rel=err)
        print('PATCH',name,a,b,err,flush=True)
        assert err<.05
    (REVIEW/'patches.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':calibration()
