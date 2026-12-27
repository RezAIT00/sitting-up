"""Small, CPU only Cycles look tests, with HOUSE shell and temporary light rig."""
import bpy,sys,math,os
from mathutils import Vector as V
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:]
room=args[0]
shots=args[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.cycles.device='CPU'
sc.cycles.samples=int(os.environ.get('UP_SAMPLES','6')); sc.cycles.use_denoising=True
sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=16
sc.cycles.sample_clamp_indirect=5;sc.cycles.caustics_refractive=False
sc.render.resolution_x=int(os.environ.get('UP_WIDTH','864'));sc.render.resolution_y=round(sc.render.resolution_x*9/16)
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=float(os.environ.get('UP_EXPOSURE','2.15'))
def append(name):
    file=ROOT/f'blender/publish/{name}.blend'
    if name==room and os.environ.get('UP_DRAFT'):file=ROOT/f'blender/up/{name}.blend'
    if not file.exists():return
    with bpy.data.libraries.load(str(file),link=False) as (a,b):b.objects=[s for s in a.objects if not s.startswith('co_')]
    for ob in b.objects:
        if ob: sc.collection.objects.link(ob)
append(room);append('shell');append('outside')
# Preview only, read NANA's published animation rest pose. Do not bundle it with the static room.
if room=='nana' and os.environ.get('UP_EMPTY')!='1' and (ROOT/'game/assets/nana/bed.bin').exists():
    import gzip,struct,numpy as np
    buf=gzip.decompress((ROOT/'game/assets/nana/bed.bin').read_bytes())
    w,h,count,version=struct.unpack_from('<4H',buf,0)
    frame=np.frombuffer(buf,dtype='<i2',offset=8,count=4*w*h).reshape(4,h*w)[:3].astype('float64')/20000
    if os.environ.get('UP_REST'):frame=np.load(ROOT/('tmp/up/draft.npy' if os.environ.get('UP_REST')=='draft' else 'blender/up/bed_rest.npy')).reshape(-1,3).T
    v=[(1.37+z,2.35+y,3.57+up) for y,up,z in frame.T]
    faces=[(a,a+w,a+w+1,a+1) for j in range(h-1) for i in range(w-1) for a in [j*w+i]]
    data=bpy.data.meshes.new('rest');data.from_pydata(v,[],faces);data.update()
    layer=data.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',[t for face in faces for k in face for t in (k%w/w*2.1,k//w/h*4.5)])
    data.polygons.foreach_set('use_smooth',[True]*len(faces))
    data.materials.append(bpy.data.materials.get('up_linen_thin'))
    ob=bpy.data.objects.new('rest',data);sc.collection.objects.link(ob)
    sys.path.insert(0,str(ROOT/'blender/up'))
    from ankles4 import ankles
    skin=bpy.data.materials.new('Feet');skin.use_nodes=True
    skin.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.45,.311,.273,1)
    for pts,tri in ankles():
        vv=[(1.37+z,2.35+x,3.57+y) for x,y,z in pts]
        data=bpy.data.meshes.new('foot')
        data.from_pydata(vv,[],tri.tolist());data.update();data.polygons.foreach_set('use_smooth',[True]*len(tri))
        data.materials.append(skin);ob=bpy.data.objects.new('foot',data);sc.collection.objects.link(ob)
