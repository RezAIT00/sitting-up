"""Stage 3 (no Blender): raw bakes -> clean lightmaps, directions, probes. python post.py <room> <quality> [exr|bch]"""
import sys, json, time, os, numpy as np
from pathlib import Path
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image
import oidn, bch, blt
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; ROOM,QUAL=sys.argv[1:3]; WORK=Path(os.environ.get('SIT_BASE') or ROOT/'blender/light/work')/ROOM; B=WORK/('b_'+QUAL); OUT=WORK/'out'; OUT.mkdir(parents=True,exist_ok=True); FMT=sys.argv[3] if len(sys.argv)>3 else 'bch'
J=json.loads((WORK/'tasks.json').read_text()); J['tasks']=[t for t in J['tasks'] if not (B/(t['id']+'.skip')).exists()]; S=J['size']; T0=time.time(); ONLY=os.environ.get('SIT_ONLY')      # test: only these layers, into work/<room>/try
if ONLY: J['tasks']=[t for t in J['tasks'] if t['id'] in ONLY.split(',')]; OUT=WORK/'try'; OUT.mkdir(exist_ok=True)
DBG=len(sys.argv)>4; log=lambda *a: print(f'[post {time.time()-T0:5.1f}s]',*a,flush=True)
TH=np.radians(40); LUM=np.array([.2126,.7152,.0722],'f4')
def ld(n):
    f=B/(n+'.npy')
    if f.exists(): return np.load(f).astype('f4')
    t=sorted(B.glob(n+'_t*.npy'),key=lambda x:int(x.stem.rsplit('_t',1)[1])); k=round(len(t)**.5); assert k and k*k==len(t),(n,len(t)); return np.concatenate([np.concatenate([np.load(t[j*k+i]) for i in range(k)],1) for j in range(k)],0).astype('f4')
def near(valid): return ndi.distance_transform_edt(~valid,return_distances=False,return_indices=True)
def shrink(a,k): return a if k==1 else a.reshape(a.shape[0]//k,k,a.shape[1]//k,k,-1).mean((1,3))
nr=ld('_nrm'); cov=ld('_bf')[...,3]>.5; bf=ld('_bf')[...,0]; N=nr[...,:3]*2-1; N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6)
bad=cov&(bf>.3); ok=cov&~bad
log(f'cover {cov.mean():.2f}, inside other things {bad.sum()/max(cov.sum(),1):.3f}')
# Every chart of the light map has a cell of its own (uvatlas.py). Texels without a sample take the nearest one of the SAME chart; a chart that got no sample at all
# (thinner than a texel, tiny) takes the light of the nearest point IN THE ROOM that looks the same way, never of its neighbour in the map.
Z=np.load(WORK/'uv_out.npz'); CELL,CEN,NOR=Z['cell'],Z['cen'],Z['nor']; ID=np.full((S,S),-1,'i4')
for c,(x,y,w,h) in enumerate(CELL): ID[y:y+h,x:x+w]=c
POS=ld('_pos')[...,:3]; pyr={}; MISS={}
DEAD=[]
def dead(k):                 # points that no lamp, no window and no reflected light reaches in ANY layer: the hidden wall behind a moulding, the floor under a cupboard. Never a model for a neighbour
    if not DEAD:
        Y=np.zeros((S,S),'f4'); fs=sorted({x for f in B.glob('*.npy') if f.name[0]!='_' and '.tmp' not in f.name for x in [f.stem.rsplit('_t',1)[0] if f.stem.rsplit('_t',1)[-1].isdigit() else f.stem] if x.endswith(('_0','_i'))})          # by name, not by file: at 4096 a layer lies in four files
        for f in fs:
            a=ld(f); y=np.nan_to_num(np.maximum(a[...,:3]@LUM,0),posinf=0); c=a[...,3]>.5; kk=S//y.shape[0]; y=np.where(c,y,0)/max(float(y[c].mean()) if c.any() else 1,1e-12); Y+=y if kk==1 else np.repeat(np.repeat(y,kk,0),kk,1)
        DEAD.append(Y<2e-3*max(len(fs),1)); log('hidden points without any light %.3f of the map'%float((DEAD[0]&ok).sum()/max(ok.sum(),1)))
        if QUAL in('quick','draft') and ROOM!='proof':      # for the final bake: whole pieces that never get light need next to no room on the map (uvatlas.py), everything seen becomes sharper
            i_=ID.ravel(); g=np.flatnonzero(ok.ravel()&(i_>=0)); n_=np.bincount(i_[g],minlength=len(CELL)); d_=np.bincount(i_[g],DEAD[0].ravel()[g],len(CELL)); h_=(n_>=48)&(d_>=n_*.998); hp=ROOT/'blender/light/hidden'; hp.mkdir(exist_ok=True)
            np.savez(hp/(ROOM+'.tmp.npz'),cen=CEN[h_],nor=NOR[h_],wh=CELL[h_,2:]/float(J['tpm']),tol=8/float(J['tpm'])); os.replace(hp/(ROOM+'.tmp.npz'),hp/(ROOM+'.npz')); log('whole pieces hidden: %d, %.3f of the map'%(h_.sum(),(CELL[h_,2]*CELL[h_,3]).sum()/S/S))
    return shrink(DEAD[0][...,None].astype('f4'),k).ravel()>.5
