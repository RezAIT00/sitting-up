"""Continuous fabric over Opal. Solve on the actor and the floor in Blender.
Use local Three coordinates in all caches. The positive Z direction is her face.
"""
import bpy,numpy as np,sys,time,math
from pathlib import Path
from mathutils.bvhtree import BVHTree
from numpy import pi,sin,cos,exp,abs,sqrt,maximum as mx,minimum as mn
root=Path(__file__).resolve().parents[2];tmp=root/'tmp/up'
d=np.load(root/'tmp/nana/standing.npz')
start=time.monotonic()
mode=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=1;sc.frame_end=126
sc.render.threads_mode='FIXED';sc.render.threads=4
def G(u,a,s):return exp(-((u-a)/s)**2)
def S(u):
    u=np.clip(u,0,1);return u*u*(3-2*u)
def xyz(v):return np.ascontiguousarray(v.reshape(-1,3)[:,[0,2,1]]*[1,-1,1],dtype='f')
def obj(name,v,f):
    m=bpy.data.meshes.new(name);m.from_pydata(xyz(v).tolist(),[],f);m.update()
    o=bpy.data.objects.new(name,m);sc.collection.objects.link(o)
    return o
def motion(o,key):
    if not key:return
    o.shape_key_add(name='Start')
    stamps=[1]+[t for t,v in key]+[key[-1][0]+5]
    for i,(t,v) in enumerate(key):
        k=o.shape_key_add(name='Pose_%03d'%t,from_mix=False)
        k.data.foreach_set('co',xyz(v).ravel())
        for f,a in [(stamps[i],0.),(t,1.)]+([(stamps[i+2],0.)] if i<len(key)-1 else []):
            k.value=a;k.keyframe_insert('value',frame=int(f))
def collider(o,friction):
    o.modifiers.new('Contact','COLLISION')
    c=o.collision;c.thickness_outer=.0024;c.thickness_inner=.003;c.cloth_friction=friction;c.use_culling=False
def rings(h,w):
    return [(j*w+i,(j+1)*w+i,(j+1)*w+(i+1)%w,j*w+(i+1)%w) for j in range(h-1) for i in range(w)]+[list(range(w))]
def actor(v):
    x,y,z=v.T
    stoop=S((y-.783)/.73)
    return np.stack((x-.017*stoop+.014*G(y,.82,.203), y-.093*x*G(y,1.29,.216)-.007*stoop, z+.040*stoop+.023*x*G(y,.762,.238)),-1)
def pattern():
    h,w=117,92
    t,u=np.mgrid[0:1:complex(h),0:1:complex(w+1)]
    t=t[:,:-1];a=2*pi*(u[:,:-1]-.5)
    # Yarn runs further down the left shoulder, and one corner trails the other.
    back=S((-cos(a)+.04)/.82)
    haem=.047-.321*back+.035*sin(a+.54)+.031*sin(3*a+.93)
    y=1.612-1.546*t**1.33+(haem-.066)*S((t-.72)/.28)
    knots=np.array([[-.38,.356,.294,-.052],[0,.313,.249,-.026],[.36,.294,.212,-.014],
        [.68,.271,.219,.01],[.92,.274,.213,.018],[1.13,.266,.204,.035],
        [1.31,.241,.194,.044],[1.354,.208,.18,.046],[1.375,.185,.156,.068],
        [1.41,.126,.131,.09],[1.46,.102,.132,.094],[1.515,.098,.119,.094],
        [1.558,.091,.104,.094],[1.584,.073,.083,.094],[1.601,.044,.051,.094],[1.612,.005,.005,.094]])
    rx,rz,mid=[np.interp(y,knots[:,0],c) for c in knots.T[1:]]
    free=S((1.485-y)/.28)
    a=a+.07*free*sin(a*2+3*t)-.038*sin(a*4-1.6*t)
    # A few slack pleats set the direction of individual lines of tension.
    f=a+.075*sin(a*3+t*2)+.018*cos(6*a-5*t)+.055*t
    ripple=.009*sin(7*f+1.5)+.006*cos(13*f+5*t)+.004*sin(19*f+4*t)
    ripple+=.016*G(f,-.63,.135)-.01*G(f,1.11,.15)+.009*G(f,.35,.152)
    x=sin(a)*(rx+free*ripple)-.017*S((y-.91)/.48)
    z=mid+cos(a)*(rz+free*ripple)
    y-=x*.081*G(y,1.34,.19)+.035*S((y-1.46)/.125)
    pool=mx(0,.012-y)
    z+=pool*cos(a)*.89;x+=pool*sin(a)*.63
    y=mx(y,.009)+pool*(.059+.022*sin(6*a))+.009*sin(47*pool)
    v=np.stack([x,y,z],2)
    grip=S((y-1.532)/.039)
    grip=mx(grip,.49*G(x,-.013,.054)*G(y,1.45,.049)*S((z-.159)/.046))
    return v,grip
