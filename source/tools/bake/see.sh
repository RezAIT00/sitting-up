#!/bin/bash
# The finished light of baked rooms without the card and without the queue (Blender on the processor). No reflections, no normal maps.
# see.sh <outdir> <night|dawn|'layer:x,...'> <views room[:name,name]> <room> [room...]     e.g. see.sh review/LIGHT/see night landing landing hall
# SIT_FROM=<dir>: light files from there instead of the game's own (e.g. blender/light/work/nana/out)
cd /d/demos/sitting-up; O=$1; S=$2; V=$3; shift 3; mkdir -p $O; PY=tools/bake/venv/Scripts/python.exe; T="${TAG:-${S%%:*}}"; Q=$$; J=blender/light/work/tmp/see_${T}_${V%%:*}.json
A=$($PY - "$T" "$S" "$V" "$J" "$@" <<'P'
import sys,os,json,zlib,struct,numpy as np; sys.path.insert(0,'tools/bake'); import bch,OpenEXR
tag,s,v,jf,*rooms=sys.argv[1:]; I=json.load(open('game/assets/rooms/index.json')); D=os.environ.get('SIT_FROM') or 'game/assets/rooms'; arg=[]
def small(b,tag):          # packed small: the game's own decoder makes the blocks
    import subprocess; from pathlib import Path; i=Path(f'blender/light/work/tmp/see_{tag}.blt').resolve(); i.write_bytes(b); o=i.with_suffix('.raw')
    p=subprocess.run(['node','--input-type=module','-e',f"import{{decodeBlt}} from 'file:///D:/demos/sitting-up/game/src/engine/good/blt.js';import fs from 'fs';const b=fs.readFileSync('{i.as_posix()}');const r=await decodeBlt(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));fs.writeFileSync('{o.as_posix()}',r.mips[0].data)"],capture_output=True,text=True); assert not p.returncode,p.stderr[-800:]
    d=o.read_bytes(); i.unlink(); o.unlink(); return d
OPEN=('via_stairs','via_living','via_living_tv','via_nana_candle')
for r in rooms:
    L=I[r]['layers'] if 'SIT_FROM' not in os.environ else [f[len(r)+1:-4] for f in sorted(os.listdir(D)) if f.endswith('.bch') and not f.endswith('_dir.bch') and f.startswith(r+'_')]
    w={'night':{l:1 for l in L if l not in('arc','dawn','gold') and (not l.startswith('via_') or l in OPEN)},'dawn':{'dawn':1,'gold':1}}.get(s) or {a.split(':')[0]:float(a.split(':')[1]) for a in s.split(',')}
    E=0
    for l,x in w.items():
        if l not in L: continue
        b=open(D+'/'+(I[r]['files'][l]['bch'] if 'SIT_FROM' not in os.environ else f'{r}_{l}.bch'),'rb').read(); W,H=struct.unpack('<2I',b[8:16]); assert b[:4] in(b'BCH1',b'BLT1'),b[:4]; E=E+x*np.asarray(bch.dec6(zlib.decompress(b[32:])[:W*H] if b[:4]==b'BCH1' else small(b,tag),W,H),'f4')
    with OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(E.astype(np.float16))}) as f: f.write(f'blender/light/work/tmp/see_{r}_{tag}.exr')
    arg.append(r+'='+tag)
r,_,n=v.partition(':'); json.dump([q for q in json.load(open('blender/light/views.json'))[r] if not n or q['name'] in n.split(',')],open(jf,'w')); print(' '.join(arg))
P
); python tools/gate.py preview -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python tools/bake/see.py -- D:/demos/sitting-up/$O/${T}_ $J $A 2>&1 | grep "\[see\]\|rror"
if [ -n "$EV" ]; then E=$EV; else E=auto; fi; $PY tools/bake/pic.py $O/${T}_${V%%:*}.png $E 2 $O/${T}_${V%%:*}_*.exr; for r in "$@"; do rm -f blender/light/work/tmp/see_${r}_${T}.exr; done
