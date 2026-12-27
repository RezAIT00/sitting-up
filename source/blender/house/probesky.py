"""Check angular wall registration and camera mapping without taking a GPU turn."""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).parent))
from cyclorama import *
from winterphoto import sc,camview,views
import numpy as np
from mathutils import Vector
eye=camview()
change=screen(sc)
base=sc.objects['panoramic foreground match']
for k in ('door','up','east','down','trail'):
    eye.location=views[k][0]
    change('night')
    check=base.data.vertices[len(base.data.vertices)//2].co
    v=check-eye.location
    q=base.location+check*base.scale.x-eye.location
    assert q.length>v.length*6.99 and (q.normalized()-v.normalized()).length<1e-6
    print(k,'depth and ray registration OK',flush=True)
me=sc.objects['panoramic foreground match'].data
p=np.zeros(3*len(me.vertices),'f')
me.vertices.foreach_get('co',p)
q=p.reshape((-1,3))-np.array(CAM)
u=np.zeros(len(me.loops)*2,'f')
me.uv_layers[0].uv.foreach_get('vector',u)
o=np.zeros(len(me.loops),'i')
me.loops.foreach_get('vertex_index',o)
d=q[o]
s=np.arctan2(d[:,0],d[:,1])/(2*math.pi)+.5
v=(np.degrees(np.arctan2(d[:,2],np.hypot(d[:,1],d[:,0])))+22.5)/67.5
du=np.abs(u[::2]-s);du=np.minimum(du,1.-du)
dv=np.abs(u[1::2]-v)
print('angular max error in pixels',du.max()*8192,dv.max()*1536,flush=True)
assert du.max()*8192<.01 and dv.max()*1536<.01
im=next(i for i in bpy.data.images if 'proof_night' in i.name)
print(im.name,im.size[:],im.colorspace_settings.name)
assert tuple(im.size)==(8192,1536)
