"""CPU look development. Appends approved publications into a throwaway scene.
Use gate preview. No shaders, lamps or cameras here are included in the export."""
import bpy,sys,os,math,mathutils,json
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'review/house'
args=sys.argv[sys.argv.index('--')+1:]
def opt(k,default):return next((v.split('=',1)[1] for v in args if v.startswith(k+'=')),default)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.render.threads_mode='FIXED'
share=json.loads((ROOT/'tools/lanes.json').read_text(encoding='utf-8-sig')).get('share')
scene.render.threads=max(1,share['cpuThreads']//share['cpuPlaces']) if share else 4
scene.cycles.samples=int(opt('s',12))
scene.cycles.use_denoising=True
scene.cycles.max_bounces=6
scene.cycles.diffuse_bounces=3
scene.cycles.glossy_bounces=3
scene.cycles.transparent_max_bounces=10
scene.cycles.sample_clamp_indirect=6.
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.033
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new('December')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.022,.032,.074,1)
objs={}
def append(file):
    path=ROOT/'blender/publish'/(file+'.blend')
    if 'test' in args and (HERE/path.name).exists():path=HERE/path.name
    if not path.exists():return
    with bpy.data.libraries.load(str(path)) as (src,sink):sink.objects=[n for n in src.objects if not n.startswith(('co_','sp_'))]
    for o in sink.objects:
        if o is None: continue
        scene.collection.objects.link(o);objs[o.name]=o
for name in opt('rooms','shell,hall,landing,nana,living,closet,kitchen,outside').split(','):append(name)
for im in bpy.data.images:
    if im.source=='FILE' and not Path(bpy.path.abspath(im.filepath)).exists():print('MISSING',im.filepath)
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(p,w,c,r=.07,tar=None):
    l=bpy.data.lights.new('bulb','AREA' if tar else 'POINT')
    l.energy=w;l.color=c
    if tar:l.shape='DISK';l.size=r
    else:l.shadow_soft_size=r
    o=bpy.data.objects.new('light',l);scene.collection.objects.link(o)
    o.location=p
    if tar:aim(o,tar);o.visible_camera=False;o.visible_glossy=False
    return o
warm=(1.,.545,.247);cool=(.33,.57,1.)
for name,o in list(objs.items()):
    if name=='dy_coat6':o.hide_render=True
    if name.startswith('la_'):
        for ma in o.material_slots:
            if ma.material and ma.material.use_nodes:
                if name.startswith('la_tv_') and 'screen' not in ma.material.name:continue
                ma.material=ma.material.copy()
                bs=ma.material.node_tree.nodes.get('Principled BSDF')
                if bs:
                    bs.inputs['Emission Color'].default_value=(*warm,1)
                    bs.inputs['Emission Strength'].default_value=3.3
        o.visible_shadow=False
    if name=='dy_fusebox_door':o.rotation_euler.z=math.radians(-108)
    if name.startswith('mi_'):
        ma=bpy.data.materials.new('silver');ma.use_nodes=True
        bs=ma.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=1;bs.inputs['Roughness'].default_value=.052
        o.data.materials.clear();o.data.materials.append(ma)
    if name.startswith('dy_') and name in ['dy_nana','dy_kitchen','dy_closet']:
        angle={'dy_nana':float(opt('door','84')),'dy_kitchen':-62,'dy_closet':0}[name]
        knob=objs.get(name+'_knob')
        if knob:
            knob.parent=o;knob.matrix_parent_inverse=mathutils.Matrix.Translation(-o.location)
        o.rotation_euler.z=math.radians(angle)
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    nt=mat.node_tree
    if 'macro' in nt.nodes and 'col' in nt.nodes:
        # Preview the multiplies LIGHT does when it reads the extra UV.
        mac=nt.nodes['macro']
        mac.image.alpha_mode='CHANNEL_PACKED'
        b=nt.nodes['Principled BSDF']
        k=nt.nodes.new('ShaderNodeVectorMath');k.operation='SCALE';k.inputs['Scale'].default_value=4.672
        nt.links.new(mac.outputs[0],k.inputs[0])
        m=nt.nodes.new('ShaderNodeVectorMath');m.operation='MULTIPLY'
        nt.links.new(k.outputs[0],m.inputs[0]);nt.links.new(nt.nodes['col'].outputs[0],m.inputs[1]);nt.links.new(m.outputs[0],b.inputs['Base Color'])
        if 'rgh' in nt.nodes:
            a=nt.nodes.new('ShaderNodeMath');a.operation='SUBTRACT';a.inputs[1].default_value=.5
            nt.links.new(mac.outputs[1],a.inputs[0])
            k=nt.nodes.new('ShaderNodeMath');k.operation='ADD';nt.links.new(a.outputs[0],k.inputs[0]);nt.links.new(nt.nodes['rgh'].outputs[0],k.inputs[1])
            nt.links.new(k.outputs[0],b.inputs['Roughness'])
