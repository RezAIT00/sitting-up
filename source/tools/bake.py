"""LIGHT's pipeline, one command per room.
  python tools/bake.py check <room>            what is wrong with blender/publish/<room>.blend (and the shell's part of it)
  python tools/bake.py in <room> [...]         put the published room into the game now, not baked
  python tools/bake.py bake <room> [quality]   prepare, bake on the card in short turns, clean, publish. quality: quick (processor only) | draft | good | final. Stops and goes on where it was
  python tools/bake.py auto                    does all of it by itself for ever: new publish -> in; then bakes in LIGHT's order (blender/light/queue.json)
  python tools/bake.py textures <room>         swap the quick textures for the compressed ones (auto does it)
  python tools/bake.py develop <room>          only the last step again (after a change in blender/light/gains.json)
  python tools/bake.py window <name>           freeze the published files now: only these copies are baked (auto takes them at the times in queue.json)
  python tools/bake.py go <room>               its builder says 'published': freeze this room now, take it off 'hold' in blender/light/queue.json, the final bake follows by itself
  python tools/bake.py live <room>             a final that was looked at goes into the game (queue.json 'look_first': true)
  python tools/bake.py ready <room>            prepare the newest publish for the final ahead of time
  python tools/bake.py status
Newest shapes that are not baked yet: open the game with ?new=1 (rooms/index_new.json).
Lane and turn length come from tools/lanes.json at every start."""
import sys, os, re, json, subprocess, time, hashlib, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BK=ROOT/'tools/bake'; sys.path.insert(0,str(BK)); import jobs as JB; PY=str(BK/'venv/Scripts/python.exe'); BL=r'D:/Blender/blender-5.2.0-windows-x64/blender.exe'; WORK=ROOT/'blender/light/work'; PUB=ROOT/'blender/publish'; ROOMS=ROOT/'game/assets/rooms'
if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8',errors='replace')
PLAN=json.loads((ROOT/'plan.json').read_text(encoding='utf-8-sig')); PLAN['rooms']['outside']={}; BIG=('nana','hall','landing','living','outside')
def size(room,q): return 4096 if q=='final' and room in BIG else 2048
def say(*a): print(time.strftime('[%H:%M:%S]'),*a,flush=True)
def lanes(): return json.loads((ROOT/'tools/lanes.json').read_text(encoding='utf-8-sig'))
def stamp(*fs):
    h=hashlib.sha1()
    for f in fs:
        f=Path(f); h.update(f.name.encode()); h.update(str((f.stat().st_mtime_ns,f.stat().st_size)).encode() if f.exists() else b'-')
    return h.hexdigest()[:12]
WIN=ROOT/'blender/light/window'; NEW=WORK/'new'; FIN=WORK/'fin'             # WIN = the frozen copies that are baked, NEW = work folder of the newest publish (shown unbaked), FIN = the newest publish made ready for the final bake
QF=ROOT/'blender/light/queue.json'
def queue(): return json.loads(QF.read_text(encoding='utf-8'))
def windir(room): p=WIN/'r'/room; return p if (p/f'{room}.blend').exists() else WIN      # a room can have its own frozen copy (go), newer than the last window
def srcs(room,win=False): p=windir(room) if win else PUB; return [p/f'{room}.blend',p/'shell.blend'] if room in PLAN['rooms'] else [ROOT/f'blender/light/test/{room}.blend']
def recipe(): return hashlib.sha1((re.search(r'VERSION=(\d+)',(BK/'prep.py').read_text(encoding='utf-8'))[0]+json.dumps(json.loads((ROOT/'blender/light/lights.json').read_text(encoding='utf-8')),sort_keys=True)).encode()).hexdigest()[:8]
def key(room,win): return stamp(*srcs(room,win))+'-'+recipe()          # what a prepared or baked room was made of
def env(**k): e=dict(os.environ); e.update({a:str(b) for a,b in k.items()}); return e
def run(cmd,logf,env=None,show=('[prep','[bake]','[post','[web','[check','[gate','[turn')):
    logf.parent.mkdir(parents=True,exist_ok=True)
    with open(logf,'w',encoding='utf-8',errors='replace') as L:
        p=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
        for l in p.stdout:
            L.write(l)
            if l.startswith(show): print('  '+l.rstrip(),flush=True)
        r=p.wait()
    if r and not logf.name.startswith('check'):
        t=Path(logf).read_text(encoding='utf-8',errors='replace').splitlines(); i=next((k for k,l in enumerate(t) if re.search(r'Traceback|^Error|Error:|FATAL',l)),max(0,len(t)-15)); print('\n'.join('  ! '+l for l in t[i:i+25])); say('FAILED',r,'full log',logf)
    return r
