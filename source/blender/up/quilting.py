"""Washed cotton and the folded pieced quilt, with separate creases, quilting and print."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
def washed():
    n=1024
    y,x=np.indices((n,n),dtype=F)
    raw=ph('rough_linen','Diffuse',n)
    yarn=(raw-raw.mean())/raw.std()
    age=grunge(n)
    print('Cutting relief',flush=True)
    # Periodic irregular ridges of crushed cloth with two soft valleys at each ridge.
    relief=N(n,19)*.52+.14*N(n,51)+.058*yarn
    for sz,num in [(1.0,128),(.46,192)]:
        for i in range(num):
            cx,cy=R.integers(0,n,2)
            span=rng.uniform(23,102)*sz
            width=rng.uniform(2.7,10.2)*sz
            t=rng.uniform(-pi,pi)
            p=np.arange(-int(2*span),int(2*span)+1)
            a,b=np.meshgrid(p,p,indexing='xy')
            s=(a*cos(t)+b*sin(t))/span
            k=(b*cos(t)-a*sin(t))/width+.57*np.sin(4*s+t)+.39*np.sin(7*s-1)
            z=(1-1.8*k*k)*np.exp(-s*s-k*k)*(.19+.043*width)*rng.uniform(-1,1)
            relief[np.ix_((p+cy)%n,(p+cx)%n)]+=z
    norm('washed',relief,1.19)
    yellow=C((N(n,6)-.79)*.43)
    write('washed',col((214,206,190))+T(age*8+yarn*7)-T(yellow)*col((5,11,19)))
    write('washed',195+age*8+yarn*12,'rough')
def pieces():
    n=2048
    y,x=np.indices((n,n),dtype=F)/n
    X=(x+.0011*grunge(n))*32;Y=(y+.0012*grunge(n))*32
    i=np.floor(X).astype('i')%32;j=np.floor(Y).astype('i')%32
    a=X%1;b=Y%1
    dx=np.where(i%4<2,a,1-a);dy=np.where(j%4<2,b,1-b)
    center_x=(i%4==1)|(i%4==2);center_y=(j%4==1)|(j%4==2)
    points=center_x^center_y
    main=(center_x&center_y)|(points&np.where(center_x,dy>dx,dx>dy))
    old=col([(135,51,41),(119,46,51),(101,49,48),(105,46,56),(147,60,46),(135,67,62),(155,80,79)])
    light=col([(216,197,167),(218,190,155),(210,174,148),(222,196,166),(198,169,132)])
    pieces=R.integers(0,72,(32,32))[j,i]
    colors=np.where(T(main),old[pieces%len(old)],light[pieces%len(light)])
    # Hand-cut print, a little out of register at each join.
    A=a*4+pieces*.435+Bend(X,Y);B=b*4+pieces*.323
    u=A-np.round(A);v=B-np.round(B)
    phi=np.arctan2(u,v)
    flower=C((.20+.052*np.cos(5*phi)-np.sqrt(u*u+v*v))*21)
    dot=C((.077-np.sqrt(u*u+v*v))*26)
    marks=np.where((pieces%4==0),C((np.cos(8*A+4*B)-.85)*12),flower*.79-dot)
    marks=np.where(pieces%4==2,C((np.cos(19*(a+b))+.6*np.cos(21*(b-a))-1.04)*4),marks)
    dye=marks*np.where(main,43,-39)
    selvage=np.minimum.reduce((a,b,1-a,1-b))
    seam=np.minimum(selvage,np.where(points,abs(dx-dy)*.707,1))
    down=np.exp(-(seam/.027)**2)
    thread=(np.sin(86*(X+Y))>.13)*np.exp(-((seam-.064)/.015)**2)
    seed=grunge(n)
    top=ph('rough_linen','Diffuse',n);yarn=(top-top.mean())/top.std()
    mound=.48*np.sin(pi*a)*np.sin(pi*b)-.72*down+.13*thread+seed*.23+.066*yarn
    write('patchwork',colors+T(seed*15+dye+7*yarn-10*down+thread*21))
    norm('patchwork',mound,1.36)
    im=Image.open(OUT/'patchwork_nor.png')
    im.resize((1024,1024),Image.Resampling.LANCZOS).save(OUT/'patchwork_detail.png')
def Bend(x,y):return .14*np.sin(3.8*x+2.4*y)
washed();pieces()
