"""Soft furnishings and the things left within reach of the recliner."""
def vinyl(p,size,seed,tilt=0,dip=0,wrinkle=0):
    with at(p,(tilt,0,0)):
        rx,ry,rz=[x*.5 for x in size]
        elbow=rx<.15 and rz<.10
        outer=-1 if seed==2 else 1
        def skin(u,v):
            a=u*tau;phi=(v-.5)*(pi-.00000002)
            c=spower(cos(a),.48);s=spower(sin(a),.48)
            # Stretched vinyl reflects along ridges radiating from the corners.
            corner=abs(sin(2*a))**4
            pull=abs(sin(10*a+sin(phi*3)+seed))**12
            ridge=abs(sin(28*a+phi*6+sin(3*a)*2))**10
            rr=.009+(corner*(.005*pull+.003*ridge)+.0023*sin(14*a+seed+phi*5))*min(1.,abs(cos(phi))*4)
            if dip or wrinkle:
                xx=c*spower(cos(phi),.45)
                yy=s*spower(cos(phi),.46) if dip else spower(sin(phi),.47)
                # Under a heavy visitor the middle of the seat stuck to the cloth.
                contact=exp(-((xx-.161*sin(4*yy+seed))/.54)**2-((yy+.181*cos(seed))/.61)**2)
                fold1=(xx*.91+yy*(.381+.16*sin(seed))+.46-.084*sin(5*yy-seed))/.055
                fold2=(xx-.273*sin(yy*1.88+.69)+.47*yy-.62)/.063
                rr=rr*(1-.867*contact)+.013*exp(-fold1**2)+.017*exp(-fold2**2)
            x=(rx+rr)*c*spower(cos(phi),.45);y=(ry+rr)*s*spower(cos(phi),.46)
            z=(rz+rr)*spower(sin(phi),.47)
            z+=.004*sin(16*x+seed+2*y)*cos(9*y+seed)
            if elbow:
                # Excess plastic stands off the front elbow, pinched back at
                # the heat-sealed bead. Ridges run diagonally into that fold.
                free=max(0,sin(phi))**.75
                bubble=exp(-((x*outer-.052)/.063)**2-((y+.197+.011*seed)/.125)**2)
                z+=free*bubble*(.018+.004*cos(47*y+16*x))
                for i in (-1,0,1):
                    fold=(y+.249+.051*i)+x*outer*(.4+.25*i)
                    z+=free*(.006+.003*cos(seed+i))*exp(-(fold/.018)**2)
                y-=max(0,-s)**9*(.017*max(0,1-abs(19*x-.6*seed+2*phi))+.008*corner)
            if dip:z-=dip*max(0,sin(phi))**.4*exp(-((x/rx)**2*2.4+(y/ry)**2*1.42))
            if wrinkle:y+=wrinkle*max(0,-s)**.4*(.009*cos(x*65+z*18)*exp(-((z/rz+.61)*4)**2)+.016*exp(-((z/rz+.53)*14)**2)+.013*exp(-((x/rx)**2*2+(.33+z/rz)**2*3)))
            return x,y,z
        fabric(72 if elbow else 44,22 if elbow else 16,skin,'plastic',seed)
        # Clear film contributes only specular in the game. Provide a sparse,
        # separate deposit inside the weld where dust sticks to the PVC.
        if dip or elbow or wrinkle:
            def trapped(u,v):
                if wrinkle:
                    a=.614+u*.267; t=.266+v*.453
                    return Vector(skin(a,t))+Vector((0,.0011,0))
                a=.503+u*.494; t=.624+v*.354
                return Vector(skin(a,t))+Vector((0,0,-.0011))
            grid(27,8,trapped,'cling_decal',uvfn=lambda u,v:((1-u) if seed%2 else u,v))
        if dip:
            # Two loose air pockets in front of each cushion converge at a
            # narrow pleat. Continuous film bends over the seam at the edge.
            for i in (-1,1):
                def crease(u,v):
                    a=.75+i*(.181-.038*v+.01*cos(seed+3*v))+(u-.5)*(.021+.012*v)
                    t=.41+(.49+.033*cos(seed))*v
                    fold=exp(-((u-.5)/.16)**2)*sin(v*pi)**.53
                    pos=Vector(skin(a,t))
                    return pos+Vector((i*.009,-.015*(1-v),.012*v))*(.09+fold)
                grid(5,11,crease,'plastic')
                tube([crease(.49,j/12) for j in range(13)],.0013,'plastic',3)
        if wrinkle:
            # Fan-shaped creases where the top two corners drag against
            # the back. Follow the stretched film down to the pressure patch.
            for j in [-1,1]:
                for q in [0,1]:
                    def fan(u,v):
                        z=.815-(.266+.116*q+.027*sin(seed+j))*v
                        t=j*(.80-(.615-.338*q)*v+.054*sin(6*v+.41*seed))
                        t+=(u-.5)*(.094+.167*v)
                        a=.75+asin(spower(t,1/.48))/tau
                        rise=(.011+.003*q)*sin(v*pi)**.61*exp(-((u-.5)/.177)**2)
                        return Vector(skin(a,z))+Vector((0,-.0014-rise,.0027*(1-v)))
                    grid(6,13,fan,'plastic',rev=True)
                    tube([fan(.5,j/13) for j in range(14)],.00102,'plastic',3)
        if elbow:
            # Folded flange, raised seam and a sun-yellowed end by the lamp.
            def seal(u,v):
                # The weld resists kinks where the film buckles. Densify the
                # flattest part of the superellipse at each of the four axes.
                u-=.967*sin(4*tau*u)/(4*tau)
                x,y,z=skin(u,.668+.063*v)
                return Vector((x+(.003+.007*v)*cos(u*tau),y+(.003+.007*v)*sin(u*tau),z+.002*sin(v*pi)))
            def lip(u,v):
                # Periodic cubic B-spline. All three beads follow this flange.
                t=116*u;i=floor(t);f=t-i
                w=((1-f)**3,4-6*f*f+3*f**3,1+3*f+3*f*f-3*f**3,f**3)
                return sum((seal((i-1+j)/116,v)*w[j] for j in range(4)),Vector((0,0,0)))/6
            grid(160,3,lip,'plastic',True,uvfn=lambda u,v:(u*3.6,v*.055))
            tube([lip(i/160,.89) for i in range(161)],.0028,'plastic',7)
            tube([lip(i/160,.77) for i in range(161)],.00182,'yellow' if seed==2 else 'bone',6)
            tube([lip(i/160,.095) for i in range(161)],.0012,'cream',5)
            for j in (5,7):
                def pleat(t):
                    u=j/8+.031*sin(t*pi)*outer
                    x,y,z=skin(u,.32+.353*t)
                    return x+cos(tau*u)*.004,y+sin(tau*u)*.006,z
                tube([pleat(i/21) for i in range(22)],.0023,'plastic',6)
                tube([pleat(i/21) for i in range(22)],.0013,'cream',5)
            if seed==2:
                grid(22,8,lambda u,v:Vector(lip(.55+.37*u,v))+Vector((-.0007,-.001,.0009)),'scuff_decal')
        for v in [.22,.78]:
            count=112 if elbow and v>.5 else 48
            tube([skin(i/count,v) for i in range(count+1)],.0037,'plastic',6)
            if v>.5 and (elbow or dip):tube([skin(i/count,v-.016) for i in range(count+1)],.0011,'cream',3)
        if elbow or dip:
            for i in [5,7]:tube([skin(i/8,j/16) for j in range(4,14)],.002,'plastic',4)