for m in bpy.data.materials:
    if m.use_nodes:
        bs=m.node_tree.nodes.get('Principled BSDF')
        if not bs:continue
        if 'glass' in m.name.lower() or 'obscure' in m.name.lower():
            if m.name in ('up_tumbler_glass','up_water_glass','up_air_glass'):
                bs.inputs['Transmission Weight'].default_value=1
                bs.inputs['IOR'].default_value={'up_water_glass':1.333,'up_air_glass':.75}.get(m.name,1.468)
                bs.inputs['Alpha'].default_value=.094 if 'air' not in m.name else .86
            elif m.name in ('up_wine_glass','up_bottle_glass','up_sea_glass'):
                bs.inputs['Transmission Weight'].default_value=.84
                bs.inputs['Roughness'].default_value=.021
                bs.inputs['Alpha'].default_value=.52
            elif m.name.startswith('up'):
                bs.inputs['Transmission Weight'].default_value=.91;bs.inputs['Metallic'].default_value=.05
                bs.inputs['Alpha'].default_value=.28;bs.inputs['Base Color'].default_value=(.93,.98,1,1)
                bs.inputs['Roughness'].default_value=.049
            else:bs.inputs['Alpha'].default_value=.06
        if m.name.endswith('_cut'):
            src=bs.inputs['Base Color'].links
            if src:m.node_tree.links.new(src[0].from_node.outputs['Alpha'],bs.inputs['Alpha'])
            else:bs.inputs['Alpha'].default_value=.37
world=bpy.data.worlds.new('Snow sky');sc.world=world;world.use_nodes=True
world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.002,.005,.013,1)
def lamp(name,pt,col,power,r=.022,look=None,sx=1,sy=1):
    d=bpy.data.lights.new(name,'AREA' if look else 'POINT');o=bpy.data.objects.new(name,d);sc.collection.objects.link(o)
    o.location=pt;d.energy=power; d.color=col
    if name=='light carried':o.visible_glossy=False
    if look:
        d.shape='RECTANGLE';d.size=sx;d.size_y=sy;o.rotation_euler=(V(look)-V(pt)).to_track_quat('-Z','Y').to_euler()
    else:d.shadow_soft_size=r
if room=='nana':
    lamp('snow',(-2.65,-2.8,6.75),(.395,.595,1),135,look=(1.8,-4.63,1.91),sx=3.8,sy=3.4)
    lamp('window',(2.1,.02,4.404),(.32,.54,1),4.1,look=(2.1,3,3.62),sx=1.6,sy=1.45)
    lamp('side',(.02,4.25,4.504),(.42,.66,1),2.85,look=(3.1,4.25,3.612),sx=.68,sy=1.31)
    lamp('candle',(.565,3.111,3.948),(1,.44,.18),.075 if 'wick' in shots else 2.1,.014)
    if 'wick' in shots:lamp('diffuse bounce',(.694,3.226,4.195),(1,.55,.27),1.53,.121)
    if os.environ.get('UP_REST'):
        if os.environ.get('UP_RAKE'):lamp('light carried',(.858,3.07,4.089),(1,.742,.51),3.21,.096)
        else:lamp('light carried',(1.508,3.196,4.431),(1,.79,.611),4.7,.169)
    if 'quiltpost' in shots:lamp('light carried',(3.18,3.138,3.91),(1,.724,.467),3.25,.113)
    if 'bedknob' in shots:lamp('light carried',(1.128,3.405,3.613),(1,.706,.493),.58,.06)
    if 'glass' in shots:lamp('light carried',(.747,3.32,3.877),(1,.69,.49),.34,.051)
    lamp('doorway',(5.18,2.54,4.64),(1,.598,.29),3,.17)
    if 'collar' in shots:lamp('collar torch',(2.639,3.9,4.639),(1,.72,.52),.59,.082)
    if 'care' in shots:lamp('tea torch',(1.094,4.306,4.034),(1,.66,.39),.58,.081)
    if 'buttons' in shots:lamp('buttons torch',(2.792,1.431,3.884),(1,.61,.35),.43,.034)
    if {'vanity','armoire','bottles','powder'} & set(shots):lamp('light carried',(3.53,3.76,4.092),(1,.618,.331),.85,.051)
    for key in ['dy_nana','dy_door_nana']:
        if key in bpy.data.objects:bpy.data.objects[key].rotation_euler.z=1.448
elif room=='landing':
    lamp('sconce',(4.871,3.78,4.964),(1,.42,.168),9,.052)
    lamp('baby',(6.469,6.49,3.29),(1,.41,.09),.55,.042)
    lamp('stair',(7.243,3.54,4.332),(.31,.53,1),14,look=(4.88,3.31,3.43))
