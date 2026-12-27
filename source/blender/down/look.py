"""CPU Cycles-only lighting rig for small authoring proofs. Never saved to a published blend."""
import bpy,sys,time,os
from pathlib import Path
from math import *
from mathutils import Vector
here=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
args=sys.argv[sys.argv.index('--')+1:]
scene=bpy.context.scene
review=here.parents[1]/'review'/'DOWN'
(review/'cycles').mkdir(parents=True,exist_ok=True)
for rid in ['hall','living','kitchen','shell','landing']:
    path=here.parent/'publish'/(rid+'.blend')
    if os.getenv('DOWN_TRIAL') and (review/'work'/'try'/(rid+'.blend')).exists():path=review/'work'/'try'/(rid+'.blend')
    if not path.exists():continue
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        dst.objects=[x for x in src.objects if x.startswith(('st_','dy_','mi_','la_','ac_'))]
    for o in dst.objects:
        if o and o.type=='MESH':scene.collection.objects.link(o)
for o in scene.objects:
    if o.name.startswith('dy_clock_'):
        a={'minute':1.38,'hour':-.944,'second':2.819}.get(o.name.split('_')[-1],0)
        if a:o.rotation_euler[1 if 'mantel' not in o.name else 0]=(-1 if 'kitchen' in o.name else 1)*a
    if o.name.startswith('la_'):o.visible_shadow=False
