"""Clear wrappings, the kitchen window wall, Nana's own things."""
palette.update({'bag_plastic':('edeede',.272,0,.245),'film_plastic':('edece2',.185,0,.162),
    'notes_thin':('dbcfa7',.74),'splash_decal':('743d21',.48,0,.47),
    'petals_thin':('f7ecdb',.61),'elbow':('819277',.78)})
def cut(rect):
    l,t,r,b=rect
    return lambda u,v:((l+(r-l)*u)/1024,1-(b+(t-b)*v)/1024)
def pin(w,h,rect,curl=.003):
    def layer(u,v):
        a=(1-v)**3
        return (u-.5)*w,-.0011-curl*(a*(.3+u**3)+.14*sin(7*u)*sin(4*v)),(v-.5)*h+.001*a*u**6
    grid(6,6,layer,'notes_thin',uvfn=cut(rect))
old_door=fridge_door
def fridge_door():
    old_door()
    for j,(x,z,a,w,h,rect,col) in enumerate([
        (-.125,.854,-.106,.211,.204,(3,2,386,376),'amber'),
        (.206,.872,.062,.204,.255,(399,2,765,481),'yellow'),
        (.005,1.464,.072,.146,.074,(3,385,384,575),'red'),
        (.138,1.088,.039,.202,.11,(3,590,490,872),'teal'),
        (-.041,.664,.105,.151,.059,(508,496,1021,686),'bone')]):
        with at((x,-.3763,z),(0,a,0)):
            pin(w,h,rect,.0057+.0014*j)
            with at(((-.427 if j%2 else .336)*w,-.007,h*(.486 if j else .427)),(pi/2,0,0)):
                if j==0:
                    # Small souvenir apple with a brass stem
                    ball((0,0,.006),(.041,.043,.025),'red',n=12)
                    rod((0,.012,.007),(.005,.027,.009),.004,'bronze')
                    ball((.01,.021,.007),(.018,.01,.006),'sage',(0,0,.39),8)
                elif j%2:drum((0,0,0),.0105,.014,col,n=16,b=.003)
                else:box((0,0,0),(.036,.018,.014),col,.004,(0,0,.16-j*.082))
def keepsakes_kitchen():
    with group('st_hearth',(.252,8.091,1.408),pi/2):
        printface((.686,-.002,-.079),.908,.706,'splash_decal')
        # A small pine rail and a wedged pair of triangular corbels.
        box((0,-.062,0),(.492,.128,.022),'honey',.005)
        box((0,-.016,.052),(.484,.033,.086),'walnut',.006)
        box((0,-.121,.012),(.505,.017,.033),'honey',.005)
        for s in [-1,1]:
            x=.179*s
            box((x,-.015,-.077),(.035,.033,.136),'walnut',.004)
            box((x,-.061,-.063),(.029,.025,.127),'honey',.003,(.706,0,0))
            drum((x,-.035,.051),.005,.008,'bronze',(pi/2,0,0))
        for i,(x,c) in enumerate([(-.178,'red'),(-.106,'teal'),(.025,'cream'),(.117,'ink')]):
            with at((x,-.072+.006*sin(i*4),.011),.13*sin(i*3.8)):
                if i<2:
                    lathe((0,0,0),[(0,.019),(.004,.024),(.014,.024),(.018,.019),(.046,.032),(.065,.027),(.078,.021),(.085,.02)],c,16)
                    drum((0,0,.09),.022,.015,'chrome',n=16,b=.003)
                    hoop((0,0,.031),.025,.0017,'bone',n=18)
                    for j in range(3+i):
                        t=tau*j/(3+i)
                        drum((.009*cos(t),.009*sin(t),.098),.0018,.001,'ink',n=6)
                else:
                    # A pair of ceramic nesting hens, a little too far apart.
                    ball((0,0,.032),(.076,.055,.066),c,n=14)
                    ball((-.023,-.005,.057),(.036,.034,.038),c,n=12)
                    for j in range(3):ball((-.032+.009*j,-.005,.076-.002*abs(1-j)),(.012,.009,.012),'red',n=6)
                    ball((-.044,-.006,.055),(.015,.014,.009),'yellow',n=8)
                    ball((-.03,-.021,.062),(.005,.004,.005),'bronze',n=8)
                    ball((.029,.003,.061),(.022,.015,.043),c,(0,.596,0),10)
                    for j in range(2+i%2):drum((.012,.009*j-.007,.065-j*.0008),.0018,.0015,'cast',n=6)
        with at((-.058,-.014,.374),(pi/2,.021,0)):
            lathe((0,0,0),[(-.015,.078),(-.012,.082),(-.007,.105),(.014,.15),(.019,.154),(.023,.15),(.016,.126),(.003,.095),(.002,.001)],'bone',44,flute=.012)
            for r,z,k in [(.15,.022,'gold'),(.134,.019,'teal'),(.097,.004,'teal')]:hoop((0,0,z),r,.0017,k,n=44)
            def transfer(u,v):
                r=.0001+.0957*v
                return r*cos(u*tau),r*sin(u*tau),.0037+.0008*v
            grid(40,2,transfer,'notes_thin',True,True,uvfn=lambda u,v:((897+124*cos(u*tau)*v)/1024,1-(125-124*sin(u*tau)*v)/1024))
