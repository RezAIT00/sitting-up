"""Bake pressure and occlusion of a face and two unequal palm prints into the bathroom sheet."""
import numpy as np,gzip,struct
from pathlib import Path
from numpy import sin,cos,exp,sqrt,abs,pi
from scipy.ndimage import gaussian_filter as blur
root=Path(__file__).resolve().parents[2]
def G(x,c,w):return exp(-((x-c)/w)**2)
def smooth(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)
def join(a,b,k):return .5*(a+b+sqrt((a-b)**2+k*k))
h,w=205,213
v,u=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
X=.344*u*(.58+.42*u*u)
Y=-.43*v*(.44+.56*v*v)
def fingers(s):
    # Local origin in the palm, thumb points toward the face.
    # Rotate the left palm inward so the little finger cannot break the left
    # silhouette when the player is leaning over the basin.
    a=.187 if s>0 else -.087
    centre=.153 if s<0 else .171
    x=(s*X-centre)*cos(a)+(Y+.032)*sin(a)
    y=(Y+.016+.024*s)*cos(a)-(s*X-centre)*sin(a)
    base=.121*exp(-.60*((x/.095)**2+((y+.015)/.164)**2))
    palm=G(x,.006,.044)*G(y,-.016,.064)
    relief=.033*palm+.016*G(x,-.019,.014)*G(y,-.018,.029)+.011*G(x,.027,.011)*G(y,-.023,.048)
    relief-=.01*G(x,.003,.014)*G(y,.006,.022)
    mask=palm
    for n,(x0,y0,x1,y1,r) in enumerate([(-.026,.034,-.042,.108,.0105),(-.006,.038,-.006,.13,.0104),(.014,.036,.026,.111,.0095),(.032,.021,.055,.084,.0084),(-.026,-.011,-.063,.026,.014)]):
        y1-=.015*(1 if n in (1,2) and s<0 else 0)
        q=np.clip((y-y0)/(y1-y0),0,1)
        cx=x0+(x1-x0)*q+.003*sin(q*4.1+n)
        d=(x-cx)/r;d2=((y-(y0+(y1-y0)*q))/r)**2+d*d
        vol=exp(-.72*d2)
        spread=exp(-.34*d*d)*G(y,y1-.017,.043)
        tension=(.014+.013*q+.0015*cos(q*13.5))*vol+.016*spread
        relief=join(relief,tension,.001)
        mask=np.maximum(mask,vol)
    relief*=1-.38*smooth((-X-.176)/.052)
    return base+relief+.017*G(x,.007,.033)*G(y,-.081,.047),mask
l,lm=fingers(-1);r,rm=fingers(1)
hands=join(l,r,.001)
handmask=np.maximum(lm,rm)
d=Y-.036
x=(X+.012)*cos(.124)-d*sin(.124)
y=d*cos(.124)+(X+.012)*sin(.124)
# Six long, unequal pulls tensioning the weave between the skull and the two hands.
def crease(x0,y0,x1,y1,strength,width):
    dx=x1-x0;dy=y1-y0
    l2=dx*dx+dy*dy
    u=((x-x0)*dx+(y-y0)*dy)/l2
    across=((y-y0)*dx-(x-x0)*dy)/sqrt(l2)+.003*sin(4*u)
    return strength*(G(across,0,width)-.52*G(across,-width*1.45,width*1.1))*smooth((u+.08)/.23)*smooth((1.09-u)/.56)
pull=sum(crease(*p) for p in [
    (-.028,.077,-.058,.265,.003,.021),(.033,.069,.054,.301,.002,.023),
    (-.011,.087,-.019,.296,.003,.019),(.013,.091,.024,.228,.0018,.016),
    (-.046,-.023,-.175,.028,.006,.013),(.047,-.014,.181,-.036,.006,.013)])
