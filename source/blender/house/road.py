"""Salt, sand, frozen tyre ruts and muddy slush at both kerbs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from surfaces import *
rand(66354)
n=(1024,2048)
x,y=xy(n)
a=stan(g(scan('concrete_floor_worn_02',n)))
s=stan(g(scan('white_plaster_02',n)))
sand=fld(n,1)+fld(n,2)*.5
ice=.65*fld(n,6,3)+fld(n,22,5)+.5*fld(n,52,8)
ruts=0
traction=0
for i,(xx,w) in enumerate([(.162,.03),(.415,.033),(.622,.035),(.882,.033),(.206,.026),(.451,.028),(.567,.021),(.83,.025)]):
    u=x-xx-.008*np.sin(y*np.pi*2+int(i/2))-.003*np.sin(17*y+i)-.003*s-.004*ice
    tread=.55+.45*np.sin(183*y*np.pi+np.abs(u*231))
    core=sat((w-np.abs(u))*160+.63+.25*a+.15*sand)
    edge=np.exp(-((np.abs(u)-w)/.011)**2)
    ruts+=core*(.8+.2*tread)*(1 if i<4 else .49)
    traction+=edge*(1 if i<4 else .51)
shade=sat(.26+.1*ice-.12*a+.085*sand+.41*ruts-.24*traction)
dust=sat((sand-1.31)*2.+a*.42)*sat(.68-.28*ice)
tone=np.array([202,210,219])+rgb(shade)*np.array([-135,-136,-134])+rgb(a*8+19*traction+s*6)
tone+=rgb(dust)*np.array([27,8,-11])
rough=np.clip(126-ruts*72+18*a+ice*16+sand*10+dust*42,21,212)
setmaps('slush',tone,rough,s+.27*sand+ice*.74-4*ruts+2*traction,.193)
