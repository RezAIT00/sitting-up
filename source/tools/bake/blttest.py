"""Small packing against the original on a baked room: blttest.py <room> [quality]. Sizes, speed in node, error on the texels that count."""
import sys,zlib,struct,subprocess,time,numpy as np,bch,blt
from pathlib import Path
from scipy import ndimage as ndi
R=Path(__file__).resolve().parents[2]; T=R/'blender/light/work/tmp/blt'; r=sys.argv[1]; ql=sys.argv[2] if len(sys.argv)>2 else 'draft'; G=R/'game/assets/rooms'; bf=np.load(R/f'blender/light/work/{r}/b_{ql}/_bf.npy'); ok=np.flipud((bf[...,3]>.5)&(bf[...,0]<=.3)); LUM=np.array([.2126,.7152,.0722])
def rd(f): b=f.read_bytes(); m,fm,w,h,n,sc=struct.unpack('<4s4If',b[:24]); return np.frombuffer(zlib.decompress(b[32:]),'u1')[:w*h].reshape(-1,16),w,h,len(b)
def dec7(b,w,h):
    a=np.frombuffer(b.tobytes(),np.uint64).reshape(-1,2); lo,hi=a[:,0],a[:,1]
    def g(p,k):
        m=np.uint64((1<<k)-1)
        if p>=64: return ((hi>>np.uint64(p-64))&m).astype('i8')
        x=lo>>np.uint64(p); x=x|(hi<<np.uint64(64-p)) if p+k>64 else x; return (x&m).astype('i8')
    e=[np.stack([g(7+14*c+7*k,7)*2+g(63+k,1) for c in range(3)],1) for k in(0,1)]; I=np.stack([g(65,3)]+[g(68+4*j,4) for j in range(15)],1); w_=bch.W4[I][...,None]; return ((e[0][:,None]*(64-w_)+e[1][:,None]*w_+32)>>6).reshape(h//4,w//4,4,4,3).transpose(0,2,1,3,4).reshape(h,w,3).astype('f4')
def node(i,o): 
    p=subprocess.run(['node','--input-type=module','-e',f"import{{decodeBlt}} from 'file:///{(R/'blender/light/web/blt.js').as_posix()}';import fs from 'fs';const b=fs.readFileSync('{i.as_posix()}');const a=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);await decodeBlt(a);const t=performance.now();const r=await decodeBlt(a);console.log((performance.now()-t).toFixed(0));fs.writeFileSync('{o.as_posix()}',r.mips[0].data)"],capture_output=True,text=True)
    if p.returncode: sys.exit(p.stderr[-1500:])
    return p.stdout.strip()
tot=[0,0]
for l in sys.argv[3].split(',') if len(sys.argv)>3 else ('lamps','night'):
    raw,w,h,n=rd(G/f'{r}_{l}.bch'); E=np.asarray(bch.dec6(raw.tobytes(),w,h),'f4'); m=blt.write(T/'e.blt',E,6,ok); ms=node(T/'e.blt',T/'e.raw'); D=bch.dec6((T/'e.raw').read_bytes(),w,h); a,b=E[ok]@LUM,D[ok]@LUM; top=np.percentile(a,99); s=a>top*1e-3; e=np.abs(b-a)[s]/a[s]; c=(D[ok].sum(0)/E[ok].sum(0)).round(3)
    print(f'{l:9} light {n/1e6:.2f} -> {m/1e6:.2f} MB, {ms} ms, error 50/95/99 %: {np.percentile(e,[50,95,99]).round(4)}, mean {c}'); tot[0]+=n; tot[1]+=m
    raw,w,h,n=rd(G/f'{r}_{l}_dir.bch'); E=dec7(raw,w,h); o2=ok.reshape(h,2,w,2).any((1,3)); m=blt.write(T/'d.blt',E,7,o2,q=4.,slope=.25); ms=node(T/'d.blt',T/'d.raw'); D=dec7(np.frombuffer((T/'d.raw').read_bytes(),'u1').reshape(-1,16),w,h); e=np.abs(D-E)[o2].max(1)
    print(f'{"":9} dir   {n/1e6:.2f} -> {m/1e6:.2f} MB, {ms} ms, off (of 255) 50/95/99 %: {np.percentile(e,[50,95,99]).round(1)}'); tot[0]+=n; tot[1]+=m
print('together',round(tot[0]/1e6,2),'->',round(tot[1]/1e6,2),'MB')
