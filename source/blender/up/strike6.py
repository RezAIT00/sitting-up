"""Fold the five Cycles transfers into the existing per-vertex visibility channel."""
from pathlib import Path
import os,struct,gzip
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
import numpy as np
from scipy.ndimage import gaussian_filter as blur
tmp=Path(__file__).resolve().parents[2]/'tmp/up'
frames=np.load(tmp/'strike6.npy')
n,_,h,w=frames.shape
def S(x):
    t=x.clip(0,1)
    return t*t*(3-2*t)
def G(a,c,w):return np.exp(-((a-c)/w)**2)
for i,(x,y,z,vis) in enumerate(frames):
    lit=blur(np.load(tmp/('tube%d.npy'%i)),.83)
    # A fluorescent strip has a broad shoulder. Keep texture even at grazing
    # angles on top of each finger. The engine supplies the moving fill.
    key=1-np.exp(-np.maximum(lit-.046,0)*3.5)
    if i in (1,2):
        a=x+.008+.083*(y-.025)
        b=y-.025-.083*a
        # The brow and the palms occlude light reflected from the tiles.
        # Keep some of that bounce under the jaw without lifting the sockets.
        # Keep the shadow of the hands and jaw on the hanging apron all
        # the way to its hem. There is no lamp below the cabinet.
        field=1-.45*S((y-.228)/.145)*S((abs(x)-.216)/.063)
        well=G(abs(a),.030,.025)*G(b,.018,.017)
        nares=G(abs(a),.010,.007)*G(b,-.026,.0055)
        pocket=S((blur(z,6.2)-z-.00065)/.009)
        bounce=.39+.61*key+.23*S((-y-.122-.046*np.cos(17*x))/.29)
        bounce*=1-.72*well
        bounce*=1-.69*nares
        bounce*=1-.40*pocket
        intensity=.30*bounce+.70*key
        # Reflected light from the sink softens the shadow cast under
        # each palm. Keep the sharp contact at the separate fingertips.
        wrist=G(x,-.160,.067)*G(y-.17*x,.062,.058)
        fill=G(x,-.16,.061)*G(y,.063,.054)
        edge=G(x,.107,.057)*G(y,.013,.034)*S((x-.034)/.034)
        intensity+=np.maximum(.93*wrist,.92*edge)*(blur(intensity,(5.3,3.9))-intensity)
        intensity+=.096*fill*(1-key)+.042*edge*(1-key)
        # Glazed tile returns a raking fill along the folds. The mask
        # protects the eyes, nose and mouth and leaves the lit tips alone.
        tile=blur(np.load(tmp/('tile%d.npy'%i)),1.26)
        diff=1-np.exp(-4.25*np.maximum(0,tile-.045))
        relief=(diff-blur(diff,5.9))*.13
        folds=(blur(z,1.6)-blur(z,6.9))*8.5
        reflected=np.clip(.063+.135*diff+relief+folds,.018,.245)
        apron=S((-.095-y)/.042)
        flank=S((abs(x)-.054)/.067)*S((.053-y)/.163)
        palm=S((-x-.067)/.052)*S((.271+x)/.085)*S((.146-y)/.067)*S((y+.10)/.118)
        returnLight=np.maximum(apron,.81*flank)*reflected
        returnLight+=.051*G(y,-.126,.035)*G(x,0,.076)*S((-.095-y)/.020)
        returnLight+=palm*(.009+.038*diff+.52*relief)
        intensity+=returnLight*(1-key)**1.55
        vis*=1-field+intensity*field
        if i==2:
            # At the opening, stray green probe light comes from *behind*
            # the cloth. Suppress it across the sloping lower wall too.
            v=(b+.080)/.038
            # A little more pull towards her left side below the bite.
            lower=v.clip(-1,1)
            width=.0238+.002*lower+.0016*np.sin(6*lower)
            contour=np.hypot((a+.0026*lower+.001*np.cos(4*lower))/width,v+.064*np.sin(a*102))
            throat=S((1.255-contour)/.55)
            vis*=1-.96*throat
    else:
        # Rest, release and sway carry only a little of the static light.
        vis*=.90+.10*key
    assert np.isfinite(vis).all() and vis.min()>=0 and vis.max()<=1.001
    print('Strike',i,'mm',int(z.max()*1000),'shading',np.round(np.percentile(vis,[0,1,15,50,95,100]),3))
np.save(tmp/'strike_frames.npy',frames)
data=np.rint(frames*24000).astype('<i2')
data[1:]-=data[:1]
packed=gzip.compress(struct.pack('<3H',w,h,n)+data.tobytes(),compresslevel=7,mtime=0)
(tmp/'pressure.bin').write_bytes(packed)
print(len(packed),'bytes')

