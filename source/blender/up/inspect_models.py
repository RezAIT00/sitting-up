import bpy
from pathlib import Path
for p in (Path(__file__).resolve().parents[2]/'downloads/UP/ph').rglob('*.blend'):
    print(p)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(p),link=False) as (a,b):
        b.objects=a.objects
    for ob in b.objects:
        if ob and ob.type=='MESH':
            print(ob.name,tuple(round(x,3) for x in ob.dimensions),tuple(round(x,3) for x in ob.location),len(ob.data.polygons),[m.name for m in ob.data.materials] , [m.type for m in ob.modifiers])
