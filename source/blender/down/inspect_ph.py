from pathlib import Path
import bpy
import os
p=Path(os.environ['SITTING_UP_CC0'])/'ph'
for name in 'rubber_boots painted_wooden_chair_01 round_spectacles ceramic_vase_02 throw_pillows_01 food_apple_01 standing_picture_frame_01 hanging_picture_frame_01 wooden_spoon brass_candleholders'.split():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(next((p/name).glob('*.blend'))),link=False) as (src,dst):
        dst.objects=src.objects
    for o in dst.objects:
        if o.type=='MESH':
            bpy.context.collection.objects.link(o)
            print(name,o.name, 'v',len(o.data.vertices),'dim',tuple(round(x,3) for x in o.dimensions),[m.name if m else '-' for m in o.data.materials],list(o.data.uv_layers.keys()),'rot',tuple(round(x,3) for x in o.rotation_euler))

