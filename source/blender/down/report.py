"""Make game counters comparable between authoring and final lighting."""
import json,sys,re
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1];out=root/'review'/'DOWN'
dest=out/'round3.json'
records=json.loads(dest.read_text()) if dest.exists() else {}
for q in sys.argv[1:]:
    file=out/'work'/(q+'.result.json')
    tmp=here/file.name
    if tmp.exists():
        file.parent.mkdir(parents=True,exist_ok=True);tmp.replace(file)
    if not file.exists():raise FileNotFoundError('No completed camera request for '+q)
    raw=file.read_text(encoding='utf-8-sig')
    mark=re.search(r'(?m)^\[\s*\{',raw)
    if not mark:
        if '--resume' in raw:
            print('Camera is still queued. Resume using capture.py',q,'--resume')
            continue
        raise ValueError('No camera records in '+file.name)
    data=json.loads(raw[mark.start():])
    for a in data:
        if not a.get('out'):
            print('missing output',a.get('error'));continue
        f=Path(a['out'])
        info=a.get('info') or {}
        row={k:info.get(k) for k in ('room','seen','calls','triangles','textureMB','passes','gpuMs','cpuMs','frameMs','size','gpu','pieces','layers')}
        row.update(ok=a.get('ok'),errors=a.get('console'),warnings=a.get('warnings'),missing=a.get('missing'),id=a.get('id'))
        records[f.name]=row
        print(f.name,'OK' if row['ok'] else 'FAILED',row['calls'],row['triangles'],'tris',row['gpuMs'],'ms',len(row.get('errors') or []),'errors',len(row.get('missing') or []),'missing')
        if not row['ok']:print(str(a.get('error'))[:750])
dest.write_text(json.dumps(records,indent=2,sort_keys=True),encoding='utf8')

