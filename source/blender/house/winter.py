"""Exterior. Load after the rooms so the builder shares their scale and shader library."""
import numpy as np
palette.update({'autumn':('af612b',.61),'crust':('dbe6ee',.4),'maple':('3c342f',.35),'glaze':('93a1aa',.176),
    'sleet':('b1c6d3',.06,0.,.52),'bare':('dde3e6',.45),'arrival':('dde3e6',.41),
    'frozenboard':('77838a',.4),'slateboard':('777977',.49),'brushmat':('67412a',.78),'slush':('798089',.42)})
macros.extend(['crust','maple'])
maps.update({'autumn':(.13,.13,'autumn'),'crust':(1.15,1.15,'crust'),'maple':(1.6,1.8,'maple'),'glaze':(.62,1.1,'glaze'),
    'sleet':(.16,.46,'sleet','glass'),'bare':(5.,8.,'bare'),'arrival':(1.51,2.29,'arrival'),
    'frozenboard':(6.516,1.934,'frozenboard'),'slateboard':(.16,2.32,'slateboard'),'brushmat':(.902,.572,'brushmat'),'slush':(5.66,10.,'slush')})
def ground(name):
    g=Batch('st_outside_'+name)
    data=np.load(HERE/(name+'.npz'))
    coords=data['p'].tolist()
    if name=='drifts':
        for p in coords:
            if p[0]<-10.:p[0]=-10.+(p[0]+10.)*.71
    g.verts=coords.copy()
    border=set()
    def ed(a,b):
        if (b,a) in border:border.remove((b,a))
        else:border.add((a,b))
    for f in data['f'].tolist():
        a,b,c=f;ed(a,b);ed(b,c);ed(c,a)
        x,y,z=coords[a]
        s=[coords[a],coords[b],coords[c]]
        m='crust';tx=ty=0
        if name=='drifts':
            if 4.35<x<9.33 and -9.96<y<-2.04:m='bare';tx=4.34;ty=-10
        elif 4.688<x<6.161:m='arrival';tx=4.68;ty=-2.27
        g.face(f,m,[(X-tx,Y-ty) for X,Y,Z in s],True)
    # Locate the exposed skirts. Hidden bottoms and buried edges stay open.
    to=dict(sorted(border))
    assert len(to)==len(border)
    while to:
        q=next(iter(to));loop=[]
        while q in to:
            loop.append(q);q=to.pop(q)
        assert q==loop[0]
        if name=='drifts':continue
        z={'blow':-.089,'stoop':-.19}[name]
        k=g.points([(coords[i][0],coords[i][1],z) for i in loop])
        for i,b in enumerate(loop):g.face([b,loop[i-1],k+(i-1)%len(loop),k+i],'crust')
        # Hidden against boards. Do not spend any lightmap on its underside.
    g.finish()
def drip(g,x,y,z,L,r,n=6):
    def p(t):return (x+.03*t*L,y+.023*L*t,z-L*t)
    bend(g,'sleet',[p(t) for t in (0,.25,.73,1)],[r,r*.81,r*.39,max(.00065,r*.094)],n)
def cap(g,x,y,z,w,d,h,angle=0,N=18):
    """Rolled, offset crest along the upper side of an exposed board or rail."""
    with g.at(frame((x,y,z),angle)):
        profile=[(-.49,-.12),(.48,-.12),(.52,.34),(.35,.83),(.01,1),(-.36,.89),(-.54,.32)]
        n=len(profile);phase=rng.random()*2*pi
        for i in range(N+1):
            x=i*w/N;T=max(.37,min(1.,.35+min(i,N-i)*.44))
            H=h*T*(1+.14*sin(5.28*x+phase)+rng.uniform(-.1,.1))
            Q=d*(1.+rng.uniform(-.034,.034))
            b=g.points([(x,a*Q,b*H) for a,b in profile])
            if not i:g.face(list(range(b,b+n))[::-1],'crust');continue
            for j in range(n):
                a=b+j;c=b+(j+1)%n
                g.face([a-n,c-n,c,a],'crust',[(x-w/N,j*d/n),(x-w/N,(j+1)*d/n),(x,(j+1)*d/n),(x,j*d/n)],True)
        g.face(list(range(b,b+n)),'crust')
def porchboards():
    g=Batch('st_outside_floorboards',bevel=.00135)
    g.box('slateboard',.453,-1.894,-.327,6.889,-.01,-.094)
    g.box('cream',.41,-1.919,-.292,6.928,-1.889,-.084)
    for i in range(64):
        x=.412+i*.1018
        g.box('frozenboard',x,-1.931+rng.uniform(-.001,.001),-.096,x+.1003,-.016,-.049+rng.uniform(-.0008,.0006),(-.412,1.934))
    g.box('slateboard',4.618,-2.249,-.338,6.195,-1.902,-.211,(0,0),'x')
    for i in range(3):
        y=-2.251+.108*i
        g.box('slateboard',4.599,y,-.212,6.216,y+.106,-.173,(rng.random(),rng.random()),'x')
    for j in range(7):
        y=10.22+.108*j
        g.box('slateboard',5.12,y,-.297,6.55,y+.106,-.063,(rng.random(),rng.random()),'x')
    g.box('brushmat',4.969,-.69,-.050,5.871,-.118,-.034,(-4.969,.69))
    g.finish()
    g=Batch('st_outside_nails')
    for i in range(64):
        for y in (-1.859,-1.24,-.608,-.076):
            x=.463+i*.1018+rng.uniform(-.018,.018)
            g.rod('iron',(x,y,-.054),(x,y,-.0483),.0043,6)
    g.finish()
