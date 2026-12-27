# Hall built around the sight line from the front door. All small measurements are metres.
def runner():
    def shape(u,v):
        x=u-.5; y=v-.5
        dogear=max(0,1-((1-u)*.79+v*3.51)/.171)
        ruck=exp(-((v-.18-.012*x)/.015)**2)
        return (x*.773+.003*sin(30*v)+.002*cos(17*v+u)-.047*dogear**2,
            3.44*y+.005*cos(15*u+v)+.021*dogear**2,
            .009+.0008*sin(50*u+199*v)+.011*ruck*max(0,2*x)**2+.06*dogear**3)
    grid(42,127,shape,'runner')
    for u in (0,1):
        tube([shape(u,i/150) for i in range(151)],.0038,'cranberry',6)
    for v in [0,1]:
        tube([shape(i/80,v) for i in range(81)],.0044,'cranberry',6)
        for i in range(153):
            u=(i+.5)/153; x,y,z=shape(u,v); sign=v*2-1
            h=random.uniform(.021,.052);offset=random.uniform(-.009,.009)
            tube([(x,y,z-.002),(x+offset*.52,y+sign*h*.37,max(.003,z-.006)),(x+offset,y+sign*h,max(.002,z-.026))],.00155,'lace',4)
    for j in range(7):
        t=.13+j*.102
        x,y,z=shape(.82,t)
        tube([(x,y,z),(x+.008,y+.009,z+.002),(x+.01,y+.013,z)],.0005,'lace',4)

def carve(w,h,id):
    # A fluted hollow between a beaded fillet and a thumb-worn outer edge.
    for inset,dep,rail,mat in [(.015,.054,.007,'ebony'),(.025,.056,.005,'bronze'),(.036,.053,.008,'honey'),(.045,.056,.004,'walnut'),(.061,.053,.006,'walnut')]:
        frame(w+2*inset,h+2*inset,rail,rail*1.6,mat,-dep)
    for s in [-1,1]:
        for j in range(round((h-.12)/.022)):
            z=-h*.5+.075+j*.022
            ball((s*(w*.5+.029),-.059,z),(.008,.007,.013),'gold',n=6)
        for j in range(round((w-.12)/.023)):
            x=-w*.5+.075+j*.023
            ball((x,-.059,s*(h*.5+.029)),(.014,.007,.008),'gold',n=6)
        for t in [-1,1]:
            xy=(s*(w*.5+.034),-.061,t*(h*.5+.034))
            box(xy,(.066,.025,.067),'walnut',.006)
            medallion((xy[0],-.077,xy[2]),.026,'bronze')
    if id=='hall':
        printface((0,-.0012,0),w,h,'fox_decal')
        # Two curving leaves and a spray of brass berries at the crest.
        for s in [-1,1]:
            with at((0,-.038,h/2+.053)):
                path=bez([(s*.022,0,.065),(s*.116,0,.163),(s*.193,0,-.022),(s*.336,0,.008)])
                tube(path,[.009+.012*sin(pi*i/24) for i in range(25)],'walnut',12)
                tube([v+Vector((0,-.016,.006)) for v in path],.004,'gold',6)
                for j in range(6):
                    p=path[4+j*3]
                    ball((p.x,-.01,p.z+.004),(.024,.017,.062-j*.004),'bronze',(0,s*(1.12-j*.08),0),10)
        medallion((0,-.039,h/2+.106),.066,'walnut',12)
        medallion((0,-.058,h/2+.106),.039,'gold',10)
        # Prevent a z fight at the silver. Moulding sits proud of the wall.
        box((0,.012,0),(w+.07,.013,h+.075),'ebony')

