"""Finish the Blender cache at yarn scale. A damp membrane is tensioned over
the collision surfaces. Pressure acts on the air side. Repulsion is one-sided.
The simulator and the runtime work in metres, +Z towards the viewer.
"""
import os,sys
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
from pathlib import Path
import numpy as np,struct,gzip
from numpy import sin,cos,pi,exp,sqrt,maximum as mx,minimum as mn,abs
from scipy.ndimage import gaussian_filter as blur,map_coordinates,maximum_filter
from scipy.interpolate import LinearNDInterpolator
root=Path(__file__).resolve().parents[2];tmp=root/'tmp'/'up'
def G(x,c,w):return exp(-((x-c)/w)**2)
def S(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)
def sample(s,uv):return map_coordinates(s,uv,order=3,mode='nearest')
def row(s,uv):return np.stack([sample(p,uv) for p in s.transpose(2,0,1)],-1)
def contact(sim,stop,p,bonds,steps):
    # Implicitly relax the tension field under a prescribed pressure. The anchor
    # pulls towards the Blender trajectory at the outskirts of the contact area.
    h=sim.copy()
    for j in range(steps):
        n=(np.roll(h,1,0)+np.roll(h,-1,0)+np.roll(h,1,1)+np.roll(h,-1,1))*.25
        n+=bonds*(sim-n)-p
        # Smooth contact over approximately one thread bundle.
        d=n-stop
        h=.5*(n+stop+sqrt(d*d+.00032**2))
        h[0]=sim[0];h[-1]=sim[-1];h[:,0]=sim[:,0];h[:,-1]=sim[:,-1]
    return h
def ao(z,near=3,far=12):
    return np.clip(.917+5.3*(z-blur(z,near))+3.2*(z-blur(z,far)),.36,1.)
