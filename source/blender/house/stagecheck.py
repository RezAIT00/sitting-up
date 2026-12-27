"""Read-only staging check against the private .blend, no changes to the real validator."""
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'tools/bake/check.py'
src=p.read_text(encoding='utf-8-sig')
assert 'blender/publish/{R}' in src
exec(compile(src.replace('blender/publish/{R}','blender/house/{R}'),str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
