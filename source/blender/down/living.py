"""South window, protected chintz, Nana's chair and the mantel."""
def spower(a,c):return copysign(abs(a)**c,a)
def puff(p,size,k,seed,tilt=0,dip=0,wrinkle=0,pipe=True):
    rx,ry,rz=[i/2 for i in size]
    with at(p,(tilt,0,0)):
        def point(u,v):
            t=tau*u;phi=(v-.5)*(pi-.00000002)
            a=spower(cos(t),.48);b=spower(sin(t),.48)
            x=rx*a*spower(cos(phi),.45);y=ry*b*spower(cos(phi),.46);z=rz*spower(sin(phi),.47)
            z+=.004*sin(16*x+seed+2*y)*cos(9*y+seed)
            if dip:z-=dip*max(0,sin(phi))**.4*exp(-((x/rx)**2*2.4+(y/ry)**2*1.42))
            if wrinkle:y+=wrinkle*max(0,-b)**.4*(.009*cos(x*65+z*18)*exp(-((z/rz+.61)*4)**2)+.016*exp(-((z/rz+.53)*14)**2)+.013*exp(-((x/rx)**2*2+(.33+z/rz)**2*3)))
            return x,y,z
        fabric(32,16,point,k,seed)
        if k=='leather' and seed in (4,6,19):
            width=.17 if seed==19 else .28
            def worn(u,v):
                x,y,z=point(.75+(u-.5)*width,.538+.307*v)
                return x,y-.002,z+.0019
            grid(14,8,worn,'scuff_decal')
            if seed in (4,6):
                def rest(u,v):
                    a=.505+.49*u
                    return Vector(point(a,.68+.309*v))+Vector((0,-.0014,.0022))
                grid(24,12,rest,'arm_decal')
        if pipe:
            for t in [.21,.79]:tube([point(i/46,t) for i in range(47)],.0034,k,6)
