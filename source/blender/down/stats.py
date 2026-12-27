"""Audit the latest completed shared-camera batches saved by CHECK."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
root=here.parents[1]; review=root/'review'/'DOWN'
files=set()
for q in ['game','before']:
    for request in json.loads((here/(q+'.json')).read_text()):
        files.add(Path(request['out']).name)
archive=review/'captures.json'
results=json.loads(archive.read_text()) if archive.is_file() else {}
recent=set()
for p in sorted((root/'tools/look/done').glob('*.json'),reverse=True):
    try:r=json.loads(p.read_text(encoding='utf-8-sig'))
    except (ValueError,OSError):continue
    f=Path(r.get('out',''))
    if f.name not in files or f.parent!=review or f.name in recent:continue
    recent.add(f.name)
    info=r.get('info',{})
    results[f.name]={k:info.get(k) for k in ('room','seen','calls','triangles','textureMB','passes','gpuMs','frameMs','size','gpu')}
    results[f.name].update(ok=r.get('ok'),id=r.get('id'),warnings=r.get('warnings'),errors=r.get('console'),missing=r.get('missing'))
results={k:v for k,v in results.items() if (review/k).is_file() and k in files}
for key,m in sorted(results.items()):
    print(key,'ok' if m['ok'] else 'FAIL',m['calls'],m['triangles'],m['textureMB'],m['gpuMs'],len(m['errors'] or []))
print(len(files-results.keys()),'still pending')
(review/'captures.json').write_text(json.dumps(results,indent=2,sort_keys=True))

