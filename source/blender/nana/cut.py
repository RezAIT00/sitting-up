"""Local tailoring constraints in metres on the moving Blender samples."""
import numpy as np
from numpy import sin,cos,pi,exp,abs,sqrt
from scipy.ndimage import gaussian_filter as blur
from scipy.interpolate import PchipInterpolator

def smooth(a):
    a=np.clip(a,0,1)
    return a*a*(3-2*a)
def G(a,b,w):return exp(-((a-b)/w)**2)
def arc(a,b,w):return G(np.arctan2(sin(a-b),cos(a-b)),0,w)
def path(t,pts):return PchipInterpolator(*np.array(pts).T)(t)
def standing(v,t,u,f):
    # Tangential folds between the crown, left acromion and right wrist.
    x,y,z=v.transpose(2,0,1)
    a=(u-.5)*2*pi
    down=smooth((t-.12)/.172)
    foot=smooth((t-.736)/.264)
    body=smooth((t-.194)/.123)*smooth((.955-t)/.155)
    arm=1 if f<33 else (1-smooth((f-(44 if f>44 else 32))/10))
    front=smooth((cos(a)+.26)/.7)
    # Keep most simulated motion. Suppress the regular pre-pleats in the hanging area.
    avg=blur(v,(1.1,3.3,0),mode=('nearest','wrap','nearest'))
    v+=(avg-v)*(down*(.63-.31*foot))[:,:,None]
    x*=1-.092*down-.095*body-.141*G(t,.695,.141)*arm
    z*=1-.26*down+.26*foot
    # A shoulder which never comes back up, her weight on one hip.
    x+=.018*G(t,.43,.123)-.045*G(t,.653,.18)+.009*G(t,.82,.2)
    y+=.024*sin(a)*G(t,.26,.15)
    z-=.052*arc(a,-2.49,.57)*G(t,.304,.112)+.039*arc(a,2.45,.48)*G(t,.315,.077)
    z+=.043*G(t,.202,.11)-.021*G(t,.412,.141)
    # Asymmetrical arm positions. One elbow points back, the opposite arm hangs much lower.
    outer=G(t,.431,.071)*arc(a,-1.67,.48)
    x-=arm*.036*outer
    x+=arm*.021*G(t,.465,.093)*arc(a,1.62,.46)
    z+=arm*(-.065*outer+.051*G(t,.54,.14)*arc(a,1.51,.67))
    # Soft ridges receding into the chest where the hidden forearm comes across it.
    h=t-.55-.129*(a+.58)
    elbow=arc(a,-1.03,.56)*G(h,0,.047)
    wrist=arc(a,-.399,.19)*G(t,.57,.033)
    palm=arc(a,-.203,.208)*G(t,.578,.032)
    knuckles=0
    for i in range(4):
        knuckles+=G(a,-.262+.083*i,.047)*G(t,.592+i*.003,.009)
    z+=arm*(.055*elbow+.046*wrist+.047*palm+.011*knuckles)
    z+=arm*(.043*arc(a,1.04,.25)*G(t,.625,.068)+.014*arc(a,.91,.108)*G(t,.663,.014))
    x+=arm*.027*arc(a,1.27,.21)*G(t,.61,.052)
    # Stretch rays run from the crown to the loaded folds. Vary direction and depth.
    b=a+.21*sin(4*t-.96)+.058*sin(3*a+7*t)+.036*sin(5*a-6*t)
    lift=1-.76*G(t,.483,.094)*arc(a,-1.42,.63)
    dr=(.019*arc(b,-.673,.167)-.020*arc(b,-.859,.086)
        +.023*arc(b,.24,.25)-.013*arc(b,.515,.101)
        -.026*arc(b,.96,.145)+.017*arc(b,1.17,.201)
        +.020*arc(b,-1.23,.124)-.026*arc(b,-1.56,.183)
        +.012*sin(b*7+2.6*t)*smooth(-cos(a)*2)+.007*cos(13*b-3*t))
    dr*=lift*down*(.5+.56*sin(2.38*t))
    # Diagonal bias from the corner crossing her crown. The pull breaks off
    # to each side of the bridge before meeting the longer shoulder folds.
    ridge=a+.19*sin(3*a-6*t)-1.93*(t-.113)
    dr+=smooth(t/.066)*smooth((.274-t)/.111)*(
        .005*arc(ridge,.824,.157)-.007*arc(ridge,1.012,.124)
        +.005*arc(ridge,1.44,.093)-.003*arc(ridge,1.53,.091)
        -.005*arc(ridge,-.67,.086)+.006*arc(ridge,-.82,.149)
        +.0031*sin(7*a+22*t+sin(5*a))*arc(a,pi,1.73))
    notch=t+.022*a+.009*sin(3*a+10*t)
    dr+=.0031*(G(notch,.091,.007)-G(notch,.102,.005))*arc(a,.26,.76)
    # Shallow ripples tensioning across both elbows, cross-grain fold from storage.
    s=t+.052*a+.01*sin(4*a-12*t)
    dr+=arm*(.013*cos(98*s)*G(s,.411,.06)*arc(a,-1.32,.67)+.011*cos(134*(t-.078*a))*G(t-.078*a,.395,.055)*arc(a,1.25,.44))
    dr+=.0037*G(t,.608,.006)-.0032*G(t,.617,.008)+.002*G(t,.623,.012)
    crumple=G(t,.913,.098)
    dr+=crumple*(.015*sin(25*a+27*t+3*sin(a*7+6*t))+.011*sin(13*a+81*t+.5*sin(a*5)))
    x+=sin(a)*dr
    z+=cos(a)*dr
    # The raised corner is at her right shin. The long left back corner pools on the boards.
    y+=foot*(.149*arc(a,-1.19,.751)+.065*arc(a,-.68,.47)-.081*arc(a,.554,.537)-.03*arc(a,.006,.62))
    x+=foot*(.095*arc(a,2.14,.66)-.022*arc(a,-2.28,.753))
    z-=foot*(.192*arc(a,2.32,.63)+.032*(1-front))
    y+=foot**2*(.008*sin(8*a-8*t)+.018*cos(5*a+11*t))
    # Weight of her head carried forward and to her right. Head turn is animated at this pivot.
    crown=smooth((.284-t)/.119)
    x[:]=x*(1-.075*crown)-.04*crown
    z+=.058*crown
    # Tip the head down and cant it to one shoulder without lifting the back hem.
    angle=.245*crown;roll=.164*crown
    dy=y-1.467;dz=z-.117
    y[:]=1.467+dy*cos(angle)-dz*sin(angle)
    z[:]=.117+dz*cos(angle)+dy*sin(angle)
    dx=x+.04;dy=y-1.467
    x[:]=-.04+dx*cos(roll)-dy*sin(roll)
    y[:]=1.467+dy*cos(roll)+dx*sin(roll)
    # Cut bias and pressure darkening beneath the cloth.
    contact=(.267*G(t,.306,.046)*arc(abs(a),1.45,.51)+.179*outer+.122*G(t,.4,.147)*arc(a,.27,.98)
           +.194*elbow+.223*wrist+.262*palm+.141*G(t,.596,.09)*arc(a,1.19,.34)) * arm
    contact+=front*(.101*G(t,.085,.047)+.156*G(t,.135,.018)*G(a,0,.17)
             +.139*G(t,.111,.009)*G(abs(a),.287,.181))
    return (1-contact)*(1-.087*G(t,.613,.004))