def upholstery(couch,w,d,h,k):
    for s in [-1,1]:
        for t in [-1,1]:turning(s*(w*.5-.116),t*(d*.5-.112),-.001,.153,'walnut',.037)
    box((0,0,.193),(w-.082,d-.035,.217),k,.058,q=5)
    if couch:
        for i in range(3):
            x=(i-1)*.549
            puff((x,-.092,.366),(.568,.718,.182),k,i+2,.009*(i-1),.012+.006*i)
            puff((x,.282,.589),(.587,.279,.511),k,i+7,-.128+.01*i,0,.5)
        for s in [-1,1]:
            puff((s*.918,-.02,.438),(.251,.847,.364),k,5+s)
            puff((s*.929,-.021,.563),(.259,.83,.179),k,3+s,pipe=False)
        with group('st_cover'):
            # One heat-sealed vinyl pocket per cushion. The seam follows the same
            # perimeter as the underlying chintz, including the elbows and seat dip.
            box((0,0,.193),(w-.057,d-.013,.235),'plastic',.063,q=5)
            for i in range(3):
                x=(i-1)*.549
                vinyl((x,-.092,.366),(.568,.718,.182),i+2,.009*(i-1),.012+.006*i)
                vinyl((x,.282,.589),(.587,.279,.511),i+7,-.128+.01*i,0,.5)
            for s in [-1,1]:
                vinyl((s*.918,-.02,.438),(.251,.847,.364),5+s)
                vinyl((s*.929,-.021,.563),(.259,.83,.179),3+s)
            def skirt(u,v):
                x=(u-.5)*(w-.018)
                t=2*u-1
                sag=.014*(1-v)**2+.008*sin(u*21+4*v)*cos(6*v)
                crease=.022*exp(-((abs(t)-.87+.16*v)/.03)**2)
                return x,-.477-sag-crease-.005*sin(68*u+v*2)-.003*cos(143*u+v*3),.035+v*.261+.006*sin(42*u+v)
            grid(112,7,skirt,'plastic',uvfn=lambda u,v:(u*4,v*.41))
            for v in [.04,.96]:tube([skirt(i/115,v) for i in range(116)],.0027,'plastic',5)
            tube([skirt(i/112,.034) for i in range(113)],.00117,'cream',3)
            for u in [.004,.116,.38,.62,.884,.996]:
                tube([skirt(u,j/13) for j in range(14)],.0021,'plastic',4)
            # Each side panel tucked around the arm rail.
            for s in [-1,1]:
                def end_panel(u,v):
                    r=1.046+.006*sin(35*u+3*v)+(.021+.008*cos(8*u))*(1-v)**2
                    return s*r,-.489+u*.911+.011*sin(v*4),.036+.401*v+.004*sin(24*u+v)+.007*cos(10*u)
                grid(31,8,end_panel,'plastic',rev=s<0)
                tube([end_panel(j/31,.021) for j in range(32)],.00167,'cream',3)
                tube([end_panel(.005,j/13) for j in range(14)],.00153,'cream',3)
        scan('throw_pillows_01','throw_pillows_01_pillow02','throw',(.521,-.049,.422),(.95,.12,.18),.73)
    else:
        puff((0,.292,.658),(.769,.27,.688),'leather',3,-.133,0,1.48)
        puff((0,.172,.859),(.745,.233,.305),'leather',11,-.102,0,1.62)
        puff((0,-.365,.231),(.573,.155,.285),'leather',2,.067,0,1.7)
        for s in [-1,1]:
            puff((s*.339,-.006,.387),(.173,.793,.421),'leather',2+s)
            puff((s*.335,-.041,.586),(.194,.741,.164),'leather',5+s,.035)
            for i in range(3):ball((.312*s,-.366,.35+.041*i),(.012,.013,.012),'bronze',n=8)
        for i in range(-1,2):ball((.15*i,.067,.81),(.024,.016,.024),'leather')
        rod((.434,0,.212),(.441,-.128,.334),.023,'iron',10)
        ball((.44,-.131,.336),(.049,.084,.037),'walnut',(.32,0,0))
        with group('dy_recliner_seat',(0,-.111,.283)):
            puff((0,0,.103),(.569,.649,.202),'leather',19,.003,.053,1.08)
            lap_rug()
        with group('dy_recliner_blanket'):
            segs=[(.072,.545),(.078,.619),(.063,.68),(.042,.767),(.042,.846),(.048,.943),(.076,1.002),(.107,1.025),(.174,1.037),(.253,1.034),(.336,1.029),(.387,1.014),(.428,.978),(.459,.873),(.463,.695)]
            def blanket(u,v):
                b=v*(len(segs)-1);i=min(len(segs)-2,int(b));f=b-i
                y,z=[segs[i][j]*(1-f)+segs[i+1][j]*f for j in [0,1]]
                x=.079+(u-.5)*.488+.024*cos(5*v)
                t=.01*sin(5*pi*u+5*v)+.006*cos(27*u-4*v)
                return x,y-t*.78-.017,z+.007*sin(5*u+3*v)+t*.46
            grid(31,28,blanket,'blanket')
            for s in [0,1]:
                tube([blanket(s,j/46) for j in range(47)],.004,'leather',5)
                tube([blanket(j/46,s) for j in range(47)],.004,'leather',5)
            for j in range(33):
                x,y,z=blanket(j/33,0)
                tube([(x,y,z),(x+.004,y-.011,z-.013),(x+.006,y-.011,z-random.uniform(.026,.046))],.0023,'leather',5)
def television():
    with group('la_tv_1',(-.072,-.347,.72)):
        def screen(u,v):
            x=2*u-1;z=2*v-1
            return .258*x*(1-.076*z**4),.019*(x*x+z*z),.222*z*(1-.071*x**4)
        grid(34,27,screen,'screen')
    with at((-.072,-.347,.72)):
        for s in [0,1]:
            tube([screen(j/42,s) for j in range(43)],.0038,'iron',6)
            tube([screen(s,j/42) for j in range(43)],.0038,'iron',6)
    for i in range(2):
        z=.89-i*.105
        hoop((.30,-.324,z),.039,.003,'chrome',(pi/2,0,0),24)
        box((.30,-.329,z),(.013,.016,.064),'iron',.005,(0,.17-i*1.47,0))
        for j in range(12):
            a=tau*j/12
            ball((.30+.032*cos(a),-.327,z+.032*sin(a)),(.003,.002,.003),'bone',n=6)
    for j in range(20):box((-.353+j*.037,-.281,.244),(.013,.012,.269),'ebony',.002)
    for s in [-1,1]:box((.363*s,-.291,.697),(.026,.029,.572),'honey',.004)
    box((0,0,1.034),(.824,.562,.032),'honey',.009)
    tube(bez([(.212,.249,.228),(.752,.286,.006),(.989,.318,.035),(1.213,.325,.025)]),.005,'ink')