rest=actor(d['rest'])
track=[];stop=45
if mode=='walk':
    track=[(5+j*2,actor(d['walk'][j%16])) for j in range(34)];stop=71
elif mode=='reach':
    track=[(5+j*3,actor(v)) for j,v in enumerate(d['reach'])];stop=40
woman=obj('Opal',rest,d['f'].tolist());motion(woman,track);collider(woman,8)
floor=obj('Carpet',np.array([[-2,0,-2],[2,0,-2],[2,0,2],[-2,0,2]]),[(3,2,1,0)]);collider(floor,4)
v,pin=pattern()
if mode!='rest':v=np.load(tmp/'stand_rest.npy')[-1].astype(float)
h,w=v.shape[:2]
fabric=obj('Percale',v,rings(h,w))
centre=rest[:,1]>1.467
motions=[]
for t,q in track:
    travel=(q[centre]-rest[centre]).mean(axis=0)
    motions.append((t,v+travel[None,None,:]))
motion(fabric,motions)
g=fabric.vertex_groups.new(name='Friction')
for i in np.flatnonzero(pin>.014):g.add([int(i)],float(pin.flat[i]),'REPLACE')
cl=fabric.modifiers.new('Thin cotton','CLOTH')
s=cl.settings;s.quality=5;s.mass=.065;s.air_damping=1.84
s.tension_stiffness=24;s.compression_stiffness=18;s.shear_stiffness=6;s.bending_stiffness=.04
s.tension_damping=5;s.compression_damping=5;s.shear_damping=4;s.bending_damping=.61
s.vertex_group_mass=g.name;s.pin_stiffness=6
c=cl.collision_settings;c.use_collision=True;c.distance_min=.0023;c.collision_quality=4
cl.point_cache.frame_start=1;cl.point_cache.frame_end=stop
samples=[]
for t in range(1,stop+1):
    sc.frame_set(t)
    o=fabric.evaluated_get(bpy.context.evaluated_depsgraph_get())
    p=np.empty((h,w,3),'f');o.data.vertices.foreach_get('co',p.ravel())
    p=p[:,:,[0,2,1]];p[:,:,2]*=-1
    assert np.max(abs(p))<3
    samples.append(p)
    if t%10==0 or t==stop:
        print(mode,t,round(time.monotonic()-start,2),p.min((0,1)).round(3),p.max((0,1)).round(3),flush=True)
np.save(tmp/('stand_'+mode+'.npy'),np.array(samples))
if mode=='rest':
    # Native upright face from Opal's detailed portrait in bed coordinates.
    face=np.load(root/'tmp/nana/for_up.npz')
    x,z,y=face['face0_v'].T
    head=np.stack((x-.017,1.447-y-.636,z-.069),1)
    m=BVHTree.FromPolygons(head.tolist(),face['face0_f'].tolist(),all_triangles=True)
    def cast(x,y):
        p=m.ray_cast((x,y,.45),(0,0,-1))[0]
        return p.z if p else 0.
    Y,X=np.mgrid[1.57:1.33:161j,-.135:.105:161j]
    Z=np.array([cast(x,y) for x,y in zip(X.flat,Y.flat)]).reshape(X.shape)
    np.savez(tmp/'face_contact.npz',x=X,y=Y,z=Z,body=rest)

