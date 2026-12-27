"""Remove unused datablocks, preserving every visible object and original relative texture path."""
import bpy,os,sys,hashlib
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent;root=here.parents[1]
def fingerprint():
    h=hashlib.sha256()
    def add(v):h.update(str(v).encode())
    def data(seq,k,n,dtype):
        a=np.empty(len(seq)*n,dtype=dtype)
        seq.foreach_get(k,a);h.update(a.tobytes())
    for o in sorted(bpy.context.scene.objects,key=lambda x:x.name):
        add((o.name,o.type,o.parent.name if o.parent else None,tuple(o.matrix_world),sorted(o.items())))
        if o.type!='MESH':continue
        m=o.data
        data(m.vertices,'co',3,'f')
        data(m.loops,'vertex_index',1,'i')
        data(m.polygons,'material_index',1,'i')
        data(m.polygons,'loop_total',1,'i')
        data(m.polygons,'use_smooth',1,'?')
        for uv in m.uv_layers:data(uv.data,'uv',2,'f')
        for k in m.materials:
            add(k.name)
            if not k.node_tree:continue
            for n in k.node_tree.nodes:
                add((n.type,n.name))
                if n.type=='TEX_IMAGE':add(n.image.filepath)
                for v in n.inputs:
                    if not hasattr(v,'default_value'):continue
                    a=v.default_value
                    add(tuple(a) if hasattr(a,'__len__') else a)
    return h.hexdigest()
def verify():
    bad=[]
    for path in bpy.utils.blend_paths(absolute=False,packed=False,local=False):
        p=Path(bpy.path.abspath(path)).resolve()
        if not path.startswith('//') or not p.is_relative_to(root) or not p.exists():bad.append(p.name)
    assert not bad,bad
    assert not list(bpy.data.libraries),list(bpy.data.libraries)
for name in ('hall','kitchen','living'):
    path=here.parent/'publish'/(name+'.blend')
    stamp=path.stat().st_mtime_ns
    tmp=path.with_suffix('.portable.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    before=fingerprint()
    purged=bpy.data.orphans_purge(do_recursive=True)
    verify()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(tmp),load_ui=False)
    verify()
    assert before==fingerprint(),name
    assert stamp==path.stat().st_mtime_ns
    if '--apply' in sys.argv:os.replace(tmp,path)
    print(name,len(bpy.context.scene.objects),'objects, removed',purged,'unused data, visual fingerprint matched',before[:14],flush=True)

