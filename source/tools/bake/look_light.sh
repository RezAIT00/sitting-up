#!/bin/bash
# look_light.sh <outdir> "<mix json>" room [room..]: quick Cycles pictures of the light design (one short GPU turn per room), then PNG with the photo curve
cd /d/demos/sitting-up; O=$1; MIX=$2; shift 2; PY=tools/bake/venv/Scripts/python.exe; mkdir -p $O
for r in "$@"; do W=blender/light/work/$r
 $PY - "$r" "$MIX" <<'P'
import json,sys
r,m=sys.argv[1],json.loads(sys.argv[2]); v=json.load(open('blender/light/views.json'))[r]
for x in v: x.update(layers=m.get(r,m.get('*')),w=960,h=600,spp=160,redo=True)
json.dump(v,open(f'blender/light/work/{r}/views.json','w'))
P
 bash tools/bake/turn.sh $W/truth.log $W/bake.blend --python tools/bake/truth.py -- $r $W/views.json $O GPU 60 || echo "FAILED $r"
done