TP=[]
def thin():                  # long thin pieces (a moulding once around the room): where in the room do their texels lie? From the geometry itself, as they may have no sample at all. One value for a whole ring would be the light under the lamp everywhere
    if TP: return TP[0]
    zi=np.load(WORK/'uv_in.npz'); tx=[];tp=[];tc=[]
    lo,hi=np.minimum(CELL[:,2],CELL[:,3]),np.maximum(CELL[:,2],CELL[:,3]); ar=np.zeros(len(CELL))
    for i in range(int(zi['n'])):
        uv=Z[f'uv{i}'].reshape(-1,3,2)*S; m=np.clip(uv.mean(1).astype(int),0,S-1); c=np.maximum(ID[m[:,1],m[:,0]],0); d_,e_=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]; ar+=np.bincount(c,np.abs(d_[:,0]*e_[:,1]-d_[:,1]*e_[:,0])/2,len(CELL))
    want=(hi>=12)&((lo<=16)|(ar<.35*lo*hi))
    for i in range(int(zi['n'])):
        uv=Z[f'uv{i}'].reshape(-1,3,2)*S; P3=zi[f'p{i}'][zi[f't{i}']].astype('f8'); m=np.clip(uv.mean(1).astype(int),0,S-1); c=ID[m[:,1],m[:,0]]; g=np.flatnonzero((c>=0)&want[np.maximum(c,0)])
        if not len(g): continue
        uv,P3,c=uv[g],P3[g],c[g]; e=np.stack([np.linalg.norm(uv[:,(j+1)%3]-uv[:,j],axis=1) for j in range(3)],1); j=e.argmax(1); r=np.arange(len(g)); n=np.clip(np.ceil(e.max(1)*1.6).astype(int)+1,2,9000); q=np.repeat(r,n); f=((np.arange(len(q))-np.repeat(np.cumsum(n)-n,n)+.5)/n[q])[:,None]
        A_,B_,C_=j,(j+1)%3,(j+2)%3
        for w in(.06,.45):
            mix=lambda X: (1-w)*(X[r,A_][q]*(1-f)+X[r,B_][q]*f)+w*X[r,C_][q]
            u_=np.clip(mix(uv).astype(int),0,S-1); tx.append(u_); tp.append(mix(P3)); tc.append(c[q])
    TP.append((np.concatenate(tx),np.concatenate(tp),np.concatenate(tc)) if tx else None); return TP[0]
