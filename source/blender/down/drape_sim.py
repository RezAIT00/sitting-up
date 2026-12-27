"""Bake two static garments on their actual chair colliders. CPU-only, no render."""
import bpy, bmesh, json, time
from pathlib import Path
from math import *
import numpy as np
here=Path(__file__).resolve().parent
def mesh(name,v,f):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f);m.update()
    ob=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(ob)
    return ob
def collider(p,d,r,bevel):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        for i in range(3):v.co[i]*=d[i]
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=4,affect='EDGES')
    bm.verts.index_update()
    o=mesh('chair',[tuple(v.co) for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    o.location=p;o.rotation_euler[0]=r
    o.modifiers.new('chair','COLLISION')
    o.collision.thickness_outer=.003;o.collision.cloth_friction=12
    o.collision.use_culling=False
def bake(kind):
    coat=kind=='coat'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.threads_mode='FIXED';scene.render.threads=4
    collider((0,0,.451 if coat else .413),(.433,.418,.081),0,.019)
    collider((0,.218,.873),(.426,.041,.093),0,.014)
    collider((0,.196,.645),(.396,.035,.411),-.091,.013)
    if coat:collider((0,.31,.48),(1.5,.05,1.17),0,.012)
    for s in [-1,1]:collider((.184*s,.203,.67),(.035,.036,.50),-.10,.015)
    nx,ny=(47,91) if coat else (44,81)
    verts=[];faces=[];weights=[]
    for j in range(ny):
        # 14 mm quads through the shoulder turn and both hanging tails
        t=(j-(54 if coat else 45))*.014
        for i in range(nx):
            u=i/(nx-1)
            x=(u-.5)*(.616 if coat else .562)+(.014 if coat else -.043)
            t1=t+.026*x
            a=max(-pi*.5,min(pi*.5,t1/.046))
            hang=max(0,abs(t1)-.046*pi*.5)
            folds=.009*sin(28*x+.9*cos(t*7))+.004*cos(57*x-2*t)+.002*sin(84*x+9*t)
            y=.218+.046*sin(a);z=.888+.046*cos(a)
            if t1<0:
                angle=.768+.046*cos(18*x)
                y-=hang*sin(angle);z-=hang*cos(angle)
                y+=folds*sin(a)**2;z+=.014*sin(x*18)*hang
                z+=.045*max(0,hang-.31)*2
            else:
                y+=folds*.65*sin(a)**2;z-=hang
            z+=folds*(.3+max(0,abs(x)-.14)*2)
            verts.append((x,y,z))
            hold=min(hypot(x+.146,t1+.004),hypot(x-.137,t1))
            weights.append(max(0,min(1,(.041-hold)/.029)))
            if j and i:
                n=j*nx+i;faces.append((n-nx-1,n-nx,n,n-1))
    ob=mesh(kind,verts,faces)
    pins=ob.vertex_groups.new(name='rail')
    for i,w in enumerate(weights):
        if w>0:pins.add([i],w,'REPLACE')
    sim=ob.modifiers.new('Outerwear','CLOTH')
    s=sim.settings;s.quality=5;s.mass=.32 if coat else .21;s.air_damping=4.6;s.vertex_group_mass=pins.name;s.pin_stiffness=1
    s.tension_stiffness=32;s.compression_stiffness=28;s.shear_stiffness=10;s.bending_stiffness=.29 if coat else .15
    s.tension_damping=6;s.compression_damping=5;s.shear_damping=4;s.bending_damping=.5
    c=sim.collision_settings;c.use_collision=True;c.distance_min=.004;c.collision_quality=3
    c.use_self_collision=True;c.self_distance_min=.0045;c.self_friction=4
    scene.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
    out=np.empty((ny,nx,3),np.float32)
    for f in range(1,41):
        scene.frame_set(f)
        if f%10==0:
            ob.evaluated_get(dg).data.vertices.foreach_get('co',out.ravel())
            print(kind,f,out.min((0,1)),out.max((0,1)),flush=True)
    a=out.copy()
    a[1:-1,1:-1]=.52*a[1:-1,1:-1]+.12*(out[1:-1,2:]+out[1:-1,:-2]+out[2:,1:-1]+out[:-2,1:-1])
    np.save(here/(kind+'_drape.npy'),a)
for k in ['knit','coat']:bake(k)
