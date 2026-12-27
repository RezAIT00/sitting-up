"""Seated sheet, handoff to the empty chair. All simulated positions are chair local, Z up.
Run with Blender in a build lane, after NANA has published the seated collision sample.
"""
import bpy,bmesh,time,sys
from math import *
import numpy as np
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent;root=here.parents[1]
work=root/'review'/'DOWN'/'work'
work.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:]
label=args[0];W=int(args[1]);H=2*round(.553*W)+1
scene=None;start=time.monotonic()
def reset():
    global scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.threads_mode='FIXED';scene.render.threads=3;scene.render.fps=30
def mesh(name,v,faces):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],faces);m.update()
    obj=bpy.data.objects.new(name,m);scene.collection.objects.link(obj)
    return obj
def collide(o,friction,offset):
    o.modifiers.new('Surface','COLLISION')
    s=o.collision
    s.use_culling=False;s.cloth_friction=friction;s.thickness_outer=offset;s.thickness_inner=.001
    return o
def block(name,p,s,bevel=0,ang=0,r=0,f=16,offset=.003):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.)
    for v in bm.verts:
        for i in range(3):v.co[i]*=s[i]
    if bevel:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=3,affect='EDGES')
    bm.verts.index_update()
    o=mesh(name,[tuple(v.co) for v in bm.verts],[[v.index for v in q.verts] for q in bm.faces])
    bm.free();o.location=p;o.rotation_euler=(ang,0,r)
    return collide(o,f,offset)
def chair():
    block('Linoleum',(0,0,-.061),(5.,5.,.12),f=7,offset=.001)
    block('Bentwood seat',(0,0,.43),(.452,.442,.073),.022, f=22)
    block('Back rest',(0,.203,.672),(.454,.083,.519),.017,-.105,f=32)
    block('Crest rail',(0,.218,.877),(.457,.085,.116),.017,f=55)
    block('Legs and stretchers',(0,0,.202),(.396,.398,.389),.025,f=5)
def body():
    data=np.load(root/'tmp/nana/chair_collision.npz')
    # Three to Blender. Feet stay where they were as the pelvis comes up to the real seat.
    v=data['v'][-1][:,[0,2,1]].copy()
    v[:,1]*=-1
    x,y,z=v.T
    def smooth(t):
        a=np.clip(t,0,1)
        return a*a*(3.-2.*a)
    lap=smooth((z-.2)/.22)
    spine=smooth((z-.5)/.35)
    neck=smooth((z-.93)/.13)
    forearm=smooth((-y-.1)/.115)*smooth((z-.54)/.07)*(1.-smooth((z-.81)/.07))
    z+=.049*lap
    y-=.036*spine
    z-=.094*forearm
    x+=.015*neck
    a=.35*neck
    Y=y+.067;Z=z-1.025
    y[:]=-.067+Y*np.cos(a)-Z*np.sin(a)
    z[:]=1.025+Y*np.sin(a)+Z*np.cos(a)
    # The collision mesh is never exported.
    o=mesh('Opal, seated',v.tolist(),data['f'].tolist())
    dec=o.modifiers.new('Collision resolution','DECIMATE');dec.ratio=.13
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=dec.name)
    print('Body',v.min(0),v.max(0),flush=True)
    return collide(o,12,.0035)
def start_sheet():
    u,v=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H))
    x=u*1.094-.005
    y=v*1.36-.145
    z=1.372+.011*np.sin(11.2*x+2*y+.77)+.007*np.sin(22.4*y+2*x)+.004*np.sin(30.5*x-5.8*y)
    z-=np.maximum(np.sqrt((x-.02)**2+(y+.2)**2)-.28,0)*.186
    return np.stack([x,y,z],axis=-1).astype('f')
