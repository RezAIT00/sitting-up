"""crop.py out.png scale  file.exr:x0,y0,x1,y1[:ev] ...   enlarged pieces (fractions 0..1) with the game's curve"""
import sys,numpy as np; from PIL import Image; from pic import load,develop
out,k=sys.argv[1],float(sys.argv[2]); I=[]
for q in sys.argv[3:]:
    f,b,*e=q.rsplit(':',2) if q.count(':')>=2 and q.rsplit(':',1)[1].replace('.','').replace('-','').isdigit() else q.rsplit(':',1); a=load(f); p,_=develop(a,float(e[0]) if e else None,False); h,w=a.shape[:2]; x0,y0,x1,y1=[float(v) for v in b.split(',')]
    p=p[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; i=Image.fromarray((np.clip(p,0,1)*255).astype('u1')); I.append(i.resize((int(i.width*k),int(i.height*k)),3))
s=Image.new('RGB',(sum(i.width for i in I)+6*len(I),max(i.height for i in I))); x=0
for i in I: s.paste(i,(x,0)); x+=i.width+6
s.save(out)
