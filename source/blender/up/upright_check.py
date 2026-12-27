"""Independent contact check of moving arm against the delivery cage in metres."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import sys,numpy as np
root=Path(__file__).resolve().parents[2];tmp=root/'tmp/up'
src=tmp if '--draft' in sys.argv else root/'blender/up'
d=np.load(root/'tmp/nana/standing.npz')
v=np.load(src/'standing_reach.npy')
h,w=v.shape[1:3]
faces=[(j*w+i,(j+1)*w+i,(j+1)*w+(i+1)%w,j*w+(i+1)%w) for j in range(h-1) for i in range(w)]
def stooped(q):
    x,y,z=q.T
    stoop=np.clip((y-.783)/.73,0,1)
    stoop=stoop*stoop*(3-2*stoop)
    def G(v,c,s):return np.exp(-((v-c)/s)**2)
    return np.stack((x-.017*stoop+.014*G(y,.82,.203), y-.093*x*G(y,1.29,.216)-.007*stoop, z+.040*stoop+.023*x*G(y,.762,.238)),-1)
def fit(q,p,skin=False):
    # Push along the true outside normal of the closest patch. Where the
    # grazing angle changes quickly this avoids the collapse of projection
    # along +Z. Spread each contact over the adjacent yarns.
    q=q.copy()
    for iteration in range(7):
        tree=BVHTree.FromPolygons(q.reshape(-1,3).tolist(),faces)
        shift=np.zeros_like(q);depth=np.zeros((h,w))
        for pt in p:
            close,n,idx,dist=tree.find_nearest(pt)
            signed=-dist if np.dot(np.asarray(close)-pt,n)>0 else dist
            if signed<-.0042:continue
            row,col=divmod(idx,w)
            if skin and signed>.021:continue
            d=min(.006,signed+.0051) if skin else signed+.0051
            for r in [row,row+1]:
                for c in [col,(col+1)%w]:
                    if depth[r,c]<d:
                        depth[r,c]=d
                        shift[r,c]=np.asarray(n)*d
        if depth.max()<.0015:break
        # Let the new displacement diffuse further on the first two passes.
        for _ in range(4 if iteration<2 else 1):
            for axis in [0,1]:
                for side in [-1,1]:
                    a=np.roll(depth,side,axis)*.76
                    b=np.roll(shift,side,axis)*.76
                    pick=a>depth
                    depth[pick]=a[pick];shift[pick]=b[pick]
        for _ in range(2 if iteration<2 else 1):
            shift=.2*(shift+np.roll(shift,1,0)+np.roll(shift,-1,0)+np.roll(shift,1,1)+np.roll(shift,-1,1))
        q+=shift
    return q
if '--skin' in sys.argv:
    for typ in ['rest','walk','reach']:
        data=np.load(src/('standing_'+typ+'.npy'))
        poses=[data] if typ=='rest' else data
        for idx,cloth in enumerate(poses):
            q=stooped(d[typ] if typ=='rest' else d[typ][idx])
            mask=(q[:,1]>.614)&(q[:,1]<1.309)&(q[:,2]>.014)
            before=cloth.copy()
            if typ=='reach' and idx==0:
                cloth[:]=np.load(src/'standing_rest.npy')
                continue
            cloth[:]=fit(cloth,q[mask],True)
            move=cloth-before
            mag=np.linalg.norm(move,axis=2)
            move*=np.minimum(1,.021/np.maximum(1e-9,mag))[:,:,None]
            for _ in range(4):
                move=.2*(move+np.roll(move,1,0)+np.roll(move,-1,0)+np.roll(move,1,1)+np.roll(move,-1,1))
            cloth[:]=before+move
            change=np.linalg.norm(cloth-before,axis=-1)
            print(typ,idx,'fit mm',round(change.max()*1000,1))
        np.save(src/('standing_'+typ+'.npy'),data)
    v=np.load(src/'standing_reach.npy')
    assert np.max(abs(v[0]-np.load(src/'standing_rest.npy')))<1e-6
    wposes=np.load(src/'standing_walk.npy')
    assert np.linalg.norm(wposes-np.roll(wposes,1,axis=0),axis=3).max()<.13
worst=[]
for k,arm in enumerate(d['reach']):
    if k<2:continue
    points=stooped(arm)
    sub=points[(points[:,2]>.209)&(points[:,0]<-.01)]
    if len(sub)==0:continue
    if '--fit' in sys.argv:
        v[k]=fit(v[k],sub)
    tree=BVHTree.FromPolygons(v[k].reshape(-1,3).tolist(),faces)
    err=[]
    for p in sub:
        q,n,idx,dist=tree.find_nearest(p)
        err.append((-1 if np.dot(np.array(q)-p,n)>0 else 1)*dist)
    err=np.array(err);worst.append(err.max())
    print(k,'verts',len(sub),'outside', (err>0).sum(),'max mm',round(err.max()*1000,2),'at',sub[err.argmax()].round(3))

print('worst signed arm contact (mm)',round(1000*max(worst),3))
assert np.linalg.norm(np.diff(v,axis=0),axis=3).max()<.13
assert max(worst)<=0, 'Arm crossed the sheet'
assert np.min(v[:,:,:,1])>=.002, 'Fabric below floor'
if '--fit' in sys.argv:
    np.save(src/'standing_reach.npy',v)
