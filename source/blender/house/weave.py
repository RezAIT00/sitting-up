"""Red, cream and charcoal twill for Dolores' scarf. 29 cm tile."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from utility import *
rand(881)
n=512
x,y=xy(n)
f=F(n)
def band(t):
    q=np.abs(((t*2+.5)%1)-.5)
    a=np.where(q<.077,0,np.where(q<.198,1,np.where(q<.332,2,np.where(q<.356,3,np.where(q<.389,2,np.where(q<.423,3,1))))))
    return np.array([[46,42,37],[152,47,36],[199,172,130],[48,57,55]],'f')[a]
# The warp floats over two picks. The weft floats over the next two.
X=x+.0011*f;Y=y+.0016*fld(n,67)
over=sat(np.cos(2*np.pi*(X+Y)*67)*2.7+.5)
knit=cv.imread(str(HERE.parent/'down'/'tex'/'coat.jpg'))
p=stan(g(rs(knit,n)))
c=blend(band(X),band(Y),over*.8+.1)+rgb(p*10+f*6+4*over)
setmaps('tartan',c,177+p*11+f*6,p+.38*over,.22)
