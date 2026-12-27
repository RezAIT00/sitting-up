"""One whole skinned MHR surface for every mirror. Derived from Meta MHR,
Apache 2.0. Dimensions in metres. Keep the photographic charts split only
after calculating normals and joint weights on the closed surface.
"""
import struct,sys,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from opal_rig import V,T,ROOT,np,wt,idx,p,axis,R,align
from scipy.sparse import coo_matrix
from scipy.ndimage import map_coordinates
from PIL import Image
from numpy import abs,cos,sin,exp,clip,sqrt,maximum,minimum,where
def bell(x,c,w):return exp(-((x-c)/w)**2)
def sm(x):
    x=clip(x,0,1)
    return x*x*(3-2*x)
def unit(a):return a/maximum(1e-8,np.linalg.norm(a,axis=1,keepdims=True))
def recast(x,*pairs):return np.interp(x,*zip(*pairs))
def adjacency(T,n):
    a,b=T.ravel(),np.roll(T,-1,axis=1).ravel()
    A=coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)).tocsr()
    return A.multiply(1/A.sum(axis=1)).tocsr()
def normals(v,f):
    a,b,c=v[f].transpose(1,0,2)
    d=np.cross(b-a,c-a)
    return unit(np.array([np.bincount(f.ravel(),np.repeat(q,3),len(v)) for q in d.T]).T)
def subdiv(v,f,sample):
    # Midpoint subdivision on just the coarse garment. Green triangles meet
    # each split edge on the other side of a seam.
    edges,k=np.unique(np.sort(np.stack([f,np.roll(f,-1,1)],2).reshape(-1,2),axis=1),axis=0,return_inverse=True)
    choose=sample[edges].any(1)
    d=np.full(len(choose),-1);d[choose]=np.arange(sum(choose))+len(v)
    edge=d[k].reshape(-1,3)
    idx=(edge>=0)@np.array([1,2,4])
    out=[f[idx==0]]
    for i in range(3):
        one=idx==(1<<i);two=idx==(7-(1<<((i+2)%3)))
        a,b,c=np.roll(f[one],-i,1).T;x=edge[one,i];out.extend([np.c_[a,x,c],np.c_[x,b,c]])
        a,b,c=np.roll(f[two],-i,1).T;x,y,_=np.roll(edge[two],-i,1).T;out.extend([np.c_[a,x,c],np.c_[x,y,c],np.c_[x,b,y]])
    a,b,c=f[idx==7].T;x,y,z=edge[idx==7].T
    out.extend([np.c_[a,x,z],np.c_[x,b,y],np.c_[z,y,c],np.c_[x,y,z]])
    return np.r_[v,v[edges[choose]].mean(1)],np.vstack(out)
# The camera's resting eye is 1.62 m from the floor. Leave room below the
# stocking foot for an outsole and leather welt.
v=V.astype(float)*1.106;p=p*1.106
v[:,1]=v[:,1]*.975+.016
p[:,1]=p[:,1]*.975+.016
m=np.tile(np.eye(3),(127,1,1));d=np.zeros((127,3))
arms=[];boots=[]
for side in [-1,1]:
    j=0 if side<0 else 36
    shoulder=p[39+j]
    elbow=np.array([side*.232,1.14+side*.006,-.025-side*.009])
    wrist=np.array([side*.257,.876+side*.006,.063-side*.022])
    fingers=np.array([side*.249,.716+side*.006,.093-side*.022])
    def link(ids,k,l,start,end):
        rot=align(p[k]-p[l],start-end)
        m[ids]=rot;d[ids]=start-rot@p[k]
    link(np.array([39,69,70,71,72,73])+j,39+j,40+j,shoulder,elbow)
    link(np.array([40,41,65,66,67,68])+j,40+j,41+j,elbow,wrist)
    # The thumb points forward. Hold the palm at a slight angle to the thigh.
    Y=axis(p[55+j]-p[41+j]);X=axis(np.cross(p[44+j]-p[56+j],Y));Z=axis(np.cross(X,Y))
    ty=axis(fingers-wrist);tx=axis(np.cross(np.array([.33*side,0,-1]),ty));tz=np.cross(tx,ty)
    turn=np.stack([tx,ty,tz],1)@np.stack([X,Y,Z])
    m[j+42:j+65]=turn;d[j+42:j+65]=wrist-turn@p[41+j]
    arms.append((shoulder,elbow,wrist))
    j=0 if side>0 else 16
    ankle=np.array([side*.112,.091,-.061+.038*side])
    knee=np.array([side*.106,.493,.006+.018*side])
    link(np.array([2,13,14,15,16,17])+j,2+j,3+j,p[2+j],knee)
    link(np.array([3,9,10,11,12])+j,3+j,4+j,knee,ankle)
    rot=R.from_euler('y',side*.081).as_matrix()
    m[j+4:j+9]=rot;d[j+4:j+9]=ankle-rot@p[4+j]
    boots.append((knee,ankle))
