"""Meters at the jamb -> one non-tiling set per glass light. No new runtime work.
Run with python -I tools/gate.py build -- python -I blender/house/panes.py
The values below are distances across the piece, in millimeters. They describe
how much of the *room's live lighting* gets through, not an emissive picture.
"""
from pathlib import Path
import cv2 as cv
import numpy as np
from numpy import exp,hypot,sin,cos,pi
cv.setNumThreads(2)
maps=Path(__file__).resolve().parent/'maps'

def plate(width,height,nx,ny,seed):
    global x,y,W,H,U,V,size,rng
    rng=np.random.default_rng(seed)
    size=(nx,ny); W,H=width,height; U,V=nx/W,ny/H
    y,x=np.mgrid[:ny,:nx].astype('f')
    x=(x+.5)/U-W/2
    y=(y+.5)/V-H/2

def sat(a):
    return np.clip(a,0,1)
def smooth(a):
    t=sat(a)
    return t*t*(3-2*t)
def blur(a,mm):
    return cv.GaussianBlur(a,(0,0),mm*U,sigmaY=mm*V,borderType=cv.BORDER_REFLECT)
def noise(u=0,v=None):
    u=max(1,u*U);v=max(1,(v*V if v else u*V/U))
    return cv.resize(rng.standard_normal((max(2,round(size[1]/v)),max(2,round(size[0]/u))),dtype='f'),size,interpolation=cv.INTER_CUBIC)
def band(val,radius):
    return exp(-(val/radius)**2)
def spot(a,b,w,h):
    return band(x-a,w)*band(y-b,h)
def pack(name,tone,red,blue,topo,rough):
    # A small slope on the dipped channels is what glints when the camera moves.
    dy,dx=np.gradient(topo)
    dx,dy=-dx*U,dy*V
    nz=1/np.sqrt(1+dx*dx+dy*dy)
    norm=np.dstack((dx*nz,dy*nz,nz))
    albedo=np.dstack((tone+red,tone,tone+blue))
    for suffix,data in [('c.jpg',albedo[:,:,::-1]),('r.jpg',255*rough),('n.png',(norm[:,:,::-1]+1)*127.5)]:
        fn=maps/(name+'_'+suffix)
        assert cv.imwrite(str(fn),np.uint8(np.clip(data+.5,0,255)),[cv.IMWRITE_JPEG_QUALITY,97] if suffix.endswith('jpg') else [])
    print(name, 'color',np.percentile(tone,[2,20,50,80,98]),'slope',np.std(norm[:,:,0]),np.std(norm[:,:,1]))