def case_detail():
    # Stepped ogee mouldings, compound hood and swan neck crest.
    for z,w,d,t,mat in [(.023,.619,.413,.022,'ebony'),(.093,.602,.398,.023,'honey'),(.115,.562,.369,.024,'walnut'),(.372,.553,.36,.018,'ebony'),(.389,.576,.381,.011,'honey'),(.435,.529,.356,.011,'ebony'),(1.45,.544,.362,.022,'ebony'),(1.47,.595,.4,.019,'honey'),(1.491,.58,.393,.013,'ebony'),(1.537,.573,.388,.022,'walnut'),(1.98,.568,.371,.023,'ebony'),(2.004,.581,.405,.021,'honey'),(2.046,.616,.411,.018,'walnut')]:
        box((0,0,z),(w,d,t),mat,min(.006,t*.36),q=3)
    rimbox((0,-.174,.248),.434,.19,.017,'ebony')
    rimbox((0,-.179,.248),.415,.171,.009,'honey')
    medallion((0,-.18,.249),.072,'walnut',12)
    for s in [-1,1]:
        # Columns flank the dial and twist subtly along the trunk.
        for z in [.463,1.417,1.555,1.958]:
            drum((s*.226,-.175,z),.037,.031,'bronze',n=20,b=.004)
            for dz in [.014,-.014]:hoop((s*.226,-.175,z+dz),.036,.003,'gold',n=20)
        turning(s*.226,-.177,1.55,1.958,'walnut',.032)
        for j in range(5):
            tube([(s*.225+.025*cos(j*tau/5+.9*i/19),-.172+.025*sin(j*tau/5+.9*i/19),.474+.939*i/19) for i in range(20)],.0028,'walnut',6)
        for j in range(2):
            medallion((s*.174,-.188,1.766+(2*j-1)*.168),.03,'gold')
        with at((0,-.129,2.043)):
            path=bez([(s*.286,0,0),(s*.139,0,-.006),(s*.192,0,.177),(s*.091,0,.173)])
            for off,rad,mat in [(.006,.032,'walnut'),(.049,.01,'honey'),(-.018,.012,'ebony')]:
                tube([v+Vector((0,-.014,off)) for v in path],rad,mat,12)
            swirl=[(s*(.092-.058*cos(t)), -.016,.122+.058*sin(t)) for t in [pi/2-4.65*j/21 for j in range(22)]]
            # inward return
            swirl=[(s*(.09-.054*cos(t)), -.016,.122+.054*sin(t)) for t in [pi/2+3.98*j/21 for j in range(22)]]
            tube(swirl,.028,'walnut',14)
            ball((s*.085,-.038,.123),(.052,.032,.052),'gold',n=18)
            turning(s*.254,.093,0,.129,'walnut',.022)
            ball((s*.254,.093,.145),(.029,.029,.041),'gold')
    turning(0,-.095,2.04,2.265,'walnut',.034)
    ball((0,-.095,2.268),(.041,.041,.058),'gold')
    # Solid winding weights and suspension cables visible through the glass door.
    for i,(x,z) in enumerate([(-.106,1.01),(-.021,1.081),(.075,1.152)]):
        for u in [-.008,.008]:rod((x+u,.022,z+.129),(x+u,.022,1.465),.0024,'bronze',6)
        drum((x,.022,z),.031,.249,'gold',n=26,b=.006)
        for dz in [-.113,.113]:
            hoop((x,.022,z+dz),.031,.002,'bronze',n=24)
            drum((x,.022,z+dz*1.12),.015,.009,'bronze',n=12)
    for z in [.581,1.31]:
        drum((-.199,-.19,z),.007,.077,'bronze',n=12)
        for dz in [-.022,.022]:hoop((-.199,-.19,z+dz),.007,.0013,'gold',n=12)
    for x,z in [(-.073,1.738),(.073,1.738),(0,1.708)]:
        drum((x,-.2,z),.0078,.004,'ebony',(pi/2,0,0),16)
        hoop((x,-.202,z),.009,.0015,'gold',(pi/2,0,0),20)
    M[0][0]=1
    for r in [.139,.144,.148]:hoop((0,-.195,1.766),r,.003,'bronze',(pi/2,0,0),68)
    for s in [-1,1]: 
        for j in [-1,1]:
            a=s*pi/4+(pi if j<0 else 0)
            for n in range(3):
                path=[(.155*sin(a+k*.009*(1-2*(n%2))),-.187,1.766+(.151+n*.009)*cos(a+k*.009*(1-2*(n%2)))) for k in range(-34,35)]
                tube(path,.0018,'bronze',5)
    # engraved brass lunette
    for j in range(4):
        tube([((.083+j*.004)*cos(t),-.193,1.899+(.071+j*.004)*sin(t)) for t in [i*pi/34 for i in range(35)]],.0021,'gold',6)
    ball((0,-.193,1.931),(.034,.005,.034),'gold')
    for j in range(13):
        a=j*pi/12
        rod((.024*cos(a),-.19,1.931+.024*sin(a)),(.043*cos(a),-.19,1.931+.037*sin(a)),.0021,'bronze',6)
    M[0][0]=.773
    for s in [-1,1]:
        for k in range(3):
            a=1.57+s*(k+1)*.32
            x=.173*cos(a);z=1.766+.139*sin(a)
            ball((x,-.194,z),(.006,.005,.006),'bronze',n=8)