light((5.38,2.48,2.22),10.4,(1.,.655,.351),.109)
light((3.84,1.11,1.22),20,(1.,.42,.144),.11)
light((2.892,4.807,1.005),10,(1.,.568,.261),.081)
light((1.81,4.43,.78),3,cool,.43,(3,1,.8))
light((2.25,7.1,1.69),14,(1.,.70,.46))
light((4.924,3.769,4.975),5.6,(1.,.61,.30),.12)
light((5.31,3.15,4.89),1.8,(1.,.64,.33),.5,(4.62,2.409,3.959))
light((.604,3.108,3.965),2.9,(1.,.374,.098),.025)
light((11,2.75,5.40),216,(1.,.62,.30),.12)
light((7.39,3.5,4.24),17,cool,1.2,(5.6,3.76,3.09))
light((2.16,-.18,4.23),14,cool,1.2,(2.3,2.44,3.86))
light((-.27,4.25,4.21),11,cool,.68,(.98,3.07,3.5))
light((4.8,2.60,-.52),11,(1.,.62,.34));light((2.3,3.,-.52),5,warm);light((1.52,4.23,-1.9),4,(1,.18,.026))
light((5.81,8.19,2.38),13,(1.,.78,.55));light((-.43,2.54,-.43),7,cool,.56,(1.3,2.58,-.83))
cam=bpy.data.objects.new('Eye',bpy.data.cameras.new('Eye'));scene.collection.objects.link(cam);scene.camera=cam
cam.data.clip_start=.013
night_objects=set(scene.objects)
if 'rake' in args or 'album' in args:
    # Wide side light for relief tests, independent of the night lighting.
    light((5.62,1.75,.89),4.8,(1,.91,.77),.49,(5.46,1.14,0))
    light((4.842,1.582,1.582),2.5,(1,.90,.81),.23,(4.70,.82,1.28))
    light((5.84,1.07,2.32),3.4,(1,.9,.83),.25,(4.78,1.43,2.64))
    light((5.072,5.205,1.773),3.2,(1,.86,.73),.34,(4.723,5.622,1.29))
    light((5.06,2.103,4.356),1.18,(1,.86,.75),.34,(4.65,2.6,3.956))
    light((1.087,.344,3.396),.267,(1,.91,.78),.115,(1.344,.25,3.348))
if 'bathwall' in args:
    light((4.884,8.012,4.911),9.3,(1,.92,.79),.17,(5.016,8.13,3.35))
    light((5.929,7.441,4.19),5.6,(.88,.935,1),.24,(4.72,8.28,3.47))
if 'tungsten' in args:
    light((2.178,3.38,-.732),3.5,(1,.793,.59),.49,(.865,4.31,-1.426))
    light((1.722,1.968,-.702),3.3,(1,.82,.6),.43,(1.,1.15,-1.37))
    light((4.786,1.422,-.667),5.2,(1,.79,.61),.51,(4.739,.325,-1.212))
    light((5.764,8.78,1.975),3.4,(.76,.83,1.),.52,(6.66,7.482,1.25))
