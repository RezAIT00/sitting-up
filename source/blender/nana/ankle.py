"""Check the contact between the bed strip and both feet on every bed sample.
Generate tmp/nana/sit.mesh with mesh_preview.mjs sit 1 first.
"""
import gzip, json, struct
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

root = Path(__file__).resolve().parents[2]
feet = []
with (root / 'tmp/nana/sit.mesh').open('rb') as mesh:
    for item in json.loads((root / 'tmp/nana/sit.manifest').read_text()):
        n = item['n']
        pts = np.fromfile(mesh,'f4', n*3).reshape(-1,3)[:,[2,0,1]]
        pts = (pts - [-2.35,1.37,3.57]) * [-1,1,1]
        mesh.seek(4*(item['k'] + 5*n),1)
        if item['name'].startswith('opal_foot_'):
            feet.append(pts)
assert len(feet) == 2
feet = np.concatenate(feet)
tree = cKDTree(feet[:,:2])
data = gzip.decompress((root / 'game/assets/nana/bed.bin').read_bytes())
w,h,count,v = struct.unpack_from('<4H',data)
samples = np.frombuffer(data,dtype='<i2',offset=8).reshape(count,4,h,w).cumsum(axis=0)/20000
ids = np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
tri = np.stack([ids,ids+1,ids+w],-1)
tri = np.concatenate((tri,ids[:,None]*2+1+w-tri))
def cross(a,b):
    return a[:,0]*b[:,1]-a[:,1]*b[:,0]

nearest = 1
for i,p in enumerate(samples):
    points = np.stack((p[0],p[2],p[1]),-1).reshape(-1,3)
    faces = points[tri]
    faces = faces[(faces[:,0,1]>.475)&(abs(faces[:,0,0])<.245)]
    centres = cKDTree(faces[:,:,:2].mean(1))
    pairs = centres.sparse_distance_matrix(tree,.023,output_type='coo_matrix')
    a,b,c = faces[pairs.row].transpose(1,0,2)
    u,v,s = b-a,c-a,feet[pairs.col]-a
    # Faces edge-on to the vertical ray have zero projected area.
    det = cross(u,v)
    det[abs(det)<1e-14] = np.nan
    r,t = cross(s,v)/det,cross(u,s)/det
    valid = (r>=0)&(t>=0)&(r+t<=1)
    gaps = (u[:,2]*r+v[:,2]*t-s[:,2])[valid]
    assert gaps.min()>.003, (i,'shin through cover',gaps.min())
    nearest = min(nearest,gaps.min())
print(count,'contact samples. Minimum shin clearance (mm)',round(nearest*1000,2))
