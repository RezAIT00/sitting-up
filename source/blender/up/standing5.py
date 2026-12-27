"""Dressing pass for Opal's percale. Transfer Blender's material grid to the
runtime ring order. Preserve folds on the bias and allow the brow, bridge and
jaw to take separate loads, even when the fabric is slack around her ears."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from press4 import *
from scipy.interpolate import PchipInterpolator as Curve
from scipy.ndimage import maximum_filter,minimum_filter
D=np.load(root/'tmp/nana/standing.npz')
F=np.load(tmp/'face_contact.npz')
H,W=177,160
j,i=np.indices((H,W))
a=2*pi*(i/W-.5);u=i/W;t=j/(H-1)
sa,ca=sin(a),cos(a)
front=S((ca-.04)/.77);back=S((-ca+.07)/.81)
r=np.interp(j,[0,9,19,31,41,53,72,96,128,156,168,176],[0,4.1,9,17.6,24,30.5,46,65,88,105,112,116])
def resample(v):
    # Periodic across the vertical seam, clamped at the crown and the hem.
    h,w=v.shape[:2]
    return np.stack([map_coordinates(np.pad(q,((4,4),(0,0)),mode='edge'),[r+4,u*w],mode='grid-wrap',order=3) for q in v.transpose(2,0,1)],2)
def gauss(v,r,s):
    return blur(v,(r,s,0) if v.ndim==3 else (r,s),mode=('nearest','wrap','nearest') if v.ndim==3 else ('nearest','wrap'))
def arc(a,theta,width):return G(np.arctan2(sin(a-theta),cos(a-theta)),0,width)
def pack(x,y,z):return np.stack([x,y,z],-1)
def body_surface(mesh):
    # Contact from above the anterior surface, sampling the posed hand and its digits.
    f=D['f']
    tri=mesh[f]
    pts=np.concatenate([mesh,tri.mean(1),.5*(tri[:,0]+tri[:,1]),.5*(tri[:,2]+tri[:,1]),.5*(tri[:,0]+tri[:,2])])
    xx,yy,zz=pts.T
    row=np.rint((1.64-yy)*300).astype(int);col=np.rint((xx+.37)*300).astype(int)
    grid=np.full((510,222),-.15)
    np.maximum.at(grid,(row.clip(0,509),col.clip(0,221)),zz)
    return blur(maximum_filter(grid,(5,4)),1.33)
def face(x,y,z):
    # Wet percale retains the cavity of the upper eyelids rather than slipping
    # straight from the forehead to the nose. Average over about two yarns.
    fx=F['x']+.017;fy=F['y'];lower=G(fx,0,.046)*G(fy,1.395,.024)
    raw=F['z']
    fill=.181-.63*abs(fx)-.38*abs(fy-1.448)
    caps=mx(raw+.0025,fill)
    fxz=blur(caps,1.74)+.0022
    fxz+=.0065*G(abs(fx),.027,.021)*G(fy,1.493-.21*abs(fx),.012)
    fxz-=.011*G(abs(fx),.028,.015)*G(fy,1.466+.05*fx,.013)
    fxz+=.003*G(fx,0,.015)*G(fy,1.449,.017)
    fxz+=.003*G(abs(fx),.036,.013)*G(fy,1.442,.016)
    fxz+=.0031*G(fx,0,.024)*G(fy,1.41,.006)
    fxz-=.0069*G(fx,0,.023)*G(fy,1.402+.002*cos(93*fx),.0055)
    fxz+=.0061*G(fx,0,.032)*G(fy,1.38,.013)
    # At the lower jaw the pressure falls away and the fabric bridges to the
    # collarbone, avoiding any outline at the limits of the projected face.
    bend=blur(mx(fxz,.132),5.5)
    fxz+=S((abs(fx)-.036)/.022)*(bend-fxz)
    X=x+.017
    patch=sample(fxz,[(1.57-y)/.0015,(x+.135)/.0015])
    weight=S((.087-abs(X))/.04)*S((y-1.341)/.052)*S((1.564-y)/.042)*S((ca-.245)/.346)
    z+=weight*(patch-z)
    return z
def pleat(a,y,angle,angle2,hi,lo,bend,depth,width):
    k=(hi-y)/(hi-lo)
    d=angle+(angle2-angle)*k+bend*sin(3.45*k)+.023*sin(7*k+angle)
    width=width*(.63+.57*S(k/.57))
    return depth*S(k/.21)*S((1-k)/.22)*(arc(a,d,width)-.53*arc(a,d+.138,1.15*width))
cache=np.load(tmp/'stand_rest.npy')
native=resample(.56*cache[-1]+.3*cache[-4]+.14*cache[-7])
def shoulder_limit(v,body):
    # Smooth unilateral contact in cylindrical coordinates around the ribs.
    # The actual head is sampled separately above this band.
    def local(mesh):
        x,y,z=mesh.transpose(2,0,1) if mesh.ndim==3 else mesh.T
        mid=.025+.06*S((y-1.274)/.13)
        X=x-.013*G(y,.821,.32)+.017*S((y-1.19)/.156)
        Y=z-mid
        return (1.62-y)*180,np.arctan2(X,Y)*180/(2*pi)+90,np.hypot(X,Y)
    tri=body[D['f']]
    data=np.concatenate([body,tri.mean(1),.5*(tri[:,0]+tri[:,1]),.5*(tri[:,2]+tri[:,1]),.5*(tri[:,0]+tri[:,2])])
    b=np.zeros((305,180),float)
    iy,ix,dep=local(data)
    np.maximum.at(b,(np.rint(iy).astype(int).clip(0,304),np.rint(ix).astype(int)%180),dep)
    b=blur(maximum_filter(b,(6,5),mode=('nearest','wrap')),1.17,mode=('nearest','wrap'))
    iy,ix,radius=local(v)
    support=map_coordinates(b,[iy,ix],mode='grid-wrap')
    y=v[:,:,1]
    pressure=mx(0,support+.0045-radius)
    dr=gauss(pressure,1.67,1.22)
    dr=(.64*dr+.36*pressure)*S((1.429-y)/.081)*S((y-.046)/.106)
    v[:,:,0]+=dr*sin((ix-90)*2*pi/180)
    v[:,:,2]+=dr*cos((ix-90)*2*pi/180)
    return v
def rest():
    raw=native.copy()
    smooth=gauss(raw,1.35,2.7)
    raw+=.69*(smooth-raw)
    x,y,z=raw.transpose(2,0,1)
    high=S((y-1.302)/.125)
    head=S((y-1.354)/.087)
    # A small rounded crown rather than a pinched hood. Move the slack down
    # to the shoulders, retain the axial displacement of her slightly bent back.
    X=x+.017
    x-=.135*X*high
    z-=.119*(z-.092)*high
    x-=.024*X*S((1.402-y)/.14)
    tissue=G(y,1.303,.109)
    y+=.018*abs(sa)**1.3*tissue+.008*G(a,1.63,.72)*G(y,1.203,.19)
    # Shoulder seam falls along the upper arm. One hip protrudes more than
    # the other, letting the loose corner run behind her right heel.
    loose=S((1.449-y)/.18)
    roll=S((.55-y)/.42)
    z-=front*loose*(.055+.019*G(y,.797,.324)+.055*roll)
    # Leave enough material around the angled jaw to read the neck and both
    # clavicles. The cloth bridges rather than forming a vertical cone.
    x+=.029*sa*G(y,1.327,.053)-.014*sa*G(y,1.409,.03)
    z-=.035*front*G(y,1.326,.061)
    z+=.016*front*G(y,1.066,.075)
    z+=.014*back*loose
    taper=1-.093*G(y,.61,.296)-.015*G(y,.347,.12)
    x*=taper
    x+=.014*G(y,.766,.21)-.017*G(y,.37,.176)
    x+=.015*G(y,1.058,.112)*arc(a,1.5,.42)-.019*G(y,1.012,.158)*arc(a,-1.686,.48)
    z-=.022*G(y,1.056,.122)*arc(a,-1.498,.35)
    z+=.032*G(y,.791,.113)*arc(a,.978,.394)
    # Crushed material transitions into the forward drag of the hem.
    lowest=S((j-142)/34)
    y-=lowest*front*(.062+.029*sin(a*2+.81))
    y+=lowest*.006*sin(9*a+1.1)
    z+=lowest*back*(.083+.026*sin(a*2-.42))
    y=mx(y,.003)
    # The breast and hand contacts keep the unsupported parts from becoming
    # a column. They release into long tensile folds rather than strips.
    cloth=body_surface(F['body'])
    body=sample(cloth,[(1.64-y)*300,(x+.37)*300])
    wrist=G(abs(x),.134,.068)*G(y,.799,.112)
    tight=S((ca-.057)/.53)*S((1.353-y)/.093)*S((y-.63)/.15)
    z+=tight*(.226+.539*wrist)*(mx(body+.009,z-.056)-z)
    z+=tight*mx(body+.008-z,0)
    lax=S((1.526-y)/.149)
    ridge=np.zeros_like(y)
    for p in [(-.65,-.185,1.526,.831,.147,.012,.077),(.675,.826,1.498,.946,-.137,.016,.077),
              (.29,-.042,1.402,1.001,.131,.01,.056),(-.25,-.433,1.424,.667,-.126,.019,.076),
              (-1.188,-.735,1.356,.074,.038,.022,.093),(.945,.626,1.359,.161,-.11,.024,.092),
              (1.53,1.429,1.36,.931,-.079,.013,.098),(1.46,.99,1.089,.47,-.108,.017,.092),
              (-1.34,-1.123,1.022,.545,-.11,.017,.086),(-1.055,-.27,.809,.17,.113,.014,.082),
              (.854,1.09,.833,.019,.143,.021,.098),(-.643,-1.659,.776,-.12,.077,.021,.107),
              (-.036,.266,.776,-.109,-.144,.015,.085),(1.39,1.737,.578,-.15,.059,.023,.132),
              (1.91,2.6,1.296,-.2,-.18,.032,.14),(-2.411,-3.01,1.192,-.01,.119,.026,.16),
              (2.696,3.276,1.392,-.1,.052,.024,.12),(-1.942,-1.985,1.32,-.19,-.187,.021,.143)]:
        ridge+=pleat(a,y,*p)
    # Faint laundry creases cross the grain, breaking up the long falls.
    for yc,slope,amp in [(1.205,.023,.0029),(.887,-.033,.0032),(.465,.051,.0038),(.171,.023,.0028)]:
        offset=y-yc-slope*sin(a+.17)-.007*cos(a*4+yc*11)-.004*sin(7*a+yc)
        ridge+=amp*(G(offset,0,.015)-.74*G(offset,.02,.015))*(.67+.37*sin(3*a+yc))
    ridge+=.0018*sin(38*y+4*sin(a*5)+7*a)*sin(21*y+15*a)*lax
    ridge+=.0037*G(j,173,1.5)+.0032*G(j,175.4,.68)
    x+=sa*ridge;z+=ca*ridge
    # Release the solver's double fold at the temples before contact.
    q=gauss(pack(x,y,z),.87,2.35)
    w=S((y-1.357)/.053)*S((1.554-y)/.033)
    x+=w*(q[:,:,0]-x)
    z+=w*(q[:,:,2]-z)
    z=face(x,y,z)
    # Four slack, short ridges from the knuckles of the relaxed hands.
    for side in [-1,1]:
        for k in range(4):
            dx=x-side*(.105+.0163*k-.11*(y-.808))
            z+=front*.0081*G(dx,0,.0084)*G(y,.79+.009*k,.053)
        z+=.011*front*G(x,side*.112,.034)*G(y,.86,.042)
    # Little tension creases along the throat and from the jaw to her shoulder.
    z+=.004*front*G(abs(x+.018)-.036-(1.415-y)*.59,0,.011)*G(y,1.355,.054)
    out=shoulder_limit(pack(x,y,z),F['body'])
    # Round the touched spot at the very top of the head.
    omega=S((y-1.551)/.026)
    out[:,:,1]-=.0045*omega**2
    out[:,:,1]+=.006*omega
    softness=.57*S((1.441-y)/.125)
    softness+=.18*G(y,1.47,.085)
    out+=softness[:,:,None]*(gauss(out,1.05,1.05)-out)
    x,y,z=out.transpose(2,0,1)
    w=G(y,1.43,.096)*G(abs(a),.735,.259)
    out+=w[:,:,None]*(gauss(out,1,2.1)-out)
    # Warp tension falls away toward a crumpled, curled hem.
    hem=front*S((.32-y)/.22)
    gap=mx(.173-.097*(abs(x)/.216)**3-z,0)*hem
    z+=gauss(gap,2.2,1.63)+.021*hem
    # Keep the cloth an inch or two clear of the underside of the raised
    # knuckles to carry their shape around and down, not just across.
    bulge=G(abs(x),.127,.056)*G(y,.771,.116)*front
    z+=.034*bulge
    for side in [-1,1]:
        for k in range(4):
            dx=x-side*(.091+.019*k+.18*(y-.808))
            z+=front*.011*G(dx,0,.009)*G(y,.799-.007*k,.047)
    x*=1-.062*G(y,1.267,.166)
    z+=.0035*G(abs(x+.017),.029,.022)*G(y,1.489,.013)*front
    z-=.003*G(abs(x+.017),.026,.018)*G(y,1.463,.014)*front
    z+=G(y,1.478,.04)*front*.69*(gauss(z,1.44,1.41)-z)
    z-=.0048*G(x,-.016,.019)*G(y,1.402,.0065)*front
    # Soften the apex and the sharp inward fold where the thumb releases.
    cap=1.577-.032*((x+.017)/.06)**2-.028*((z-.094)/.073)**2-.059*(x+.017)
    y+=S((y-1.522)/.041)*(cap-y)
    out+=(.54*G(y,.773,.127)*front)[:,:,None]*(gauss(out,2.28,1.26)-out)
    # A few gathered wrinkles from the point of support. They turn freely
    # across the slack sheet rather than running parallel in the warp.
    d=G(y,1.16,.23)*S((1.355-y)/.1)+G(y,.652,.19)+G(y,.185,.17)
    b=d*(.0035*sin(8*a+13*y+2*sin(6*a+3*y))+.0021*cos(47*y+16*a+sin(3*a)))
    b+=.007*G(y,.089,.113)*sin(23*a+21*y+sin(7*a))
    b+=.0034*G(y,.851,.25)*sin(61*y+5*sin(4*a+1.2*y)+9*a)*S((abs(a)-.3)/.4)
    for p in [(-.54,-1.24,1.352,.754,-.16,.018,.081),(.27,.954,1.388,.741,.061,.022,.105),
              (.897,.12,.927,.146,.044,.027,.123),(-.808,-1.411,.93,.159,.162,.023,.118),
              (-.48,.035,.932,.243,.19,.022,.095),(.632,.915,.87,-.071,.129,.024,.093)]:
        b+=pleat(a,y,*p)
    x+=sa*b;z+=ca*b
    # Relief around the bent metacarpals where her arms hang. The sheet
    # is still taut across the nails. Leave one hand a little lower.
    for side in [-1,1]:
        for k in range(4):
            dx=x-side*(.102+.021*k+.21*(y-.801))
            z+=.013*front*G(dx,0,.0107)*G(y,.784+.011*side+.006*k,.043)
    z+=.018*G(abs(x),.127,.047)*G(y,.815,.068)*front
    # Distribute the crown's pressure over the round of her skull. Eliminate
    # abrupt changes in curvature from the coarse contacts at both temples,
    # the blade of each shoulder and a trapped fold under the nearer arm.
    crown=S((y-1.492)/.042)
    out+=crown[:,:,None]*(gauss(out,2.7,2.7)-out)
    out+=crown[:,:,None]*(gauss(out,2.2,2.3)-out)
    axilla=G(abs(a),1.002,.64)*G(y,1.083,.328)
    load=S((1.412-y)/.081)*(.97*G(y,1.30,.113)+.93*axilla+.54*G(y,.764,.122))
    out+=np.minimum(load,1)[:,:,None]*(gauss(out,2.06,1.88)-out)
    # Ease the fall below the hands so no sharp ridge turns under them.
    bulge=G(abs(x),.114,.07)*G(y,.8,.101)*front
    z-=.031*bulge
    z+=.032*G(abs(x),.135,.069)*G(y,.688,.154)*front
    z+=.007*front*G(y,.806,.039)*G(abs(x),.114,.07)*sin(235*abs(x)+19*y)
    # Relax the material tangentially where the projected surface doubles
    # back on itself, preserving the vertical depth of the adjacent pleat.
    for step in range(2):
        du=np.roll(out,-1,axis=1)-out
        scale=np.linalg.norm(du,axis=2)
        tight=S((.0045-scale)/.003)
        w=S((1.387-y)/.074)*S((y-.068)/.056)*gauss(tight,1.23,1.37)
        out+=np.minimum(1,3.3*w)[:,:,None]*(gauss(out,1.23,1.72)-out)
    # Let the sheet leave the cheekbones near the temples and bridge across
    # the lips and lower jaw. The intake belongs to the in-game turn, not the
    # stationary surface. Give it a loose, continuous fall down the throat.
    release=G(y,1.406,.083)
    x+=.011*sa*release
    z+=.012*G(abs(a),.695,.382)*release
    relaxed=gauss(z,2.17,1.44)
    z+=G(y,1.401,.026)*front*.96*(relaxed-z)
    z+=.004*G(y,1.405,.02)*front
    z+=.019*G(y,1.333,.053)*G(a,0,.531)
    # Two different lengths of unfettered fabric from the clavicles.
    z+=pleat(a,y,.661,.422,1.353,.699,-.112,.012,.133)
    z+=pleat(a,y,-.752,-.55,1.377,.974,.103,.009,.145)
    return out
def save(name,pts):
    assert np.isfinite(pts).all()
    print(name,pts.shape,'min',pts.reshape(-1,3).min(0).round(4),'max',pts.reshape(-1,3).max(0).round(4))
    folder=tmp if '--draft' in sys.argv else root/'blender/up'
    np.save(folder/('standing_'+name+'.npy'),pts.astype('f'))
if __name__=='__main__' and 'motion' not in sys.argv:save('rest',rest())

def stooped(v):
    x,y,z=v.T
    stoop=S((y-.783)/.73)
    return pack(x-.017*stoop+.014*G(y,.82,.203), y-.093*x*G(y,1.29,.216)-.007*stoop, z+.040*stoop+.023*x*G(y,.762,.238))
def gait(base):
    """Centre the two solved strides around the cleaned rest position.
    Preserve the actor's translation at the head, and delay the pooled back
    corner relative to the moving feet. Use only low frequencies at the floor.
    """
    c=np.load(tmp/'stand_walk.npy')
    w=np.asarray([resample(.43*c[4+2*k]+.57*c[36+2*k]) for k in range(16)])
    w=blur(w,(.58,1.,1.15,0),mode=('wrap','nearest','wrap','nearest'))
    drift=w-w.mean(0)
    x,y,z=base.transpose(2,0,1)
    actor=D['rest'];r=stooped(actor)
    poses=np.array([stooped(v) for v in D['walk']])
    legs=.18+.82*S((.77-y)/.54)
    low=S((.44-y)/.34);trail=back*S((.203-y)/.16)
    side=S((x+.076)/.152)
    hpos=np.array([.05,.2,.415,.655,.787,.965,1.122,1.287,1.461])
    centre=actor[:,1]>1.446
    vectors=[]
    for k,q in enumerate(poses):
        v=q-r
        factors=[]
        for sign in [-1,1]:
            coeff=[]
            for h in hpos:
                weight=G(r[:,1],h,.068)*S((sign*r[:,0]+.01)/.065)
                if .735<h<1.02:
                    weight*=.05+S((sign*r[:,0]-.073)/.084)*S((r[:,2]+.011)/.09)
                coeff.append(np.average(v,axis=0,weights=weight))
            factors.append(np.stack([np.interp(y,hpos,axis) for axis in np.array(coeff).T],axis=-1))
        vec=factors[0]+side[:,:,None]*(factors[1]-factors[0])
        vec+=S((y-1.258)/.148)[:,:,None]*(v[centre].mean(0)-vec)
        vectors.append(vec)
    result=[]
    for k,q in enumerate(poses):
        lag=trail*.75+.14*low
        vec=vectors[k]+lag[:,:,None]*(vectors[k-1]-vectors[k])
        vec+=.29*trail[:,:,None]*(vectors[k-2]-vectors[k-1])
        dx,dy,dz=vec.transpose(2,0,1)
        # The leading knee takes up the slack while the trailing leg is free
        # inside the cloth. The train drags at a different phase.
        damp=S((1.409-y)/.18)
        dz=dz*(1-damp*(.31+.32*back+.13*legs))
        dz+=.36*mx(dz,0)*front*legs+.22*np.minimum(dz,0)*back*legs
        dx=dx*(1-.62*trail)
        residual=.089*np.tanh(drift[k]/.089)*damp[:,:,None]
        rx,ry,rz=residual.transpose(2,0,1)
        p=pack(x+dx+.27*rx, y+(dy+.32*ry)*S(y/.14),z+dz+.32*rz)
        px,py,pz=p.transpose(2,0,1)
        for s in [-1,1]:
            toes=q[(actor[:,1]<.106)&(actor[:,0]*s>0)]
            toe=toes[toes[:,2].argmax()]
            shoe=G(px,toe[0],.135)*G(py,.065,.207)*front
            pz+=shoe*mx(0,toe[2]+.031-pz)
            py+=.027*shoe*S((toe[2]-.22)/.125)
        # Local support over the moving hands and legs, without dragging the
        # fabric back in when either hand swings behind her.
        support=sample(body_surface(q),[(1.64-py)*300,(px+.37)*300])
        press=front*S((1.271-py)/.146)*mx(support+.01-pz,0)
        pz+=.67*gauss(press,2,1.9)+.33*press
        # The moving hand also pulls fabric in the slip direction below it.
        # A damped upper envelope stops the cloth hooking back under a wrist.
        spread=maximum_filter(pz,(24,8),origin=(11,0),mode=('nearest','wrap'))
        bridge=gauss(mx(0,spread-pz-.014),3.3,2.18)
        pz+=front*G(py,.652,.131)*bridge*.76
        p+=.29*G(py,.8,.24)[:,:,None]*(gauss(p,1.6,1.81)-p)
        py[:]=mx(.003,py)
        result.append(p)
    return blur(np.array(result),(.398,0,0,0),mode='wrap')


def reach(base):
    """Drape the forearm from the original Blender contact and the moving,
    higher-resolution fingertips. Keep the material coordinates continuous
    across the grazing contact when Opal straightens her elbow.
    """
    c=np.load(tmp/'stand_reach.npy')
    result=[base]
    x,y,z=base.transpose(2,0,1)
    r0=resample(c[4])
    # The side of the sheet passes over her thumb. Spread the extra length
    # through the lower torso as the corner at her foot begins to lift.
    for k in range(1,12):
        q=stooped(D['reach'][k]);phase=k/11.
        f=S(phase)
        weight=S((1.422-y)/.17)
        drift=resample(c[4+3*k])-r0
        shift=.19*np.tanh(gauss(drift,2.,2.18)/.19)
        p=base+.24*shift*(weight*S(phase/.31)*S(y/.21))[:,:,None]
        px,py,pz=p.transpose(2,0,1)
        hand=q[(q[:,0]<-.036)&(q[:,1]>.625)&(q[:,1]<1.34)]
        tip=hand[hand[:,2].argmax()]
        fingers=hand[hand[:,2]>tip[2]-.041]
        cx,cy,cz=fingers.mean(0)
        load=S((tip[2]-.169)/.418)
        lift=.324*f
        right=arc(a,-.653,.979)
        sheet=right*S((1.447-y)/.623)*(.54+.46*S((y-.12)/.514))
        py+=lift*sheet
        # Uncrumple the rest pose in front of the moving knuckles.
        plain=gauss(p,2.89,3.35)
        band=arc(a,-.63,.91)*G(py,cy,.272)*weight*load
        p+=band[:,:,None]*(plain-p)
        px+=band*(-.012+.39*(.184*sin(a)-px))
        tp=tip[2]+.01
        d=py-cy
        lateral=(px-cx)/(.203-.046*load)
        vertical=d/np.where(d>0,.195-.044*load,.497+.35*load)
        reach=np.sqrt(lateral*lateral+vertical*vertical+.0125)
        cone=(tp-.166)*np.maximum(0,1.021-reach*.836)**1.28
        # Bridge across the elbow rather than following each contour of the
        # posed arm. Relax on the underside, with two fine oblique folds.
        alpha=S((ca-.007)/.6)*S((1.397-py)/.078)
        support=sample(body_surface(q),[(1.64-py)*300,(px+.37)*300])
        broad=.166+cone+.025*G(px,cx-.021,.063)*G(d,-.051,.119)
        extra=alpha*mx(0,broad-pz)
        pz+=S(phase/.32)*(.72*extra+.28*gauss(extra,2.,1.7))
        tension=G(px,cx-.04,.185)*S((cy-py)/.13)*S((py+.01)/.58)*front
        pz+=load*tension*(.017*sin(75*px+6*py)+.01*cos(118*px-4*py))
        stop=mx(0,support+.011-pz)*alpha*weight*S(phase/.22)*S((py-.22)/.205)
        pz+=.49*gauss(stop,2.05,1.57)+.51*stop
        # Material comes to rest on the palm and bridges the fingertips.
        pz+=gauss(mx(support+.006-pz,0)*alpha*weight*load,.74,.88)
        pz-=.014*f*G(py,.8,.093)*arc(a,-.798,.391)
        zpull=.044*f*arc(a,-.569,.735)*S((py-.06)/.383)*S((cy-py)/.467)
        pz+=zpull
        # Slack migrates to the outside of the forearm. A fan of tensile
        # ridges follows the moving contact to the belly, hip and elbow.
        falling=G(d,-.31,.462)*S((-d-.021)/.118)*front
        for theta,slope,depth,width in [(-.051,.096,.03,.017),(-.008,-.023,.021,.012),(.038,-.153,.031,.015),(.054,-.324,.02,.013)]:
            wave=px-cx-theta-slope*d+.009*sin(7*d+11*theta)
            pz+=S(phase/.8)*depth*falling*(G(wave,0,width)-.48*G(wave,.026,width*1.35))
        # At the dorsal side, folds taper into the thumb.
        lever=G(px,cx+.108,.086)*S((px-cx)/.074)*front
        for slope in [.25,.84,1.73]:
            pz+=load*.029*G(d+slope*(px-cx),-.006,.02)*lever
        pz+=.015*G(d,.038,.021)*G(px,cx-.024,.061)*load*front
        # Redistribute fabric along high-strain rings on the arm. Match the
        # original index outside contact to avoid dragging the other sleeve.
        s=np.linalg.norm(np.diff(p,axis=1),axis=-1)
        s=np.pad(np.cumsum(s,axis=1),((0,0),(1,0)))
        vals=i.copy().astype(float)
        for row in range(37,163):
            ran=np.arange(10,114)
            arcpos=s[row,ran]
            vals[row,ran]=np.interp(np.linspace(arcpos[0],arcpos[-1],len(ran)),arcpos,ran)
        offset=gauss(vals-i,3.61,1.94)*(.67*load*S((1.396-y)/.231)*S((y-.079)/.427))
        p=np.stack([map_coordinates(q,[j,i+offset],mode='grid-wrap',order=3) for q in p.transpose(2,0,1)],axis=2)
        p+=load*G(a,-.948,.515)[:,:,None]*S((1.398-y)/.257)[:,:,None]*(gauss(p,1.3,1.32)-p)
        py=p[:,:,1]
        py[:]=mx(.003,py)
        result.append(p)
    final=blur(np.asarray(result),(.51,0,0,0),mode='nearest')
    final[0]=base
    return final
def audit(v,closed):
    dif=np.linalg.norm(np.diff(np.concatenate([v,v[:1]]) if closed else v,axis=0),axis=3)
    print('step (mm) max each',np.round(dif.max((1,2))*1e3,1),'p99',np.round(np.percentile(dif,99)*1e3,1))
    for axis in (1,2):
        q=v if axis==1 else np.concatenate([v,v[:,:,:1]],axis=2)
        dist=np.linalg.norm(np.diff(q,axis=axis),axis=-1)
        print('edge (mm)',axis,np.percentile(dist*1e3,[1,50,95,99,100]).round(2),'longest',np.unravel_index(np.argmax(dist),dist.shape))
if __name__=='__main__' and 'motion' in sys.argv:
    base=np.load((tmp if '--draft' in sys.argv else root/'blender/up')/'standing_rest.npy').astype('d')
    walk=gait(base);audit(walk,True);save('walk',walk)
    arm=reach(base);audit(arm,False);save('reach',arm)