def cloth():
    w=.701;d=.501
    # Drip edge through 90 degrees. Trim the four overhanging corners on
    # the bias before turning under and sewing so they fall in soft arcs.
    def point(u,v):
        x=(u-.5)*1.796;y=(v-.5)*1.38
        ox=max(0,abs(x)-w);oy=max(0,abs(y)-d)
        r=hypot(ox,oy)
        if r<1e-8:return x,y,.7549+.0009*sin(21*x+11*y)*cos(24*y-3*x)
        a=atan2(oy,ox)
        edge=sin(2*a)**2
        q=r-.063*(r/.275)**3*edge
        # Continuous wave field even where the fold changes direction.
        phase=25*x+21*y+sin(9*y-6*x)+.65*sin(11*x)
        def wave(t):return .65*sin(t)+.31*sin(2*t+.66)+.11*cos(3*t+1.56)
        rad=.021
        arc=min(q/rad,pi/2)
        dr=rad*sin(arc)+(.017*wave(phase)+edge*.013*cos(5*a))*min(1,q/.182)**1.35+.051*q
        drop=rad*(1-cos(arc))+max(0,q-pi/2*rad)
        return (copysign(min(w,abs(x))+dr*cos(a),x),copysign(min(d,abs(y))+dr*sin(a),y),.7549-drop+.0009*sin(21*x+11*y)*cos(24*y-3*x)+.019*q*wave(phase+1.2))
    # Refine only near the bent edges. The uniform table centre is flat.
    def coords(n,p):
        outer=[0,.004,.008,.018,.034,.054,.073,p-.015,p-.006,p]
        return outer+[p+(1-2*p)*j/n for j in range(1,n)]+[1-u for u in outer[::-1]]
    X,Y=coords(54,.197/1.796),coords(38,.189/1.38)
    nx,ny=len(X)-1,len(Y)-1
    grid(nx,ny,lambda u,v:point(X[round(nx*u)],Y[round(ny*v)]),'oilcloth',uvfn=lambda u,v:(X[round(nx*u)]*2.07,Y[round(ny*v)]*1.588))
    for s in [0,1]:
        for f,arr in [(lambda t,r:point(t,r),X),(lambda t,r:point(r,t),Y)]:
            tube([f(t,s) for t in arr],.0021,'cream',5)
            tube([f(t,.005+s*.99) for t in arr],.00086,'cream',3)

