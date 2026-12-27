"""A large queue can outlast one look.mjs call. Resume the same ids, preserving completed frames."""
import json,re,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1];work=root/'review'/'DOWN'/'work'
def capture(name,resume=False):
    batch=here/(name+'.json')
    wanted={Path(q['out']).name for q in json.loads(batch.read_text(encoding='utf-8-sig'))}
    work.mkdir(parents=True,exist_ok=True)
    log=work/(name+'.camera.log');result=work/(name+'.result.json')
    done={};args=['--as','DOWN','--batch',str(batch.relative_to(root))]
    if resume:
        ids=[]
        if result.is_file():
            s=result.read_text(encoding='utf-8-sig')
            m=re.search(r'(?m)^\[\s*\{',s)
            if m:
                for a in json.loads(s[m.start():]):
                    done[Path(a['out']).name]=a
        for f in (root/'tools/look/asked').glob('*.json'):
            try:q=json.loads(f.read_text(encoding='utf-8-sig'))
            except (ValueError,OSError):continue
            if q.get('who')=='DOWN' and Path(q['out']).name in wanted:ids.append(q['id'])
        assert ids or done,'could not find the requested batch'
        if not ids:return
        args=['--resume',','.join(ids)]
    while True:
        with log.open('ab') as err:
            p=subprocess.run(['node','tools/look.mjs',*args,'--json'],cwd=root,stdout=subprocess.PIPE,stderr=err)
        raw=p.stdout.decode('utf-8-sig')
        m=re.search(r'(?m)^\[\s*\{',raw)
        if m:
            for x in json.loads(raw[m.start():]):done[Path(x['out']).name]=x
        result.write_text(json.dumps(list(done.values()),indent=1),encoding='utf8')
        print(name,len(done),'of',len(wanted),'finished',flush=True)
        if p.returncode!=4:break
        ids=re.search(r'--resume ([0-9,-]+)',raw)
        if not ids:raise ValueError(raw[:400])
        args=['--resume',ids.group(1)]
    subprocess.run([sys.executable,'-I',str(here/'report.py'),name],check=True,cwd=root)
    if p.returncode or wanted-done.keys() or any(not x['ok'] for x in done.values()):raise RuntimeError(log.name)
if __name__=='__main__':capture(sys.argv[1],'--resume' in sys.argv)