def porchrail():
    g=Batch('st_outside_veranda',bevel=.002)
    ice=Batch('st_outside_roofice')
    for x in (.542,3.42,4.673,6.128,6.792):
        top=2.492 if x in (.542,3.42,6.792) else .981
        with g.at(frame((x,-1.766,0))):
            g.box('cream',-.087,-.087,-.053,.087,.087,.631)
            for w,z,Z in [(.101,-.051,.057),(.096,.046,.092),(.094,.563,.599),(.104,.601,.637),(.094,.636,.65)]:
                g.box('cream',-w,-w,z,w,w,Z)
            if top>1:
                g.box('cream',-.065,-.065,.644,.065,.065,top)
                for w,z,Z in [(.08,.648,.676),(.071,2.325,2.38),(.089,2.379,2.413),(.104,2.412,2.478)]:g.box('cream',-w,-w,z,w,w,Z)
            else:
                g.box('cream',-.069,-.069,.645,.069,.069,.958)
                g.box('cream',-.086,-.086,.958,.086,.086,.987)
                cap(ice,x-.089,-1.766,.986,.178,.181,.062,N=5)
    for x,y,w,ang in [(.542,-1.766,2.878,0),(3.42,-1.766,1.253,0),(6.128,-1.766,.664,0),
                      (.542,-1.766,1.745,pi/2),(6.792,-1.766,1.745,pi/2)]:
        with g.at(frame((x,y,0),ang)):
            g.box('cream',.086,-.036,.087,w-.086,.036,.142)
            g.box('cream',.065,-.038,.795,w-.065,.038,.83)
            g.box('cream',.065,-.058,.83,w-.065,.058,.876)
            count=round((w-.179)/.132)
            for i in range(count):
                a=.09+(w-.18)*(i+.5)/count
                g.box('cream',a-.019,-.019,.141,a+.019,.019,.797)
        cap(ice,x+.065*cos(ang),y+.065*sin(ang),.875,w-.13,.119,.064,ang,max(4,int(15*w)))
        for i in range(int(6*w)):
            dist=rng.uniform(.084,w-.084)
            drip(ice,x+cos(ang)*dist+sin(ang)*.058,y+sin(ang)*dist-cos(ang)*.058,.867,rng.uniform(.032,.147),rng.uniform(.005,.015))
    # Beaded porch ceiling, boxed beam, shallow shed roof, edging and gutter.
    for i in range(22):
        y=-2.022+i*.092
        g.box('cream',.33,y,2.487,7.012,y+.090,2.523)
    g.box('cream',.336,-1.864,2.447,7.,-1.667,2.519)
    for x in (.328,6.916):g.box('cream',x,-2.02,2.439,x+.11,0,2.574)
    g.sweep('slateboard',(.31,0,0),(0,1,0),(0,0,1),(1,0,0),[(-2.068,2.512),(-2.068,2.622),(0,2.994),(0,2.518)],6.748)
    g.box('cream',.304,-2.078,2.461,7.061,-2.061,2.638)
    g.sweep('steel',(.305,0,0),(0,1,0),(0,0,1),(1,0,0),[(-2.071,2.608),(-2.071,2.507),(-2.144,2.506),(-2.192,2.576),(-2.192,2.611),(-2.175,2.611),(-2.175,2.597),(-2.182,2.597),(-2.181,2.579),(-2.139,2.517),(-2.081,2.517),(-2.081,2.608)],6.76)
    ice.sweep('crust',(.296,0,0),(0,1,0),(0,0,1),(1,0,0),[(-2.157,2.59),(-2.155,2.719),(-.007,3.109),(-.007,2.991)],6.775)
    cap(ice,.278,-2.119,2.694,6.798,.203,.049,N=63)
    for i in range(145):
        x=rng.uniform(.323,7.032)
        t=rng.random()**2
        L=(.065+t*.36)*(.64+.36*cos(x*7.31))
        if 5.12<x<5.68:L*=.45
        drip(ice,x,-2.184+rng.uniform(-.006,.016),2.574,L,.006+.017*t,7)
    for x in (.61,2.07,3.64,5.1,6.86):
        g.box('iron',x-.014,-2.196,2.593,x+.014,-2.04,2.626)
    g.finish();ice.finish()

def branch(g,pts,rsides,hero=True):
    # Radius contains a clear shell of freezing rain. Rings share vertices, so
    # the wet crown catches a continuous reflection down into the thinner tips.
    r=rsides[0]
    n=(16 if r>.16 else 11 if r>.07 else 8 if r>.03 else 6 if r>.012 else 5) if hero else (8 if r>.083 else 5 if r>.019 else 4)
    z=Vector((0,0,1));u=None;L=0
    phase=rng.random()*1.41
    for i,p in enumerate(pts):
        t=pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]
        if t.length<1e-5:t=z.copy()
        t.normalize()
        if u is None:u=t.orthogonal().normalized()
        v=t.cross(u).normalized();u=v.cross(t).normalized()
        radius=rsides[i]
        # A dripping terminal ends in a point, even through the transparent coating.
        ice=(.00248+min(radius*.063,.0042))*(.198 if i==len(pts)-1 else 1.)
        dirs=[u*cos(2*pi*j/n)+v*sin(2*pi*j/n) for j in range(n)]
        k=g.points([p+a*(radius*(1+.021*sin(i+7*j)*min(1,radius*12))+ice*(1.1+.37*a.z)) for j,a in enumerate(dirs)])
        if not i:g.face(list(range(k,k+n))[::-1],'maple');continue
        l=L+(p-pts[i-1]).length
        for j in range(n):
            a=k+j;b=k+(j+1)%n
            U=phase+j/n*2*pi*max(.01,r);V=phase+(j+1)/n*2*pi*max(.01,r)
            c=(dirs[j].z+dirs[(j+1)%n].z)*.5
            m='maple'
            if c>.816 and .018<radius<.067:m='crust'
            elif (c>.38 and radius<.09) or (radius<.0085 and c>-.32):m='glaze'
            g.face([a-n,b-n,b,a],m,[(U,L),(V,L),(V,l),(U,l)],True)
        if hero and r>.006 and abs(t.z)<.79 and rng.random()<.27:
            H=p.lerp(pts[i-1],rng.random())
            drip(g,H.x,H.y,H.z-.53*radius,rng.uniform(.036,.159),rng.uniform(.004,.011),5)
        L=l
    g.face(list(range(k,k+n)),'glaze')
