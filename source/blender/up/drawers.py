"""Wood from surfaces.py with worn shellac and a few deeper nicks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
n=1024
grain=resize(OUT/'burl_col.jpg',n,n,'RGB')
rough=resize(OUT/'burl_rough.jpg',n,n)
early=scuffs(n,49)
# Keep the old cuts faintly visible below the newer coat of shellac.
grain-=T(early)*col((51,45,35))
rough-=early*46
scrape=Image.new('L',(n,n),0)
pen=ImageDraw.Draw(scrape)
for j in range(57):
    x,y=rng.uniform(0,n),rng.uniform(0,n)
    # Fingernails leave short crescent ridges. A few longer gouges have a
    # dark end where the point dug in, then taper down to a thin white line.
    radius=rng.uniform(6,103)
    a=rng.uniform(-pi,pi)
    turn=rng.uniform(.09,.59)
    if j%9==2:radius*=5
    for k in range(15):
        u=k/15
        path=[(x+radius*cos(a+v*turn),y+radius*sin(a+v*turn)) for v in (u,u+1/15)]
        pen.line(path,int((sin(.12+2.92*u)**.63)*rng.randint(68,196)),2 if k<3 and j%5==0 else 1)
cut=gaussian_filter(np.asarray(scrape,F)/255,.31)
grain+=T(cut)*col((64,51,32))-T(np.roll(cut,1,axis=1))*col((29,23,15))
write('shellac',grain)
write('shellac',rough+cut*62,'rough')
base=resize(OUT/'burl_detail.png',n,n,'RGB')
y,x=np.gradient(cut)
base[:,:,0]+=19*x;base[:,:,1]-=19*y
write('shellac',base,'nor',True)

