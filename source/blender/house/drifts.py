"""Snow crust, boot tread and bare pressure relief. Geometry and colour share one field."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from surfaces import *
from pressure import pressure, smooth
from scipy.spatial import Delaunay
from scipy.interpolate import PchipInterpolator
rand(6319)
rg=np.random.default_rng(7130)
# Locations are written uphill to the threshold. Right angles and stride are
# shortened on the step. No corresponding departure prints.
path=np.array([(5.32,-.228),(5.48,-.491),(5.29,-.849),(5.47,-1.252),
 (5.295,-1.688),(5.476,-2.091),(5.294,-2.486),(5.522,-2.916),
 (5.421,-3.346),(5.689,-3.76),(5.605,-4.178),(5.897,-4.564),
 (5.874,-5.006),(6.204,-5.349),(6.24,-5.804),(6.598,-6.086),
 (6.711,-6.542),(7.107,-6.724),(7.271,-7.148),(7.685,-7.315),
 (7.88,-7.678),(8.328,-7.788),(8.545,-8.104),(8.949,-8.145)])
steps=[]
def addstep(x,y,i,boot,sign,theta,fill):
    s=np.sin(theta);c=np.cos(theta)
    steps.append((x,y,boot,sign,c,s,fill,i))
for i,(x,y) in enumerate(path):
    sign=2*(i%2)-1
    theta=-np.arctan((path[max(i-1,0),0]-path[min(i+1,len(path)-1),0])/(path[max(i-1,0),1]-path[min(i+1,len(path)-1),1]))
    if i==0:theta=.05
    if i==len(path)-1:theta=.98
    addstep(x,y,i,False,sign,theta-sign*rg.uniform(.055,.195),rg.uniform(.105,.29) if i<=6 else rg.uniform(.275,.573))
# The earlier, longer stride has nearly disappeared.
for i,(x,y) in enumerate([(5.747,-.305),(5.939,-.915),(5.72,-1.572),(5.99,-2.101),
    (5.794,-2.726),(6.102,-3.371),(6.083,-4.015),(6.446,-4.62),(6.461,-5.304),
    (6.953,-5.726),(7.112,-6.294),(7.701,-6.64),(8.01,-7.16),(8.672,-7.304),(8.996,-7.698)]):
    sign=2*(i%2)-1
    theta=.06+1.02*smooth((i-3)/11)-sign*.117
    addstep(x,y,i,True,sign,theta,rg.uniform(.71,.88))
def field(x,y):
    dz=np.zeros_like(x);mix=dz.copy();wear=mix.copy()
    for a,b,boot,sign,c,s,fill,i in steps:
        m=(abs(x-a)<.235)&(abs(y-b)<.235)
        if not m.any():continue
        u=x[m]-a;v=y[m]-b
        d,t,w=pressure((u*c+v*s)*sign,-u*s+v*c,boot,fill,i)
        dz[m]+=d;mix[m]+=t;wear[m]+=w
    return dz,mix,wear
def weave(x,y):
    return .42*np.sin(x*1.6-y*.7+np.sin(3*y))+.29*np.sin(x*4+y*1.09+np.cos(2*x))+.17*np.cos(x*9.7+y*3.92+1.7*np.sin(y*4+x))+.12*np.sin(x*14-y*12.4+np.cos(16.1*y))
def yard(x,y):
    a=weave(x*.57,y*.67);b=weave(x*2.3,y*1.57)
    dx=abs(x-3.6)-3.6;dy=abs(y-5.1)-5.1
    house=np.maximum(np.maximum(dx,dy),0)
    steps=abs(x-5.413)<.826
    drift=.098*np.exp(-((house-.14)/.55)**2)*(.82+.42*a)
    drift+=.14*np.exp(-((x-8.875-.07*b)/.35)**2)*(.83+.32*weave(x,y*1.3))
    drift+=.07*np.exp(-((x-3.57)**2+(y+5.16)**2)/.75)
    drift+=.097*np.exp(-((y+1.78)/.56)**2)*smooth((abs(x-5.43)-.71)/.25)
    drift+=.14*np.exp(-((x+3.)/.48)**2)
    drift+=.095*np.exp(-((y+10.2)/.55)**2)
    z=-.271+.034*a+.015*b+.006*weave(x*5.3,y*4.1)+drift
    z-=.015*np.exp(-((x-5.46)/.86)**2)*smooth(-y-2)
    z=np.where((y>-2.85)&(y<-1.87)&steps,np.minimum(z,-.244),z)
    return z*(1-smooth((x-9.05)/.27))-.325*smooth((x-9.05)/.27)
def porch(x,y):
    drift=.065*smooth((-y-1.31+.11*np.sin(x*4+y*6))/.64)+.048*smooth((abs(x-3.65)-2.72)/.55)
    drift+=.018*np.exp(-((x-3.67)**2+(y+1.13)**2)/.33)
    drift+=.034*np.exp(-((x-5.46+.05*np.sin(6*y))/.46)**2)
    d=(.83+.31*weave(x*2,y*2.1))*drift+.0105*weave(x*3.09,y*4.78)+.003*weave(x*9.4,y*16)
    return -.055+d+.0045*smooth(-y*1.26)*np.exp(-((x-5.46)/.9)**4)+.011*np.exp(-((x-5.4)/.321)**4-((y+.443)/.4)**4)-.007*smooth((y+.54)/.29)
def grain(n):
    h=stan(g(scan('white_plaster_02',n)))
    sparkle=fld(n,1)
    d=fld(n,34,1.7)+.37*fld(n,9)+.93*fld(n,123)
    k=stan(g(scan('concrete_floor_worn_02',n)))
    tone=np.array([228,232,233],dtype='f')+rgb(h*2.1+k*1.9+sparkle*2.32+2.98*d)
    r=sat(.63-.37*d-.25*k)*92+44+22*h+10*sparkle-56*sat((sparkle-1)*2.1)
    return tone,np.clip(r,16,192),h*.22+.32*k+sparkle*.6+d*1.33
def stamp(p,n,a,b,w,h):
    x,y=xy(n);x=x*w+a;y=y*h+b
    dz,d,v=field(x,y)
    c,r,height=grain(n)
    d=sat(d*(1+.12*fld(n,2.25)+.06*fld(n,9)))
    m=sat((d+.03*v)*1.12)
    tint=[91.,74.,56.] if p=='bare' else [73.,53.,36.]
    c-=rgb(m)*np.array(tint,dtype='f')
    setmaps(p,c,r*(1-.65*m)+12*m,height+dz*393,.128)
    print(p,len(steps),'prints',flush=True)
def grid(a,b,c,d,step,jitter=True):
    x,y=np.meshgrid(np.linspace(a,c,int((c-a)/step+1.51)),np.linspace(b,d,int((d-b)/step+1.51)))
    p=np.stack([x.ravel(),y.ravel()],axis=1)
    if jitter:
        m=(p[:,0]>a)&(p[:,0]<c)&(p[:,1]>b)&(p[:,1]<d)
        p[m]+=rg.uniform(-.28*step,.28*step,(m.sum(),2))
    return p
def triang(name,bounds,coarse):
    a,b,c,d=bounds
    pts=[grid(a,b,c,d,coarse)]
    isyard=name=='drifts'
    if name=='blow':
        # Finer tessellation only where wind has scoured snow down to
        # the timber in front of the door. Do not subdivide hidden boards.
        lip=grid(4.16,-1.58,6.47,-.022,.0094,False)
        lip+=np.random.default_rng(3430).uniform(-.00295,.00295,lip.shape)
        X,Y=lip.T
        mat=(abs(X-5.42)<.451)&(abs(Y+.404)<.286)
        deck=np.where(mat,-.034,-.049)
        rem=np.abs(porch(X,Y)-deck)
        pts.append(lip[(rem<.0043)&(abs(X-5.416)>.218)])
    if isyard:
        for i,j,k,l,res in [(-1.5,-2.4,7.2,0,.178),(-1.6,0,0,10.2,.196),(7.2,0,9.35,10.2,.16),(0,10.2,7.2,11.2,.165),(-1.,1.77,0,3.44,.075),(8.33,-10.,9.35,17.,.139),(2.2,-7.2,6.5,-2.27,.156)]:
            pts.append(grid(i,j,k,l,res))
        for box in [(0,0,7.2,10.2),(-.6,2.02,0,3.10)]:
            i,j,k,l=box
            pts.extend((grid(i,j,i,l,.113,False),grid(k,j,k,l,.113,False),grid(i,j,k,j,.113,False),grid(i,l,k,l,.113,False)))
    for x,y,boot,sign,C,S,fill,i in steps:
        if a<x<c and b<y<d:
            if boot:xy=grid(-.111,-.196,.111,.196,.018)
            else:
                step=.008 if isyard else .0058
                xy=grid(-.08,-.144,.08,.14,step)
                xy=np.vstack([xy,grid(-.062,.053,.066,.13,.0047 if isyard else .0036)])
            pts.append(xy@np.array([[C,S],[-S,C]])+[x,y])
    p=np.concatenate(pts)
    x,y=p.T
    m=(x>=a)&(y>=b)&(x<=c)&(y<=d)
    if isyard:m&=~(((x>0)&(x<7.2)&(y>0)&(y<10.2))|((x>-.6)&(x<=0)&(y>2.02)&(y<3.1)))
    p=np.unique(np.round(p[m],5),axis=0)
    x,y=p.T
    tri=Delaunay(p).simplices
    if isyard:
        tx,ty=p[tri].mean(axis=1).T
        tri=tri[~(((tx>0)&(tx<7.2)&(ty>0)&(ty<10.2))|((tx>-.6)&(tx<0)&(ty>2.02)&(ty<3.1)))]
    z=yard(x,y) if isyard else porch(x,y) if name=='blow' else -.126+.014*weave(x*3,y*4)
    dz,t,r=field(x,y)
    if isyard:z+=dz
    if name=='stoop':z=np.maximum(-.172,z+dz)
    if name=='blow':
        # Small scallops and wind-cracked fines where boards show through.
        fringe=smooth((.012-abs(z+.049))/.008)*smooth((abs(x-5.41)-.248)/.12)
        z+=fringe*.00275*weave(27*x+11*y,26*y-7*x)
        mat=(abs(x-5.42)<.451)&(abs(y+.404)<.286)
        # The first two impressions compress snow on coir. Do not let the
        # bright surface of the underlying mat cut through the heel or pads.
        track=smooth((.27-abs(x-5.409))/.11)*smooth((.77+y)/.116)
        z=np.maximum(z,-.072+.058*track+.004*weave(x*6,y*4))+dz*.67
        z=np.where(mat&(track>.37),np.maximum(-.032,z),z)
        z=np.where((abs(x-5.42)<.33)&(y>-.178),np.minimum(z,-.019),z)
    coords=np.column_stack((x,y,z))
    print(name,len(p),len(tri),np.min(z),np.max(z),flush=True)
    np.savez_compressed(HERE/(name+'.npz'),p=coords.astype('f'),f=tri)
if __name__=='__main__':
    for name,box,res in [('drifts',(-12.,-12.6,9.35,22.6),.469),('blow',(.412,-1.934,6.928,-.018), .037),('stoop',(4.607,-2.245,6.204,-1.926),.039)]:
        triang(name,box,res)
    if 'mesh' in sys.argv:sys.exit(0)
    stamp('bare',(1024,2048),4.34,-10.,5.,8.)
    stamp('arrival',(1024,2048),4.68,-2.27,1.51,2.29)
    setmaps('crust',*grain(1024),.126)
    n=1024
    y,x=xy(n)
    plank=stan(g(scan('brown_planks_03',n)))
    # Expose only one weathered board face per piece of timber.
    plank=rs(plank[:,165:237],(n,n))
    chip=stan(g(scan('wood_table_worn',n)))*.61+fld(n,1.4,57)*.19+fld(n,13,5)*.66+fld(n,4,19)*.37+plank*.39
    paint=sat((chip+.36)*2)
    stain=stan(g(scan('concrete_floor_worn_02',n)))
    exposed=[98,76,59]+rgb(plank*12+stain*14+fld(n,2,10)*4)
    coat=[103,111,111]+rgb(plank*5+stain*8+chip*2)
    setmaps('slateboard',exposed+rgb(paint)*(coat-exposed),93+chip*18+stain*13,plank+chip+paint*1.2,.122)
    bark=stan(g(scan('tree_bark_03',n)))
    setmaps('maple',[58,50,44]+rgb(14*bark+4*fld(n,9)),np.clip(91+52*bark,35,160),bark,.58)
    setmaps('glaze',[138,151,156]+rgb(18*bark+11*fld(n,51)),np.clip(44+bark*12+fld(n,9)*9,8,95),bark*.17+fld(n,19),.17)
    n=512;x,y=xy(n)
    fiber=fld(n,1)+.48*fld(n,1.3,8)+.32*fld(n,9)+.34*fld(n,44)
    rim=sat((np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))-.031)*362)
    oval=sat((.767-np.hypot((x-.5)*2,(y-.5)*2))*42)
    pole=sat(np.cos(18*np.arctan2(y-.5,x-.5))*1.4)
    def snowmask(n,x,y,base):
        z=porch(x,y)-base
        salt=.096*fld(n,5)+.055*fld(n,1)+.046*fld(n,2)+.06*fld(n,13)
        return sat((z+.007)*53+salt*.705+.384)
    mask=snowmask(n,4.969+x*.902,-.69+y*.572,-.034)
    mat=[57,47,37]+rgb(18*fiber+rim*(25+22*oval+15*pole*(1-oval)))*[1.18,.9,.64]
    setmaps('brushmat',mat+rgb(mask)*([227,231,233]-mat)+rgb(fiber*6),188+18*fiber-87*mask,fiber,.28)
    # Snow feathers down into the wood grain on the perimeter of each drift.
    n=(4096,1024);x,y=xy(n);x=.412+x*6.516;y=-1.934+y*1.934
    mask=snowmask(n,x,y,-.049)
    knot=stan(g(scan('wood_table_worn',n)))
    board=np.floor((x-.412)/.1018)
    fissure=sat((.052-abs(np.mod(x-.412,.1018)-.0509))*180)
    dust=fld(n,1)*.72+fld(n,3,10)*.16+fld(n,11)*.36
    pigment=knot*10+fld(n,1.67,16)*7+np.cos(board*2.111)*6+7*dust
    wood=([82,79,73]+rgb(pigment))*rgb(.65+.35*fissure)
    setmaps('frozenboard',wood+rgb(mask)*([226,230,233]-wood)+rgb(dust*5),74+mask*24+18*dust,mask*5+dust+knot+fissure*3,.127)
    print('Done')