q=sum(((m[i]@v[:,:,None])[:,:,0]+d[i])*w[:,None] for i,w in zip(idx.T,wt.T))
a,b,c=q.T
sleeve=((idx>=39)&(idx<=109)*1)
sleeve=(wt*sleeve).sum(1)
leg=(wt*((idx>=2)&(idx<=33))).sum(1)
thumb_weight=(wt*(((idx>=60)&(idx<=64))|((idx>=96)&(idx<=100)))).sum(1)
st=np.c_[q,sleeve,leg,thumb_weight]
for step in range(2):
    x,y,z,h,k,_=st.T
    sel=(y<1.499)&((h<.38)|(y>.832))&(y>.105)
    if step:sel&=((y<1.22)&(y>.91)&(h>.32))|((y<.246)|(abs(y-.502)<.088))|(abs(y-.824)<.056)|(abs(y-1.44)<.104)
    st,T=subdiv(st,T,sel)
T=T.astype('i')
x,y,z,H,K,thumb=st.T
n=len(x)
A=adjacency(T,n)
for _ in range(4):
    H[:]=H*.48+.52*(A@H);K[:]=K*.48+.52*(A@K)
shoulder=sm((H-.04)/.9)
lower=sm((.887-y)/.098)*(1-shoulder)
jacket=(1-shoulder)*(1-lower)*sm((1.506-y)/.086)
v=st[:,:3].copy()
# Relax armpits after the weighted rotation and round the crotch and elbows.
for _ in range(12):
    v+=(A@v-v)*(.55*(jacket+lower+shoulder*sm((y-.845)/.05))*sm((y-.102)/.06))[:,None]
x,y,z=v.T
side=where(x>0,1.,-1.)
s=abs(x)
face=sm((y-1.426)/.075)
crown=sm((y-1.65+.029*sm((.08-z)/.084)-.009*cos(x*65))/.036)
# Relax both palms off the thighs. Bend each joint a little further on
# the ulnar side and place the thumb in front of the index knuckle.
dlong=.876+side*.006-y
dz=z+.022*side-.063
across=abs(x)-.257
correction=thumb*sm((.241-abs(x))/.064)
across+=correction*.040
dlong+=correction*.029
dz+=correction*.004
order=sm((.068-dz)/.079)
arc=sm((dlong-.060)/.107)*(1-thumb)
across-=arc*(.014+.022*order)
dlong-=arc*(.009+.006*order)
twist=sm((.921-y)/.118)*(.672+.028*side)
xx=.273+across*cos(twist)-sin(twist)*(dz-.014)
zz=.085-side*.014+sin(twist)*across+cos(twist)*(dz-.014)
weight=shoulder*sm((.926-y)/.069)
x+=weight*(side*xx-x)
z+=weight*(zz-z)
y+=weight*(.876+.006*side-dlong-y)

