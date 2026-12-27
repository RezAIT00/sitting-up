"""Bright dots in a finished light map: hot.py <room> <layer>. Prints how many texels stand out of their surroundings and saves an enlarged piece."""
import sys,zlib,struct,numpy as np,bch
from scipy import ndimage as ndi
from PIL import Image
R=(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/')+'/game/assets/rooms/'); r,l=sys.argv[1:3]; b=open(R+f'{r}_{l}.bch','rb').read(); m,f,w,h,mips,sc=struct.unpack('<4s4If',b[:24]); raw=np.frombuffer(zlib.decompress(b[32:]),'u1')[:w*h].reshape(-1,16)
a=np.asarray(bch.dec6(raw,w,h),'f4').reshape(h,w,3)*sc; y=a@np.array([.2126,.7152,.0722],'f4'); med=ndi.median_filter(y,7); top=np.percentile(y,99.9)
hot=(y>3*med+.01*top); lb,n=ndi.label(hot); s=ndi.sum(hot,lb,range(1,n+1)) if n else np.zeros(1); pk=ndi.maximum_position(y,lb,range(1,n+1)) if n else []
print(r,l,'spots',n,'size 5/50/95 %',np.percentile(s,[5,50,95]),'values',np.percentile(y[hot],[5,50,95]).round(3) if n else '-','around',np.median(med[hot]).round(4) if n else '-')
o=np.argsort([-y[p]/(med[p]+1e-5) for p in pk])[:8]; T=[]
for i in o:
    q=pk[i]; y0,x0=min(max(q[0]-16,0),h-32),min(max(q[1]-16,0),w-32); c=a[y0:y0+32,x0:x0+32]; T.append(np.clip((c/(y[q]+1e-9))**.45,0,1)); print('  at',q,'value',y[q].round(3),'around',med[q].round(5),'size',int(s[i]))
if T: Image.fromarray((np.concatenate([np.concatenate(T[:4],1),np.concatenate(T[4:8],1)],0) if len(T)==8 else np.concatenate(T,1)*1).__mul__(255).astype('u1')).resize((1024,512 if len(T)==8 else 256),0).save((__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/')+'/review/LIGHT/hot.png'))
