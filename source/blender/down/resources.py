"""Check that the published rooms use only relative project textures."""
from pathlib import Path
import bpy
here=Path(__file__).resolve().parent
root=here.parents[1]
for name in ['hall','kitchen','living']:
    bpy.ops.wm.open_mainfile(filepath=str(here.parent/'publish'/(name+'.blend')),load_ui=False)
    leaks=[]
    paths=bpy.utils.blend_paths(absolute=False,packed=False,local=False)
    for v in paths:
        f=Path(bpy.path.abspath(v)).resolve()
        if not v.startswith('//') or not f.is_relative_to(root) or not f.exists():
            leaks.append((f.name,v.startswith('//'),f.is_relative_to(root),f.exists()))
    print(name,'resources',len(paths),'off-project references',len(leaks),leaks[:10],flush=True)

