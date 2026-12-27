"""BLT1: light maps packed small (about 8 times smaller than .bch). A picture code in STOPS: log2 of the light, 8x8 cosine blocks, coarser for fine detail, zlib.
The browser (blender/light/web/blt.js, in a worker) turns it into the same BC6H / BC7 blocks. write(path,img,fmt,ok) ; ok = texels that count"""
import numpy as np, struct, zlib
from scipy import ndimage as ndi
ZZ=np.array(sorted(range(64),key=lambda k:(k//8+k%8,k//8))); X=np.arange(8); C=np.array([[(np.sqrt(1/8) if u==0 else .5)*np.cos((2*x+1)*u*np.pi/16) for x in X] for u in X])
def fill(a,ok):          # smooth values where nothing lies: they cost nothing then
    L=[(a*ok[...,None],ok.astype('f4'))]
    while min(L[-1][1].shape)>8:
        v,w=L[-1]; h,k=w.shape; s=lambda q:q.reshape(h//2,2,k//2,2,-1).sum((1,3)); W=s(w[...,None])[...,0]; V=s(v)/np.maximum(W,1e-9)[...,None]*(W>0)[...,None]; L.append((V,(W>0).astype('f4')))
    f=L[-1][0]; f=np.where((L[-1][1]>0)[...,None],f,f[L[-1][1]>0].mean(0) if (L[-1][1]>0).any() else 0)
    for v,w in L[-2::-1]: u=np.repeat(np.repeat(f,2,0),2,1); u=ndi.uniform_filter(u,(3,3,1)); f=np.where((w>0)[...,None],v,u)
    return f.astype('f4')
def plane(p,q,slope):
    h,w=p.shape; b=p.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,8,8); F=np.einsum('vy,nyx,ux->nvu',C,b,C,optimize=True).reshape(-1,64)[:,ZZ]; s=q*(1+slope*(ZZ//8+ZZ%8)); v=F/s
    return np.where(np.abs(v)<.62,0,np.round(v)).astype('i4')
def pack(P):
    out=[];esc=[]
    for v in P:
        d=np.diff(v[:,0],prepend=0).astype('i2'); out+=[(d&255).astype('u1').tobytes(),((d>>8)&255).astype('u1').tobytes()]; a=v[:,1:].T; big=np.abs(a)>=127; c=np.clip(a,-127,127); out.append(c.astype('i1').tobytes()); esc.append(a[big].astype('i2'))
    return b''.join(out),np.concatenate(esc)
def write(path,img,fmt,ok=None,q=.08,slope=.15):
    h,w=img.shape[:2]; ok=np.ones((h,w),bool) if ok is None else ok
    if fmt==6:
        top=float(np.percentile(img[ok].max(1),99.5)); f=max(top*2**-13,1e-7); L=np.log2(np.maximum(img,0)+f); L=fill(L,ok); R,G,B=L[...,0],L[...,1],L[...,2]; t=(R+B)/2; Y,Co,Cg=(t+G)/2,R-B,G-t; half=lambda a:a.reshape(h//2,2,w//2,2).mean((1,3))
        P=[plane(Y,q,slope),plane(half(Co),q*1.6,slope),plane(half(Cg),q*1.6,slope)]; qs=(q,q*1.6)
    else: f=0.; L=fill(img[...,:3].astype('f4')-128,ok); P=[plane(L[...,k],q,slope) for k in range(3)]; qs=(q,q)
    b,e=pack(P); z=zlib.compress(b+e.tobytes(),9); open(path,'wb').write(struct.pack('<4sIIIffffI12x',b'BLT1',fmt,w,h,f,*qs,slope,len(e))+z); return len(z)+48