def flower():
    # Cut stencil. All strokes are cubic arcs following the direction of the wheel.
    clear=np.zeros(x.shape,np.uint8)
    def path(start,*arcs,thick=0,value=255):
        t=np.linspace(0,1,49)[:,None];s=1-t
        z=np.array(start);p=[z[None,:]]
        for knots in arcs:
            a,b,c=np.array(knots).reshape(3,2)
            p.append(s**3*z+3*s*s*t*a+3*t*t*s*b+t**3*c)
            z=c
        pts=np.int32(np.round((np.vstack(p)+(W/2,H/2))*(U,V)))
        if thick: cv.polylines(clear,[pts],False,value,max(1,round(thick*U)),cv.LINE_AA)
        else: cv.fillPoly(clear,[pts],value,cv.LINE_AA)
    # Root, two bending shoots and the low knife-shaped leaves.
    path((0,234), (46,119,-40,65,-3,-86), (-28,82,66,112,0,234))
    path((5,206), (23,109,-99,103,-115,6), (-103,118,20,118,5,206))
    path((9,173), (19,66,123,87,109,3),(116,76,6,48,9,173))
    path((6,195), (-1,120,-88,162,-135,91),(-102,176,-24,137,6,195))
    path((10,191), (30,110,118,130,151,42),(136,122,53,124,10,191))
    path((11,155), (1,76,-62,78,-68,-4),(-81,70,-11,84,11,155))
    path((1,98), (38,17,63,37,52,-34),(93,35,22,33,1,98))
    path((-5,47), (-14,6,-43,5,-50,-50),(-56,-6,-15,14,-5,47))
    path((-60,31), (-38,80,-1,92,4,132),thick=1.6,value=20)
    path((11,185), (50,129,100,121,127,91),thick=1.6,value=12)
    path((-113,122), (-88,146,-41,141,-16,160),thick=1.6,value=10)
    # Side bells.
    for sign,ox,oy in [(-1,-115,4),(1,109,1)]:
        def bell(pt,*arcs,**kw):
            def at(a,b):return (ox+sign*(.915*a-.39*b),oy+.39*a+.915*b)
            path(at(*pt),*(sum([at(a[i],a[i+1]) for i in (0,2,4)],()) for a in arcs),**kw)
        bell((-1,2),(-37,-13,-15,-48,-38,-58),(-4,-59,-1,-31,-1,2))
        bell((3,2),(-6,-45,20,-47,24,-69),(44,-39,24,-14,3,2))
        bell((-4,-39),(-18,-58,-12,-71,-4,-75),(2,-73,17,-65,-4,-39))
        bell((-9,-10),(-12,-26,-12,-32,-20,-45),thick=1.9,value=8)
        bell((12,-15),(20,-30,25,-41,25,-52),thick=1.7,value=0)
    # Long stemmed iris, flared falls, engraved veins and anther.
    path((-3,-111),(-49,-167,-35,-192,0,-230),(31,-198,45,-154,-3,-111))
    path((-3,-88),(-31,-171,-51,-119,-101,-187),(-86,-93,-33,-140,-3,-88))
    path((4,-93),(19,-168,68,-141,86,-194),(97,-130,28,-114,4,-93))
    path((-10,-85),(-57,-160,-105,-65,-155,-105),(-85,-29,-66,-134,-10,-85))
    path((4,-85),(52,-149,104,-78,152,-124),(117,-34,51,-131,4,-85))
    path((-5,-80),(-53,-119,-88,-59,-86,-49),(-57,-72,-48,-66,-5,-80))
    path((4,-80),(44,-117,79,-86,86,-55),(52,-71,37,-63,4,-80))
    path((-6,-73),(-36,-67,-8,-42,-6,-25),(5,-50,25,-85,-6,-73))
    for ax,ay,bx,by,cx,cy,dx,dy in [
       (-4,-129,-4,-161,1,-187,-1,-208),(-9,-139,-17,-158,-18,-174,-12,-184),
       (-18,-118,-38,-136,-62,-125,-84,-158),(22,-120,38,-134,56,-135,73,-158),
       (-43,-103,-69,-110,-95,-72,-120,-90),(34,-103,72,-115,89,-84,124,-103),
       (-59,-70,-43,-83,-36,-82,-22,-82),(17,-83,36,-85,52,-83,62,-75)]:
        path((ax,ay),(bx,by,cx,cy,dx,dy),thick=2.1,value=4)
    # Fine cuts and beads above and below the spray.
    for cx,cy,wx,wy in [(0,-264,7,18),(0,260,8,19),(0,-297,3,5),(0,295,3,5)]:
        path((cx,cy-wy),(cx+wx*.32,cy-wy*.33,cx+wx,cy-wy*.17,cx+wx,cy),
            (cx+wx*.75,cy+wy*.2,cx+wx*.48,cy+wy*.3,cx,cy+wy),
            (cx-wx*.45,cy+wy*.3,cx-wx*.7,cy+wy*.2,cx-wx,cy),
            (cx-wx,cy-wy*.17,cx-wx*.35,cy-wy*.35,cx,cy-wy))
    return clear.astype('f')/255

def oval():
    plate(541.16,784.845,1024,1024,1437)
    salt=noise();pits=noise(1.35);ripple=noise(4.3,6.1)
    wash=noise(12,37);cloud=noise(48,85)
    # A pressed oval and polished threads enclosing small lozenges.
    r=hypot(2*x/W,2*y/H)
    a=np.arctan2(2*x/W,-2*y/H)
    d=(1.-r)*(.5*W*H/hypot(cos(a)*W,sin(a)*H))+.2*wash+.055*ripple
    def ring(center,width):
        return smooth((width*.5+.55-abs(d-center))/1.1)
    figures=flower()
    diamonds=smooth((1-abs(d-40)/6-abs(sin(24*a))*4)*10)
    frame=sat(ring(14,3)+ring(27,6)+diamonds+ring(53,2)+ring(59,1.1))
    cut=sat(figures+frame)
    # The cut is polished, with scattering from the thin lips and a softer
    # secondary shoulder. Dull whiting from the old putty clings to the rebate.
    step=blur(cut,.75)
    outer=blur(cut,2.05)
    lip=(outer-step)
    ice=cv.imread(str(maps/'rime_c.png'),-1)[:,:,3].astype('f')/255
    edge=smooth((7+3*wash+1.6*pits+.65*salt-d)/22+.5)
    ice=sat(ice+edge*.45)
    # Broad radiance behind the plate. Porch column over clapboard and drift.
    xx=x+3*ripple+3*wash+4*pits+1.5*salt+1.8*cloud
    yy=y+2.4*wash+3.5*pits+1.5*salt+2*ripple
    post=band((xx-114+.032*yy)/53,1)**1.45
    board=band(yy-145-.105*xx,25)
    snow=smooth((yy-125-.11*xx)/87)
    trees=band(yy-84+20*cloud,119)*(.74+.3*noise(26,167))
    lamp=band(xx+100,119)*band(yy+153,145)
    core=band(xx+100,42)*band(yy+161,60)
    field=174+16*snow-44*post-23*board-15*trees+51*lamp+46*core-16*(y/H)+3*cloud+2.5*wash
    field+=7*sin(yy*.052+.05*xx)*smooth((xx-154)/55)
    # The iris remains legible at stair distance, with a very fine second
    # illuminated edge visible close to the wood.
    tone=field*(1-.336*step)-6*outer+62*lip+24*ring(32.1,2.8)+10*ring(11.5,1)
    tone+=4.3*pits+3.7*salt+2.8*ripple
    tone=tone*(1-.81*ice)+ice*(189+10*pits+7*salt+8*cloud)-20*edge
    top=.092*ripple+.021*pits+.008*salt+.148*wash+.08*noise(19)-.48*outer-.24*step+.28*lip+.24*ice+.025*pits*ice
    rough=.366-.207*step+.038*wash+.019*salt+.02*pits+.29*ice
    pack('iris',tone,-6+23*lamp+13*core+5*ice,5-38*lamp-13*core,top,sat(rough))



