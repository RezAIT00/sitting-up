"""Modified MHR (Meta, Apache-2.0). Subject-space units are metres, +Y up and +Z forward.
Keep the same topology through the complete sequence so the collider can move continuously.
"""
import numpy as np
from scipy.spatial.transform import Rotation as R
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
tmp=ROOT/'tmp/nana'
r=np.load(ROOT/'downloads/NANA/rig.npz')
b=np.load(ROOT/'downloads/NANA/mhr_lod1_compact.npz')
V=b['base_shape']*.00915
a=r['inverse_bind_pose']
p=R.from_quat(a[:,3:7]).inv().apply(-a[:,:3])*.00915
T=b['faces']
idx=b['skin_indices'];wt=b['skin_weights']
def axis(v):
    return v/np.linalg.norm(v)
def align(a,b):
    a=axis(a);b=axis(b);v=np.cross(a,b)
    return R.from_quat([*v,1+a@b]).as_matrix()
def gait(q,stairs=0,run=False):
    # Two contacts per stride. The planted foot travels at the negative of root velocity.
    t=q%1;u=max(0,(t-.5)*2)
    stride=(.25 if stairs else .7 if run else .42)
    y=-stairs*.184*(2*t-.5)+stairs*.184*2*(u*u*(3-2*u))
    return np.array([y+(.15 if stairs else .087 if run else .056)*np.sin(np.pi*u)**2,
      (.5-2*t+2*u*u*(3-2*u))*stride])
def pose(q=0,walk=0,stairs=0,reach=0,chair=0,bed=0,sit=0,run=False,one_arm=False,drag=False):
    m=np.tile(np.eye(3),(127,1,1));d=np.zeros((127,3))
    roll=.018*walk*np.sin(2*np.pi*q)
    hip=np.array([roll,-.004-.332*chair,-.012+.025*walk*np.cos(4*np.pi*q)])
    d[:]=hip
    def link(ids,source,target,o,w):
        rot=align(p[target]-p[source],np.asarray(w)-o)
        m[ids]=rot;d[ids]=o-rot@p[source]
    for side in [1,-1]:
        j=0 if side>0 else 16
        dy,dz=walk*gait(q+(0 if side>0 else .5),stairs,run)
        if drag and not run and not stairs and side<0:
            dy*=.009/.056
        up=p[2+j]+hip
        toe=np.array([side*.074,.068+dy,-.038+dz+.38*chair])
        knee=.5*(up+toe)
        az=axis(np.cross((1,0,0),up-toe))
        knee+=az*np.sqrt(max(.0001,.384**2-.25*np.dot(up-toe,up-toe)))
        link(np.array([2,13,14,15,16,17])+j,2+j,3+j,up,knee)
        link(np.array([3,9,10,11,12])+j,3+j,4+j,knee,toe)
        yaw=R.from_euler('y',-side*.125).as_matrix()
        m[j+4:j+9]=yaw;d[j+4:j+9]=toe-yaw@p[4+j]
        j=36 if side>0 else 0
        raise_arm=0. if one_arm and side>0 else reach
        shoulder=p[39+j]+hip
        elbow=shoulder+np.array([.042*side,-.224+.145*raise_arm,.025+.2*raise_arm-side*.042*walk*np.cos(q*2*np.pi)])
        wrist=elbow+np.array([(-.033-.036*chair)*side,-.203+.224*raise_arm+.16*chair,
          .119+.132*raise_arm+.114*chair-side*.062*walk*np.cos(q*2*np.pi)])
        link(np.array([39,69,70,71,72,73])+j,39+j,40+j,shoulder,elbow)
        link(np.array([40,41,65,66,67,68])+j,40+j,41+j,elbow,wrist)
        direction=np.array([-.045*side,-.153+.19*raise_arm+.13*chair,.025+.13*raise_arm+.13*chair])
        link(slice(j+42,j+65),j+41,j+55,wrist,wrist+direction)
    v=sum(((m[i]@V[:,:,None])[:,:,0]+d[i])*w[:,None] for i,w in zip(idx.T,wt.T))
    x,y,z=v.T
    x*=np.interp(y,[0,.4,.81,.95,1.27,1.4,1.58],[1,.92,.94,.94,.94,.98,.99])
    z+=np.interp(y+chair*.332,[0,.46,.86,1.13,1.29,1.45,1.58],[0,0,0,-.006,.013,.036,.042])
    if bed:
        # Rotate around a fixed sacrum; the heels, back and pillow sink into their supports.
        oldy=y.copy();oldz=z.copy()
        d0=np.interp(oldy,[0,.07,.3,.44,.78,.98,1.26,1.41,1.58],[.08,.085,.09,.084,.121,.1,.108,.118,.118])
        zz=.824-oldy
        yy=np.maximum(.002,d0+oldz)
        u=np.clip((oldy-.735)/.18,0,1)
        ang=1.49*sit*u*u*(3-2*u)
        y[:]=.12+(yy-.12)*np.cos(ang)-zz*np.sin(ang)
        z[:]=zz*np.cos(ang)+(yy-.12)*np.sin(ang)
    return v.astype(np.float32)

def generate(name):
    timeline={1:pose()}
    if name=='walk' or name=='stairs':
        timeline[15]=pose()
        for f in range(19,104,2):
            timeline[f]=pose((f-23)/32,min(1,(f-15)/8),-1 if name=='stairs' else 0)
    if name in ('reach','chair'):
        timeline[17]=pose()
        for f in range(19,54,2):
            t=min(1,(f-17)/32);k=t*t*(3-2*t)
            timeline[f]=pose(**{name:k})
    if name=='bed':
        timeline={1:pose(bed=1),22:pose(bed=1)}
        for f in range(24,58,2):
            t=min(1,(f-22)/30)
            timeline[f]=pose(bed=1,sit=t*t*(3-2*t))
    np.savez(tmp/(name+'_collision.npz'),frame=np.array(list(timeline)),v=np.array(list(timeline.values())),f=T)
    print(name, timeline[1].min(0),timeline[1].max(0))
if __name__=='__main__':
    for name in sys.argv[1:] or ['walk','bed','chair','reach','stairs']:generate(name)
