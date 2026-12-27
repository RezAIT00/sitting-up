"""Follow the room material into the actual embedded or external KTX2 reference.
The original material key remains up_jan_thin for Blender links even in December.
"""
from pathlib import Path
import sys, json, struct, hashlib
from PIL import Image
root=Path(__file__).resolve().parents[2]
room=root/'game/assets/rooms'
img=Image.open(root/'blender/up/maps/jan_col.jpg').convert('RGB')
assert img.size==(512,1024)
# Same colour conversion and version marker as tools/bake/web.py.
k=hashlib.sha1(img.tobytes()+f'{img.size}{img.mode}col8v2'.encode()).hexdigest()[:10]
for name in sys.argv[1:] or ['nana']:
    with (room/(name+'.glb')).open('rb') as stream:
        magic,version,nbytes,n,kind=struct.unpack('<4sIII4s',stream.read(20))
        assert magic==b'glTF' and version==2 and kind==b'JSON'
        g=json.loads(stream.read(n))
    idx=next(i for i,m in enumerate(g['materials']) if m['name']=='up_jan_thin')
    assert any(p.get('material')==idx for m in g['meshes'] for p in m['primitives'])
    base=g['materials'][idx]['pbrMetallicRoughness']['baseColorTexture']['index']
    source=g['textures'][base]['extensions']['KHR_texture_basisu']['source']
    uri=g['images'][source]['uri']
    print(name,'uses',uri,'December expected',k,'matched',uri==f'tex/{k}.ktx2')
    assert uri==f'tex/{k}.ktx2', 'Room still uses a previous calendar'
    assert (room/uri).read_bytes()[:12]==bytes.fromhex('ab4b5458203230bb0d0a1a0a')