def pendulum_trim():
    for rad in [.078,.089,.099,.105]:
        y=-.022*sqrt(max(.001,1-(rad/.11)**2))
        hoop((0,y,-.74),rad,.0021,'bronze',(pi/2,0,0),48)
    for j in range(5):rod((.008*(j-2),0,-.035),(.008*(j-2),0,-.66),.004,'bronze',8)
    drum((0,0,-.86),.009,.027,'gold',n=12)
    ball((0,-.024,-.74),(.021,.009,.021),'bronze')
def coat():garment('coat')
def hall_detail():
    with group('st_album'):
        photos=[(1,2.194,1.937,.202,.19),(2,2.392,2.285,.228,.274),(3,2.801,2.746,.336,.245),(4,3.218,2.535,.192,.215),(5,3.575,2.834,.276,.224),(6,3.879,3.21,.234,.26),(7,4.681,3.805,.225,.241),(8,5.07,3.987,.311,.257)]
        for i,y,z,w,h in photos:
            if 3<y<4 and z+h*.5>3.59:continue
            with at((6.928,y,z),-pi/2),at(r=(0,random.uniform(-.049,.049),0)):
                k=['walnut','bronze','ebony','honey'][i%4]
                box((0,.011,0),(w+.022,.021,h+.021),k,.004)
                frame(w,h,.021,.033,k)
                frame(w-.008,h-.008,.005,.005,'gold',-.014)
                printface((0,-.003,0),w,h,'paper')
                portrait(i,w-.037,h-.039,-.004)
                printface((0,-.007,0),w-.004,h-.004,'glass')
        with at((4.726,1.906,1.628),pi/2):
            # Brass oval with convex glazing on a tiny nail.
            for rad,thick,metal,y in [(.15,.013,'walnut',0),(.144,.006,'gold',-.012),(.13,.008,'ebony',-.009),(.121,.003,'bronze',-.014)]:
                tube([(rad*cos(a),y,rad*1.29*sin(a)) for a in [tau*i/80 for i in range(81)]],thick,metal,10)
            grid(80,1,lambda a,b:(.122*(1-b*.999)*cos(tau*a),-.004,.157*(1-b*.999)*sin(tau*a)),'relatives',True,False,lambda a,b:((.5+.43*cos(tau*a)*(1-b))/3,(2.5+.489*sin(tau*a)*(1-b))/3))
            grid(60,6,lambda a,b:(.121*(1-b*.999)*cos(tau*a),-.009-.01*(1-(1-b)**2),.156*(1-b*.999)*sin(tau*a)),'glass',True)
            tube([(-.076,.011,.129),(0,.021,.235),(.077,.011,.128)],.0014,'bronze')
            rod((0,.026,.234),(0,.004,.234),.005,'iron',8)
            ball((0,.007,.234),(.009,.006,.009),'bronze',n=8)
    with group('dy_boots',(4.84,.848,0),.044):
        scan('rubber_boots','rubber_boots_dirty_l_LOD1','boots_wet',(.039,.082,-.0006),1.17,.94)
        scan('rubber_boots','rubber_boots_dirty_r_LOD1','boots_wet',(.032,-.082,-.0006),1.48,.96)
    with group('st_bootdrips',(4.952,.847,.001)):
        for i in range(22):
            x=random.uniform(-.116,.326);y=random.uniform(-.224,.213)
            size=random.uniform(.003,.018)
            ball((x,y,0),(size*1.42,size,.0015),'water_wet',n=8)
    with group('st_bag',(4.881,2.343,0),-.17):
        box((0,0,.156),(.247,.281,.312),'leather',.05,q=5)
        box((.102,-.013,.172),(.085,.216,.201),'leather',.034,q=4)
        for s in (-1,1):
            tube(bez([(s*.071,-.094,.292),(s*.105,-.1,.495),(s*.075,.099,.441),(s*.067,.095,.292)],17),.009,'leather',9)
            hoop((.132,s*.063,.213),.013,.002,'gold',(0,pi/2,0),15)
            box((.146,s*.063,.211),(.011,.018,.086),'walnut',.004)
        for z in [.289,.285]:
            tube([(.112,-.116,z-.034),(.105,-.098,z),(.105,.098,z),(.112,.116,z-.034)],.002,'bronze')
    with group('st_canes',(4.89,1.447,0)):
        for z,r in [(.029,.126),(.047,.117),(.101,.109),(.395,.112),(.425,.114),(.456,.116)]:
            hoop((0,0,z),r,.004,'gold',n=40)
        for i in range(12):
            with at(r=tau*i/12):
                medallion((0,-.109,.32),.025,'bronze',6)
                tube([(0,-.11,.107),(.006,-.113,.221),(0,-.11,.3)],.002,'gold')
        for s in (-1,1):
            tube([(s*(.11+.042*(1-cos(pi*j/16))),0,.915+.046*sin(pi*j/16)) for j in range(17)],.012,'honey' if s<0 else 'bronze',10)
            for i in range(8):
                a=i*pi/4
                tube([(s*.042+.018*cos(a),.018*sin(a),.27),(s*.057+.04*cos(a),.04*sin(a),.45),(s*.078+.038*cos(a),.038*sin(a),.674)],.003,'ink' if s>0 else 'cranberry')
        rod((0,.082,.045),(.079,.063,.869),.021,'walnut')
        tube(bez([(.079,.063,.869),(.07,.064,.927),(.016,.086,.919),(-.008,.082,.909)]),.014,'walnut')

def lantern():
    # Tarnished bead chain, embossed fitter, spun lip and six retaining screws.
    for j in range(6):
        with at((0,0,.148+j*.033),(pi/2,0,j*pi/2)):
            tube([(.011*cos(tau*i/16),.021*sin(tau*i/16),0) for i in range(17)],.0028,'bronze',6)
    lathe((0,0,0),[(.065,.038),(.071,.056),(.079,.065),(.085,.064),(.09,.057),(.105,.055),(.118,.048),(.13,.028),(.145,.018)],'bronze',40)
    for j in range(6):
        x=.054*cos(j*pi/3);y=.054*sin(j*pi/3)
        ball((x,y,.094),(.011,.011,.011),'gold',n=8)
    for z,r in [(-.095,.178),(.061,.077),(.128,.032)]:
        hoop((0,0,z),r,.003,'bronze',n=64)
    for j in range(12):
        a=tau*j/12
        tube([(r*cos(a),r*sin(a),z) for r,z in [(.062,.074),(.0745,.060),(.100,.037),(.137,-.022),(.168,-.06),(.187,-.085),(.18,-.093)]],.0019,'bronze',5)

