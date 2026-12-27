"""hit.py "<at>" "<to>" fov W H  x,y [x,y ...] [rooms=landing,hall] [try]   what does this pixel show?  Rays against the models (work/<room>/raw.glb), 5x5 per pixel: object, material, place, normal, baked light of all layers ('try' = of the version that waits for a look, zt_)"""
import sys,json,struct,numpy as np; from pathlib import Path; from unblt import read
R=Path(__file__).resolve().parents[2]; at,to=[np.array([float(v) for v in q.split(',')]) for q in sys.argv[1:3]]; fov,W,H=map(float,sys.argv[3:6]); px=[tuple(map(float,a.split(','))) for a in sys.argv[6:] if '=' not in a and a!='try']; rooms=next((a[6:].split(',') for a in sys.argv if a.startswith('rooms=')),['landing'])
d=to-at; d/=np.linalg.norm(d); r=np.cross(d,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,d); f=H/2/np.tan(np.radians(fov)/2)
C={5121:'u1',5123:'u2',5125:'u4',5126:'f4'}; T={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}; PRE='zt_' if 'try' in sys.argv else ''; TR=[];UV=[];WHO=[];VN=[]
for ro in rooms:
    b=(R/'blender/light/work'/ro/'raw.glb').read_bytes(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); D=b[28+n:]
    def acc(i): a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; k=T[a['type']]; return np.frombuffer(D,C[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    for nd in J['nodes']:
        if 'mesh' not in nd or nd['name'].startswith('co_'): continue
        t=np.array(nd.get('translation',[0,0,0])); q=nd.get('rotation'); s=np.array(nd.get('scale',[1,1,1]))
        for p in J['meshes'][nd['mesh']]['primitives']:
            P=acc(p['attributes']['POSITION'])*s
            if q: x,y,z,w=q; M=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); P=P@M.T
            P=P+t; I=acc(p['indices']).reshape(-1,3).astype(int); P=np.stack([P[:,0],-P[:,2],P[:,1]],1); TR.append(P[I]); a=p['attributes']; UV.append(acc(a['TEXCOORD_1'])[I] if 'TEXCOORD_1' in a else np.zeros((len(I),3,2))); n_=acc(a['NORMAL'])[I].astype('f4'); VN.append(np.stack([n_[...,0],-n_[...,2],n_[...,1]],-1)); WHO+= [(ro,nd['name'],J['materials'][p['material']]['name'] if 'material' in p else '-')]*len(I)
TR=np.concatenate(TR); UV=np.concatenate(UV); VN=np.concatenate(VN); e1,e2=TR[:,1]-TR[:,0],TR[:,2]-TR[:,0]; G=np.cross(e1,e2); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-12); LM={}
def light(ro,uv):
    o=[]
    for x in sorted((R/'game/assets/rooms').glob(f'{PRE}{ro}_*.bch')):
        k=x.stem[len(PRE+ro)+1:]
        if k.endswith('_dir'): continue
        if x not in LM:
            if x.open('rb').read(4)!=b'BLT1': continue          # an older file
            LM[x]=read(str(x))@np.array([.2126,.7152,.0722],'f4')
        a=LM[x]; S=a.shape[0]; o.append(f"{k} {a[min(int(uv[1]*S),S-1),min(int(uv[0]*S),S-1)]:.4f}")
    return ' '.join(o)
for X,Y in px:
    seen={}
    for sx in range(5):
        for sy in range(5):
            v=d*f+r*(X+(sx+.5)/5-W/2)+u*(H/2-Y-(sy+.5)/5); v/=np.linalg.norm(v); h=np.cross(v,e2); a=np.einsum('ij,ij->i',e1,h); ia=np.where(abs(a)>1e-14,1/np.where(a==0,1,a),0); s=at-TR[:,0]; U=ia*np.einsum('ij,ij->i',s,h); q=np.cross(s,e1); V=ia*(q@v); t=ia*np.einsum('ij,ij->i',e2,q); g=(U>=0)&(V>=0)&(U+V<=1)&(t>1e-4)&(ia!=0); t=np.where(g,t,np.inf); i=int(np.argmin(t))
            if np.isfinite(t[i]): seen.setdefault(i,[0,at+v*t[i],UV[i][0]*(1-U[i]-V[i])+UV[i][1]*U[i]+UV[i][2]*V[i],float(-G[i]@v)]); seen[i][0]+=1
    print(f'pixel {X:.0f},{Y:.0f}')
    for i,(c,p,uv,fr) in sorted(seen.items(),key=lambda z:-z[1][0])[:5]: print(f'   {c:2}/25 {WHO[i]} at {p.round(3)} normal {G[i].round(2)} shading {VN[i].mean(0).round(2)} {"FRONT" if fr>0 else "BACK SIDE"} | {light(WHO[i][0],uv)}')