# Fit the arm centreline. Padding replaces the hard deltoid/forearm break.
ax=recast(y,(.851,.257),(1.141,.232),(1.313,.208),(1.415,.177))
az=recast(y,(.872,.063),(1.141,-.025),(1.419,-.033))-side*recast(y,(.876,.022),(1.14,.009),(1.42,.0))
cx=s-ax;cz=z-az
ang=np.arctan2(cx,cz)
ar=maximum(.0001,np.hypot(cx,cz*.87))
armcloth=sm((y-.858)/.019)*shoulder
art=sm((1.41-y)/.125)
slope=sin(3.6*ang+19*y+side)
elbow=bell(y,1.095+.032*side,.126)
armwrinkle=.003*cos(5*ang+6*y)+.0021*sin(7*ang+16*y)+.0026*sin(42*y+4*ang)
armwrinkle+=elbow*(.0036*cos(108*y+4*sin(ang)+side*3)+.0026*sin(172*y+5*cos(ang-2)-side)+.0023*slope)
armwrinkle+=.004*bell(y,.916+.007*cos(ang),.008)-.005*bell(y,.93+.008*cos(ang),.005)
ar0=recast(y,(.85,.045),(.885,.046),(.929,.049),(1.057,.061),(1.192,.062),(1.312,.069),(1.44,.068))
puff=armcloth*(.85*art*(ar0-ar)+.021*(1-.82*art)+armwrinkle)
x+=side*puff*cx/ar;z+=puff*cz/ar
# Closed high collar, continuous folded shoulders, lowered front hem.
angle=np.arctan2(x,(z+.008)*1.45)
sn,cs=sin(angle),cos(angle)
front=sm((z+.037)/.095)
outer=sm((1.457-y)/.122)
lapel=bell(y,1.419+.19*s,.036)*bell(s,.074,.053)
rw=recast(y,(.74,.173),(.797,.198),(.868,.194),(1.094,.176),(1.263,.182),(1.357,.193),(1.402,.193),(1.454,.096),(1.508,.061))
rd=recast(y,(.74,.119),(.80,.148),(.931,.137),(1.11,.128),(1.35,.136),(1.399,.115),(1.453,.101),(1.5,.056))
gather=bell(y,1.05,.188)
folds=(.0035*sin(6*angle+8*y)+.003*sin(10*angle-12*y)+.00175*sin(19*angle+16*y)+.0031*sin(29*y+5*angle))
folds+=gather*(.005*cos(60*y+7*cs+1.4*sn)+.002*sin(93*y+9*sn))*abs(sn)
folds+=.004*bell(y,.821+.007*sn,.009)-.003*bell(y,.839+.008*sn,.004)
folds+=.0035*bell(x,.021,.012)*front
# Ease over the underarm into the upper sleeve with no open edge.
fit=outer*jacket*.89
x+=fit*(sn*rw-x)+sn*jacket*(.023*(1-.84*outer)+folds)
z+=fit*(cs*rd-.007-z)+cs*jacket*(.025*(1-.84*outer)+folds+.014*lapel*front)
y+=jacket*(.013+.005*bell(s,.114,.065))*sm((y-1.24)/.138)
y+=.011*armcloth*sm((y-1.285)/.106)
# Trousers hang from the knees, stacking against the laces.
u=abs(x)
lx=.112-.018*sm((y-.2)/.62);lz=recast(y,(.07,-.06),(.49,.006),(.736,0),(.84,-.015))+side*(.038-.027*sm(y/.5))
a=np.arctan2(u-lx,(z-lz)*.88)
lr=maximum(.00001,np.hypot(u-lx,(z-lz)*.88))
target=recast(y,(.083,.053),(.17,.061),(.415,.059),(.545,.063),(.723,.081),(.823,.093))
knee=bell(y,.46-.022*side,.081);ankle=bell(y,.187+.021*side,.067)
legfolds=.0038*sin(4*a-3*y)+.0023*sin(7*a+9*y)+.0031*cos(18*y+4*a)
legfolds+=knee*(.004*sin(101*y+sin(a*2)+2*side)+.0028*sin(155*y+3*sin(a)))
legfolds+=ankle*(.004*cos(139*y+3*cos(a+side))+.0027*sin(219*y+3*sin(2*a)))
pant=lower*sm((y-.096)/.035)*sm((.873-y)/.082)
puff=((target-lr)*.78+.006+legfolds)*pant
x+=side*sin(a)*puff;z+=cos(a)*puff
# Model the boot, toe cap, sole and heel. The outsole is absolutely flat.
shoe=(1-sm((y-.091)/.044))*lower
bz=z-lz
last=sm((.067-y)/.036)
bootx=lx+.113*bz
width=recast(bz,(-.077,.039),(-.03,.049),(.038,.046),(.135,.059),(.173,.052),(.20,.033),(.216,.009))
x+=side*shoe*((u-bootx)*.123+.006*np.tanh((u-bootx)*75))
z+=shoe*((bz-.05)*.091)
y+=shoe*(.019*sm((y-.031)/.022)-.017*(1-sm((y-.027)/.019)))
y[:]=maximum(0,y)
# Hair grows from the face surface. Push short clumps out along the scalp
# normal, with a lower line behind both ears and a side part.
x0=x.copy();y0=y.copy();z0=z.copy()
# The helix stands proud of the skull. Lift the hair over it so the
# clumps do not displace the pinna and leave a bare patch at the temple.
rim=1.619-.074*sm((.019-z)/.065)+.019*sm((z-.044)/.035)+.0026*sin(z*197+side)
line=1.669-.033*sm((abs(x)-.043)/.026)-.102*sm((.077-z)/.068)+.007*sin(x*74)
line=maximum(line,rim)
hair=sm((y-line+.008)/.024)
N=normals(v,T)
v+=N*(.00145*shoulder*sm((.836-y)/.051))[:,None]
clumps=.0032*sin(x*305+y*116+sin(z*66))+.0021*cos(z*336+238*y-35*x)+.0028*sin(x*137-z*77)
v+=hair[:,None]*N*(.009+.012*sm((y-1.67)/.038)+clumps)[:,None]
y+=.008*hair*sm((y-1.68)/.032)
y-=sm((abs(x)-.065)/.168)*sm((y-1.236)/.221)*.047
y-=.011*lower*sm((y-.78)/.051)
x+=.009*side*sm((y-.01)/.07)*sm((.171-y)/.066)
# Hide the stocking profile within the leather toe. Extend the sole
# evenly to the actual tread on the boards.
z+=.018*shoe*sm((.097-y)/.057)*sm((bz-.076)/.076)
y[:]=maximum(0,y-.007*sm((.043-y)/.029))
# The articulated leather boot covers the stocking to the lower trouser cuff.
sole=sm((.117-y)/.056)
x+=sole*(side*(.123+.086*(z-side*.038))-x)*.32
z+=sole*(.038*side-z)*.21
y-=sole*y*.167
# Thicken the folded coat collar around the ribbed sweater.
collar=bell(y,1.452+.008*cos(angle)-.031*front*bell(x,0,.051),.039)*bell(abs(x),.076,.065)
x+=sn*.012*collar
z+=.029*collar*front+.009*lapel

