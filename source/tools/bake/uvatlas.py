"""Lightmap coordinates, fast and on few cores. in.npz: n, p{i} (V,3) world, t{i} (T,3), d{i} density. out: uv{i} (T*3,2) in 0..1, tpm
Every face looks along one of 26 directions (neighbours are asked too, so that no crumbs remain); connected faces of one direction are one chart,
laid flat along their mean normal, turned to the smallest box and packed on shelves.
Every chart has a CELL of its own: whole blocks of 4x4 texels, so that no compression block and no filtering ever touches two charts. out also: cell (x,y,w,h), cen, nor of every chart."""
import sys, time, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
src,dst,S,PAD=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); z=np.load(src); n=int(z['n']); t0=time.time()
P=[];Tr=[];D=[];O=[];off=0
for i in range(n):
    p,t=z[f'p{i}'].astype('f8'),z[f't{i}']; P.append(p); Tr.append(t+off); off+=len(p); D.append(np.full(len(t),float(z[f'd{i}']))); O.append(np.full(len(t),i))
P,Tr,D,O=map(np.concatenate,(P,Tr,D,O)); T=len(Tr); np.seterr(all='ignore')
# weld by position inside one object
q=np.round(P*2e4).astype(np.int64); vo=np.zeros(len(P),np.int64); vo[Tr.reshape(-1)]=np.repeat(O,3); _,w=np.unique(np.column_stack([q,vo]),axis=0,return_inverse=True); W=w.reshape(-1)[Tr]
a=P[Tr]; N=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); A=np.linalg.norm(N,axis=1)/2; N/=np.maximum(2*A,1e-18)[:,None]
e=np.sort(np.stack([W[:,[0,1]],W[:,[1,2]],W[:,[2,0]]],1).reshape(-1,2),1); f=np.repeat(np.arange(T),3); k=e[:,0]*(W.max()+1)+e[:,1]; s=np.argsort(k,kind='stable'); k,f=k[s],f[s]; same=k[1:]==k[:-1]; F0,F1=f[:-1][same],f[1:][same]
flat=(N[F0]*N[F1]).sum(1); L=np.linalg.norm(P[Tr[F0]].mean(1)-P[Tr[F1]].mean(1),axis=1)
ax=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); C=N@ax.T; cls=C.argmax(1)
hard=flat<.55                                   # a real edge: neighbours do not talk over it
G0,G1=F0[~hard],F1[~hard]; wt=np.minimum(A[G0],A[G1])**.5+1e-6
for it in range(6):                             # what do my neighbours say? only directions I still can be seen from
    V=np.zeros((T,6)); np.add.at(V,(G0,cls[G1]),wt); np.add.at(V,(G1,cls[G0]),wt); V=V/np.maximum(V.sum(1,keepdims=True),1e-12)*1.1+C; V[C<.42]=-9; new=np.where(C.max(1)<.42,C.argmax(1),V.argmax(1)); ch=(new!=cls).sum(); cls=new
    if ch<T*.002: break
def comps(j):
    return connected_components(coo_matrix((np.ones(j.sum(),np.int8),(F0[j],F1[j])),shape=(T,T)),directed=False)
nc,lab=comps((cls[F0]==cls[F1])&(flat>.2))
for it in range(3):
    ar=np.bincount(lab,A*D*D,nc); fine=ar.sum()/(S*S*.45); small=ar<fine*30; cand=np.where(small[lab][F0]|small[lab][F1])[0]; cand=cand[lab[F0[cand]]!=lab[F1[cand]]]
    if not len(cand): break
    x0,x1=F0[cand],F1[cand]; sw=ar[lab[x0]]>ar[lab[x1]]; lo_,hi_=np.where(sw,x1,x0),np.where(sw,x0,x1); o=np.argsort(ar[lab[hi_]]); tgt=np.full(nc,-1); tgt[lab[lo_][o]]=cls[hi_][o]; mv=small&(tgt>=0); t_=np.where(mv[lab],tgt[lab],cls)
    can=C[np.arange(T),t_]>.05; cls=np.where(can,t_,cls); nc,lab=comps((cls[F0]==cls[F1])&(flat>.0))
