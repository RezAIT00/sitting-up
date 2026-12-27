"""Measure the exact game asset in the coordinates of the close scare camera."""
from pathlib import Path
import gzip,numpy as np
root=Path(__file__).resolve().parents[2]
d=gzip.decompress((root/'tmp/up/pressure.bin').read_bytes())
w,h,n=map(int,np.frombuffer(d,'<u2',3))
frames=np.frombuffer(d,'<i2',offset=6).astype('f').reshape(n,4,h,w)/24000
frames[1:]+=frames[:1]
for i,(x,y,z,ao) in enumerate(frames):
    assert (np.diff(y,axis=0)<0).all()
    assert (np.diff(x,axis=1)>0).all()
    assert np.isfinite(ao).all() and ao.min()>=0 and ao.max()<=1.001
    if i==1:
        chin=(abs(x+.004)<.017)&(y<-.068)&(y>-.092)
        print('Closed jaw minimum and median bounce',np.percentile(ao[chin],[0,50]))
        # Recess catches the bounce from the wall, not the full probe.
        assert np.median(ao[chin])>.075 and ao[chin].min()>.065
    if i!=2:continue
    # The fill from the tile should reveal the folds under the chin and
    # the heel of the palm without lifting the deep central shadows.
    palm=(abs(x+.166)<.041)&(abs(y-.066)<.031)
    shadow=(abs(x)<.05)&(abs(y+.130)<.024)
    apron=(abs(x)<.185)&(abs(y+.189)<.073)
    print('Palm and chin shadow, variation in folds',np.median(ao[palm]),np.median(ao[shadow]),np.std(ao[apron]))
    assert .188<np.median(ao[palm])<.282
    assert .175<np.median(ao[shadow])<.275
    assert np.std(ao[apron])>.027
    # The lit strike retains the same facial and hand contact. The change
    # in projected size comes from bringing them physically closer.
    old=np.load(root/'tmp/up/veil_frames.npy')[i]
    contact=(abs(x)<.224)&(abs(y)<.222)&(y>-.161)
    assert np.max(abs(z[contact]-old[2][contact]-.094))<.000025
    assert .25<z.max()<.30
    gain=(.408-old[2].max())/(.455-z.max())
    assert 1.19<gain<1.3
    print('Nose depth, projected scale',z.max(),gain)
    lower=(abs(x+.002)<.009)&(y<-.065)&(y>-.082)
    socket=(abs(abs(x+.008)-.031)<.01)&(abs(y-.041)<.008)
    nose=(abs(x+.007)<.012)&(abs(y-.019)<.006)
    print('Lower mouth maximum and socket, bridge medians',ao[lower].max(),np.median(ao[socket]),np.median(ao[nose]))
    assert ao[lower].max()<.075 and np.median(ao[socket])<.09 and np.median(ao[nose])>.60
    r=np.stack((x,y,z),axis=-1)
    normal=np.cross(np.gradient(r,axis=0),np.gradient(r,axis=1))
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    tube=np.array([-.103,.493,.322])-r
    tube/=np.linalg.norm(tube,axis=2,keepdims=True)
    diffuse=np.maximum(0,(normal*tube).sum(2))
    area=(x*x<.010**2)&(y<-.033)&(y>-.068)
    assert np.median(ao[area])<.055 and np.percentile((ao*diffuse)[area],95)<.115
    print('Mouth cavity visibility and effective direct light',np.percentile(ao[area],[0,50,95]),np.percentile((ao*diffuse)[area],[0,50,95]))
    print('mm from centre, depth, visibility, N.L, effective')
    for j in range(121,168,3):
        k=103
        print(round(y[j,k]*1000),round(z[j,k]*1000),*np.round([ao[j,k],diffuse[j,k],(ao*diffuse)[j,k]],3))
    for sign in [-1,1]:
        p=(x*sign>.094)&(x*sign<.243)&(abs(y+.21*x-.1)<.062)
        print('Finger depth, max slope, curvature',sign,np.round([z[p].max(),abs(np.gradient(z,axis=1)/np.gradient(x,axis=1))[p].max(),np.linalg.norm(np.gradient(normal,axis=1),axis=2)[p].max()],3))
