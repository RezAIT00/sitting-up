"""Pose the MHR LOD0 dominant hand. All rig targets are in millimetres relative
to the prop, including the curved grip surfaces and the small separation the
thumbnail needs at the eyelid. Texture is the unmodified cold.png photograph.
"""
import sys, struct, gzip
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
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
    side=(facing[T].mean(1)<-.205).astype('i4')
    comb,T2=np.unique(T+side[:,None]*n,return_inverse=True)
    tex=uv[comb//n,comb%n]/[1536,1024]
    tex[:,1]=1-tex[:,1]
    tones=np.stack([.98+.075*redness,.974-.64*redness,.97-.54*redness],1)
    tones+=np.array([.01,.06,.057])*cuticle[:,None]
    return comb%n,T2.reshape(-1,3),tex,tones
vertex,tri,uv,tones=project()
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
        beak=sm((8.8-abs(z))/3.5)
        out=np.maximum(0,38.2-abs(x))*sm((abs(x)-23)/9)
        x+=np.sign(x)*out*beak*sm((84-abs(y))/8)
        inner=sm((40-abs(x))/3)*sm((82-abs(y))/5)
        rear=np.where((idx[:,0]>=62)|((x>26)&(z>0)),1.,-1.)
        z+=rear*inner*np.maximum(0,half+.31-z*rear)
        z-=(idx[:,0]>=63)*sm((x+44)/10)*np.maximum(0,z-4.43)*.37
        return
    side=np.where(z>=0,1.,-1.)
    push=half+.05-np.abs(z)
    z+=side*sm(near/1.2)*np.logaddexp(0,push*2)/2
def roundbar(q,r):
    x,y,z=q.T
    rad=np.maximum(.001,np.hypot(x,y));s=np.logaddexp(0,(r+.39-rad)*2)/rad/2
    x+=x*s;y+=y*s
    for i in range(2):
        # Account for the chord of a broad triangle across the cylinder.
        a=q[T,:2].mean(1);depth=np.maximum(0,r+.196-norm(a))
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
    # Store unsplit normals so the two UV islands meet exactly.
    result=np.column_stack([q[vertex],nor[vertex],uv,col[vertex]])
    array=np.rint(result*([100]*3+[30000]*3+[29000]*2+[24000]*3)).astype('<i2')
    assert np.max(abs(q))<327, name
    print(name,len(q),'wrist',wrist,'bounds',q.min(0).round(),q.max(0).round(),'ao',round(shadow.mean(),3))
    records.append(struct.pack('<12sI',name.encode(),hand%2**32)+np.r_[wrist,basis.T.ravel()].astype('<f4').tobytes()+array.tobytes())
records=[]
def grip(name,wrist,x,y,fingers,thumb,nails,hand=1,contact=None):
    q,basis=pose(wrist,x,y,fingers,thumb,nails,hand)
    if contact:contact(q)
    save(name,q,basis,wrist,hand)

# Object axes are the camera axes. Local +Z points towards the player's eye.
grip('phone',[-96,-72,-19],[.385,-.93,-.095],[.93,.385,-.05],[
[[-29,-12,-20],[9,-3,-17],[34,1,-12],[44,2,6]],
[[-19,-31,-21],[22,-24,-14],[44,-19,-4],[39,-13,13]],
[[-17,-52,-20],[20,-45,-15],[43,-41,-6],[40,-37,12]],
[[-24,-70,-19],[7,-67,-15],[26,-65,-12],[44,-62,-6]]],
[[-73,-41,-4],[-66,-19,14],[-45,-41,19],[-27,-61,4.5]],
[[-.78,.28,.58],[-.28,-.23,.86],[.1,-.63,.92]],-1,lambda q:flat(q,-36,36,-75,75,4.4))
# Origin of the paper is its centre. Pinch the unused left margin.
grip('card',[-199,-99,-24],[.46,-.89,-.1],[.89,.46,.03],[
[[-144,-37,-20],[-117,-13,-15],[-95,-12,-10],[-77,-21,-6]],
[[-130,-51,-19],[-97,-35,-13],[-74,-41,-10],[-61,-53,-6]],
[[-125,-71,-21],[-94,-68,-20],[-86,-92,-13],[-101,-99,-2]],
[[-133,-90,-19],[-113,-108,-12],[-118,-116,4],[-135,-113,11]]],
[[-176,-65,-2],[-149,-49,14],[-118,-47,15],[-94,-49,5]],
[[-.32,.45,.85],[-.18,.28,.92],[.29,.25,.89]],-1,lambda q:flat(q,-105,105,-70,70,.36))
# Fist on a 35 mm aluminium barrel. Index nearest the glass, thumb over switch.
grip('torch',[59,36,39],[-.13,-.04,1],[-.13,-.99,-.1],[
[[32,-16,-33],[-4,-29,-35],[-26,-14,-33],[-25,7,-32]],
[[32,-20,-10],[-9,-29,-13],[-29,-10,-12],[-23,12,-11]],
[[30,-20,12],[-7,-27,11],[-27,-10,10],[-24,10,11]],
[[25,-18,32],[-5,-25,32],[-21,-14,31],[-24,5,30]]],
[[33,32,7],[7,31,-13],[-4,28,-44],[-3,24,-68]],
[[.3,1,.1],[.14,1,-.13],[-.22,1,.04]],1,lambda q:roundbar(q,17.6))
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
    z+=sm((x-15)/21)*np.maximum(0,19-z)
def pinch(name,spread=0):
    grip(name,[110,-24,74],[.19,.97,.12],[-.88,.24,-.38],[
    [[51,19,59],[24,26,32],[8,19+spread,16],[.6,9.9+spread,3.2]],
    [[53,40,58],[32,54,27],[40,49,5],[56,37,5]],
    [[64,58,55],[55,67,19],[67,51,5],[81,38,13]],
    [[84,68,46],[82,70,16],[93,56,10],[100,41,20]]],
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
def sphere(q):
    # Short spindle axis. Crystal and brass knobs have the same bell.
    a=q*[1.,1.,1.23];d=norm(a)
    q+=unit(a)*np.logaddexp(0,2*(27.49-d))[:,None]*.5/[1.,1.,1.23]
grip('knob',[57,-75,53],[.857,.51,.05],[-.54,.84,-.17],[
[[-9,-15,40],[-25,18,29],[-19,33,10],[-14,32,-10]],
[[11,-3,40],[-4,33,27],[3,37,1],[3,22,-17]],
[[30,-2,35],[18,29,21],[24,27,-2],[18,12,-19]],
[[49,3,25],[37,21,8],[33,14,-9],[24,2,-19]]],
[[18,-52,27],[-10,-42,12],[-32,-21,4],[-32,2,-8]],
[[.12,-.46,.9],[-.64,-.43,.74],[-.79,.23,.5]],1,sphere)
grip('open',[15,-113,39],[1,0,.03],[-.14,.94,-.29],[
[[-23,-43,14],[-32,-6,12],[-38,17,9],[-38,36,3]],
[[-4,-35,16],[-5,7,13],[-6,34,9],[-5,55,5]],
[[17,-38,14],[23,0,12],[25,25,9],[29,45,4]],
[[38,-47,13],[48,-19,10],[53,0,8],[58,18,3]]],
[[-17,-91,14],[-39,-69,12],[-54,-39,11],[-62,-17,5]],
[[-1,-.4,.4],[-1,-.15,.5],[-.9,.1,.51]],1,lambda q:flat(q,-300,300,-300,300,0))
# Thumb at origin, kept free of the bridge of her nose.
grip('press',[117,-51,62],[.56,.8,.15],[-.81,.56,.02],[
[[43,-22,56],[17,-7,81],[4,16,84],[-2,33,75]],
[[52,1,61],[25,23,82],[16,48,79],[20,65,65]],
[[67,17,62],[44,43,74],[42,67,66],[47,82,53]],
[[86,25,57],[69,50,59],[68,65,50],[74,76,36]]],
[[89,-48,29],[58,-34,19],[27,-17,15],[3,-5,6]],
[[0,-.7,.6],[.02,-.42,.91],[-.23,-.36,.97]],1,lambda q:flat(q,-50,50,-50,50,0))
raw=struct.pack('<4I',len(vertex),tri.size,len(records),1)+tri.astype('<u2').tobytes()+b''.join(records)+np.uint8(np.round(sm((16-V[vertex,1])/38)*255)).tobytes()
out=ROOT/('tmp/nana/try.bin' if '--fast' in sys.argv else 'game/assets/nana/grips.bin')
out.write_bytes(gzip.compress(raw,compresslevel=1 if '--fast' in sys.argv else 6,mtime=0))