for mat in bpy.data.materials:
    if not mat.node_tree:continue
    b=mat.node_tree.nodes.get('Principled BSDF')
    if not b:continue
    if '_shade' in mat.name:
        b.inputs['Emission Color'].default_value=(1,.54,.19,1)
        b.inputs['Emission Strength'].default_value=.9
        b.inputs['Base Color'].default_value=(.44,.29,.156,1)
        b.inputs['Alpha'].default_value=1.
        # Scatter the light through the pleats so the bare filament cannot show.
        nt=mat.node_tree
        cloth=nt.nodes.new('ShaderNodeBsdfTranslucent')
        cloth.inputs['Color'].default_value=(.9,.58,.22,1)
        mix=nt.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=.34
        nt.links.new(b.outputs[0],mix.inputs[1]);nt.links.new(cloth.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    if mat.name.startswith('down_glass'):b.inputs['Alpha'].default_value=.092
    if 'pressed_glass' in mat.name:
        b.inputs['Transmission Weight'].default_value=1.
        b.inputs['Alpha'].default_value=1.
        b.inputs['Base Color'].default_value=(.98,.997,.986,1)
        b.inputs['Coat Weight'].default_value=.0
    if '_bulb' in mat.name:b.inputs['Emission Strength'].default_value=23
    if 'down_mirror' in mat.name:b.inputs['Metallic'].default_value=1
def light(p,energy=65,color=(1,.581,.296),size=.115,aim=None):
    d=bpy.data.lights.new('preview',type='AREA' if aim else 'POINT')
    ob=bpy.data.objects.new('preview',d);scene.collection.objects.link(ob)
    ob.location=p;d.energy=energy;d.color=color
    if aim:d.shape='DISK';d.size=size;ob.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    else:
        d.shadow_soft_size=size
        # The actual emissive bulb provides the visible reflection inside the shade.
        ob.visible_glossy=False
light((5.38,2.48,2.149),37,size=.135)
light((3.84,1.11,1.22),46)
light((2.89,4.807,1.005),21)
light((2.25,7.10,1.639),52,size=.15)
light((5.45,5.04,4.95),15,(1,.48,.22),.15)
blue=(.29,.55,1.)
for x,y,z,target,energy in [(6.797,3.52,4.3,(4.83,3.4,1.55),41),(5.44,.397,1.5,(5.43,4,1.1),9),(2.31,.463,1.47,(2.45,4.4,1.18),20),(2.21,9.742,1.68,(2.5,7,1.25),28),(.443,6.64,1.64,(3.08,6.773,1.1),13)]:
    light((x,y,z),energy,blue,.88,target)
if 'glare' in args[0]:
    # In the game the lit lamp on the end table catches in the film.
    # For seam inspection put the soft light by the camera, where the
    # diagonal gathers return it towards the eye.
    light((2.822,2.374,.661),5.3,(.99,.672,.396),.141,(2.318,1.079,.594))
    light((1.781,2.151,.678),4.1,(.981,.765,.451),.267,(2.314,.971,.586))
if 'grate' in args[0]:
    light((2.412,1.014,1.581),186,(1,.866,.681),1.32,(.652,3.074,.885))
    light((2.137,3.059,1.292),24,(.729,.81,1),1.54,(.623,3.143,1.277))
    for l in scene.objects:
        if l.type=='LIGHT':l.visible_glossy=False
scene.world=bpy.data.worlds.new('Night');scene.world.color=(.018,.026,.072)
scene.render.engine='CYCLES'
scene.cycles.device='CPU';scene.cycles.samples=int(args[1]) if len(args)>1 else 5
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=4;scene.cycles.transmission_bounces=8;scene.cycles.transparent_max_bounces=12
scene.cycles.sample_clamp_indirect=4
scene.render.threads_mode='FIXED';scene.render.threads=3
scene.render.resolution_x=int(args[2]) if len(args)>2 else 920
scene.render.resolution_y=int(scene.render.resolution_x*.6667)
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.18
cam=bpy.data.objects.new('Eye',bpy.data.cameras.new('Eye'));scene.collection.objects.link(cam)
scene.camera=cam
cam.data.clip_start=.017;cam.data.clip_end=36
shots={
'start':((5.425,.503,1.569),(5.603,3.977,1.453),26),
'lantern':((5.425,.503,1.569),(5.38,2.48,2.27),26),
'mirror':((6.423,2.129,1.79),(6.472,.27,1.18),17.5),
'stair':((6.40,3.044,2.69),(6.435,.273,1.22),24),
'clock':((5.362,3.182,1.62),(4.99,4.92,1.187),16),
'dial30':((4.982,4.439,1.758),(4.95,4.758,1.766),23),
'glass30':((6.235,.631,1.867),(6.127,.321,1.863),26),
'luggage':((5.375,2.581,.57),(4.908,2.352,.157),24),
'zip':((5.115,2.427,.393),(4.883,2.358,.217),26),
'hem30':((5.498,1.768,.782),(5.148,1.828,.671),24),
'wool':((5.385,1.862,1.033),(4.916,1.93,.69),26),
'cord':((2.976,7.263,1.06),(4.475,7.7,.879),26),
'sidephone':((4.206,7.387,1.443),(4.388,7.711,1.426),26),
'coat':((5.945,1.032,1.49),(4.911,1.837,.636),23),
'photos':((6.168,2.19,2.07),(6.928,2.838,2.378),17),
'flowers':((3.052,7.062,1.272),(2.785,7.398,1.131),26),
'fridge':((3.899,8.374,1.298),(4.113,9.195,1.10),26),
'stove':((1.754,7.576,1.504),(.303,8.109,1.54),26),
'aluminium':((2.524,7.688,1.117),(2.274,7.462,.815),26),
'wire':((4.048,7.655,1.342),(4.419,7.693,1.229),26),
'magnets':((4.053,8.861,1.419),(4.041,9.199,1.366),26),
'pad':((2.218,7.666,.893),(2.38,7.781,.469),26),
'loaf':((1.262,6.479,1.101),(1.693,6.825,.791),26),
'hem':((3.231,6.22,.917),(2.842,6.647,.68),26),
'kitchen':((4.204,5.689,1.575),(2.181,8.537,1.086),26),
'knit':((4.222,6.799,1.102),(3.524,7.12,.728),26),
'condolence':((2.892,6.792,1.021),(2.711,7.085,.824),26),
'table':((3.045,6.041,1.41),(2.296,7.076,.783),26),
'counter':((1.81,8.268,1.506),(1.96,9.551,1.132),26),
'machine':((3.948,7.538,1.337),(4.35,7.664,1.102),26),
'floor':((3.193,7.473,1.17),(4.435,7.677,.897),26),
'phoneclose':((4.042,7.591,1.474),(4.412,7.695,1.42),26),
'card30':((4.144,8.862,1.243),(4.162,9.196,1.258),29),
'phone':((3.568,7.44,1.59),(4.41,7.668,1.211),25),
'phone30':((4.052,7.686,1.383),(4.419,7.673,1.373),20),
'living':((4.441,3.733,1.524),(2.18,2.146,.993),26),
'tv':((2.592,1.934,1.62),(2.348,4.721,1.02),19),
'sweets30':((2.494,2.188,.788),(2.402,2.339,.489),26),
'paper':((2.291,2.137,.828),(2.064,2.35,.426),26),
'grate30':((.937,3.284,.371),(.592,3.193,.244),26),
'net':((1.038,1.571,1.66),(.423,1.637,1.587),26),
'grate':((1.489,3.422,.567),(.441,3.185,.393),26),
'fireplace':((3.766,3.931,1.488),(.425,3.078,1.289),26),
'plaster':((1.508,3.356,2.212),(.591,3.214,2.343),26),
'mantle':((1.614,3.082,1.595),(.676,3.367,1.45),26),
'chairwide':((2.964,3.032,1.263),(3.427,4.319,.634),26),
'pills':((3.269,4.407,.801),(3.043,4.596,.585),26),
'secondphone':((2.735,4.21,.899),(2.630,4.478,.622),26),
'afghan':((3.702,3.943,.827),(3.709,4.428,.478),26),
'work':((2.92,3.754,.48),(3.045,4.023,.196),26),
'weekly':((2.683,2.188,.721),(2.749,2.438,.476),26),
'chair':((3.12,3.196,1.273),(3.539,4.627,.791),26),
'sofa':((2.661,2.09,1.104),(2.308,1.264,.582),26),
'ginger':((3.305,1.986,1.328),(3.839,1.125,.981),26),
'angels':((1.143,3.563,1.426),(.729,3.446,1.346),26),
'pinion':((.984,3.126,1.421),(.688,3.183,1.413),26),
'fitted':((3.69,2.43,.566),(3.136,1.473,.249),26),
'elbow':((3.19,1.886,.908),(3.15,1.348,.592),26),
'glare':((2.316,1.968,.74),(2.285,1.019,.667),26),
'glare30':((2.288,1.504,.668),(2.286,1.028,.654),26),
'fan':((2.323,1.948,.634),(2.304,1.016,.567),26),
'fan30':((2.286,1.402,.651),(2.303,1.036,.648),26),
'sofa30':((2.011,1.846,.741),(2.052,1.518,.455),21),
'wide':((4.221,3.385,1.535),(1.527,2.042,1.068),17)}
shots['glare_old']=shots['glare']
for name in args[0].split(','):
    p,aim,lens=shots[name]
    cam.location=p;cam.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=cam.data.sensor_width/(2*tan(radians(35)))
    scene.render.filepath=str(review/'cycles'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

