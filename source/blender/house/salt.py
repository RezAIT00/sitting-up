"""The dog is gone, the salt in the kitchen entrance is not."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from utility import *
from math import sin,cos
rand(518)
n=(1024,2048)
x,y=xy(n);x=4.7+2.25*x;y=6.74+3.21*y
f=F(n);m=F(n)
pools=0*x;trails=0*x
for i,(u,v,w,h) in enumerate([(6.69,7.385,.242,.269),(6.64,8.23,.243,.343),(6.51,7.454,.194,.154),(6.49,8.138,.198,.144),(6.327,8.18,.071,.082),(5.862,9.855,.401,.139)]):
    d=np.hypot((x-u)/w,(y-v)/h)+.09*f+.059*m
    pools=np.maximum(pools,sat((1.01-d)*11))
    trails=np.maximum(trails,np.exp(-abs(1.22-d)*7)*sat(f*.65+.12))
for j in range(5):
    u=5.79+.14*(j%2)+.086*j;v=9.632-.302*j
    a=(-.43 if j%2 else -.12)+.38*sin(j)
    X=(x-u)*cos(a)+(y-v)*sin(a);Y=(y-v)*cos(a)-(x-u)*sin(a)
    d=np.hypot(X/(.052-.01*np.sin(Y*26)),Y/.139)+f*.076
    pattern=sat((.38-np.cos(229*Y+np.abs(X)*81))*2.76)
    pattern*=sat(abs(Y+.052)*122-1.21)
    trails=np.maximum(trails,np.exp(-abs(d-1.05)*6)*sat(.38+f*.77))
    pools=np.maximum(pools,sat((1-d)*19)*sat(.62+m*.33)*pattern*(1-.09*j))
a=sat(pools*.56+trails*.6)
c=blend([43,37,34]+rgb(m*7),[219,218,202]+rgb(m*16),sat(trails*1.81))
save('thaw_c.png',np.dstack((c,255*a)))
save('thaw_r.jpg',rs(45+14*f+123*trails+28*(1-pools),512))
norm('thaw',rs(.14*f+pools*1.7+trails,512),.135)
# Scan from a sleeve worn to a sheen. The thin salt crust follows the welt.
n=512
x,y=xy(n)
f=F(n);edge=np.exp(-abs(y-.13-.043*f)*31)
setmaps('rubber',[49,46,42]+rgb(4*f+edge*75+22*sat(.14-y+.17*f)),82+18*f+edge*88,f,.059)
for m,k,c in [('melton','coat',[67,78,87]),('loden','coat',[90,91,62]),('fawn','knit',[141,103,71]),('cran','coat',[115,51,47]),('wheat','knit',[164,146,104])]:
    def pic(s):
        a=rs(cv.imread(str(HERE.parent/'down'/'tex'/(k+s)))[:,:,::-1],512).astype('f')
        return a
    a=stan(g(pic('.jpg')))
    setmaps('yarn_'+m,c+rgb(9*a+3*f),g(pic('_r.jpg'))*.33+143+f*6)
    save('yarn_'+k+'_n.png',pic('_n.png'))
