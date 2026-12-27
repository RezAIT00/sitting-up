"""A half-empty overnight bag. Model dimensions are metres, long axis along Y."""
def overnight_bag():
    # Keep the random streams for the cane basket and the rest of the hall unchanged.
    rng=random.getstate()
    def sroot(t,n):return copysign(abs(t)**n,t)
    def panel(a,b):
        # The ends of the zip remain stiff. The empty right side caves in.
        t=tau*a
        y=2*b-1
        x=sroot(sin(t),.71);z=sroot(cos(t),.62)
        f=min(1,max(0,(1+z)*.5))
        h=.249+.012*y+.029*y*y-.028*exp(-((y-.37)/.47)**2)
        yp=.181*y*(1-.049*f+.015*sin(t*3+y*3))+.007*f*x
        scallop=.0032*sin(4*t+3*y)+.004*sin(7*y+.5*t)+.0032*cos(17*y+t*6)
        def ridge(p,w=.092):return exp(-((z-p)/w)**2)
        fold=(-.021*ridge(-.61+.29*(1-abs(y+.35))+.05*sin(7*y),.11)
              +.011*ridge(-.46+.31*(1-abs(y+.35)),.14)
              -.019*ridge(.32-.74*abs(y+.18),.14)
              -.019*ridge(.72-3.4*(.75-abs(y)),.19)
              +.009*ridge(.91-3.4*(.75-abs(y)),.16))
        w=.108+.016*(1-f)-.039*f**5+scallop+fold*(1-abs(z)**4)
        xp=x*w+.016*f*sin(2.9*y+.15)+.005*f*cos(8*y)
        zp=.003+f*h+(sin(t)**2)*(.008*sin(y*6+t*3)+scallop)
        return Vector((xp,yp,max(.002,zp)))
    grid(44,24,panel,'leather',True,False,lambda a,b:(1.59*a,.83*b))
    # The base board keeps a clean line even with the bag partly collapsed.
    box((0,-.002,.010),(.156,.31,.020),'leather',.008)
    def outside(a,b,d):
        p=panel(a,b)
        return p+Vector((d*sin(tau*a),0,d*cos(tau*a)))
    for i in (0,1):
        sign=i*2-1
        def end(a,b):
            p=panel(a,i);x,y,z=p
            m=1-b
            return Vector((x*m,y*m+sign*.182*b+sign*(.009+.008*sin(5*tau*a)-.011*cos(2*tau*a))*sin(b*pi),z*m+.123*b))
        grid(44,4,lambda a,b:end(a,b*.8),'leather',True,i==0,lambda a,b:(.48+end(a,b*.8).x*2.7,.15+end(a,b*.8).z*2.7))
        cap=[end(j/44,.8) for j in range(44)]+[end(0,1)]
        faces=[(j,(j+1)%44,44)[::sign] for j in range(44)]
        emit(cap,faces,'leather',True,[(.48+cap[q].x*2.7,.15+cap[q].z*2.7) for f in faces for q in f])
        def rim(a,d):return outside(a,i,d)+Vector((0,sign*.0009,0))
        tube([rim(j/44,.001) for j in range(45)],.00265,'leather',5)
        # The end pull has rubbed through to bright brass on the front.
        a=panel(0,i)+Vector((0,sign*.005,0))
        hoop(a-Vector((0,0,.014)),.012,.0022,'bronze',(pi/2,0,.04),12)
        box(a-Vector((0,sign*.001,.033)),(.023,.009,.037),'leather',.004)
        ball(a-Vector((0,-sign*.004,.042)),(.008,.004,.008),'gold',n=8)
    def track(b,w=0,r=0):return panel(0,b)+Vector((w,0,r))
    grid(4,26,lambda a,b: track(b,(a-.5)*.027,.003-.0015*abs(a-.5)),'shadow')
    for s in (-1,1):
        tube([track(j/25,s*.013,.003) for j in range(26)],.0023,'leather')
        tube([track(j/25,s*.002,.004) for j in range(26)],.0013,'bronze')
    # One interlocked tooth profile. Shadows appear between the teeth.
    for j in range(72):
        b=(j+.5)/72
        p=track(b,0,.005)
        d=(track(b+.004)-track(b-.004)).normalized()
        quad([p+Vector((x,0,0))+d*y for x,y in [(-.003,-.0013),(.003,-.0013),(.003,.0008),(-.003,.0015)]],'gold')
    for b,s in ((.737,-1),(.774,1)):
        p=track(b,0,.007)
        box(p,(.009,.012,.005),'bronze',.001)
        hoop(p+Vector((0,.002,.004)),.0036,.0011,'gold',(0,pi/2,0),10)
        box(p+Vector((.004,s*.014,.006)),(.009,.025,.0028),'gold',.001,(.22,.08,-s*.31))
        box(p+Vector((.006,s*.021,.0075)),(.004,.006,.001),'cast',0,(.22,.08,-s*.31))
    # Rolled handles collapse in opposite directions. Roots and rivets are attached
    # to the same skin as the piping so the support points follow the folds.
    for s in (-1,1):
        roots=[]
        for j,b in enumerate((.231,.761)):
            def band(u,v,off=0):return outside(s*(.132+.278*(1-v)),b+(u-.5)*.082,.0029+off)
            grid(3,13,band,'leather',False,s<0)
            for u in (.057,.943):
                tube([band(u,j/13,.00045) for j in range(14)],.00052,'honey',3)
            for v in (.846,.94):
                a=band(.5,v,.001)
                ball(a,(.007,.008,.007),'bronze' if v<.89 else 'gold',n=8)
            a=band(.5,.983,.005)
            centre=a+Vector((s*.004,0,.006))
            hoop(centre,.011,.0023,'gold',(0,1.09*s,0),14)
            # The ring is held to the bag by a return of leather, unpolished underneath.
            v=Vector((s*.005,0,-.009))
            edge=centre-v
            anchor=band(.5,.885,.001)
            tube([anchor,centre+v+Vector((s*.002,0,.004)),centre+v,anchor-Vector((s*.005,0,.002))],.006,'leather',6)
            roots.append(edge)
            for u in (.14,.86):
                for i in range(10):
                    v=.52+.044*i
                    da=band(u,v,.001)
                    db=band(u,v+.022,.001)
                    w=Vector((0,.00063,0))
                    quad([da-w,da+w,db+w,db-w][::s],'cream')
        def handle(u):
            a=roots[0].lerp(roots[1],u)
            # About 90 mm of material drops over the side, above an old gusset pocket.
            bulge=sin(pi*u)**.69
            x=s*(.002+((.147 if s>0 else .138)-abs(a.x))*bulge)
            dz=.002-(.109 if s>0 else .092)*sin(pi*u)**1.36+.006*sin(3*pi*u)
            return a+Vector((x,-.017*sin(pi*u*2),dz))
        line=[handle(i/22) for i in range(23)]
        tube(line,[.006+.003*sin(pi*i/22)**.45 for i in range(23)],'leather',8)
        for e in (0,-1):
            ball(line[e],(.012,.012,.012),'leather',n=8)
        tube([p+Vector((s*.0062,0,.0052)) for p in line[2:-2]],.00066,'honey',4)
    # Zip pocket on the right-hand panel, with a small leather tag on a ring.
    def pocket(u,v,d=0):
        a=.356-.135*v
        p=panel(a,.29+.414*u)
        p.x=max(p.x+.002,.118+.014*sin(pi*u)**.4*sin(pi*v)**.45)+d
        return p
    grid(9,8,pocket,'leather')
    def seam(u,v):
        p=pocket(u,v)
        q=panel(.356-.135*v,.29+.414*u)
        return p,q-Vector((.003,0,0))
    for u in (0,1):
        grid(1,8,lambda t,v:seam(u,v)[round(t)],'leather',False,u==0)
    for v in (0,1):
        grid(9,1,lambda u,t:seam(u,v)[round(t)],'leather',False,v==1)
    tube([pocket(i/9,.918,.001) for i in range(10)],.003,'cast')
    tube([pocket(i/9,.92,.002) for i in range(10)],.0016,'bronze')
    p=pocket(.18,.92,.005)
    box(p,(.005,.012,.008),'gold',.002)
    box(p+Vector((.005,.004,-.017)),(.008,.011,.033),'leather',.003,(.21,-.23,0))
    ball(p+Vector((.006,.001,-.004)),(.005,.006,.005),'gold',n=8)
    random.setstate(rng)
    for _ in range(20):random.random()