# Keep the ear close to the side of the head. Some LOD points on the
# helix push out to the outside of the hair. Round the rim and retain
# the tragus and lobe, without stretching the notch into the jaw.
pinna=sm((abs(x)-.073)/.014)*sm((.062-z)/.021)*sm((y-1.532)/.03)*sm((1.634-y)/.027)
for _ in range(2):v+=.39*pinna[:,None]*(A@v-v)
x-=side*pinna*(.0043+.003*sm((abs(x)-.084)/.014))
# A single closed shell with separate UV charts for skin and each garment.
print(len(T),len(v),'bounds',np.round(v.min(0),4),np.round(v.max(0),4))
np.savez(ROOT/'tmp/nana/fit.npz',v=v,f=T,H=H)
s=abs(x)
# Chart ids. Split after the skin weights are known. The back chart takes
# matching fabric from inside each panel, clear of all fasteners.
arm=H>.58
head=(y>1.497-.007*front)&(s<.118)
leg=(y<.812+.012*(s/.19)**2+.003*sin(19*x))&~arm
coat=~(arm|head|leg)
collarbone=(y>1.359)&(s<.13)
ctype=where(head,1,where(arm&~collarbone,where(y<.864-.014*side,4,3),where(leg,where(y<.111+.003*cos(x*35),6,5),2)))
ctype=where((z<-.025)&(ctype==2),7,ctype)
# Leave the ear and postauricular fold clear of the hair chart.
# A continuous temple chart extends into the neck below the hairline.
# The pinna sits in this chart. It must never share triangles with the
# back-of-head hair projection, even in a complete head turn.
# The same hairline was used to shape the clumps above the ear.
back=(z<.064)&(ctype==1)
ctype=where(back,where(y<rim,10,8),ctype)
ctype=where((ctype==2)&(s>.118)&(y>1.353),11,ctype)
ctype=where((ctype==3)&(abs(s-ax)>.041)&(z<az+.032)&(y>1.259),11,ctype)
ctype=where((ctype==3)&(z<az-.021),12,ctype)
ctype=where((ctype==5)&(z<lz-.013),13,ctype)
ctype=where((z<lz)&(ctype==6),9,ctype)
cc=ctype[T]
which=where(cc[:,0]==cc[:,1],cc[:,0],cc[:,2])
unique,F=np.unique(T+n*which[:,None],return_inverse=True)
F=F.reshape(-1,3)
tri=unique%n
C=unique//n
rgb=np.ones((n,3))
uv=np.zeros((len(tri),2))
def store(c,u,w):
    ok=C==c
    uv[ok,0]=u[tri[ok]]
    uv[ok,1]=w[tri[ok]]
