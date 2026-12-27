"""MHR right hand, posed over the nightgown, wedding band fitted on the proximal phalanx."""
from pathlib import Path
import sys, numpy as np,struct
sys.path.insert(0,str(Path(__file__).resolve().parent))
from opal_rig import p,axis,T,V,ROOT
from scipy.spatial.transform import Rotation as R
finger=axis(p[55]-p[41]);thumb=axis(p[61]-p[43])
back=axis(np.cross(finger,thumb))
rot=np.stack([finger,back,np.cross(finger,back)])
a=.70
rot=R.from_euler('y',a).as_matrix()@rot
def bend(v):
    t=(v-p[41])@rot.T
    x,y,z=t.T
    u= np.clip((x+.02)*6,0,1)
    return np.stack([x-.107,y*.75+.252-.047*(1-u)**2-.018*u*u,z-.365],-1)
v=(V-p[41])@rot.T
sub=T[((V[:,0]<-.39)&((V-p[41])@finger>-.081))[T].all(1)]
old,flat=np.unique(sub.ravel(),return_inverse=True)
palm=bend(V[old])
j=bend(p[48:50]);base=j[0]*.67+j[1]*.33
direction=axis(j[1]-j[0])
sel=palm[abs((palm-base)@direction)<.003]
width=np.linalg.norm(sel-base,axis=-1)
print('ring',base, direction,'range',np.sort(width)[:15],'palm',palm.min(0),palm.max(0))
print('fingers',bend(p[[47,51,55,59,64]]))
with open(ROOT/'game/assets/nana/hand.bin','wb') as stream:
    stream.write(struct.pack('<II',len(old),len(flat)))
    stream.write(np.concatenate([base,direction]).astype('<f4').tobytes())
    stream.write(palm.astype('<f4').tobytes()+flat.astype('<u2').tobytes())