def newspaper():
    with at((-.32,-.018,0),.125):
        # Three leaves curled around the fold. No rectangular core.
        def page(u,v,layer):
            x=(u-.5)*.344+.00088*layer
            y=(v-.5)*.226+.0016*layer
            z=.0007+.00067*layer+.0031*abs(sin(4*u+.7))*cos(3*v)**2+.0017*exp(-(x/.013)**2)
            return x,y,z+.008*u**14*(1-v)**12
        for i in range(3):
            if i==2:grid(26,13,lambda u,v:page(u,v,i),'labels',uvfn=lambda u,v:((260+760*u)/1024,(3+505*v)/1024))
            else:grid(23,9,lambda u,v:page(u,v,i),'paper')
        tube([page(0,j/16,1) for j in range(17)],.0011,'paper',5)
        with at((.012,-.052,.008),-.262):
            rod((-.076,0,0),(.063,0,0),.0078,'yellow',6)
            rod((.063,0,0),(.073,0,0),.008,'chrome',10)
            rod((.073,0,0),(.078,0,0),.008,'red',9)
            tube([(-.076,0,0),(-.088,0,0)],[.0039,.00076],'honey',7)
            rod((-.088,0,0),(-.091,0,0),.0015,'ink',6)
    with at((.425,.029,.054),-.284):reading_glasses()
def wrap_mint():
    def shell(u,v):
        a=tau*u
        r=.0175-.0067*abs(2*v-1)**4+.0014*cos(a*8+v*12)+.001*sin(a*4-v*4)
        return .033*(v-.5),r*cos(a),r*.645*sin(a)
    grid(12,4,shell,'cellophane_plastic',True)
    tube([shell(.357,j/8) for j in range(9)],.00062,'cellophane_plastic',4)
