"""Resample the retained Blender trajectory, quantize positions to 1/5000 metre."""
import os,sys
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
from pathlib import Path
import numpy as np,struct,gzip
from scipy.ndimage import gaussian_filter as blur
root=Path(__file__).resolve().parents[2];tmp=root/'tmp/up'
sim=np.load(tmp/'fall7.npy')
# The first 300 ms are mostly free fall. Keep a denser sampling
# through the collision, then let the last two folds settle slowly.
indices=[0,4,7,9,11,13,15,17,19,21,23,25,27,29,31,33,35,37,40,44,49]
times=[0,102,179,224,265,306,347,388,429,470,511,552,593,634,675,716,757,798,862,955,1100]
frames=sim[indices].copy()
for t,p in enumerate(frames):
    # A wider bend at each point of self contact removes solver chatter.
    p[:]=.54*p+.46*blur(p,(.69,.70,0))
    p[:,:,2]=np.maximum(.0027,p[:,:,2])
    if t==len(frames)-1:print('Settled',p.min((0,1)),p.max((0,1)))
n,h,w,_=frames.shape
np.save(tmp/'fall_motion.npy',frames)
if '--mesh' in sys.argv:sys.exit(0)
ao=blur(np.load(tmp/'fall_visibility.npy'),(.56,.64,.61))
assert ao.shape==frames.shape[:3]
assert ao[-1].std()>.16 and ao[0].mean()>.75
keys=np.rint(frames*5000).astype('<i2')
keys[1:]-=keys[:-1].copy()
# Store changes along each weft in separate channels.
keys[:,:,1:]-=keys[:,:,:-1].copy()
raw=struct.pack('<4H',n,w,h,5000)+np.array(times,dtype='<u2').tobytes()+keys.transpose(0,3,1,2).tobytes()
raw+=np.rint(255*(.31+.69*ao)).clip(0,255).astype('u1').tobytes()
packed=gzip.compress(raw,compresslevel=8,mtime=0)
(tmp/'fallen.bin').write_bytes(packed)
print(len(raw),'raw',len(packed),'packed')
print('Highest edge stretch on warp/weft',np.linalg.norm(np.diff(frames[-1],axis=0),axis=2).max(),np.linalg.norm(np.diff(frames[-1],axis=1),axis=2).max())