def simulate(coords,occupied,frames,tucking=False):
    reset();chair()
    if occupied:
        body()
    faces=[(i,i+1,i+W+1,i+W) for i in range(W*(H-1)) if i%W!=W-1]
    sheet=mesh('Sheet',coords.reshape(-1,3).tolist(),faces)
    if tucking:
        # Gather the cotton behind the nape, under the chin, and just above the
        # forearms before she lets go. These pins are removed for the fall.
        vg=sheet.vertex_groups.new(name='Gather')
        first=sheet.shape_key_add(name='Thrown over',from_mix=False)
        tuck=sheet.shape_key_add(name='Folded by hand',from_mix=False)
        target=coords.copy()
        grip=[
           (43,46,(.015,-.164,1.292)),(43,43,(.018,-.235,1.251)),
           (46,46,(.088,-.155,1.243)),(40,46,(-.06,-.155,1.244)),
           (43,50,(.013,-.048,1.203)),(43,39,(.009,-.265,1.137)),
           (43,56,(-.017,.018,1.067)),(44,35,(.019,-.215,.988)),
           (36,49,(-.081,-.102,1.101)),(51,49,(.092,-.11,1.095)),
           (37,55,(-.115,.004,1.047)),(51,55,(.109,.023,1.041)),
           (33,53,(-.19,-.022,1.04)),(55,53,(.181,-.015,1.035)),
           (42,28,(-.019,-.192,.764)),
           (39,24,(-.068,-.34,.707)),(47,24,(.073,-.35,.683)),
           (34,31,(-.177,-.242,.795)),(53,31,(.177,-.223,.785))]
        for i,j,p in grip:
            i=int(round(i*(W-1)/86));j=int(round(j*(H-1)/96))
            delta=np.array(p)-coords[j,i]
            for di,dj in [(0,0),(0,1),(-1,0),(1,0),(0,-1)]:
                target[j+dj,i+di]+=delta
                vg.add([(j+dj)*W+i+di],1. if di==dj==0 else .7,'REPLACE')
        tuck.data.foreach_set('co',target.ravel())
        for frame,value in [(1,0),(15,1)]:
            tuck.value=value;tuck.keyframe_insert('value',frame=frame)
        tuck.value=0
        sheet.active_shape_key_index=0
    if not occupied:
        # Pin a few square centimetres of the inner fold to the crease that forms on
        # the empty seat. Keyed over the fall, these guide where the trapped air
        # leaves the sheet instead of allowing an airtight dome to form.
        i,j=np.meshgrid(np.arange(W),np.arange(H))
        x,y,z=coords.transpose(2,0,1)
        crown=round(np.argmax(coords[H//3:2*H//3,W//2,2])+H//3)
        crest=round(np.argmin((coords[:,W//2,1]-.22)**2+(coords[:,W//2,2]-.95)**2))
        seam=crest-round(.52*(H-1)/2.652)
        vg=sheet.vertex_groups.new(name='Seat crease')
        first=sheet.shape_key_add(name='Seated',from_mix=False)
        sink=sheet.shape_key_add(name='Air escapes',from_mix=False)
        goal=coords.copy()
        weight=np.zeros_like(x)
        print('fold placement',crown,crest,seam,flush=True)
        for row,depth,weight0 in ((seam,.10,1.),(seam-round(.24*(H-1)/2.652),-.13,.97)):
            v=abs(j-row)
            d=abs(x+.006)
            take=(v<=1)&(d<.161)
            weight[take]=np.maximum(weight[take],np.clip((.161-d[take])/.04,0,1)*(1-v[take]*.14)*weight0)
            goal[...,1][take]=depth+(j[take]-row)*.022
            goal[...,2][take]=.49+.019*np.sin(35*x[take])**2+.009*np.sin(12*x[take])
        for q,w in enumerate(weight.flat):
            if w>.05:vg.add([q],float(w),'REPLACE')
        sink.data.foreach_set('co',goal.ravel())
        for frame,value in [(1,0),(6,.085),(15,.61),(23,1)]:
            sink.value=value;sink.keyframe_insert('value',frame=frame)
        sink.value=0.
        sheet.active_shape_key_index=0
    mod=sheet.modifiers.new('Unstarched cotton','CLOTH')
    s=mod.settings;s.quality=7;s.mass=.058
    if tucking:s.vertex_group_mass=vg.name;s.pin_stiffness=20
    s.tension_stiffness=32;s.compression_stiffness=29;s.shear_stiffness=10
    s.bending_stiffness=.024
    s.tension_damping=5;s.compression_damping=5;s.shear_damping=4;s.bending_damping=.14
    s.air_damping=.2
    if not occupied:
        s.bending_damping=.13
        s.vertex_group_mass=vg.name;s.pin_stiffness=22
        s.bending_stiffness=.008;s.air_damping=.4
    c=mod.collision_settings;c.use_collision=True;c.distance_min=.004
    c.collision_quality=4
    c.use_self_collision=True;c.self_distance_min=.008;c.self_friction=.6
    mod.point_cache.frame_start=1;mod.point_cache.frame_end=frames
    scene.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
    results=np.empty((frames,H,W,3),'f')
    for i in range(frames):
        scene.frame_set(1+i)
        sheet.evaluated_get(dg).data.vertices.foreach_get('co',results[i].ravel())
        if i%5==0 or i==frames-1:
            q=results[i]
            print(label, 'body' if occupied else 'drop',i,round(time.monotonic()-start,1),'bounds',q.min((0,1)).round(3),q.max((0,1)).round(3),'hem at floor',int((q[...,2]<.025).sum()),flush=True)
            np.save(work/(label+'_last.npy'),q)
            if abs(q).max()>3:raise ValueError('unstable')
    return results
if __name__=='__main__':
    # No character geometry in this cache, only the cloth at rest.
    seated=here/'seat.npy'
    if 'refit' in args:
        a=simulate(start_sheet(),True,80)[-1]
        a=simulate(a,True,29,tucking=True)[-1]
        np.save(work/(label+'_seated.npy'),a)
    else:
        a=np.load(seated)
        assert a.shape==(H,W,3),'run with 87 points across'
    np.save(work/(label+'_drop.npy'),simulate(a,False,44))
