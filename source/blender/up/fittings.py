"""Map a dull copper-nickel fitting from the same wear fields as the brighter trim."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import OUT, write, resize, norm, N, C, T, col, scuffs, grunge
import numpy as np

n=512
def read(kind):
    return resize(OUT/('nickel_'+kind+'.jpg'),n,n,'RGB' if kind=='col' else 'L')
rough=read('rough')
oxide=C((235-read('metal'))/66)
lime=C((grunge(n)-.46)*2)
write('faucet',read('col')+col([35,41,48])+T(lime)*6-T(oxide)*col([12,14,8]))
write('faucet',46+.32*(rough-36)+lime*44+oxide*25,'rough')
write('faucet',137-oxide*67-lime*25,'metal')
norm('faucet',.015*N(n,103)+.003*N(n,n)+lime*.059-.07*scuffs(n,117),1)
n=128
v,u=np.mgrid[0:n,0:n].astype('float32')/n
axis=abs(v-.5)
mottle=grunge(n)
vein=8*np.cos((u-axis*.27)*90)
midrib=24*np.exp(-((axis/.043)**2))
age=C((.82*u+.13*mottle-.62)*5)
write('frond',col([128,152,71])+T(mottle*13+vein+midrib-axis*28)+T(age)*col([42,8,9]))
norm('frond',.018*vein+.019*midrib+.031*mottle,.63)

