"""Measure the four-layer delivery size before choosing a WebP quality."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from farpack import *
src=Image.open(DST/'far_night.webp')
for q in (81,74,64,56):
    b=io.BytesIO();src.save(b,format='WEBP',quality=q,alpha_quality=100,method=4,exact=True)
    d=b.getvalue()
    k=d.index(b'ALPH')
    a=int.from_bytes(d[k+4:k+8],'little')
    print('Approx',q,'RGBA',len(d),'RGB',len(d)-a,'alpha',a,flush=True)
