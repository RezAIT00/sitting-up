"""Use the yarn and loop fields already woven by surfaces.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
n=512
def yarn(name):
    p=resize(OUT/(name+'_col.jpg'),n,n)
    return (p-p.mean())/max(p.std(),1)
w=yarn('wool')
m=grunge(n)
write('widow',col((23,24,32))+T(3.5*w+2*m+1.3*N(n,92)))
norm('widow',w+.2*m,.21)
write('widow',246+3*w+4*m,'rough')
w=yarn('waffle')
wear=C(grunge(n)*.91+.21)+.1*C(N(n,76))
nap=w*(1-.72*wear)+.15*N(n,n)
write('bunny',col((190,174,141))+T(14*nap+6*m)-T(wear)*col((53,60,57)))
norm('bunny',nap,.164)

