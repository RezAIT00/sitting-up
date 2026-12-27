"""Check the shipped meshes. Units are mm. Samples include all triangle midpoints and centroids."""
import numpy as np,gzip,struct
b=gzip.decompress(open('game/assets/nana/grips.bin','rb').read());n,k,count,v=struct.unpack_from('<4I',b)
tri=np.frombuffer(b,dtype='<u2',count=k,offset=16).reshape(-1,3)
o=16+2*k
for _ in range(count):
 name=b[o:o+12].decode().strip('\0')
 a=np.frombuffer(b,dtype='<i2',count=n*11,offset=o+64).reshape(-1,11);q=a[:,:3]*.01
 o+=n*22+64
 if name not in ['penny','card','phone','torch','knob','knob_glass','press','frame']:continue
 pts=np.concatenate([q,q[tri].mean(1),q[tri[:,[0,1]]].mean(1),q[tri[:,[1,2]]].mean(1),q[tri[:,[0,2]]].mean(1)])
 x,y,z=pts.T
 if name=='penny':
  for s in [1,-1]:
   r=np.hypot(x,y);dist=np.hypot(np.maximum(0,r-9.525),np.maximum(0,np.abs(z)-.775));m=(s*y>0)
   assert 0.015<dist[m].min()<.12
   print(name,s,dist[m].min(),pts[m][dist[m].argmin()].round(2), 'closest projected',r[m].min())
 elif name in ['phone','card']:
  w,h,t=(105,70,.35) if name=='card' else (36,75,4.36)
  m=(abs(x)<w)&(abs(y)<h)
  inside=m&(abs(z)<t)
  assert not inside.any()
  assert 0<np.abs(z[m]).min()-t<.36
  print(name,'crossings',inside.sum(),'extrema',pts[inside].min(0).round(1) if inside.any() else '', pts[inside].max(0).round(1) if inside.any() else '')
  m=m&(z>0)
  print('front',pts[m].min(0).round(1),pts[m].max(0).round(1))
 elif name=='press':
  m=np.hypot(x,y)<10
  print(name,pts[m].min(0).round(1),pts[m].max(0).round(1))
 elif name in ('knob','knob_glass'):
  brass=[(27,11),(30,15),(33,20),(37,24),(43,27),(50,27),(57,24),(62,17),(64,13),(66,12),(67,6)]
  glass=[(27,12),(30,16),(34,22),(41,30),(54,31),(61,27),(64,21),(65,17),(66,3)]
  depth,radius=np.array(glass if name=='knob_glass' else brass).T
  m=(z+46>=depth.min())&(z+46<=depth.max())
  d=np.hypot(x,y)[m]-np.interp(z[m]+46,depth,radius)
  print(name,'clearance mm', d.min(),'crossings',(d<0).sum(),pts[m][d.argmin()])
  assert 0<d.min()<.65
 elif name=='frame':
  d=abs(z[(x<0)&(y<72)&(y>-133)])
  print('frame front and back minimum',d.min())
  assert d.min()>10.50
 else:
  for lo,hi,rad in [(-55,55,17.6),(-46.55,-45.45,18.4),(-74,-47.5,lambda z:18+(-47.5-z)*8/29),(-95,-74,27.4),(60,76,19.3)]:
   m=(z>=lo)&(z<=hi)
   if m.sum():
    d=np.hypot(x,y)[m]-(rad(z[m]) if callable(rad) else rad)
    assert d.min()>0
    print('torch',lo,hi,d.min(),(d<0).sum(),pts[m][d.argmin()])
  m=(abs(x)<6)&(abs(z+53)<9)&(y<21.6)&(y>16)
  assert not m.any()
  print('slide crossings',m.sum())
