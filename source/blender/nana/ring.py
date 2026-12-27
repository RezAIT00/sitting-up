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

# Higher resolution hands for the exposed wrist and mirror portrait. Both
# poses retain the same landmarks, topology and properly fitted brass band.
from scipy.ndimage import distance_transform_edt
from PIL import Image
b=np.load(ROOT/'downloads/NANA/mhr_lod0_compact.npz')
q=b['base_shape']*.00915
Y=axis(p[55]-p[41]);Z=axis(np.cross(p[44]-p[56],Y));X=axis(np.cross(Y,Z))
R0=np.stack((X,Y,Z))
P=(p-p[41])@R0.T*1000
plane=(q-p[41])@R0.T*1000
mask=(plane[:,1]>-77)&(np.linalg.norm(plane,axis=1)<215)
ids,F=np.unique(b['faces'][mask[b['faces']].all(1)],return_inverse=True)
F=F.reshape(-1,3);H=plane[ids]
I=b['skin_indices'][ids];W=b['skin_weights'][ids]
def sm(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def bell(x,c,w):return np.exp(-((x-c)/w)**2)
def hang(h):
    x,y,z=h.T
    side=sm((-x-26)/22)
    curve=np.maximum(0,y-61)
    f=.0084+.0018*np.sin(x*.12)
    roll=curve*f
    # Resting fingers and slight arthritic deviation at the DIP joints.
    ty=y-curve+np.sin(roll)/f+(z+2)*np.sin(roll)*.8
    tz=(z+2)*np.cos(roll)-2+(np.cos(roll)-1)/f
    tx=x-.12*curve*sm((x+14)/46)+.6*np.sin(roll*4)
    tx+=.54*side*np.maximum(0,-x-28)
    ty+=.27*side*np.maximum(0,-x-27)
    tz+=.29*side*np.maximum(0,-z-27)
    return np.stack([tx*.91,ty,tz*.83],1)*.001
x,y,z=H.T
uv=np.c_[1340+x*2.41,375-y*2.24]
tints=np.ones((len(ids),3))
traces={
 56:[[1281,207],[1278,130],[1278,82],[1279,42]],
 52:[[1336,195],[1330,113],[1332,58],[1332,21]],
 48:[[1380,205],[1378,129],[1377,79],[1376,41]],
 44:[[1414,235],[1421,181],[1422,141],[1425,96]],
 61:[[1272,302],[1247,254],[1226,209],[1210,164]]}
for j,path in traces.items():
    base=P[j];a=axis(P[j+3]-base)
    across=axis(np.cross(a,[0,0,1]))
    d=(H-base)@a
    w=sm((d+22)/29)*sm((W*((I>=j)&(I<=j+3))).sum(1)*2.4)
    t=np.clip(np.interp(d,(P[j:j+4]-base)@a,np.arange(4)),0,3)
    u,v=[np.interp(t,np.arange(4),r) for r in np.array(path).T]
    mid=np.stack([np.interp(t,np.arange(4),r) for r in P[j:j+4].T],1)
    lateral=((H-mid)@across)
    uv+=w[:,None]*(np.c_[u+14*np.tanh(lateral/6.5),v+.32*abs(lateral)]-uv)
    tints-=w[:,None]*bell(t,1,.216)[:,None]*[.04,.107,.086]
u,v=uv.T
u[:]=np.clip(u,1204,1435)
u[:]=np.minimum(u,np.interp(v,[200,258,332,398,440],[1431,1421,1410,1407,1418]))
v[:]=np.clip(v,17,449)
raw=np.asarray(Image.open(ROOT/'blender/nana/lawn.png')).astype(float)
skin=(raw[:,:,0]>raw[:,:,2]+17)&(raw[:,:,0]>raw[:,:,1]+9)
safe=distance_transform_edt(skin)>4
near=distance_transform_edt(~safe,return_distances=False,return_indices=True)
u,v=np.rint(uv).astype(int).T
missing=~safe[v,u]
uv[missing]=near[:,v[missing],u[missing]][::-1].T
vein=bell(x,-10+.15*y+1.94*np.sin(.12*y),1.43)+bell(x,13-.13*y+2.84*np.cos(.093*y+.3),1.02)
vein*=sm((z+6)/12)*sm((75-y)/32)
tints-=vein[:,None]*[.22,.092,.031]
H[:,2]+=.59*vein
uv[:,1]=1024-uv[:,1]
with open(ROOT/'game/assets/nana/fingers.bin','wb') as stream:
    stream.write(struct.pack('<II',len(ids),F.size))
    stream.write(F.astype('<u2').tobytes())
    stream.write((uv/[1536,1024]).astype('<f4').tobytes())
    stream.write(tints.astype('<f4').tobytes())
    for coords,joints in ((bend(H@R0*.001+p[41]),bend(p[48:50])),(hang(H),hang(P[48:50]))):
        center=joints[0]*.69+joints[1]*.31
        stream.write(np.r_[center,axis(joints[1]-joints[0])].astype('<f4').tobytes())
        stream.write(coords.astype('<f4').tobytes())
        print('posed bounds',coords.min(0),coords.max(0))

