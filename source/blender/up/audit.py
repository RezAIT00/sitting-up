"""Read-only QA. Use tools/gate.py build, -b --factory-startup -Y -P blender/up/audit.py."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parents[2]
plan=json.loads((root/'plan.json').read_text(encoding='utf-8-sig'))
U=plan['levels']['upper']
required={'nana':'ac_bed dy_vigil_chair ac_vigil_chair dy_bed_hollow dy_penny_1 dy_penny_2 ac_pennies dy_photo_p7 dy_slippers la_candle_1 sp_flame dy_candle_nana mi_vanity_l mi_vanity_c mi_vanity_r',
'landing':'dy_bellclapper dy_photo_p6 la_lamps_2','closet':'ac_sheets dy_sheets_pile la_lamps_1','bath':'mi_bath dy_cabinet_bath dy_shower_curtain la_lamps_1','sewing':'dy_dressform dy_dresscloth dy_cheval mi_cheval'}
out={}
def fmt(a): return [round(x,5) for x in a]
def bounds(o):
    v=[o.matrix_world@V(c) for c in o.bound_box]
    return [fmt(f(p[i] for p in v) for i in range(3)) for f in (min,max)]
for room,itemlist in required.items():
    path=root/f'blender/publish/{room}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path))
    objs=bpy.context.scene.objects
    for k in itemlist.split():assert k in objs,k
    for p in plan['furniture']:
        if p['room']!=room:continue
        ob=objs['co_'+p['id']]; lo,hi=bounds(ob)
        assert max(abs(a-b) for a,b in zip(lo[:2]+hi[:2],p['rect']))<.0001
        assert abs(hi[2]-U-p['h'])<.0001
    arr=out[room]={}
    for o in objs:
        if o.name.startswith(('st_','co_')): continue
        point=o.matrix_world.translation
        row=arr[o.name]=dict(origin=fmt(point),parent=o.parent.name if o.parent else None)
        if o.type!='MESH':continue
        row['bounds']=bounds(o)
        if o.name.startswith('mi_'):
            assert len(o.data.polygons)==1
            face=o.data.polygons[0]; center=o.matrix_world@face.center
            row.update(normal=fmt(face.normal),center=fmt(center))
            key=o.name[3:];rec=next(i for i in plan['mirrors'] if i['id']==key.split('_')[0])
            if key not in ['vanity_l','vanity_r']:
                assert (V(rec['pos'])+V((0,0,U))-center).length<.001
                assert face.normal.dot(V(rec['normal']))>.998
            print(o.name,row)
        if o.name.startswith('dy_photo_'):
            id=o.name.split('_')[-1]
            assert 'photo_'+id in o.data.materials
            m=o.data.materials['photo_'+id]
            b=m.node_tree.nodes.get('Principled BSDF')
            assert b.inputs['Base Color'].links[0].from_node.image.name==id+'.jpg'
    if room=='nana':
        for name in ('st_nana_water','dy_penny_1','dy_penny_2','dy_candle_nana','st_nana_candlestick'):
            assert objs[name]['lm_density']==4,name
        assert abs(bpy.data.materials['up_wheat'].metallic-.36)<1.e-5
        seat=objs['ac_vigil_chair'];chair=objs['dy_vigil_chair']
        assert seat.parent==chair and (chair.location-V((1.65,3.45,U))).length<.0001
        chair.rotation_euler.z=math.radians(110)
        bpy.context.view_layer.update()
        assert (seat.matrix_world.translation-V((1.65,3.45,U+.455))).length<.0001
        assert bounds(chair)[0][1]>2.97
    if room=='bath':
        assert objs['mi_bath'].parent==objs['dy_cabinet_bath']
        objs['dy_cabinet_bath'].rotation_euler.z=math.radians(-105)
        bpy.context.view_layer.update()
        cabinet=objs['dy_cabinet_bath']
        assert (cabinet.location-V((4.741,7.766,U+1.55))).length<.0002
        lo,hi=bounds(objs['mi_bath'])
        assert 4.74<lo[0]<4.78 and 5.16<hi[0]<5.21 and 7.64<lo[1]<7.7 and 7.75<hi[1]<7.82
        print('Verified 105 degree hinge pose',lo,hi)
    if room=='closet':assert objs['ac_sheets'].parent==objs['dy_sheets_pile']
(root/'blender/up/pivots.json').write_text(json.dumps(out,indent=2))
print('Verified every planned collision, interaction group, mirror and print')
