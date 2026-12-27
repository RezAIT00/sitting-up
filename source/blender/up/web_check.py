"""Check the GLB transforms, moving assemblies, photographs and both faces of the card."""
import struct,json,math,hashlib,sys
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[2]
assets=root/'game/assets'
fresh='--new' in sys.argv
index=json.loads((assets/'rooms'/('index_new.json' if fresh else 'index.json')).read_text())
index=index.get('rooms',index)
pivots=json.loads((root/'blender/up/pivots.json').read_text())
for room,items in pivots.items():
    raw=(assets/'rooms'/index[room]['file']).read_bytes()
    magic,v,length,size,kind=struct.unpack('<4sIII4s',raw[:20])
    assert magic==b'glTF' and v==2 and len(raw)==length and kind==b'JSON'
    doc=json.loads(raw[20:20+size]);nodes=doc['nodes']
    byname={n['name']:n for n in nodes if 'name' in n}
    dynamic=0
    for name,values in items.items():
        if not name.startswith(('dy_','mi_','ac_')):continue
        assert name in byname,(room,name)
        node=byname[name]
        parent=values['parent']
        if parent:
            assert name in [nodes[c].get('name') for c in byname[parent].get('children',[])],(name,parent)
        offset=items[parent]['origin'] if parent else [0,0,0]
        x,y,z=[i-j for i,j in zip(values['origin'],offset)]
        actual=node.get('translation',[0,0,0])
        assert math.dist((x,z,-y),actual)<.0001,(name,actual,(x,z,-y))
        if name in ('dy_penny_1','dy_penny_2'):
            p=doc['meshes'][node['mesh']]['primitives'][0]
            a=doc['accessors'][p['attributes']['POSITION']]
            size=[round(1000*(hi-lo),3) for lo,hi in zip(a['min'],a['max'])]
            assert math.dist(size,[19.05,1.55,19.05])<.003,(name,size)
            assert abs(a['max'][1]+a['min'][1])<1e-6
            m=doc['materials'][p['material']]
            assert m['name']=='up_wheat'
            if fresh:
                assert 'normalTexture' in m and 'baseColorTexture' in m['pbrMetallicRoughness']
            print(name,'diameter, thickness, diameter in mm',size,'normal map',bool(m.get('normalTexture')))
        dynamic+=1
    print(room,dynamic,'moving objects, mirrors and interaction targets agree,',len(doc.get('textures',[])),'textures')
paper=assets/'paper'
names=json.loads((paper/'index.json').read_text())
assert sorted(names)==sorted(p.name for p in paper.iterdir() if p.suffix in {'.jpg','.png'})
for i in range(1,8):
    files=[paper/('p%d%s.jpg'%(i,j)) for j in ('','_1','_2','_3')]
    assert len({hashlib.sha256(f.read_bytes()).digest() for f in files})==4
    for f in files:
        with Image.open(f) as im:
            assert im.width*2==im.height*3
            im.verify()
with Image.open(paper/'breakers.png') as atlas:
    atlas=atlas.getchannel('A')
    for i in range(10):
        a=atlas.crop((0,i*256,atlas.width,(i+1)*256))
        l,t,r,b=a.getbbox()
        assert t>3 and b<253 and 2<l<r<a.width-2,(i,l,t,r,b)
for side in ('front','back'):
    with Image.open(paper/('card_'+side+'.png')) as im:
        assert im.size==(1536,1024)
        im.verify()
lines=json.loads((paper/'card.json').read_text())['lines']
assert [r['id'] for r in lines]==[1,2,3,4,5,5]
assert all(0<=v<=1 for r in lines for k,v in r.items() if k!='id')
print('Verified',len(names),'indexed papers including 28 different 3:2 prints and both card faces')

