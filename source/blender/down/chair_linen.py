"""Bake NANA's cotton, the seam and the fine creasing into one pair of UV maps."""
from pathlib import Path
import sys,os,numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[2]
source=root/'game'/'assets'/'nana';work=root/'review'/'DOWN'/'work'
target=root/'game'/'assets'/'down' if '--publish' in sys.argv else work
target.mkdir(exist_ok=True,parents=True)
N=2048
W,H=2.188,2.72
i=((np.arange(N,dtype='f')+.5)/N-.002)/.996
x,y=np.meshgrid(i*W,i*H)
rng=np.random.default_rng(606)
def mottled(a,b):
    return np.asarray(Image.fromarray(rng.standard_normal((b,a),dtype=np.float32)).resize((N,N),Image.Resampling.BICUBIC))
def line(d,r):return np.exp(-(d/r)**2)
def percale(name):
    # At the size of the real blanket one repeat is about 53 cm. Low-pass before folding the weave into this map.
    small=Image.open(source/name).convert('RGB').resize((525,525),Image.Resampling.LANCZOS)
    return np.tile(np.asarray(small).astype('f'),(4,4,1))[:N,:N]
thread=percale('percale.webp').mean(axis=-1)
thread=(thread-thread.mean())/max(1.,thread.std())
warp=mottled(31,37)
slub=mottled(173,212)
shade=.042*thread+.018*warp+.012*slub+.009*mottled(14,15)
height=.24*slub+.46*warp+.56*mottled(9,16)
# Long pressed folds from the linen cupboard, softened by movement. Height in millimetres.
for coord,across,length in [(x,y,W),(y,x,H)]:
    for j in [1,2,3]:
        d=coord-length*j/4+rng.uniform(-.035,.035)+.006*mottled(5,5)+.00085*warp
        width=rng.uniform(.004,.008)
        amount=np.clip(.58+.24*mottled(7,10),.17,1)
        height+=amount*(2.6*line(d,width)-1.1*line(d+.013,width*2))
        shade+=amount*(.066*line(d,width)-.117*line(d+.008,width*.83))
# Irregular broken creases. Taper the ends and bend the ridge. Keep a narrow shadow in the trough.
for j in range(510):
    ox,oy=rng.uniform(0,W),rng.uniform(0,H)
    reach=rng.uniform(.043,.16)
    width=rng.uniform(.0021,.0063)
    side=2.05*reach
    r,c=np.searchsorted(y[:,0],[oy-side,oy+side]),np.searchsorted(x[0],[ox-side,ox+side])
    t=np.s_[r[0]:r[1],c[0]:c[1]]
    a=rng.uniform(-3.14,3.14);u=x[t]-ox;v=y[t]-oy
    run=(u*np.cos(a)+v*np.sin(a))/reach
    ridge=(v*np.cos(a)-u*np.sin(a)+.00135*warp[t])/width+run**2*rng.uniform(-1.95,1.95)
    amp=np.exp(-run**2)*rng.uniform(.27,1.)
    up=line(ridge,.98);down=line(ridge-1.43,1.27)
    height[t]+=amp*(1.46*up-.84*down)
    shade[t]+=amp*(.052*up-.095*down)
# 20 mm turned hem. The running stitch pulls slightly across the weft, with a second line inside the turn.
def stitch(d,run,step=.0071):
    phase=np.sin(run*np.pi/step)**2
    depth=.18+.82*phase
    height[:]+=.74*line(d,.00116)*depth-.31*line(d-.00158,.0018)
    shade[:]+=.14*line(d,.0013)*depth-.208*line(d-.00154,.00129)-.13*line(d,.00151)*(1.-depth)
for edge,run in ((x,y),(W-x,y),(y,x),(H-y,x)):
    d=edge-.02+.00083*np.sin(32.1*run)+.00048*np.sin(64.3*run)+.00024*warp
    height+=1.45*line(d,.0026)-.66*line(d+.004,.0017)+1.05*line(edge,.0023)
    shade+=.07*line(d,.0031)-.15*line(d+.004,.0028)-.127*(d<0)-.08*line(edge,.0029)
    stitch(d+.0022,run);stitch(d+.015,run)
# An old centre join made of two narrower widths. It crosses the exposed seat, while the hem lies mostly on the floor.
join=x-W*.483+.002*np.sin(24*y)+.0022*mottled(8,8)+.0005*warp
band=line(join,.007)
height+=1.23*band-.72*line(join-.0068,.0024)-.43*line(join+.0061,.0026)
shade+=.034*band-.118*line(join-.0068,.0028)-.071*line(join+.0061,.0025)
stitch(join+.0034,y);stitch(join-.0035,y)
dy,dx=np.gradient(height)
w=percale('percale-n.webp')/127.5-1
slope=np.stack((-dx*N/(W*1000),dy*N/(H*1000),np.ones_like(dx)),axis=-1)
slope[:,:,:2]+=2.3*w[:,:,:2]
slope/=np.linalg.norm(slope,axis=-1,keepdims=True)
for name,values,quality in [('hem_n',127.5*(1+slope),86),('hem',np.array([216,211,199],dtype='f')*(1+shade[...,None]),80)]:
    p=target/(name+'.webp')
    tmp=p.with_suffix('.writing')
    Image.fromarray(np.clip(values,0,255).astype('uint8')).save(tmp,format='WEBP',quality=quality,method=5)
    os.replace(tmp,p)
    a=np.asarray(Image.open(p))
    print(name,p.stat().st_size,'channel deviations',a.std(axis=(0,1)).round(1),flush=True)
