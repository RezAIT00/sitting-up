"""Small creases in rolled kitchen foil. Lighting is added by the renderer."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
n=1024
x,y=np.meshgrid(np.arange(n)/n,np.arange(n)/n)
low=field(7)
grain=field(65,339)
x=x+.0015*field(18)+.00022*grain
y=y+.0031*field(19)+.00022*grain
h=.004*grain+.025*low
# Broad planes with a kink between them. A few narrow ridges start at the
# folded ends, fade out and intersect another crease in the middle.
for nlines,shape,amp in [(30,1,.066),(38,.36,.043),(62,.14,.016)]:
    for i in range(nlines):
        a=rng.uniform(-pi,pi)
        u=x-rng.uniform(0.,1.)
        v=y-rng.uniform(0.,1.)
        d=(u*sin(a)+v*cos(a)*.64)/rng.uniform(.0014,.0095)
        l=(u*cos(a)-v*sin(a)*.64)/shape
        h+=rng.uniform(-amp,amp)*np.exp(-abs(d))*np.exp(-5*l*l)
h+=.031*abs(field(18,11)+.18*field(29,23))
normal('tinfoil',h,8.2)
write('tinfoil',rgb((216,217,217),1+.009*grain+.007*low))
write('tinfoil_r',33+6*field(21)+3*grain)