shots={
 'spall':((1.825,4.769,-1.295),(1.683,5.239,-1.482),24,2.16),
 'gravity':((2.197,2.68,-.83),(.953,4.276,-1.373),18.4,1.79),
 'hearth':((1.805,4.142,-1.822),(1.462,4.24,-1.89),29,1.38),
 'silvering':((.95,1.05,-.839),(.566,.825,-1.196),16,3.21),
 'sledge':((2.429,1.417,-.883),(1.113,.619,-1.495),17,2.83),
 'jelly':((.922,1.801,-1.119),(.898,1.379,-1.151),31,2.12),
 'ticket':((1.484,3.663,-1.422),(1.26,3.89,-1.484),25,1.85),
 'grey':((2.571,4.804,-1.876),(2.707,5.10,-1.861),26,3.12),
 'shop':((4.023,1.687,-.872),(4.794,.597,-1.401),22,2.12),
 'chalk':((3.617,4.797,-1.86),(3.541,5.101,-1.87),24,2.14),
 'grate':((2.084,3.046,-2.146),(1.931,3.17,-2.445),23,2.14),
 'peg':((4.79,.609,-1.145),(4.821,.306,-1.13),25,2.23),
 'cellar':((2.183,1.648,-.83),(.835,4.53,-1.358),18.3,2.15),
 'coat':((6.288,7.501,1.48),(6.75,7.652,1.34),24,1.85),
 'sleeve':((6.383,7.573,1.408),(6.706,7.622,1.452),21,1.97),
 'valve':((5.15,7.918,1.038),(4.866,8.021,.951),20,1.7),
 'bottles':((5.208,8.189,1.829),(4.892,8.096,1.798),20,1.54),
 'wool':((6.219,7.97,1.502),(6.76,8.041,1.398),19,1.97),
 'winter':((6.173,8.872,1.686),(6.851,7.578,1.324),20,2.13),
 'puddle':((6.256,7.405,.287),(6.598,7.419,.121),21,2.38),
 'laundry':((5.693,7.021,1.62),(5.801,9.889,.994),17.9,2.09),
 'washer':((5.52,7.897,1.16),(4.87,7.909,.946),25,1.96),
 'mill':((6.153,9.233,1.64),(4.756,8.022,1.376),20,1.98),
 'boot':((6.16,7.581,.438),(6.701,7.708,.126),23,2.19),
 'bathwall':((5.12,8.297,3.562),(4.702,8.235,3.432),29,2.37),
 'rubbing':((4.998,1.202,1.133),(4.707,.881,1.076),37,1.52),
 'missing':((5.468,1.172,1.714),(4.699,1.837,1.736),34,2.01),
 'shine':((5.854,1.088,.235),(5.184,1.785,.01),34,2.51),
 'seam':((5.001,.964,1.242),(4.701,.785,1.19),26,1.56),
 'paper':((5.001,.806,1.249),(4.703,.779,1.221),34,1.5),
 'blister':((1.377,.549,3.314),(1.344,.251,3.348),35,2.08),
 'pencil':((5.018,5.628,1.279),(4.72,5.663,1.232),38,2.3),
 'ceiling':((5.23,1.54,2.35),(5.13,1.36,2.65),24,1.65),
 'leak':((5.593,1.575,1.71),(4.883,1.243,2.532),27,1.65),
 'planks':((5.572,1.096,.301),(5.59,1.423,.0),35,2.),
 'cap':((5.746,1.665,1.459),(6.043,1.93,1.258),37,2.48),
 'entry':((5.42,.75,1.62),(5.69,4.91,.961),20.5,2.64),
 'arrival':((5.42,.716,1.62),(5.56,4.86,.85),20,2.55),
 'paint':((4.926,2.706,3.921),(4.64,2.623,3.837),34,2.58),
 'arch':((5.69,1.29,1.62),(4.355,3.56,1.27),25,2.5),
 'hall':((5.42,.75,1.62),(5.55,4.78,1.37),22,2.35),
 'stair':((5.115,.68,1.49),(6.44,3.13,1.82),26,2.25),
 'skirt':((6.506,3.084,1.805),(6.933,3.453,1.484),25,2.73),
 'landing':((5.37,6.15,4.57),(5.26,2.22,4.16),22,2.6),
 'nana':((4.24,2.55,4.57),(1.21,2.36,3.93),23,2.65),
 'door':((4.981,2.525,3.958),(4.65,2.657,3.885),36,2.38),
 'plate':((4.96,2.716,3.943),(4.648,2.633,3.878),45,2.54),
 'brass':((4.951,2.574,3.923),(4.651,2.66,3.856),32,2.68),
 'latch':((4.952,2.60,3.908),(4.651,2.671,3.859),30,2.58),
 'bevel':((5.29,.711,1.673),(5.404,.133,1.552),24,2.5),
 'ball':((5.791,1.598,1.413),(6.034,1.698,1.178),35,2.7),
 'newel':((5.79,1.294,1.29),(6.04,1.698,1.09),33,2.4),
 'floor':((5.412,1.302,.30),(5.474,1.022,.0),32,2.40),
 'runner':((6.37,2.172,1.05),(6.67,2.472,.76),31,2.3),
 'frost':((1.922,.536,4.36),(2.058,.15,4.225),35,2.08),
 'base':((5.895,1.33,-.83),(3.16,3.26,-1.28),21,2.2),
 'panel':((2.945,1.025,-1.02),(2.944,.36,-1.11),34,2.05),
 'mud':((5.252,7.026,1.62),(5.79,9.22,1.18),19,2.12),
 'porch':((5.92,-7.12,1.27),(4.48,0,1.67),22,2.30),
 'mirror':((6.42,3.0,2.53),(6.37,.30,1.1),21,2.5)}
for key in args:
    if key not in shots:continue
    p,t,f,e=shots[key]
    if 'album' in args:
        for lamp in set(scene.objects)-night_objects:
            if lamp.type=='LIGHT':
                lamp.hide_render=key not in ('ceiling','blister','missing','paper','planks','rubbing')
    cam.location=p;aim(cam,t);cam.data.lens=f
    scene.view_settings.exposure=e+float(opt('ev',0))
    w=int(opt('w',920));scene.render.resolution_x=w;scene.render.resolution_y=int(opt('h',round(w*9/16)))
    prefix=opt('tag','')
    if 'album' in args:
        if key in ('entry','landing','nana','hall'):
            prefix='night_'
            scene.render.resolution_x=1248;scene.render.resolution_y=702
        else:
            prefix='final_'
            scene.render.resolution_x=1104 if key=='brass' else 1024
            scene.render.resolution_y=1104 if key=='brass' else 836
    scene.render.filepath=str(OUT/(prefix+key+'.png'))
    bpy.ops.render.render(write_still=True)
