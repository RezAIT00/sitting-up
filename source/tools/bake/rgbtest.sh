#!/bin/bash
# one picture with three directions against three pictures: rgbtest.sh <room>   (processor, small)
cd /d/demos/sitting-up; r=$1; T=blender/light/work/tmp/rgb; mkdir -p $T/a $T/b; export SIT_TEST=1024 SIT_SPP=64 SIT_DIR=256
for k in a b; do if [ $k = b ]; then export SIT_RGB=1; fi; SIT_OUT=D:/demos/sitting-up/$T/$k python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 blender/light/work/$r/bake.blend --python tools/bake/cyc.py -- $r test 400 CPU 2>&1 | grep -E "\[bake\]|rror|Trace"; done
tools/bake/venv/Scripts/python.exe - <<'P'
import numpy as np,json
T='D:/demos/sitting-up/blender/light/work/tmp/rgb/'; import glob,os
L=np.array([.2126,.7152,.0722]); th=np.radians(40); ph=2.0944*np.arange(3)
for f in sorted(glob.glob(T+'b/*_d.npy')):
    i=os.path.basename(f)[:-6]; s=np.load(f).astype('f8'); E=np.load(T+'a/'+i+'_0.npy').astype('f8'); k=E.shape[0]//s.shape[0]; v=(E[...,3]>.5).reshape(s.shape[0],k,s.shape[1],k).all((1,3)); e=E[...,:3].reshape(s.shape[0],k,s.shape[1],k,3).mean((1,3)); v&=(e@L>np.percentile((e@L)[v],20))
    A=[np.load(T+f'a/{i}_{d}.npy').astype('f8')[...,:3]@L for d in(1,2,3)]; B=[s[...,c]/np.maximum(e[...,c],1e-12)*(e@L) for c in range(3)]
    def W(q): return np.stack([sum(q[j]*np.cos(ph[j]) for j in range(3)),sum(q[j]*np.sin(ph[j]) for j in range(3))],-1)*2/3/np.sin(th)/np.maximum(e@L,1e-12)[...,None]
    d=np.linalg.norm(W(A)-W(B),axis=-1)[v]; n=np.linalg.norm(W(A),axis=-1)[v]; print(i,'texels',int(v.sum()),'length of direction median %.3f'%np.median(n),'difference median/95 %% %.3f %.3f'%(np.median(d),np.percentile(d,95)),'mean brightness ratio',(np.mean([b[v].mean() for b in B])/np.mean([a[v].mean() for a in A])).round(4))
P