def mean(lab,nc): M=np.stack([np.bincount(lab,N[:,i]*(A+1e-12),nc) for i in range(3)],1); return M/np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-18)
for ring in range(3):
    M=mean(lab,nc); up=np.where(np.abs(M[:,2:3])>.9,[[1.,0,0]],[[0,0,1.]]); X=np.cross(up,M); X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-12); Y=np.cross(M,X)
    dens=np.zeros(nc); dens[lab]=D; pt=a*dens[lab][:,None,None]; u=np.einsum('nij,nj->ni',pt,X[lab]); v=np.einsum('nij,nj->ni',pt,Y[lab]); order=np.argsort(lab,kind='stable'); st=np.searchsorted(lab[order],np.arange(nc))
    def box(U): lo,hi=U.min(1)[order],U.max(1)[order]; return np.minimum.reduceat(lo,st),np.maximum.reduceat(hi,st)
    best=np.full(nc,np.inf); ang=np.zeros(nc)
    for g in np.radians(np.arange(0,90,7.5)):
        c,s_=np.cos(g),np.sin(g); l,h=box(u*c-v*s_); l2,h2=box(u*s_+v*c); ar=(h-l)*(h2-l2)*(1 if g==0 else 1.03); b=ar<best; best[b]=ar[b]; ang[b]=g
    c,s_=np.cos(ang)[lab][:,None],np.sin(ang)[lab][:,None]; u,v=u*c-v*s_,u*s_+v*c; l,h=box(u); l2,h2=box(v); w_,h_=h-l,h2-l2; turn=w_<h_                 # lying charts pack better
    u,v=np.where(turn[lab][:,None],v-l2[lab][:,None],u-l[lab][:,None]),np.where(turn[lab][:,None],h[lab][:,None]-u,v-l2[lab][:,None]); w_,h_=np.where(turn,h_,w_),np.where(turn,w_,h_)
    if ring==2: break                           # a frame or a moulding once around the room is nearly nothing in a big box: cut into its straight sides, which lie close together on the map
    proj=np.bincount(lab,A*dens[lab]**2,nc); bx=w_*h_; loose=(proj<.35*bx)&(bx>bx.sum()*1.5e-4)
    if not loose.any(): break
    cu,cv=u.mean(1)/np.maximum(w_[lab],1e-9)-.5,v.mean(1)/np.maximum(h_[lab],1e-9)-.5; side=np.where(loose[lab],np.where(np.abs(cu)>np.abs(cv),(cu>0)*1,2+(cv>0)),0); j_=(lab[F0]==lab[F1])&(side[F0]==side[F1]); n0,share=nc,bx[loose].sum()/bx.sum(); nc,lab=comps(j_)
    print(f'[prep atlas] loose rings cut into sides: {loose.sum()}, {share:.0%} of the area, {n0} -> {nc} charts')
if len(sys.argv)>5:                              # pieces that no light ever reached in the bake before (undersides of floors, walls behind cupboards) get next to no room
    from scipy.spatial import cKDTree
    hz=np.load(sys.argv[5]); aa=np.bincount(lab,A+1e-12,nc); ce=np.stack([np.bincount(lab,(a.mean(1)[:,i])*(A+1e-12),nc) for i in range(3)],1)/aa[:,None]
    if len(hz['cen']):
        dd,j=cKDTree(hz['cen']).query(ce,k=min(6,len(hz['cen'])),distance_upper_bound=.004); dd,j=dd.reshape(nc,-1),j.reshape(nc,-1); g_=np.isfinite(dd); j=np.where(g_,j,0); wh=np.sort(hz['wh'][j],2); mine=np.sort(np.stack([w_,h_],1),1)[:,None]; hid=(g_&(np.einsum('mkj,mj->mk',hz['nor'][j],M)>.99)&(np.abs(wh-mine)<float(hz['tol'])+.03*mine).all(2)).any(1)
        sc=np.where(hid,.12,1.); share=(w_*h_)[hid].sum()/(w_*h_).sum(); w_,h_=w_*sc,h_*sc; u,v=u*sc[lab][:,None],v*sc[lab][:,None]; print(f'[prep atlas] hidden pieces made small: {hid.sum()} of {len(hz["cen"])} known, {share:.0%} of the area')
def pack(tpm):
    W,H=((np.ceil(q*tpm).astype(int)+1+3)//4*4 for q in(w_,h_)); o=np.lexsort((-W,-H)); x=np.zeros(nc,int); y=np.zeros(nc,int); shelves=[]; top=0; Wl,Hl=W.tolist(),H.tolist(); cur=0
    # first-fit over the open shelves (last 24 are enough)
    for i in o.tolist():
        wi=Wl[i]; hit=None
        for sh in shelves[-24:]:
            if sh[1]+wi<=S: hit=sh; break
        if hit is None:
            hit=[top,0]; shelves.append(hit); top+=Hl[i]
            if top>S: return None
        x[i]=hit[1]; y[i]=hit[0]; hit[1]+=wi
    return x,y,W,H
lo,hi=1.,S*np.sqrt(1/max((w_*h_).sum(),1e-9)); r=None
for _ in range(16):
    m=(lo+hi)/2; g=pack(m) if (max(w_.max(),h_.max())*m<S-2) else None
    if g: lo=m; r=(m,g)
    else: hi=m
if r is None: sys.exit(f'{nc} charts do not fit into {S}')
tpm,(x,y,cw,ch)=r
def start(o,c,l): l=l*tpm; return np.where(l<1,o+1.5-l/2,o+.5+(c-1-l)/2)      # thinner than a texel: its middle lies on a texel's middle, so that the bake finds it
U=np.stack([(u*tpm+start(x,cw,w_)[lab][:,None])/S,(v*tpm+start(y,ch,h_)[lab][:,None])/S],2).astype('f4'); b=np.searchsorted(O,np.arange(n+1)); aa=np.bincount(lab,A+1e-12,nc)
out={'tpm':tpm,'charts':nc,'cell':np.stack([x,y,cw,ch],1).astype('i4'),'cen':(np.stack([np.bincount(lab,(a.mean(1)[:,i])*(A+1e-12),nc) for i in range(3)],1)/aa[:,None]).astype('f4'),'nor':M.astype('f4')}
for i in range(n): out[f'uv{i}']=U[b[i]:b[i+1]].reshape(-1,2)
np.savez(dst,**out); d1,d2=U[:,1]-U[:,0],U[:,2]-U[:,0]; used=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum()/2; print(f'[prep atlas] {S}: {T} faces, {nc} charts, {tpm:.0f} texels per metre x density, filled {used:.0%}, {time.time()-t0:.1f}s')
