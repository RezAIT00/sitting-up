"""Runs by itself: python tools/bake.py auto     (three helpers: one for new files and textures, two bakers, so the card always has the next job ready)
1. somebody published a new file -> into the game about a minute later (a room that is already baked keeps its baked shape in the normal game, the new shape is under ?new=1)
2. at the times in blender/light/queue.json the published files are copied: a BAKE WINDOW. Only these copies are baked, a newer publish never restarts a bake
3. rooms under 'quick' get a rough bake on the processor (helper 'cpu', one place of the gate, no card)
4. order from queue.json. Until the card is ours only the rooms under 'draft' are baked, as drafts
5. meanwhile everything of the final bake that needs no card is done ahead (work/fin)
7. queue.json 'hold': these rooms wait for 'python tools/bake.py go <room>', or for the time that stands there
6. MANAGER raises maxTurnMinutes over 5 in tools/lanes.json -> last window 'final' and 'final' quality for all rooms, by itself"""
import sys, time, json, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1])); import bake as B
Q=B.ROOT/'blender/light/queue.json'; FAIL={}; RANK={'quick':.5,'draft':1,'good':2,'final':3}
def long_(): return B.lanes()['maxTurnMinutes']>5
def quiet(room): return all(time.time()-f.stat().st_mtime>15 for f in B.srcs(room) if f.exists())
def have(room):              # best quality that belongs to the window copy
    k=B.key(room,True); return max([RANK[q] for q in RANK for f in [B.WORK/room/f'done_{q}.stamp'] if f.exists() and f.read_text().split(' ')[0]==k],default=0)
def wanted(c,rooms): f=B.window()=='final'; return [(r,'final') for r in rooms if have(r)<3 and r not in c.get('hold',{})] if f else [(r,'draft') for r in rooms if r in c['draft'] and have(r)<1]
def slow(c,rooms): return [(r,'quick') for r in rooms if r in c.get('quick',[]) and have(r)<.5] if B.window()!='final' else []
def due(c):                  # the next window whose time has come and that was not taken yet
    t=B.WIN/'taken.json'; had=json.loads(t.read_text()) if t.exists() else []; now=time.strftime('%Y-%m-%dT%H:%M'); n=[w['name'] for w in c['windows'] if w['at']<=now and w['name'] not in had]
    if long_() and 'final' not in had: n.append('final')
    if n and 'final' not in had: B.take(n[-1]); t.write_text(json.dumps(had+n)); return True
MODE=sys.argv[1] if len(sys.argv)>1 else 'all'
END=time.time()+float(sys.argv[2])*60 if len(sys.argv)>2 else 1e18
if MODE=='all':
    ps=[]
    for m in('in','bake1','bake2','cpu'): ps.append(subprocess.Popen([sys.executable,'-u',__file__,m,*sys.argv[2:3]],stdout=open(B.WORK/f'auto_{m}.log','a',encoding='utf-8'),stderr=subprocess.STDOUT)); time.sleep(6)
    for q in ps: q.wait()
    sys.exit()
while time.time()<END:
    (B.WORK/f'auto_{MODE}.alive').write_text(time.strftime('%H:%M:%S')); c=json.loads(Q.read_text()); did=False
    if c.get('pause'): time.sleep(10); continue
    if MODE=='in':
        due(c)
        for r,t in list(c.get('hold',{}).items()):      # its builder never said 'published': at this time it goes as it is
            if time.strftime('%H:%M')>=t: B.go(r)
        rooms=[r for r in c['order'] if B.exists(r) and quiet(r)]; job=[]
        for r in rooms:
            f=B.NEW/r/'in.stamp'
            if not f.exists() or f.read_text()!=B.key(r,False): job.append((r,'in',B.key(r,False)))
        job+=[(r,'textures',B.key(r,False)) for r in rooms if B.todo(B.NEW/r) or (B.todo(B.WORK/r) and B.anybaked(r) and B.state(r) and not B.busy(r))]
        if not job and B.window()=='final': job=[(r,'ready',B.key(r,False)) for r in rooms if r in c.get('hold',{}) and B.stamp(*B.srcs(r))!=B.stamp(*B.srcs(r,True)) and not B.ready(r) and all(time.time()-f.stat().st_mtime>c.get('ready_after_min',10)*60 for f in B.srcs(r))][:1]
        if not job and B.window()!='final': job=[(r,'ready',B.key(r,False)) for r in rooms if not B.ready(r) and all(time.time()-f.stat().st_mtime>c.get('ready_after_min',10)*60 for f in B.srcs(r))][:1]
    else: job=[(r,q,B.key(r,True)) for r,q in (slow if MODE=='cpu' else wanted)(c,[r for r in c['order'] if B.exists(r,True)]) if not B.busy(r)] if B.window() else []
    for k in job:
        if FAIL.get(k,(0,0))[0]>=2 and time.time()-FAIL[k][1]<600: continue           # twice wrong: try again in ten minutes
        r,q,_=k; B.say('auto:',r,q); t0=time.time()
        try: ok=not {'in':B.put,'textures':B.textures,'ready':B.makeready}.get(q,lambda r: B.bake(r,q))(r)
        except Exception as e: ok=False; B.say('FAILED',r,q,repr(e))
        did=True
        if not ok or time.time()-t0<1: FAIL[k]=(FAIL.get(k,(0,0))[0]+1,time.time())
        break
    if not did: time.sleep(8)
