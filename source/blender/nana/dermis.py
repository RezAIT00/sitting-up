"""Generate a skin micro-normal field in tangent space, no photographic data."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
rng=np.random.default_rng(19370608)
h,w=1536,2304
def noise(r):
    a=gaussian_filter(rng.standard_normal((h,w),dtype=np.float32),r,mode='wrap')
    return a/a.std()
x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
a=noise(1.13)
# Irregular criss-crossing folds interrupt the skin grain. Follicles sit in
# shallow individual depressions. A normal deviation of 0.05 is about 3 degrees.
u=x+noise(17)*4.4+a*.21
v=y+noise(11)*2.4+noise(2.1)*.28
s=.052*a+.021*noise(.55)+.046*noise(3.4)
for angle,scale,depth in [(.68,.82,.106),(2.17,1.16,.08),(.39,.46,.063)]:
    phase=(np.cos(angle)*u+np.sin(angle)*v)*scale+noise(5.2)*.77
    line=np.exp(-((1+np.sin(phase))/.16))
    s-=depth*line*np.clip(noise(11)+.48,0,1)
pores=rng.uniform(size=(h,w))<.024
s-=.61*gaussian_filter(pores.astype(np.float32),.69)
dy,dx=np.gradient(s)
n=np.stack([-dx,-dy,np.ones_like(dx)],2)
n/=np.linalg.norm(n,axis=2,keepdims=True)
out=Path(__file__).resolve().parents[2]/'game/assets/nana/dermis.webp'
Image.fromarray(np.uint8(np.rint(127.5*(1+n)))).save(out,quality=82,method=4)
print(out.name,out.stat().st_size)
