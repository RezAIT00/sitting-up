"""Cycles validation for the four actual sightlines, with the same registered yard."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from winterlight import *
from mathutils import Matrix
args=sys.argv[sys.argv.index('--')+1:]
def opt(k,default):return next((v.split('=',1)[1] for v in args if v.startswith(k+'=')),default)
views={
 'door':((5.437,.753,1.62),(5.273,-4.379,-.306),83,'dawn'),
 'feet':((5.487,.382,1.494),(5.38,-1.163,-.054),68,'dawn'),
 'up':((2.247,.533,4.57),(4.536,-5.69,3.021),75,'night'),
 'stride':((2.32,.396,4.57),(7.63,-7.45,-.244),34,'night'),
 'trail':((1.76,.852,4.57),(7.866,-7.781,-.21),38,'night'),
 'down':((2.621,.543,1.62),(2.11,-5.33,1.497),71,'night'),
 'east':((6.618,3.443,4.013),(12.25,2.639,4.433),74,'night'),
 'front':((8.11,-9.71,1.903),(4.933,-.86,2.08),77,'dawn'),
 'porch':((5.474,-.44,1.69),(5.05,-3.471,.425),84,'dawn'),
 'birds':((5.475,-4.065,7.602),(5.524,-4.183,-.26),83,'dawn'),
 'heel':((5.614,-.29,.258),(5.474,-.514,-.03),56,'dawn')
}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def loadscene(file,filters=None):
    folder=ROOT/'blender/publish'
    if file=='outside' and 'test' in args:folder=HERE
    with bpy.data.libraries.load(str(folder/(file+'.blend'))) as (s,t):
        t.objects=[n for n in s.objects if not n.startswith(('co_','sp_','ac_')) and (filters is None or filters(n))]
    for o in t.objects:
        if not o:continue
        sc.collection.objects.link(o)
def camview():
    ca=bpy.data.objects.new('eye',bpy.data.cameras.new('eye'))
    sc.collection.objects.link(ca);sc.camera=ca
    ca.data.clip_start=.012;ca.data.clip_end=370.
    return ca
def opendoor():
    a=Vector((4.95,.125,0));r=Matrix.Rotation(radians(93),4,'Z')
    for name in ['dy_front','dy_front_knob']:
        o=sc.objects.get(name)
        if o:o.location=a+r@(o.location-a);o.rotation_euler.z+=radians(93)
def photograph():
    setup(sc,int(opt('s',9)),opt('device','GPU'))
    loadscene('shell')
    loadscene('outside')
    if 'rooms' in args:
        for k in ('hall','landing','living','nana'):loadscene(k)
    if 'distance' in args:
        from district import district
        district(sc)
    if 'skyplate' in args:
        from cyclorama import screen
        horizon=screen(sc)
    for im in bpy.data.images:
        if im.source=='FILE' and not Path(bpy.path.abspath(im.filepath)).exists():print('MISSING',im.filepath)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_depth='8'
    sc.render.image_settings.color_mode='RGB'
    sc.render.film_transparent=False
    sc.render.resolution_x=int(opt('w',960));sc.render.resolution_y=int(opt('h',640))
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    eye=camview();opendoor()
    for key in args:
        if key not in views:continue
        pos,target,deg,state=views[key]
        eye.location=pos;eye.rotation_euler=(Vector(target)-eye.location).to_track_quat('-Z','Y').to_euler()
        eye.data.angle=radians(deg)
        sky(sc,state,state=='dawn')
        if 'skyplate' in args:horizon(state)
        if state=='night':
            sc.view_settings.exposure=2.27
            if 'distance' in args:
                from district import windowlamp
                windowlamp(sc)
        else:
            sc.view_settings.exposure=.4
            sc.objects.get('first sun').data.energy=2.25
        sc.render.filepath=str(REVIEW/(opt('tag','w_')+key+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':photograph()
