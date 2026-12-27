"""Pose the MHR LOD0 dominant hand. All rig targets are in millimetres relative
to the prop, including the curved grip surfaces and the small separation the
thumbnail needs at the eyelid. Texture is the unmodified cold.png photograph.
"""
import sys, struct, gzip
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from PIL import Image
sys.path.insert(0,str(Path(__file__).parent))
from opal_rig import p,ROOT,axis
P=(p-p[41])/.00915*10
Y=axis(P[55]);Z=axis(np.cross(P[44]-P[56],Y));X=axis(np.cross(Y,Z))
R=np.stack([X,Y,Z]);P=P@R.T
b=np.load(ROOT/'downloads/NANA/mhr_lod0_compact.npz')
V=(b['base_shape']*10-p[41]/.00915*10)@R.T
T=b['faces']
sub=(V[:,1]>-80)&(np.linalg.norm(V,axis=1)<230)
ids,T=np.unique(T[sub[T].all(1)],return_inverse=True)
T=T.reshape(-1,3).astype('i4');V=V[ids]
idx,wt=b['skin_indices'][ids],b['skin_weights'][ids]
n=len(ids)
def unit(x):return x/np.maximum(1e-8,np.linalg.norm(x,axis=-1,keepdims=True))
def sat(x):return np.clip(x,0,1)
def sm(x):
    k=sat(x)
    return k*k*(3-2*k)
def norm(a):return np.linalg.norm(a,axis=-1)
def bell(x,c,w):return np.exp(-((x-c)/w)**2)
def lateral(X,Y,s=1):
    Y=axis(Y);Z=axis(np.cross(X,Y))
    return np.stack([np.cross(Y,Z),Y,s*Z],1)
def dorsal(Z,Y,s=1):
    Y=axis(Y);X=axis(np.cross(Y,Z))
    return np.stack([s*X,Y,np.cross(X,Y)],1)
def normals(V,T):
    q=V[T];faces=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    d=np.zeros_like(V)
    for i in range(3):np.add.at(d,T[:,i],faces)
    return unit(d),norm(faces)*.5
def neighbours(T):
    a,b=T.ravel(),np.roll(T,-1,1).ravel()
    m=coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)).tocsr()
    m=m+m.T
    return m.multiply(1/m.sum(axis=1)).tocsr()
W=neighbours(T)
digits=[56,52,48,44,61]
nail=axis(np.array([-.65,-.75,.145]))
def restframe(j,k):
    d=P[j+k+1]-P[j+k]
    return dorsal(nail if j==61 else [0,0,1],d)
