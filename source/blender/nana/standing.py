"""Handoff for UP's standing percale. All arrays are actor-space XYZ metres."""
import numpy as np
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from opal_rig import tmp,pose,T

def sample():
    rest=pose()
    walk=np.array([pose(i/16,walk=1,drag=True) for i in range(16)])
    t=np.arange(1,13)/12
    reach=np.array([pose(reach=k,one_arm=True) for k in t*t*(3-2*t)])
    original=np.load(tmp/'walk_collision.npz')
    assert np.array_equal(original['v'][0],rest)
    assert np.array_equal(original['f'],T)
    for k,v in [('rest',rest),('walk',walk),('reach',reach)]:
        print(k,v.shape,v.reshape(-1,3).min(0),v.reshape(-1,3).max(0))
    np.savez(tmp/'standing.npz',rest=rest,walk=walk,reach=reach,f=T)
if __name__=='__main__':sample()