# Reproject features using the brow, cornea, nasal base, philtrum and chin.
fu=514+x*848
fv=recast(y,(1.472,251),(1.502,220),(1.534,204),(1.554,182),(1.578,161),(1.595,147),(1.620,122),(1.645,101),(1.692,64),(1.742,27),(1.758,17))
fw=recast(fv,(14,9),(31,26),(48,46),(74,68),(105,73),(126,68),(155,68),(165,59),(189,53),(210,43),(224,43),(245,45))
store(1,clip(fu,514-fw,514+fw),fv)
# Use only the crown on the far temple. The face chart shows a part
# in the hair close to the forehead on the right of this strip.
store(8,493+clip(217*x+123*z,-22,20),37+clip((1.71-y)*117+81*z,-8,12))
ear=pinna
neckline=sm((1.558-y)/.047)
sideU=42-10*neckline+1.5*np.tanh((.034-z)*33)+3.8*sm((z-.043)/.019)
# The pinna's shape already comes from the high-resolution mesh. A
# frontal photograph of an ear would put a second rim across the helix.
sideU+=ear*(clip(40.5-219*(z-.017),34,48)-sideU)
sideV=clip(160-(y-1.59)*501,145,194)
sideV+=ear*(clip(151-381*(y-1.583),141,165)-sideV)
sideV+=neckline*(clip(229-(y-1.49)*252+53*z,220,248)-sideV)
store(10,514+side*sideU,sideV)
# Fade the cheek chart into the temple on the turning head. Match every
# shared vertex, so the edge cannot serrate with camera yaw.
joins=sm((.089-z)/.035)*sm((rim+.03-y)/.036)
a=clip(fu,514-fw,514+fw)
b=514+side*sideU
U=a+(b-a)*joins;Y=fv+(sideV-fv)*joins
store(1,U,Y)
store(10,U,Y)
# Anchor the zipper to the centre and run the collar down the clavicles.
cv=recast(y,(.785,866),(.811,852),(.864,802),(.99,686),(1.097,590),(1.255,447),(1.331,377),(1.404,306),(1.45,263),(1.477,242),(1.508,220))
cv+=3*sin(14*y+.3)*sin(15*x)+.0*x
cw=recast(cv,(211,45),(235,59),(251,78),(264,104),(277,137),(303,166),(339,169),(384,147),(484,137),(552,137),(621,142),(716,154),(802,157),(860,148))
cu=514+clip(x*882,-cw,cw)
store(2,cu,clip(cv,221,852))
store(7,514+side*(69+sin(x*16)*19),578+39*sin(y*11+1.1*cos(14*x)))
store(11,514+side*clip(121+(s-.18)*257+z*194,88,147),clip(344+529*(1.39-y)-58*z,314,375))

