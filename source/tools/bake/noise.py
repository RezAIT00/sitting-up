"""noise.py <room> [...] : risk of clouds, straight from the raw bakes, before any picture is made.
For every layer: share of the lit surface whose noise per point is over 1x and over 2x its own local light (the filter turns that into clouds). Good rooms: under 10 % over 1x."""
import sys,numpy as np; from pathlib import Path; from scipy import ndimage as ndi
W=Path(__file__).resolve().parents[2]/'blender/light/work'; L=np.array([.2126,.7152,.0722],'f4')
def ld(B,n):
    f=B/(n+'.npy')
    if f.exists(): return np.load(f).astype('f4')
    t=[B/f'{n}_t{k}.npy' for k in range(4)]
    if not all(x.exists() for x in t): return None
    t=[np.load(x).astype('f4') for x in t]; return np.concatenate([np.concatenate(t[:2],1),np.concatenate(t[2:],1)],0)
for r in sys.argv[1:]:
    B=W/r/'b_final'; bf=ld(B,'_bf'); ok=(bf[...,3]>.5)&(bf[...,0]<.3); S=ok.shape[0]
    for f in sorted({x.stem.split('_t')[0] for x in B.glob('*.npy') if x.stem.split('_t')[0].endswith(('_i','_0'))}):
        a=ld(B,f)
        if a is None: continue
        k=S//a.shape[0]; o=ok[:S//k*k:k,:S//k*k:k]&(a[...,3]>.5); y=np.where(o,np.nan_to_num(a[...,:3]@L,posinf=0),0); w=o.astype('f4'); s=ld(B,f[:-2]+'_s') if f.endswith('_i') else None
        G=lambda z: ndi.uniform_filter(z,9); n=np.maximum(G(w),1e-3); m=G(y)/n; sd=np.sqrt(np.maximum(G(y*y)/n-m*m,0)); add=0
        if s is not None: z=s.shape[0]; q=np.where(ok[::S//z,::S//z],np.nan_to_num(s[...,:3]@L),0); c=z//a.shape[0]; add=q.reshape(z//c,c,z//c,c).mean((1,3))
        lit=o&(n>.5)&(m>.01*m[o].mean()); t=(sd/np.maximum(m+add,1e-12))[lit]; print(f'{r:9} {f:16} over 1x: {100*(t>1).mean():4.0f} %   over 2x: {100*(t>2).mean():4.0f} %   middle {np.median(t):.2f}   {"CLOUDS LIKELY" if (t>1).mean()>.25 else ""}',flush=True)
