import json
from pathlib import Path
folder=Path(__file__).resolve().parents[2]/'game/assets/paper'
index=folder/'index.json'
temp=index.with_suffix('.tmp')
files=sorted(p.name for p in folder.iterdir() if p.suffix in ('.jpg','.png'))
temp.write_text(json.dumps(files,indent=2)+'\n')
temp.replace(index)
print(len(files),'paper assets indexed')
