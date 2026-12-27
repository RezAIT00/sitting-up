"""Linear EXRs -> one PNG sheet as the GAME shows it (same meter, same AgX curve as game/src/engine/post.js; the shared text size stays readable).
python pic.py out.png ev cols a.exr b.exr ...   ev = 'auto' (the game's meter, settled) or stops. Also: from pic import develop"""
import sys, numpy as np, OpenEXR
from PIL import Image, ImageDraw
from pathlib import Path
A=np.array([.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859]).reshape(3,3).T
B=np.array([1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405]).reshape(3,3).T
T=np.array([.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956]).reshape(3,3).T; U=np.array([1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187]).reshape(3,3).T
L=np.array([.2126,.7152,.0722]); LOOK=(1.08,1.08)
def agx(c):
    c=c@(A@T).T; c=np.clip((np.log2(np.maximum(c,1e-10))+12.47393)/16.5,0,1); x=c*c; y=x*x; c=15.5*y*x-40.14*y*c+31.96*y-6.868*x*c+.4298*x+.1191*c-.00232
    c=np.maximum(c,0)**LOOK[0]; l=(c@L)[...,None]; c=(l+LOOK[1]*(c-l))@B.T; return np.clip(np.maximum(c,0)**2.2@U.T,0,1)
def meter(a):                                   # judge() of post.js
    h,w=a.shape[:2]; lg=np.log2(np.maximum(a@L,1e-7)); ys=(np.arange(27*4)+.5)/108*h; xs=(np.arange(48*4)+.5)/192*w; s=lg[ys.astype(int)][:,xs.astype(int)].reshape(27,4,48,4).mean((1,3))
    X,Y=np.meshgrid((np.arange(48)+.5)/48-.5,(np.arange(27)+.5)/27-.5); q=np.exp(-(X*X+Y*Y)*5).ravel(); v=s.ravel(); o=np.argsort(v); v,q=v[o],q[o]; f=np.cumsum(q)/q.sum(); m=(f>.35)&(f<.96); K=(v[m]*q[m]).sum()/max(q[m].sum(),1e-6)
    return float(np.clip(min(.75*(np.log2(.135)-K)+.3,3.2-v[int(len(v)*.985)]),-5,7))
def load(f):
    c=OpenEXR.File(str(f)).channels(); return (c['RGB'] if 'RGB' in c else c['RGBA']).pixels[...,:3].astype('f4')
def develop(a,ev=None,vig=True):
    from scipy.ndimage import gaussian_filter
    ev=meter(a) if ev is None else ev; b=a*2**ev; h,w=a.shape[:2]; g=np.minimum(b,60); b=b*.955+.045*np.stack([sum(gaussian_filter(g[...,k],w*s) for s in(.002,.006,.018,.05))/4 for k in range(3)],-1)
    b=b*.97+.03*np.minimum(b,4).mean((0,1))          # ENGINE 27 Dec 10:21: a trace of haze in the lens
    if vig: Y,X=np.mgrid[:h,:w]; b=b*((1/(1+(((X+.5)/w-.5)**2+(((Y+.5)/h-.5)*h/w)**2)*2.2))**2)[...,None]
    m=b.max(-1,keepdims=True); b=np.where(m>1,b*(1+np.log(np.maximum(m,1)))/np.maximum(m,1),b)      # ENGINE 22:45: soft shoulder for lamps
    c=agx(b); return np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055),ev
if __name__=='__main__':
    out,ev,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); ims=[]
    for f in sys.argv[4:]:
        a=load(f); b,e=develop(a,None if ev=='auto' else float(ev)); y=a@L; im=Image.fromarray((np.clip(b,0,1)*255+.5).astype('u1')); s8=np.asarray(im)@L
        ImageDraw.Draw(im).text((8,8),f'{Path(f).stem} ev {e:+.1f} med {np.median(y):.4f} p95 {np.percentile(y,95):.3f} | shown: black {100*(s8<10).mean():.0f}% mean {s8.mean():.0f}',fill=(255,255,0)); ims.append(im)
    w,h=ims[0].size; R=-(-len(ims)//cols); s=Image.new('RGB',(w*cols,h*R))
    for i,im in enumerate(ims): s.paste(im.resize((w,h)) if im.size!=(w,h) else im,(i%cols*w,i//cols*h))
    s.save(out)
