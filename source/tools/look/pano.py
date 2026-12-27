# cuts a normal camera view out of a 360 degree photo: python -I pano.py in.jpg out.jpg yaw pitch fov
import sys,math,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
a,b,yaw,pit,fov=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]); im=Image.open(a).convert('RGB'); im.thumbnail((8192,4096)); s=np.asarray(im); H,W=s.shape[:2]
w,h=1280,720; f=w/2/math.tan(math.radians(fov)/2); x,y=np.meshgrid(np.arange(w)-w/2+.5,np.arange(h)-h/2+.5); d=np.stack([x,-y,np.full_like(x,f)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
p=math.radians(pit); q=math.radians(yaw); X,Y,Z=d[...,0],d[...,1]*math.cos(p)+d[...,2]*math.sin(p),d[...,2]*math.cos(p)-d[...,1]*math.sin(p); lon=np.arctan2(X,Z)+q; lat=np.arcsin(Y)
u=((lon/(2*math.pi)+.5)%1*W).astype(int)%W; v=((.5-lat/math.pi)*H).astype(int).clip(0,H-1); Image.fromarray(s[v,u]).save(b,quality=92)
