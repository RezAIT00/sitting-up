"""Weld toe pads into the MHR forefoot in a local volume, recover a continuous mesh."""
import numpy as np
from scipy import ndimage
from skimage.measure import marching_cubes

def model(points,faces,s):
    p=np.asarray(points)*1000
    p[:,0]*=s
    p[:,2]+=np.maximum(0,p[:,2]-87)*.56
    # Fit to the digit lengths of a small adult foot.
    p[:,2]-=np.maximum(0,p[:,2]-128)*.89
    p[:,1]+=np.clip((p[:,2]-101)/21,0,1)*1.7
    origin=np.array([-51,-10,-63])
    spacing=1.52
    vol=np.zeros((80,192,165),np.bool_)
    v=(p-origin)/spacing
    tri=v[np.asarray(faces)]
    for i in range(19):
        for k in range(19-i):
            pts=(tri[:,0]+(tri[:,1]-tri[:,0])*i/18+(tri[:,2]-tri[:,0])*k/18)
            vol[tuple(np.rint(pts).astype(int).T)]=True
    # Each cross-section is convex across the foot, except the yet-unmodelled toe gaps.
    vol=ndimage.binary_closing(vol,iterations=2)
    vol=np.maximum.accumulate(vol,axis=0)&np.maximum.accumulate(vol[::-1],axis=0)[::-1]
    vol[:,176:,:]=0
    vol=ndimage.binary_fill_holes(ndimage.binary_closing(vol,iterations=2))
    vox=ndimage.gaussian_filter(vol.astype('f'),1.47)
    x,y,z=np.ogrid[:80,:48,:165]
    x=x*spacing+origin[0];y=y*spacing+origin[1];z=z*spacing+origin[2]
    digits=[(-25,13.1,175,11.9),(-3,9.9,174,10),(14,8.67,167,9.5),(29,7.83,157,8.7),(42,7.2,146,8.1)]
    for i,(cx,w,end,h) in enumerate(digits):
        t=np.clip((z-101)/(end-101),0,1)
        xx=x-cx-((1-i*.93)*t+1.3*np.cos(4*t+1)*i/5)
        y0=y-h-1.7-2.49*np.exp(-((t-.55)/.17)**2)+1.07*np.exp(-((t-.68)/.05)**2)
        thick=1+.07*np.cos(t*9)-.12*np.exp(-((t-.37)/.16)**2)
        dist=(xx/(w*thick))**2+(y0/(h*thick))**2+(np.maximum(z-end+.97*w,0)/w)**2+(np.maximum(121-z,0)/19)**2
        vox[:,:48]+=np.clip(.5+(1-dist)*2,0,1).astype('f')
    # Stop the toe webs below the distal crease. A long rounded notch
    # separates adjoining pads without cutting the metatarsal surface.
    vox=np.minimum(1,vox)
    for i,(mid,base) in enumerate([(-12.04,148),(4.82,147),(20.35,142),(33.50,135)]):
        line=mid+.52*np.sin(.107*z+i)-.19*np.sin(.18*y)
        q=np.clip((z-base)/12,0,1)
        gap=(1.27-.097*i)*q*q*(3-2*q)
        notch=np.sqrt(((x-line)/(gap+.55))**2+(np.maximum(base-z,0)/3.3)**2)
        vox[:,:48]*=np.clip((notch-.63)*1.87,0,1)
    vox=ndimage.gaussian_filter(vox,.57)
    p,f,_,_=marching_cubes(vox,.45,gradient_direction='ascent',allow_degenerate=False)
    p=p*spacing+origin
    # Cluster more aggressively behind the toes.
    scale=np.where(p[:,2:3]<109,4.1,2.11)
    _,inv=np.unique(np.rint(p/scale).astype(int)+np.where(scale>4,500,0),axis=0,return_inverse=True)
    inv=inv.ravel()
    p=np.stack([np.bincount(inv,weights=a)/np.bincount(inv) for a in p.T],-1)
    f=inv[f];f=f[(np.diff(np.sort(f,axis=-1),axis=1)!=0).all(1)]
    edge=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    for _ in range(2):
        q=np.stack([np.bincount(edge[:,0],weights=a[edge[:,1]],minlength=len(p)) for a in p.T],-1)
        p=p*.47+.53*q/np.maximum(1,np.bincount(edge[:,0],minlength=len(p)))[:,None]
    x,y,z=p.T
    y[:]=np.maximum(.03,y-1.4)
    nail=np.zeros(len(p))
    for i,(cx,w,end,h) in enumerate(digits):
        cx+=1-i*.93
        q=((x-cx)/(.69*w))**4+((z-end+w*.9)/(.55*w))**4
        k=np.clip((1.36-q)*1.3,0,1)*(y>h+2)
        y+=.85*k
        nail=np.maximum(nail,k)
    # Relaxed toes converge slightly, particularly on the outer edge.
    centers=np.array([a[0]+1-.93*j for j,a in enumerate(digits)])
    ii=np.argmin(np.abs(x[:,None]-centers),axis=1)
    cx,w,end,ht=np.array(digits)[ii].T
    q=np.clip((z-end+32)/20,0,1)
    taper=q*q*(3-2*q)
    x+=taper*(.139*(x-centers[ii])-.73-.011*x+.48*np.sin(ii*1.64+s))
    y+=taper*(.31+.29*np.sin(s+ii))
    x*=s
    p0,p1,p2=p[f].transpose(1,0,2)
    if np.sum(np.cross(p1-p0,p2-p0)*p0)<0:f=f[:,::-1].copy()
    assert p[:,1].max()>200 and p[:,2].min()<-40
    return p*.001,f,np.stack([nail,(z>124)*1.],axis=-1)
