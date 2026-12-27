"""Conservative swept collision check on the game's decoded mesh and all shape intervals.
Every vertex lies on the line segment between adjacent shapes. Every moving triangle is
therefore inside the convex hull of six endpoints. A separating plane proves a gap for
the whole interval. Subdivide in time for close calls. Fail closed if unresolved.
"""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
from pathlib import Path
import numpy as np
import sys
work=Path(__file__).resolve().parents[2]/'review'/'DOWN'/'work'
eps=float(sys.argv[1])*.001 if len(sys.argv)>1 else .00025
def interval(t,w,depth=0):
    # t is N moving triangles, two poses each. w is N static triangles.
    if not len(t):return 0
    if depth>=10:
        raise ValueError('Unresolved sweep, first fixed triangle is '+repr(w[0]))
    bounds=t.reshape(len(t),6,3)
    def different(axis):
        x=np.einsum('ijk,ik->ij',bounds,axis)
        y=np.einsum('ijk,ik->ij',w,axis)
        d=eps*np.sqrt(np.einsum('ij,ij->i',axis,axis))
        return (x.max(1)+d<y.min(1))|(y.max(1)+d<x.min(1))
    def edges(x):return x[:,[1,2,0]]-x
    e=edges(w)
    ok=different(np.cross(e[:,0],e[:,1]))
    for p in [0,1]:
        f=edges(t[:,p])
        ok|=different(np.cross(f[:,0],f[:,1]))
        for i in range(3):
            for j in range(3):
                if ok.all():return depth
                ok|=different(np.cross(f[:,i],e[:,j]))
    if ok.all():return depth
    w=w[~ok];t=t[~ok]
    mid=t.mean(axis=1)
    return max(interval(np.stack((t[:,k],mid),axis=1),w,depth+1) for k in (0,1))
def run():
    p=np.fromfile(work/'chair_exact.raw',dtype='<f4').reshape(28,-1,3).astype('f8')
    f=np.fromfile(work/'chair_indices.raw',dtype='<u4').reshape(-1,3)
    wood=np.fromfile(work/'chair_wood.raw',dtype='<f4').reshape(-1,3,3).astype('f8')
    assert len(wood) and len(f)==16512 and p.shape==(28,8439,3)
    assert np.isfinite(p).all() and np.isfinite(wood).all() and p[:,:,2].min()>eps
    lo=wood.min(1)-eps;hi=wood.max(1)+eps
    tests=0;level=0
    low=lo.min(0); high=hi.max(0)
    for k in range(27):
        a=p[k][f];b=p[k+1][f]
        L=np.minimum(a,b).min(1);H=np.maximum(a,b).max(1)
        candidate=np.nonzero(((L<=high)&(H>=low)).all(axis=1))[0]
        for start in range(0,len(candidate),128):
            chunk=candidate[start:start+128]
            ok=(L[chunk,0,None]<=hi[:,0]) & (H[chunk,0,None]>=lo[:,0])
            for axis in [2,1]:
                ok &= (L[chunk,axis,None]<=hi[:,axis]) & (H[chunk,axis,None]>=lo[:,axis])
            i,j=np.nonzero(ok)
            if len(i):
                tests+=len(i); i=chunk[i]
                level=max(level,interval(np.stack((a[i],b[i]),axis=1),wood[j]))
    print(len(f),'moving x',len(wood),'fixed triangles x 27 continuous intervals.')
    print(tests,'candidate pairs. Deepest subdivision',level,'. Clearance exceeds',1000*eps,'mm, floor minimum',p[:,:,2].min()*1000,'mm.')
if __name__=='__main__':run()