sv=recast(y+.011*side,(.85,814),(.881,793),(.975,713),(1.051,638),(1.132,563),(1.261,442),(1.364,350),(1.428,312))
ac=recast(sv,(306,183),(337,187),(411,193),(485,201),(539,202),(585,208),(633,213),(708,222),(780,235),(811,236))
aw=recast(sv,(309,5),(338,16),(410,29),(485,39),(531,48),(561,44),(635,43),(696,36),(755,31),(788,31),(810,32))
uu=clip((s-ax)/(ar0+.003),-1,1)
store(12,510+side*(ac-2-clip((s-ax)/(ar0+.003),-.78,.78)*aw),clip(sv,345,798))
store(3,510+side*(ac+uu*aw),clip(sv,311,801))
store(4,512+side*(234+10*np.tanh((s-.260)*19)),clip(844+(.838-y)*166,841,864))
# Straight-legged trousers follow the outer seams and slide under the coat.
tv=recast(y,(.103,1422),(.148,1386),(.25,1290),(.423,1143),(.505,1079),(.65,977),(.82,852),(.86,832))
tv+=6*cos(32*x+11*y)
tc=recast(tv,(850,82),(918,86),(998,92),(1116,95),(1177,99),(1250,100),(1355,101),(1424,98))
tw=recast(tv,(850,73),(905,71),(975,62),(1042,56),(1115,47),(1166,45),(1240,46),(1355,44),(1406,42),(1422,36))
store(5,508+side*(tc+tw*clip((s-lx)/(target+.006),-1,1)),clip(tv,862,1421))
store(13,508+side*(tc-tw*clip((s-lx)/(target+.014),-.85,.85)),clip(tv,865,1417))
mv=1432+sm((.129-y)/.116)*42+sm((bz-.051)/.135)*36
store(6,509+side*(95+sm((bz-.076)/.123)*24+clip((s-bootx)*465,-19,19)),clip(mv,1438,1511))
store(9,510+side*101+sin(x*43)*10,1468+23*cos(18*y))
# One continuous skin chart through the jaw, the neck and the inside
# of the collar. At the split rows, every duplicated vertex agrees.
gap=sm((y-1.46)/.026)*sm((1.537-y)/.026)*sm((.099-s)/.03)
uv0=514+clip(x*718,-36,36)
uv1=clip(233-(y-1.49)*479+39*(.033-z),210,251)
for chart in (1,2,7,10):
    ok=C==chart
    uv[ok]+=(np.stack((uv0,uv1),1)[tri[ok]]-uv[ok])*gap[tri[ok],None]