class lock:                  # one job per room, others wait their turn
    def __init__(s,room): s.f=WORK/room/'busy.lock'; s.f.parent.mkdir(parents=True,exist_ok=True)
    def __enter__(s):
        t=0
        while True:
            try: fd=os.open(s.f,os.O_CREAT|os.O_EXCL|os.O_WRONLY); os.write(fd,str(os.getpid()).encode()); os.close(fd); return s
            except FileExistsError:
                try: pid=int(s.f.read_text() or 0)
                except (ValueError,OSError): pid=0
                if pid and not alive(pid):
                    try: s.f.unlink()
                    except OSError: pass
                    continue
                if t%30==0: say(s.f.parent.name,'is being worked on by another run, waiting')
                t+=1; time.sleep(1)
    def __exit__(s,*a):
        try: s.f.unlink()
        except OSError: pass
def alive(pid):
    import ctypes; k=ctypes.windll.kernel32; h=k.OpenProcess(0x1000,False,pid)
    if not h: return False
    c=ctypes.c_ulong(); k.GetExitCodeProcess(h,ctypes.byref(c)); k.CloseHandle(h); return c.value==259
def locked(fn):
    def g(room,*a):
        with lock(room): return fn(room,*a)
    return g
def gate(kind,*a): return ['python',str(ROOT/'tools/gate.py'),kind,'--',BL,'-b','--factory-startup','--python-exit-code','1',*a]
def cpu(*a): return ['python',str(ROOT/'tools/gate.py'),'build','--',PY,*map(str,a)]
def exists(room,win=False): return srcs(room,win)[0].exists()
def busy(room):
    try: return alive(int((WORK/room/'busy.lock').read_text() or 0))
    except (ValueError,OSError): return False
def ready(room): f=FIN/room/'prep.stamp'; return exists(room) and f.exists() and f.read_text()==key(room,False)+f" {size(room,'final')}"
def makeready(room):         # everything of the final bake that needs no card, done ahead
    w=FIN/room; w.mkdir(parents=True,exist_ok=True); s=key(room,False)+f" {size(room,'final')}"; r=run(gate('build','--python',str(BK/'prep.py'),'--',room,str(size(room,'final')),'final'),w/'prep.log',env(SIT_WORK=FIN))
    if r==0 and s==key(room,False)+f" {size(room,'final')}": (w/'prep.stamp').write_text(s)
    return r
def fresh(w):                # new geometry, new light coordinates: old bakes are worth nothing. Same geometry: they stay
    g=(w/'geo.hash').read_text(); ly=json.loads((w/'layers.json').read_text())
    for d in ('b_quick','b_draft','b_good','b_final'):
        k=w/d/'geo.hash'; f=w/d/'layers.json'
        if (w/d).exists() and (not k.exists() or (k.read_text()!=g if f.exists() else k.read_text()[:32]!=g[:32])):
            for x in [*(w/d).glob('*.npy'),*(w/d).glob('*.skip')]: x.unlink()
        elif (w/d).exists():             # same shape: only the layers whose lights changed
            had=json.loads(f.read_text()) if f.exists() else {**ly,**({'dawn':0} if w.name in('hall','landing') else {})}      # folders from before 23:58: only this light had changed
            for i in {re.sub(r'(_[0-9pdsi](_t\d+)?)?$','',x.stem) for x in [*(w/d).glob('*.npy'),*(w/d).glob('*.skip')] if not x.stem.startswith('_')}:
                if had.get(i)!=ly.get(i):
                    for x in [*(w/d).glob(i+'_[0-9pdsi].npy'),*(w/d).glob(i+'_[0si]_t*.npy'),w/d/(i+'.skip')]: x.unlink(missing_ok=True)
                    say(w.name,d,i,'has other lights now, baked again')
        (w/d).mkdir(exist_ok=True); k.write_text(g); f.write_text(json.dumps(ly))
