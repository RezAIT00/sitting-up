"""Measure clearances on both sides of the cord. The upper ends sit inside their sockets."""
import bpy,os
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[2]
path=root/('review/DOWN/work/try' if os.getenv('DOWN_TRIAL') else 'blender/publish')/'kitchen.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
def tree(name):
    o=bpy.data.objects[name];m=o.data
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
line=tree('dy_phone_cord')
for key in ['ac_machine','ac_phone','dy_receiver']:
    hits=line.overlap(tree(key))
    ob=bpy.data.objects['dy_phone_cord']
    print(key,'contact faces',len(hits),flush=True)
    if hits:
        contacts=[ob.matrix_world@ob.data.polygons[a].center for a,b in hits]
        print([(round(min(v[i] for v in contacts),3),round(max(v[i] for v in contacts),3)) for i in range(3)],flush=True)
    if key=='ac_machine' and hits:raise AssertionError('Wire crosses the machine')
