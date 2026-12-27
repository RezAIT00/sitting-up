"""Non-tiling privacy glass on the hall side of the two door lights.
The other side still gets the other room's light. The sash, panes, decal,
mesh, hinges, lighting UVs, room boundaries and occlusion do not move.
"""
from pathlib import Path
import sys,os
HERE=Path(__file__).resolve().parent
PANES={'hall':('dy_front','iris',.475,1.4895,-.54116,.784845),
       'landing':('dy_bath','reed',.375,1.4715,.464,.879)}

def paths(plate):
    return {'col':str(HERE/'maps'/(plate+'_c.jpg')),
            'rgh':str(HERE/'maps'/(plate+'_r.jpg')),
            'nrm':str(HERE/'maps'/(plate+'_n.png'))}

def fit(o):
    sys.path.insert(0,str(HERE.parent/'light'))
    import sitmat
    (_,plate,x0,z0,width,height),= [v for v in PANES.values() if v[0]==o.name]
    d=o.data
    m=sitmat.make('house_'+plate+'_frost',normal_strength=1.,**paths(plate))
    m.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.51
    if m.name not in d.materials: d.materials.append(m)
    k=d.materials.find(m.name)
    uv=d.uv_layers['UVMap'].data
    count=0;area=0
    for p in d.polygons:
        if d.materials[p.material_index].name not in ('house_glass','house_obscure_frost',m.name):continue
        if p.center.y*width>=0:continue
        if plate=='iris' and p.normal.y<.999:continue
        count+=1;area+=p.area
        for i in p.loop_indices:
            x,_,z=d.vertices[d.loops[i].vertex_index].co
            uv[i].uv=(.5+(x-x0)/width,.5+(z-z0)/height)
        p.material_index=k
    assert .325<area<.43,(o.name,area)
    print(o.name,plate,count,'faces',area,'m2')
    d.update()

def stage():
    import bpy
    # Refresh only the two moving door materials on a copy of the exact
    # frozen file. A full build calls fit() at the same point after joining.
    src=HERE.parent/'publish'/'shell.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src))
    bpy.context.preferences.filepaths.save_version=0
    for door,*_ in PANES.values():fit(bpy.data.objects[door])
    tmp=HERE/'_pane_tmp.blend'
    dest=HERE/'shell.blend'
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath:
            im.filepath='//'+os.path.relpath(bpy.path.abspath(im.filepath),dest.parent).replace(chr(92),'/')
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)
    os.replace(tmp,dest)


def publish():
    """Verify every position, triangulation, transform and lightmap before swap."""
    import bpy,numpy as np,hashlib
    def signature(path):
        bpy.ops.wm.open_mainfile(filepath=str(path))
        result={}
        for o in bpy.context.scene.objects:
            h=hashlib.sha256()
            h.update(np.asarray(o.matrix_world,dtype='f').tobytes())
            if o.type=='MESH':
                d=o.data
                for collection,attr,n,dtype in ((d.vertices,'co',3,'f'),(d.loop_triangles,'vertices',3,'i'),(d.loops,'vertex_index',1,'i')):
                    v=np.empty(len(collection)*n,dtype=dtype)
                    collection.foreach_get(attr,v)
                    h.update(v.tobytes())
                for layer in d.uv_layers:
                    if layer.name=='UVMap' and o.name in ('dy_bath','dy_front'):continue
                    v=np.empty(len(layer.uv)*2,dtype='f')
                    layer.uv.foreach_get('vector',v)
                    h.update(v.tobytes())
                if o.name not in ('dy_bath','dy_front'):
                    for m in d.materials:h.update(m.name.encode('utf8'))
                    v=np.empty(len(d.polygons),dtype='i')
                    d.polygons.foreach_get('material_index',v)
                    h.update(v.tobytes())
            result[o.name]=h.digest()
        for im in bpy.data.images:
            if im.source=='FILE' and im.filepath:assert Path(bpy.path.abspath(im.filepath)).is_file(),im.filepath
        return result
    dest=HERE.parent/'publish'/'shell.blend'
    original=dest.stat().st_mtime_ns
    before=signature(dest)
    after=signature(HERE/'shell.blend')
    assert before==after,[k for k in before if before[k]!=after.get(k)]
    tmp=dest.with_name('_pane_confirmed.blend')
    bpy.context.preferences.filepaths.save_version=0
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath:
            im.filepath='//'+os.path.relpath(bpy.path.abspath(im.filepath),dest.parent).replace(chr(92),'/')
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)
    assert signature(tmp)==before
    assert dest.stat().st_mtime_ns==original
    os.replace(tmp,dest)
    print('PUBLISHED',len(before),'objects match frozen geometry and light coordinates')

if __name__=='__main__':
    if 'publish' in sys.argv:publish()
    else:stage()
