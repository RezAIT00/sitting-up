"""Sizes of game/assets/rooms and which files nobody uses any more. python tools/bake/tidy.py [clean]   clean: removes unused pictures and light files older than 40 minutes (all made by web.py / post.py)"""
import json,sys,time,struct,re; from pathlib import Path
R=Path(__file__).resolve().parents[2]/'game/assets/rooms'; I=[json.loads((R/f).read_text()) for f in('index.json','index_new.json')]; use=set()
def glb(f): b=f.read_bytes(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n])
for x in I:
    for r,l in x.items():
        use.add(l['file']); use|={v for q in l.get('files',{}).values() for v in q.values()}; use|={l['probes']['file']} if 'probes' in l else set()
        if (R/l['file']).exists(): use|={'tex/'+Path(u).name for i in glb(R/l['file']).get('images',[]) if (u:=i.get('uri'))}; use|={'tex/'+m for m in re.findall(r'[0-9a-z_]+\.(?:ktx2|jpg|png)',json.dumps(glb(R/l['file']).get('materials',[])))}
F=[f for f in R.rglob('*') if f.is_file()]; name=lambda f: f.relative_to(R).as_posix(); dead=[f for f in F if name(f) not in use and f.suffix in('.ktx2','.jpg','.png','.bch','.bin','.glb') and time.time()-f.stat().st_mtime>2400]
mb=lambda L: round(sum(f.stat().st_size for f in L)/1e6,1); live=[f for f in F if name(f) in {n for n in use}]
print('all',len(F),mb(F),'MB | used',len(live),mb(live),'MB | not used and older than 40 min',len(dead),mb(dead),'MB'); print('missing',sorted(u for u in use if not (R/u).exists())[:8])
for e in('.glb','.ktx2','.jpg','.png','.bch','.bin'): L=[f for f in live if f.suffix==e]; print(f'  {e:6}{len(L):5}{mb(L):8} MB  biggest {max((f.stat().st_size for f in L),default=0)/1e6:.1f}')
print('kinds of dead files',{e:sum(f.suffix==e for f in dead) for e in {f.suffix for f in dead}},[name(f) for f in dead if f.parent==R][:12])
if 'clean' in sys.argv: [f.unlink() for f in dead]; print('removed',len(dead))
