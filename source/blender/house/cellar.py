"""Autumn heating and storage. All room placement in plan metres."""
maps.update({'basement':(2.16,1.12,'wash'),'concrete':(2.37,2.37,'slab')})
palette.update({'lampblack':('301b15',.6),'shellac':('d2cdb8',.28)})
maps.update({'lampblack':(1,1,'lampblack'),'shellac':(.67,.71,'shellac')})
for m,swatch,rough,spec in [('cast','3f3832',.52,.48),('zinc','9f998e',.46,.57),('ox','7b5642',.68,.31),
       ('tape','bbb39d',.84,0),('felt','afa89a',.88,0),('peach','a05630',.17,0),
       ('claret','391812',.17,0),('pickles','413d24',.18,0)]:
    maps[m]=(.48,.56,m);palette[m]=(swatch,rough,spec)
palette.update({'label':('ac9d7e',.7),'mica':('aa6944',.31,0,.36),'gauze':('b3aca4',.75,0,.44),'web':('b2ad9c',.82)})
maps.update({'label':(1,1,'print'),'mica':(.135,.167,'glass'),'gauze':(.348,.45,'felt'),'web':(1,1,'web')})

def strip(g,m,verts,rect=(0,0,2048,2048),reverse=False):
    # Quad measured lower-left, lower-right, upper-right, upper-left.
    i=g.points(verts);x,y,w,h=rect
    ids=list(range(i,i+4))
    uv=[(u/2048,1-v/2048) for u,v in [(x,y+h),(x+w,y+h),(x+w,y),(x,y)]]
    g.face(ids[::-1] if reverse else ids,m,uv[::-1] if reverse else uv)
def card(g,rect,c,w,h,side='x',ang=0):
    u,v={'x':((0,1,0),(0,0,1)),'y':((-1,0,0),(0,0,1)),'z':((1,0,0),(0,1,0)),'-y':((1,0,0),(0,0,1)),'-x':((0,-1,0),(0,0,1))}[side]
    U,V=Vector(u),Vector(v)
    u=w*.5*(U*cos(ang)+V*sin(ang));v=h*.5*(V*cos(ang)-U*sin(ang))
    C=Vector(c)
    strip(g,'label',[C-u-v,C+u-v,C+u+v,C-u+v],rect)
def wrapper(g,rect,c,r,angle,arc,h,n=15):
    x,y,z=c;X,Y,W,H=rect
    def p(k,d):
        a=angle+arc*(k/n-.5)
        return x+r*cos(a),y+r*sin(a),z+d*h*.5
    for k in range(n):
        strip(g,'label',[p(k,-1),p(k+1,-1),p(k+1,1),p(k,1)],(X+W*k/n,Y,W/n,H))
def bend(g,m,pts,r,n=14,scale=1.):
    # Parallel transport keeps rolled edges continuous at a bend.
    pts=[Vector(p) for p in pts];u=None;dist=0.
    for j,p in enumerate(pts):
        t=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
        if not u:u=t.orthogonal().normalized()
        v=t.cross(u).normalized();u=v.cross(t).normalized()
        R=r[j] if isinstance(r,list) else r
        k=g.points([p+R*(u*cos(i*2*pi/n)+v*sin(i*2*pi/n)) for i in range(n)])
        if j==0:
            g.face(list(range(k,k+n))[::-1],m)
            continue
        l=dist+(p-pts[j-1]).length*scale
        for i in range(n):
            a=k+i;b=k+(i+1)%n
            lo=2*pi*R*i/n;hi=2*pi*R*(i+1)/n
            g.face([a-n,b-n,b,a],m,[(lo,dist),(hi,dist),(hi,l),(lo,l)],True)
        dist=l
    g.face(list(range(k,k+n)),m)
def cubic(a,b,c,d,n=18):
    return [Vector(a)*(1-t)**3+Vector(b)*(3*t*(1-t)**2)+Vector(c)*(3*t*t*(1-t))+Vector(d)*t**3 for t in (j/n for j in range(n+1))]