def prep(room,q,new=False):
    w=(NEW if new else WORK)/room; w.mkdir(parents=True,exist_ok=True); s=key(room,not new)+f' {size(room,q)}'; f=w/'prep.stamp'
    if q=='final' and not new and (FIN/room/'prep.stamp').exists() and (FIN/room/'prep.stamp').read_text()==s and (FIN/room/'bake.blend').exists():
        for x in (FIN/room).iterdir():
            if x.name!='prep.stamp': os.replace(x,w/x.name)
        fresh(w); os.replace(FIN/room/'prep.stamp',f); say(room,'was made ready ahead, starts at once'); return 0
    if f.exists() and f.read_text()==s and (new or (w/'bake.blend').exists()): return 0
    r=run(gate('build','--python',str(BK/'prep.py'),'--',room,str(size(room,q)),q),w/'prep.log',env(SIT_WORK=NEW,SIT_LIGHT=1) if new else env(SIT_PUB=windir(room)) if room in PLAN['rooms'] else None)
    if r==0:
        if not new: fresh(w)
        f.write_text(s)
    return r
def hashof(d): return (d/'geo.hash').read_text() if (d/'geo.hash').exists() else None
def state(room):             # quality of the bake that fits the prepared room, or None
    p=WORK/room/'prep.stamp'
    return next((q for q in('final','good','draft','quick') if p.exists() and (WORK/room/f'done_{q}.stamp').exists() and (WORK/room/f'done_{q}.stamp').read_text()==p.read_text()),None)
def web(room,q,*a,**k):          # room with its light into the game. Newest publish has the same shape: its fresh materials come along
    if q!='unbaked' and not k.get('SIT_TRY') and not k.pop('own',0) and state(room)!=q: say(room,'REFUSED: the prepared model is not the one its light was baked for'); return 1          # the hall, 10:58: newest model on older light, everything lit in the wrong place
    n,b=NEW/room/'in.stamp',WORK/room/'prep.stamp'; shape=hashof(NEW/room)==hashof(WORK/room); same=shape or not n.exists() or (b.exists() and b.read_text().split(' ')[0]==n.read_text())
    if shape and (NEW/room/'raw.glb').exists():
        for f in('raw.glb','spec.json'): shutil.copyfile(NEW/room/f,WORK/room/f)
    return run(cpu(BK/'web.py',room,q,*a),WORK/room/'web.log',env(SIT_SAME=int(same),**k))
def left(room,q): return len(JB.open_(json.loads((WORK/room/'tasks.json').read_text()),q,WORK/room/('b_'+q)))
def turn(room,q):
    if q=='quick': return run(gate('preview',str(WORK/room/'bake.blend'),'--python',str(BK/'cyc.py'),'--',room,q,'200','CPU'),WORK/room/'bake.log')
    l=lanes(); secs=max(50,min(l['maxTurnMinutes']*60-45, 140 if l['maxTurnMinutes']<=3 else 720)); return run(['node',str(ROOT/'tools/card.mjs'),'--name',l['bake'],'--max-minutes',str(l['maxTurnMinutes']),'--',BL,'-b','--factory-startup','--python-exit-code','1',str(WORK/room/'bake.blend'),'--python',str(BK/'cyc.py'),'--',room,q,str(secs),'GPU'],WORK/room/'bake.log')