def veil():
    c=np.load(tmp/'veil_contact.npz');X,Y=c['x'],c['y']
    hands=mx(c['left'],c['right'])
    across=X+.008+.083*(Y-.025)
    along=Y-.025-.083*across
    head=G(across,0,.088)*G(along,-.011,.142)
    finger=G(abs(X),.157,.077)*G(Y+.22*X,.096,.094)
    # Local buckles on the slack side of each fingertip. Use the five actual
    # extremal contact points of each hand, splaying toward the upper selvage.
    crease=np.zeros_like(X)
    for palm in [c['left'],c['right']]:
        peaks=(maximum_filter(palm,11)==palm)&(palm>.112)
        for j,(x0,y0) in enumerate(zip(X[peaks],Y[peaks])):
            t=Y-y0
            d=X-x0-t*((x0-np.sign(x0)*.145)*4.4+.025*sin(63*x0))
            radius=.0057+.058*abs(t)
            crease+=(.0044+.0013*cos(j))*S((t+.007)/.043)*S((.362-Y)/.143)*G(t,.064,.097)*(G(d,0,radius)-.63*G(d,.011,.84*radius))
    def welt(x0,y0,x1,y1,r):
        dx=x1-x0;dy=y1-y0;dt=(dx*dx+dy*dy)**.5
        d=((X-x0)*dy-(Y-y0)*dx)/dt
        t=((X-x0)*dx+(Y-y0)*dy)/(dt*dt)
        width=.0071+.012*t.clip(0,1)
        d+=.012*sin(3.1*t)*sin(71*x0)
        return r*S(t/.19)*S((1-t)/.64)*(G(d,0,width)-.56*G(d,.013,width*1.36))
    crease+=welt(-.028,.09,-.084,.385,.004)+welt(.009,.084,.133,.323,.003)
    crease+=welt(.026,-.029,.174,-.236,.0048)+welt(-.023,-.043,-.21,-.175,.00435)
    crease+=welt(-.108,.084,-.24,.013,.007)+welt(.102,.023,.25,-.101,.008)
    def pose(name,t):
        cloth=np.load(tmp/('veil%d.npy'%t)).astype(float)
        raw=LinearNDInterpolator(cloth[:,:,:2].reshape(-1,2),cloth[:,:,2].ravel(),fill_value=0)(X,Y)
        skin=c[name]
        ob=mx(skin,hands)
        # Water locks the weave to the bridge of the nose, lip and fingers.
        # Maintain a soft bend radius around the jaw and between adjacent digits.
        socket=G(abs(across),.031,.016)*G(along,.009,.012)
        lip=G(across,0,.019)*G(along,-.079 if name=='opened' else -.053,.034 if name=='opened' else .006)
        perimeter=G(across,0,.067)*G(along,-.06,.082)
        p=.000159*head+.00019*perimeter+.00093*socket+.000235*finger
        p+=(.00065 if name=='opened' else .00019)*lip
        bonds=.0032+.18*S((.28-mx(head,finger))/.265)
        # The pinned drape retains some of its lengthwise creases under tension.
        target=raw+.76*mx(ob+.0016-raw,0)
        z=contact(target,ob+.00167,p,bonds,125)
        z+=S((z-ob-.0006)/.009)*crease
        # At the fingertips the pressure rays turn nearly tangent to the
        # eye. Cotton cannot hold a sharp apex in that direction. Widen the
        # bend across the pulp and bridge the gap to the next finger.
        front=S((abs(X)-.073)/.047)*S((.297-abs(X))/.058)
        high=Y+.215*X
        tips=front*S((high-.039)/.059)*S((.261-high)/.103)
        pulp=blur(z,(3.22,2.17))
        z+=tips*(.80*(pulp-z)-.0075*G(high,.118,.070))
        z+=.215*front*G(high,.091,.102)*(blur(z,(5.1,2.7))-z)
        z+=.016*front*G(high,.157,.057)*S((.168-z)/.07)
        if name=='opened':
            # Span the lip rim. In particular eliminate the tiny shelf where
            # the projected inner wall of the lower jaw changes direction.
            bowl=G(across,0,.018)*G(along,-.078,.029)
            z+=bowl*.79*(blur(z,3.3)-z)
            # Local bending flattens the lip rim into the surrounding face.
            # Keep the open throat, but do not transfer the complete rigid
            # outline of the mouth from the collision volume.
            lower=G(across,0,.047)*G(along,-.077,.062)
            z+=.85*lower*(blur(z,4.1)-z)
            z-=.0054*G(abs(across),.032,.01)*G(along,-.078,.04)
        z+=.0086*G(abs(across),.027,.019)*G(along,.039-.124*abs(across),.011)
        z-=.0101*G(abs(across),.029,.014)*G(along,.017,.012)
        z+=.004*G(abs(across),.036,.017)*G(along,-.002,.009)
        return blur(z,1.15)
    closed=pose('closed',13);opened=pose('opened',23)
    # A denser weave through the face and hands, coarser over the top return.
    w,h=207,231
    v,u=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
    x=.344*u*(.82+.18*u*u)
    y=-.43*v*(.483+.517*v*v)
    ij=np.array([(.43-y)/.86*100,(x+.344)/.688*82])
    loop=S((y-.345)/.085);edge=S((abs(x)-.258)/.086);tail=S((-.276-y)/.154)
    sew=.003*G(abs(x),.327,.003)+.0026*G(y,-.408,.003)
    def finish(t,surface=None):
        shape=row(np.load(tmp/('veil%d.npy'%t)),ij)
        a,b,z=shape.transpose(2,0,1)
        if surface is not None:
            # Interpolate material positions on the deformed surface. Preserve
            # the pinning at the perimeter even where it has rotated edge on.
            a=x+.20*blur(a-x,2.9);b=y+.20*blur(b-y,2.9)
            q=np.array([(.43-b)/.002,(a+.344)/.002])
            mix=S((.342-abs(a))/.063)*S((.426-abs(b))/.077)
            z=z+mix*(sample(surface,q)-z)
        if surface is None:
            a=x+.29*blur(a-x,3.1);b=y+.29*blur(b-y,3.1)
            z=blur(z,2.21)
        if t==36:
            z=.39*z-.024*G(a,0,.075)*G(b,-.01,.106)
            z=.059*np.tanh(z/.059)
        if t==41:z*=.38
        z=z-.115*loop*loop-.097*edge*edge+.012*tail+sew
        a=a-.036*np.sign(a)*edge
        b=b+.012*sin(17*a+24*b)*tail-.016*a+.093*edge*(b-.226)
        relief=ao(z,2,6)*(1-.18*S((abs(x)-.331)/.01)-.1*S((-.415-y)/.015))
        if surface is not None:
            # Visibility of the real overhead tube. Shadow the lower half
            # of the hollow with the upper lip. A probe alone sees a flat
            # surface here, and shines through the back wall of the mouth.
            over=np.zeros_like(z)
            for step in range(2,40,2):
                rise=np.roll(z,step,0)-z
                run=np.roll(b,step,0)-b
                over=mx(over,rise-.276*run)
            deep=maximum_filter(z,(31,21))-z
            inner=S((deep-.006)/.027)*S((.057-abs(a+.004))/.025)*S((b+.114)/.036)*S((.015-b)/.024)
            occluded=S((over-.002)/.021)*inner
            if t==23:
                relief*=1-.965*blur(occluded,2.1)
            else:
                # When her jaw is shut that same neighbourhood is the cloth
                # turning under the chin. It sees bounced light from the tiles.
                relief*=1-.24*blur(occluded,4.15)
            # The upper lids sit under a second, shallower shelf.
            recess=G(abs(a+.008+.083*(b-.025)),.030,.017)*G(b,.041+.083*a,.018)
            relief*=1-.418*recess
            # Occlusion at the webs and sockets, spread over multiple yarns.
            recess=S((blur(z,5.8)-z-.002)/.009)
            relief*=1-.35*recess*S((.26-abs(a))/.065)*S((.223-abs(b))/.082)
        return np.stack([a,b,z,relief],0)
    frames=np.stack([finish(5),finish(13,closed),finish(23,opened),finish(36),finish(41)])
    # Preserve the original stitched return exactly in all five frames.
    top=S((y-.337)/.064)[None,None,:,:]
    frames[1:]=frames[1:]*(1-top)+frames[:1]*top
    assert np.isfinite(frames).all()
    np.save(tmp/'veil_frames.npy',frames.astype('f'))
    # Quantized deltas compress much better than five independent float meshes.
    data=np.rint(frames*24000).astype('<i2')
    data[1:]-=data[:1]
    payload=struct.pack('<3H',w,h,len(frames))+data.tobytes()
    coded=gzip.compress(payload,compresslevel=7,mtime=0)
    (tmp/'pressure.bin').write_bytes(coded)
    print('Cabinet',w*h,'vertices,',len(coded),'bytes')
    for frame in frames:
        print('Depth mm',np.round(1000*frame[2].min()),np.round(1000*frame[2].max()))
if __name__=='__main__':veil()

