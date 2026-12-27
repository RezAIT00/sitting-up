"""Simulate the cabinet veil and the sheet in Blender. Run via the CPU build gate.
The collision shells are the visible surfaces of Opal, projected along the
contact direction. All distances in metres. Local +Z points out of the mirror.
"""
from pathlib import Path
import math,os,sys,time,bpy,numpy as np
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[2]
out=root/'tmp'/'up';out.mkdir(exist_ok=True)
inbox=root/'tmp'/'nana'
data=np.load(inbox/'for_up.npz')
action=sys.argv[sys.argv.index('--')+1]
now=time.monotonic()
def say(*s): print('%6.1f'%(time.monotonic()-now),*s,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.threads_mode='FIXED';sc.render.threads=4
sc.frame_start=1;sc.frame_end=85;sc.render.fps=50
from numpy import sin,cos,pi,exp,maximum as mx,minimum as mn,abs,sqrt
def G(x,c,w):return exp(-((x-c)/w)**2)
def S(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)
def grid(X,Y,Z):return np.stack([X,Y,Z],-1)
def obj(name,points,down=True):
    h,w=points.shape[:2]
    faces=[(j,j+w,j+w+1,j+1) if down else (j,j+1,j+1+w,j+w) for j in (y*w+x for y in range(h-1) for x in range(w-1))]
    me=bpy.data.meshes.new(name)
    me.from_pydata(points.reshape(-1,3).tolist(),[],faces);me.update()
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    return ob
def front(v,f,x,y):
    b=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    def sample(a,c):
        hit=b.ray_cast((a,c,.82),(0,0,-1))[0]
        return hit.z if hit is not None else -.055
    return np.fromiter((sample(float(a),float(c)) for a,c in zip(x.ravel(),y.ravel())),dtype=float).reshape(x.shape)
def collision(name,X,Y,Z,other=None,move=False):
    o=obj(name,grid(X,Y,Z),Y[0,0]>Y[-1,0])
    if other is not None:
        o.shape_key_add(name='Closed')
        jaw=o.shape_key_add(name='Open')
        jaw.data.foreach_set('co',grid(X,Y,other).astype('f').ravel())
        for i,q in [(1,0),(13,0),(21,1),(47,1)]:
            jaw.value=q;jaw.keyframe_insert('value',frame=i)
    if move:
        for i,z in [(1,-.199),(6,-.192),(12,0),(27,0),(36,-.217),(48,-.217)]:
            o.location.z=z;o.keyframe_insert('location',index=2,frame=i)
    o.modifiers.new('Contact','COLLISION')
    o.collision.thickness_outer=.0023;o.collision.thickness_inner=.004
    o.collision.cloth_friction=4
    o.hide_render=True
    return o
def cloth(start,pins,stop,keep,label):
    h,w=start.shape[:2]
    o=obj(label,start)
    if pins is not None:
        g=o.vertex_groups.new(name='Pinned selvage')
        for i in np.flatnonzero(pins):g.add([int(i)],float(pins.flat[i]),'REPLACE')
    cl=o.modifiers.new('Cotton','CLOTH')
    s=cl.settings;c=cl.collision_settings
    s.quality=6
    s.mass=.047 if label=='veil' else .025
    s.tension_stiffness=23;s.compression_stiffness=19;s.shear_stiffness=9
    s.bending_stiffness=.032 if label=='veil' else .024
    s.tension_damping=5;s.compression_damping=5;s.shear_damping=4;s.bending_damping=.75
    s.air_damping=1.35
    if pins is not None:s.vertex_group_mass=g.name;s.pin_stiffness=20
    c.use_collision=True;c.distance_min=.0022;c.collision_quality=5;c.use_self_collision=False
    cl.point_cache.frame_start=1;cl.point_cache.frame_end=stop
    say(label,'vertices',h*w,'start')
    for t in range(1,stop+1):
        sc.frame_set(t)
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        co=np.empty((h,w,3),dtype='f')
        ev.data.vertices.foreach_get('co',co.ravel())
        if t in keep:np.save(out/(label+str(t)+'.npy'),co)
        if t%4==0 or t in keep:say('Frame',t,'range',np.round(co.min((0,1)),3),np.round(co.max((0,1)),3))
        assert np.all(np.isfinite(co)) and np.max(abs(co))<8
def head(k):
    v=data['face'+str(k)+'_v'].astype(float)
    x,z,y=v.T;y=-y-.636
    a=.083
    return grid(cos(a)*x-sin(a)*y-.008,sin(a)*x+cos(a)*y+.025,z-.102),data['face'+str(k)+'_f']
def hand(side):
    p='palm' if side==1 else 'palm_L'
    v=data[p+'_v'].astype(float)
    x,y,z=v.T
    x*=.913;y*=.913
    a=.126*side-.094
    # Tips bear most of the load. Palms lean back into the glass.
    return grid(.157*side+cos(a)*x-sin(a)*y,.080-.035*side+sin(a)*x+cos(a)*y,.148-.86*z+.505*y),data[p+'_f']
def veil():
    sc.gravity=(0,-9.81,0)
    # Both jaws have corresponding collision samples, including the oral opening.
    y,x=np.mgrid[.174:-.152:98j,-.115:.098:69j]
    closed=front(*head(0),x,y);opened=front(*head(1),x,y)
    collision('Opal',x,y,closed,opened,True)
    shapes=[head(0),head(1)]
    for side in (-1,1):
        y,x=np.mgrid[.184:-.21:105j,-.103:.104:62j];x+=side*.17
        a=hand(side);shapes.append(a)
        collision('Palm'+str(side),x,y,front(*a,x,y),move=True)
    # Full resolution contact data is kept for the second, finer solve.
    y,x=np.mgrid[.43:-.43:431j,-.344:.344:345j]
    z=[front(*a,x,y) for a in shapes]
    np.savez(out/'veil_contact.npz',x=x,y=y,closed=z[0],opened=z[1],left=z[2],right=z[3])
    y,x=np.mgrid[.43:-.43:101j,-.344:.344:83j]
    fold=.0095*sin(67*x+1.15*sin(9*y))+.0059*cos(104*x+6*y)+.003*sin(22*x-13*y)
    z=fold+.009*sin(19*x+8*y)+.0014*cos(169*x-14*y)
    pins=mx(S((y-.382)/.045),.29*S((abs(x)-.311)/.033))
    pins=mx(pins,.15*S((-.35-y)/.08))
    cloth(grid(x,y,z),pins,47,[5,10,12,13,15,18,21,23,26,27,30,34,36,41,47],'veil')
if action=='veil':veil()


def bed():
    sc.gravity=(0,0,-9.81)
    d=np.load(inbox/'bed_collision.npz')
    # Put the bed into the same local coordinates as bed.bin. Render with
    # the bedroom's exact pillow and fitted sheet as collision bodies.
    path=root/'blender'/'publish'/'nana.blend'
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        dst.objects=['dy_bed_hollow','st_nana_pressed_sheet']
    def original(ob):
        vs=np.array([tuple(ob.matrix_world@v.co) for v in ob.data.vertices])
        ob.data.calc_loop_triangles()
        f=np.array([tuple(p.vertices) for p in ob.data.loop_triangles])
        return grid(vs[:,1]-2.35,1.37-vs[:,0],vs[:,2]-3.57),f
    for o in dst.objects:sc.collection.objects.link(o);o.hide_render=True
    bpy.context.view_layer.update()
    pillow,linen=map(original,dst.objects)
    def convert(v):return grid(v[:,0],-v[:,2],v[:,1])
    y,x=np.mgrid[.94:-.93:564j,-1.075:.791:504j]
    fitted=front(*linen,x,y);cushion=front(*pillow,x,y)
    body=front(convert(d['v'][0]),d['f'],x,y)
    head0=front(convert(data['face0_v']),data['face0_f'],x,y)
    head1=front(convert(data['face1_v']),data['face1_f'],x,y)
    head=mx(head0,0)*.931+mx(head1,0)*.069
    head=mx(head-.35*mx(0,head-head0),-.055)
    # The detailed actor takes the place of the coarse head on the collision body.
    mask=S((y-.524)/.026)*S((.763-y)/.024)*S((.073-abs(x))/.018)
    body=body*(1-mask)+np.where(head>.11,head,body)*mask
    # At rest her hands cross just above the waist. The actor's own folded
    # pose is also used in the reveal. Bring the wrists down off the chest.
    px,pz,py=convert(data['hand_v']).T
    palm=px+.066;fingers=pz-.404;angle=-.572
    u=palm*cos(angle)-fingers*sin(angle);v=palm*sin(angle)+fingers*cos(angle)
    for side in [-1,1]:
        xx=-side*u+.031*side
        yy=v+.10+.023*side
        high=py+.039-.018*side+.004*sin(44*u)-.018*S((abs(xx)-.046)/.067)
        body=mx(body,front(grid(xx,yy,high),data['hand_f'],x,y))
    floor=mx(fitted,cushion)
    np.savez(out/'bed_contact.npz',x=x,y=y,fitted=fitted,pillow=cushion,body=body)
    # Collision proxies sampled every 7 to 11 mm. Leave the toes clear.
    def add(name,a,r,c,s):
        sec=np.s_[r[0]:r[1]:s,c[0]:c[1]:s]
        collision(name,x[sec],y[sec],a[sec])
    add('Mattress',fitted,(0,-1),(0,-1),3)
    add('Feather pillow',cushion,(1,195),(160,408),3)
    add('Body and folded hands',body,(40,502),(219,365),2)
    h,w=121,115
    v,u=np.mgrid[0:1:complex(h),0:1:complex(w)]
    x=-1.023+1.786*u+.009*sin(7*v+5*u)
    y=.938-1.775*v+.016*sin(6.7*u+2*v)+.011*cos(4*u+3*v)
    z=.352+.011*sin(33*u+5*v+sin(18*v))+.013*sin(16*v+4*u)+.003*sin(83*u+8*v)+.003*sin(86*v+10*u)
    cloth(grid(x,y,z),None,50,[13,17,21,25,29,34,39,44,50],'bed')
if action=='bed':bed()

