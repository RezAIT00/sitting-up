"""Filter roughness and normals to their projected size at the nearest player position."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from surfaces import *
for k,f in [('slush',2),('bare',2),('arrival',2),('frozenboard',2),('maple',2),('glaze',4),('slateboard',2),('brushmat',2),('crust',2)]:
    a=cv.imread(str(dst/(k+'_n.png')),cv.IMREAD_COLOR)[:,:,::-1].astype('f')/127.5-1.
    size=(a.shape[1]//f,a.shape[0]//f)
    b=rs(a,size)
    b[:,:,:2]*=1.53 if f==2 else 2.
    b/=np.maximum(1.e-6,np.linalg.norm(b,axis=2,keepdims=True))
    save(k+'_n_web.png',(1+b)*127.5)
    t=cv.imread(str(dst/(k+'_r.jpg')),cv.IMREAD_GRAYSCALE)
    save(k+'_r_web.jpg',rs(t,size))
    print(k,size,flush=True)
rand(790)
n=512;x,y=xy(n)
t=fld(n,29,1.65)*3+fld(n,6,2.7)*1.3+fld(n,57,1.48)*1.7
h=(y-.5)*15
save('maple_m.png',np.dstack((128+t+h*.78,128+t+h,128+t+h*1.52,128+t*1.28-h)))