def fillmap(v,k):            # v: has a sample. Returns for every texel the index of the texel it takes its value from
    id_=ID[::k,::k]; h,w=v.shape; src=np.where(v,np.arange(h*w,dtype='i4').reshape(h,w),-1); src[id_<0]=-1; F=src.ravel(); I=id_.ravel(); todo=np.flatnonzero((F<0)&(I>=0))
    o=shrink(ok[...,None].astype('f4'),k).ravel(); rem=todo[:0]
    for it in range(8 if k==1 else 4):
        if not len(todo): break
        y,x=todo//w,todo%w; new=np.full(len(todo),-1,'i4')
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            yy,xx=np.clip(y+dy,0,h-1),np.clip(x+dx,0,w-1); q=yy*w+xx; g=(new<0)&(F[q]>=0)&(I[q]==I[todo]); new[g]=F[q[g]]
        F[todo]=new; todo=todo[new<0]
        if it==0: rem=todo[o[todo]>0]; todo=todo[o[todo]<=0]
    has=np.zeros(len(CELL),bool); has[I[(F>=0)&(I>=0)]]=True; miss=np.flatnonzero(~has); rem=rem[has[I[rem]]]      # rem: a strip around the whole room, sampled on one wall only: never the light of the other wall
    if len(miss)+len(rem):
        P=shrink(POS*ok[...,None],k).reshape(-1,3)/np.maximum(o[:,None],1e-6); n=shrink(N*ok[...,None],k).reshape(-1,3); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
        tp=thin(); pl=np.zeros((0,3)); cl=np.zeros(0,int); tl=np.zeros(0,int); nl=np.zeros(0,int); long_=np.zeros(len(CELL),bool)
        if tp is not None and len(miss):
            ti=(tp[0][:,1]//k)*w+tp[0][:,0]//k; g=np.flatnonzero(~has[tp[2]]&(I[ti]==tp[2])); uq,iv,ct=np.unique(ti[g],return_inverse=True,return_counts=True); iv=iv.ravel(); pl=np.stack([np.bincount(iv,tp[1][g,j],len(uq)) for j in range(3)],1)/np.maximum(ct,1)[:,None]; cl=I[uq]; long_[cl]=True
            tl=np.flatnonzero((F<0)&(I>=0)); tl=tl[long_[I[tl]]]; XY=lambda g_: np.stack([g_//w,g_%w,I[g_]*10000.],1); nl=cKDTree(XY(uq)).query(XY(tl),workers=4)[1] if len(uq) else nl; miss=miss[~long_[miss]]
        g=np.flatnonzero(v.ravel()&(o>0)); gl=g[~dead(k)[g]]; g=gl if len(gl)>99 else g; g=g[::max(1,len(g)//1500000)]; X=np.concatenate([CEN[miss],P[rem],pl]); NX=np.concatenate([NOR[miss],n[rem],NOR[cl]]); d,q=cKDTree(P[g]).query(X,k=min(24,len(g)),workers=4); dot=np.einsum('mkj,mj->mk',n[g[q]],NX); cand=g[q]; same=(dot>.7)&(d<.15)
        q=cand[np.arange(len(X)),np.argmin(d+np.where(dot>.7,0,np.where(dot>.2,.05,.4)),1)]; lut=np.full(len(CELL),-1,'i4'); lut[miss]=np.arange(len(miss)); t=np.flatnonzero((F<0)&(I>=0)); t=t[lut[I[t]]>=0]; at=np.concatenate([lut[I[t]],len(miss)+np.arange(len(rem)),len(miss)+len(rem)+nl]).astype(int); t=np.concatenate([t,rem,tl]); F[t]=q[at]; MISS[k]=(X,cand,same,t,at)
        log(f'level {k}: long thin pieces without a sample {int(long_.sum())}, {len(tl)} texels filled point by point')
    t=np.flatnonzero((F<0)&(I>=0)); t=t[has[I[t]]]          # half of a face without a sample, more than 8 texels from the other half: the nearest texel of the SAME piece. It once took the nearest one in the map: a dotted bright line on a door, from the wall beside the candle
    if len(t):
        c_=np.zeros(len(CELL),bool); c_[I[t]]=True; own=np.flatnonzero((src.ravel()>=0)&(I>=0)&c_[np.maximum(I,0)]); XY=lambda g_: np.stack([g_//w,g_%w,I[g_]*10000.],1); q=cKDTree(XY(own)).query(XY(t),workers=4)[1]; F[t]=F[own[q]]; log(f'level {k}: {len(t)} texels of {int(c_.sum())} pieces filled from farther inside their own piece')
    F=F.reshape(h,w); e=near(F>=0); log(f'level {k}: charts without a sample {len(miss)} of {len(CELL)}, lost pieces of others {len(rem)} texels'); return F[tuple(e)]
def level(k,cv=None):
    if k not in pyr:
        o=shrink(ok[...,None].astype('f4'),k)[...,0]; v=(o>.99) if cv is None else cv&(o>.3); v=v if v.any() else o>0; F=fillmap(v,k); ij=(F//F.shape[1],F%F.shape[1])
        n=shrink(N*ok[...,None],k); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6); pyr[k]=(o,v,ij,n[tuple(ij)])
    return pyr[k]
WIDE={'quick':40,'draft':16}.get(QUAL,10)*S/2048; SOFT,NN={'quick':(.05,60),'draft':(.035,40)}.get(QUAL,(.025,40))      # the fewer samples, the wider the surroundings that are asked
def keep(raw,den,v,k):      # the filter takes rare bright samples for mistakes and so darkens the dark parts. Where the raw bake surely had more (or less) light, it comes back, softly
    a,b=raw@LUM,den@LUM; id_=ID[::k,::k]; I=np.where(v&(id_>=0),id_,-1).ravel(); g=np.flatnonzero(I>=0); n=np.bincount(I[g],minlength=len(CELL)).astype('f8'); eps=1e-5*float(a[v].mean())+1e-12
    s1,s2=(np.bincount(I[g],q.ravel()[g],len(CELL))/np.maximum(n,1) for q in(a,b)); var=np.bincount(I[g],((a-b).ravel()[g])**2,len(CELL))/np.maximum(n,1); w=1/(1+4*var/np.maximum(n,1)/np.maximum(s1,eps)**2); f=np.where(n>=12,np.clip(1+w*((s1+eps)/(s2+eps)-1),.5,4),1); F=np.where(id_>=0,f[np.maximum(id_,0)],1).astype('f4')
    for c in np.flatnonzero((np.minimum(CELL[:,2],CELL[:,3])//k>=24)&(n>=500)):       # big pieces (walls, floors): not one factor, a soft field
        x,y,w_,h_=CELL[c]//k; t=(slice(y,y+h_),slice(x,x+w_)); V=v[t].astype('f4'); G=lambda q: ndi.gaussian_filter(q*V,WIDE/k,mode='constant',truncate=3); gv=G(np.ones_like(V))+1e-6; ga,gb=G(a[t])/gv,G(b[t])/gv; q=1/(1+4*(G((a[t]-b[t])**2)/gv)/(gv*12.566*(WIDE/k)**2)/np.maximum(ga,eps)**2); F[t]=np.clip(1+q*((ga+eps)/(gb+eps)-1),.5,4)
    if DBG: log('   given back: factor 1/5/50/95/99 %',np.percentile(F[v],[1,5,50,95,99]).round(2))
    return den*F[...,None]
NB={}
def flat(P,N,m): return np.exp(-(np.einsum('mkj,mj->mk',P[m]-P[:,None],N)/.004)**2/2)      # only what lies in the same plane: 15 mm behind a baseboard is the dark wall nobody sees
def small(raw,den,v,k):      # tiny and thin pieces (mouldings, balusters, frames: 1 to 6 texels wide) can't be filtered in the map, there is a stranger next to them. So they are filtered IN THE ROOM:
    if k not in NB:          # their samples are averaged over a few cm of surface that looks the same way, then held against other pieces around them
        id_=np.where(v,ID[::k,::k],-1).ravel(); g=np.flatnonzero(id_>=0); n=np.bincount(id_[g],minlength=len(CELL)); o=shrink(ok[...,None].astype('f4'),k); P=(shrink(POS*ok[...,None],k)/np.maximum(o,1e-6)).reshape(-1,3)[g]; Nk=level(k)[3].reshape(-1,3)[g]
        lab=id_[g]; t=np.flatnonzero((n[lab]<40)|(CELL[lab,2:].min(1)//k<=12)); q=np.arange(0,len(g),max(1,len(g)//1200000)); q_=cKDTree(P[q]).query(P[t],k=min(28,len(q)),workers=4)[1]; use=(np.einsum('mkj,mj->mk',Nk[q][q_],Nk[t])>.6)&(lab[q][q_]!=lab[t][:,None])&(np.einsum('mkj,mj->mk',P[q][q_]-P[t][:,None],Nk[t])>-.004)
        d,m=cKDTree(P[t]).query(P[t],k=min(NN,len(t)),workers=4); w=np.exp(-(d/SOFT)**2/2)*np.clip((np.einsum('mkj,mj->mk',Nk[t][m],Nk[t])-.8)*5,0,1)*flat(P[t],Nk[t],m); w[:,0]=np.maximum(w[:,0],1e-3); far=[]
        for st,r in((6,2.5),(30,6)):      # wider circles over every 6th, every 30th texel: only used where they agree with the small circle within its noise
            j=np.arange(0,len(t),st); e,mj=cKDTree(P[t][j]).query(P[t],k=min(40,len(j)),workers=4); u=np.exp(-(e/(SOFT*r))**2/2)*np.clip((np.einsum('mkj,mj->mk',Nk[t][j][mj],Nk[t])-.9)*10,0,1)*flat(P[t],Nk[t],j[mj]); far.append((j[mj],(u/np.maximum(u.sum(1,keepdims=True),1e-9)).astype('f4'),u.sum(1)>2))
        NB[k]=(g[t],g[q][q_],use,use.sum(1),m,(w/w.sum(1,keepdims=True)).astype('f4'),far)
    t,q,use,cn,m,w,far=NB[k]; can=cn>=5; c=raw.reshape(-1,3)[t]; y=(c@LUM).astype('f4'); mean=(y[m]*w).sum(1); sd=np.sqrt(np.maximum((y[m]**2*w).sum(1)-mean**2,0)*(w**2).sum(1)); c=np.stack([(c[:,i][m]*w).sum(1) for i in range(3)],1); took=[]
    for mj,u,good in far:
        c2=np.stack([(c[:,i][mj]*u).sum(1) for i in range(3)],1); off=np.abs((c2-c)@LUM)/np.maximum(sd,1e-9); x=np.where(good,np.clip(2.5-off,0,1),0).astype('f4'); c=c+(c2-c)*x[:,None]; sd=sd*(1-.6*x); took.append(float(x.mean()))
    b=den.reshape(-1,3).copy(); b[t]=c; y=(b@LUM).astype('f4')
    z=np.where(use,y[q],np.float32(np.inf)); z.sort(1); at=lambda p: np.where(can,z[np.arange(len(z)),np.clip((np.maximum(cn,1)-1)*p,0,z.shape[1]-1).round().astype(int)],0); top=2*at(.85)+at(.5); x=y[t]; f=np.where(can&(x>top)&(x-top<3*sd),top/np.maximum(x,1e-12),1).astype('f4'); b[t]=c*f[:,None]
    if DBG: log(f'   thin pieces: {len(t)} of {int(v.sum())} texels, averaged over {float((1/(w**2).sum(1)).mean()):.0f} samples, held back {(f<.99).mean():.3f}, wider circles used {took[0]:.2f} {took[1]:.2f}')
    return b.reshape(den.shape)
def spikes(a,v,k):           # one lucky sample, a hundred times brighter than everything around it in the same piece: cut to what its neighbours have
    y=np.where(v,a@LUM,0).astype('f4'); id_=np.where(v,ID[::k,::k],-1); h,w=y.shape; m1=np.zeros_like(y); m2=np.zeros_like(y); c=np.zeros((h,w),'u1')
    for dy in range(-2,3):
        for dx in range(-2,3):
            if not(dx or dy): continue
            t=(slice(max(0,-dy),h-max(0,dy)),slice(max(0,-dx),w-max(0,dx))); q=(slice(max(0,dy),h-max(0,-dy)),slice(max(0,dx),w-max(0,-dx))); g=id_[t]==id_[q]; z=np.where(g,y[q],0); a1=m1[t]; m2[t]=np.maximum(m2[t],np.minimum(a1,z)); m1[t]=np.maximum(a1,z); c[t]+=g
    top=6*m2; hit=v&(c>=3)&(y>top)&(y>1e-4*float(y.max()))
    if DBG: log(f'   lucky samples cut: {int(hit.sum())} of {int(v.sum())}')
    a=a.copy(); a[hit]*=(top[hit]/y[hit])[:,None]; return a
SE={}
def seam(a,v,k):             # one smooth surface (a sheet, a pillow, a rounded edge) lies in several pieces on the map, each cleaned alone: where they meet in the room, both sides go to the middle, fading out over a few texels
    if os.environ.get('SIT_NOSEAM'): return a
    if k not in SE:
        id_=ID[::k,::k]; I=np.where(v&(id_>=0),id_,-1); h,w=I.shape; Q=np.pad(I,1,constant_values=-2); bd=(I>=0)&((Q[:-2,1:-1]!=I)|(Q[2:,1:-1]!=I)|(Q[1:-1,:-2]!=I)|(Q[1:-1,2:]!=I)); I=I.ravel(); b=np.flatnonzero(bd)
        o=shrink(ok[...,None].astype('f4'),k).reshape(-1,1)[b]; P=shrink(POS*ok[...,None],k).reshape(-1,3)[b]/np.maximum(o,1e-6); n=level(k)[3].reshape(-1,3)[b]; r=1.7*k/J['tpm']
        d,q=cKDTree(P).query(P,k=14,distance_upper_bound=r,workers=4); far=~np.isfinite(d); q=np.where(far,0,q); use=~far&(I[b][q]!=I[b][:,None])&(np.einsum('mkj,mj->mk',n[q],n)>.8)&(np.abs(np.einsum('mkj,mj->mk',P[q]-P[:,None],n))<.4*r)
        c=np.flatnonzero(use.any(1)); u=np.where(use[c],np.exp(-(np.where(far[c],0,d[c])/(.6*r))**2),0); u=(u/u.sum(1,keepdims=True)).astype('f4'); sg=6. if k==1 else 3.
        has=np.zeros(len(CELL),bool); has[I[b[c]]]=True; t=np.flatnonzero((I>=0)&has[np.maximum(I,0)]); X=lambda g: np.stack([g//w,g%w,I[g]*1000.],1); e,m=cKDTree(X(b[c])).query(X(t),k=min(8,len(c)),distance_upper_bound=2.5*sg,workers=4) if len(c) else (np.zeros((0,1)),np.zeros((0,1),int))
        g=np.isfinite(e[:,0]); t,e,m=t[g],e[g],m[g]; z=np.where(np.isfinite(e),np.exp(-(np.where(np.isfinite(e),e,0)/2)**2),0)+1e-9*np.isfinite(e); z=z/z.sum(1,keepdims=True)*np.exp(-(e[:,:1]/sg)**2/2); SE[k]=(b[c],b[q[c]],u,t,np.where(np.isfinite(e),m,0),z.astype('f4')); log(f'level {k}: seams {len(c)} rim texels, {len(t)} touched')
    c,q,u,t,m,z=SE[k]; f=a.reshape(-1,3).copy()
    if not len(c): return a
    before=float(np.abs((((f[q]*u[...,None]).sum(1)-f[c])@LUM)).mean())
    y=(f@LUM).astype('f4'); hi=float(y.mean())*.01; rt=np.abs(np.log((y[q]+hi)/(y[c][:,None]+hi))); u=u*np.clip(2-rt/.8,0,1); ws=u.sum(1,keepdims=True); u=u/np.maximum(ws,1e-6)      # more than about three times brighter or darker is a real shadow (the wall behind a rail), not a seam
    for _ in range(3): dl=.5*np.minimum(ws*3,1)*((f[q]*u[...,None]).sum(1)-f[c]); f[t]=np.maximum(f[t]+np.stack([(dl[:,i][m]*z).sum(1) for i in range(3)],1),0)
    if DBG: log('   step at the seams %.5f -> %.5f'%(before,float(np.abs((((f[q]*u[...,None]).sum(1)-f[c])@LUM)).mean())))
    return f.reshape(a.shape)
def middle(a,k):             # charts thinner than a texel: the middle one of the points around them that look the same way, never a single one (it may be the black behind a rail, or a lucky dot)
    if k not in MISS: return a
    m,cand,same,t,at=MISS[k]; f=a.reshape(-1,3); q=same.sum(1)>=3; y=np.where(same,(f[cand]@LUM),np.inf); o=np.argsort(y,1); c=f[cand[np.arange(len(m)),o[np.arange(len(m)),np.maximum(same.sum(1)-1,0)//2]]]; g=q[at]; f[t[g]]=c[at[g]]; return f.reshape(a.shape)
PAD={}
def denoise(a,n,k):              # the noise filter sees a picture, and there unrelated pieces lie side by side: it smeared the black of hidden pieces into the rims of walls. So every larger piece is filtered with a mirrored margin of its own
    if k not in PAD:
        c=CELL//k; w=S//k; g=np.flatnonzero(np.minimum(c[:,2],c[:,3])>=12); g=g[np.argsort(-c[g,3],kind='stable')]; m=12; W2=max(2048,w//2*3); x=y=r=0; put=[]
        for q in g:
            cx,cy,cw,ch=c[q]
            if x+cw+2*m>W2: x=0; y+=r; r=0
            put.append((cx,cy,cw,ch,x,y)); x+=cw+2*m; r=max(r,ch+2*m)
        H2=(y+r+15)//16*16; I=np.zeros((H2,W2),'i4')
        for cx,cy,cw,ch,X,Y in put:
            t=lambda L: (lambda z: np.clip(np.where(z<0,-z,np.where(z>=L,2*(L-1)-z,z)),0,L-1))(np.arange(-m,L+m)); i,j=t(cw),t(ch)
            I[Y:Y+ch+2*m,X:X+cw+2*m]=(cy+j)[:,None]*w+(cx+i)[None]
        PAD[k]=(put,I); log(f'level {k}: {len(put)} larger pieces filtered with margins of their own, {W2}x{H2}')
    put,I=PAD[k]
    if not put: return oidn.lightmap(a,n)
    f=oidn.lightmap(a,n) if os.environ.get('SIT_FULL') else a          # the pieces under 12 texels are not filtered here at all: small() does them in the room, from the raw picture
    m=12; q=oidn.lightmap(a.reshape(-1,3)[I],n.reshape(-1,3)[I]); f=np.array(f)
    for cx,cy,cw,ch,X,Y in put: f[cy:cy+ch,cx:cx+cw]=q[Y+m:Y+m+ch,X+m:X+m+cw]
    return f
def clean(a,k):
    o,v,ij,n=level(k,a[...,3]>.5); r_=np.nan_to_num(a[...,:3],posinf=0,neginf=0); a=spikes(r_,v,k)[tuple(ij)]; p=np.percentile(a[v],99.995)*4+1e-6; a=np.minimum(a,p)
    m=float(a[v].mean())+1e-9; return middle(seam(small(a,keep(np.minimum(r_,p),np.maximum(denoise(a/m,n,k)*m,0),v,k),v,k),v,k)[tuple(ij)],k)      # brought to one brightness: the filter behaves the same for candle and snow light. Rims again from the chart's own texels
def smooth(a,k,k0):          # small picture of soft light to full size: straight lines between its texels, but never over the rim of a piece
    r=k//k0; a=np.repeat(np.repeat(a,r,0),r,1); h=S//k0; id_=ID[::k0,::k0]
    if r==1: return a
    for c in np.flatnonzero(np.maximum(CELL[:,2],CELL[:,3])//k>=2):
        x,y,w_,h_=CELL[c]//k0; t=(slice(y,y+h_),slice(x,x+w_)); a[t]=ndi.uniform_filter(ndi.uniform_filter(a[t],(r+1,r+1,0),mode='nearest'),(r+1,r+1,0),mode='nearest') if min(w_,h_)>=1 else a[t]
    return a
def calm(D,k):               # directions: averaged inside each piece, and weaker wherever neighbours disagree (noise). Pieces of one or two texels have no direction worth showing: otherwise flutes, mouldings and lace glitter
    r=5 if QUAL=='quick' else 3; q=[]
    for c in range(len(CELL)):
        x,y,w_,h_=CELL[c]//k; m_=min(w_,h_); t=(slice(y,y+max(h_,1)),slice(x,x+max(w_,1))); d=D[t]
        if m_<=2 or not d.size: D[t]=d*.3; q.append(.3); continue
        a=ndi.uniform_filter(d,(r,r,0),mode='nearest'); l=ndi.uniform_filter(np.linalg.norm(d,axis=2),(r,r),mode='nearest'); co=np.linalg.norm(a,axis=2)/(l+1e-6); f=np.clip((co-.45)/.45,0,1)*(1 if m_>4 else .6); D[t]=a*f[...,None]; q.append(float(f.mean()))
    log('   directions calmed: pieces of one or two texels',sum(1 for z in q if z==.3),'of',len(q),' strength left, median %.2f'%float(np.median(q))); return D
def mips(a,n=1):          # one size only: small sizes would mix pieces that lie side by side (bright dots on dark mouldings), and a texel is 1.3 cm, light is never seen smaller than that
    L=[a]
    while len(L)<n: L.append(shrink(L[-1],2))
    return L
def exr(path,a):
    import OpenEXR; h={'compression':OpenEXR.DWAB_COMPRESSION,'dwaCompressionLevel':25.,'type':OpenEXR.scanlineimage}
    with OpenEXR.File(h,{'RGB':a.astype(np.float16)}) as f: f.write(str(path))
# The shadow lift: what a phone does to a dark photo, but in the light itself. The probes say how bright each PART of the room is; dark parts come up by (local/bright)^-p.
# Local contrast (contact shadows, folds, edges) stays untouched. p stands in gains.json under 'lift'.
p=J['probes']; nx,ny,nz=p['n']; bp=ld('_bf_p')[...,0].reshape(nz,ny,nx,6); inside=bp.mean(3)>.25; pij=near(~inside) if (~inside).any() else np.indices(inside.shape); PR={}; LF={}; AD={}
def probes(id):
    if id not in PR: PR[id]=np.nan_to_num(ld(id+'_p')[...,:3]).reshape(nz,ny,nx,6,3)[tuple(pij)]
    return PR[id]
def lift(id):
    g=GN.get('lift',{}); q=g.get(ROOM+':'+id,g.get(id,g.get('via') if id.startswith('via_') else g.get('default',0))) if ROOM!='proof' else 0
    if not q: return 1.,1.
    global GC
    if GC is None: q_=POS[ok]; GC=[np.clip((q_[:,k]-p['min'][k])/max(p['max'][k]-p['min'][k],1e-6)*(p['n'][k]-1),0,p['n'][k]-1) for k in(2,1,0)]
    l=(probes(id)@LUM).mean(3); l=ndi.gaussian_filter(l,.8); ref=np.percentile(ndi.map_coordinates(l,[c[::16] for c in GC],order=1),88)+1e-9; f=np.clip(((l+.02*ref)/ref)**-q,.8,6)
    t=np.ones((S,S),'f4'); t[ok]=np.exp(ndi.map_coordinates(np.log(f),GC,order=1)); t=t[tuple(level(1)[2])]; log(id,'lift',q,'factor %.2f..%.2f'%(t[ok].min(),t[ok].max())); return t[...,None],f[...,None,None]
EG=[]
def edges(e):                # the 2 mm edge of a strip of wallpaper, of a sheet of paper: a lamp far along the wall hits it head-on, it came out 8 times brighter than the wall and glittered as a dashed line. Such edges take the light of the large face beside them (within 15 mm)
    if not EG:
        zi=np.load(WORK/'uv_in.npz'); ar=np.zeros(len(CELL)); lg=np.zeros(len(CELL))          # widest face of a piece (not its area: four bevels in a ring are still thin), longest edge
        for i in range(int(zi['n'])):
            uv=Z[f'uv{i}'].reshape(-1,3,2)*S; P3=zi[f'p{i}'][zi[f't{i}']].astype('f8'); m=np.clip(uv.mean(1).astype(int),0,S-1); c=np.maximum(ID[m[:,1],m[:,0]],0); le=np.linalg.norm(P3-np.roll(P3,1,1),axis=2).max(1); np.maximum.at(ar,c,np.linalg.norm(np.cross(P3[:,1]-P3[:,0],P3[:,2]-P3[:,0]),axis=1)/np.maximum(le,1e-9)); np.maximum.at(lg,c,le)
        n_ok=np.bincount(np.maximum(ID,0).ravel()[(ok&(ID>=0)).ravel()],minlength=len(CELL)); n_c=np.bincount(np.maximum(ID,0).ravel()[(cov&(ID>=0)).ravel()],minlength=len(CELL)); thin_=((ar<.0045)|((ar<.0065)&(n_ok<.8*n_c)&(n_ok>.3*n_c)))&(lg>.12); big=np.minimum(CELL[:,2],CELL[:,3])>=16; i_=np.maximum(ID,0); level(1); PX=POS.reshape(-1,3).copy(); NX=N.reshape(-1,3).copy(); has=cov.ravel().copy()
        if 1 in MISS: X_,_,_,t_,at_=MISS[1]; m_=~has[t_]; PX[t_[m_]]=X_[at_[m_]]; NX[t_[m_]]=NOR[ID.ravel()[t_[m_]]]; has[t_[m_]]=True          # pieces without a sample of their own: where they lie comes from the geometry
        t=np.flatnonzero(((ID>=0)&thin_[i_]).ravel()&has); g=np.flatnonzero(((ID>=0)&big[i_]&ok).ravel()&~dead(1)); P_=PX
        if len(t) and len(g):
            N_=NX; d,q=cKDTree(P_[g]).query(P_[t],k=min(48,len(g)),distance_upper_bound=.015,workers=4); far=~np.isfinite(d); q=np.where(far,0,q); nq=N_[g[q]]; al=np.einsum('mkj,mj->mk',nq,N_[t]); up=np.einsum('mkj,mkj->mk',P_[t][:,None]-P_[g[q]],nq)
            fit=~far&((al>.3)|((al>-.3)&(up>-.0006))); k=fit.any(1); EG.append((t[k],g[q[np.arange(len(t)),fit.argmax(1)]][k]))      # never the back of the wall 2 mm behind it, where the sky gets in: same direction, or the edge stands ON that face
        else: EG.append((t[:0],t[:0]))
        # The side of a board that lies against the next board: hidden but for its 1.4 mm bevel in the groove, and there it carries the light from inside the wall. In every light it takes the darkest large face within 15 mm: a groove is never brighter than its boards
        hid=(ar<.0125)&(lg>.12)&(n_ok<=.3*n_c)&~thin_; free=(ok&(ID>=0)&hid[i_]).ravel(); h=np.flatnonzero(((ID>=0)&hid[i_]).ravel()&has&~free)          # free: the bit of it that really looks into the room keeps its own light; hq=np.zeros((0,48),int); hf=np.zeros((0,48),bool)
        if len(h) and len(g)>48: d,hq=cKDTree(P_[g]).query(P_[h],k=48,distance_upper_bound=.015,workers=4); hf=np.isfinite(d); k=hf.any(1); h,hf,hq=h[k],hf[k],g[np.where(hf,hq,0)][k]
        else: h=h[:0]
        EG.append((h,hq,hf)); own=np.concatenate([EG[0][0],h,np.flatnonzero(free)]); XY=lambda a_: np.stack([a_//S,a_%S,ID.ravel()[a_]*10000.],1); c_=np.zeros(len(CELL),bool); c_[ID.ravel()[own]]=True; m=np.zeros(S*S,bool); m[own]=True
        rim=np.flatnonzero(((ID>=0)&c_[i_]).ravel()&~m&~has) if len(own) else own; EG.append((rim,own[cKDTree(XY(own)).query(XY(rim),workers=4)[1]] if len(rim) else rim))          # the margin of these pieces: the bevel lies on it by half
        log(f'sides of boards: {int(hid.sum())} pieces, {len(h)} texels, margins {len(rim)}')
        log(f'paper edges: {int(thin_.sum())} pieces, {len(EG[0][0])} of {len(t)} texels ({int(m_.sum()) if 1 in MISS else 0} filled points known by place) take the light beside them')
        if os.environ.get('SIT_EDGE'):          # test: why does the edge at this place keep its own light?
            for w in os.environ['SIT_EDGE'].split(';'):
                w=np.array([float(v) for v in w.split(',')]); a_=np.flatnonzero((ID.ravel()>=0)&(np.linalg.norm(PX-w[:3],axis=1)<.006)); done_=np.zeros(S*S,bool); done_[EG[0][0]]=True; it=set(t.tolist())
                print('place',w); cs=np.unique(ID.ravel()[a_])
                for c in cs[:14]:
                    b_=a_[ID.ravel()[a_]==c]; print('  chart',c,'cell',CELL[c],'nor',NOR[c].round(2),'cen',CEN[c].round(3),'wide %.4f long %.2f'%(ar[c],lg[c]),'thin',bool(thin_[c]),'big',bool(big[c]),'texels',len(b_),'cov',int(cov.ravel()[b_].sum()),'ok',int(ok.ravel()[b_].sum()),'dead',int(dead(1)[b_].sum()),'in t',sum(int(v) in it for v in b_),'done',int(done_[b_].sum()),'n_ok',int(n_ok[c]),'of',int((ID==c).sum()),'cov',int((cov&(ID==c)).sum()),'side',bool(hid[c]),'side texels',int(np.isin(b_,EG[1][0]).sum()),'margin',int(np.isin(b_,EG[2][0]).sum()),'light',(e.reshape(-1,3)[b_]@LUM).mean().round(4),'n',NX[b_[0]].round(2))
            sys.exit()
    f=e.reshape(-1,3).copy(); f[EG[0][0]]=f[EG[0][1]]; h,hq,hf=EG[1]
    if len(h): f[h]=f[hq[np.arange(len(h)),np.where(hf,(f@LUM)[hq],np.inf).argmin(1)]]
    f[EG[2][0]]=f[EG[2][1]]; return f.reshape(e.shape)
def spot(id):                # 'spot' in gains.json: a soft local lift, like a reflector held beside the camera: "<room>:<layer>": [[x,y,z, radius in m, factor], ...] in plan axes, the strongest one counts. With three more numbers (a direction) only surfaces that face this way are lifted: the black side of a clock, not the wallpaper beside it
    q=GN.get('spot',{}).get(ROOM+':'+id) if ROOM!='proof' else None
    if not q: return 1.,1.
    t=np.ones((S,S),'f4'); X=POS[ok]; NX=N[ok]; v=np.ones(len(X),'f4'); G=np.stack(np.meshgrid(*[np.linspace(p['min'][k],p['max'][k],p['n'][k]) for k in(2,1,0)],indexing='ij'),-1)[...,::-1]; f=np.ones(G.shape[:3],'f4')
    for x,y,z,r,k,*d in q:
        c=np.array([x,y,z],'f4'); w=np.exp(-((X-c)**2).sum(1)/r**2)
        if d: w=w*np.clip((NX@np.array(d,'f4')-.5)*2.5,0,1)
        else: f=np.maximum(f,1+(k-1)*np.exp(-((G-c)**2).sum(-1)/r**2)).astype('f4')
        v=np.maximum(v,1+(k-1)*w)
    t[ok]=v; t=t[tuple(level(1)[2])]; log(id,'spots',len(q),'factor up to %.2f'%float(v.max())); return t[...,None],f[...,None,None]
def soften(e,id,k):          # 'soft' in gains.json: a naked bulb throws a shadow sharper than one texel, which shows as square steps along every slanting edge. This many texels of softness, inside each piece only
    q=GN.get('soft',{}).get(ROOM+':'+id,0) if ROOM!='proof' else 0
    if not q: return e
    e=e.copy(); n=0
    for c in np.flatnonzero(np.minimum(CELL[:,2],CELL[:,3])//k>=6):
        x,y,w_,h_=CELL[c]//k; t=(slice(y,y+h_),slice(x,x+w_)); V=(ID[::k,::k][t]==c).astype('f4'); g=ndi.gaussian_filter(V,q,mode='nearest'); f=ndi.gaussian_filter(e[t]*V[...,None],(q,q,0),mode='nearest')/np.maximum(g,1e-3)[...,None]; e[t]=np.where(V[...,None]>0,f,e[t]); n+=1
    log(id,'softened by',q,'texels in',n,'pieces'); return e
PS={}
GC=None
files={}; GN=json.loads((ROOT/'blender/light/gains.json').read_text()); gain=lambda id: np.array(GN.get(ROOM+':'+id,GN.get(J['info'].get(id,{}).get('src',id),1)),'f4')*np.ones(3,'f4') if J['room']!='proof' else 1.
for t in J['tasks']:
    id=t['id']; two=(B/(id+'_i.npy')).exists(); E=ld(id+('_s' if two else '_0')); k0=S//E.shape[0]; e=np.maximum(clean(E,k0),0)
    br=1.
    if two:                                                        # 'bounce' in gains.json: more or less of the light that has been reflected at least once, the straight light stays
        EI=ld(id+'_i'); ki=S//EI.shape[0]; b=GN.get('bounce',{}); b=b.get(ROOM+':'+id,b.get(id,1.)) if ROOM!='proof' else 1.
        md=float(np.maximum(E[...,:3],0).mean()); mi=float(np.maximum(EI[...,:3],0).mean()); br=(md+b*mi)/max(md+mi,1e-12); EI[...,:3]*=b
        if b!=1: log(id,'bounce',b,'share of bounced light %.2f'%(mi/max(md+mi,1e-12)))
        e=e+smooth(np.maximum(clean(EI,ki),0),ki,k0); E=E[...,:3]+np.repeat(np.repeat(EI[...,:3],ki//k0,0),ki//k0,1)
    if (B/(id+'_1.npy')).exists() or (B/(id+'_d.npy')).exists():
        if (B/(id+'_d.npy')).exists():                             # one picture: red saw the first direction, green the second, blue the third. Compared colour by colour with the straight light
            D3=ld(id+'_d'); k=S//D3.shape[0]; D3=np.maximum(clean(D3,k),0); o,v,ij,n=level(k); e3=shrink(e,k//k0) if k>=k0 else np.repeat(np.repeat(e,k0//k,0),k0//k,1); e0=e3@LUM; q3=e3+np.maximum(e3[v].mean(0),1e-9)*2e-3; L=[D3[...,c]/q3[...,c]*e0 for c in range(3)]
        else: k=S//ld(id+'_1').shape[0]; L=[np.maximum(clean(ld(f'{id}_{d}'),k)@LUM,0) for d in(1,2,3)]; o,v,ij,n=level(k); e0=shrink(e,k//k0)@LUM if k>=k0 else None
        a=np.where(np.abs(n[...,2:3])>.9,np.array([1,0,0],'f4'),np.array([0,0,1],'f4')); T=np.cross(a,n); T/=np.maximum(np.linalg.norm(T,axis=2,keepdims=True),1e-6); Bi=np.cross(n,T); ph=2.0944*np.arange(3)
        bt=sum(L[i]*np.cos(ph[i]) for i in range(3))*2/3/np.sin(TH); bb=sum(L[i]*np.sin(ph[i]) for i in range(3))*2/3/np.sin(TH); mean=sum(L)/3; floor=max(float(e0[v].mean())*.004,1e-7); den=np.maximum(e0,floor)
        bn=np.clip((e0-mean)/(1-np.cos(TH))/den,0,1.2)[...,None]; g=np.stack([bt,bb],2)/den[...,None]; gl=np.linalg.norm(g,axis=2,keepdims=True); g*=np.minimum(1,1.7/np.maximum(gl,1e-6))*np.clip(e0/floor,0,1)[...,None]
        D=calm(n*bn+T*g[...,:1]+Bi*g[...,1:],k); D=D if k<=2 else smooth(D,k,2).astype('f4'); D=np.stack([D[...,0],D[...,2],-D[...,1]],2); D8=np.clip(np.round((D*.125+.5)*255),0,255).astype(np.uint8)       # stored: W/8+0.5
    else: k=2; D8=np.full((S//2,S//2,3),128,np.uint8)               # draft: weak door light without directions, normal maps do nothing there
    e=soften(e,id,k0)
    e=edges(e if k0==1 else np.repeat(np.repeat(e,k0,0),k0,1))            # every layer of a room has the same size (one texture array)
    if D8.shape[0]!=S//2: D8=np.asarray(Image.fromarray(D8).resize((S//2,S//2),Image.NEAREST))      # never BILINEAR here: that mixes pieces that lie side by side (glitter along every edge)
    if DBG:       # does the filter keep the light of every chart? (leaks between charts that lie side by side in the map)
        h=S//k0; id_=ID[::k0,::k0].ravel(); v_=level(k0)[1].ravel(); g_=np.flatnonzero(v_&(id_>=0)); c_=np.bincount(id_[g_],minlength=len(CELL)); a_,b_=(np.bincount(id_[g_],q_.reshape(-1,3)[g_]@LUM,len(CELL))/np.maximum(c_,1) for q_ in(E[...,:3],e[::k0,::k0])); big=c_>=40; x_=(b_[big]+1e-6*a_.max())/(a_[big]+1e-6*a_.max()); log(id,'light kept per chart (>=40 texels)',int(big.sum()),'median %.3f'%np.median(x_),'0.1/1/5/95/99/99.9 %',np.percentile(x_,[.1,1,5,95,99,99.9]).round(2))
    fl,fp=lift(id); st,PS[id]=spot(id); fq=GN.get('floor',{}); fq=fq.get(ROOM+':'+id,fq.get(id,fq.get('via',0) if id.startswith('via_') else fq.get('default',0))) if ROOM!='proof' else 0
    v0=level(k0)[1] if e.shape[0]==S//k0 else ok; v0=v0&~dead(S//v0.shape[0]).reshape(v0.shape) if ROOM!='proof' else v0; v0=v0 if v0.any() else ok; q0=(e@LUM)[v0]; q0=q0[::max(1,q0.size//200000)]; hi=float(np.median(q0)) if q0.size else 0.   # 'floor' in gains.json: this share of the room's usual light (middle of everything any light reaches, so the layout of the map does not matter) goes everywhere, so that nothing is 0
    if fq: log(id,'floor',fq,'usual light %.5f'%hi)
    co=np.minimum(e[v0],4*hi+1e-12).mean(0); AD[id]=(fq*hi*co/max(float(co@LUM),1e-12)).astype('f4'); e=(e*fl+AD[id])*st*gain(id); LF[id]=fp*br; up=np.flipud(e); ud=np.flipud(D8).copy(); q={}
    if FMT in('exr','both'): exr(OUT/f'{ROOM}_{id}.exr',up); Image.fromarray(ud).save(OUT/f'{ROOM}_{id}_dir.webp',lossless=False,quality=92,method=4); q.update(exr=f'{ROOM}_{id}.exr',dir=f'{ROOM}_{id}_dir.webp')
    SM=(ROOT/'blender/light/small.on').exists()
    if SM: q.update(bch=f'{ROOM}_{id}.bch',dirbch=f'{ROOM}_{id}_dir.bch')
    if FMT in('bch','both') and not SM:
        bch.write(OUT/f'{ROOM}_{id}.bch',mips(up),6); bch.write(OUT/f'{ROOM}_{id}_dir.bch',[np.clip(m+.5,0,255).astype(np.uint8) for m in mips(ud.astype('f4'))],7); q.update(bch=f'{ROOM}_{id}.bch',dirbch=f'{ROOM}_{id}_dir.bch')
    if SM:      # same names, packed small (needs ENGINE's loader with blt.js): switch = this file
        blt.write(OUT/f'{ROOM}_{id}.bch',up,6,np.flipud(ID>=0)); blt.write(OUT/f'{ROOM}_{id}_dir.bch',ud,7,np.flipud(ID[::2,::2]>=0),q=4.,slope=.25)
    files[id]=q; log(id,'max %.2f mean %.4f'%(e[ok].max(),e[ok].mean()),{f:round((OUT/f).stat().st_size/1e6,2) for f in q.values()})
# probes: [layer][z][y][x][+x -x +y -y +z -z][rgb] in plan axes
P=np.stack([gain(t['id'])*PS[t['id']]*(probes(t['id'])*LF[t['id']]+AD[t['id']]) for t in J['tasks']]).astype(np.float16); P.tofile(OUT/f'{ROOM}_probes.bin'); log('probes',P.shape,'inside',int(inside.sum()))
if not ONLY: json.dump(dict(files=files,lm=dict(size=S,count=1,dir=True,dirExt='webp',dirScale=4,texelsPerMetre=round(J['tpm'])),probes=dict(file=f'{ROOM}_probes.bin',min=p['min'],max=p['max'],n=p['n'])),open(WORK/f'post_{QUAL}.json','w'),indent=1)
