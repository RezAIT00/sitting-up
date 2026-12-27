"""BC6H (unsigned, one region) and BC7 (mode 6) encoders in numpy, and the .bch container. Light has one main colour per block, so one region is enough."""
import numpy as np, zlib, struct
def blocks(a):
    h,w,c=a.shape; return a.reshape(h//4,4,w//4,4,c).transpose(0,2,1,3,4).reshape(-1,16,c)
def _pack(fields,n):                # fields: list of (value array n, bits) little endian -> n x 16 bytes
    lo=np.zeros(n,np.uint64); hi=np.zeros(n,np.uint64); pos=0
    for v,b in fields:
        v=v.astype(np.uint64)&np.uint64((1<<b)-1)
        if pos<64:
            lo|=v<<np.uint64(pos)
            if pos+b>64: hi|=v>>np.uint64(64-pos)
        else: hi|=v<<np.uint64(pos-64)
        pos+=b
    assert pos==128,pos; return np.stack([lo,hi],1).view(np.uint8)
W4=np.array([0,4,9,13,17,21,26,30,34,38,43,47,51,55,60,64])
def _axis(x):                       # main direction of 16 points: mean, unit axis
    m=x.mean(1,keepdims=True); d=x-m; C=np.einsum('nij,nik->njk',d,d); v=np.ones((len(x),x.shape[2]),'f4')+np.arange(x.shape[2])*.01
    for _ in range(6): v=np.einsum('njk,nk->nj',C,v); v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-20)
    v=np.where(np.linalg.norm(v,axis=1,keepdims=True)<.5,1/np.sqrt(x.shape[2]),v); return m,v,d
def bc6h(img):
    """img h,w,3 float >=0, sides multiple of 4 -> bytes"""
    H=np.clip(img,0,65000).astype(np.float16).view(np.uint16).astype('f4'); x=blocks(H); n=len(x)
    m,v,d=_axis(x); t=np.einsum('nij,nj->ni',d,v); lo,hi=t.min(1)[:,None],t.max(1)[:,None]
    e0=np.clip(m[:,0]+v*lo,0,31743); e1=np.clip(m[:,0]+v*hi,0,31743)
    def quant(e,b): return np.clip(np.floor(e*64/31/ (65536/(1<<b))),0,(1<<b)-1).astype('i4')      # final value = unq*31/64
    def unq(q,b): u=((q.astype('i8')<<16)+0x8000)>>b; return np.where(q==0,0,np.where(q==(1<<b)-1,0xFFFF,u))
    out=np.zeros((n,16),np.uint8); done=np.zeros(n,bool)
    for bits,db,mode in((16,4,0b01111),(12,8,0b01011),(11,9,0b00111),(10,0,0b00011)):
        q0,q1=quant(e0,bits),quant(e1,bits); u0,u1=unq(q0,bits),unq(q1,bits)
        de=(u1-u0).astype('f4'); L=np.maximum((de*de).sum(1),1); s=((x*64/31-u0[:,None])*de[:,None]).sum(2)/L[:,None]; ix=np.clip(np.round(s*15),0,15).astype('i4')   # weights are nearly linear
        sw=ix[:,0]>7; q0,q1=np.where(sw[:,None],q1,q0),np.where(sw[:,None],q0,q1); ix=np.where(sw[:,None],15-ix,ix)
        dl=q1-q0
        ok=np.ones(n,bool) if db==0 else (np.abs(dl+.5)<(1<<(db-1))).all(1)
        use=ok&~done
        if not use.any(): continue
        a,b=q0[use],(q1 if db==0 else dl)[use]; i=ix[use]; k=len(a); F=[(np.full(k,mode),5)]+[(a[:,c]&1023,10) for c in range(3)]
        ex=bits-10
        for c in range(3):
            if db==0: F.append((b[:,c],10))
            else:
                F.append((b[:,c],db))
                hi_=a[:,c]>>10; rev=np.zeros(k,'i8')
                for j in range(ex): rev|=((hi_>>j)&1)<<(ex-1-j)         # high base bits are stored turned round
                F.append((rev,ex))
        F.append((i[:,0],3)); F+=[(i[:,j],4) for j in range(1,16)]; out[use]=_pack(F,k); done|=use
    return out.tobytes()