def bolt(g,p,axis,m='iron',r=.009):
    v=Vector(axis).normalized();p=Vector(p)
    g.rod(m,p,p+v*r*.34,r*1.29,12)
    g.rod(m,p,p+v*r*.97,r,6)
def hoop(g,m,x,y,z,r,d=.006):
    with g.at(frame((x,y,z),pi/2,'Y')):
        g.lathe(m,0,0,[(-d,r-.004),(-d*.63,r),(.75*d,r),(d,r-.003)],32)
def furnace():
    X=.934;Y=4.227
    a=Batch('st_basement_furnace',bevel=.0024)
    a.box('concrete',.411,3.724,-2.45,1.50,4.791,-2.375)
    g=Batch('st_basement_drum')
    g.lathe('cast',X,Y,[(-2.376,.478),(-2.332,.481),(-2.306,.442),(-1.38,.442),(-1.317,.456),(-.907,.454),(-.841,.408),(-.813,.28)],48)
    # Crimped galvanised jacket, drive cleats and imperfect laps
    for j,(z,Z) in enumerate([(-2.312,-1.67),(-1.66,-1.244),(-1.234,-.881)]):
        g.lathe('zinc',X,Y,[(z,.447),(z+.019,.457+.002*j),(Z,.457+.002*j)],48)
        for h in [z,Z-.014]:
            g.lathe('ox',X,Y,[(h-.005,.46),(h,.467),(h+.017,.467),(h+.024,.455)],48)
        for i in range(19):
            u=(i+.43)*pi*2/19
            p=Vector((cos(u),sin(u),0));bolt(g,Vector((X,Y,z+.009))+p*.465,p,'iron',.007)
    for i in range(7):
        with a.at(frame((X,Y,0),i*pi*2/7+.14)):
            a.box('ox',.454,-.014,-2.318,.467,.014,-.88)
    for j in range(4):
        with a.at(frame((X,Y,0),pi*j/2+.69)):
            a.box('cast',.411,-.034,-2.376,.495,.034,-2.224)
    # Cast arch and shoulder, firepot, clamped mica door, shaker and ash pan
    a.box('ox',1.238,3.952,-2.336,1.408,4.502,-.965)
    a.box('cast',1.355,3.965,-2.325,1.434,4.489,-.994)
    for y in [3.963,4.465]:
        a.box('cast',1.411,y,-2.335,1.456,y+.025,-.984)
        for j in range(10):bolt(g,(1.455,y+.012,-2.284+j*.136),(1,0,0),'ox')
    for z in [-2.319,-2.11,-1.681,-1.438,-1.005]:
        a.box('ox',1.43,3.958,z,1.466,4.496,z+.021)
    a.box('iron',1.419,4.002,-1.366,1.447,4.452,-1.209)
    card(g,(1408,0,640,192),(1.4478,Y,-1.286),.425,.128)
    for y in [4.029,4.425]:bolt(g,(1.448,y,-1.282),(1,0,0),'brass',.007)
    # Upper damper
    hoop(g,'cast',1.445,Y,-1.535,.093,.015)
    hoop(g,'iron',1.463,Y,-1.535,.081)
    for j in range(6):
        with a.at(frame((1.473,Y,-1.535),j*pi/3,'X')):
            a.box('black',-.009,.024,-.011,.001,.065,.012)
    bolt(g,(1.474,Y,-1.535),(1,0,0),'brass',.02)
    a.box('black',1.435,4.033,-2.058,1.449,4.421,-1.735)
    for j in range(2):
        y=4.022+j*.346
        a.box('cast',1.447,y,-2.061,1.483,y+.063,-1.732)
        z=-2.061+j*.249
        a.box('iron',1.447,4.081,z,1.483,4.369,z+.08)
        z=-2.04+.212*j
        g.rod('ox',(1.48,4.035,z),(1.48,4.035,z+.081),.016,14)
        a.box('ox',1.48,4.032,z+.018,1.495,4.11,z+.053)
        bolt(g,(1.494,4.09,z+.035),(1,0,0))
    a.box('mica',1.481,4.077,-1.983,1.484,4.373,-1.804)
    strip(g,'lampblack',[(1.479,y,z) for y,z in [(4.08,-1.99),(4.373,-1.99),(4.373,-1.807),(4.08,-1.807)]])
    for j in range(6):
        y=4.083+.057*j
        a.box('cast',1.484,y,-1.984,1.496,y+.009,-1.803)
    for z in [-1.986,-1.818]:a.box('ox',1.48,4.082,z,1.498,4.382,z+.012)
    g.rod('iron',(1.46,4.392,-1.87),(1.536,4.392,-1.87),.013)
    bend(g,'iron',[(1.536,4.392,-1.87),(1.556,4.414,-1.834),(1.555,4.486,-1.754)],.009)
    bend(g,'steel',[(1.554+.017*sin(i*.52),4.424+.00052*i+.011*cos(i*.52),-1.824+.0006*i-.011*cos(i*.52)) for i in range(127)],.0023,6)
    a.box('iron',1.415,4.003,-2.287,1.48,4.451,-2.125)
    for i in range(9):a.box('black',1.479,4.059+.04*i,-2.255,1.483,4.075+.04*i,-2.19)
    a.box('cast',1.465,3.992,-2.321,1.594,4.462,-2.299)
    g.finish();a.finish()
    g=Batch('la_furnace_1')
    g.box('fire',1.448,4.077,-1.987,1.477,4.376,-1.804)
    g.finish()
    octopus(X,Y)
