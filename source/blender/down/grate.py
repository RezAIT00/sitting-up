"""The shallow coal fireplace. Finished dimensions, mirror plane and mantel top are unchanged."""
palette.update({'lime':('d7caad',.74),'fireclay':('674431',.79),'cinder':('483b31',.83),'embers':('675f56',.86)})
def chimney():
    # Plaster stops at the timber shelf. Preserve a few covered nail holes from the
    # first time the cross was hung, and a clean outline against the yellowed lime.
    saved=random.getstate()
    d=(1.377,.333,1.421)
    verts,faces,smooth=bevel(d,.009,2)
    uv=[(.5+verts[i][0]/d[0],.5+verts[i][2]/d[2]) for f in faces for i in f]
    emit([(x,y+.055,z+1.935) for x,y,z in verts],faces,'lime',smooth,uv)
    for side in (-1,1):
        box((side*.595,.036,.606),(.218,.334,1.212),'cream',.006)
    box((0,.036,.991),(.984,.334,.445),'cream',.006)
    # Three returns of the cornice at the ceiling.
    for z,w,d,h in [(2.527,1.403,.014,.019),(2.554,1.422,.026,.039),(2.59,1.447,.041,.046),(2.63,1.473,.051,.032)]:
        box((0,-.11-d/2,z),(w,d,h),'cream',.004)
        for side in (-1,1):
            box((side*(w/2-d*.5),.053,z),(d,.331,h),'cream',.003)
    # Small walnut wall cross, dull brass inlay and a dried palm folded behind it.
    with at((-.018,-.127,2.357),(0,.024,0)):
        box((0,0,0),(.036,.021,.242),'walnut',.006,q=3)
        box((0,0,.046),(.16,.019,.034),'walnut',.006,q=3)
        box((0,-.011,0),(.006,.002,.216),'bronze',.00072)
        box((0,-.011,.046),(.139,.002,.006),'bronze',.00072)
        ball((0,-.013,.046),(.019,.006,.019),'gold',n=12)
        hoop((0,.006,.125),.007,.0012,'bronze',(pi/2,0,0),12)
        rod((0,.017,.132),(0,.003,.132),.004,'iron',8)
        for j in range(3):
            def leaf(u,v):
                k=j-1
                return (-.023+(.088+k*.029)*v+.006*sin(pi*v)*(u-.5),
                    .013+.0014*cos(tau*v+j)+.002*sin(pi*u),
                    -.018+(.133-.022*k)*v-.028*v*v)
            grid(2,8,leaf,'honey',rev=True)
    # Do not move a later doily or paper by consuming its random stream.
    random.setstate(saved)
    for _ in range(6):random.random()
