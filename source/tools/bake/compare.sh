#!/bin/bash
# compare.sh <room> <view name from views.json> [GPU|CPU]   Cycles references per layer for the browser test, then asks for the comparison picture
cd /d/demos/sitting-up; r=$1; v=$2; d=${3:-GPU}; X=blender/light/work/$r/cmp.json; PY=tools/bake/venv/Scripts/python.exe
$PY - $r $v $X <<'P'
import json,sys
r,v,x=sys.argv[1:]; q=dict(next(q for q in json.load(open('blender/light/views.json'))[r] if q['name']==v),w=960,h=540,spp=192); q['name']=r; json.dump([dict(q,redo=True)],open(x,'w')); json.dump({k:q[k] for k in('pos','look','fov_y')},open(f'game/assets/light/{r}.json','w'))
P
if [ $d = GPU ]; then bash tools/bake/turn.sh blender/light/work/$r/cmp.log blender/light/work/$r/bake.blend --python tools/bake/truth.py -- $r $X game/assets/light GPU 130
else sed -i 's/"w": 960, "h": 540, "spp": 192/"w": 960, "h": 540, "spp": 48/' $X; python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 blender/light/work/$r/bake.blend --python tools/bake/truth.py -- $r $X game/assets/light CPU 900 2>&1 | grep "truth\|rror"; fi
node tools/look.mjs --as LIGHT --page game/src/engine/proof.html --query "room=$r" --size 2880x3400 --out review/LIGHT/compare_$r.png --nowait
