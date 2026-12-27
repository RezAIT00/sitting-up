"""Settle each winter coat around its hook. Cloth settings adapted from DOWN's drape_sim."""
import bpy,numpy as np
from pathlib import Path
from math import *
def run(q):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    nx=43;ny=54
    v=[];f=[];w=[]
    for j in range(ny):
        t=j/(ny-1)
        for i in range(nx):
            u=i/(nx-1); a=pi+.075+u*(2*pi-.15)
            shoulder=min(1,(1-t)*7)
            r=.91+.064*cos(q*4.6)+.19*(1.-t)
            pleat=.014*sin(6*a+q+t*1.9)+.011*sin(10*a+2*t+q*6)+.006*cos(13*a-2*t)
            x=-.022+(.094*r+pleat)*cos(a)
            y=(.126*r+pleat)*sin(a)
            h=[1.16,1.31,.91,1.08,.80,1.48][q]
            z=-h*(1-t)+.014*cos(5*a+q)*(1-t)+.029*sin(a+q)*(1-t)**3
            k=sin(min(pi*.5,shoulder*pi*.5))
            x=x*(.36+.64*k)-.02*sin(pi*t);y=y*(.36+.64*k)
            z-=.056*(1-shoulder)*(1-cos(a))*.5
            v.append((x,y,z));w.append(max(0,1.-(1-t)*19))
            if i and j:
                l=j*nx+i;f.append((l-nx-1,l-nx,l,l-1))
    me=bpy.data.meshes.new('coat');me.from_pydata(v,[],f);me.update()
    o=bpy.data.objects.new('coat',me);scene.collection.objects.link(o)
    pins=o.vertex_groups.new(name='loop')
    for i,p in enumerate(w):
        if p:pins.add([i],p,'REPLACE')
    sim=o.modifiers.new('Outerwear','CLOTH')
    s=sim.settings;s.quality=5;s.mass=.32;s.air_damping=4.6;s.vertex_group_mass=pins.name;s.pin_stiffness=1
    s.tension_stiffness=32;s.compression_stiffness=28;s.shear_stiffness=10;s.bending_stiffness=.29
    s.tension_damping=6;s.compression_damping=5;s.shear_damping=4;s.bending_damping=.5
    c=sim.collision_settings;c.use_collision=True;c.distance_min=.004;c.collision_quality=3
    c.use_self_collision=True;c.self_distance_min=.0045;c.self_friction=4
    scene.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
    out=np.empty((ny,nx,3),np.float32)
    for fr in range(1,41):
        scene.frame_set(fr)
        if fr%10==0:
            o.evaluated_get(dg).data.vertices.foreach_get('co',out.ravel())
            print('drape',q,fr,out.min((0,1)),out.max((0,1)),flush=True)
    a=out.copy()
    a[1:-1,1:-1]=.52*out[1:-1,1:-1]+.12*(out[1:-1,2:]+out[1:-1,:-2]+out[2:,1:-1]+out[:-2,1:-1])
    np.save(Path(__file__).parent/('hanging%d.npy'%q),a)
for q in range(6):run(q)
