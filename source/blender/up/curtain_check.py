"""Test the scripted shower hanging at rest and during the 5 cm scripted sway."""
from pathlib import Path
import ast, math
from math import *
root=ast.parse((Path(__file__).parent/'build.py').read_text(encoding='utf8'))
bath=next(node for node in root.body if getattr(node,'name','')=='bath')
functions=[n for n in bath.body if getattr(n,'name','') in {'rail','hanging'}]
exec(compile(ast.Module(functions,[]),'build.py','exec'))
grid=[[hanging(i/176,j/53) for i in range(177)] for j in range(54)]
step_y=min(r[i+1][1]-r[i][1] for r in grid for i in range(176))
step_z=min(grid[j+1][i][2]-grid[j][i][2] for j in range(53) for i in range(177))
assert step_y>0 and step_z>0, (step_y,step_z)
print('Monotonic grid, smallest spacings %.1f and %.1f mm'%(step_y*1000,step_z*1000))
# Closest distance in x between a triangle and the largest horizontal section of the rim.
def margin(point):
    x,y,z=point
    p=2/.58
    # The bowl narrows towards the claw feet. Test each strip against the largest radius over its height.
    r=min(.396,.396-.234*max(0,.455-z))
    lip=6.55-r*(1-min(1,abs((y-8.05)/(r*2.13)))**p)**(1/p)
    return lip-x
samples=[tuple(sum(a*c for a,c in zip(coords,w)) for coords in zip(*tri))
    for r,s in zip(grid,grid[1:]) for i in range(176) if r[i][2]<.61
    for tri in [(r[i],r[i+1],s[i+1]),(r[i],s[i+1],s[i])]
    for w in ((1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(.5,0,.5),(0,.5,.5))]
sway=max(.05*sin(22*t/1000)*(1-t/1000) for t in range(1001))
clearance=min(margin(p) for p in samples)
assert clearance>sway+.0025, clearance
print('Tub clearance in mm at rest %.1f and at full sway %.1f'%(clearance*1000,1000*(clearance-sway)))