def checked(room,*a): c=subprocess.run(['node',str(ROOT/'tools/checkrooms.mjs'),room,*a],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace'); print('  [check]',(c.stdout or c.stderr).strip()[:300],flush=True)
def finish(room,q):          # queue.json 'look_first': nothing goes live before somebody has seen a picture of it
    r=run(cpu(BK/'post.py',room,q),WORK/room/'post.log')
    if r: return r
    if q=='final' and queue().get('look_first'):
        r=web(room,q,'fast',SIT_TRY=1)
        if r==0: say(room,'READY TO LOOK: python review/LIGHT/shots.py',room,'--try, then python tools/bake.py live',room)
        return r
    r=web(room,q,'fast',own=1); checked(room); return r
def live(room):              # the baked room into the game, after a look at it
    q=state(room)
    if q!='final': say(room,'has no final bake'); return 1
    r=locked(lambda x: web(x,q,'fast'))(room); checked(room)
    if r==0:
        say(room,'final IS LIVE')
        for x in ROOMS.glob(f'zt_{room}*'): x.unlink()
    return r
def skin(room):              # new pictures, materials and texture coordinates on a baked room, without a bake: only if every point, every triangle and every light coordinate is still the same
    import numpy as np
    q=state(room); a,b=NEW/room,WORK/room
    if not q or busy(room): say(room,'has no finished bake or is being baked now'); return 1
    for f,ks in(('uv_in.npz','pt'),('uv_out.npz',('uv','cell'))):
        x,y=np.load(a/f),np.load(b/f); k=sorted(k for k in y.files if k.startswith(tuple(ks)))
        if k!=sorted(k for k in x.files if k.startswith(tuple(ks))) or any(x[i].shape!=y[i].shape or not np.allclose(x[i],y[i],atol=2e-4) for i in k): say(room,'has another shape now, it needs a bake'); return 1
    for f in('raw.glb','spec.json'): shutil.copyfile(a/f,b/f)
    r=locked(lambda x: web(x,q,'fast'))(room); checked(room,'--same',room)          # --same: compared point by point just above, so older light fits
    if r==0: say(room,'has its new materials, the baked light stays')
    return r
def go(room):                # its builder is ready: frozen copy of this room (and of everything it needs), then the bakers take it
    for _ in range(40):
        F=list(PUB.glob('*.blend'))
        if all(time.time()-f.stat().st_mtime>8 for f in F): break
        time.sleep(3)
    d=WIN/'r'/room; d.mkdir(parents=True,exist_ok=True)
    for f in F:
        t=d/(f.name+'.tmp'); shutil.copy2(f,t); os.replace(t,d/f.name)
    c=queue(); c.get('hold',{}).pop(room,None); t=QF.with_suffix('.tmp'); t.write_text(json.dumps(c,indent=1),encoding='utf-8'); os.replace(t,QF); say(room,'frozen, file of',time.strftime('%H:%M:%S',time.localtime((d/f'{room}.blend').stat().st_mtime)),'and free to bake'); return 0
def put(room):
    if room not in PLAN['rooms']: return bake(room,'good')
    with lock('new/'+room):
        w=NEW/room
        if not exists(room): say(room,'has no file in blender/publish yet'); return 1
        k=key(room,False)
        if (w/'in.stamp').exists() and (w/'in.stamp').read_text()==k: say(room,'is already in the game with this file'); return 0
        r=prep(room,'final' if window()=='final' else 'draft',new=True)
        if r: return r
        q=state(room)
        if q and hashof(w)==hashof(WORK/room) and not busy(room):
            with lock(room): r=web(room,q,'fast')
            t='is in the game, same shape, so it keeps its baked light'
        else: r=run(cpu(BK/'web.py',room,'unbaked','fast'),w/'web.log',env(SIT_WORK=NEW,SIT_NEW=1)); t='is in the game unbaked'+(': the baked older shape stays in the normal game, see the new one with ?new=1' if anybaked(room) else '')
        if r==0: (w/'in.stamp').write_text(k); say(room,t)
        return r
def anybaked(room): I=json.loads((ROOMS/'index.json').read_text()); return I.get(room,{}).get('state','unbaked')!='unbaked'
@locked
def bake(room,q='draft'):
    t0=time.time()
    if room in PLAN['rooms'] and not exists(room,True): say(room,'is not in the current bake window'); return 1
    if prep(room,q): return 1
    bad=0
    while (n:=left(room,q)):
        while json.loads((ROOT/'blender/light/queue.json').read_text()).get('pause'): time.sleep(5)
        if q=='quick' and (window()=='final' or state(room)): return 1
        say(room,q,n,'pictures to bake'); r=turn(room,q); m=left(room,q); bad=bad+1 if (r and m==n) else 0
        if bad>2: return 1
        if r in(124,125): time.sleep(20)
    r=finish(room,q)
    if r==0: (WORK/room/f'done_{q}.stamp').write_text((WORK/room/'prep.stamp').read_text()); say(room,q,'baked'+(' (waits for a look),' if q=='final' and queue().get('look_first') else ' and in the game,'),round((time.time()-t0)/60,1),'min')
    return r
def todo(d): f=d/'tex.todo'; return f.exists() and f.read_text()!='0'
def textures(room):          # good compressed textures instead of the quick ones, for the version the game shows first
    I=json.loads((ROOMS/'index.json').read_text()); r=0
    if I.get(room,{}).get('state','unbaked')!='unbaked' and todo(WORK/room) and not busy(room) and state(room)==I[room]['state'] and not list(ROOMS.glob(f'zt_{room}.json')):      # not while a new light waits for a look; only while the prepared model is the one that was baked
        with lock(room): r=web(room,I[room]['state'])
    if not r and todo(NEW/room):
        with lock('new/'+room): r=run(cpu(BK/'web.py',room,'unbaked'),NEW/room/'web.log',env(SIT_WORK=NEW,SIT_NEW=1))
    return r
def take(name):              # a new bake window: copies of everything published. Same file = same stamp, nothing is baked twice
    for _ in range(40):
        F=[f for f in PUB.glob('*.blend') if f.stem in PLAN['rooms'] or f.stem=='shell']
        if all(time.time()-f.stat().st_mtime>15 for f in F): break
        time.sleep(3)
    WIN.mkdir(parents=True,exist_ok=True)
    for f in F:
        t=WIN/(f.name+'.tmp'); m=f.stat().st_mtime_ns; shutil.copy2(f,t)
        if f.stat().st_mtime_ns!=m: shutil.copy2(f,t)
        os.replace(t,WIN/f.name)
    (WIN/'window.json').write_text(json.dumps(dict(name=name,at=time.strftime('%Y-%m-%dT%H:%M'),files={f.stem:time.strftime('%H:%M:%S',time.localtime(f.stat().st_mtime)) for f in F}),indent=1)); say('bake window',name,'taken,',len(F),'files')
def window(): f=WIN/'window.json'; return json.loads(f.read_text())['name'] if f.exists() else None
def status():
    I=json.loads((ROOMS/'index.json').read_text()) if (ROOMS/'index.json').exists() else {}
    X=json.loads((ROOMS/'index_new.json').read_text()) if (ROOMS/'index_new.json').exists() else {}; print('bake window:',window(),'| quality that fits the window copy, version in the game')
    for r in list(PLAN['rooms'])+['proof']:
        k=NEW/r/'in.stamp'; new=exists(r) and (not k.exists() or k.read_text()!=key(r,False)); l=I.get(r,{}); n=X.get(r,{})
        print(f"{r:9} {'no file' if not exists(r) else 'WAITS' if new else 'in game':8} {l.get('state','-'):8} {l.get('bytes',0)/1e6:5.1f} MB {l.get('triangles',0)//1000:4}k tris  {'newer shape waits for the next window (?new=1)' if n and n.get('file')!=l.get('file') else ''}  layers {', '.join(l.get('layers',[])) or '-'}")
if __name__=='__main__':
    a=sys.argv[1:]
    if not a: sys.exit(__doc__)
    c=a[0]
    if c=='status': status()
    elif c=='check': sys.exit(max(run(gate('build','--python',str(BK/'check.py'),'--',r),WORK/r/'check.log') for r in a[1:]))
    elif c=='in': sys.exit(max(put(r) for r in a[1:]))
    elif c=='bake': sys.exit(bake(a[1],a[2] if len(a)>2 else 'draft'))
    elif c=='develop':
        for r in a[1:]:
            q=state(r)
            if q: locked(finish)(r,q)
            else: say(r,'has no bake yet')
    elif c in('go','live','ready','skin'): sys.exit(max({'go':go,'live':live,'ready':makeready,'skin':skin}[c](r) for r in a[1:]))
    elif c=='window': take(a[1] if len(a)>1 else 'by hand')
    elif c=='textures': sys.exit(max(textures(r) for r in a[1:]))
    elif c=='auto': subprocess.call([sys.executable,str(BK/'auto.py')])
    else: sys.exit(__doc__)