def wintertree(g,index,x,y,h,angle,hero=False,thin=.0):
    npz=np.load(HERE/('tree%d.npz'%index))
    coords=npz['lines'];seq=np.split(coords,np.cumsum(npz['steps'])[:-1])
    scale=h/coords[:,2].max()
    # The preset attaches forks to Bezier curves. Snap them to the tessellated
    # parent when thinning or bending would otherwise open a gap at a graft.
    seen=0;roots=np.zeros((len(coords)*3,3));spans=roots.copy()
    near_lamp=(index==2 and 7.4<x<10. and y<11.)
    twig_rng=random.Random(17656)
    prune=set()
    if hero:
        # Keep the load-bearing forks. Thin only free terminal stems to give
        # the frozen crown sky holes without leaving disconnected branches.
        ids=np.repeat(np.arange(len(seq)),npz['steps']-1)
        seg=np.asarray([(a,b) for s in seq for a,b in zip(s,s[1:])])
        A=seg[:,0,:3];D=seg[:,1,:3]-A;M=np.maximum(1.e-9,(D*D).sum(1))
        parents=set();n=0
        for i,s in enumerate(seq):
            if i:
                u=np.clip(((s[0,:3]-A[:n])*D[:n]).sum(1)/M[:n],0,1)
                err=A[:n]+D[:n]*u[:,None]-s[0,:3]
                parents.add(int(ids[np.einsum('ij,ij->i',err,err).argmin()]))
            n+=len(s)-1
        leaves=sorted(set(range(len(seq)))-parents)
        prune=set(twig_rng.sample(leaves,len(seq)//3))
        print('Open maple',len(seq),len(prune),'terminal stems removed',flush=True)
    for idx,s in enumerate(seq):
        if idx in prune:continue
        if s[0,3]<thin:continue
        pts=[];rs=[]
        for j,(A,B,C,D) in enumerate(s.tolist()):
            # A single deformation field across the entire crown keeps every
            # graft attached. Loaded limbs hang lower at the outer extremities.
            X=x+scale*(cos(angle)*A-sin(angle)*B)
            Y=y+scale*(sin(angle)*A+cos(angle)*B)
            Z=-.365+scale*(C-.054*(A*A+B*B)-.011*abs(A)*C)
            if hero:
                # The heavy outer crown has sagged under the glaze. The centre
                # still carries the weight of the tree. Leave the gutter clear.
                X=x+4.9*math.tanh((X-x)/6.23)
                Y=y+3.47*math.tanh((Y-y)/4.86)
                Z=-.372+scale*C
                if C>2.38 or hypot(A,B)>1.2:
                    Z-=scale*(.015*(A*A+B*B)+.014*abs(A)*C)
                    Z=1.07+math.log1p(math.exp((Z-1.07)*1.7))/1.7
                if X>4.02 and C>2.:Z+=.47*min(1.0,(X-4.02)/1.73)
                D*=min(.99,.405+.255*min(1,D/.135)+.31*max(0,1.-C/2.36))
            else:
                D*=.7
            if near_lamp and -1<Y<10.8 and X<x:X=x-.745*math.tanh((x-X)/.928)
            elif x<-.1 and -1<Y<10.8:X=min(-.55,X)
            elif y>11.1 and -.8<X<7.8:Y=max(11.33,Y)
            p=Vector((X,Y,Z))
            if len(pts) and (pts[-1]-p).length<.009:continue
            tail=1. if j<len(s)-1 else .22
            if j==len(s)-2 and j:tail=.79
            pts.append(p);rs.append(float(max(.00084,scale*D*tail)))
        if len(pts)<2:continue
        if near_lamp:
            # The branch immediately at the stair window needs more curves
            # than the other birches. Bow each internode under the ice.
            pp=[];rr=[]
            for j,(a,b) in enumerate(zip(pts,pts[1:])):
                pp.append(a);rr.append(rs[j])
                length=(b-a).length
                if length<.105:continue
                t1=b-pts[max(0,j-1)];t2=pts[min(j+2,len(pts)-1)]-a
                p=(a+b)*.5+(t1-t2)*.063
                sag=Vector((twig_rng.uniform(-.038,.044),twig_rng.uniform(-.047,.047),twig_rng.uniform(.031,.113)))
                pp.append(p+length*sag);rr.append(.52*rs[j]+.48*rs[j+1])
            pts=pp+[pts[-1]];rs=rr+[.00052]
            rs=[max(.00047,z*(1.-.48*(i/(len(rs)-1))**1.6)) for i,z in enumerate(rs)]
        if hero and rs[0]<=.024:
            # Weight bows even the last internode. The lateral crook is
            # continuous down any one shoot and changes at the next fork.
            pp=[];rr=[]
            bias=Vector((twig_rng.uniform(-.136,.148),twig_rng.uniform(-.149,.135),twig_rng.uniform(.057,.136)))
            for j,(a,b) in enumerate(zip(pts,pts[1:])):
                pp.append(a);rr.append(rs[j])
                L=(b-a).length
                if L<.105:continue
                T=(b-a).normalized()
                bulge=bias-T*bias.dot(T)
                q1=b-pts[max(0,j-1)];q2=pts[min(j+2,len(pts)-1)]-a
                for t in ((.25,.50,.75) if L>.39 else (.5,)):
                    pp.append(a.lerp(b,t)+((q1-q2)*.063+bulge*(.79*L))*4*t*(1-t))
                    rr.append(rs[j]*(1-t)+rs[j+1]*t)
            pts=pp+[pts[-1]];rs=rr+[rs[-1]]
        if hero and rs[0]>.024:
            smooth=[];sr=[]
            for j,(a,b) in enumerate(zip(pts,pts[1:])):
                d1=b-pts[max(0,j-1)];d2=pts[min(j+2,len(pts)-1)]-a
                smooth.extend([a,(a+b)*.5+(d1-d2)*.0625])
                sr.extend([rs[j],(rs[j]+rs[j+1])*.5])
            pts=smooth+[pts[-1]];rs=sr+[rs[-1]]
        if seen:
            a=roots[:seen];v=spans[:seen];delta=np.array(pts[0])-a
            f=np.clip(np.einsum('ij,ij->i',delta,v)/np.maximum(1e-12,np.einsum('ij,ij->i',v,v)),0,1)
            residual=delta-v*f[:,None]
            e=np.einsum('ij,ij->i',residual,residual);close=int(np.argmin(e))
            if e[close]<.25**2 and e[close]>1.e-8:
                newpoint=Vector(a[close]+v[close]*f[close])
                if (newpoint-pts[1]).length>.003:pts[0]=newpoint
        for a,b in zip(pts,pts[1:]):
            roots[seen]=a;spans[seen]=b-a;seen+=1
        branch(g,pts,rs,hero)
        if near_lamp and pts[-1].z<6.75 and pts[-1].y<5.07:
            a=pts[-1];T=(a-pts[-2]).normalized()
            for j in range(twig_rng.randrange(1,4)):
                d=(T+Vector((twig_rng.uniform(-.26,.51),twig_rng.uniform(-.75,.71),twig_rng.uniform(-.46,.61)))).normalized()
                L=twig_rng.uniform(.167,.389)
                b=a+L*(d*.45+Vector((.027,.044,.077)))
                c=a+L*(d*.822+Vector((.035,.044,.014)))
                tip=a+L*(d+Vector((.058,.031,-.083)))
                bend(g,twig_rng.choice(['maple','glaze','maple']),[a,b,c,tip],[.0043,.0031,.00178,.00049],4)
            if twig_rng.random()<.31:drip(g,a.x,a.y,a.z,.078,.005,5)
        if hero and rng.random()<.68:
            # Forks taper to tips with uneven ice beads and curved current-year growth.
            a=pts[-1];t=(a-pts[-2]).normalized()
            for side in range(rng.randrange(1,4)):
                v=(t+Vector((rng.gauss(0,.59),rng.gauss(0,.52),rng.gauss(-.07,.43)))).normalized()
                l=rng.uniform(.109,.396)
                u=Vector((twig_rng.uniform(-.12,.12),twig_rng.uniform(-.12,.12),.07))
                b=a+l*(.43*v+u)
                d=a+l*(.74*v+.68*u-Vector((0,0,.042)))
                c=a+v*l-Vector((.007,-.008,l*rng.uniform(.084,.278)))
                bend(g,rng.choice(['glaze','maple','maple']),[a,b,d,c],[.0044,.00318,.0019,.00061],4)
def forest():
    g=Batch('st_outside_old_maple')
    wintertree(g,4,3.175,-5.829,10.96,.446,True)
    rng.seed(377892)
    # Split a real limb from the same crown. All attached twigs keep their
    # original fork angles as it comes to rest in the snow beside the trunk.
    data=np.load(HERE/'tree4.npz')
    line=np.split(data['lines'],np.cumsum(data['steps'])[:-1])
    ids=np.repeat(np.arange(len(line)),data['steps']-1)
    seg=np.asarray([(a,b) for s in line for a,b in zip(s,s[1:])])
    A=seg[:,0,:3];D=seg[:,1,:3]-A;M=np.maximum(1.e-9,(D*D).sum(1))
    chosen={12};n=0
    for i,s in enumerate(line):
        if i>12:
            u=np.clip(((s[0,:3]-A[:n])*D[:n]).sum(1)/M[:n],0,1)
            err=A[:n]+D[:n]*u[:,None]-s[0,:3]
            if ids[np.einsum('ij,ij->i',err,err).argmin()] in chosen:chosen.add(i)
        n+=len(s)-1
    root=Vector(line[12][0,:3]);F=(Vector(line[12][-1,:3])-root).normalized()
    V=F.cross(Vector((0,0,1))).normalized();H=V.cross(F).normalized()
    base=Vector((4.486,-5.371,-.155))
    spur=random.Random(3210)
    def fall(pt):
        d=Vector(pt)-root;l=d.dot(F)*.804;a=d.dot(V)*.626;lift=d.dot(H)
        # Roll the branch onto the broken elbow. Its smaller forks splay
        # along the top of the drift and carry a few narrow streaks of ice.
        return base+Vector((-.477*l-.879*a,-.879*l+.477*a,
            max(-.188,-.047*l-.126*lift-.025*a+.021*sin(3.5*l+6.55*a))))
    for j in sorted(chosen):
        pts=[];rs=[]
        for x,y,z,d in line[j].tolist():
            p=fall((x,y,z))
            if pts and (p-pts[-1]).length<.006:continue
            pts.append(p);rs.append(.921*d+.0006)
        if len(pts)>1:
            branch(g,pts,rs,False)
            if j in (12,53):continue
            v=(pts[-1]-pts[-2]).normalized()
            for i in range(spur.randint(2,4)):
                u=pts[-2].lerp(pts[-1],spur.uniform(.37,1.))
                if u.z<-.301:continue
                w=(v+Vector((spur.uniform(-.76,.75),spur.uniform(-.82,.86),spur.uniform(.1,1.18)))).normalized()
                size=spur.uniform(.127,.328)
                mid=u+.52*size*w+Vector((.018,.024,.021))
                end=u+size*w
                bend(g,'maple',[u,mid,end],[.005,.00386,.00056],4)
                if i%2:drip(g,mid.x,mid.y,mid.z,spur.uniform(.022,.081),.0046,4)
    for j in range(19):
        theta=rng.random()*pi*2
        a=base+Vector((.031*cos(theta),-.029*cos(theta),.043*sin(theta)))
        g.rod('hem',a-Vector((.044,.035,0)),a+Vector((rng.uniform(.038,.14),rng.uniform(.022,.105),rng.uniform(.009,.066))),rng.uniform(.007,.022),5,.001)
    g.finish()
    for i,(j,x,y,h,a,t) in enumerate([(2,8.454,5.211,8.359,1.46,.0048),(3,-3.4,4.7,10.66,.015,.014),(2,2.01,14.77,8.66,1.95,.0054),(2,-3.71,-4.80,10.11,-1.8,.006)]):
        g=Batch('st_outside_tree_'+str(i))
        wintertree(g,j,x,y,h,a,False,t);g.finish()
def oldchair():
    g=Batch('st_outside_porchchair',bevel=.00145)
    b=Batch('st_outside_rockers')
    with g.at(frame((3.58,-.805,-.049),.737)),b.at(frame((3.58,-.805,-.049),.737)):
        for x in (-.231,.231):
            # Steam-bent rockers, legs, rounded plank arms and through bolts.
            for y in (-.184,.2):
                b.lathe('red',x,y,[(.048,.019),(.092,.021),(.125,.016),(.139,.021),(.166,.020),(.185,.014),(.318,.017),(.393,.024),(.443,.022),(.485,.016),(.516,.014),(.601,.023),(.613,.019)],12)
            b.rod('red',(x,-.182,.186),(x,.208,.186),.012)
            pts=[(x,t,.021+.296*t*t) for t in np.linspace(-.418,.489,16).tolist()]
            bend(b,'red',pts,.021,10)
            for y in (-.191,.187):bolt(b,(x,y,.198),(1 if x>0 else -1,0,0))
            g.box('red',x-.035,-.29,.61,x+.035,.264,.637,(rng.random(),0),'y')
            b.rod('red',(x,.18,.339),(x,.356,1.036),.022,12,.019)
            cap(b,x,-.297,.636,.558,.081,.031,pi/2,8)
        for y in (-.184,.2):b.rod('red',(-.23,y,.33),(.234,y,.33),.019)
        for i in range(8):
            y=-.214+.056*i;z=.391+.51*(y-.015)**2
            g.box('red',-.236,y,z,.236,y+.05,z+.021,(0,rng.random()),'x')
        for i in range(9):
            x=-.186+i*.0465
            b.rod('red',(x,.21,.447),(x,.356,1.022-.087*abs(x)),.009)
        for z,y in [(.456,.21),(.945,.338),(1.025,.36)]:b.rod('red',(-.236,y,z),(.236,y,z),.025)
        cap(b,-.255,.358,1.047,.51,.058,.022,N=8)
        cap(b,-.23,-.011,.415,.461,.423,.073,N=11)
    g.finish();b.finish()
    g=Batch('st_outside_shovel',bevel=.001)
    with g.at(frame((6.414,-.425,-.043),-.41)@frame((0,0,0),-.234,'X')):
        g.sweep('blue',(-.227,0,0),(0,1,0),(0,0,1),(1,0,0),[(-.065,0),(-.057,0),(.014,.114),(.025,.192),(.014,.304),(.002,.309),(.012,.19),(.003,.116)],.454)
        g.box('steel',-.23,-.067,-.01,.23,-.053,.018)
        for i in range(5):
            x=-.159+.08*i
            g.rod('steel',(x,-.057,.01),(x,-.043,.033),.004)
            g.rod('blue',(x,.003,.104),(x,.003,.297),.007)
        g.rod('hem',(0,.028,.147),(0,.028,1.225),.018,16)
        g.rod('steel',(0,.028,.13),(0,.028,.364),.024,14)
        g.rod('red',(0,.028,1.172),(0,.028,1.287),.026)
        for x in (-.091,.091):g.rod('red',(0,.028,1.287),(x,.028,1.421),.013)
        g.rod('red',(-.10,.028,1.42),(.1,.028,1.42),.02,14)
    g.finish()

def outside():
    reset()
    for name in ('drifts','blow','stoop'):ground(name)
    print('Snow field ready',flush=True)
    porchboards();porchrail();oldchair();siding()
    print('Porch ready',flush=True)
    forest()
    cables();washline();street();wagon();stormlitter()
    save('outside')

def wire(g,a,b,sag,R,kind='maple',n=25):
    a,b=Vector(a),Vector(b);pts=[]
    for i in range(n+1):
        t=i/n;p=a.lerp(b,t)
        p.z-=sag*4*t*(1-t)
        pts.append(p)
    bend(g,kind,pts,R,5)
    bend(g,'glaze',[p+Vector((0,0,R*.66)) for p in pts],R*.57,4)
    return pts
def cables():
    g=Batch('st_outside_streetlamp')
    for y in (-13.9,2.75,20.28):
        g.rod('maple',(8.851,y,-.49),(8.8,y,7.14),.136,13,.08)
        g.box('hem',8.016,y-.19,6.618,9.579,y-.079,6.759,grain='x')
        cap(g,8.008,y-.129,6.757,1.58,.122,.054,N=10)
        for x in (8.113,9.48):
            g.rod('iron',(8.8,y-.088,6.051),(x,y-.14,6.63),.019,6)
            g.lathe('green',x,y-.12,[(6.743,.04),(6.791,.031),(6.796,.06),(6.822,.041),(6.84,.056),(6.874,.041),(6.878,.058),(6.916,.035)],8)
        for z in (4.62,5.303,5.573,5.632,6.55):
            g.lathe('steel',8.806,y,[(z,.112),(z+.035,.112)],10)
    for a,b in [(-13.9,2.75),(2.75,20.28)]:
        for x,z,s,r in [(8.111,6.91,.563,.014),(9.48,6.91,.649,.014),(8.725,4.64,.797,.021)]:
            pts=wire(g,(x,a-.12,z),(x,b-.12,z),s,r,'maple',28)
            for i,p in enumerate(pts):
                if rng.random()<.24:drip(g,x,p.y,p.z,.119*rng.uniform(.85,1.9),r*.67,5)
    wire(g,(8.725,2.63,4.641),(7.221,.49,4.512),.301,.012)
    g.rod('iron',(7.19,.49,4.495),(7.28,.49,4.532),.029)
    g.rod('steel',(8.786,2.75,5.064),(10.393,2.75,5.72),.045)
    bend(g,'steel',[(8.79,2.75,5.59),(9.43,2.75,5.68),(10.42,2.75,5.72),(11.,2.75,5.72)],.041,10)
    g.lathe('iron',11,2.75,[(5.519,.268),(5.555,.287),(5.597,.269),(5.687,.21),(5.732,.111)],26)
    g.lathe('crust',11,2.75,[(5.626,.26),(5.71,.244),(5.752,.19),(5.779,.08)],18)
    g.lathe('obscure',11,2.75,[(5.435,.079),(5.452,.179),(5.52,.265)],24)
    for i in range(5):
        a=i*2*pi/5
        drip(g,11+.274*cos(a),2.75+.274*sin(a),5.526,rng.uniform(.072,.19),.018)
    g.finish()
def washline():
    fence=Batch('st_outside_fence')
    for x,y,ang,n in [(-3.04,-10.23,0,6),(-3.04,-10.23,pi/2,13),(-3.04,14.47,0,6)]:
        with fence.at(frame((x,y,0),ang)):
            for i in range(n+1):
                X=1.9*i
                with fence.at(frame((X,0,-.32),rng.uniform(-.041,.039),'Y')):
                    fence.box('slateboard',-.056,-.056,-.116,.056,.056,1.164,grain='z')
                    cap(fence,-.068,0,1.157,.139,.135,.056,N=3)
                if i==n:continue
                for z in (.106,.619):
                    fence.box('slateboard',X,-.079,z,X+1.9,-.043,z+.118,(0,rng.random()),'x')
                    cap(fence,X,-.061,z+.113,1.9,.064,.047,N=8)
                for j in range(11):
                    x=X+.086+j*.172
                    if rng.random()<.044:continue
                    h=rng.uniform(.787,.827)
                    with fence.at(frame((x,-.093,0),rng.uniform(-.031,.032),'Y')):
                        fence.sweep('slateboard',(0,-.014,0),(1,0,0),(0,0,1),(0,1,0),[(-.057,-.33),(.057,-.33),(.057,h-.04),(.024,h),(-.027,h),(-.057,h-.039)],.029)
    fence.finish()
    g=Batch('st_outside_clothesline')
    for x in (-1.852,4.548):
        g.rod('iron',(x,12.64,-.38),(x,12.64,1.863),.033,9)
        g.rod('iron',(x,11.971,1.86),(x,13.297,1.86),.026,9)
    for y in (12.06,12.65,13.19):
        pts=wire(g,(-1.852,y,1.86),(4.548,y,1.86),rng.uniform(.224,.528),.006,n=14)
        for j in (1,8,9,11):
            x,y,z=pts[j]
            g.rod('hem',(x-.01,y,z-.007),(x+.021,y,z+.084),.009,6)
    # Tin-roofed feeder hanging on a bent shepherd's crook.
    x,y=1.326,-4.276
    bend(g,'iron',[(x,y,-.423),(x,y,1.853),(x+.027,y,2.039),(x+.115,y,2.108),(x+.271,y,2.102),(x+.37,y,2.015),(x+.361,y,1.971)],.012,9)
    X=x+.359
    g.rod('steel',(X,y,1.995),(X,y,1.62),.005,6)
    g.lathe('red',X,y,[(1.553,.185),(1.586,.189),(1.704,.026)],8)
    g.lathe('crust',X,y,[(1.586,.192),(1.624,.189),(1.741,.039)],8)
    g.lathe('maple',X,y,[(1.297,.164),(1.332,.164),(1.343,.12)],8)
    for s in (-1,1):
        for t in (-1,1):
            g.rod('red',(X+s*.078,y+t*.078,1.33),(X+s*.078,y+t*.078,1.583),.011,6)
    # Grit and dry stems, almost covered where the snow builds up against the hedge.
    for i in range(145):
        x,y=rng.choice([(3.34,-5.24),(1.28,-4.39),(8.66,2.62),(-2.57,4.94),(7.515,6.329),(2.323,-2.277)])
        x+=rng.gauss(0,.324);y+=rng.gauss(0,.266)
        h=rng.uniform(-.183,.232);dx=rng.uniform(-.236,.083)
        g.rod('hem',(x,y,-.327),(x+dx,y+.075,h),.0033,4,.001)
        if i%3==0:g.rod('crust',(x+dx,y+.075,h),(x+dx-.024,y+.08,h+.035),.008,4,.004)
    g.finish()
def street():
    g=Batch('st_outside_road')
    def slab(m,x,y,z,X,Y,Z):
        nx,ny=5,28
        k=g.points([(x+i*(X-x)/nx,y+j*(Y-y)/ny,Z) for j in range(ny+1) for i in range(nx+1)])
        for j in range(ny):
            for i in range(nx):
                a=k+j*(nx+1)+i;f=[a,a+1,a+nx+2,a+nx+1]
                g.face(f,m,[(g.verts[s][0]-9.28,g.verts[s][1]+1.68) for s in f])
        # The snow covers both kerbs. The underside and all edges stay buried.
    slab('slush',9.237,-13.92,-.914,15.,22.6,-.342)
    slab('crust',14.95,-13.92,-.82,19.32,22.6,-.257)
    cap(g,15.129,-13.92,-.261,36.52,.92,.21,pi/2,68)
    g.box('basement',-.61,2.009,-.775,.001,3.107,-.677)
    g.box('crust',-.596,2.023,-.68,0,3.097,-.655)
    for y in (2.036,3.082):g.box('concrete',-.606,y-.02,-.713,.001,y+.02,-.236)
    g.box('concrete',-.636,2.009,-.741,-.588,3.106,-.22)
    # Fall away beyond the crest to the field of snow behind it.
    for x,y,w,a in [(-11.16,-12.12,20.41,0),(-11.15,-12.43,34.93,pi/2),(-11.16,22.14,20.48,0)]:
        cap(g,x,y,-.355,w,1.61,.491,a,int(w*1.58))
    # The rise at either end of the icy street falls behind windrows left
    # by a plough. Bend the height across the lanes and leave snow at each
    # shoulder, so it never meets the panorama in a straight horizontal cut.
    state=rng.getstate()
    rng.seed(6627)
    for y0,side in ((-13.92,-1.),(22.6,1.)):
        for x0,x1,m,Z in [(8.30,9.237,'crust',-.294),(9.237,15.,'slush',-.342),(15.,18.92,'crust',-.263)]:
            I=13 if m=='slush' else 6
            J=7
            for j in range(J+1):
                t=j/J
                row=[]
                for i in range(I+1):
                    x=x0+(x1-x0)*i/I
                    horizon=sqrt(24.87**2-(x-5.4)**2)-abs(y0-6.)
                    d=min(horizon,4.2+.76*sin(.94*x+side)+.24*sin(3.14*x)+.22*sin(7.*x))*t
                    z=Z+min(.36,.17*d)*t*t+.038*t*sin(4.51*x+.69*d)+.025*t*cos(3.07*x)
                    if m=='slush':z-=.075*t
                    row.append((x,y0+side*d,z))
                k=g.points(row)
                if j:
                    for i in range(I):
                        n=k+i
                        q=[n-I-1,n-I,n+1,n]
                        if side<0:q.reverse()
                        g.face(q,m,[(g.verts[s][0]-9.28,g.verts[s][1]+1.68) for s in q],True)
    # Sparse, snow-plastered briars along the kerb in front of the houses.
    # At the stair window the dark stems interrupt the far edge of the verge.
    for i in range(37):
        y=-13.9+.964*i
        x=18.653+.22*sin(2.19*y)
        cap(g,x,y,-.304,1.27,.98,.243+.065*sin(4.27*y),pi/2,5)
        if -.2<y<2.2 or 3.79<y<6.21 or rng.random()<.46:continue
        for j in range(6):
            a=Vector((x-.27+rng.uniform(-.32,.18),y+rng.uniform(.0,.95),-.287))
            d=Vector((rng.uniform(-.29,.24),rng.uniform(-.33,.33),rng.uniform(.33,.88)))
            p=a+.61*d
            g.rod('maple',a,p,.012,4,.008)
            for l in (-1,1):
                q=a+d+Vector((rng.uniform(-.096,.076),l*rng.uniform(.06,.21),rng.uniform(-.197,.048)))
                g.rod('maple',p,q,.0076,4,.002)
    rng.setstate(state)
    g.finish()

def wagon():
    """Low square eighties station wagon left in the drive under a night's fall."""
    g=Batch('st_outside_station_wagon')
    with g.at(frame((-5.433,1.26,-.369),1.612)):
        # Rings in the YZ plane. Point order viewed from the grille at +X.
        def skin(m,sections,shift=0):
            path=[]
            for x,w,z,h in sections:
                pts=[(-w*.91,z),(w*.91,z),(w,z+.083),(w,h-.107),(.945*w,h-.036),(.761*w,h-.013),(.024*w,h),(-.784*w,h-.018),(-.948*w,h-.042),(-w,h-.09),(-w,z+.092)]
                n=len(pts)
                k=g.points([(x,y,Z) for y,Z in pts]);path.append(k)
                if len(path)==1:g.face(list(range(k,k+n))[::-1],m);continue
                for j in range(n):
                    a=k+j;b=k+(j+1)%n
                    g.face([a-n,b-n,b,a],m,[(X+shift,Y+.4*Z) for X,Y,Z in (g.verts[idx] for idx in (a-n,b-n,b,a))],True)
            g.face(list(range(k,k+n)),m)
        skin('green',[(-2.562,.811,.285,.865),(-2.461,.915,.234,.942),(-1.72,.921,.225,.963),(.933,.908,.234,.922),(2.24,.871,.294,.813),(2.369,.786,.375,.744)])
        skin('black',[(-2.469,.827,.79,1.12),(-2.26,.803,.794,1.33),(-1.557,.813,.80,1.386),(.523,.798,.791,1.352),(1.392,.817,.784,1.064)])
        # Deep overhanging layer. Windshield drifts slope into the bonnet.
        skin('crust',[(-2.578,.86,.925,1.231),(-2.43,.86,1.076,1.41),(-2.28,.891,1.174,1.482),(-1.863,.907,1.23,1.571),(-1.176,.876,1.268,1.591),(-.762,.872,1.25,1.564),(-.21,.879,1.269,1.588),(.462,.859,1.22,1.564),(.668,.883,1.185,1.52),(1.284,.886,.837,1.156),(1.625,.91,.785,1.121),(2.211,.874,.763,1.035),(2.37,.821,.729,.975),(2.416,.774,.716,.891)])
        for side in (-1,1):
            for a,b in ((-2.364,-2.244),(-1.172,-1.149),(-.41,-.452),(.63,1.22)):
                g.rod('green',(a,.82*side,1.341),(b,.858*side,.921),.046,8)
            g.box('steel',-2.431,side*.922-.01,.874,2.24,side*.922+.01,.902)
            for x in (-1.517,1.513):
                with g.at(frame((x,side*.831,.31),-side*pi/2,'X')):
                    g.lathe('black',0,0,[(-.129,.246),(-.081,.31),(.102,.313),(.139,.266)],24)
                    g.lathe('steel',0,0,[(.114,.15),(.145,.184),(.167,.118),(.176,.061)],20)
                    for j in range(5):g.rod('iron',(.12*sin(j*1.257),.12*cos(j*1.257),.16),(.12*sin(j*1.257),.12*cos(j*1.257),.174),.029,6)
            g.rod('steel',(.905,.822*side,1.013),(.942,1.015*side,1.034),.027,8)
            g.box('green',.893,side*1.036-.083,.98,.98,side*1.036+.083,1.095)
            cap(g,.881,side*1.036,1.085,.112,.198,.056,N=3)
            g.box('red',-2.584,.666*side-.133,.486,-2.558,.666*side+.133,.781)
            g.box('obscure',2.341,.56*side-.153,.554,2.383,.56*side+.153,.683)
        g.box('steel',2.312,-.829,.344,2.437,.829,.476)
        g.box('black',2.346,-.387,.484,2.39,.387,.724)
        for i in range(17):g.box('iron',2.381,-.384+.046*i,.483,2.395,-.374+.046*i,.705)
        g.box('steel',-2.629,-.875,.301,-2.516,.875,.423)
        g.box('cream',-2.578,-.146,.515,-2.563,.146,.647)
        cap(g,-2.613,.0,.421,.041,.93,.082,N=3)
    g.finish()

def stormlitter():
    """A small handful of last autumn's leaves curled against the posts, and grit."""
    from mathutils.bvhtree import BVHTree
    data=np.load(HERE/'blow.npz')
    snow=BVHTree.FromPolygons(data['p'].tolist(),data['f'].tolist(),all_triangles=True)
    def support(x,y):
        p,*_=snow.ray_cast(Vector((x,y,.325)),Vector((0,0,-1)))
        z=-.034 if abs(x-5.42)<.451 and abs(y+.404)<.286 else -.049
        return max(z,p.z if p else z)
    g=Batch('st_outside_leaf_litter')
    local=random.Random(34492)
    for X,Y,sz in [(4.949,-.909,.044),(4.884,-1.429,.04),(4.78,-1.57,.053),(4.72,-1.513,.031),(4.82,-1.52,.044),
                    (5.993,-.822,.034),(6.028,-.952,.043),(6.041,-.887,.028),(6.111,-1.636,.052),
                    (5.82,-1.039,.035),(5.678,-.607,.023),(4.714,-.634,.041),(4.17,-1.34,.036),
                    (4.248,-.502,.046),(2.41,-1.121,.026),(3.935,-.964,.032),(4.698,-1.327,.036)]:
        phase=local.random()*pi*2
        x0=local.uniform(.56,.923)
        roll=local.uniform(.53,1.29)
        curl=local.uniform(.16,.83)
        m='autumn'
        contour=[(0,-.64),(-.28,-.76),(-.44,-.65),(-.785,-.78),(-.65,-.51),(-.93,-.31),(-.486,-.254),
            (-1.069,.352),(-.714,.327),(-.62,.648),(-.287,.382),(-.252,.798),(-.115,.71),(0,1.178)]
        contour+=[(-x,y) for x,y in contour[-2:0:-1]]
        Z=support(X,Y)+.00145
        def warp(q):
            x,y=q
            a=sz*x0*sin(roll*x)/roll;b=sz*(y+.141*x+.084*x*x)
            rise=.71*(1.-cos(roll*x))/roll+curl*max(0,y)**2*.48+.081*x+.048*y
            return (X+a*cos(phase)-b*sin(phase),Y+a*sin(phase)+b*cos(phase),
                Z+sz*(rise+.047*sin(5*y+4*x)+.051*cos(5*x)+local.uniform(-.026,.027)))
        edge=[warp(p) for p in contour]
        k=g.points([(X,Y,Z)]+edge)
        n=len(edge)
        t=g.points([(a,b,c-.00052) for a,b,c in [(X,Y,Z)]+edge])
        for i in range(n):
            a=k+i+1;b=k+(i+1)%n+1
            g.face([k,b,a],m);g.face([t,a+n+1,b+n+1],m)
            g.face([a,b,b+n+1,a+n+1],m)
        g.rod('hem',warp((.05,-1.17)),(X,Y,Z+.0008),sz*.027,4,sz*.01)
        for ix in (5,8,13,18,21):
            g.rod('hem',(X,Y,Z+.0007),edge[ix],.00051,3,.00013)
    for i in range(372):
        x,y=local.choice([(4.868,-1.492),(5.087,-.686),(5.901,-1.073),(5.898,-.586),(5.015,-1.659),(5.812,-1.66),(5.781,-1.257)])
        x+=local.gauss(0,.093);y+=local.gauss(0,.102)
        if y<-1.895 or abs(x-5.417)<.225:continue
        z=support(x,y)
        r=.00098+local.random()**2.92*.0044
        k=g.points([(x-r,y,z-.0006),(x+r*.87,y-r*.47,z-.0007),(x+r*.67,y+r,z-.001),(x,y,z+1.09*r)])
        m=local.choice(['maple','hem','iron','concrete'])
        for f in ((0,2,1),(0,1,3),(1,2,3),(2,0,3)):g.face([k+s for s in f],m)
    g.finish()
