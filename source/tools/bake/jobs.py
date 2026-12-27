"""What has to be baked for a room: the one list that cyc.py (bakes it) and bake.py (counts what is left) both use."""
import os
Q={'quick':dict(spp=12,dir=8,bounces=3,tex='256'),       # on the processor, no card needed: about ten minutes per room
   'draft':dict(spp=64,dir=32,bounces=6,tex='512'),'good':dict(spp=256,dir=64,bounces=8,tex='1024'),'final':dict(spp=256,dir=128,bounces=8,tex='2048'),'test':dict(spp=48,dir=4,bounces=2,tex='256')}
ROUGH=('quick','draft')
SPLIT=('gold','arc','dawn','night')       # small hard patches of light: the sharp light itself (_s, no bounces, few samples) and what it gives to the room (_i, small picture, 16 times the samples) apart
MORE={'dawn':8,'gold':4,'night':2,'mudroom:night':8,'mudroom:via_mudroom':8,'hall:night':16,'hall:gold':8,'hall:arc':8,'kitchen:night':4,'living:lamps':4}       # final: more samples for reflected daylight, white cupboards on the window wall were cloudy at dawn with 512
def more(room,i): return MORE.get(room+':'+i,MORE.get(i,1))          # 'room:layer' goes first. python tools/bake/noise.py <room> says which layer needs it
MAIN=('lamps','candle','night','tv','furnace','fridge')            # a draft gets directions (normal maps) only for these
def setting(q,size):
    s=dict(Q[q.replace('test4','test')])
    if q=='final' and size>=4096: s['spp']=160
    s['ddiv']={'quick':4,'draft':4,'good':2,'test':4,'test4':4}.get(q) or max(2,size//1024)          # directions are soft: 1024 is enough for them
    return s
def tiles(q,size): return 4 if q=='test4' else 2 if q=='final' and size>=4096 else 1       # 4096 in 4 pieces of 2048, each a file of its own
def half(t,q,size): return 2 if t.get('weight',1)<1 or (q=='final' and size>=4096 and t['id']=='arc') else 1
def soft(q,size): return size//4 if q in('quick','test') else min(1024,size//2)
def dirs(t,q): return (4,) if q=='final' or (q=='test' and os.environ.get('SIT_RGB')) else (1,2,3) if q not in ROUGH or t['id'] in MAIN else ()
def jobs(J,q):              # (file, task, which, tile, picture size)      which: -1 probes, 0 light, 1..3 directions, 4 = all three directions in one picture, one per colour
    S=J['size']; k=tiles(q,S); d=setting(q,S)['ddiv']; L=[('_nrm',None,0,None,S),('_pos',None,0,None,S),('_bf',None,0,None,S)]
    for t in J['tasks']:
        i=t['id']; h=half(t,q,S); L.append((i+'_p',t,-1,None,0)); n=k//h if k>1 else 1             # a half size layer needs fewer pieces
        z='_s' if i in SPLIT else '_0'
        if i in SPLIT: L.append((i+'_i',t,5,None,soft(q,S)))
        L+=[(i+z+(f'_t{x}' if n>1 else ''),t,0,(n,x%n,x//n) if n>1 else None,S//h//n) for x in range(n*n)]+[(f'{i}_{x}' if x<4 else i+'_d',t,x,None,S//d) for x in dirs(t,q)]
    return L
def open_(J,q,folder): return [j for j in jobs(J,q) if not (folder/(j[0]+'.npy')).exists() and not (j[1] and (folder/(j[1]['id']+'.skip')).exists())]
