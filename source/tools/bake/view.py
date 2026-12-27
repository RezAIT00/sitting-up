"""EXR/npy -> PNG for my eyes. python view.py out.png [ev] a.exr b.exr ..."""
import sys, numpy as np, OpenEXR; from PIL import Image
out,ev=sys.argv[1],float(sys.argv[2]); ims=[]
for f in sys.argv[3:]:
    a=np.load(f)[...,:3].astype('f4')[::-1] if f.endswith('npy') else OpenEXR.File(f).channels(); 
    if isinstance(a,dict): a=(a.get('RGB') or a.get('RGBA')).pixels[...,:3].astype('f4')
    a=np.clip(a*2**ev,0,1); a=np.where(a<.0031308,a*12.92,1.055*a**(1/2.4)-.055); ims.append(Image.fromarray((a*255+.5).astype('u1')))
W=sum(i.width for i in ims); im=Image.new('RGB',(W,max(i.height for i in ims))); x=0
for i in ims: im.paste(i,(x,0)); x+=i.width
im.save(out)
