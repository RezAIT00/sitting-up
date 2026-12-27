"""Vertical contacts in the skinniest part of the sheet, all in metres."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ankles4 import ankles
file=Path(__file__).with_name("bed_rest.npy")
s=np.load(file)
assert s.shape==(164,126,3)
a,b,c,d=[s[y,x].reshape(-1,3) for y,x in ((slice(None,-1),slice(None,-1)),(slice(1,None),slice(None,-1)),(slice(None,-1),slice(1,None)),(slice(1,None),slice(1,None)))]
faces=np.concatenate((np.stack([a,b,c],1),np.stack([c,b,d],1)))
feet=np.concatenate([v for v,k in ankles()])
def cross(a,b):return a[:,0]*b[:,2]-a[:,2]*b[:,0]
faces=faces[faces[:,:,2].mean(1)>.482]
centroid=faces.mean(1)
near=cKDTree(centroid[:,::2]).sparse_distance_matrix(cKDTree(feet[:,::2]),.026,output_type='coo_matrix')
a,b,c=faces[near.row].transpose(1,0,2)
points=feet[near.col]
r=b-a;s=c-a;t=points-a
den=cross(r,s)
den[np.abs(den)<1e-10]=np.nan
p=cross(t,s)/den;q=cross(r,t)/den
inside=(p>=0)&(q>=0)&(p+q<=1)
gap=(p*r[:,1]+q*s[:,1]-t[:,1])[inside]
print("Nearest ankle clearance",round(1000*gap.min(),2),"mm",str(points[inside][gap.argmin()]),"at",len(gap),"samples")
assert gap.min()>.003
