"""CPU inspection of the packed sit-up. Reuse UP's room, camera and lighting setup."""
from pathlib import Path
import sys,runpy,os,math,struct,gzip
from mathutils import Vector
import numpy as np
import bpy
root=Path(__file__).resolve().parents[2]
os.environ.update(UP_WIDTH='912',UP_SAMPLES='5')
sys.argv=['preview','--','nana']
stage=runpy.run_path(str(root/'blender/up/look.py'))
sc=stage['sc']
buf=gzip.decompress((root/'game/assets/nana/bed.bin').read_bytes())
w,h,n,v=struct.unpack_from('<4H',buf,0)
x,y,z=np.frombuffer(buf,dtype='<i2',offset=8).reshape(n,4,h*w).sum(axis=0)[:3]/20000
geo=bpy.data.objects['rest'].data
geo.vertices.foreach_set('co',np.stack([1.37+z,2.35+x,3.57+y],-1).astype('f').ravel())
geo.update()
cam=sc.camera
cam.location=(1.79,3.85,4.24)
cam.rotation_euler=(Vector((1.41,2.35,3.946))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.angle=math.radians(76)
sc.render.resolution_y=604
sc.render.filepath=str(root/'review/nana/sit-cpu.png')
bpy.ops.render.render(write_still=True)