def bunch():
    lathe((0,0,0),[(0,.001),(0,.051),(.005,.063),(.017,.069),(.137,.068),(.153,.059),(.168,.058),(.174,.059),(.179,.059),(.18,.054),(.168,.053),(.14,.06),(.017,.059),(.016,.001)],'teal',32)
    drum((0,0,.132),.06,.001,'water_wet',n=24)
    hoop((0,0,.177),.0565,.003,'cream',n=28)
    # Symmetrical, wrapped florist sleeve left on a bunch pushed down inside
    # a teal crock. No brown paper or solid opaque sheets inside the film.
    def film(u,v):
        t=tau*u-pi/2
        r=.049+.104*(v**1.29)+(.007*sin(13*t+1.14*v)+.004*sin(21*t-2*v))*(.38+.62*v)
        return r*cos(t),r*sin(t),.165+.206*v+v**2*(.04*cos(3*t+.42)+.015*cos(5*t)-.016*cos(t+1.31))
    grid(84,12,film,'film_plastic',True)
    for j in [0,.0125]:
        tube([film(i/84,1-j) for i in range(85)],.00087,'film_plastic',3)
    for a in [.113,.116]:
        tube([film(a,i/12) for i in range(13)],.001,'film_plastic',4)
    # Thermal till label follows the curved wrap, just above the tie.
    def sticker(u,v):
        phi=.069+.106*(u-.5)+.007*v
        p=Vector(film(phi,.349+.146*v-.034*u))
        return p+Vector((sin(phi*tau),-cos(phi*tau),0))*.0034
    grid(10,3,sticker,'notes_thin',uvfn=cut((509,703,1017,886)))
    tube([film(i/84,.122) for i in range(85)],.00175,'sage',4)
    # Thin, lanceolate foliage springs out from between the stalks.
    for j in range(17):
        t=2.4*j
        base=(.021*cos(t),.021*sin(t),.203+.035*sin(5*j))
        rod((.014*cos(t),.014*sin(t),.096),base,.0045,'sage',5)
        with at(base,t):
            h=.161+.045*cos(j*4.22);l=.112+.035*sin(j*2.23)
            def leaf(u,v):
                x=2*u-1
                return l*v,.019*x*sin(pi*v)**.78+.004*sin(5*v),h*sin(v*1.85)+.006*abs(x)-.048*v**4
            grid(4,9,leaf,'sage' if j%3 else 'pine')
            tube([leaf(.5,i/9) for i in range(10)],.00084,'sage',3)
    # The outside lily has a snapped stem. Its anthers point down at the hem.
    for i,(x,y,z,a,b,c) in enumerate([
        (.049,-.058,.484,.75,.69,.081),(-.05,.042,.541,.231,-.48,-.241),
        (-.091,-.038,.43,.29,-.987,.58),(.056,.086,.456,-.492,.41,.4),
        (.171,-.038,.345,1.88,.48,1.18)]):
        path=bez([(x*.12,y*.13,.153),(x*.21,y*.18,.284),
            (x*.74,y*.8,z-.096) if i!=4 else (.143,-.033,.487),(x,y,z)],15)
        tube(path,.0036,'sage',6)
        with at((x,y,z),(a,b,c)):
            for j in range(6):
                with at(r=(.093*cos(j+2*i),.11*cos(j*2+i),tau*j/6+.131*i)):
                    def petal(u,v):
                        s=(u-.5)*2
                        w=.023 if j%2 else .017
                        l=.068+.006*cos(j+2*i)
                        return (.006+l*v**1.29-.007*v**9,
                            s*(w*max(0,sin(pi*v))**.63+.0005)+.003*v*sin(6*v+j),
                            (.044+.004*sin(j*3+i))*sin(v*1.88)+.008*s*s*sin(v*pi)-.026*v**4+.002*v*cos(7*u+j))
                    grid(5,9,petal,'petals_thin',rev=True)
                a=tau*j/6
                x1,y1,z1=.018*cos(a),.018*sin(a),.056+.005*cos(j*.87)
                tube([(0,0,.002),(.3*x1,.3*y1,.032),(x1,y1,z1)],.0008,'wax',3)
                ball((x1,y1,z1),(.004,.011,.004),'terracotta',(.182,.2,a),6)
            rod((0,0,0),(.002,-.002,.063),.0022,'sage',5)
            ball((.002,-.002,.063),(.004,.005,.005),'sage',n=6)
    # Tightly ruffled carnations. Outer leaves are cupped and double back at the tip.
    for i in range(10):
        t=2.4*i+.52;r=.104*sqrt((i+1)/10)
        x,y=r*cos(t),r*sin(t);z=.519-.098*(i/10)+.024*sin(i*4)
        rod((x*.21,y*.21,.16),(x,y,z),.0047,'sage',6)
        with at((x,y,z),(.46*sin(t),.613*cos(t),t+.011*i)):
            ball((0,0,0),(.025,.024,.032),'sage',n=8)
            k=['cranberry','rose','red','petals_thin'][i%4]
            for j in range(12):
                with at(r=2.398*j):
                    q=j/11
                    def ruffle(u,v):
                        return (.003+(.009+.026*q)*v**1.48+.002*v*cos(15*u+j),(.001+.031*v**.67)*(u-.5),.039*v-.012*v*q+(.004*cos(u*16+j)+.003*sin(u*33))*v*v)
                    grid(6,3,ruffle,k,rev=True)
            ball((0,0,.032),(.013,.014,.014),k,n=8)


