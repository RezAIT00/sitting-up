"""Filter sub-grid creases, enforce the chair clearance, and resample the cloth at 30 Hz."""
from pathlib import Path
import sys
import numpy as np
from math import *
here=Path(__file__).resolve().parent;root=here.parents[1];work=root/'review'/'DOWN'/'work'
# The wooden chair in build.py, in front of its own -83.18 degree turn.
CHAIR=[
    ((0,0,.431),(.429,.418,.049),0,.011),
    ((0,.202,.673),(.427,.056,.501),-.105,.009),
    ((0,.218,.873),(.43,.058,.101),0,.009),
    ((0,0,.206),(.382,.382,.408),0,.011)]
def reserve(x,centre,size,r,margin):
    p=x-centre
    c,s=cos(r),sin(r)
    R=np.array([[1,0,0],[0,c,-s],[0,s,c]])
    p=p@R
    d=abs(p)-np.asarray(size)*.5
    m=np.max(d,axis=-1)<margin
    inner=d[m];b=p[m]
    normal=np.eye(3)[np.argmax(inner,axis=-1)]*np.sign(b)
    step=normal*(margin-inner.max(axis=-1,keepdims=True))
    x[m]+=step@R.T
def smooth(x):
    # 5-point, boundary-preserving stencil. Skip an axis at its hem.
    y=x.copy()
    y[:,1:-1]+=.19*(x[:,:-2]+x[:,2:]-2*x[:,1:-1])
    y[:,:,1:-1]+=.19*(x[:,:,:-2]+x[:,:,2:]-2*x[:,:,1:-1])
    return y
def finish(a,n):
    # The original simulation runs on 30 Hz. Preserve acceleration and
    # use the very tail of the solve for the last few centimetres of settling.
    t=np.linspace(0,1,28)
    time=n*(t+.66*t*t*(1-t))
    v=np.minimum(time.astype(int),n-1)
    t=(time-v)[:,None,None,None]
    aa=a.copy()
    aa[1:-1]=.25*a[:-2]+.5*a[1:-1]+.25*a[2:]
    x=aa[v]*(1.-t)+aa[v+1]*t
    for i in range(3):
        x=smooth(x)
        if i>=1:
            for item in CHAIR:reserve(x,*item)
    # Let fine wrinkles show at the edges instead of slicing the hem below the lino.
    z=x[...,2]
    z[:]=.0016+.5*((z-.004)+np.sqrt((z-.004)**2+.000025))
    return x.astype('f')
def run():
    label=sys.argv[1];a=np.load(work/(label+'_drop.npy'))
    x=finish(a,min(int(sys.argv[2]),len(a)-1))
    np.save(work/(label+'F_drop.npy'),x)
    print('height profile',x[...,2].max((1,2)).round(3))
    print('lowest',x[...,2].min(),'speed peak',np.linalg.norm(np.diff(x,axis=0),axis=3).max()*30)
if __name__=='__main__':run()
