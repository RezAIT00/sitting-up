#!/bin/bash
# final mode bakes in 16 tiles: put together they must be the same picture as one piece (small, CPU)
cd /d/demos/sitting-up; r=$1; D=D:/demos/sitting-up/blender/light/work/tmp
run(){ SIT_OUT=$D/$1 python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 blender/light/work/$r/bake.blend --python tools/bake/cyc.py -- $r $1 150 CPU > $D/$1.log 2>&1; grep "rror\|left" $D/$1.log; }
run test & run test4 & wait
tools/bake/venv/Scripts/python.exe - <<'P'
import numpy as np,glob
D='D:/demos/sitting-up/blender/light/work/tmp/'; a=np.load(glob.glob(D+'test/*_0.npy')[0]).astype('f4'); n=glob.glob(D+'test/*_0.npy')[0].replace('\\','/').split('/')[-1][:-4]
b=np.concatenate([np.concatenate([np.load(D+f'test4/{n}_t{j*4+i}.npy') for i in range(4)],1) for j in range(4)],0).astype('f4'); ca,cb=a[...,3]>.5,b[...,3]>.5; m=ca&cb; k=lambda x:x[...,:3]
ys=lambda q:(q*m[...,None])[:, :, :3].reshape(64,16,64,16,3).sum((1,3))/np.maximum(m.reshape(64,16,64,16).sum((1,3)),1)[...,None]
A,B=ys(a),ys(b); w=A.max(2)>1e-4; r=(B.sum(2)/np.maximum(A.sum(2),1e-9))[w]
print(n,a.shape,b.shape,'coverage',ca.mean().round(4),cb.mean().round(4),'differs',(ca!=cb).mean().round(5),'mean',k(a)[m].mean(),k(b)[m].mean(),'16px blocks B/A 5/50/95 %',np.percentile(r,[5,50,95]).round(3))
P
rm -rf $D/test $D/test4