def firebox():
    saved=random.getstate()
    rng=random.Random(893)
    # A blackened backing with three returns. It gets darker towards the lintel.
    box((0,.184,.422),(.968,.054,.712),'shadow',.003)
    box((0,.067,.048),(.977,.244,.067),'cast',.005)
    box((0,-.003,.754),(.963,.344,.047),'shadow',.005)
    box((0,-.142,.764),(1.012,.061,.043),'iron',.003)
    box((0,-.165,.747),(.982,.021,.016),'bronze',.002)
    for s in (-1,1):
        box((s*.467,.017,.401),(.04,.316,.66),'shadow',.004)
        box((s*.475,-.148,.41),(.039,.065,.677),'iron',.005)
    def brick(lo,hi,row,face,depth):
        width=hi-lo-.005
        if width<.024:return
        verts,faces,smooth=bevel((width,.043,.079),.0038,1)
        seed=rng.randrange(1000)
        v=[];uv=[]
        for x,y,z in verts:
            x+=(lo+hi)*.5
            z+=.122+.0815*row
            d=.0016*sin(309*x+211*z+seed)+rng.uniform(-.0007,.0007)
            v.append((x,y+depth+d,z+.0011*sin(160*x+seed)))
        for f in faces:
            for i in f:
                x,y,z=v[i]
                uv.append((.49+x*.89+face*.11+(y-depth)*.42,.034+1.246*z))
        emit(v,faces,'fireclay',smooth,uv)
    for row in range(8):
        cuts=[-.45]+[(-.45+.111*(row%2)+j*.226) for j in range(5) if -.43<-.45+.111*(row%2)+j*.226<.43]+[.45]
        for l,r in zip(cuts,cuts[1:]):brick(l,r,row,0,.148+rng.uniform(-.002,.002))
        for side in (-1,1):
            with at((side*.441,-.01,0),-side*pi/2):
                m=(-1 if row%2 else 1)*.045
                for l,r in [(-.148,m),(m,.148)]:brick(l,r,row,side,0)
    # Andirons almost buried in ash. Hooked prongs give the grate a lip.
    for side in (-1,1):
        x=side*.289
        for y in (-.226,.022):box((x,y,.124),(.023,.024,.095),'iron',.003)
        box((x,-.093,.162),(.024,.326,.024),'iron',.003)
        ball((x,-.249,.271),(.037,.037,.037),'iron',n=10)
        rod((x,-.247,.152),(x,-.247,.268),.017,'iron')
    for x in [-.343,-.215,-.132,-.054,.036,.118,.205,.335]:
        tube([(x,.064,.182),(x,-.213,.17),(x,-.242,.183),(x,-.263,.231),(x,-.264,.233),(x,-.264,.234)], [.0074,.0074,.0074,.0074,.006,.0002],'iron',9)
    rod((-.366,-.264,.211),(.366,-.264,.211),.017,'iron',8)
    def wood(p,length,radius,turn,pitch,seed):
        with at(p,(0,pitch,turn)):
            def bark(a,b):
                t=tau*a
                r=radius*(1+.088*cos(3*t+seed)+.092*sin(7*t+seed+3*b)+.05*cos(5*t-b*6))
                return ((b-.5)*length+.007*sin(t*3+seed),r*cos(t)+.006*sin(pi*b),r*.9*sin(t)+.014*sin(pi*b+seed))
            # Use a different part and direction of the grain on each log. The map
            # covers the whole length without repeating across the visible surface.
            def uv(u,v):
                span=1.45*length
                ox=(.055 if seed!=7 else .524)
                return ox+span*(1-v if seed%2 else v),.012+((seed-1)%4)*.182+u*.417
            grid(16,9,bark,'cinder',True,False,uv)
            for j in (0,1):
                def end(a,b):
                    x,y,z=bark(a,j)
                    return x+.013*sin(4*a*tau)*b,y*(1-b*.999),z*(1-b*.999)
                grid(16,2,end,'cinder',True,j==0,lambda u,v:(.42+.12*(1-v)*cos(tau*u),.5+.16*(1-v)*sin(tau*u)))
    wood((-.019,-.017,.211),.62,.052,.073,.019,2)
    wood((.011,-.158,.214),.571,.053,-.093,.034,3)
    wood((-.038,-.079,.296),.557,.054,.168,-.016,1)
    wood((.201,-.124,.338),.245,.031,-.74,.455,7)
    def ashes(u,v):
        a=(u-.5)*.875;b=-.368+.491*v
        a+=.012*cos(34*v+10*u)
        b+=.022*cos(37*u+6*v)+.008*sin(106*u)
        return (a,b,.071+sin(pi*u)*sin(pi*v)*(.034+.007*sin(u*54+19*v)+.006*cos(v*43-7*u))+.004*sin(56*u-39*v))
    grid(42,21,ashes,'embers')
    for j in range(79):
        x,y,z=ashes(rng.uniform(.03,.96),rng.uniform(.031,.934))
        r=.004+.024*rng.random()**4
        z=max(z-.001,.078)
        ball((x,y,z),(r*1.56,.88*r,r*.71),'embers' if j%3 else 'cinder',rng.random()*pi,n=6)
    random.setstate(saved)
    for _ in range(66):random.random()

