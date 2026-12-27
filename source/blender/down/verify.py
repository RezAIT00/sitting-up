"""Read-only smoke test for the names, hierarchy and pivots exported by LIGHT."""
from pathlib import Path
import json,math,struct,sys
root=Path(__file__).resolve().parents[2]
def load_file(room):
    folder=root/'game/assets/rooms'
    index=json.loads((folder/('index_new.json' if '--new' in sys.argv else 'index.json')).read_text(encoding='utf-8-sig'))
    path=folder/index[room]['file']
    data=path.read_bytes()
    assert data[:4]==b'glTF' and len(data)<24e6,room
    gltf=json.loads(data[20:20+struct.unpack('<I',data[12:16])[0]])
    nodes={o.get('name',''):o for o in gltf['nodes']}
    for im in gltf.get('images',[]):
        if 'uri' not in im:continue
        file=path.parent/im['uri']
        assert file.is_file() and 0<file.stat().st_size<24e6,file
    return gltf,nodes
def pos(node,x,y,z):
    d=math.dist(node['translation'],(x,z,-y))
    assert d<.001,(node.get('name'),d,node.get('translation'))
def mat_names(node):
    return {g['materials'][p['material']]['name'] for p in g['meshes'][node['mesh']]['primitives']}
def child(parent,target):
    assert target in (g['nodes'][j]['name'] for j in names[parent].get('children',[])),(parent,target)
for r,clock,axis in [('hall','grandfather','-y'),('kitchen','kitchen','y'),('living','mantel','x')]:
    g,names=load_file(r)
    dial=names['ac_clock_'+clock]
    for part in ('hour','minute','second'):
        hand=names['dy_clock_'+clock+'_'+part]
        assert hand['extras']['axis']==axis
        assert math.dist(hand['translation'],dial['translation'])<.001
    for i in {'hall':(4,5),'kitchen':(),'living':(1,2,3)}[r]:
        assert 'photo_p'+str(i) in mat_names(names['dy_photo_p'+str(i)])
    if r=='hall':
        pos(names['mi_hall'],6.48,.27,1.10)
        pos(names['dy_clock_grandfather_pendulum'],4.95,4.873,1.461)
        pos(dial,4.95,4.76,1.766)
        bulb=names['la_lamps_1']
        pos(bulb,5.38,2.48,2.29)
        bb=g['accessors'][g['meshes'][bulb['mesh']]['primitives'][0]['attributes']['POSITION']]
        lo=bb['min'];hi=bb['max']
        plan=json.loads((root/'plan.json').read_text(encoding='utf-8-sig'))
        x,y,floor=plan['start']['pos'];eye=plan['eye']+floor
        d=math.hypot(x-5.38,y-2.48)
        # Conservative tangent to the bulb's elliptical side profile viewed
        # through the widest flute at the bottom of the hall shade.
        h=2.29+(hi[1]+lo[1])*.5;radius=(hi[1]-lo[1])*.5
        clearance=min(eye+(d-.187)*(h+radius*math.sin(a)-eye)/(d+hi[0]*math.cos(a))-2.197 for a in map(math.radians,range(360)))
        print('  hall lamp clearance at start',round(clearance*1000,1),'mm above lower lip')
        if '--new' in sys.argv:assert clearance>0,'bulb below shade at start'
        for k in ['dy_clock_grandfather_door','dy_hallcoat','dy_boots','la_lamps_1']:assert k in names
    elif r=='kitchen':
        pos(names['dy_lamp_kitchen'],2.25,7.1,2.65)
        pos(names['dy_chair_1'],3.335,7.122,0)
        pos(names['dy_receiver'],4.42,7.742,1.422)
        child('dy_fridge_door','dy_card');child('dy_lamp_kitchen','la_lamps_3')
        assert 'card' in mat_names(names['dy_card'])
        for k in ['dy_phone_cord','ac_phone','ac_machine','la_machine_led_1','dy_oven_door','dy_kettle','la_fridge_1',*['dy_drawer_'+str(i) for i in range(1,7)],*['dy_chair_'+str(i) for i in range(1,5)]]:assert k in names,k
    elif r=='living':
        pos(names['mi_mantel'],.62,3.2,1.75)
        child('dy_recliner','dy_recliner_blanket');child('dy_recliner','dy_recliner_seat')
        assert mat_names(names['la_tv_1'])=={'tv_screen'}
        for i in range(1,6):assert 'dy_angel'+str(i) in names
    if '--second' in sys.argv:
        materials={m['name'] for m in g['materials']}
        needed={'hall':{'down_leather'}, 'kitchen':{'down_tinfoil'},
                'living':{'down_embers','down_cinder','down_lime','down_fireclay','down_net_cut'}}[r]
        assert not (needed-materials),needed-materials
        if r=='hall':
            # LIGHT merges the zip and case into st_hall at export.
            p=g['meshes'][names['st_hall']['mesh']]['primitives']
            assert sum(g['accessors'][q['indices']]['count'] for q in p if g['materials'][q['material']]['name']=='down_leather') >= 3*5000
    if '--round3' in sys.argv and r!='hall':
        materials={m['name'] for m in g['materials']}
        if r=='kitchen':
            assert 'down_notes_thin' in mat_names(names['dy_fridge_door'])
            assert 'down_elbow' in mat_names(names['dy_chair_1'])
            required={'down_film_plastic','down_bag_plastic','down_notes_thin','down_petals_thin','down_splash_decal'}
        else:
            required={'down_notes_thin','down_plastic','down_cling_decal','down_yarn','down_tartan_thin','down_arm_decal'}
            assert 'down_tartan_thin' in mat_names(names['dy_recliner_seat'])
            pos(names['co_footstool'],3.56,3.875,.159)
            assert 'ac_phone' not in names and 'ac_machine' not in names
            for file in ['sofa_sit','sofa_rise','sofa_brush_1']:
                assert (root/'game/assets/sound'/(file+'.ogg')).read_bytes().startswith(b'OggS')
            if '--new' not in sys.argv:
                live=json.loads((root/'game/assets/rooms/index.json').read_text(encoding='utf-8-sig'))
                assert 'tv' in live[r]['layers']
        assert not (required-materials),required-materials
    assert all(m.get('name') not in ('down_honey','down_cream','down_yellow','down_walnut') for m in g['materials']), (r,'missing atlas update')
    # Visible geometry only, before culling, reflections and shadow passes.
    # The room GLB also includes HOUSE's walls and moving windows and doors.
    def cost(furniture_only):
        count=tris=0
        for node in names.values():
            if 'mesh' not in node:continue
            for prim in g['meshes'][node['mesh']]['primitives']:
                k=g['materials'][prim['material']]['name']
                if furniture_only and not k.startswith(('down_','photo_','card','tv_screen')):continue
                count+=1
                tris+=g['accessors'][prim['indices']]['count']//3
        return {'primitives':count,'triangles':tris}
    print(r,'ok',len(names),'named nodes',len(g['images']),'web textures checked')
    print('  furniture',cost(True),'including house',cost(False))

