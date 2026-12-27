"""Unpack a BLT1 light file (tools/bake/blt.py) to a float picture. For checks:  from unblt import read"""
import numpy as np, struct, zlib
from blt import ZZ, C
def read(path):
    d=open(path,'rb').read(); m,fmt,w,h,f,q0,q1,slope,ne=struct.unpack('<4sIIIffffI',d[:36]); assert m==b'BLT1'; z=zlib.decompress(d[48:]); pos=0; esc=np.frombuffer(z[len(z)-2*ne:],'<i2'); ep=0; out=[]
    dims=[(h,w,q0),(h//2,w//2,q1),(h//2,w//2,q1)] if fmt==6 else [(h,w,q0)]*3
    for H,W,q in dims:
        n=(H//8)*(W//8); lo=np.frombuffer(z,'u1',n,pos).astype('i4'); hi=np.frombuffer(z,'u1',n,pos+n).astype('i4'); pos+=2*n; dc=np.cumsum((lo|(hi<<8)).astype('u2').astype('i2').astype('i8'))
        dc=((dc+32768)%65536-32768).astype('f4'); a=np.frombuffer(z,'i1',63*n,pos).reshape(63,n).astype('i4').copy(); pos+=63*n; big=np.abs(a)>=127; k=int(big.sum()); a[big]=esc[ep:ep+k]; ep+=k
        v=np.concatenate([dc[None],a],0).T.astype('f4')*(q*(1+slope*(ZZ//8+ZZ%8))); F=np.zeros((n,64),'f4'); F[:,ZZ]=v; b=np.einsum('vy,nvu,ux->nyx',C,F.reshape(-1,8,8),C,optimize=True); out.append(b.reshape(H//8,W//8,8,8).transpose(0,2,1,3).reshape(H,W))
    if fmt!=6: return np.stack(out,2)+128
    up=lambda a: np.repeat(np.repeat(a,2,0),2,1); Y,Co,Cg=out[0],up(out[1]),up(out[2]); t=Y-Cg/2; G=Y+Cg/2; R=t+Co/2; B=t-Co/2; return np.maximum(2.**np.stack([R,G,B],2)-f,0)