def bedform(v,t,u,f):
    # Top edge travels up the back of the head. The centre fold goes over the nose
    # and under the chin. The corners wrap round the sides and fall down her back.
    x,y,z=v.transpose(2,0,1)
    k=f/16
    r=k*k*(3-2*k)
    phi=r*1.543
    p=(u-.5)*.996
    c=abs(p)
    side=np.sign(p)
    h=path(t,[(0,.71),(.031,.795),(.066,.865),(.081,.874),(.109,.845),(.137,.799),(.16,.76),(.19,.71),(.217,.663),(.245,.621),(.29,.558),(.41,.361),(.491,.258),(.555,.228),(.613,.208),(.79,.177),(1,.131)])
    nose=path(t,[(0,-.096),(.04,-.075),(.064,-.03),(.081,.03),(.099,.093),(.12,.127),(.14,.133),(.157,.144),(.173,.14),(.19,.137),(.21,.14),(.238,.117),(.263,.111),(.293,.133),(.355,.155),(.415,.18),(.47,.204),(.533,.258),(.62,.352),(.774,.484),(1,.76)])
    radius=path(t,[(0,.065),(.064,.075),(.115,.079),(.163,.082),(.196,.086),(.231,.09),(.26,.114),(.301,.181),(.338,.192),(.401,.198),(.489,.207),(.539,.201),(.62,.197),(.72,.247),(1,.35)])
    top=smooth((.293-t)/.088)
    depth=.12+.019*(1-top)
    # Tunable geodesic parameterisation. Concentrate vertices on the front of the head.
    q=c/radius
    theta=1.35*np.tanh(q*.74)+1.45*smooth((q-1.24)/2.93)
    l=side*radius*sin(theta)
    d=nose-depth*(1-cos(theta))
    # Loose wings behind the two ears instead of a flat cutoff.
    loose=smooth((q-1.32)/2.1)
    # Unroll the excess width vertically against the back and shoulder blades.
    # The two sides continue to the mattress instead of escaping horizontally.
    L=smooth((q-.97)/1.36)
    h-=.97*np.maximum(0,c-radius*.87)*L+.033*smooth((q-.98)/1.51)
    # Arc over the skull also runs between temples. Without this second
    # curvature the sheet forms a straight edge as the head turns face-on.
    cap=smooth((.177-t)/.079)
    dome=1-sqrt(1-.93*np.minimum(1.0,abs(l)/radius)**2)
    h-=.094*cap*dome
    d-=.35*(d-.023)*dome*cap
    start=path(t,[(0,-.139),(.093,-.116),(.161,-.096),(.24,-.07),(.332,-.032),(.56,.081),(1,.217)])
    wing=-.031*smooth((c-.164)/.28)+.007*cos(c*71+t*36)
    d+=(start+wing-d)*L
    guide=.075+.103*smooth((.709-h)/.201)+.011*G(h,.369,.102)
    l+=L*(side*guide-l)+side*.006*sin(57*p+29*t)*smooth((c-.069)/.093)
    h=np.maximum(h,.037+.093*G(d,-.252,.14))
    # Anatomy below the cotton. No open mesh or eye sockets.
    front=smooth((1.61-q)/.87)
    brow=.008*G(t,.127,.008)*G(abs(l),.031,.021)
    socket=-.008*G(t,.14,.0085)*G(abs(l),.03,.016)
    cheek=.007*G(t,.158,.012)*G(abs(l),.041,.015)
    bridge=.023*G(l,0,.014)*G(t,.158,.012)+.009*G(l,.001,.011)*G(t,.146,.019)
    nostril=.006*G(abs(l),.013,.008)*G(t,.166,.005)
    jaw=.01*G(l,0,.031)*G(t,.202,.012)-.006*G(l,0,.046)*G(t,.226,.011)
    d+=front*(cheek+brow+socket+bridge+nostril+jaw+.004*G(l,0,.019)*G(t,.181,.005))
    # The two hanging corners pull from opposite sides of the face.
    d+=G(t,.207,.084)*(.012*G(l+.18*(t-.169),-.056,.009)-.009*G(l+.18*(t-.169),-.044,.008)
       +.009*G(l-.27*(t-.182),.061,.009)-.005*G(l-.27*(t-.182),.051,.006))
    l+=.017*side*G(t,.229,.047)*smooth((q-.44)/.76)
    l+=.008*smooth((h-.634)/.23)
    stretch=.011*sin(30*t+42*p)+.013*sin(17*t+43*p)
    cord=p+.052*sin(4*t+9*p)+.006*sin(t*13)
    fold=(.016*cos(cord*53+3*t)+.009*sin(cord*108+4*t)+.006*cos(cord*159+7*t))
    drag=smooth((t-.151)/.144)*smooth((.64-t)/.153)
    d+=drag*front*fold+stretch*loose
    l+=drag*side*(1-front)*fold*.47
    d+=.004*cos(183*p+21*t)*smooth((q-.36)/.83)
    # Both forearms fall to her knees. Radius, phalanges and crease over the wrist.
    palms=0
    for s in [-1,1]:
        hand=G(l,s*(.094+.024*s),.048)*G(t,.512+.01*s,.037)*front
        palms+=hand
        for n in range(4):
            knuckle=G(l,s*(.069+.0163*n+.024*s),.0092)*G(t,.537+.01*s-.004*n,.009)
            h+=.009*knuckle*front
        h+=.032*hand
        d+=.026*hand+.024*G(p,s*.169,.048)*G(t,.422,.066)
    # Let the surplus behind each shoulder fall in a single layer. The far edge
    # runs obliquely down the back. With independent ripples in t and p it would
    # double back several times at the acromion, leaving slivers in the light.
    wing=smooth((q-.93)/.96)*smooth((.525-t)/.136)
    back=-.141+.254*t+.482*t*t-.081*c
    d+=wing*(back-d)
    arc_depth=d+.032*sin(7*h+side)-.043*(h-.47)
    guide=.078+.102*smooth((.698-h)/.202)+.012*G(h,.383,.115)
    guide-=.066*smooth((-d-.058)/.126)*smooth((.702-h)/.17)
    rolls=.014*sin(78*arc_depth+.11*side)+.007*cos(142*arc_depth+.7)
    smoothEdge=smooth((.43-t)/.203)*smooth((c-.071)/.11)
    l+=wing*(side*(guide+rolls*smooth((.738-h)/.225))-l)
    # Roll the selvedge and keep its shadow shallow.
    l-=side*wing*.003*G(t,.006,.008)
    for field in [l,h,d]:
        field+=smoothEdge*(blur(field,(1.3,1.35))-field)
    # Rotate the fitted centre around the hip joint. Preserve the trailing simulation
    # on the two wings until the last few centimetres leave the mattress.
    h-=.12
    Y=.12+h*sin(phi)+d*cos(phi);Z=-h*cos(phi)+d*sin(phi)
    Y+=.036*(1-r)*G(t,.16,.065)
    weight=smooth((.681-t)/.17)*smooth(k/.35)
    # Use existing simulation for the lap during the swing to avoid lifting her legs.
    weight*=smooth((r+.188-smooth((t-.33)/.225)*.655)/.508)
    # Horizontal drag toward the lap as the torso finishes its travel.
    Z+=.043*sin(r*pi)*smooth((t-.288)/.196)
    Y+=.018*G(t,.433,.089)*sin(r*pi)
    detail=v-blur(v,(2,2,0))
    D=.29*smooth((t-.215)/.14)*(1-.92*wing)
    x[:]+=weight*(l-x+D*detail[:,:,0])
    y[:]+=weight*(Y-y+D*detail[:,:,1])
    z[:]+=weight*(Z-z+D*detail[:,:,2])
    # Calf and ankle clearance under the free edge, allowing for the splay at the feet.
    pad=smooth((z-.446)/.117)*smooth((.872-z)/.126)
    y+=pad*np.maximum(0,.131*G(abs(x),.084,.077)+.012-y)
    # The shorter ankle is turned out. The end fold lies against the shins,
    # with the front edge several centimetres behind the first toe joints.
    snug=smooth((z-.539)/.151)*smooth((.286-abs(x))/.105)
    edge=.016+.101*G(abs(x),.088,.071)+.008*G(abs(x),.089,.042)-.009*G(x,0,.039)
    y+=snug*(edge-y+.47*(y-blur(y,2.5)))
    z-=snug*(.025+.039*smooth((.014-x)/.085)+.004*sin(41*x+18*t))
    # A pressed fold bridging the gap over both shins. The two ankles still
    # lift the selvedge locally, without tracing the entire length of each leg.
    bridge=smooth((z-.268)/.127)*smooth((.716-z)/.098)*smooth((.155-abs(x))/.056)
    bridge*=smooth((y-.036)/.079)
    floor=.153+.038*G(z,.368,.171)+.007*sin(32*z+8*x)-.018*G(x+.114*z,.047,.065)
    y+=bridge*(.87*np.maximum(0,floor-y)+.38*(blur(y,(1,4))-y))
    # The four pillow corners twist under her. Keep a tiny air gap over their crests.
    A=(z+.63)/.269;B=x/.369;F=(np.maximum(0,1-A*A)*np.maximum(0,1-B*B))**.405
    safe=(.065+.014*A*B+F*(.096-.082*G(z,-.65,.13)*G(x,0,.141)))*smooth((1.122-np.maximum(abs(A),abs(B)))/.112)
    y+=np.maximum(0,safe-y)
    return 1-weight*(.22*palms+.16*brow/.008-.28*socket/.008+.13*G(t,.162,.019)*G(p,0,.029))
