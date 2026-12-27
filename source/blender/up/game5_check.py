"""Decode NANA's packed samples independently and verify the handed-off poses."""
from pathlib import Path
import gzip,struct,numpy as np
root=Path(__file__).resolve().parents[2]
def load(name):
    src=gzip.decompress((root/'game/assets/nana'/f'{name}.bin').read_bytes())
    w,h,n,v=struct.unpack_from('<4H',src)
    print(name,'columns, rows, samples, version',w,h,n,v)
    raw=np.frombuffer(src,'<i2',offset=8).reshape(n,4,h,w)
    return np.cumsum(raw[:,:3],axis=0,dtype='i4').transpose(0,2,3,1)/20000.
u=load('upright');b=load('bed')
for key,actual in [('standing_rest',u[0]),('standing_walk',u[1:17]),('standing_reach',u[45:57]),('bed_rest',b[0])]:
    expected=np.load(root/'blender/up'/f'{key}.npy')
    err=abs(actual-expected).max()
    print(key,'peak per-component error in mm',round(float(err)*1000,5))
    assert err<.0000251,'game pack differs from '+key
assert np.array_equal(u[0],u[45])
for name,seq in [('walk',u[1:17]),('reach',u[45:57])]:
    if name=='walk':seq=np.concatenate([seq,seq[:1]])
    step=np.linalg.norm(np.diff(seq,axis=0),axis=3)
    print(name,'largest displacement in mm',round(np.max(step)*1000,1),'min floor gap',round(np.min(seq[:,:,:,1])*1000,2))
    assert step.max()<.13 and seq[:,:,:,1].min()>.001

