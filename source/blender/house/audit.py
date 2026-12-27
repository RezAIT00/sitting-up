"""Validate the live plan against closed doors, plus walking/head clearance with them opened."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
root=here.parents[1]
plan=json.loads((root/'plan.json').read_text(encoding='utf-8-sig'))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
for name in ['shell','mudroom','basement','outside']:
    f=here/(name+'.blend')
    if 'test' not in sys.argv or not f.exists():f=root/'blender/publish'/(name+'.blend')
    with bpy.data.libraries.load(str(f)) as (src,dst):dst.objects=[x for x in src.objects if not x.startswith(('co_','sp_'))]
    for o in dst.objects:s.collection.objects.link(o)
def refresh():
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
dg=refresh()
for im in bpy.data.images:
    assert im.source!='FILE' or Path(bpy.path.abspath(im.filepath)).exists(),im.filepath
def cast(start,d,maxdist):
    hit,p,n,i,o,M=s.ray_cast(dg,Vector(start),Vector(d),distance=maxdist)
    return (o.name,p) if hit else ('',None)
def near(a,b):return (Vector(a)-Vector(b)).length<.0001
holes=[]
for d in plan['doors']:
    x=d['axis']=='x';a=(sum(d['at'])/2);z=plan['rooms'][d['a']]['z']
    def point(depth,u,h):return (depth,u,z+h) if x else (u,depth,z+h)
    u=sum(d['span'])*.5
    if 'hinge' in d:
        o=s.objects['dy_'+d['id']];kn=s.objects[o.name+'_knob']
        assert near(o.matrix_world.translation,point(a,d['hinge'][0],0)),o.name
        assert max(o.dimensions)<2.20,(o.name,o.dimensions)
        assert kn.parent==o and near(kn.matrix_world.translation,o['house_knob_world']),kn.name
        got=cast(point(a-.10,u,.941),(1,0,0) if x else (0,1,0),.20)
        assert got[0]==o.name,(d['id'],got)
        o.rotation_euler.z=math.radians(87*o['house_swing_sign'])
    for level in [.12,.95,1.62,1.89]:
        for shift in [-.167,0,.167]:
            holes.append((d['id'],point(a-.161,u+shift,level),(1,0,0) if x else (0,1,0),.322))
dg=refresh()
for id,a,d,l in holes:
    got=cast(a,d,l)
    assert not got[0],(id,a,got)
for f in plan['stairs']:
    count=f['risers']
    for i in range(count-1):
        y=f['y_bottom']+(i+.49)*f['going']
        z=f['z0']+(i+1)*(f['z1']-f['z0'])/count
        for dx in (-.21,0.,.21):
            p=(sum(f['x'])/2+dx,y,z+.033)
            got=cast(p,(0,0,-1),.058)
            assert got[0],(f['id'],i,p,'no step')
            got=cast(p,(0,0,1),1.875)
            assert not got[0],(f['id'],i,p,'headroom',got)
for w in plan['windows']:
    o=s.objects['dy_'+w['id']]
    assert abs(o.location.z-(plan['rooms'][w['room']]['z']+w['bottom']+.021))<.001
assert len([o for o in s.objects if o.name.startswith('dy_breaker_')])==10
assert len([o for o in s.objects if o.name.startswith('dy_coat')])==6
assert s.objects['dy_bolt_basement'].parent==s.objects['dy_basement']
print('PASS: all image links, 9 hinge and knob pivots, 120 open doorway casts, 81 tread + 81 headroom casts, 10 sash elevations, bolt and breaker and coat names.')

eye=Vector((2.95,.9,-.83))
for x in (6.07,6.36,6.55,6.75,6.92):
    for y in (5.103,5.19,5.289):
        point=Vector((x,y,-2.45))
        got=cast(eye,(point-eye).normalized(),(point-eye).length+.005)
        assert got[0],('leak to sky below cellar stair',x,y)
        assert cast(point+Vector((0,0,.02)),(0,0,-1),.04)[0]=='st_basement_slab'
print('PASS: cellar stair foundation, 15 original sight lines and 15 slab contacts.')

from mathutils.bvhtree import BVHTree
for name in ['st_hall_walnut','st_hall_walls','st_hall_strip_oak','st_landing_walls','st_nana_walls']:
    obj=s.objects[name]
    mesh=obj.data
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    tests=[]
    if name=='st_hall_walnut':
        for i in range(13):
            y=1.899+i*.281;h=1.084375+(y-1.7)*.7375
            for x in (6.024,6.040,6.05,6.065):tests.append(((x,y,h+.079),(0,0,-1)))
        # Also sample the ray ENGINE caught, from the stair side.
        u=-710/540*math.tan(math.radians(35));v=190/540*math.tan(math.radians(35));a,b=math.radians(60),math.radians(12)
        ray=Vector((math.cos(a)*math.cos(b)+u*math.sin(a)-v*math.cos(a)*math.sin(b),math.sin(a)*math.cos(b)-u*math.cos(a)-v*math.sin(a)*math.sin(b),math.sin(b)+v*math.cos(b))).normalized()
        a,n,i,t=tree.ray_cast(Vector((6.3,1.9,1.62)),ray,2.)
        assert i is not None and n.dot(ray)<0,('stair side',a,n,t)
        print('PASS engine rail ray',t,n.dot(ray))
    elif name.endswith('_oak'):
        tests=[((5.41+.019*i,1.117,.045),(0,0,-1)) for i in range(12)]
    else:
        room=plan['rooms'][name.split('_')[1]]
        x,y,X,Y=room['rect']
        tests=[((x+.18,y+.076+f*.031,room['z']+1.011),(-1,0,0)) for f in range(10)]
    normals=[]
    for p,d in tests:
        loc,normal,idx,dist=tree.ray_cast(Vector(p),Vector(d),.25)
        if idx is None:continue
        normals.append(round(normal.dot(Vector(d)),3))
    assert normals and max(normals)<0,(name,normals)
    print('PASS front faces',name,len(normals),max(normals))

for door in plan['doors']:
    axis=0 if door['axis']=='x' else 1
    target=door['b'];profile='st_'+target+'_door_trim_'+door['id']
    o=s.objects[profile];mesh=o.data
    side=1 if door['id']=='back' else -1
    if target in plan['rooms'] and door['id']!='basement':
        side=1 if plan['rooms'][target]['rect'][axis]>sum(door['at'])/2 else -1
    line=door['at'][int(side>0)]
    z=plan['rooms'][door['a']]['z']+1.15
    tree=BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    for a in [door['span'][0]-.024,door['span'][1]+.024]:
        origin=Vector((line+side*.14,a,z) if not axis else (a,line+side*.14,z))
        ray=Vector((-side,0,0) if not axis else (0,-side,0))
        point,n,i,d=tree.ray_cast(origin,ray,.18)
        assert i is not None and n.dot(ray)<-.99 and abs(d-.121)<.00015,(profile,i,d,n)
print('PASS 20 opposite-facing door casing rays.')

# A bevel at the projected edge of the medicine cabinet cut a visible groove
# through the dado. Check the surface plane on either side as well as the join.
wall=s.objects['st_bath_mouldings']
mesh=wall.data
tree=BVHTree.FromPolygons([wall.matrix_world@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
bath=plan['rooms']['bath']
x=bath['rect'][0]+.10
for y in [7.71,8.29]:
    for dy in [-.002,-.0004,0,.0004,.002]:
        for dz in [.61,.91]:
            p,n,i,d=tree.ray_cast(Vector((x,y+dy,bath['z']+dz)),Vector((-1,0,0)),.13)
            assert i is not None and n.x>.999 and abs(d-.088)<.00004,('tile seam',p,n,d)
print('PASS 20 bath tile face checks under cabinet edges.')

# CHECK's head-height route along the north edge of the laundry.
pipes=s.objects['st_basement_pipes']
wire=[v for f in pipes.data.polygons if pipes.data.materials[f.material_index].name.partition('.')[0]=='house_black' for v in f.vertices]
assert wire,[m.name for m in pipes.data.materials]
low=min((pipes.matrix_world@pipes.data.vertices[j].co).z for j in wire)-plan['rooms']['basement']['z']
assert low>1.99,('basement wiring',low)
print('PASS lowest wire above basement floor',round(low,4))

# Walk-up test 2, black flecks above the stringer. Probe the cross section
# where every projecting nosing meets the strip against the wallpaper.
main=plan['stairs'][0]
r=(main['z1']-main['z0'])/main['risers']
count=0
for i in range(14):
    y=main['y_bottom']+i*main['going']-.027
    z=(i+1)*r
    for x in [6.921,6.937,6.947]:
        obj,pt=cast((x,y,z+.064),(0,0,-1),.094)
        assert obj=='st_hall_walnut' and pt.z>z+.005,(i,x,pt,obj)
        count+=1
print('PASS 42 nosing covers.')

webs=s.objects['st_basement_webs']
bottom=min((webs.matrix_world@v.co).z for v in webs.data.vertices)
assert bottom>=-.646,('web below joists',bottom)
print('PASS basement cobweb bottom',round(bottom,4))