# The two sides of each digit projected onto their own corresponding columns.
# Stroke positions are the knuckle, PIP, DIP and the free edge of the nail.
back=[
[[304,484],[267,284],[260,158],[260,60]],
[[411,479],[398,260],[391,117],[394,11]],
[[502,512],[512,300],[509,163],[511,63]],
[[593,559],[619,386],[632,298],[640,196]],
[[199,718],[148,618],[98,510],[57,400]]]
palm=[
[[1233,444],[1248,272],[1257,146],[1260,59]],
[[1121,459],[1120,239],[1122,120],[1125,10]],
[[1005,470],[1003,285],[1000,158],[1002,57]],
[[915,538],[890,389],[879,293],[874,196]],
[[1297,727],[1366,620],[1412,510],[1481,409]]]
def project():
    x,y,z=V.T
    # Isolate the two sides along the silhouette, not through a fingernail.
    normal,area=normals(V,T)
    facing=normal[:,2].copy()
    uv=np.array([np.stack([400+4.22*x,864-4.42*y],1),np.stack([1106-4.0*x,859-4.59*y],1)])
    redness=.14*bell(y,72,17)
    cuticle=np.zeros(n)
    groove=np.zeros(n)
    tip=np.zeros(n)
    for f,j in enumerate(digits):
        influence=wt.copy()
        influence[(idx<j)|(idx>j+3)]=0
        lengths=norm(np.diff(P[j:j+4],axis=0))
        lengths=np.r_[0,lengths.cumsum()]
        a=axis(P[j+3]-P[j])
        d=(V-P[j])@a
        w=sm(influence.sum(1)*1.68)*sm((d+19)/23)
        w=np.maximum(w,(influence.sum(1)>.5)*sm((d+6)/20))
        t=np.interp(d,lengths,np.arange(4))
        centre=np.array([np.interp(t,np.arange(4),r) for r in P[j:j+4].T]).T
        lateral=axis(np.cross(a,nail if j==61 else [0,0,1]))
        across=(V-centre)@lateral
        distal=sm(t-1.6)
        across-=distal*(1.1 if f==4 else -.8 if f>1 else 0)
        local=normal@np.cross(lateral,a)
        facing+=(local-facing)*w
        for side,refs in enumerate((back,palm)):
            trace=np.array(refs[f])
            target=np.stack([np.interp(t,np.arange(4),r) for r in trace.T],1)
            # Allow space for the lateral folds on both sides of each joint.
            grad=np.gradient(trace.astype(float),axis=0)
            tangent=unit(np.stack([np.interp(t,np.arange(4),r) for r in grad.T],1))
            radius=([48,47,46,39,45][f]*(1-.24*distal))
            amount=radius*np.tanh(across*5.36/radius)*(1-2*side)
            target+=np.stack([-tangent[:,1],tangent[:,0]],1)*amount[:,None]
            target-=tangent*sm((t-2.64)/.4)[:,None]*np.abs(amount[:,None])*.49
            if j==61:target-=tangent*3
            uv[side]+=(target-uv[side])*w[:,None]
        redness+=w*(.112*bell(t,1,.24)+.072*bell(t,1.97,.23)+.098*sm((t-2.17)/.59))
        cuticle=np.maximum(cuticle,w*sm((t-2.24)/.13)*sm((local-.53)/.20))
        # DIP flexion line curves round the pad. It fades before it
        # reaches the base of the nail. Vary its depth with flexion.
        joint=d-lengths[2]+.016*across*across+.13*across
        fold=bell(joint,.87,1.28)+.33*bell(joint,-1.46,.75)
        if j==61:
            # With a bent thumb, put the join at the flexion crease.
            # The rest of the phone grip shows the pads of the four fingers.
            thumbcap=(w>.42)&(joint>-.36)
        groove+=fold*w*(.53+.47*sm((.85-local)/1.28))
        tip+=w*sm((t-2.03)/.52)*(1-.72*sm((local-.31)/.54))
    # Use continuous charts at the palm webbing. Constrain every UV to the
    # interior of the photographed hand, including steeply viewed finger sides.
    for i in range(2):facing=.57*facing+.43*(W@facing)
    for s in [0,1]:
        x,y=uv[s].T
        u=y>363
        lb=([239,237,173,121,180,283,290],[890,897,892,937,957,971,970])[s]
        ub=([635,613,610,579,562,545,544],[1280,1274,1325,1331,1245,1221,1221])[s]
        levels=[363,474,581,723,800,881,1024]
        thumb=wt.copy();thumb[(idx<61)|(idx>64)]=0;allow=thumb.sum(1)<.42
        x[u&allow]=np.clip(x[u&allow],np.interp(y,levels,lb)[u&allow],np.interp(y,levels,ub)[u&allow])
        y[:]=np.clip(y,9,1017)
    # Continue the palm chart around the thenar eminence. This moves the
    # texture seam off the lit pad and keeps the bent web off the backdrop.
    x,y,z=V.T
    thenar=sm((-x-8)/17)*sm((-z-4)/15)*sm((57-y)/13)
    facing+=(np.minimum(facing,-.92)-facing)*thenar
    # Preserve area across the thumb joint rather than projecting onto a
    # single contour line on the edge of the nail chart.
    web=sm((-x-4)/11)*sm((60-y)/18)*sm((-z+5)/12)*sm((y+9)/16)
    plane=np.stack([1110-3.18*x-.875*z,845-3.69*y+1.18*z],1)
    uv[1]+=(plane-uv[1])*web[:,None]
    for i in range(3):facing=.52*facing+.48*(W@facing)
    for s in [0,1]:
        u,v=uv[s].T
        heights=[562,600,660,708,760,804,866,1024]
        if s==0:
            bound=np.interp(v,heights,[76,106,137,164,196,232,285,295])
            u[:]+=np.maximum(0,bound-u)*sm((v-554)/45)
        else:
            bound=np.interp(v,heights,[1432,1395,1365,1323,1287,1252,1214,1211])
            u[:]-=np.maximum(0,u-bound)*sm((v-564)/52)
    side=(facing[T].mean(1)<-.205).astype('i4')
    phone=(thumbcap[T].sum(1)<2).astype('i4')
    # A common index buffer can carry both cuts. Split a shared vertex
    # where either cut passes, but keep normals and position continuous.
    comb,T2=np.unique(T+(side+2*phone)[:,None]*n,return_inverse=True)
    # Sample the source solely for fitting UVs. The same image goes into
    # the game untouched. Keep mip samples on the skin at the free nail edge.
    pixels=np.asarray(Image.open(ROOT/'blender/nana/cold.png'))[:,:,:3].astype(np.int16)
    red,green,blue=np.moveaxis(pixels,2,0)
    skin=(red>green+8)&(red>blue+14)
    safe=distance_transform_edt(skin)>6
    near=distance_transform_edt(~safe,return_distances=False,return_indices=True)
    ix,iy=np.rint(uv).astype(int).transpose(2,0,1)
    margin=~safe[iy,ix]
    uv[margin]=near[:,iy[margin],ix[margin]][::-1].T
    # Compensate for the different albedos of the palm and back along
    # shared chart edges. Smooth the gain one vertex beyond each seam.
    seams=[np.unique(T+s[:,None]*n)%n for s in (side,phone)]
    amount,cap=[np.bincount(c,minlength=n)==2 for c in seams]
    ix,iy=np.rint(uv).astype(int).transpose(2,0,1)
    light=(pixels[iy,ix].astype(float)+13.)**2
    ratio=np.clip(light.mean(0)/light,.68,1.35)
    def charts(sides,edge):
        match=ratio.copy()
        for s in (0,1):
            gain=(ratio[s]-1)*edge[:,None]
            match[s]=1+gain+(~edge[:,None])*.74*(W@gain)
        tex=uv[sides,comb%n]/[1536,1024]
        tex[:,1]=1-tex[:,1]
        return tex,match[sides,comb%n]
    common=charts(comb//n%2,amount)
    phoneMap=charts(comb//(2*n),cap)
    tones=np.stack([.98+.075*redness,.974-.64*redness,.97-.54*redness],1)
    tones+=np.array([.01,.06,.057])*cuticle[:,None]
    # Colour is attached to the skin in the neutral pose so it stays
    # on the same part of the palm through all eleven actions.
    x,y,z=V.T
    pad=sm((7-z)/18)*sm((99-y)/25)
    heel=(bell(x,-24,19)*bell(y,30,25)+.8*bell(x,23,17)*bell(y,23,24))*pad
    pale=bell(x,4,19)*bell(y,47,26)*pad
    flow=bell(x,9+.12*y+1.84*np.sin(.13*y),2.09)
    flow+=.69*bell(x,-14+.26*y-1.36*np.sin(.17*y),1.61)
    flow*=bell(y,2,18)*pad
    tones+=heel[:,None]*[.09,-.109,-.062]+pale[:,None]*[.04,.106,.115]
    tones+=tip[:,None]*[.127,-.145,-.101]-flow[:,None]*[.149,.051,-.043]
    tones-=groove[:,None]*[.151,.206,.179]
    return comb%n,T2.reshape(-1,3),common,phoneMap,tones,groove
vertex,tri,common,phoneMap,tones,groove=project()
def pose(wrist,X,Y,fingers,thumb,nails,hand=1):
    frame=lateral(X,Y,hand)
    matrix=np.repeat(frame[None],127,axis=0)
    D=np.tile(wrist,(127,1)).astype(float)
    for j,points in zip(digits,fingers+[thumb]):
        a=np.array(points,dtype=float)
        for k in range(3):
            along=a[k+1]-a[k]
            if j==61: r=dorsal(nails[k],along,hand)
            else: r=lateral(frame[:,0],along,hand)
            ratio=norm(along)/norm(P[j+k+1]-P[j+k])
            R=(r*np.array([1.035,ratio,1.05]))@restframe(j,k).T
            matrix[j+k]=R;D[j+k]=a[k]-R@P[j+k]
        matrix[j+3]=R;D[j+3]=D[j+2]
    out=np.sum((np.einsum('nkij,nj->nki',matrix[idx],V)+D[idx])*wt[:,:,None],axis=1)
    mask=sm((np.sum(wt>.08,axis=1)-1)*.75)
    # Round only the skin at strongly flexed joints. Leave the nails and pores sharp.
    for i in range(5):out+=(W@out-out)*(.43*mask[:,None]+.039)
    return out,frame
def flat(q,x0,x1,y0,y1,half):
    x,y,z=q.T
    near=np.minimum.reduce([x-x0,x1-x,y-y0,y1-y])+5
    # The fingers sit behind card stock, with the thumb alone on the front.
    if x0==-105:
        side=np.where(idx[:,0]>=61,1.,-1.)
        z+=side*sm(near/4)*np.logaddexp(0,(half+.10-z*side)*3)/3
        return
    if x0==-36:
        # The four flexed fingers wrap round the glass, while the thumb
        # comes over the opposite edge. Keep the middle behind the case.
        beak=sm((8.9-abs(z))/3.4)
        # A broad flattened patch against the metal edge. The opposing
        # thumb rests on the glass, the little finger supports the base.
        out=np.maximum(0,np.where(x>0,36.33,38.2)-abs(x))*sm((abs(x)-23)/9)
        x+=np.sign(x)*out*beak*sm((84-abs(y))/8)
        inner=sm((40-abs(x))/3)*sm((82-abs(y))/5)
        rear=np.where((idx[:,0]>=62)|((x>26)&(z>0)),1.,-1.)
        z+=rear*inner*np.maximum(0,half+.31-z*rear)
        z-=(idx[:,0]>=63)*sm((x+40)/5)*sm((-y-47)/13)*np.minimum(2.6,np.maximum(0,z-4.49))*.94
        # Thin shell contact, with enough clearance for the chord of
        # each triangle passing round the corner of the screen.
        side=sm((x-23)/9)
        x+=side*sm((6.4-abs(z))/1.63)*np.maximum(0,36.29-x)
        return
    side=np.where(z>=0,1.,-1.)
    push=half+.05-np.abs(z)
    z+=side*sm(near/1.2)*np.logaddexp(0,push*2)/2
def torch_radius(a):
    # Axial profile of the taper out to the ferrule. The raised thumb
    # switch occupies 12 x 18 mm on the upper side of the barrel.
    x,y,z=a.T
    r=np.interp(z,[-97,-74,-70,-48,-46,-44,-40,51,53,59,61,77],[27.4,27.4,24.8,18.64,18.53,17.8,17.6,17.6,18.4,18.8,19.3,19.3])
    switch=sm((13-abs(x))/6)*sm((19-abs(z+53))/9)*sm(y/15)
    return np.maximum(r,17.6+switch*(4.05+.028*x*x))
def roundbar(q):
    r=torch_radius(q)
    x,y,z=q.T
    rad=np.maximum(.001,np.hypot(x,y));s=np.logaddexp(0,(r+.39-rad)*2)/rad/2
    x+=x*s;y+=y*s
    for i in range(2):
        # Account for the chord of a broad triangle across the cylinder.
        a=q[T,:2].mean(1);depth=np.maximum(0,torch_radius(q[T].mean(1))+.196-norm(a))
        fix=np.zeros(len(x));np.maximum.at(fix,T.ravel(),np.repeat(depth,3))
        q[:,:2]+=unit(q[:,:2])*fix[:,None]
def save(name,q,basis,wrist,hand):
    # Inter-finger occlusion from projected surface area, integrated on a
    # 32 mm neighbourhood. Thin occluding skin still carries a little red.
    triangles=T[:,::hand]
    nor,area=normals(q,triangles)
    va=np.bincount(T.ravel(),np.repeat(area,3)/3,minlength=n)
    ambient=np.zeros(n)
    tree=cKDTree(q)
    for i in range(0,n if '--fast' not in sys.argv else 0,350):
        close=tree.query_ball_point(q[i:i+350],31)
        a=np.repeat(np.arange(len(close))+i,[len(o) for o in close])
        b=np.concatenate(close)
        d=q[b]-q[a];r2=np.sum(d*d,1)+1.2
        x=np.maximum(0,np.einsum('ij,ij->i',d,nor[a]))
        y=np.maximum(0,-np.einsum('ij,ij->i',d,nor[b]))
        w=x*y*va[b]/(np.pi*r2*r2)*(1-r2/975)
        ambient+=np.bincount(a,w,minlength=n)
    shadow=1-.81*sat(ambient)
    shadow=.42*shadow+.58*(W@shadow)
    col=tones*shadow[:,None]**[.80,.99,1.]
    x,y,z=V.T
    dorsum=sm((z+3)/17)*sm((95-y)/38)*sm((y+8)/33)
    # Raking-light definition of the extensor tendons and the dorsal network.
    tributary=bell(x,-17+.23*y+4*np.sin(y*.102),1.84)
    vein=.92*bell(x,21-.18*y+3*np.sin(y*.14),1.41)+tributary
    vein+=bell(x,-33+.51*y+2*np.sin(y*.11),1.24)*sm((y-26)/26)
    tendon=sum(bell(x,k*(.37+.0075*y),2.35) for k in [-27,-9,11,32])
    q+=nor*(dorsum*(.48*tendon+.36*vein))[:,None]
    col*=1-dorsum[:,None]*vein[:,None]*np.array([.147,.054,.026])
    nor,_=normals(q,triangles)
    # Store unsplit normals so the two UV islands meet exactly.
    uv,seamGain=phoneMap if name=='phone' else common
    result=np.column_stack([q[vertex],nor[vertex],uv,np.minimum(1.35,col[vertex]*seamGain)])
    array=np.rint(result*([100]*3+[30000]*3+[29000]*2+[24000]*3)).astype('<i2')
    assert np.max(abs(q))<327, name
    print(name,len(q),'wrist',wrist,'bounds',q.min(0).round(),q.max(0).round(),'ao',round(shadow.mean(),3))
    records.append(struct.pack('<12sI',name.encode(),hand%2**32)+np.r_[wrist,basis.T.ravel()].astype('<f4').tobytes()+array.tobytes())
records=[]
def grip(name,wrist,x,y,fingers,thumb,nails,hand=1,contact=None):
    q,basis=pose(wrist,x,y,fingers,thumb,nails,hand)
    if name in ('phone','card'):
        outward,_=normals(q,T[:,::hand])
        q-=outward*(groove*.54)[:,None]
    if contact:contact(q)
    save(name,q,basis,wrist,hand)

# Object axes are the camera axes. Local +Z points towards the player's eye.
grip('phone',[-96,-72,-19],[.385,-.93,-.095],[.93,.385,-.05],[
[[-29,-12,-20],[9,-3,-17],[37,2,-10.2],[42.5,4,5.4]],
[[-19,-31,-21],[22,-24,-14],[45,-18,-1.1],[38.1,-14,11]],
[[-17,-52,-20],[20,-45,-15],[43.6,-41,-3.2],[37.3,-37,10.4]],
[[-24,-70,-19],[7,-67,-15],[29,-64,-10],[41.7,-62,-2.2]]],
[[-72,-43,-3],[-65,-23,13],[-49,-46,18],[-33,-65,4.5]],
[[-.78,.28,.58],[-.28,-.23,.86],[.1,-.63,.92]],-1,lambda q:flat(q,-36,36,-75,75,4.4))
# Pinch the blank margin. Turn the heel slightly up to carry the
# ring and little finger in a relaxed arc behind the lower edge.
grip('card',[-199,-97,-24],[.528,-.85,-.1],[.85,.528,.03],[
[[-144,-37,-20],[-117,-13,-15],[-95,-12,-10],[-77,-21,-6]],
[[-130,-48,-20],[-97,-27,-19],[-74,-29,-12],[-60,-33,-5]],
[[-123,-64,-24],[-90,-46,-28],[-71,-47,-17],[-61,-49,-5.5]],
[[-125,-81,-25],[-99,-65,-28],[-83,-63,-19],[-75,-63,-6]]],
[[-176,-65,-2],[-149,-49,14],[-118,-47,15],[-94,-49,5]],
[[-.32,.45,.85],[-.18,.28,.92],[.29,.25,.89]],-1,lambda q:flat(q,-105,105,-70,70,.36))
# Fist on a 35 mm aluminium barrel. Index nearest the glass, thumb over switch.
grip('torch',[59,36,39],[-.13,-.04,1],[-.13,-.99,-.1],[
[[32,-16,-33],[-4,-29,-35],[-26,-14,-33],[-25,7,-32]],
[[32,-20,-10],[-9,-29,-13],[-29,-10,-12],[-23,12,-11]],
[[30,-20,12],[-7,-27,11],[-27,-10,10],[-24,10,11]],
[[25,-18,32],[-5,-25,32],[-21,-14,31],[-24,5,30]]],
[[33,32,7],[7,31,-13],[-4,28,-44],[-3,24,-68]],
[[.3,1,.1],[.14,1,-.13],[-.22,1,.04]],1,roundbar)
# The inside of the thumb and the index pad hold opposite parts of the rim.
def rim(q):
    x,y,z=q.T
    d=np.hypot(x,y)
    close=sm((24-d)/10)*sm((14-z)/10)
    z-=2.58*close
    z+=np.maximum(0,.44-z)*sm((22-d)/7)
    # Thin ridge of the penny pushes into the pad. Contact occurs along a
    # short arc, pressure spread up around the rim softens the transition.
    push=np.maximum(0,9.58-d)*sm((4.5-z)/3.61)
    x+=push*x/np.maximum(d,.01);y+=push*y/np.maximum(d,.01)
    z+=(np.maximum(z,.92)-z)*sm((9.83-np.hypot(x,y))/.31)
    # The thumb and opposing finger curl back up from the thin rim,
    # leaving space for the cheekbone as the player lets go.
    d=np.hypot(x,y)
    pad=.56+10.4*sm((d-9.62)/11.6)+4.3*sm((d-22)/10)
    z+=sm((d-9.92)/2.61)*np.logaddexp(0,2.25*(pad-z))/2.25
    z+=sm((x-15)/21)*np.maximum(0,19-z)
def pinch(name,spread=0):
    grip(name,[114,-23,80],[.43,.86,-.03],[-.78,.521,-.331],[
    [[51,19,59],[24,26,32],[8,19+spread,16],[.6,9.9+spread,3.2]],
    [[57,40,67],[34,55,39],[45,50,21],[63,39,22]],
    [[74,51,65],[58,65,36],[69,55,22],[84,42,26]],
    [[93,53,60],[84,64,37],[92,55,26],[103,42,31]]],
    [[79,-36,47],[54,-35,24],[23,-25-spread,16],[.5,-12-spread,4]],
    [[.2,-.83,.36],[.1,-.93,.46],[-.25,-.72,.81]],1,rim)
pinch('penny')
pinch('release',9)
# Contact on the right stile of a picture. X=0 is the outside edge.
grip('frame',[102,-84,8],[-.35,-.93,.13],[-.93,.35,-.01],[
[[40,-24,-11],[16,7,-19],[-5,18,-21],[-22,20,-17]],
[[28,-45,-13],[-10,-26,-20],[-32,-20,-19],[-54,-19,-17]],
[[21,-64,-15],[-15,-57,-20],[-38,-60,-19],[-57,-68,-19]],
[[23,-88,-14],[-5,-91,-20],[-23,-96,-21],[-39,-102,-17]]],
[[74,-51,23],[47,-32,31],[15,-21,26],[-7,-11,17]],
[[.6,.1,.79],[.14,.38,.91],[-.13,.26,.94]],1,lambda q:flat(q,-180,0,-133,72,11))
# Revolved collision profiles from HOUSE, hardware.py. Depth starts at the
# painted door and the local grip origin is 46 mm in front of that paint.
metal=[(25,0),(27,11),(30,15),(33,20),(37,24),(43,27),(50,27),(57,24),(62,17),(64,13),(66,12),(67,6),(67,0)]
crystal=[(25,0),(27,12),(30,16),(34,22),(41,30),(54,31),(61,27),(64,21),(65,17),(66,3),(66,0)]
def wrap_knob(q,profile):
    z,r=np.array(profile).T; z=z-46
    angle=np.arctan2(z,r);length=np.hypot(z,r)
    def surface(a):
        return np.interp(np.arctan2(a[:,2],norm(a[:,:2])),angle,length)
    q+=unit(q)*np.logaddexp(0,(surface(q)+.31-norm(q))*2)[:,None]*.5
    samples=[T,T[:,[0,1]],T[:,[1,2]],T[:,[0,2]]]
    for i in range(4):
        move=np.zeros(len(q))
        for piece in samples:
            pts=q[piece].mean(1)
            push=np.maximum(0,surface(pts)+.16-norm(pts))
            np.maximum.at(move,piece.ravel(),np.repeat(push,piece.shape[1]))
        q+=unit(q)*move[:,None]
for name,profile in [('knob',metal),('knob_glass',crystal)]:
 grip(name,[57,-75,53],[.857,.51,.05],[-.54,.84,-.17],[
[[-13,-10,34],[-29,17,19],[-24,26,-8],[-15,16,-26]],
[[8,-3,34],[-6,33,23],[-5,38,-7],[-4,22,-27]],
[[29,-2,32],[16,32,15],[20,29,-9],[13,9,-25]],
[[46,-2,21],[37,20,7],[35,11,-13],[26,-6,-23]]],
[[21,-49,28],[-6,-38,17],[-30,-24,5],[-31,-5,-14]],
[[.12,-.46,.9],[-.64,-.43,.74],[-.79,.23,.5]],1,lambda q:wrap_knob(q,profile))
grip('open',[15,-113,39],[1,0,.03],[-.14,.94,-.29],[
[[-23,-43,14],[-32,-6,12],[-38,17,9],[-38,36,3]],
[[-4,-35,16],[-5,7,13],[-6,34,9],[-5,55,5]],
[[17,-38,14],[23,0,12],[25,25,9],[29,45,4]],
[[38,-47,13],[48,-19,10],[53,0,8],[58,18,3]]],
[[-17,-91,14],[-39,-69,12],[-54,-39,11],[-62,-17,5]],
[[-1,-.4,.4],[-1,-.15,.5],[-.9,.1,.51]],1,lambda q:flat(q,-300,300,-300,300,0))
# Two small gathered folds of the moving sheet. The roll at the edge
# runs between the thumb pad and the radial edge of the index finger.
def hemdepth(x,y):
    s=sm((y+11)/90)
    crest=bell(x,-28,38)
    a=(x+28)/(1+.018*np.maximum(0,y+20))
    ridge=3.3*np.sin(a*.248+.37)+1.05*np.cos(a*.371+.19)
    return 40.2-6*crest+ridge*(.27+.73*s)-1.7*bell(y,-36,3.7)-s*74
def clothcontact(q):
    x,y,z=q.T
    cloth=hemdepth(x,y)
    cover=sm((y+51)/12)*sm((66-abs(x))/15)
    thumb=np.where((idx[:,0]>=61)&(idx[:,0]<=64),1.,-1.)
    z+=thumb*cover*np.logaddexp(0,(.73-(z-cloth)*thumb)*2)/2
grip('hem',[19,-136,52],[.89,.096,-.32],[-.142,.93,-.364],[
[[-22,-64,29],[-30,-33,16],[-31,-16,20],[-28,1,29]],
[[-3,-59,22],[-6,-24,9],[-5,-4,15],[-3,6,30]],
[[16,-61,17],[16,-26,6],[17,-9,14],[18,-4,29]],
[[35,-71,14],[38,-47,6],[39,-34,13],[39,-24,25]]],
[[-18,-95,55],[-40,-67,68],[-44,-41,58],[-30,-19,40]],
[[-.74,-.06,.69],[-.79,.24,.65],[-.37,.48,.83]],1,clothcontact)
# Index and middle finger stroke the lid from above. The ring finger and
# little finger curl back up and the thumb rests beyond the brow.
def fingertip(q):
    x,y,z=q.T
    near=sm((42-np.hypot(x,y))/18)
    z+=near*np.logaddexp(0,(1.10-z)*2.4)/2.4
grip('press',[55,133,91],[-.966,.271,.095],[-.316,-.86,-.40],[
[[36,55,55],[17,34,28],[10,12,17],[8,-4,6]],
[[14,59,51],[0,32,25],[-6,10,16],[-8,-7,6]],
[[-7,67,49],[-23,41,38],[-27,22,36],[-25,7,46]],
[[-21,78,50],[-39,59,41],[-44,43,42],[-43,30,49]]],
[[68,97,84],[72,64,77],[69,38,57],[56,22,46]],
[[.82,-.12,.57],[.88,-.08,.59],[.69,-.3,.73]],1,fingertip)
raw=struct.pack('<4I',len(vertex),tri.size,len(records),1)+tri.astype('<u2').tobytes()+b''.join(records)+np.uint8(np.round(sm((16-V[vertex,1])/38)*255)).tobytes()
out=ROOT/('tmp/nana/try.bin' if '--fast' in sys.argv else 'game/assets/nana/grips.bin')
part=out.with_suffix('.bin.part')
part.write_bytes(gzip.compress(raw,compresslevel=1 if '--fast' in sys.argv else 6,mtime=0))
part.replace(out)
