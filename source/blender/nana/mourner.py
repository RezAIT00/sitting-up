"""Reflected player. Modified MHR LOD1 from Meta under Apache 2.0."""
from opal_rig import V,T,ROOT,np
import struct
v=V*1.106
f=T[((v[T,1]>1.475)&(abs(v[T,0])<.097)).all(axis=1)]
idx,remap=np.unique(f,return_inverse=True)
v=v[idx].copy()
v-=(0.,1.644,.038)
x,y,z=v.T
x*=.985
gauss=lambda x,c,w:np.exp(-((x-c)/w)**2)
# Stubble, temple, brow, lashes and lips are intentionally low in contrast.
eye=gauss(abs(x),.032,.021)*gauss(y,.001,.011)
brow=gauss(abs(x),.035,.025)*gauss(y,.014-.1*abs(x),.005)
beard=1/(1+np.exp(((y+.056-.37*abs(x))/.006).clip(-60,60)))
crease=gauss(y,-.074,.0034)*gauss(x,0,.022)
hair=1/(1+np.exp(-((y-.042+.23*abs(x)+.002*np.sin(460*x))/.003).clip(-60,60)))
shade=.142+.52/(1+np.exp(-(x-.009)/.013))
shade*=.29+.71*gauss(y,-.038,.06)
shade*=(1-.84*eye)*(1-.83*brow)*(1-.54*beard)*(1-.64*crease)*(1-.94*hair)
shade*=.73+.27*gauss(z,.074,.05)
shade*=.8+.2*gauss(x,.005,.046)
rgb=shade[:,None]*np.array([.432,.254,.174])[None,:]
out=ROOT/'game/assets/nana/mourner.bin'
out.write_bytes(struct.pack('<II',len(idx),f.size)+np.rint(v*1e5).astype('<i2').tobytes()+remap.astype('<u2').tobytes()+np.round(np.minimum(1,rgb)*255).astype('u1').tobytes())
print(len(idx),f.shape,out.stat().st_size)