def sweets():
    # pressed glass scallops and wrinkled twists, half peppermints, half golden butterscotch
    lathe((0,0,0),[(0,.001),(0,.053),(.009,.061),(.016,.058),(.025,.037),(.036,.054),(.055,.084),(.083,.104),(.106,.109),(.11,.107),(.11,.103),(.09,.101),(.06,.079),(.043,.051),(.042,.001)],'pressed_glass',60,flute=.042)
    for j in range(30):
        with at(r=tau*j/30):
            tube([(.054,0,.041),(.079,0,.053),(.101,0,.08),(.108,0,.108)],.0023,'pressed_glass',5)
    hoop((0,0,.107),.108,.003,'pressed_glass',n=60)
    candies()
def angel(i,p):
    with group('dy_angel'+str(i),p,-pi/2+random.uniform(-.37,.225)):
        h=.09+.014*sin(3.1*i)
        drum((0,0,.006),.044,.012,'bone',n=22,b=.004)
        lathe((0,0,.01),[(0,.042),(.013,.039),(h*.56,.018),(h*.88,.021),(h,.01)],'bone',36,flute=.094)
        ball((0,-.005,h+.029),(.045,.042,.047),'bone',(0,.21*sin(i),0))
        ball((0,.002,h+.038),(.046,.041,.037),'honey')
        hoop((0,.003,h+.062),.024,.002,'gold',(0,.26,0),22)
        for s in [-1,1]:
            ball((s*.011,-.024,h+.029),(.0027,.0027,.0027),'ebony',n=8)
            for j in range(4):
                ball((s*(.022+.009*j),.021,h-.013+.006*j),(.019,.013,.087-j*.009),'bone',(0,s*.61,0),10)
            rod((s*.014,0,h),(.005*s,-.029,h*.83),.013,'bone')
            ball((s*.014,.011,h+.023),(.016,.017,.019),'honey',n=10)
def china():
    with group('st_china',(4.357,1.991,0),-pi/2):
        box((0,.146,1.026),(.807,.062,1.97),'ebony',.009)
        for s in [-1,1]:
            box((s*.382,0,1.016),(.048,.346,1.93),'walnut',.007)
            box((s*.191,-.162,.381),(.377,.042,.571),'walnut',.005)
            rimbox((s*.191,-.187,.381),.29,.491,.022,'honey')
            ball((s*.057,-.203,.533),(.027,.026,.027),'bronze')
            box((s*.366,-.171,1.342),(.032,.042,1.218),'walnut')
            box((s*.017,-.171,1.342),(.029,.042,1.218),'walnut')
            printface((s*.193,-.173,1.342),.311,1.21,'glass')
        for z in [.046,.692,1.963,2.012]:box((0,0,z),(.837,.379,.069),'walnut',.009)
        for j in range(3):
            z=.764+.37*j
            box((0,0,z),(.764,.312,.019),'walnut')
            for i in range(4):
                x=(i-1.5)*.162
                idx=i+4*j
                rad=[.068,.076,.079,.071,.078,.068,.074,.077,.064,.069,.08,.069][idx]
                mat=['bone','cream','teal','bone','paper','bone','red','cream','teal','bone','cream','bone'][idx]
                trim=['teal','bronze','gold','red','gold','pine','bone','teal','bone','red','gold','pine'][idx]
                with at((x+.006*sin(idx*4),.051,z+rad+.011),(pi/2-.225-.042*sin(idx),0,0)):
                    lathe((0,0,0),[(0,.0007),(0,rad*.6),(.016,rad),(.018,rad*.996),(.012,rad*.72),(.006,rad*.59),(.006,.001)],mat,32)
                    hoop((0,0,.017),rad*.914,.0016,trim,n=27)
                    if idx%3:hoop((0,0,.009),rad*.627,.0018,trim,n=23)
                    if idx%4!=1:
                        for m in range(5+idx%4):
                            t=m*tau/(5+idx%4)
                            ball((.014*cos(t),.014*sin(t),.007),(.022,.011,.003),trim,t,7)
                    else:drum((0,0,.007),.023,.002,'gold',n=14)
                if j==0 or idx in [5,7,8]:
                    with at((x+.012*cos(3*idx),-.064,z+.009),idx*.78):
                        lathe((0,0,0),[(0,.021),(.006,.031),(.045,.042),(.057,.046),(.059,.042),(.009,.027)],'bone' if idx%2 else 'cream',20)
                        hoop((0,0,.054),.045,.0017,trim,n=24)
                        hoop((.046,0,.036),.014,.0034,'gold',(pi/2,0,0),14)
    for i in range(5):angel(i+1,(4.267,1.991+(i-2)*.14,1.143))