palette.update({'tartan_thin':('9d5641',.93),'arm_decal':('b77045',.53,0,.36),
                'cling_decal':('cfaf73',.26,0,.125)})
def lap_rug():
    # In seat coordinates. The seat and the pressure marks can fall together
    # without either of them penetrating the bolster when the scare plays.
    def rug(u,v):
        s=2*u-1
        over=min(1,max(0,(.236-v)/.236))
        y=-.355+max(0,v-.236)*.601+.002*over-.044*sin(pi*over)
        y+=.009*cos(u*9.26+v*2.1)+.007*sin(23*u-3*v)
        x=s*(.211+.029*cos(v*4.46))+.029*sin(v*4.2)-.015+.011*cos(9*v+u*3)
        off=exp(-((v-.564)/.27)**2)
        # Two tapering ridges kept by the blanket, separated by a deep fold.
        z=.213-.034*off*exp(-(s/.595)**2)
        z+=.043*exp(-((abs(s-.072*sin(v*6))-.48)/.27)**2)*(.38+off)
        z+=.051*abs(s)**3*(1-.79*over)+.037*exp(-((v-.87-.024*sin(17*u))/.058)**2)
        z+=.012*sin(24*u+v*4.5)+.007*cos(36*u-v*5)+.008*sin(v*19+3*u)
        z+=.008*sin(45*u+17*v)*sin(9*v+13*u)
        # Clip against the superellipsoid analytically. The two shells
        # share this curved support and the same local scale during playback.
        xn,yn=abs(x/.2845),abs(y/.3245)
        cf=(xn**(2/.48)+yn**(2/.48))**(.48/(2*.45))
        if cf<1:
            support=.103+.101*max(0,1-cf*cf)**.235-.053*exp(-xn*xn*2.4-yn*yn*1.42)
            z=max(z,support+.012+.002*sin(24*u+3*v))
        z-=.151*over**1.16+.028*over+.017*over*sin(5*u)
        z+=.015*exp(-((v-.258)/.052)**2)
        return x,y,z
    grid(47,36,rug,'tartan_thin',uvfn=lambda u,v:(u*.925,v*1.34))
    for side in [0,1]:
        tube([rug(side,j/37) for j in range(38)],.0041,'cranberry',5)
        tube([rug(j/49,side) for j in range(50)],.0045,'cranberry',5)
    for j in range(45):
        x,y,z=rug((j+.5)/45,0)
        a=.007*sin(j*1.61);h=.03+.008*cos(j*4.87)
        for q in [-1,1]:
            tube([(x+.002*q,y,z),(x+.002*q,y-.001,z-.009),(x+a*.4,y-.003,z-.014),
                  (x+a-.002*q,y-.003+.002*q,z-h)],.00185,'wax' if j%7<4 else 'cranberry',3)
def knitting():
    # A half-knitted cuff falls over the basket lip. The working end of
    # the yarn runs from an exposed ball, through the stitches on the pin.
    def swatch(u,v):
        x=-.034+.151*(u-.5)+.009*sin(7*v)
        a=(v-.36)*pi*1.46
        y=-.132-.026*cos(a)+.006*sin(16*u+3*v)
        z=.074+.132*sin(pi*.66*v)+.009*cos(4*u+2*v)+.015*v
        y=y*(1-v**5)-.139*v**5
        z=z*(1-v**5)+.222*v**5
        return x,y,z
    grid(17,14,swatch,'knit',uvfn=lambda u,v:(.44*u,.61*v))
    for j in range(13):
        u=(j+.4)/13
        x,y,z=swatch(u,1)
        hoop((x,y,.224),.0046,.00154,'knit',(0,pi/2,0),8)
    rod((-.179,-.139,.224),(.113,-.139,.224),.005,'gold',7)
    ball((.113,-.139,.224),(.011,.011,.011),'bone',n=8)
    tube(bez([(-.094,-.139,.224),(-.163,-.095,.245),(-.098,.027,.221),(-.078,.021,.207)],16),.0016,'knit')
    # Loose strand that she caught in the wooden rim.
    tube(bez([(.059,-.049,.221),(.174,-.051,.283),(.17,-.091,.13),(.159,-.109,.001)],22),.0017,'lace')
    tube(bez([(.159,-.109,.001),(.157,-.126,.001),(.093,-.196,.001),(.002,-.181,.001)],16),.0017,'lace')