rest=(.014*sin(42*X+.92*sin(6*Y)+.51*cos(9*X-2*Y))+.008*sin(79*X+6*Y)+.005*sin(133*X-10*Y))*(.83-.36*Y)
rest+=.002*G(Y,.263,.003)-.0017*G(Y,.268,.006)
edge=smooth((.342-abs(X))/.086)*smooth((.419-abs(Y))/.089)
samples=[]
for open in [0,.27,.56,.79,1]:
    # As the mandible drops, the fabric stretches over the chin and is pulled into the mouth.
    drop=.042*open
    dy=y+drop*smooth((-y-.033)/(.055+drop))
    dist=np.hypot(x/(.078-.008*smooth((-dy-.024)/.049)),(dy+.004)/.115)
    # A broad oval contact at the forehead and a narrower one at the jaw.
    # The soft ridge at the skull must read before the mouth has opened.
    h1=.249-.028*dist**2-.069*dist**6
    h2=.141*exp(-1.15*np.maximum(0,dist-.96))
    head=join(h1,h2,.022)
    arch=.003*cos(x*103)+.078*x
    orbit=G(abs(x),.030,.014)*G(y+arch,.001,.010)
    brow=G(abs(x),.031,.022)*G(y+arch-.09*abs(x),.017,.007)
    cheek=G(abs(x),.044,.016)*G(y+.18*abs(x),-.014,.017)
    jaw=G(abs(x)+.24*(-dy-.055),.044,.012)*G(dy,-.065,.029)
    head+=.008*brow-.008*orbit+.019*cheek+.013*jaw
    head+=.012*G(x,0,.053)*G(y,.062,.035)-.009*G(abs(x),.054,.013)*G(y,.015,.019)
    head+=.021*G(x,0,.010)*G(y,-.007,.029)+.029*G(x,-.001,.012)*G(y,-.026,.011)
    head+=.009*G(abs(x),.014,.0055)*G(y,-.033,.006)
    head-=.01*G(abs(x),.035,.008)*G(dy,-.063,.031)
    y0=y+.061+drop*.498+.078*x
    lip=np.hypot((x-.003)/(.022+.0085*open),y0/(.0045+.032*open))
    hole=exp(-1.17*lip**2.5)
    # A continuous sling of wet cloth across the mouth. Upper incisors hold the top
    # edge out and the warp is still visible all the way into the deepest fold.
    fan=cos(6*np.arctan2(y0,x+.004)+.6*sin(x*250))*.0016*G(lip,1.09,.36)
    tooth=sum(.0011*G(x,-.018+i*.006,.00455)*G(y0,.02+.0015*sin(.9*i),.0068) for i in range(7))
    head+=.004*G(lip,1.1,.48)-(.033*open+.003)*hole+.013*G(x,0,.034)*G(dy,-.096,.015)
    # Long soft pinches run down to the lowest point of the draw. Avoid an
    # isolated bright round bulge at the base of the opening.
    pinch=.00034*G(y0,-.019,.017)*G(x,0,.021)*sin(793*x+76*y0+.51*sin(406*x))
    head+=open*(tooth+fan+pinch)
    head-=.004*G(x,0,.026)*G(dy,-.087,.008)
    # Fill the two diagonal valleys between the palms and the crown. The
    # forehead stretches the whole upper plane of the sheet towards her.
    shoulder=smooth((y-.02)/.10)
    bridge=.153*exp(-.61*((X/.177)**2+((Y-.066)/.158)**2))
    hfinal=join(head+pull,hands,.042+.064*shoulder)
    hfinal+=shoulder*(join(bridge,hfinal,.048)-hfinal)
    hfinal+=.92*shoulder*(blur(hfinal,5)-hfinal)
    hfinal+=.0014*sin(142*X+71*Y+cos(91*Y))*G(dist,1.26,.52)
    hfinal=rest*(1-edge*.71)+edge*blur(hfinal,.68)
    tension=G(dist,0,.92)
    contact=.093*tension+.24*handmask+.243*orbit+.65*G(lip,.36,.83)*open+.10*G(lip,.89,.31)*open+.07*brow
    contact+=.154*G(dist,1.02,.157)+.05*cheek+.094*jaw+.063*G(x,0,.017)*G(y,-.034,.005)
    concave=np.maximum(0,blur(hfinal,2)-hfinal)
    occl=np.clip(1-contact-14*concave,.226,1)
    # Portions facing back into the cavity are shaded by its overhanging lip.
    # Include the small valleys between fingers, cheekbone and palm.
    sling=smooth((-np.gradient(hfinal,Y[:,0],axis=0)-.14)/.89)
    occl*=1-.36*sling*open*G(lip,.68,.46)
    # The lower lip sees very little of the ceiling light. Give it one
    # continuous soft shadow across the fibres stretched into the cavity.
    occl*=1-.81*open*exp(-.68*lip**4)
    occl*=1-.479*sling*G(abs(X),.128,.066)*G(Y,.014,.064)
    samples.extend([hfinal,occl])
vals=np.array([X,Y,rest,*samples])
arr=np.int16(np.rint(vals*24000))
raw=struct.pack('<3H',w,h,5)+arr.astype('<i2').tobytes()
data=gzip.compress(raw,compresslevel=6,mtime=0)
(root/'tmp/nana/pressure-v1.bin').write_bytes(data)  # Legacy study. UP publishes the current format.
print('bath contact surface',len(data),'peak',vals[3].max())