def octopus(X,Y):
    g=Batch('st_basement_octopus')
    # Long runs turn to registers early enough to clear the walk and the sheets.
    for i,(a,end,r) in enumerate([(-2.23,(.508,2.934),.108),(-1.28,(1.49,2.854),.117),(-.33,(2.28,3.865),.098),(.70,(3.37,4.737),.088),(1.88,(.414,4.904),.093),(2.98,(.27,4.102),.101)]):
        A=Vector((X+.323*cos(a),Y+.323*sin(a),-.928))
        B=Vector((*end,-.428))
        length=(B-A).xy.length
        v=Vector((B.x-A.x,B.y-A.y,0)).normalized()
        k=min(length*.72,.425)
        H=A+v*k;H.z=B.z
        points=cubic(A,A+Vector((0,0,.54)),H-v*(k*.67),H,15)
        bend(g,'tape',points,r,24,.83)
        if length>.46:
            bend(g,'zinc',[H,B],r*.99,24)
            for j in range(max(1,int((B-H).length/.385))):
                p=H+(B-H)*(j+.34)/max(1,int((B-H).length/.385))
                g.rod('iron',p,p+v*.019,r*1.024,20)
            g.rod('zinc',B,B+Vector((0,0,.14)),r,24)
        for j in (2,5,9,12,14):
            pp=points[j];u=(points[j+1]-points[j-1]).normalized()
            g.rod('felt',pp-u*.014,pp+u*.014,r+.004,24)
        g.rod('ox',A,A+Vector((0,0,.094)),r+.011,24)
    # Inspection tag threaded through a screw on the side of the jacket
    a=-.82
    with g.at(frame((X,Y,0),a)):
        bolt(g,(.465,0,-1.23),(1,0,0),'brass',.009)
        for s in [-1,1]:g.rod('felt',(.471,0,-1.23),(.482,s*.012,-1.414),.0013,6)
        with g.at(frame((.483,0,-1.513),-.12,'X')):
            g.box('felt',-.002,-.09,-.12,.001,.09,.12)
            card(g,(1024,0,384,512),(.002,0,0),.18,.24)
            bolt(g,(.002,0,.105),(1,0,0),'brass',.005)
    g.finish()

palette.update({'clinker':('80513c',.82),'shard':('7d4a30',.86),'grout':('70655c',.94)})
maps.update({m:(.37,.472,m) for m in ('clinker','shard','grout')})

