"""Wool camp blanket and non-repeating woven rug for the sewing room."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
n=1024
y,x=np.indices((n,n),dtype=F)/n
raw=N(n,n)
dye=N(n,27)*.5+N(n,12)*.34
s=y+.00046*raw+.00069*dye
loom=(np.sin(429*pi*x+raw*.2)*np.sin(463*pi*y+.39*raw))
base=col((157,163,148))+T(dye*9+raw*8+loom*7)
for offset,width,hue in [(.101,.014,(81,94,104)),(.123,.002,(58,64,72)),(.135,.004,(105,45,33)),(.158,.008,(211,202,169)),(.172,.005,(211,202,169)),(.883,.004,(86,86,74)),(.921,.015,(125,60,46)),(.939,.002,(125,60,46)),(.983,.017,(190,168,134))]:
    base+=T(C((width-abs(s-offset))*570+.43))*(col(hue)-col((157,163,148)))
pad=.006*N(n,48)
write('camp',base+T(pad*11))
norm('camp',raw*.13+loom*.20+dye*.23,.93)
x=x-.5;y=y-.5
border=np.maximum(abs(x),abs(y))
a=(x+N(n,26)*.0012+raw*.00086)*9
b=(y+N(n,26)*.0014+raw*.00079)*14
step=np.round(a*9)/9;riser=np.round(b*9)/9
diagonal=abs(step-np.round(step))+abs(riser-np.round(riser))
pattern=np.choose(np.minimum((diagonal*4.55).astype('i'),4),[2,0,1,0,3])
edge=border>.416
pattern[edge]=np.where(np.cos(76*pi*border[edge])>0,1,0)
rim=(np.abs(border-.391)<.009)|(np.abs(border-.482)<.004)
pattern[rim]=4
weft=np.sin(tau*y*343+raw*.53)
age=C(np.exp(-((x+.09)**2/.045+(y-.049)**2/.12))*.74+.09*dye)
color=col([(109,67,45),(157,122,86),(142,128,92),(68,73,73),(69,48,43)])[pattern]
write('kilim',color*(1-.37*T(age))+T(age)*col((62,53,43))+T(dye*8+weft*12+raw*11))
norm('kilim',raw*.18+weft*.33+N(n,82)*.13,.85)
