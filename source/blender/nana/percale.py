"""Procedural periodic cotton for the moving shroud in the stair close-up.
Yarn passes alternate over and under at each crossing. Positions and layer
heights below are in millimetres. Seeded curls and runs break the repeat.
"""
import numpy as np
from numpy import sin,cos,pi,exp
from scipy.ndimage import gaussian_filter
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[2]
destination=root/'game/assets/nana'
rng=np.random.default_rng(177)
size=1536
span=331.
u,v=np.meshgrid(np.arange(size,dtype='f')/size,np.arange(size,dtype='f')/size)
def noise(scale):
    a=gaussian_filter(rng.standard_normal((size,size),dtype='f'),scale,mode='wrap')
    return a/a.std()
def sharp(d,s):return exp(-(d/s)**2)
# The warp and weft run at a slight bias, deflected at a few washed-out
# creases in both directions.
turn=sin(5*2*pi*u+2.2*sin(4*pi*v))
bend=sin((2*u+7*v)*2*pi+.53*cos(u*6*pi))
x=2*pi*(266*u+2*v)+2.1*turn+1.67*bend+.76*noise(37)+.29*noise((11,2.7))
y=2*pi*(254*v-u)-1.92*turn+1.22*bend+.81*noise(34)+.24*noise((2.2,13))
warp=np.abs(cos(x))**.64
weft=np.abs(cos(y))**.68
top=cos(x)*cos(y)
a=.126*warp+.051*top
b=.119*weft-.051*top
height=np.maximum(a,b)+.012*noise(.52)
# Broken thread line along a crease and a smaller secondary pinch.
wrinkle=np.zeros_like(u)
for i in range(62):
    ax,ay=rng.uniform(0,1,2)
    angle=rng.uniform(-1.17,1.17)+(.5*pi if i%4==0 else 0.)
    dx=(u-ax-np.rint(u-ax))*span;dy=(v-ay-np.rint(v-ay))*span
    length=rng.uniform(8,52)
    width=rng.uniform(.37,2.51)
    along=dx*sin(angle)+dy*cos(angle)
    across=dx*cos(angle)-dy*sin(angle)+width*(.41*sin(along/13)+.25*sin(along/4.86))
    d=across/width
    rib=(sharp(d-.69,1.39)-.83*sharp(d+1.12,1.69))*.51-.19*sharp(d+.02,.43)
    wrinkle+=.69*width*sharp(along,length)*rib
height+=wrinkle+.047*noise(4.2)+.167*noise(22)
def delta(a,axis):return (np.roll(a,-1,axis)-np.roll(a,1,axis))*(.5*size/span)
normal=np.stack([-delta(height,1),delta(height,0),np.ones_like(height)],2)
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
fuzz=.29*noise(.37)+.36*noise((10,.45))+.35*noise((.41,12))
thin=sharp(warp,.35)*sharp(weft,.35)
occluded=np.clip(gaussian_filter(height,1.15,mode='wrap')-height,-.023,.074)
value=238.4-208*occluded-31*thin+5.8*top+8.3*fuzz+2.7*noise(18)+1.48*noise(56)
rgb=np.uint8(np.clip(value,0,255));print(rgb.mean(),rgb.std())
Image.fromarray(rgb).convert('RGB').save(destination/'percale.webp',quality=92,method=5)
Image.fromarray(np.uint8((normal*.5+.5)*255)).save(destination/'percale-n.webp',quality=91,method=5)

