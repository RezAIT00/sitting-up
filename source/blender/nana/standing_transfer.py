"""Combine UP's new standing linen with the stair, seated and reach takes.
The covered forearms and legs remain animated even on backlit surfaces.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

root=Path(__file__).resolve().parents[2]
tmp=root/'tmp/nana'
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def blur(v,s):
    axes=(s,s)+(0,)*(v.ndim-2)
    return gaussian_filter(v,axes,mode=('nearest','wrap')+('nearest',)*(v.ndim-2))
def read(folder,key,shape):
    path=folder/('standing_'+key+'.npy')
    if not path.is_file():return None
    q=np.load(path)
    assert q.shape==shape and np.isfinite(q).all(),(path,q.shape)
    return q.astype('f')
def grid_change(base,new):
    # Pick the corresponding material rows by height at rest. The new
    # simulation reserves twice as many rows for facial detail.
    h=len(base)
    height=base[:,:,1].mean(1)
    src=np.maximum.accumulate(-height)
    y=np.interp(-new[:,:,1].mean(1),src,np.arange(h))
    y[0]=0;y[-1]=h-1
    j=np.minimum(y.astype(int),h-2)
    k=(y-j)[:,None,None]
    def sample(a):
        return ((1-k)*a[j]+k*a[j+1]).astype('f')
    return sample

def transfer(out,draft=False):
    folder=root/('tmp/up' if draft else 'blender/up')
    count,h,w,_=out.shape
    rest=read(folder,'rest',(h,w,3))
    if rest is None:return 1
    walk=read(folder,'walk',(16,h,w,3))
    reach=read(folder,'reach',(12,h,w,3))
    if not (tmp/'standing.npz').exists():
        from standing import sample
        sample()
    data=np.load(tmp/'standing.npz')
    rest_body=data['rest']
    walks=data['walk'];reaches=data['reach']
    stair_body=np.load(tmp/'stairs_collision.npz')['v'][4:20]
    chair_body=np.load(tmp/'chair_collision.npz')['v']
    phase=np.linspace(0,1,h,dtype='f')[:,None,None]
    legacy=out[:,:,:,:3].astype('f')/20000
    sample=grid_change(legacy[0],rest)
    base=sample(legacy[0])
    for i,part in enumerate(out):
        posed=rest_body
        if 1<=i<=16:posed=walks[i-1]
        if 17<=i<=32:posed=stair_body[i-17]
        if 33<=i<=44:posed=chair_body[min(len(chair_body)-1,1+round(19*(i-32)/12))]
        if 45<=i<=56:posed=reaches[i-45]
        if i==0:v=rest.copy()
        elif 1<=i<=16 and walk is not None:v=walk[i-1].copy()
        elif 45<=i<=56 and reach is not None:v=reach[i-45].copy()
        else:
            old=sample(legacy[i])
            diff=old-base
            crown=np.mean(diff[:3],axis=(0,1),keepdims=True)
            v=rest+crown+(diff-crown)*smooth((phase-.256)/.252)
            # The lap or a high stair can carry most of the lower skirt.
            # Retain their simulated contact with the surface below.
            wgt=smooth((phase-.417)/.49)
            if 33<=i<=44:wgt*=smooth((i-32)/6)
            elif 17<=i<=32:wgt*=.92
            else:wgt*=.45
            v+=wgt*(old-v)
        if not 17<=i<=32:v[:,:,1]=np.maximum(v[:,:,1],.002)
        # Nearest-surface distance gives a soft silhouette. Preserve broad
        # contact around the forehead and narrow contact at each finger.
        dist=cKDTree(posed).query(v,k=1,distance_upper_bound=.196,workers=1)[0]
        shadow=1-smooth((np.minimum(dist,.195)-.013)/.152)
        face=smooth((v[:,:,1]-1.28)/.115)*smooth((.108-abs(v[:,:,0]+.017))/.063)
        shadow=blur(np.maximum(shadow,face),1.08)
        du=np.roll(v,-1,1)-np.roll(v,1,1)
        n=np.cross(np.gradient(v,axis=0),du)
        n/=np.maximum(1.e-9,np.linalg.norm(n,axis=2,keepdims=True))
        broad=np.sum((blur(v,2.9)-v)*n,axis=2)
        fine=np.sum((blur(v,1.32)-v)*n,axis=2)
        ao=np.clip(1-21*broad-33*fine,.575,1)*(.764+.236*smooth(v[:,:,1]/.118))
        ao=.47*ao+.53*blur(ao,.872)
        ao[:4]=1
        assert np.isfinite(v).all() and np.max(np.abs(v))<1.638
        part[:,:,:3]=np.rint(v*20000)
        # Two independent scalars in the former low-byte-only dye channel.
        part[:,:,3]=np.rint(ao*255)+256*np.rint((1-shadow)*63)
    print('New standing rest, walk',walk is not None,'reach',reach is not None,flush=True)
    return 2