def week_box():
    # Seven individual latches, with one raised lid and tablets still in its well.
    box((0,0,.0035),(.216,.051,.007),'teal',.003)
    for y in [-.024,.024]:box((0,y,.015),(.213,.003,.025),'teal',.0014)
    for j in range(8):
        box((-.105+j*.03,0,.015),(.0028,.046,.025),'teal',.0012)
    for j in range(7):
        x=(j-3)*.03
        rod((x-.011,.024,.027),(x+.011,.024,.027),.005,'teal',7)
        with at((x,.024,.027),(-1.627 if j==0 else 0,0,0)):
            box((0,-.024,.002),(.029,.047,.004),'cream',.0016)
            box((0,-.048,.001),(.019,.006,.005),'cream',.002)
            A=143*j
            grid(1,1,lambda u,v:((u-.5)*.026,-.023+(v-.5)*.026,.00467),'notes_thin',uvfn=cut((A+2,904,A+141,1020)))
            if not j:
                # Day reads from the front too when she leaves it open.
                grid(1,1,lambda u,v:((u-.5)*.026,-.023-(v-.5)*.026,-.00071),'notes_thin',uvfn=cut((2,904,141,1020)))
        if j==0:
            drum((x-.004,.007,.009),.0064,.004,'bone',n=12)
            box((x-.004,.007,.011),(.011,.00047,.0002),'sponge',0,r=.46)
            ball((x+.002,-.007,.0107),(.007,.015,.007),'red',(.11,0,-.57),10)
def extension_set():
    # A permanently silent second phone. No story LED, interaction tag or audio.
    box((0,0,.009),(.221,.196,.018),'iron',.008,q=3)
    box((0,0,.03),(.23,.207,.039),'cream',.012,q=3)
    with at((0,0,.051),(.099,0,0)):
        box((0,0,.003),(.225,.201,.023),'cream',.011,q=3)
        box((-.067,0,.017),(.074,.177,.007),'iron',.003)
        for s in [-1,1]:
            box((-.068,s*.073,.026),(.068,.041,.019),'cream',.009)
            box((-.067,s*.073,.031),(.056,.035,.01),'shadow',.003)
        box((.059,.014,.016),(.081,.107,.005),'iron',.003)
        for i in range(12):
            x,y=i%3,i//3
            with at((.034+.025*x,.052-.025*y,.021)):
                box((0,0,0),(.021,.021,.011),'bone',.003)
                label((0,0,.0062),.0188,.0188,(84*x+2,84*y+2,84*x+82,84*y+82),(-pi/2,0,0))
        for j in range(13):
            box((-.007,.053-j*.0082,.015),(.024,.003,.0018),'iron',.0008)
        slip((.046,.082,.0155),.102,.011,(2,106,971,224),(-pi/2,0,0))
        for i in range(4):
            with at((-.004+.026*i,-.067,.017)):
                box((0,0,0),(.024,.028,.004),'red' if i==1 else 'cast',.002)
                slip((0,0,.00268),.02,.009,(244*i+2,3,244*i+242,101),(-pi/2,0,0))
        box((.093,-.065,.016),(.022,.031,.003),'shadow',.001)
        # The long bezel darkens toward the cassette door under the buttons.
        box((.045,-.089,.016),(.119,.004,.003),'bronze',.001)
        with at((-.067,0,.064)):
            def plastic(u,v):
                a=tau*u; s=abs(2*v-1)
                w=.018+.013*exp(-((s-.704)/.26)**2)
                return w*spower(cos(a),.61),.207*(v-.5),.019*(1-s*s)+(.014+.014*s**3)*spower(sin(a),.63)
            grid(18,22,plastic,'cream',True,True)
            for s in [-1,1]:
                drum((0,s*.075,-.014),.032,.034,'cream',n=20,b=.008)
                drum((0,s*.075,-.03),.029,.004,'ebony',n=18)
                hoop((0,s*.075,-.019),.032,.001,'bronze',n=20)
                def cap(u,v):
                    m=cos(v*pi*.499)
                    x,y,z=plastic(u,(s+1)/2)
                    return x*m,y+s*.0075*sin(v*pi*.5),z*m
                grid(18,5,cap,'cream',True,s>0)
            for j in range(4):drum((0,-.111-j*.002,0),.0076-.00076*j,.002,'cream',(pi/2,0,0),8)
    # Compact coiled line and a cord that drops behind the table.
    path=[]
    for j in range(193):
        u=j/192
        path.append((-.067-.073*sin(u*pi)+.0056*sin(u*tau*29),-.113+.193*u-.052*sin(2*pi*u),.104-.066*u+.0055*cos(tau*29*u)))
    tube(path,.0018,'cream',3)
    tube(bez([(.07,.098,.024),(.08,.279,.013),(-.095,.498,.06),(-.104,.531,-.057)],18),.0031,'ink',5)
    tube(bez([(-.104,.531,-.057),(-.104,.557,-.169),(-.081,.548,-.54),(-.033,.622,-.554)],23),.0031,'ink',5)