elif room=='bath':
    if 'cabinet' in shots:
        bpy.data.objects['dy_cabinet_bath'].rotation_euler.z=math.radians(-105)
    lamp('tube',(4.88,8,4.93),(.96,.93,.78),6,look=(5.9,8,3.94),sx=.56,sy=.05)
    lamp('frost',(5.8,10.03,4.61),(.4,.61,1),3.8,look=(5.906,7.54,4.03))
elif room=='closet':
    lamp('pull',(5.52,.94,5.149),(1,.48,.21),8,.047)
    for ob in sc.objects:
        if 'closet' in ob.name and ob.name.startswith('dy_'):ob.hide_render=True
else:
    lamp('window',(2.22,10.04,4.433),(.41,.62,1),14,look=(2.45,6.65,3.362))
    if {'hem','dress','iron'} & set(shots):lamp('light carried',(2.884,6.36,4.48),(1,.695,.455),1.25,.072)
    lamp('sew',(2.88,8.77,4.81),(1,.578,.29),6,.135)
camdata=bpy.data.cameras.new('Eye')
cam=bpy.data.objects.new('Eye',camdata);sc.collection.objects.link(cam);sc.camera=cam
camdata.clip_start=.006;camdata.clip_end=35
views={
 'profile4':((1.193,2.759,4.054),(.733,2.333,3.791),54),
 'fingers4':((1.476,2.504,4.264),(1.285,2.33,3.837),61),
 'door4':((4.3,2.35,4.57),(1.304,2.306,3.804),56),
 'rd1':((.985,2.427,4.134),(.744,2.347,3.806),59),
 'rd2':((1.611,2.561,4.193),(1.264,2.327,3.824),57),
 'rd3':((2.182,3.575,4.475),(1.216,2.342,3.704),70),
 'restwide':((3.595,3.294,4.539),(.891,2.334,3.664),66),
 'restnose':((.902,2.589,4.055),(.734,2.35,3.809),58),
 'restbelly':((1.689,2.817,4.17),(1.198,2.38,3.811),62),
 'restbed':((1.67,3.78,4.763),(1.134,2.3,3.754),72),
 'restfeet':((2.565,2.662,4.09),(2.027,2.339,3.607),66),
 'restside':((1.333,3.027,3.975),(.82,2.35,3.806),52),
 'emptychair':((1.65,3.45,4.15),(1,1.6,3.6),80.78),
 'corners':((3.68,2.358,3.973),(2.25,2.15,3.469),76),
 'quiltpost':((2.796,3.071,3.592),(2.322,2.89,3.392),67),
 'door':((4.45,2.54,4.57),(.696,2.32,3.875),71),
 'whole':((3.651,3.794,4.422),(.82,2.199,3.921),74),
 'linen':((1.041,3.065,3.977),(.76,2.507,3.689),57),
 'proof':((3.858,3.146,4.296),(.61,2.393,3.839),68),
 'portrait':((.767,3.408,3.783),(.451,3.344,3.667),54),
 'wide':((3.811,4.163,4.57),(.82,2.107,3.756),75),
 'window':((3.553,.888,4.57),(1.089,2.933,3.883),78),
 'detail':((1.071,3.615,4.023),(.578,3.203,3.711),59),
 'newcopper':((.827,3.291,3.868),(.71,3.239,3.608),17),
 'newglass':((.687,3.015,3.752),(.436,3.107,3.655),38),
 'newwax':((.796,3.244,3.964),(.565,3.111,3.807),39),
 'bedknob':((1.15,3.227,3.487),(.838,3.235,3.483),63),
 'pillowedge':((.85,2.50,3.914),(.63,2.375,3.678),66),
 'wheat':((.788,3.251,3.792),(.71,3.239,3.608),19),
 'glass':((.697,3.015,3.744),(.436,3.107,3.655),43),
 'wick':((.761,3.225,4.113),(.565,3.111,3.906),48),
 'coins':((.929,3.304,3.827),(.653,3.268,3.648),68),
 'close':((.816,3.421,3.843),(.558,3.232,3.709),69),
 'pillow':((1.014,2.624,3.878),(.749,2.368,3.621),66),
 'vanity':((3.60,3.95,4.232),(4.52,3.95,4.139),81),
 'collar':((2.218,4.018,4.597),(2.124,4.38,4.553),61),
 'dress':((2.641,7.128,4.204),(3.15,5.57,3.842),76),
 'hem':((2.905,5.962,4.237),(3.061,5.703,4.175),49),
 'gifts':((1.165,7.136,4.243),(.506,7.287,3.827),62),
 'yours':((.751,7.072,4.034),(.578,7.084,3.815),47),
 'rack':((2.128,6.663,4.243),(.435,6.722,3.882),77),
 'iron':((1.88,6.507,4.451),(1.6,5.658,3.777),77),
 'needle':((2.178,9.314,3.938),(2.065,9.563,3.793),60),
 'pins':((2.762,9.051,3.877),(2.678,9.325,3.762),52),
 'machine':((2.424,8.643,4.179),(2.266,9.56,3.793),75),
 'dummy':((3.977,7.247,4.249),(3.15,5.57,3.74),79),
 'canvas':((3.497,6.586,4.427),(3.15,5.57,4.117),73),
 'tape':((3.18,6.007,4.086),(3.11,5.68,4.023),67),
 'table':((.821,3.315,3.865),(.603,3.217,3.707),79),
 'bottles':((4.084,4.315,3.873),(4.379,4.292,3.791),65),
 'powder':((3.978,3.72,3.926),(4.187,3.661,3.742),62),
 'care':((1.043,4.309,3.967),(.836,4.765,3.55),63),
 'buttons':((2.813,1.751,3.658),(2.432,1.721,3.51),69),
 'walker':((1.584,1.105,3.827),(.763,.386,3.481),69),
 'armoire':((3.108,2.246,4.57),(2.35,4.679,3.993),68),
 'landing':((5.512,6.277,4.57),(5.532,2.664,4.081),74),
 'press':((5.237,.974,4.47),(5.093,.709,4.372),70),
 'sheets':((6.018,1.217,4.142),(6.364,1.031,4.023),67),
 'sachet':((5.357,.994,4.516),(5.475,.602,4.408),60),
 'press3':((5.295,1.363,4.562),(5.323,.466,4.27),85),
 'closet':((5.231,2.184,4.571),(5.478,.433,4.257),77),
 'teeth':((5.157,8.105,4.037),(4.882,8.245,3.848),49),
 'bristles':((5.077,8.479,4.239),(4.814,8.55,4.028),49),
 'stockings':((6.358,6.852,3.834),(6.53,7.186,3.445),77),
 'oxide':((5.181,7.917,4.009),(4.875,7.999,3.722),54),
 'bath':((5.258,6.801,4.573),(5.488,8.443,4.177),82),
 'cabinet':((5.609,8.384,4.531),(4.745,7.963,4.334),78),
 'basin':((5.892,7.623,4.496),(4.817,8.099,4.115),73),
 'fern':((5.858,9.596,4.328),(6.045,9.829,4.189),63),
 'tap':((5.154,7.844,4.012),(4.828,8,3.849),69),
 'rail':((5.534,7.015,4.518),(6.19,8.232,4.218),78),
 'spools':((1.264,6.295,4.407),(.314,6.372,4.347),75),
 'sewing':((4.094,5.971,4.57),(1.91,8.467,3.963),75),
}
for shot in shots:
    if room=='sewing':bpy.data.objects['dy_dresscloth'].hide_render=shot in ('canvas','tape')
    eye,to,degrees=views[shot]
    cam.location=eye;cam.rotation_euler=(V(to)-V(eye)).to_track_quat('-Z','Y').to_euler()
    camdata.angle=math.radians(degrees)
    sc.render.filepath=str(ROOT/f'review/UP/{shot}.png')
    bpy.ops.render.render(write_still=True)
