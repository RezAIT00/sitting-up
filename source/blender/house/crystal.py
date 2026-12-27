"""Windward rim frost on the old oval bevel glass. 1024 px coverage tile."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from utility import *
rand(644)
n=1024
x,y=xy(n);u=2*x-1;v=2*y-1
r=np.hypot(u,v);d=1-r
f=F(n);a=np.arctan2(v,u)
feather=F(n)
t=np.zeros((n,n),dtype='f')
for _ in range(1840):
    ang=rng.uniform(-np.pi,np.pi)
    x0=512+np.cos(ang)*rng.uniform(454,509)
    y0=512+np.sin(ang)*rng.uniform(449,512)
    aim=ang+np.pi+rng.uniform(-1.2,1.2)
    length=rng.uniform(10,86)*(1+.24*np.sin(ang))
    def crystal(x,y,dist,angle,depth):
        a=np.cos(angle);b=np.sin(angle)
        cv.line(t,(int(x),int(y)),(int(x+dist*a),int(y+dist*b)),float(rng.uniform(.25,.8)),1+depth//2,cv.LINE_AA)
        if depth==0:return
        for i in range(2,7):
            s=dist*i/8
            for sign in (-1,1):
                crystal(x+s*a,y+s*b,.4*(dist-s)*rng.uniform(.46,1.3),angle+sign*.79,0)
    crystal(x0,y0,length,aim,1)
cap=sat((.145+.023*f+.04*np.sin(a*9)+.065*v-d)*5.8)
veil=sat((.24-d+.065*feather)*3.6)
opacity=sat(.67*cap+.18*veil+.37*t+.045*f*cap)
save('rime_c.png',np.dstack(([186,198,208]+rgb(9*f+5*feather),opacity*223)))
norm('rime',t*.59+cap*.26+f*.13,.06)
