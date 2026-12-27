def icebox():
    for z in [.115,1.581]:
        box((.354,-.262,z),(.053,.09,.086),'chrome',.011)
        drum((.371,-.292,z),.017,.111,'chrome',n=16,b=.004)
    for z in [.302,.628,.924,1.217]:
        box((0,.079,z),(.647,.397,.014),'glass')
        rod((-.322,-.118,z),(.322,-.118,z),.014,'chrome',10)
    for i in range(9):
        z=[.31,.636,.932][i//3]
        jar((-.224+(i%3)*.208,-.015+random.uniform(-.045,.125),z),.045+random.uniform(-.006,.013),.124+random.uniform(-.018,.055),['cream','teal','amber','bone','red','yellow','ink','bone','teal'][i])
    scan('food_apple_01','food_apple_01','apple',(.213,-.04,1.224),.28,.96)
    with group('la_fridge_1',(0,.161,1.532)):ball((0,0,0),(.069,.083,.043),'bulb')
    for j in range(7):box((-.249+j*.079,-.251,.05),(.066,.018,.026),'shadow',.004)
    for j in range(2):
        jar((-.208+.196*j,.032,1.697),.082,.143+j*.053,'cream')
    jar((.202,.11,1.697),.086,.16,'chrome')
def fridge_door():
    for s in [-1,1]:
        box((.245*s,-.239,.811),(.044,.073,1.076),'bone',.012)
    for j in range(4):
        z=.295+j*.309
        box((0,-.205,z),(.581,.142,.026),'cream',.011)
        box((0,-.141,z+.052),(.572,.018,.094),'bone',.008)
        for i in range(3):
            if i+j==3:continue
            jar((-.175+i*.149,-.205,z+.012),.029+.005*(i+j%2),.115+.036*(j%3),'teal' if i%2 else 'amber')
    for s in [-1,1]:box((s*.333,-.27,.893),(.023,.023,1.495),'shadow',.008)
    # A bent holiday print, enamel souvenir, magnetic fruit, and thin handle escutcheons.
    with at((-.137,-.378,1.443),(0,-.117,0)):
        box((0,0,0),(.107,.003,.095),'cream',.001)
        portrait(8,.095,.079,-.0025)
        drum((.008,-.011,.042),.012,.019,'red',(pi/2,0,0),18)
    for x,z,a,cut in [(.171,1.524,.08,(4,895,249,946)),(-.081,1.108,-.116,(8,947,245,1009))]:
        with at((x,-.381,z),(0,a,0)):
            box((0,0,0),(.112,.013,.049),'teal',.005)
            label((0,-.007,0),.099,.028,cut)
    for i in range(5):
        ball((-.206+sin(i*3)*.016,-.391,1.274+i*.012),(.024,.023,.025),'red',n=18)
    for z in [.86,1.17]:
        box((-.303,-.373,z),(.071,.014,.081),'chrome',.006)
    with at((.252,-.376,1.606)):
        box((0,0,0),(.112,.007,.035),'chrome',.003)
        label((0,-.004,0),.099,.03,(2,786,254,881))
def jar(p,r,h,k):
    with at(p):
        lathe((0,0,0),[(0,.001),(0,r*.86),(.006,r),(.78*h,r),(.83*h,r*.92),(.88*h,r*.78),(.94*h,r*.81),(.94*h,.001)],k,24)
        drum((0,0,h*.943),r*.86,h*.125,'bone' if k not in ['bone','cream'] else 'bronze',n=24,b=.003)
def sink():
    # Top is cut away under the double bowl. Rim touches the worktop.
    for x,w in [(-.875,1.55),(1.175,.95)]:
        box((x,0,.884),(w,.62,.052),'cream',.009)
    for s in [-1,1]:
        box((.3,s*.265,.884),(.804,.09,.052),'cream',.006)
    box((.3,0,.84),(.81,.45,.025),'chrome',.007)
    for x in [-.1,.3,.7]:
        box((x,0,.876),(.023,.452,.09),'chrome',.006)
    for y in [-.218,.218]:box((.3,y,.876),(.811,.021,.09),'chrome',.006)
    for x in [.101,.5]:
        drum((x,0,.854),.043,.005,'iron')
        for rad in [.025,.035,.042]:hoop((x,0,.858),rad,.002,'chrome',n=28)
    tube(bez([(.306,.247,.91),(.306,.247,1.271),(.306,.016,1.226),(.306,.016,1.115)]),.017,'chrome',14)
    drum((.306,.016,1.118),.021,.031,'chrome')
    for s in [-1,1]:
        drum((.306+s*.098,.247,.951),.03,.082,'chrome')
        rod((.306+s*.098,.247,.988),(.306+s*.153,.211,.988),.022,'chrome')
    for i in range(7):
        x=.834+i*.046
        with at((x,-.022,1.036),(0,-.16,0)):
            lathe((0,0,0),[(-.016,.001),(-.016,.069),(-.009,.091),(.009,.112),(.014,.11),(.009,.088),(-.011,.063),(-.011,.001)],'bone' if i!=2 else 'teal',28,(0,pi/2,0))
            hoop((.013,0,0),.106,.002,'teal',(0,pi/2,0),28)
        tube([(x-.011,-.195,.912),(x-.011,-.194,.982),(x-.011,.154,.982),(x-.011,.154,.912)],.003,'chrome')
    for y in [-.193,.154]:
        rod((.772,y,.915),(1.215,y,.915),.013,'chrome')
        rod((.772,y,.977),(1.215,y,.977),.009,'chrome')
    for x in [.797,1.179]:
        tube([(x,-.191,.915),(x,-.145,.936),(x,.143,.936),(x,.152,.915)],.005,'chrome')
    scan('wooden_spoon','wooden_spoon','spoon',(-.577,-.086,.908),.981,.91)
    for i in range(3):jar((-1.282+i*.198,.117,.908),.087,.189-i*.027,['teal','red','cream'][i])
def cloth():
    w=.704;d=.505
    def point(u,v):
        x=(u-.5)*1.81;y=(v-.5)*1.388
        a=max(abs(x)-w,0);b=max(abs(y)-d,0)
        r=hypot(a,b);fold=sin(x*33+y*27)+.6*cos(y*46-x*21)+.35*sin(x*86+y*48)
        gather=.029*(1-exp(-50*r))+.075*r*fold
        X=copysign(min(abs(x),w)+gather*a/(r+.0001),x)
        Y=copysign(min(abs(y),d)+gather*b/(r+.0001),y)
        return X,Y,.756-r*.958+.001*fold+.008*r*sin(35*x+47*y)
    grid(92,60,point,'oilcloth',uvfn=lambda u,v:(u*2.07,v*1.588))
    for s in [0,1]:
        tube([point(s,j/96) for j in range(97)],.003,'cream',5)
        tube([point(j/112,s) for j in range(113)],.003,'cream',5)
def casserole(p,a,k,key):
    with at(p,a):
        drum((0,0,.008),.149,.014,'honey')
        lathe((0,0,0),[(.016,.001),(.016,.095),(.021,.111),(.031,.122),(.097,.133),(.111,.139),(.116,.13),(.112,.126),(.11,.001)],k,48)
        for s in [-1,1]:box((.143*s,0,.101),(.052,.081,.017),k,.008,q=3)
        hoop((0,0,.115),.133,.004,'chrome')
        lathe((0,0,.115),[(0,.132),(.016,.126),(.038,.088),(.047,.036),(.048,.001)],'cream' if k=='teal' else 'teal',40)
        drum((0,0,.173),.022,.031,'bronze',n=22,b=.005)
        def tape(u,v):
            z=.056+v*.029+.005*u
            r=.122+.011*(z-.031)/.066+.00115+.0004*abs(u-.5)
            return r*sin(.87*(u-.5)),-r*cos(.87*(u-.5)),z
        grid(19,4,tape,key)
def kitchen_detail():
    drape('kitchen_n');drape('kitchen_w')
    leftovers()
    visitors()
    keepsakes_kitchen()
    with group('st_tableware',(2.25,7.10,.758)):
        casserole((-.274,-.149,0),.339,'teal','tape_reed')
        casserole((.243,.111,0),.176,'bone','tape_hill')
        for i in range(3):
            with at([(.455,-.151,0),(.514,-.197,0),(.449,-.232,0)][i],.48-.6*i):
                jar((0,0,0),.021,[.099,.084,.087][i],'amber')
                grid(13,1,lambda u,v:(.0212*sin(2.6*(u-.5)),-.0212*cos(2.6*(u-.5)),.021+v*.044),'labels',uvfn=lambda u,v:((4+248*u)/1024,1-(741-229*v)/1024))
        box((-.165,.136,.058),(.171,.067,.108),'chrome',.008)
        for j in range(8):
            box((-.161,.111+.005*j,.107),(.155,.004,.131+j*.0008),'paper',.001,(.014*j,0,.004*j))
        scan('food_apple_01','food_apple_01','apple',(-.605,-.076,.001),.12,.85)
        for j in range(23):
            x=random.uniform(-.451,.209);y=random.uniform(-.378,-.258)
            ball((x,y,.002),(.004,.002,.003),'sponge',n=6)
    with group('st_calendar',(.267,7.566,1.493),pi/2):
        box((0,.008,0),(.361,.014,.424),'paper')
        printface((0,-.001,.101),.346,.189,'landscape')
        label((0,-.002,-.104),.341,.202,(261,1,1022,507))
        for j in range(25):hoop((-.16+j*.0134,0,0),.011,.0012,'iron',(0,pi/2,0),8)
        rod((0,.023,.19),(0,-.007,.19),.007,'iron')
    with group('st_uppers'):
        for x,w in [(.872,1.143),(3.312,.538)]:
            box((x,9.769,1.929),(w,.346,.892),'cream',.012)
            count=2 if x<1 else 1
            for j in range(count):
                center=x+(j-(count-1)*.5)*w/count
                box((center,9.581,1.928),(w/count-.006,.044,.87),'bone',.005)
                rimbox((center,9.554,1.927),w/count-.095,.782,.012,'cream')
                xx=center+(.203 if j==0 else -.203)
                rod((xx,9.522,1.596),(xx,9.522,1.698),.013,'chrome')
                for z in [1.596,1.698]:rod((xx,9.518,z),(xx,9.558,z),.012,'chrome')
    with group('st_deadpot',(3.264,9.591,.91)):
        lathe((0,0,0),[(0,.066),(.142,.087),(.144,.095),(.168,.095),(.17,.084),(.156,.081),(.154,.001)],'terracotta')
        drum((0,0,.16),.083,.006,'ebony')
        for j in range(13):
            with at(r=j*2.39):
                end=random.uniform(.102,.196);z=random.uniform(.05,.301)
                path=bez([(.006,0,.159),(.018,.02,.396),(.109,0,.346),(end,.032,z)],13)
                tube(path,.0026,'honey',5)
                for v in [6,8,10,12]:
                    p=path[v];s=1 if v%4 else -1
                    grid(4,6,lambda u,t:(p.x+t*.032+.012*sin(u*pi)*t,p.y+s*.048*t+.021*(u-.5)*(.05+.95*sin(t*pi)),p.z-.046*t*t+.012*sin(t*pi)*sin(u*pi)),'leaves')
def handset_cord():
    # Centerline runs left around the shelf. Arc-length parameterization keeps the
    # coil spacing even on the return loop at knee height.
    knots=[[(0,0,0),(-.001,-.005,-.048),(-.173,-.038,-.045),(-.199,-.025,-.11)],
        [(-.199,-.025,-.11),(-.239,-.023,-.2),(-.202,-.023,-.663),(-.232,-.032,-1.092)],
        [(-.232,-.032,-1.092),(-.222,-.028,-1.195),(-.139,-.036,-1.168),(-.157,-.044,-1.092)],
        [(-.157,-.044,-1.092),(-.164,-.181,-.613),(-.294,-.181,-.14),(-.092,-.228,-.143)],
        [(-.092,-.228,-.143),(-.081,-.208,-.053),(.129,-.158,-.162),(.139,.061,-.019)]]
    center=[]
    for ps in knots:center+=bez(ps,44)[:-1]
    center.append(Vector(knots[-1][-1]))
    dist=[0]
    for a,b in zip(center,center[1:]):dist.append(dist[-1]+(a-b).length)
    points=[];j=0;axis=Vector((1,0,0))
    # 16 samples a turn beside the handset and return jack. Keep the
    # same suspended length, using fewer samples on the long low loop.
    for i in range(2101):
        t=i/2100
        u=t-.034*sin(tau*t)
        d=dist[-1]*u
        while j<len(dist)-2 and dist[j+1]<d:j+=1
        p=center[j].lerp(center[j+1],(d-dist[j])/(dist[j+1]-dist[j]))
        v=(center[j+1]-center[j]).normalized()
        y=v.cross(axis).normalized();axis=y.cross(v).normalized()
        a=tau*(161*u+1.3*sin(5*u))
        p.x+=.021*sin(28*u)*exp(-((u-.48)/.079)**2)
        points.append(p+.0086*min(1,u*60,(1-u)*60)*(cos(a)*axis+sin(a)*y))
    tube(points,.00242,'yellow',5)
    rod((0,0,.005),(0,0,-.023),.012,'yellow')
    rod((.139,.061,-.006),(.139,.061,-.037),.012,'yellow')
def range_trim():

    for x in [-.17,.17]:
        for y in [-.137,.137]:
            for j in range(6):
                with at((x,y,.949),j*pi/3):
                    box((.089,0,0),(.094,.012,.018),'cast',.005)
            drum((x,y,.939),.052,.013,'chrome',n=20)
    for j in range(4):
        x=(j-1.5)*.153
        box((x,-.318,.815),(.016,.016,.065),'iron',.005)
        box((x,-.326,.838),(.004,.003,.014),'bone',.001)
def oven_grip():
    for s in [-1,1]:
        rod((s*.287,-.384,.619),(s*.287,-.301,.619),.021,'chrome')
    # Towel over handle, placket woven along the edge
    def towel(u,v):
        return .07+.215*u,-.393+.007*sin(20*u+4*v)+.023*cos(v*10)*v*v,.634-.288*v+.004*sin(u*14)
    grid(24,22,towel,'lace',rev=True)
    for j in [19,20]:tube([towel(i/30,j/22) for i in range(31)],.002,'red',5)

def leftovers():
    with group('st_at_sink',(2.2,9.62,.912)):
        # Old pump bottle and yellow dish sponge, away from the window's sight line.
        with at((-.531,.077,0),-.32):
            lathe((0,0,0),[(0,.031),(.007,.036),(.13,.036),(.148,.028),(.154,.015),(.164,.015)],'teal',24,scale=(1.15,.81))
            drum((0,0,.169),.018,.023,'bone',n=18)
            drum((0,0,.191),.007,.023,'bone',n=14)
            box((.021,0,.206),(.074,.017,.012),'bone',.005)
        box((-.489,-.177,.009),(.134,.083,.022),'yellow',.01,.215)
        box((-.489,-.177,.022),(.134,.083,.006),'pine',.003,.215)
        for j in range(3):ball((-.43+j*.044,-.117+.02*sin(j),.001),(.021,.014,.002),'water_wet',n=10)
        for i in range(4):
            x=1.025+.18*sin(14*i);y=-.154-.063*cos(14*i)
            with at((x,y,.001),2.39*i):
                ball((0,0,.001),(.057,.018,.004),'leaves',(.013,.036,.013),n=10)
                rod((-.033,0,.001),(.012,0,.004),.001,'bronze',6)
    with group('st_bread_plate',(2.353,6.797,.758),-.196):
        lathe((0,0,0),[(0,.001),(0,.069),(.013,.089),(.022,.107),(.024,.104),(.011,.069),(.007,.001)],'bone',32)
        hoop((0,0,.021),.099,.0019,'teal',n=32)
        with at((.017,-.052,.0161),(-pi/2,0,.093)):
            bread_slice(.803,.0058,2)
        box((.006,.013,.0264),(.038,.026,.0086),'yellow',.004,-.052)
        for j in range(18):
            x=random.uniform(-.069,-.04);y=random.uniform(-.052,.047)
            ball((x,y,.013),(.004,.006,.003),'sponge',n=6)
        with at((.145,.021,0),.094):
            box((0,-.059,.006),(.016,.102,.012),'walnut',.005)
            box((.003,.043,.006),(.018,.103,.004),'chrome',.002)
            for y in [-.037,-.092]:drum((0,y,.013),.002,.001,'chrome',n=8)
    with group('st_drainer',(1.046,9.586,.911)):
        scan('ceramic_vase_02','ceramic_vase_02','vase',(0,0,0),.388,.631)
        for j in range(6):
            h=.244+.04*sin(.86*j)
            v=(.058*sin(j*3.31),.086*cos(5*j),h)
            rod((0,0,.105),v,.008,'honey' if j%2 else 'chrome',7)
            ball(v,(.038,.017,.054),'honey' if j%2 else 'chrome',(.076,-.12,.6*j),10)

