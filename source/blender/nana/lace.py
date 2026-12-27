"""A scalloped eyelet tape for the two free hems, generated as separate cut-work."""
import numpy as np
from pathlib import Path
from PIL import Image
d=Path(__file__).resolve().parents[2]/'game/assets/nana'
h,w=192,384
y,x=np.mgrid[0:h,0:w]
x=x/w;y=y/h;t=(x*3)%1-.5
edge=.77+.19*np.cos(t*np.pi)**2+.025*np.cos(54*np.pi*x)
weave=4*np.sin(x*77*np.pi*2)+5*np.sin(y*44*np.pi*2)+3*np.sin(y*83*np.pi*2)
k=218+weave+np.random.default_rng(199).normal(0,5,(h,w))
for r in [.093,.27,.34]:k-=31*np.exp(-((y-r)/.015)**2)
k+=19*np.sin(56*x*np.pi)*np.exp(-((y-.18)/.034)**2)
alpha=(y<edge)
for a in np.arange(6)*np.pi/3:
    dx=t-.19*np.cos(a);dy=y-.61-.145*np.sin(a)
    q=((dx*np.cos(a)+dy*np.sin(a))/.104)**2+((dy*np.cos(a)-dx*np.sin(a))/.043)**2
    alpha&=q>1
    k+=22*np.exp(-((q-1.3)/.6)**2)
alpha&=((t/.051)**2+((y-.61)/.041)**2>1)
k-=23*np.exp(-((y-edge+.038)/.014)**2)
Image.fromarray(np.uint8(np.stack([k,k-6,k-19,alpha*255],axis=-1).clip(0,255))).save(d/'eyelet.webp',quality=94)