def mantel_details():
    for s in [-1,1]:
        for j in range(-3,4):
            box((s*.586+j*.018,-.211,.643),(.009,.011,.833),'bone',.004)
        medallion((.588*s,-.215,1.083),.061,'walnut')
        for z in [.125,.181,.979,1.022,1.18]:box((.59*s,-.178,z),(.214,.113,.039),'walnut',.005)
    for z in [1.168,1.201,1.235]:box((0,-.219,z),(1.491,.044,.026),'walnut',.006)
    for j in range(7):
        for i in range(4):
            box(((i-1.5)*.224,-.177,.133+j*.085),(.22,.047,.08),'iron' if i%2 else 'cast',.005)
    for i in range(5):
        rod((-.366,-.214,.114+.021*i),(.334,-.205,.149+.031*i),.048,'ebony',11)
    scan('ceramic_vase_02','ceramic_vase_02','vase',(.524,-.281,1.25),-.148,.67)
    bouquet()
def living_detail():
    drape('living_s');drape('living_w')
    china()
    wallart()
    keepsakes()
    reach()
    with group('st_footrug',(2.333,2.646,0),.012):
        box((0,0,.004),(2.572,1.865,.008),'ebony')
        quad([(-1.285,-.932,.009),(1.285,-.932,.009),(1.285,.932,.009),(-1.285,.932,.009)],'frontmat')
    with group('st_newspaper',(2.326,2.384,.422)):
        newspaper()
        with at((.041,.014,.002)):
            grid(15,15,lambda u,v:((u-.5)*.353,(v-.5)*.353,.0005*cos(24*u+17*v)+.00046*sin(27*v)),'doily_cut')
            sweets()
        wrapper_empty()
        with at((-.24,-.187,.0005),.238):
            quad([(-.059,-.059,0),(.059,-.059,0),(.059,.059,0),(-.059,.059,0)],'ring_decal')
        for i in range(3):
            with at((.424,.047,.009+i*.017),-.156+.12*i):
                box((0,0,0),(.256,.184,.016),'paper',.003)
                box((0,0,.008),(.257,.184,.002),['teal','red','navy'][i],.0007)
                if i==2:quad([(-.124,-.088,.01),(.124,-.088,.01),(.124,.088,.01),(-.124,.088,.01)],'guide')
        with at((.321,-.177,.017),.159):
            box((0,0,0),(.152,.052,.032),'iron',.012)
            for j in range(6):
                for i in range(3):box((-.054+.02*j,.013*(i-1),.017),(.014,.009,.004),'red' if j==0 else 'cast',.001)
    with group('st_side_lamp',(2.892,4.807,.563)):
        lathe((0,0,0),[(0,.089),(.019,.091),(.023,.079),(.051,.037),(.112,.058),(.221,.068),(.294,.022),(.302,.035),(.346,.019)],'bronze',30)
        lightshade((0,0,.442),.171,.24,True)
        with group('la_lamps_4',(0,0,.442)):ball((0,0,0),(.054,.054,.063),'bulb')
        tube(bez([(0,.067,.018),(.011,.217,.041),(.052,.297,-.315),(.008,.254,-.554)]),.003,'ink')

