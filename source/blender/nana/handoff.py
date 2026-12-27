from pathlib import Path
import json,gzip,numpy as np
p=Path('tmp/nana')
d={a+'_'+b:np.fromfile(p/(a+'_'+b+'.dat'),dtype=t).reshape(-1,3) for a in json.loads((p/'handoff.json').read_text()) for b,t in [('v','<f4'),('f','<u4')]}
d['bed_v']=np.frombuffer(gzip.decompress(Path('game/assets/nana/bed.bin').read_bytes()),dtype='<i2',offset=8,count=164*126*3).reshape(3,-1).T.astype('f')/20000
d['palm_L_v']=d['palm_v']*[-1,1,1]
d['palm_L_f']=d['palm_f'][:,::-1]
for k,v in d.items():
 if k.endswith('_v'): print(k,v.shape,v.min(0),v.max(0))
np.savez(p/'for_up.npz',**d)