# Keep sleeve and hair mipmaps away from the white sweep of the studio.
raw=np.asarray(Image.open(ROOT/'blender/nana/mourner.png'))[:,:,:3].astype(float)
u,t=np.rint(uv).astype(int).T
assert (t>=0).all() and (t<1536).all()
from scipy.ndimage import distance_transform_edt
valid=(raw[:,:,2]<166)|(raw[:,:,0]-raw[:,:,2]>23)
safe=distance_transform_edt(valid)>5.
near=distance_transform_edt(~safe,return_distances=False,return_indices=True)
bad=~safe[t,u]
uv[bad]=near[:,t[bad],u[bad]][::-1].T
# Slight fabric puckering pulled from the actual light/dark fabric creases.
N=normals(v,T)
u,t=np.rint(uv).astype(int).T
val=raw[t,u,1]
L=np.bincount(tri,val,minlength=n)/np.bincount(tri,minlength=n)
height=L.copy()
for i in range(6):height=A@height
v+=N*(clip((L-height)*.000115,-.003,.003)*(jacket+.83*armcloth+.78*pant))[:,None]
N=normals(v,T)
# Local occlusion at the throat, the inner sleeve, the bottom of the
# jacket, boot seams and the crease on either side of the placket.
rgb*=(1.+.16*sm((1.521-y)/.065))[:,None]
rgb*=1.-(.136*bell(y,1.492,.038)*bell(x,.004,.074)+.27*bell(y,.812,.012)*lower+.34*bell(y,.111,.013)*lower)[:,None]
rgb*=1.-(.37*bell(abs(x),.167,.041)*bell(y,1.218,.23)*bell(z,-.02,.106))[:,None]
rgb*=1.-.53*lower[:,None]*sm((.024-y)/.007)[:,None]
rgb*=1.-.28*bell(y,.873,.011)[:,None]*shoulder[:,None]
rgb*=1-.31*bell(y,1.5,.08)[:,None]*sm((.05-z)/.09)[:,None]
col=rgb[tri].copy()
col[C==4]*=[.86,.85,.83]
col[C==8]*=[.8,.84,.88]
# A soft band of short growth disappears behind each ear. Reduce the
# silk-like glints on the lining of the jacket in the same grazing light.
falloff=sm((y-rim+.021)/.023)*sm((.089-z)/.029)
sideburn=bell(z,.052+.004*sin(122*y),.012)*sm((y-1.565)/.036)
temple=(1-.946*falloff)*(1-.878*sideburn)*(1-.11*pinna)
skin=(C==10)|(C==1)
col[skin]*=np.maximum(.061,temple[tri[skin],None])
col[C==8]*=1.02-.31*sm((rim[tri[C==8],None]+.015-y[tri[C==8],None])/.018)
lining=bell(y,1.435,.061)*bell(s,.037,.067)*sm((z-.038)/.045)
col*=1.-.491*lining[tri,None]
# Animated joints 0 pelvis, 1 spine, 2 neck, then L/R thighs, lower legs,
# upper arms, forearms and wrists. Use only 4 weights per vertex.
J=np.zeros((n,13))
chest=sm((y-.83)/.51)
neck=sm((y-1.45)/.101)*sm((.146-s)/.052)
J[:,2]=neck
J[:,1]=chest*(1-neck)*(1-shoulder)
J[:,0]=(1-chest)*(1-shoulder)*(1-lower)*(1-neck)
for i,sign in enumerate([-1,1]):
    a=lower*(side==sign)*sm((.899-y)/.129)
    g=sm((.539-y)/.107)
    J[:,3+2*i]=a*(1-g);J[:,4+2*i]=a*g
    a=shoulder*(side==sign)*(1-neck)
    e=sm((1.194-y)/.117);wrist=sm((.891-y)/.047)
    J[:,7+3*i]=a*(1-e)
    J[:,8+3*i]=a*(e-wrist)
    J[:,9+3*i]=a*wrist
J[:,0]+=maximum(0.,1-J.sum(1))
I=np.argsort(-J,axis=1)[:,:4]
W=np.take_along_axis(J,I,axis=1)
W/=W.sum(1,keepdims=True)
# A garment may have UV seams, never open hull edges.
ed,cnt=np.unique(np.sort(np.stack((T,np.roll(T,-1,1)),2),2).reshape(-1,2),axis=0,return_counts=True)
assert (cnt==2).all() and n-len(ed)+len(T)==2
print('closed. minimum outsole y',v[side<0,1].min(),v[side>0,1].min(),'packed vertices',len(tri))
np.savez(ROOT/'tmp/nana/fit.npz',v=v[tri],f=F,N=N[tri],col=col,uv=uv)
weight=np.rint(W[tri]*255).astype(int);weight[:,0]+=255-weight.sum(1)
asset=ROOT/'game/assets/nana/mourner-coat.bin'
buffer=b''.join([struct.pack('<II',len(tri),F.size),F.astype('<u4').tobytes(),
    np.rint(v[tri]*16000).astype('<i2').tobytes(),np.rint(N[tri]*127).astype('i1').tobytes(),
    np.rint(np.clip(col*190,0,255)).astype('u1').tobytes(),
    np.rint(uv/[1024,1536]*65535).astype('<u2').tobytes(),
    I[tri].astype('u1').tobytes(),weight.astype('u1').tobytes()])
work=(ROOT/'tmp/nana/fit-test.bin') if '--test' in sys.argv else asset.with_suffix('.bin.part')
work.write_bytes(gzip.compress(buffer,compresslevel=4,mtime=0))
if '--test' not in sys.argv:work.replace(asset)
print(asset,asset.stat().st_size)
