"""The bed pose of the visible shins, using the actor cache's ZXY Euler order."""
import math,struct,numpy as np
from pathlib import Path
def ankles():
    footbuf=(Path(__file__).resolve().parents[2]/'game/assets/nana/feet.bin').read_bytes()
    ptr=0
    for side in [-1,1]:
        nv,ni=struct.unpack_from('<II',footbuf,ptr);ptr+=8
        pts=np.frombuffer(footbuf,dtype='<f4',count=nv*3,offset=ptr).reshape(nv,3).astype(float);ptr+=nv*12
        tri=np.frombuffer(footbuf,dtype='<u2',count=ni,offset=ptr).reshape(-1,3);ptr+=ni*2+nv*2
        t=np.clip((pts[:,1]-.136)/.085,0,1)
        pts[:,2]-=.037*t*t*(3-2*t)
        a=-math.pi/2+(.089 if side==1 else .033);b=-side*(.356 if side==1 else .465)
        ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
        x,y,z=pts.T
        yy=ca*y-sa*z
        yield np.stack((cb*x-sb*yy+side*.079,sb*x+cb*yy+.062,sa*y+ca*z+.808+(.008 if side==1 else -.022)),1),tri