def bathroom():
    plate(464,879,512,1024,654)
    salt=noise(); pits=noise(2.2); run=noise(2.1,46)
    vein=noise(12,93); cloud=noise(48,91)
    ripple=noise(5.5,7.2)
    # The roller repeats an irregular little fan of eight rounded cuts and
    # a star between them. Glass stretches where the roll takes a new bite.
    u=x+.46*vein+.24*cloud+.18*ripple+.12*pits+.45*sin(y*.018)
    v=y-.6*cloud+.36*ripple+.14*pits-1.18*sin(.014*x)
    pitch=23.85
    def pressed(a,b):
        # Offset the rows of large flowers by half a pitch.
        X=(a+pitch*.5)%pitch-pitch*.5
        Y=(b+pitch*.5)%pitch-pitch*.5
        angle=np.arctan2(Y,X)+pi/8
        r=np.hypot(X,Y)
        q=cos(angle*8+.09*r+.14*pits)
        body=band(r-5.4,3.9)*(.53+.47*q)
        jewel=band(r,1.95)+.39*band(r-10,.69)
        return .6*body+.35*jewel
    lip=pressed(.707*(u+v),.707*(v-u))
    ridge=cos(2*pi*u/(pitch*.707)+.38*sin(.35*v))
    ridges=smooth((ridge*.5+.5))**3
    stipple=.054*pits+.035*run+.018*salt+.078*ripple
    top=stipple+.26*vein+.79*lip+.125*ridges
    # A hand-wiped halo and slight darkening along the quarter-round stops.
    d=np.minimum(W/2-abs(x),H/2-abs(y))
    rim=smooth((31-d+1.22*ripple+1.6*pits+3.6*vein)/23)
    water=band((d-33-.5*run-.26*salt),.8)*sat(.58+.38*cloud)
    top+=.065*water
    # Refract the low frequencies with the same roller heights as the normal.
    dy,dx=np.gradient(top)
    xx=x-47*dx+3.5*pits+1.5*salt+3.5*ripple+2*vein
    yy=y-48*dy+4*pits+2*salt+3*ripple
    tube=band(yy+359-.06*xx,50)*band(xx+121,149)
    bloom=band(yy+337,171)*band(xx+95,210)
    # Curtain gathered on the right, three overlapping pleats and a curl of hem.
    lead=xx-108+.046*yy+9*sin(.016*yy)-.00027*(yy+20)**2
    cloth=smooth((lead+47)/86)*smooth((yy+393-.067*xx)/83)
    shadow=cloth*(54+17*cos(.077*lead+.001*yy)+9*sin(.129*lead)-.019*yy)
    # Porcelain towel bar below and to the left of the medicine cabinet.
    yy=yy-.056*xx
    rail=band(yy-72,16)*smooth((41-xx)/54)
    end=band(yy-75,29)*band(xx-9,31)
    fold=xx+.032*yy+8*cos(yy*.023)
    towel=smooth((fold+197)/52)*smooth((-22-fold)/44)*smooth((yy-43)/61)*smooth((371-yy-.12*fold)/49)
    towel*=44+14*band(fold+136,23)-11*band(fold+72,20)
    bath=179-.078*yy-.027*xx+35*bloom+34*tube-31*rail-27*end-towel-shadow
    bath+=11*band(xx-51,63)*band(yy-124,165)+2.7*cloud+1.85*vein
    # Small lenses focus and diffuse the light by turns.
    bright=lip-blur(lip,2.75)
    roll=bright*88-9*ridges+2.65*run+2.6*pits+2.15*salt+2.1*ripple
    tone=bath+roll-.12*(209-bath)*rim-19*rim-7*water
    rough=.445+.024*run+.041*vein+.017*salt-.4*lip+.1*rim-.115*ridges
    pack('reed',tone,-1+5*bloom-3*cloth+1.5*cloud,-7+2*cloth+3*cloud-.1*towel,top,sat(rough))

if __name__=='__main__':
    oval()
    bathroom()
