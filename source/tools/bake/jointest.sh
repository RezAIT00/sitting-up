#!/bin/bash
# the same small bake with door leaves joined and apart (CPU): must agree, open doors too
cd /d/demos/sitting-up; r=$1; D=D:/demos/sitting-up/blender/light/work/tmp
run(){ SIT_TEST=512 SIT_SPP=16 SIT_JOIN=$1 SIT_OUT=$D/j$1 python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 blender/light/work/$r/bake.blend --python tools/bake/cyc.py -- $r test 170 CPU > $D/j$1.log 2>&1; grep "^\[bake\]\|rror" $D/j$1.log | sed "s/^/join=$1 /"; }
rm -rf $D/j0 $D/j1; run 0 & run 1 & wait
tools/bake/venv/Scripts/python.exe - <<'P'
import numpy as np,glob,os
D='D:/demos/sitting-up/blender/light/work/tmp/'
for f in sorted(glob.glob(D+'j0/*.npy')):
    n=os.path.basename(f)
    if not os.path.exists(D+'j1/'+n): print('MISSING',n); continue
    a,b=np.load(f).astype('f4'),np.load(D+'j1/'+n).astype('f4'); m=np.ones(a.shape[:2],bool) if a.shape[2]==3 or n[:4] in('_nrm','_pos') else (a[...,3]>.5)&(b[...,3]>.5); x,y=a[m][:,:3],b[m][:,:3]; e=np.abs(x-y).max(1)/np.maximum(np.abs(x).max(1),1e-3)
    k=16; s=a.shape[0]//k*k,a.shape[1]//k*k; ys=lambda q:(q[...,:3].sum(2)*m)[:s[0],:s[1]].reshape(s[0]//k,k,s[1]//k,k).sum((1,3)); A,B=ys(a),ys(b); w=A>A.max()*1e-3; r=B[w]/A[w]
    print(f'{n:16} {a.shape} mean {x.mean():.5f} {y.mean():.5f}  points off >10%: {(e>.1).mean():.3f}  blocks B/A 1/50/99%: {np.percentile(r,[1,50,99]).round(3) if w.any() else "-"}  cover',(a[...,-1]>.5).mean().round(4),(b[...,-1]>.5).mean().round(4))
P
