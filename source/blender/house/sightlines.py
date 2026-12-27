"""Find unobstructed views of the snowy path from a standing player's eye."""
from pathlib import Path
import sys,json,itertools
from collections import Counter
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from winterphoto import *
loadscene('outside')
loadscene('nana')
loadscene('shell',lambda n:n.startswith(('st_nana','dy_nana_s','st_outside')))
sc.view_layers[0].update()
graph=bpy.context.evaluated_depsgraph_get()
stepvals=(HERE/'drifts.py').read_text(encoding='utf-8-sig').split('path=np.array(')[1].split(')\nsteps=')[0]
import ast
path=ast.literal_eval(stepvals)
def visible(P,T):
    p=Vector(P);d=Vector(T)-p;m=d.length;d.normalize()
    for j in range(18):
        hit,q,n,k,o,x=sc.ray_cast(graph,p,d,distance=m)
        if not hit:return 'open'
        if o.name=='st_outside_drifts':return 'yard' if (q-Vector(T)).length>.22 else 'open'
        mat=o.data.materials[o.data.polygons[k].material_index].name
        if any(t in mat for t in ('glass','ice_decal','_frost','_decal','sleet','_plastic')):
            m-=(q-p).length+.00025;p=q+.00025*d;continue
        return o.name
    return 'blocked'
def survey(p):
    hits=[visible(p,(x,y,-.258)) for x,y in path[8:]]
    return [hits.count('open'),p,[i+8 for i,h in enumerate(hits) if h=='open'],dict(Counter(hits))]
ans=[]
for z in (4.57,4.39,4.169):
    for y in (.31,.396,.51,.633,.76,.852,.942):
        for x in (1.38,1.49,1.62,1.76,1.88,2.01,2.13,2.21,2.32,2.41,2.56,2.65):
            ans.append(survey((x,y,z)))
for z in (4.57,4.39,4.169):
    print('BEST',z,sorted([a for a in ans if a[1][2]==z and a[1][1]>.49],reverse=True)[:2],flush=True)
print('NEAR',survey((2.215,.318,4.57)),flush=True)
(REVIEW/'sightlines.json').write_text(json.dumps(sorted(ans,reverse=True),indent=1))