def rubble(g):
    # Loose spalled face brick, strewn joint sand and a few broken headers.
    r=random.Random(771)
    def stone(x,y,z,w,d,h,m,angle,broken=False):
        with g.at(frame((x,y,z),angle)):
            w*=.5;d*=.5
            k=r.uniform(.03,.084) if broken else r.uniform(.008,.033)
            loop=[(-w+k,-d),(-w*.42,-d+r.uniform(0,.006)),(.16*w,-d),(.77*w,-d+.003),(w,-.78*d),(w,.89*d),(.8*w,d),(-.74*w,d),(-w,.73*d),(-w,-.49*d)]
            uoff=r.random();voff=r.random()
            n=len(loop)
            rings=[]
            for i in range(4):
                v=[]
                for j,(a,b) in enumerate(loop):
                    edge=r.uniform(.001,.007) if i in (0,3) else 0
                    zv=[.0001,h*r.uniform(.064,.23),h*(1-r.uniform(.084,.327)),h][i]
                    edge=min(edge,.27*d,.18*w)
                    if i==3 and j==2:edge+=min(.2*w,r.uniform(.004,.015))
                    if m=="grout" and i>1:zv*=r.uniform(.32,1.04)
                    v.append((a-math.copysign(edge,a),b-math.copysign(edge,b),zv))
                rings.append(g.points(v))
            g.face(list(range(rings[0],rings[0]+n))[::-1],m)
            for i in range(3):
                for j in range(n):
                    a,b=rings[i:i+2];t=(j+1)%n
                    mat=m if i==1 or m=='grout' else r.choice(['shard',m,'shard'])
                    g.face([a+j,a+t,b+t,b+j],mat,[(uoff+j*.045,voff+i*.022),(uoff+j*.045+.045,voff+i*.022),(uoff+j*.045+.045,voff+i*.022+.023),(uoff+j*.045,voff+i*.022+.023)])
            g.face(list(range(rings[3],rings[3]+n)),m)
    for j,(x,y,w,d,a) in enumerate([(1.545,5.255,.205,.112,.11),(1.761,5.251,.203,.107,-.06),(1.632,5.252,.212,.108,-.133),(1.795,5.29,.107,.099,.42)]):
        z=-1.532+(.067 if j>=2 else 0)
        stone(x,y,z,w,d,.063,'clinker',a,j==3)
        for k in range(12):
            u=r.uniform(-w*.33,w*.33);v=r.uniform(-.034,.034)
            stone(x+u,y+v,z+.059,r.uniform(.022,.071),r.uniform(.019,.042),r.uniform(.007,.013),'grout',r.random()*2)
    for j in range(115):
        a=r.uniform(1.272,2.102);b=r.uniform(5.089,5.381)
        scale=.001+.013*r.random()**2.5
        with g.at(frame((a,b,-1.534),r.random()*pi)):
            s=scale*r.uniform(.44,1.37);h=scale*r.uniform(.17,.87)
            k=g.points([(-s,-scale*.74,0),(s,-scale*.39,0),(s*.66,scale*.81,0),(-s*.74,scale,0),(-s*.63,-scale*.3,h),(.44*s,.56*scale,h*.62)])
            mat=r.choice(['grout','grout','shard','clinker'])
            for face in [(0,1,4),(1,2,5),(2,3,5),(3,0,4),(4,1,5),(3,4,5),(3,2,1,0)]:
                g.face([k+i for i in face],mat)
