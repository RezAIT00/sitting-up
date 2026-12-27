"""Preserve baked scenery when publishing revised wandering coats.

Build mudroom test first. Run this script without arguments to compare, then
pass -- publish to transfer only the coat changes. Bevel modifier UVs vary
by a few float units between runs. Keep the exact frozen values.
"""
import bpy, os, sys
from pathlib import Path

here = Path(__file__).resolve().parent
frozen = here.parent / 'publish' / 'mudroom.blend'
stage = here / 'mudroom.blend'
original = frozen.stat().st_mtime_ns
def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    coords = {}
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH':
            continue
        m = obj.data
        if obj.name.startswith('dy_coat'):
            assert obj.get('wanders') == 1
            assert bool(obj.get('initially_hidden')) == (obj.name == 'dy_coat6')
        coords[obj.name] = (
            tuple(obj.location), tuple(obj.rotation_euler), tuple(obj.scale),
            [ma.name for ma in m.materials],
            [tuple(v.co) for v in m.vertices],
            [(tuple(p.vertices), p.material_index) for p in m.polygons],
            [[tuple(item.uv) for item in uv.data] for uv in m.uv_layers],
        )
    return coords

a = snapshot(frozen)
b = snapshot(stage)
assert set(a) == set(b)
changed = []
for name in a:
    if a[name] == b[name]:
        continue
    if name.startswith('dy_coat'):
        assert a[name][:3] == b[name][:3], name
        changed.append(name)
        continue
    assert a[name][:-1] == b[name][:-1], name
    old, new = a[name][-1], b[name][-1]
    assert list(map(len, old)) == list(map(len, new))
    delta = max(abs(x-y) for l,r in zip(old,new) for u,v in zip(l,r) for x,y in zip(u,v))
    assert delta < 1e-6, (name, delta)
    for layer,values in zip(bpy.context.scene.objects[name].data.uv_layers, old):
        for p,v in zip(layer.data, values):
            p.uv = v
    print(name,'restored UVs, max difference',delta)
print('Moving objects changed', sorted(changed))
if 'publish' in sys.argv:
    assert changed, 'No changes'
    tmp = frozen.with_name('_house_mudroom.blend')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp), compress=True, relative_remap=True)
    c = snapshot(tmp)
    for im in bpy.data.images:
        if im.source == 'FILE':
            assert im.filepath.startswith('//') and Path(bpy.path.abspath(im.filepath)).is_file(),im.filepath
    assert set(a)==set(c)
    for name in a:
        assert c[name] == (b[name] if name in changed else a[name]),name
    assert frozen.stat().st_mtime_ns == original
    os.replace(tmp,frozen)
    print('Published. Every static point, surface assignment and UV matches the frozen version.')
