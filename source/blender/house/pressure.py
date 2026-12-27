"""Snow pressure sample. Coordinates are longitudinal metres from the arch
and transverse metres from the foot centre. Local forward is positive Y.
Positive X points to the lateral toes before mirroring for the other foot.
"""
import numpy as np
def clip(x):return np.clip(x,0,1)
def smooth(x):
    p=clip(x);return p*p*(3-2*p)
def pressure(x,y,boot=False,fill=.12,no=0):
    # A gentle stagger between steps, especially in the toe pads.
    drift=.52*np.sin(x*83-y*27+no)+.27*np.cos(x*159+y*55+no*3)+.21*np.sin(308*y+26*x)
    def lens(cx,cy,w,h,a=.0):
        x1=x-cx;y1=y-cy
        u=x1*np.cos(a)+y1*np.sin(a);v=y1*np.cos(a)-x1*np.sin(a)
        return np.hypot(u/w,v/h)
    if boot:
        d=np.minimum(lens(.0,-.072,.057,.084),lens(0,.044,.067,.121))+.054*drift
        tread=(.5+.5*np.sin((y+.34*abs(x))*247))
        core=smooth((1.21-d)*1.4)*(.76+.24*tread)
        wear=smooth((1.41-d)*1.16)
        level=1-fill
        return -.031*core*level+.003*level*np.exp(-((d-1.)/.28)**2),clip(core*level*1.12),wear
    heel=lens(.0,-.078,.035,.043,-.093)
    heel2=lens(.006,-.057,.032,.050,-.18)
    arch=lens(.020,-.014,.018,.060,.065)
    pad=lens(-.001,.041,.0485,.0365,-.34)
    toe=np.ones_like(x)*42
    toes=[(-.034,.098,.016,.019,-.11),(-.0075,.101,.0108,.0145,.0),(.0148,.095,.0098,.0134,-.02),(.0344,.0845,.0085,.0124,.15),(.049,.069,.007,.0105,.29)]
    for i,(cx,cy,w,h,a) in enumerate(toes):
        toe=np.minimum(toe,lens(cx,cy+.0016*np.sin(i*4+no),w,h,a))
    def softjoin(a,b,k):
        h=clip(.5+.5*(b-a)/k)
        return b*(1-h)+a*h-h*(1-h)*k
    d=softjoin(softjoin(heel,heel2,.29),softjoin(arch,pad,.22),.37)
    d+=.046*drift+.062*np.sin(47*x+17*y+no*1.7)
    toe+=.071*drift+.086*np.sin(61*x+42*y+no*1.319)
    field=np.minimum(d,toe)
    wear=np.exp(-((field-1.05)/.28)**2)
    core=np.maximum(smooth((1.19-d)*1.69),smooth((1.2-toe)*1.9)*.65)
    core=np.maximum(core,.17*smooth((1.4-lens(0,.027,.052,.092))/.59))
    core*=clip(1-fill*(.87+.53*drift+.25*np.sin(57*y+no))+.072*drift)
    core+=.112*smooth((1.1-lens(.012,-.049,.034,.078,-.05))/.69)
    mound=wear*(.00285+.0014*np.sin(49*x+30*y))*(1.-fill)
    z=mound-.019*core-.007*smooth((1-heel)*1.83)*(1.-fill)
    return z,clip(.99*core+.1*wear),wear
if __name__=='__main__':
    import cv2 as cv
    from pathlib import Path
    y,x=np.mgrid[.182:-.182:500j,-.125:.125:340j]
    images=[]
    for j in range(4):
        z,d,w=pressure(x,y,j==3,[.12,.2,.45,.72][j],j)
        u,v=np.gradient(z,.00073)
        k=180+np.clip((u*.41+v)*100,-92,48)-d*52
        images.append(np.clip(k,0,255).astype('uint8'))
    cv.imwrite(str(Path(__file__).resolve().parents[2]/'review/house/imprint.png'),np.hstack(images))
