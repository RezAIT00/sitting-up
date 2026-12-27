"""Compare a private Cycles build with the published room before the final bake."""
import bpy,numpy as np,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[2]
def state(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    result={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        data=o.data
        pos=np.empty((len(data.vertices),3),'f')
        data.vertices.foreach_get('co',pos.ravel())
        mat=Counter()
        for f in data.polygons:mat[data.materials[f.material_index].name]+=len(f.vertices)-2
        uv=np.empty((len(data.loops),2),'f')
        data.uv_layers[0].data.foreach_get('uv',uv.ravel())
        result[o.name]=(pos,uv,mat,np.asarray(o.matrix_world))
    return result
for r in sys.argv[sys.argv.index('--')+1:]:
    name=r+'.blend'
    src=state(root/'blender'/'publish'/name)
    dst=state(root/'review'/'DOWN'/'work'/'try'/name)
    assert set(dst)==set(src)
    for id in dst:
        old,a,m,m0=src[id]
        new,b,n,m1=dst[id]
        assert np.array_equal(m0,m1),id
        assert np.isfinite(new).all() and np.isfinite(b).all()
        if not np.array_equal(old,new) or m!=n or not np.array_equal(a,b):
            count=sum(n.values())-sum(m.values())
            print(r,id,'change',count,'triangles',n.most_common(3),'pos',not np.array_equal(old,new),'uv',not np.array_equal(a,b),flush=True)
            if id=='dy_chair_1':raise AssertionError('Changed chair collider or its cardigan')
    print(r,'all pivots agree')