def wallart():
    with group('st_paintings'):
        for p,a,w,h,k in [((1.718,5.068,1.748),0,.875,.617,'alps'),((4.532,4.622,1.61),-pi/2,.331,.487,'lily')]:
            with at(p,a),at(r=(0,.018 if k=='alps' else -.022,0)):
                box((0,.013,0),(w+.09,.026,h+.09),'ebony',.005)
                frame(w+.03,h+.03,.041,.051,'walnut')
                frame(w,h,.015,.028,'gold',-.009)
                frame(w+.081,h+.081,.009,.011,'bronze',-.032)
                printface((0,-.002,0),w,h,k)
                if k=='lily':printface((0,-.005,0),w,h,'glass')
        for i in range(3):
            x=3.194+i*.319;z=1.68+.159*sin(pi*i*.5)
            drum((x,5.071,z),.118,.033,'bone',(pi/2,0,0),36,.007)
            for rad,thick in [(.086,.003),(.101,.002),(.111,.002)]:
                hoop((x,5.051,z),rad,thick,'bronze' if i==1 else 'teal',(pi/2,0,0),34)
            medallion((x,5.049,z),.067,'teal' if i==1 else 'bronze',8+i)
    # Small things untouched since the afternoon.
    with group('st_last_cup',(2.911,4.469,.563),-.266):
        lathe((0,0,0),[(0,.001),(0,.053),(.012,.069),(.018,.075),(.021,.074),(.009,.038),(.009,.001)],'bone',32)
        lathe((0,0,.009),[(0,.021),(.005,.024),(.016,.031),(.046,.042),(.066,.046),(.068,.043),(.015,.027),(.006,.001)],'bone',32)
        hoop((0,0,.076),.045,.0016,'gold',n=32)
        hoop((.045,0,.049),.019,.005,'bone',(pi/2,0,0),22)
        drum((0,0,.046),.034,.002,'ebony',n=32)
        quad([(-.289,.009,.0005),(-.185,.009,.0005),(-.185,.113,.0005),(-.289,.113,.0005)],'ring_decal')
        with at((.028,-.098,.0035),.043):
            for y in [-.0035,.0035]:
                rod((-.051,y,.001),(.075,y,.002),.003,'chrome',8)
            ball((-.065,0,.0027),(.039,.024,.011),'chrome',n=12)
            ball((.073,0,.002),(.032,.009,.004),'chrome',n=8)
def candies():
    # Small dense pile. Alternate half a turn so a clear wrapper always catches the rim light.
    for level,rad,count in [(0,.032,4),(1,.051,6),(2,.067,10),(3,.065,9),(4,.031,4)]:
        for j in range(count+int(level<4)):
            a=tau*j/count+.65*level+.07*sin(14*j);r=rad if j<count else .002
            with at((r*cos(a),r*sin(a),.052+.0157*level+.002*cos(4*a)),(random.uniform(-.33,.33),random.uniform(-.43,.43),a+.78+random.uniform(-.34,.34))):
                mint=(j+level)%3!=0
                if mint:
                    # spiral stripes are laid flush on the sugar
                    for l in range(12):
                        def point(u,v):
                            p=(v-.5)*(pi-.03);t=(l+u)*tau/12+.29*sin(2*p)
                            return .016*cos(t)*cos(p)**.57,.016*sin(t)*cos(p)**.57,.0087*spower(sin(p),.8)
                        grid(2 if level>=3 else 1,5,point,'red' if l%2 else 'bone')
                else:ball((0,0,0),(.029,.027,.019),'amber',n=12)
                if level>1 or j<3:wrap_mint()
                for s in [-1,1]:
                    def end(u,v):
                        a=tau*u+2.68*v
                        w=.012-.010*sin(pi*v)+.002*sin(5*a+v*14)
                        return s*(.012+.021*v+.0013*sin(5*a)),w*sin(a),w*.64*cos(a)
                    grid(8,4,end,'cellophane_plastic',True,s>0)

