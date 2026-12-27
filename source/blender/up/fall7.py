"""The middle basement sheet, released from its pegs and colliding with itself."""
from pathlib import Path
import bpy,numpy as np,sys,time
root=Path(__file__).resolve().parents[2]
tmp=root/'tmp/up'
src=np.fromfile(tmp/'fall_source.raw',dtype='f').reshape(45,188,3)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=4
s.frame_start=1;s.frame_end=50;s.render.fps=24
h,w=57,96
v,u=np.mgrid[0:1:complex(h),0:1:complex(w)]
a=np.stack([np.interp(u[0],np.linspace(0,1,188),row[:,i]) for i in range(3) for row in src]).reshape(3,45,w)
p=np.stack([np.interp(v[:,0],np.linspace(0,1,45),col) for q in a for col in q.T]).reshape(3,w,h).transpose(2,1,0)
# The last two centimeters turn over the line. Uncurl the sharp bend
# when the clothespins come off. A little tension persists on one bias.
p[0,:,2]=p[1,:,2]+.017
p[:,:,0]+=.021*np.sin(8*v+11*u)*v-.047*v*v+.022*np.cos(14*u)*v
p[:,:,0]+=.012*np.sin(29*v+13*u)*v**2
bpy.ops.mesh.primitive_plane_add(size=9,location=(0,1.5,0))
slab=bpy.context.object;slab.modifiers.new('Concrete','COLLISION')
slab.collision.thickness_outer=.003;slab.collision.thickness_inner=.033;slab.collision.cloth_friction=6
me=bpy.data.meshes.new('Unpegged')
me.from_pydata(p.reshape(-1,3).tolist(),[],[(i,i+w,i+w+1,i+1) for i in (r*w+c for r in range(h-1) for c in range(w-1))]);me.update()
o=bpy.data.objects.new('Line two',me);s.collection.objects.link(o)
cl=o.modifiers.new('Damp cotton','CLOTH')
a=cl.settings;c=cl.collision_settings
a.quality=8;a.mass=.128;a.air_damping=.075
a.tension_stiffness=32;a.compression_stiffness=30;a.shear_stiffness=19
a.bending_stiffness=.0032;a.tension_damping=5;a.compression_damping=7;a.shear_damping=5;a.bending_damping=.095
c.use_collision=True;c.distance_min=.0015;c.collision_quality=5
c.use_self_collision=True;c.self_distance_min=.0056;c.self_friction=3
cl.point_cache.frame_start=1;cl.point_cache.frame_end=s.frame_end
out=[];then=time.monotonic()
for t in range(1,s.frame_end+1):
    s.frame_set(t)
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co=np.empty((h,w,3),dtype='f');ev.data.vertices.foreach_get('co',co.ravel())
    assert np.isfinite(co).all() and np.abs(co).max()<6
    out.append(co)
    if t%3==0:
        print('Fall',t,'sec',round(time.monotonic()-then,1),'range',np.round(co.min((0,1)),3),np.round(co.max((0,1)),3),'z quartiles',np.round(np.percentile(co[:,:,2],[10,50,90]),3),flush=True)
np.save(tmp/'fall7.npy',np.stack(out))
