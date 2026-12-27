"""Source maps for a thin pair of stockings and the basin's overflow deposit."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from surfaces import *
n=512
Y,X=np.mgrid[:n,:n].astype(F)
D=(X-260+7*np.sin(Y*.036)+13*N(n,6)+.064*Y+2*N(n,112))
deposit=(.17*np.exp(-(D/45)**2)+.59*np.exp(-(D/11)**2)+.33*np.exp(-((D-28)/5)**2))*C((Y-18)/95)*C((504-Y)/223)
deposit+=.35*np.exp(-((D-7)/44)**2-((Y-111)/24)**2)
effect=C(deposit*(1+.346*N(n,31)+.29*N(n,422)))
color=col((139,63,29))+T(11*N(n,51)+20*N(n,221))
write('oxide',np.dstack([color,225*effect]),png=True)
knit=ph('crepe_georgette','Diffuse',n);knit=(knit-knit.mean())/knit.std()
grain=knit*5+N(n,96)*3+4*cos(0)*np.sin(X*1.36)*np.cos(Y*1.16)
write('hosiery',col((180,147,122))+T(grain))
norm('hosiery',grain,.024)