def reach():
    with group('co_footstool',(3.56,3.875,.159),-.175):
        box((0,0,0),(.43,.308,.318),'shadow',0)
    with group('st_footrest',(3.56,3.875,0),-.175):
        for s in [-1,1]:
            for t in [-1,1]:
                turning(s*.155,t*.098,0,.21,'walnut',.025)
                hoop((s*.155,t*.098,.027),.018,.0018,'bronze',n=16)
        box((0,0,.176),(.403,.279,.068),'walnut',.015,q=3)
        puff((0,0,.256),(.43,.308,.129),'leather',12,.013,.016,.43)
        for j in range(13):
            ball(((j-6)*.0296,-.141,.185),(.009,.006,.009),'bronze',n=7)
        for x in [-.089,.089]:
            for y in [-.048,.048]:ball((x,y,.306),(.021,.021,.009),'leather',n=10)
        # The two heels have polished a broad pair of lighter marks.
        for i in [-1,1]:
            with at((.089*i,0,.309),.13*i):
                grid(10,7,lambda u,v:((u-.5)*.14,(v-.5)*.189,.002+.005*(v-.5)-.004*(u-.5)**2),'scuff_decal')
    with group('st_evening',(2.81,4.631,.563)):
        with at((-.174,-.162,0),.083):extension_set()
        with at((.236,-.025,0),pi/2-.069):week_box()

palette.update({'yarn':('9f715d',.95)})
def reading_glasses():
    # Put the hinges, dark tortoise rims and the lens faces on separate finishes.
    # Both temples fold back onto the guide, one stacked on top of the other.
    for s in [-1,1]:
        with at((.034*s,0,.0146),(.151,.036*s,0)):
            def lens(u,v):
                t=tau*u;r=.0001+v*.9999
                return (.0264*r*spower(cos(t),.78),.0194*r*spower(sin(t),.82)+.0026*s*r*cos(t),.0029*(1-r*r))
            grid(32,4,lens,'clear_glass',True,True)
            tube([lens(i/36,1) for i in range(37)],.0017,'ebony',6)
            tube([lens(i/40,1.059) for i in range(21)],.00106,'gold',4)
            box((s*.029,.0094,-.0008),(.009,.006,.005),'bronze',.0013)
            drum((s*.031,.0095,.0007),.0016,.003,'gold',n=7)
            rod((-.026*s,.003,0),(-.026*s,.001,-.0052),.0019,'gold',6)
            ball((-.025*s,-.0006,-.0057),(.006,.01,.0027),'bone',(.1,.224*s,0),10)
        z=.005+.0028*s
        tube(bez([(.065*s,.009,.015),(.069*s,.009,z),(.058*s,.009,z),(.044*s,.005,z)],9),.00156,'bronze',5)
        rod((.044*s,.005,z),(-.034*s,-.011,z),.0033,'gold',7)
        tube(bez([(-.033*s,-.011,z),(-.047*s,-.014,z),(-.056*s,-.008,z),(-.06*s,.003,z)],12),.00224,'ebony',7)
    tube(bez([(-.01,.004,.015),(-.007,.014,.019),(.007,.014,.019),(.01,.004,.015)],14),.0019,'bronze',6)

