"""How much baked light do the surfaces of a material get?  venv python matlight.py <room> <layer> <material> [...]   (reads work/<room>/raw.glb and b_final)"""
import sys,json,struct,os,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'blender/light/work'/sys.argv[1]; B=R/'b_final'; id=sys.argv[2]; L=np.array([.2126,.7152,.0722]); C={5121:'u1',5123:'u2',5125:'u4',5126:'f4'}; T={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def ld(n):
    f=B/(n+'.npy')
    if f.exists(): return np.load(f)[...,:3].astype('f4')@L
    t=[np.load(B/f'{n}_t{k}.npy')[...,:3].astype('f4')@L for k in range(4)]; return np.block([[t[0],t[1]],[t[2],t[3]]])
b=(R/'raw.glb').read_bytes(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); D=b[28+n:]
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k=T[a['type']]; return np.frombuffer(D,C[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
E=ld(id+'_0'); S=E.shape[0]; med=np.median(E[E>0]); print(f'{sys.argv[1]} {id}: usual light {med:.6f}')
for m in J['meshes']:
    for p in m['primitives']:
        mt=J['materials'][p['material']]['name'] if 'material' in p else ''
        if not any(w in mt for w in sys.argv[3:]): continue
        uv=[k for k in('TEXCOORD_1','TEXCOORD_0') if k in p['attributes']][0]; I=acc(p['indices']).reshape(-1,3).astype(int); u=acc(p['attributes'][uv])[I]; P=acc(p['attributes']['POSITION'])[I]
        A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); c=u.mean(1); h=np.abs(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]))/2*S*S
        for name,V in (('v as is',c[:,1]),('v flipped',1-c[:,1])):
            e=E[np.clip((V*S).astype(int),0,S-1),np.clip((c[:,0]*S).astype(int),0,S-1)]; o=np.argsort(e); w=np.cumsum(A[o]); q=lambda f: e[o][np.searchsorted(w,f*w[-1])]
            print(f"  {m['name'][:26]:26} {mt[:22]:22} {name:9} tris {len(I):6} texels/tri {np.median(h):6.2f}  light 10/50/90 %: {q(.1):.6f} {q(.5):.6f} {q(.9):.6f}  exactly zero {A[e==0].sum()/A.sum():.0%}")
