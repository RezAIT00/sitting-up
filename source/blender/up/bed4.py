"""Transfer the dropped sheet from the Blender cache to Opal's animated grid."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from press4 import *
from scipy.ndimage import distance_transform_edt as dist
from scipy.interpolate import PchipInterpolator as curve
actor=np.load(root/'tmp/nana/for_up.npz')['bed_v'].reshape(164,126,3)
c=np.load(tmp/'bed_contact.npz');X,Y=c['x'],c['y']
fitted,pillow,body=c['fitted'],c['pillow'],c['body']
# Keep only the feet of the live actor visible, stopping the sheet short of the insteps.
# Use the visible actor shins rather than the underlying MHR block at the ankle.
from ankles4 import ankles
limbs=np.full(X.shape,-1.)
for pts,tris in ankles():
    xx,hh,zz=pts.T
    rows=np.rint((.94+zz)/1.87*563).astype(int);cols=np.rint((1.075+xx)/1.866*503).astype(int)
    np.maximum.at(limbs,(rows,cols),hh)
limbs=maximum_filter(limbs,(6,6))
body=mx(body,limbs+.0035)
# A slight separation at the centre of the lips, where the jaw has relaxed.
lip=G(X,0,.019)*G(Y,.586+.0014*cos(X*77),.00545)
body-=.007*lip
support=mx(mx(fitted,pillow),body)
co=np.load(tmp/'bed50.npy')
fall=LinearNDInterpolator(co[:,:,:2].reshape(-1,2),co[:,:,2].ravel())(X,Y)
empty=np.isnan(fall)
fall[empty]=fall[tuple(dist(empty,return_distances=False,return_indices=True))][empty]
fall=blur(fall,1.75)
face=G(X,0,.076)*G(Y,.637,.103)
fingers=G(X,0,.138)*G(Y,.091,.061)
torso=G(X,0,.247)*G(Y,.276,.48)
# The upper selvage falls on the far face of the crown. Native collisions can
# slide several centimetres here. Continue the tangent until it meets the pillow.
joint=mx(S((Y-.73)/.086),S((-.598-Y)/.146))
fall+=joint*(mx(.002+support,0)-fall)
floor=mx(fitted,.0004)+.002
outside=S((abs(X)-.236)/.182)
base=fall+outside*S((.55-X)/.036)*S((.88+X)/.034)*(mx(floor,fall*.13+.87*floor)-fall)
# Flatten spurious flutes over the rib cage while retaining the tension runs
# radiating from the neck and the two supported wrists.
base+=torso*.58*(blur(base,7)-base)
ob=mx(mx(fitted,pillow),body)
active=S((ob-.033)/.114)
area=mx(face,fingers)
pressure=.000067+.000162*active+.000427*area+.00029*face
pressure+=.00034*G(abs(X),.032,.015)*G(Y,.656,.012)+.00059*G(X,0,.028)*G(Y,.59,.007)
bonds=.017+.136*outside-.013*area
height=contact(base,ob+.0024,pressure,bonds,147)
height=blur(height,1.06)
# Tight contact on the brow, bridge of the nose, chin and first three
# knuckles. The rest falls from these points into the hollows.
cheek=S((.072-abs(X))/.033)*S((Y-.538)/.032)*S((.744-Y)/.042)
height+=cheek*S((body-.185)/.051)*(blur(mx(body,.18),1.04)+.0026-height)*.913
height+=.0047*G(abs(X),.03,.015)*G(Y,.681-.05*abs(X),.009)
height+=.0033*G(X,0,.024)*G(Y,.594,.004)+.0028*G(X,0,.022)*G(Y,.581,.0048)
height+=.0043*G(X,0,.031)*G(Y,.561,.011)-.0019*lip
height+=.0041*G(abs(X),.037,.016)*G(Y,.63,.017)
# The strip bridged by the bent wrists is under tension.
fx=X-.07*(Y-.09);fy=Y-.082-.138*X-.009*sin(8*X)
hand=G(fx,-.009,.075)*G(fy,0,.052)
height+=hand*(.0045*cos(2*pi*(fy+.006)/.020)+.0033*sin(69*fx+15*fy)+.003)
height+=G(fx,.029,.008)*G(fy,-.015,.015)*.004
height+=.0037*G(abs(X),.074,.041)*G(Y,-.355,.034)
# A narrow fold where the pillow tucks into the mattress. Long presses left
# by linen storage survive on the unloaded sides of the sheet.
wrinkle=np.zeros_like(X)
for centre,pitch in [(-.557,-.033),(-.201,.017),(.188,-.013),(.469,.044)]:
    dx=X-centre+.009*sin(Y*8+centre*10)+pitch*Y+.004*sin(19*Y)
    wrinkle+=.0042*G(dx,0,.012)+.0014*G(dx,.029,.016)
for t,tilt in [(-.46,.12),(.043,.046),(.491,-.061)]:
    dy=Y-t+tilt*X+.014*sin(5*X+3*t)+.006*sin(X*19+7*t)
    wrinkle+=.0036*G(dy,0,.012)+.0019*G(dy,.027,.01)
def fold(x0,y0,x1,y1,m,a,width):
    dx=x1-x0;dy=y1-y0;le2=dx**2+dy**2
    t=((X-x0)*dx+(Y-y0)*dy)/le2
    d=((X-x0)*dy-(Y-y0)*dx)/sqrt(le2)+a*sin(t*3.3)+.002*sin(8*t)
    w=width*(1+.62*np.clip(t,0,1))
    return m*S(t/.27)*S((1-t)/.49)*(G(d,0,w)-.42*G(d,1.7*w,w))
for sign in [-1,1]:
    wrinkle+=fold(.052*sign,.397,.271*sign,.487+.036*sign,.013,.024,.008)
    wrinkle+=fold(.042*sign,.539,.214*sign,.503-.012*sign,.012,.028,.008)
    wrinkle+=fold(.052*sign,.648,.135*sign,.407,.009,.017*sign,.007)
    wrinkle+=fold(.071*sign,.087,.313*sign,.011-.107*sign,.022,.031,.013)
    wrinkle+=fold(.035*sign,.121,.219*sign,.234+.04*sign,.013,.016,.009)
    wrinkle+=fold(.055*sign,-.143,.267*sign,-.224,.011,.022,.009)
    wrinkle+=fold(.078*sign,-.344,.283*sign,-.517,.013,.04,.012)
    wrinkle+=fold(.111*sign,-.563,.396*sign,-.677+.098*sign,.015,.052,.013)
    wrinkle+=fold(.072*sign,-.663,.237*sign,-.727,.012,.024,.008)
    wrinkle+=fold(.039*sign,.628,.315*sign,.561+.056*sign,.009,.019*sign,.008)
    wrinkle+=fold(.029*sign,.606,.183*sign,.449+.021*sign,.006,.009,.006)
    wrinkle+=fold(.004,.723,.159*sign,.843,.006,.011*sign,.008)
    wrinkle+=fold(.13*sign,.308,.421*sign,.373+.121*sign,.012,.032,.011)
    wrinkle+=fold(.112*sign,.068,.437*sign,.182+.125*sign,.014,.021,.012)
    wrinkle+=fold(.077*sign,-.037,.461*sign,-.306+.043*sign,.014,.023,.01)
    wrinkle+=fold(.073*sign,-.376,.37*sign,-.311+.099*sign,.008,.017,.008)
    wrinkle+=fold(.125*sign,-.343,.285*sign,-.56+.085*sign,.012,.024,.011)
rng=np.random.default_rng(1946)
for i in range(84):
    x0,y0=rng.uniform(-.83,.61),rng.uniform(-.81,.82)
    x1,y1=rng.normal(size=2)*.106
    if x1*x1+y1*y1<.003:continue
    wrinkle+=fold(x0,y0,x0+x1,y0+y1,rng.uniform(.0028,.009),rng.uniform(-.012,.012),rng.uniform(.008,.016))
height+=wrinkle*1.21*(1-.72*face-.39*fingers)
height+=.0016*(1-area)*sin(35*X+8*Y+sin(29*Y))*sin(34*Y-7*X)
height=mx(height,ob+.0012)
height=blur(height,.65)
# The hand scan finishes at a plane across the wrist. Blend this into the
# forearm under the fabric. It must not show a corner at the open cut.
wrist=S((abs(X)-.069)/.061)*G(Y,.066,.139)
height+=.95*wrist*(blur(height,7.7)-height)
height-=.027*G(X,-.143,.039)*G(Y,.065,.039)
# The old hip pose has already given up the palms. Relax its former load.
height-=.033*G(abs(X),.113,.053)*G(Y,-.032,.073)
height+=.016*G(abs(X),.146,.042)*G(Y-.5*abs(X),.071,.068)
# Let the weight of the hands compress the gown underneath them.
height-=.027*G(X,0,.124)*G(Y,.084,.086)
height+=.008*G(X,.102,.06)*G(Y,.052,.042)
height+=.011*G(X,-.098,.047)*G(Y,.069,.033)
height+=fold(.053,.035,.157,-.073,.011,.014,.007)
height+=fold(-.067,.098,-.168,.23,.013,.009,.011)
height+=fold(-.054,.068,-.254,-.09,.018,.012,.011)
# Fine pressure ridges at the folded fingertips, and thumb lying across them.
a=X+.015
b=Y-.088-.156*X+.27*X**2
weight=G(a,.023,.068)*G(b,0,.049)
height+=weight*(blur(height,3.1)-height)*.6
for k,ln in enumerate([.048,.069,.075,.061]):
    d=b-.0201*(k-1.5)+.003*sin(41*a+.4*k)
    length=G(a,.03,ln)
    height+=length*(.0093*G(d,0,.0083)-.0034*G(d,.0104,.005))
height+=.012*G(X,-.044,.045)*G(Y+.47*X,.102,.010)
height+=.005*G(X,-.022,.016)*G(Y+.14*X,.062,.03)
# Bending extends contact by a few millimetres around the alae and the lips.
# Keep the nose round in a grazing view.
bridge=G(X,0,.021)*G(Y,.621,.016)
height+=bridge*(blur(height,1.96)-height)*.85
height+=.005*G(abs(X),.011,.006)*G(Y,.617,.006)
height+=.0031*G(X,0,.014)*G(Y,.639,.017)
height-=.0027*G(X,0,.011)*G(Y,.608,.003)
height+=.0042*G(X,0,.021)*G(Y,.595-.12*abs(X),.0054)
height+=.005*G(X,0,.023)*G(Y,.58+.11*abs(X),.0038)
height-=.0033*G(X,0,.022)*G(Y,.587,.0036)
height-=.0058*G(abs(X),.027,.014)*G(Y,.662,.012)
height+=.004*G(abs(X),.031,.023)*G(Y,.676-.05*abs(X),.008)
height+=.003*G(X,0,.032)*G(Y,.567,.008)
height+=.0057*G(abs(X),.029,.014)*G(Y+abs(X)*.47,.615,.018)
height-=.0025*S((-.565-Y)/.1)*G(abs(X),.078,.047)
# The brow carries a distinct line of load to either side of the bridge.
# Wet cotton follows both upper lids, then bridges the gap to the cheek.
height+=.008*G(abs(X),.025,.023)*G(Y,.68-.115*abs(X),.014)
height-=.0105*G(abs(X),.028,.015)*G(Y,.654+.048*X,.011)
height-=.0046*G(X,0,.017)*G(Y,.662,.009)
height+=.0032*G(X,0,.014)*G(Y,.638,.016)
height+=.0091*G(X,0,.037)*G(Y,.562,.014)
height-=.0036*G(X,0,.021)*G(Y,.588,.0057)
height+=.0028*G(abs(X),.013,.012)*G(Y,.598-.12*abs(X),.005)
# Reparameterize, preserving all 164 by 126 indices. Reserve more quads in
# the middle of each row, and along the mouth and nose.
v,u=np.indices(actor.shape[:2])
x=curve([0,1,2,4,12,27,41,50,63,76,87,102,113,120,123,124,125],[-.942,-.937,-.931,-.899,-.703,-.418,-.206,-.086,0,.085,.191,.362,.501,.591,.62,.623,.616])(u.clip(max=124))
y=curve([0,1,2,6,12,26,39,45,55,72,82,96,117,141,156,160,161,162,163],[.856,.851,.846,.806,.75,.65,.58,.531,.395,.16,.095,.006,-.254,-.495,-.649,-.694,-.7,-.705,-.706])(v)
# The central part of the foot hem lies against her ankles. The two wings
# slide under the quilt, ending well inside the folded edge.
y-=S((v-122)/40)*S((abs(x)-.13)/.213)*.178
y+=.026*S((v-145)/17)*G(x,.04,.117)
y+=(.006*cos(9*x+3*y)+.006*sin(18*x-4*y))*(1-G(x,0,.197))
y+=.007*sin(7*x+2)*S((v-140)/17)
x+=(.004*sin(11*y)+.006*sin(7*y+3)+.003*sin(19*y+3*x))*(1-G(x,0,.22))
def read(z,x,y):return sample(z,[(.94-y)/1.87*563,(x+1.075)/1.866*503])
z=read(height,x,y)
# Rounded fall over both long mattress edges. The last row turns in, facing
# down and away from the eye rather than ending on a cut plane.
far=S((4-u)/4)
z+=far*(-.041+.009*sin(14*y)-z)
z+=.0029*G(v,2.05,.85)+.0023*G(v,4.9,.71)+.0041*G(v,161.5,1.23)+.0026*G(v,158.1,1.03)
z+=.0037*(G(u,2.1,.82)+G(u,122.6,.87))
z-=.0024*((v==0)|(v==163))
# Beyond the vertical tangent of the mattress there is no further support.
z=np.where(u<118,mx(z,read(fitted,x,y)+.00172),z)
for j in range(117,126):
    t=(j-117)/8
    a=t*1.49
    b=y[:,j]
    x[:,j]=.553+.071*sin(a*1.12)+.005*sin(17*b+3)*t+.006*cos(27*b)*t*t+.005*sin(b*46+4)*t
    z[:,j]=.0055-(1-cos(a))*(.144+.014*sin(15*b)+.018*sin(7*b)+.009*sin(33*b))
    z[:,j]+=.0026*G(t,.87,.063)
x[:,125]-=.0052
z+=.0025*S((v-152)/8)*G(abs(x),.087,.056)
z+=.0024*G(v,162,.9)
edges=S((u-106)/11)+S((17-u)/12)
z+=edges*(blur(z,(.87,.29))-z)*.77
y+=.0037*(v==163)
sheet=np.stack((x,z,-y),-1).astype('f')
assert sheet.shape==actor.shape and np.isfinite(sheet).all()
for axis in (0,1):
    length=np.linalg.norm(np.diff(sheet,axis=axis),axis=2)
    print("Maximum grid edge",axis,round(length.max()*1000,1),"mm",np.unravel_index(length.argmax(),length.shape))
    assert length.max()<.092
print('Bounds, metres',sheet.min((0,1)),sheet.max((0,1)))
print('Nose, lips and chin',np.round(sheet[21:43,63,1],3))
np.save(tmp/'draft.npy' if '--draft' in sys.argv else root/'blender/up/bed_rest.npy',sheet)
