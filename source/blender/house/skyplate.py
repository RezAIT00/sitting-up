"""Decode the game sprites to linear light for the Cycles camera wall."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from farpack import *
def plate(kind):
    def layer(name):
        if 'raw' in args:
            c,a,_=hazed(name)
            return c,a
        meta=json.loads((SRC/(name+'_stats.json')).read_text())
        p=np.asarray(Image.open(SRC/('far_'+name+'.webp')).convert('RGBA'),'f')/255
        return np.power(p[:,:,:3],2.2)*meta['scale']/GAINS[name],p[:,:,3]
    c,a=layer(kind)
    h,w=a.shape
    if kind=='dawn':
        b,t=layer('gold');c+=b*.5;a=np.maximum(a,t)
        del b,t
        if 'raw' not in args and json.loads((SRC/'dawn_stats.json').read_text()).get('alpha')=='night':
            a=np.asarray(Image.open(SRC/'far_night.webp').getchannel('A'),'f')/255.
    c+=horizon(kind,h)*(1-a[:,:,None])
    f=OpenEXR.OutputFile(str(SRC/('proof_'+kind+'.exr')),OpenEXR.Header(w,h))
    f.writePixels({k:np.ascontiguousarray(c[:,:,i]).tobytes() for i,k in enumerate('RGB')})
    f.close()
    print(kind,w,h,flush=True)
if __name__=='__main__':
    for name in args:
        if name in ('night','dawn'):plate(name)
