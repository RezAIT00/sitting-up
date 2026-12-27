"""Bake the small CC0 assets to a portable cache for a geometry-only rebuild."""
import bpy, os, numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
srcdir=Path(os.environ['SITTING_UP_CC0'])/'ph'
def store(name,obj,ratio=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(next((srcdir/name).glob('*.blend'))),link=False) as (src,dst):
        dst.objects=[obj]
    o=dst.objects[0]
    mesh=o.data
    if ratio<1:
        bpy.context.collection.objects.link(o)
        dec=o.modifiers.new('Small prop','DECIMATE')
        dec.ratio=ratio
        dec.use_collapse_triangulate=True
        deps=bpy.context.evaluated_depsgraph_get()
        mesh=bpy.data.meshes.new_from_object(o.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
    out[obj+'_positions']=np.array([v.co[:] for v in mesh.vertices],dtype='f')
    out[obj+'_sizes']=np.array([p.loop_total for p in mesh.polygons],dtype='i')
    out[obj+'_faces']=np.array([l.vertex_index for l in mesh.loops],dtype='i')
    out[obj+'_uv']=np.array([l.uv[:] for l in mesh.uv_layers.active.data],dtype='f')
    print(name,obj,len(mesh.polygons),'faces')
out={}
for side in 'lr':
    store('rubber_boots','rubber_boots_dirty_'+side+'_LOD1')
store('food_apple_01','food_apple_01',.216)
store('wooden_spoon','wooden_spoon',.235)
store('throw_pillows_01','throw_pillows_01_pillow02',.35)
store('ceramic_vase_02','ceramic_vase_02')
np.savez_compressed(here/'scans.npz',**out)

