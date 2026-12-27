"""Transmission masks for flaky mica panes and the sooty firepot behind them."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from utility import *
rand(1422)
n=(512,256)
x,z=xy(n);f=F(n);q=F(n)
y=x+.049*np.sin(z*6.+.36*np.cos(x*8))*z+.013*f
fuel=0*x
for a,w,h in [(.17,.059,.38),(.36,.12,.69),(.53,.081,.405),(.677,.128,.841),(.798,.043,.31)]:
    mid=y-a+.035*np.sin(z*14+a*32)
    width=w*(1.-.92*z/h)
    fuel+=np.exp(-np.square(mid/(.01+np.maximum(.0,width))))*sat(1.16-z/h)
soot=sat(.55-.49*fuel-.72*np.exp(-z*3.65)+.14*q+.38*z+.06*f)
rime=sat(1.32-np.minimum.reduce([x,1-x,z,1-z])*10+.21*q)
plume=sat(.51*fuel+.11*f+np.exp(-z*3.6)-.23*rime)
hole=sat(.018+plume*.81+.17*(1-soot)+.05*x)
c=[96,34,12]+rgb(18*q+7*f)+rgb(sat(.95-soot))*[103,27,0]
save('lampblack_c.png',np.dstack((c,255*sat(.975-hole))))
save('lampblack_r.jpg',182+q*22)
norm('lampblack',.72*f+q*.52,.092)
# Freezer and enamelled machine skins, different from painted timber.
n=512
x,y=xy(n)
sm=stan(g(read('scans/Smear*Rough*',n)))
p=stan(g(scan('white_plaster_02',n)))
f=F(n)
setmaps('shellac',[206,201,179]+rgb(f*3+p*1.8+sm),73+sm*18+f*6,.18*sm+.27*p+.28*f,.099)