def preserves():
    g=Batch('st_basement_preserves')
    for j in range(4):
        for i in range(6):
            if (j,i) in [(2,0),(1,3),(0,4)]:continue
            k=(j+i//3)%6
            x=.398+.134*i;y=1.473+rng.uniform(-.027,.002);z=-2.269+j*.358
            h=rng.uniform(.146,.224);r=rng.uniform(.046,.058);l=h-.057
            if i==5:continue  # Preserve the random stream on the shortened shelf.
            # Dark glossy glass over fruit, air gap, raised shoulder, zinc screw rim
            g.lathe(['claret','pickles','peach','claret','claret','pickles'][k],x,y,[(z+.003,r*.8),(z+.009,r*.958),(z+l,r*.961),(z+l+.009,r*.82)],20)
            g.lathe('glass',x,y,[(z,r*.82),(z+.005,r*.97),(z+.011,r),(z+h-.05,r),(z+h-.041,r*.96),(z+h-.029,r*.798),(z+h-.012,r*.78)],24)
            for a in (.013,.022):g.rod('glass',(x,y,z+h-a),(x,y,z+h-a+.003),r*.826,20)
            g.lathe('brass' if i%3 else 'zinc',x,y,[(z+h-.016,r*.85),(z+h-.013,r*.89),(z+h-.004,r*.89),(z+h,r*.85),(z+h+.001,r*.69),(z+h-.001,r*.61)],24)
            for off in [0,.009]:g.rod('iron',(x,y,z+h-.014+off),(x,y,z+h-.012+off),r*.90,22)
            angle=rng.uniform(.23,1.51) if i!=5 else .065
            wrapper(g,((k%2)*512,(k//2)*128,512,128),(x,y,z+.46*l+.009),r+.001,angle,2.46,.033)
    g.finish()
def tin(g,x,y,z,r,k):
    h=r*2.42;m=['red','green','blue'][k]
    g.lathe(m,x,y,[(z,.97*r),(z+.008,r),(z+h-.006,r),(z+h,r*.98)],26)
    for a in [z,z+h-.008]:
        g.lathe('zinc',x,y,[(a,r),(a+.001,r+.003),(a+.005,r+.003),(a+.007,r)],26)
    g.lathe('steel',x,y,[(z+h-.002,r),(z+h+.001,r*.94),(z+h+.004,r*.89),(z+h+.004,r*.82),(z+h+.001,r*.767)],28)
    for i in range(5):
        a=rng.uniform(.4,2.2);u=x+cos(a)*(r+.002);v=y+sin(a)*(r+.002)
        g.rod(['cream','green','ox'][k],(u,v,z+h),(u+.003,v,z+h-rng.uniform(.014,.07)),rng.uniform(.0014,.003),6)
    wrapper(g,(336*k,640,336,256),(x,y,z+.5*h),r+.0006,1.38+rng.uniform(-.53,.43),2.47,h*.769)
    bend(g,'iron',[(x+r*1.086*cos(t),y+r*1.04*sin(t),z+h*.77-r*1.38*sin(t)) for t in [pi*j/20 for j in range(21)]],.0026,6)
def bench():
    g=Batch('st_basement_shop',bevel=.0018)
    # Raised pegboard, slotted drawer handles and front vise
    g.box('hem',4.264,.263,-1.48,5.352,.305,-.827)
    for z in [-1.48,-.858]:g.box('hem',4.255,.287,z,5.361,.325,z+.031,grain='x')
    for x in [4.25,5.33]:g.box('hem',x,.29,-1.47,x+.034,.334,-.827)
    for x in (4.321,4.941):
        g.box('oak',x,1.174,-2.25,x+.275,1.19,-1.781)
        g.box('oak',x,1.169,-1.771,x+.275,1.19,-1.688)
        g.box('iron',x+.081,1.19,-1.743,x+.195,1.213,-1.718)
    for i in range(5):
        z=-1.805-.103*i
        g.box('oak',4.614,1.174,z,4.927,1.19,z+.098)
        g.box('cast',4.704,1.191,z+.04,4.824,1.207,z+.067)
    g.box('zinc',4.354,.801,-1.578,4.492,1.027,-1.536)
    g.box('green',4.319,.997,-1.613,4.56,1.072,-1.459)
    g.box('green',4.319,1.101,-1.731,4.56,1.156,-1.459)
    for y in [1.056,1.096]:g.box('cast',4.315,y,-1.503,4.563,y+.024,-1.454)
    g.box('cast',4.722,.322,-1.125,4.768,.381,-1.024)
    g.box('hem',5.165,.344,-1.34,5.192,.372,-.912)
    for i in range(4):
        x=4.819+i*.044
        g.box('iron',x-.005,.337,-1.288,x+.005,.348,-1.026)
    g.box('hem',4.79,.312,-1.156,5.017,.377,-1.123,grain='x')
    g.finish()
    g=Batch('st_basement_handtools')
    card(g,(1024,576,1024,576),(4.808,.306,-1.155),1.047,.589,'y')
    g.rod('cast',(5.122,.361,-.948),(5.228,.361,-.948),.029,14,.022)
    g.rod('steel',(5.221,.361,-.948),(5.25,.361,-.948),.026,14)
    for s in (-1,1):
        bend(g,'cast',cubic((5.149,.357+s*.009,-.943),(5.11,.357+s*.009,-.938),(5.088,.357+s*.009,-.953),(5.062,.357+s*.009,-.984)),[.015-.011*i/18 for i in range(19)],9)
    for x in [5.147,5.213]:
        g.rod('zinc',(x,.301,-.976),(x,.376,-.976),.005,8)
    # A combination wrench hangs on the second tracing, pliers remain missing.
    g.rod('steel',(4.99,.328,-1.207),(4.99,.328,-.97),.014,8)
    for z in [-1.212,-.97]:
        bend(g,'zinc',[(4.99+.029*cos(t),.328,z+.029*sin(t)) for t in (i*pi/11 for i in range(23))],.008,8)
    g.rod('iron',(4.99,.306,-.952),(4.99,.345,-.952),.005,9)
    for j in range(4):
        x=4.819+j*.044
        with g.at(frame((x,.345,-1.13))):
            g.lathe(['red','black','rail','green'][j],0,0,[(0,.014),(.018,.016),(.028,.012),(.046,.014),(.109,.017),(.123,.012),(.128,.006)],14)
            g.lathe('zinc',0,0,[(-.013,.008),(0,.012),(.007,.012)],12)
    for i in range(3):
        y=.783+i*.069
        g.rod('rail',(4.59,y,-1.566),(4.788,y,-1.566),.017,14)
        g.rod('steel',(4.788,y,-1.566),(4.907+.019*i,y,-1.566),.006,10)
        g.rod('brass',(4.766,y,-1.566),(4.79,y,-1.566),.0175,12)
        g.box('zinc',4.904+.019*i,y-.009,-1.568,4.938+.019*i,y+.009,-1.564)
    for x in [4.385,4.513]:bolt(g,(x,1.156,-1.518),(0,1,0),'steel')
    g.rod('iron',(4.425,1.07,-1.679),(4.425,1.252,-1.679),.021,16)
    g.rod('steel',(4.36,1.236,-1.849),(4.467,1.236,-1.572),.009)
    for k in [0,1,2]:tin(g,4.437+.205*k,.511,-1.585,.081,k)
    for i in range(2):tin(g,5.13,.479+.195*i,-1.585,.089,i)
    # Cloth-covered cable runs sweep from the conduit bushings.
    for j in range(5):
        x=2.764+.067*j;s=-1 if j<3 else 1
        path=cubic((x,.333,-.748),(x,.379,-.565),(x+.13*s,.31,-.489),(x+.39*s,.329,-.413+j*.011))
        bend(g,'tape',path,.011,12,3.4)
        for i in [0,3,16]:
            g.rod('cast',path[i],path[i+1],.013,12)
    g.finish()
def life():
    g=Batch('st_basement_tools')
    # Storage boxes on the top tier, old newsprint tied in two directions.
    for i,(x,y,z,w,d,h) in enumerate([(.319,1.351,-.837,.344,.227,.235),(.689,1.36,-.837,.342,.205,.244),(.702,1.357,-.593,.314,.211,.149)]):
        m=['green','red','trim'][i]
        g.box(m,x,y,z,x+w,y+d,z+h-.031)
        g.box(m,x-.006,y-.005,z+h-.035,x+w+.006,y+d+.005,z+h)
        for xx in (x+.047,x+w-.059):
            g.box('felt',xx,y-.007,z+.002,xx+.014,y+d+.007,z+h+.001)
        card(g,(512*(i%2),384+i//2*128,512,128),(x+w*.5,y+d+.001,z+h*.42),.234,.062,'y',rng.uniform(-.07,.07))
    for i in range(27):
        x=.67+rng.uniform(-.019,.019);y=1.961+rng.uniform(-.017,.017);z=-1.539+.006*i
        g.box('felt',x-.16,y-.129,z,x+.16,y+.129,z+.006)
    card(g,(1408,192,640,384),(x,y,z+.0066),.316,.254,'z')
    for t in (.596,.77):
        g.box('trim',t,1.813,-1.535,t+.007,2.12,z+.008)
    # Quick release latch and lid perimeter
    for h in (-1.647,-1.626):
        g.box('cast',.886,1.655,h,.906,2.911,h+.005)
    for y in [2.158,2.40]:
        g.box('zinc',.916,y,-1.606,.962,y+.018,-1.553)
    g.rod('cast',(.961,2.158,-1.572),(.961,2.419,-1.572),.013)
    g.box('zinc',.894,2.608,-1.823,.9,2.842,-1.745)
    card(g,(1536,1920,512,128),(.901,2.725,-1.784),.226,.064,'x')
    # Runner sled, ash slats and faded red shoes
    with g.at(frame((2.016,.495,-2.44),.118,'X')):
        for j in range(5):
            x=(j-2)*.066
            g.box('oak',x-.028,-.014,.032,x+.028,.006,1.066,shift=(x,.3))
        for j in range(3):g.box('red',-.198,-.044,.11+j*.384,.198,.01,.146+j*.384,grain='x')
        g.box('hem',-.226,-.001,1.02,.226,.023,1.065,grain='x')
        for s in (-1,1):
            x=.169*s
            bend(g,'red',[(x,.098,.006),(x,.098,.93)]+cubic((x,.098,.96),(x,.092,1.103),(x,-.036,1.168),(x,-.037,.98)),.014,9)
            for j in range(3):
                z=.127+j*.384
                g.rod('iron',(x,-.023,z),(x,.098,z),.012,9)
                bolt(g,(x,.008,z),(0,1,0),'steel')
            bend(g,'trim',cubic((x,0,1.037),(x,.111,.42),(0,.126,.357),(0,.118,.451)),.006,7)
    g.finish()
    collision('basement_sled',(1.785,.251,-2.45,2.262,.61,-1.283))
    wheelchair()
def wheelchair():
    g=Batch('st_basement_folded')
    # Folded hospital chair viewed edge-on at the freezer's north end
    with g.at(frame((.737,3.291,-2.449),.036)):
        for s in (-1,1):
            y=.108*s
            def wheel(x,y,z,r,t,m):
                bend(g,m,[(x+r*cos(i*pi/22),y,z+r*sin(i*pi/22)) for i in range(45)],t,8)
            wheel(-.103,y,.309,.29,.019,'black')
            wheel(-.103,y,.309,.269,.009,'steel')
            wheel(-.103,y+s*.034,.309,.219,.008,'zinc')
            g.rod('iron',(-.103,0,.309),(-.103,y+s*.029,.309),.026)
            for j in range(24):
                a=j*pi/12
                g.rod('zinc',(-.103,y+.016*(-1)**j,.309),(-.103+.27*cos(a),y,.309+.27*sin(a)),.00185,5)
            wheel(.322,y,.091,.077,.014,'black')
            g.rod('iron',(.322,y-.02,.091),(.322,y+.022,.091),.043)
            g.rod('steel',(.322,y,.091),(.267,y,.291),.013)
            bend(g,'steel',[(-.344,y,.95),(-.186,y,.95),(-.146,y,.917),(-.102,y,.467),(.252,y,.467),(.278,y,.445),(.278,y,.182)],.014,12)
            g.rod('black',(-.357,y,.95),(-.243,y,.95),.021)
            g.rod('steel',(-.15,y,.673),(.227,y,.673),.012)
            g.rod('iron',(.212,y,.67),(.219,y,.451),.013)
            g.box('black',-.147,y-.025,.671,.241,y+.025,.701)
            g.rod('steel',(-.089,y,.267),(.213,-y,.461),.013)
            g.box('black',-.142,y-.015,.463,.25,y+.015,.485)
            for k in range(9):
                t=k/8
                g.rod('coat',(-.136,y*t,.518),(-.174+.022*sin(t*9),y*t,.87),.016,7)
    g.finish()
    collision('basement_chair',(.291,3.091,-2.45,1.184,3.504,-1.461))

def cellar_details():
    bench();life()
    g=Batch('st_basement_foundation')
    x=1.94;y=3.14
    g.lathe('ox',x,y,[(-2.453,.121),(-2.449,.124),(-2.446,.115)],40)
    g.lathe('black',x,y,[(-2.448,.091),(-2.445,.093)],40)
    for i in range(-5,6):
        v=.016*i;t=sqrt(.093**2-v*v)
        g.box('cast',x+v-.004,y-t,-2.446,x+v+.004,y+t,-2.442)
    g.box('cast',x-.094,y-.004,-2.444,x+.094,y+.004,-2.441)
    for i in range(4):
        a=pi*i*.5+.33;bolt(g,(x+.105*cos(a),y+.105*sin(a),-2.446),(0,0,1),'iron',.004)
    for i in range(142):
        x=rng.gauss(1.33,.312);y=rng.gauss(3.733,.303)
        if .38<x<2.1 and 3.18<y<4.58:
            r=rng.uniform(.0013,.0105)
            g.lathe('black',x,y,[(-2.451,r),(-2.449+r*.58,.68*r),(-2.448+r*.74,.41*r)],5,False)
    g.finish()
    # Crumbling brick and lime mortar in the old hatch.
    g=Batch('st_basement_reveal',bevel=.0024)
    for h in [-1.577,-1.053]:
        for i in range(5):
            a=1.2+i*.20
            g.box('clinker',a,5.085+rng.uniform(-.021,.011),h,a+.193,5.331,h+.043,shift=(i*.079,h*.337))
        g.box('grout',1.203,5.103,h+.002,2.185,5.321,h+.039)
    for j in range(6):
        z=-1.54+.082*j
        for x in [1.176,2.174]:
            g.box('clinker',x,5.071+rng.uniform(-.015,.022),z,x+.063,5.37,z+rng.uniform(.071,.077),shift=(j*.137,x*.29))
            g.box('grout',x+.004,5.093,z+.062,x+.06,5.362,z+.085)
    g.finish()
    g=Batch('st_basement_spalling')
    rubble(g)
    g.finish()
    g=Batch('st_basement_webs')
    for j in [0,1,3,4,7,8,9,10,11]:
        yy=.354+j*.404
        for x,s in [(.252,1),(5.94,-1)]:
            # Keep the transparent corner of each web safely above the
            # tallest walking camera, even in the rear aisle.
            w=rng.uniform(.23,.62);h=rng.uniform(.119,.223);k=rng.randrange(4)
            c=Vector((x,yy,-.412));u=Vector((w*s,.027,0));d=Vector((.003*s,-.023,-h))
            strip(g,'web',[c+d,c+d+u,c+u,c],((k%2)*1024,(k//2)*1024,1024,1024),s==1)
    for x,y in [(1.27,4.99),(.92,3.72),(2.59,.268),(4.49,.373),(3.77,5.083)]:
        strip(g,'web',[(x,y,-.645),(x+.32,y,-.645),(x+.32,y,-.317),(x,y,-.317)],(0,0,1024,1024))
    g.finish()
