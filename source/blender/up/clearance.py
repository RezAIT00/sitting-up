"""Check triangular interpolation of the folded sweater against the quilt at its front ridge."""
from math import *
from pathlib import Path
from textwrap import dedent
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.interpolate import LinearNDInterpolator
root=Path(__file__).parent
l=(root/'lived.py').read_text(encoding='utf8')
r=(root/'round2.py').read_text(encoding='utf8')
exec(dedent(l[l.index('    def layer(u,v,k)'):l.index('    # Only the top and visible folded edges')]))
exec(dedent(r[r.index('    def drape(u,v)'):r.index("    surface('cardigan',drape")]))
def C01(t):return max(0,min(1,t))
# Project along a 45 degree horizontal/vertical vector. Distances in the
# projected direction are monotonically ordered through the two fabrics.
def interpolator(rows):
    x,y,z=np.asarray(rows).T
    return LinearNDInterpolator(np.stack([x-z,y],axis=1),x+z)
under=interpolator([layer(i/37,j/130,2) for i in range(38) for j in range(15,63)])
outer=interpolator([drape(i/56,j/37) for i in range(57) for j in range(38)])
m,n=np.meshgrid(np.linspace(1.53,1.99,220),np.linspace(1.527,1.863,151))
delta=(outer(m,n)-under(m,n))*1000/sqrt(2)
print('Worst signed clearance (mm)',np.nanmin(delta))
if np.nanmin(delta)<0:
    bad=delta<0
    for a,name in [(m,'X-Z'),(n,'Y')]:
        print(name,np.min(a[bad]),np.max(a[bad]))
    for q in np.linspace(1.6,1.99,16):
        mask=np.where(np.abs(m-q)<.014,delta,np.nan)
        ii=np.unravel_index(np.nanargmin(mask),mask.shape)
        print('%6.3f, %6.3f: %6.3f'%(m[ii],n[ii],mask[ii]))
    raise SystemExit(1)