def wrapper_empty():
    with at((.178,-.149,.002),.463):
        grid(18,9,lambda u,v:((u-.5)*.074,(v-.5)*(.049-.019*sin(u*pi*2)**4),.0022+.0018*cos(u*31+v*6)+.002*sin(8*v+4*u)+.007*(1-u)**8),'cellophane_plastic')
        for j in [0,1]:tube([((j-.5)*.074,(v/12-.5)*.049,.005+.002*cos(v*3)) for v in range(13)],.00065,'cellophane_plastic',4)
    with at((.127,-.17,.009),.51):
        for j in range(2):
            ball((.024*j,0,.002*j),(.029,.028,.017),'amber',n=14)
def keepsakes():
    with group('st_little_things'):
        with at((2.603,4.813,.564),-.18):
            # Folded church bulletins.
            for j in range(3):
                with at((.015+.004*j,0,.001+j*.002),.05*j):
                    box((0,0,0),(.141,.224,.0018),'paper',.0007)
                    if j==2:slip((0,0,.0011),.137,.217,(982,1383,2044,2046),(-pi/2,0,pi))
            # A little brass handbell.
            with at((.025,-.033,.006)):
                lathe((0,0,0),[(.003,.043),(.006,.044),(.012,.038),(.037,.027),(.048,.024),(.054,.019),(.056,.009)],'gold',36)
                hoop((0,0,.008),.043,.0019,'bronze',n=34)
                turning(0,0,.055,.14,'ebony',.013)
                ball((0,0,.141),(.024,.024,.02),'gold',n=12)
        with at((4.028,.934,.585),-.204):
            box((0,0,.014),(.139,.083,.028),'bronze',.011)
            box((0,0,.029),(.14,.086,.009),'red',.004)
            slip((0,0,.0337),.127,.059,(4,1648,970,2036),(-pi/2,0,pi))
        # Tissue box where she could reach it, with one crumpled sheet pulled up.
        with at((1.939,4.709,1.051),-.159):
            box((0,0,.056),(.199,.122,.112),'rose',.004)
            ball((0,0,.111),(.132,.048,.007),'shadow',n=18)
            for i in range(2):
                grid(15,14,lambda u,v:(.109*(u-.5)*(1+.63*v)+.015*v*sin(i*3+v*4),.012*sin(22*u+v*6)+.032*v*v*(2*i-1),.112+.093*v+.014*sin(14*u+v*2)*v),'paper',rev=i==1)
        with at((1.717,4.781,1.052),.09):
            # Snowman with a crooked felt hat, packed away at New Year.
            for z,r in [(.04,.089),(.098,.071),(.144,.056)]:ball((0,0,z),(r,r,r),'bone')
            drum((0,0,.162),.044,.006,'ink',n=22)
            drum((0,0,.18),.026,.036,'ink',n=18)
            hoop((0,0,.112),.031,.008,'red',n=24)
            for x in [-.01,.01]:ball((x,-.024,.15),(.006,.005,.006),'iron',n=8)
            tube([(0,-.024,.141),(.003,-.049,.138)],[.006,.0004],'amber',7)
        # Two porcelain figures next to the clock.
        for j in range(2):
            with at((.746,3.43+.102*j,1.251),pi/2-.24*j):
                h=.098+.031*j
                lathe((0,0,0),[(0,.036),(.01,.036),(h*.76,.016),(h,.012)],'bone',24,flute=.07)
                ball((0,0,h+.014),(.043,.042,.039),'bone',n=12)
                hoop((0,0,h+.043),.024,.0023,'gold',n=18)
                for s in [-1,1]:
                    for t in range(4):
                        angle=s*(.694+.218*t)
                        ball((s*(.024+.002*t),.013+.002*t,h+.014-.0086*t),(.015,.009,.068-.007*t),'bone',(0,angle,0),n=9)
                    ball((s*.015,.003,h-.007),(.008,.01,.031),'bone',(0,-s*.93,0),n=8)
        with at((3.673,1.274,.585),.194):
            # Canvas blood pressure cuff and the squeeze bulb left by the nurse.
            box((0,0,.021),(.155,.103,.042),'navy',.018,q=4)
            box((.023,0,.042),(.064,.104,.01),'ink',.004)
            drum((-.029,0,.052),.032,.021,'chrome',n=24)
            drum((-.029,0,.064),.026,.002,'bone',n=24)
            for i in range(18):
                a=i*tau/18
                rod((-.029+.02*cos(a),.02*sin(a),.065),(-.029+.024*cos(a),.024*sin(a),.065),.001,'ink',5)
            rod((-.029,0,.066),(-.045,.011,.066),.0018,'red',6)
            tube(bez([(.063,-.04,.019),(.129,-.128,.028),(-.131,-.181,.035),(-.053,-.123,.016)]),.004,'iron')
            ball((-.046,-.098,.017),(.035,.065,.034),'iron',n=12)
    with group('st_workbasket',(3.062,4.023,.001),-.32):
        lathe((0,0,0),[(0,.12),(.012,.126),(.179,.16),(.19,.159),(.189,.149),(.02,.114)],'honey',38,scale=(1,.78))
        for j in range(13):
            r=.126+.0028*j
            tube([(r*cos(tau*i/34),.78*r*sin(tau*i/34),.013+j*.014+.002*cos(i*pi)) for i in range(35)],.0051,'honey',4)
        tube([(.155*cos(pi*j/28),0,.18+.146*sin(pi*j/28)) for j in range(29)],.009,'walnut',7)
        for j,(x,y) in enumerate([(-.082,.018),(.026,.043),(.072,-.056),(-.05,-.058)]):
            k=['knit','cranberry','lace','coat'][j]; z=.167+.026*sin(j)
            with at((x,y,z),(1.031+.04*j,.387,.837*j)):
                def roll(u,v):
                    a=tau*u;b=pi*(v-.5)*.99997
                    rr=.0512+.0009*sin(18*a+sin(b*7))*cos(b)
                    return rr*cos(a)*cos(b),rr*sin(a)*cos(b),.053*sin(b)
                grid(20,12,roll,'yarn',True,uvfn=lambda u,v:((j%2+.012+.976*u)*.5,(j//2+.012+.976*v)*.5))
                for i in range(4):hoop((0,0,.0032*i),.052,.00124,k,(.097*i,.215*j,.104*i),22)
        knitting()
        for x in [.009,.036]:
            rod((x,.061,.093),(x+.137,.109,.408),.006,'bronze',8)
            ball((x+.137,.109,.408),(.014,.014,.013),'bone',n=9)

def fabric(nx,ny,fn,k,seed):
    # Flat-cut panels for the top, front and sides. Wrap into the seam allowance.
    verts=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(nx)]
    faces=[];uv=[]
    # Measure the front panel along its curved surface, through the piping.
    arc=[0.]*len(verts)
    for side in (1,-1):
        for j in range(ny//2+side,ny+1 if side>0 else -1,side):
            for p in range(j*nx,(j+1)*nx):
                old=p-side*nx
                arc[p]=arc[old]+side*dist(verts[p],verts[old])
    for j in range(ny):
        for i in range(nx):
            a=j*nx+i;b=j*nx+(i+1)%nx
            face=(a,b,b+nx,a+nx)
            faces.append(face)
            v=(j+.5)/ny;u=(i+.5)/nx
            axes=(0,1) if v<.205 or v>.795 else ((1,2) if abs(cos(tau*u))>.707107 else (0,2))
            width=.781 if k=='rose' else .531 if k=='plastic' else .164
            uv.extend([(verts[p][axes[0]]/width+.089*seed,(arc[p] if axes[1]==2 else verts[p][1])/width+.152*seed) for p in face])
    emit(verts,faces,k,True,uv)
def bouquet():
    for j in range(13):
        a=2.4*j;r=.087*sqrt(j/13)
        droop=j in (9,11)
        x=.524+r*cos(a);y=-.281+r*sin(a)
        z=1.643-r*1.04+.046*sin(3.1*j)-.044*droop
        tube(bez([(.524,-.281,1.335),(.529,-.287,1.419),(x,y,z+(.059 if droop else -.057)),(x,y,z)],9),.0027,'leaves',5)
        with at((x,y,z),(.51*sin(a),1.96 if droop else -.61*cos(a),a)):
            for t in range(2):
                with at((0,0,-.054+.026*t),a+2.91*t):
                    grid(3,5,lambda u,v:(.061*v,(.002+.028*sin(pi*v))*(u-.5),.009*abs(u-.5)+.017*sin(pi*v)-.021*v),'leaves')
            k=['paper','bone','cream','red'][j%4]
            count=7+j%3
            for i in range(count):
                kappa=.18+.19*cos(i*3.8+j*.6)+(.89 if j in (1,3,8) else .0)
                with at(r=i*tau/count+.049*sin(i)):
                    with at(r=(0,-kappa,0)):
                        ball((.018,0,0),(.038+.005*sin(i+j),.019,.0068),k,(.22*cos(i),-.23,0),n=8)
            ball((0,0,.004),(.02,.019,.014),'sponge',n=9)