def bc7(img):
    """img h,w,3|4 uint8 -> mode 6"""
    if img.shape[2]==3: img=np.dstack([img,np.full(img.shape[:2],255,np.uint8)])
    x=blocks(img.astype('f4')); n=len(x); m,v,d=_axis(x); t=np.einsum('nij,nj->ni',d,v); e=[np.clip(m[:,0]+v*t.min(1)[:,None],0,255),np.clip(m[:,0]+v*t.max(1)[:,None],0,255)]
    q=[];p=[]
    for a in e:
        best=None
        for pb in(0,1):
            c=np.clip(np.round((a-pb)/2),0,127); er=((c*2+pb-a)**2).sum(1)
            if best is None: best=er; c0=c; p0=np.zeros(n,'i4')
            else: w=er<best; c0=np.where(w[:,None],c,c0); p0=np.where(w,1,p0)
        q.append(c0.astype('i4')); p.append(p0)
    u=[q[i]*2+p[i][:,None] for i in(0,1)]; de=(u[1]-u[0]).astype('f4'); L=np.maximum((de*de).sum(1),1); ix=np.clip(np.round(((x-u[0][:,None])*de[:,None]).sum(2)/L[:,None]*15),0,15).astype('i4')
    s=ix[:,0]>7; a=np.where(s[:,None],q[1],q[0]); b=np.where(s[:,None],q[0],q[1]); pa=np.where(s,p[1],p[0]); pb=np.where(s,p[0],p[1]); ix=np.where(s[:,None],15-ix,ix)
    F=[(np.full(n,64),7)]
    for c in range(4): F+=[(a[:,c],7),(b[:,c],7)]
    F+=[(pa,1),(pb,1),(ix[:,0],3)]+[(ix[:,j],4) for j in range(1,16)]; return _pack(F,n).tobytes()
def write(path,mips,fmt,scale=1.):
    h,w=mips[0].shape[:2]; raw=b''.join((bc6h if fmt==6 else bc7)(m) for m in mips); z=zlib.compress(raw,9)
    open(path,'wb').write(struct.pack('<4sIIIIf8x',b'BCH1',fmt,w,h,len(mips),scale)+z); return len(z)+32
# ---- decoder, only to test the encoder
def dec6(b,w,h):
    a=np.frombuffer(b,np.uint64).reshape(-1,2); lo,hi=a[:,0],a[:,1]
    def g(p,k):
        p=int(p); m=np.uint64((1<<k)-1)
        if p>=64: return ((hi>>np.uint64(p-64))&m).astype('i8')
        r=lo>>np.uint64(p)
        if p+k>64: r=r|(hi<<np.uint64(64-p))
        return (r&m).astype('i8')
    mode=g(0,5); n=len(a); e0=np.zeros((n,3),'i8'); e1=np.zeros((n,3),'i8'); B=np.zeros(n,'i8')
    for md,bits,db in((3,10,0),(7,11,9),(11,12,8),(15,16,4)):
        s=mode==md; B[s]=bits; p=35
        for c in range(3):
            base=g(5+10*c,10)
            if db==0: E=g(p,10); p+=10
            else:
                D=g(p,db); D=np.where(D>=1<<(db-1),D-(1<<db),D); p+=db; ex=bits-10
                for j in range(ex): base=base|(g(p+j,1)<<(bits-1-j))
                p+=ex; E=(base+D)&((1<<bits)-1)
            e0[s,c]=base[s]; e1[s,c]=E[s]
    B=B[:,None]; un=lambda q: np.where((B>=15)|(q==0),q,np.where(q==(1<<B)-1,0xFFFF,((q<<16)+0x8000)>>B)); u0,u1=un(e0),un(e1); I=np.stack([g(65,3)]+[g(68+4*j,4) for j in range(15)],1); w_=W4[I][...,None]
    v=((u0[:,None]*(64-w_)+u1[:,None]*w_+32)>>6)*31>>6
    return v.astype(np.uint16).view(np.float16).reshape(h//4,w//4,4,4,3).transpose(0,2,1,3,4).reshape(h,w,3).astype('f4')
if __name__=='__main__':
    import time; y,x=np.mgrid[0:256,0:256]/256.; a=np.dstack([np.exp(-6*x)*(1+y),.5*np.exp(-5*x),.2*np.exp(-7*y)+.001]).astype('f4'); t=time.time(); b=bc6h(a); d=dec6(b,256,256); r=np.abs(d-a)/a
    print('smooth: mean rel err',r.mean(),'max',r.max(),'%.2f Mpx/s'%(65536/1e6/(time.time()-t))); a=np.abs(np.random.randn(256,256,1)*.05+1)*np.array([[[1,.6,.3]]]); d=dec6(bc6h(a),256,256); print('noise rel',(np.abs(d-a)/a).mean())
