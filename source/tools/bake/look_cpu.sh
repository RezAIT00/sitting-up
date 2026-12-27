#!/bin/bash
# look_cpu.sh <outdir> <preset|'{"layer":x,..}'> room[:view,view] ...   small Cycles pictures on the CPU (through the gate). presets: lamps (all that burns at night), night, dawn, sun
cd /d/demos/sitting-up; O=$1; S=$2; shift 2; PY=tools/bake/venv/Scripts/python.exe; mkdir -p $O
for q in "$@"; do r=${q%%:*}; vv=${q#*:}; [ "$vv" = "$q" ] && vv=; W=blender/light/work/$r; X=$W/views_cpu_$(basename $O)_$$.json
 $PY - "$r" "$S" "$vv" $X <<'P'
import json,sys
r,s,vv,x=sys.argv[1:]; v=json.load(open('blender/light/views.json'))[r]; ids=[q['id'] for q in json.load(open(f'blender/light/work/{r}/tasks.json'))['tasks']]
L={'lamps':{i:1 for i in ids if i not in('arc','dawn','gold') and (not i.startswith('via_') or i in('via_stairs','via_living','via_living_tv','via_nana_candle'))},'night':{'night':1},'dawn':{'dawn':.5,'night':.3},'sun':{'dawn':1,'gold':1}}.get(s) or json.loads(s)
v=[dict(q,layers=L,w=560,h=350,spp=40,redo=True) for q in v if not vv or q['name'] in vv.split(',')]; json.dump(v,open(x,'w'))
P
 python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 $W/bake.blend --python tools/bake/truth.py -- $r $X $O CPU 170 > ${X%.json}.log 2>&1 && rm $X || echo "FAILED $r"; grep "^\[truth\|^Error\|Error:" ${X%.json}.log
done
