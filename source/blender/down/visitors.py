"""Objects left in the kitchen on the 26th."""
def slip(p,w,h,rect,r=0):
    l,t,R,b=rect
    with at(p,r):
        quad([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],'parcel',[(x/2048,1-y/2048) for x,y in [(l,b),(R,b),(R,t),(l,t)]])
def receiver():
    # Convex grip with a gently hollow back, then the two bell-shaped transitions.
    def grip(u,v):
        z=(v-.5)*.233;f=abs(2*v-1)
        a=u*tau
        width=.0182+.0011*f+.0051*f**5-.004*f**17
        y=-.043+.017*f**2+.009*f**12
        return width*spower(cos(a),.46),y+(.0123+.0054*f**3-.0033*f**14)*spower(sin(a),.53),z
    grid(24,28,grip,'butter',True)
    for end in [0,1]:
        center=Vector((0,-.013,.116*(2*end-1)))
        grid(24,1,lambda u,v:Vector(grip(u,end)).lerp(center,.999*v),'butter',True,end==0)
    for s in [-1,1]:
        with at((0,0,s*.109),(s*.09,0,0)):
            # Cap faces the wall. The bottom of the bell flows back into the handle.
            lathe((0,0,0),[(-.039,.0003),(-.038,.015),(-.034,.021),(-.027,.025),(-.018,.028),(-.009,.031),(-.004,.035),(.003,.037),(.011,.038),(.013,.037)],'yellow',42,(-pi/2,0,0))
            drum((0,.0138,0),.037,.0019,'bronze',(-pi/2,0,0),42)
            lathe((0,0,0),[(.014,.035),(.015,.038),(.018,.0385),(.029,.0378),(.033,.036),(.035,.033),(.034,.026),(.033,.02),(.031,.0001)],'yellow',44,(-pi/2,0,0))
            for count,R in [(1,0),(6,.008),(12,.016),(18,.024)]:
                for j in range(count):
                    ang=tau*j/count
                    drum((R*cos(ang),.0326+R*.067,R*sin(ang)),.00182,.00068,'shadow',(pi/2,0,0),8,.00012)
            if s<0:
                for j in range(4):drum((0,.002,-.037-.0028*j),.007-.00045*j,.0023,'yellow',n=12)
def telephone():
    box((0,.017,0),(.19,.055,.304),'iron',.012,q=3)
    box((-.002,-.011,0),(.204,.071,.317),'yellow',.021,q=6)
    box((-.002,-.041,0),(.185,.018,.294),'yellow',.008,q=4)
    # Polished cradle fork, metal hook and rubber bump stops.
    box((-.065,-.054,.091),(.095,.018,.058),'chrome',.007)
    for side in [-1,1]:
        with at((-.067+side*.039,-.069,.098)):
            box((0,0,0),(.008,.044,.027),'chrome',.003,(.126,0,-side*.205))
            box((-side*.003,-.021,-.001),(.013,.008,.024),'chrome',.002)
            box((-side*.005,-.009,.009),(.004,.021,.008),'iron',.002)
    box((-.066,-.056,-.108),(.076,.017,.067),'yellow',.008)
    with group('dy_receiver',(-.067,-.09,0)):receiver()
    with group('dy_phone_cord',(-.066,-.089,-.147)):handset_cord()
    box((.039,-.052,-.001),(.089,.012,.117),'chrome',.005)
    box((.039,-.058,-.001),(.084,.003,.111),'iron',.001)
    for i in range(12):
        x=i%3;y=i//3
        with at((.012+.0268*x,-.064,.0395-.0268*y)):
            box((0,0,0),(.022,.016,.022),'bone',.0032,q=3)
            label((0,-.00815,0),.019,.019,(84*x+2,84*y+2,84*x+82,84*y+82))
    box((.039,-.051,-.092),(.082,.008,.023),'bronze',.003)
    slip((.039,-.05515,-.092),.078,.017,(5,231,973,384))
    box((.039,-.0556,-.092),(.079,.0006,.018),'glass',.00029)
    for j in range(5):box((.039,-.0504,.089+j*.005),(.051-.002*j,.0016,.00197),'shadow',.00075)
    drum((.072,-.036,-.155),.009,.015,'yellow',n=16)
    tube(bez([(-.015,-.028,-.155),(-.119,-.054,-.294),(.104,-.045,-.246),(.071,-.066,-.336)]),.003,'cream')
    box((.017,-.11,-.395),(.372,.289,.036),'walnut',.008,q=3)
    for side in [-1,1]:
        rod((side*.122,-.227,-.411),(side*.122,.02,-.596),.018,'bronze')
        box((side*.122,.019,-.506),(.025,.012,.20),'bronze',.004)
    with group('ac_machine',(0,-.142,-.325)):
        for x in [-.102,.102]:
            for y in [-.071,.072]:drum((x,y,-.047),.011,.011,'iron',n=10)
        box((0,0,-.023),(.269,.186,.041),'cream',.009,q=4)
        box((0,0,-.003),(.267,.186,.003),'iron',.001)
        box((0,.001,.02),(.266,.184,.044),'cream',.007,q=4)
        box((0,-.088,.018),(.246,.012,.039),'iron',.004)
        # Grille with a small horizontal bright trim, protected counter window.
        for j in range(6):
            box((-.058,-.094,.004+j*.0057),(.113,.002,.0024),'shadow',.0009)
        box((.067,-.094,.018),(.067,.004,.037),'shadow',.0018)
        box((.067,-.0968,.018),(.064,.001,.033),'smoke_glass',.00045)
        with group('la_machine_led_1',(.073,-.0975,.017)):
            for dz in [-.0065,.0065]:box((0,0,dz),(.0038,.0013,.0119),'ruby',.00053)
            box((-.003,0,.0105),(.007,.0013,.0032),'ruby',.00057,(0,-.68,0))
        label((.066,-.055,.0423),.077,.015,(1,470,251,508),(-pi/2,0,0))
        slip((-.023,.078,.0426),.181,.013,(2,106,972,122+101),(-pi/2,0,0))
        # The cassette behind the smoked lid, counter-rotating spindles and leader.
        box((-.034,.023,.044),(.169,.087,.006),'iron',.0028)
        box((-.034,.023,.047),(.117,.057,.002),'shadow',.00094)
        for i in [-1,1]:
            x=-.034+i*.028
            drum((x,.021,.0487),.018-i*.004,.0019,'bronze',n=26)
            drum((x,.021,.0498),.011,.0013,'cream',n=24)
            drum((x,.021,.0507),.006,.0009,'iron',n=12)
            for j in range(6):
                box((x+.005*cos(j*pi/3),.021+.005*sin(j*pi/3),.0511),(.003,.002,.001),'bone',.0003,j*pi/3,1)
        box((-.034,.023,.0525),(.15,.072,.0022),'smoke_glass',.001)
        for i in range(4):
            with at((-.099+.034*i,-.053,.0435)):
                box((0,0,0),(.033,.04,.003),'ink',.001)
                box((0,0,.0038),(.030,.036,.009),'red' if i==1 else 'cast',.003)
                slip((0,0,.0086),.025,.011,(244*i+2,3,244*i+242,101),(-pi/2,0,0))
        for i in range(11):
            box((.089,.006+.0047*i,.0422),(.048,.002,.001),'shadow',.00045)
        for j in range(2):
            drum((.077+j*.024,-.012,.045),.009,.007,'teal' if j else 'red',n=18)
        for i in [-1,1]:
            rod((i*.132,.011,0),(i*.138,.011,0),.022,'cast',16)

def parcel_dish(p,a,idx):
    with at(p,a):
        box((0,0,.032),(.294,.177,.064),'bone' if idx==0 else 'teal',.022,q=4)
        for s in [-1,1]:box((s*.151,0,.055),(.042,.072,.015),'bone',.007)
        def foil(u,v):
            x=u-.5;y=v-.5
            cr=.0016*(sin(u*46+v*24+cos(14*v))+cos(u*31-v*47+sin(25*u))+1.13*sin(v*81+u*65+sin(u*12+v*46)))
            edge=max(abs(x),abs(y))*2
            return x*.31+cr*.4,y*.19+cr*.4,.072+.014*(1-edge)+cr*(.34+edge)
        grid(33,21,foil,'foil')
        for j in range(4):
            def rim(u,v):
                x,y,z=foil(*[(u,0),(1,u),(1-u,1),(0,1-u)][j])
                return x*(1+.024*v*sin(u*53)),y*(1+.023*v*cos(u*62)),z-v*(.027+.004*sin(29*u))
            grid(24,4,rim,'foil',rev=True)
        grid(19,6,lambda u,v:Vector(foil(.253+.49*u,.43+.217*v-.103*u))+Vector((0,0,.0028)),'parcel',uvfn=lambda u,v:(.007+.33*u,1-(1003+idx*148-v*136)/2048))
def cup(p,a,k,up=1):
    with at(p,a),at((0,0,.092 if up<0 else 0), (0,pi if up<0 else 0,0)):
        lathe((0,0,0),[(0,.001),(0,.029),(.008,.035),(.029,.039),(.091,.042),(.092,.039),(.015,.033),(.009,.001)],k,28)
        hoop((0,0,.083),.0418,.0019,'teal' if k=='bone' else 'cream',n=26)
        tube([(.036+.027*sin(pi*i/18),0,.046+.03*cos(pi*i/18)) for i in range(19)],.0056,k,7)
        if up==1:drum((0,0,.043),.035,.001,'water_wet',n=22)
def cake():
    drum((0,0,.008),.151,.015,'teal',n=40,b=.004)
    hoop((0,0,.016),.144,.003,'chrome',n=40)
    for i in range(3):
        drum((0,0,.035+.036*i),.108,.034,'sponge',n=36,b=.004)
        drum((0,0,.054+.036*i),.109,.009,'bone',n=36,b=.004)
    for i in range(27):
        a=i*tau/27
        ball((.097*cos(a),.097*sin(a),.133),(.025,.023,.019),'bone',n=8)
        if not i%3:ball((.083*cos(a),.083*sin(a),.141),(.024,.024,.024),'red',n=10)
    lathe((0,0,0),[(.016,.135),(.022,.138),(.027,.134),(.116,.133),(.139,.131),(.158,.121),(.173,.103),(.187,.063),(.19,.001)],'clear_glass',48)
    for r,z in [(.136,.02),(.131,.142),(.039,.189)]:hoop((0,0,z),r,.0022,'chrome',n=40)
    lathe((0,0,.187),[(0,.027),(.009,.011),(.016,.01),(.029,.023),(.036,.021),(.041,.001)],'chrome',24)
def bunch():
    # Paper cone, tissue, rubber band, individual folded petals and foliage
    jar((0,0,0),.069,.178,'teal')
    for j in range(2):
        def wrapper(u,v):
            a=tau*u
            r=.058+.107*v**2+.009*sin(a*13+j*5)*v-.008*sin(pi*v)+.005*j
            z=.081+.292*v+(.035*cos(4*a+2*j)+.009*sin(a*8))*v**3-.026*j
            return r*cos(a),r*sin(a),z
        grid(56,10,wrapper,'paper' if j else 'cranberry',True)
    hoop((0,0,.121),.064,.004,'red',n=32)
    for i in range(23):
        ang=i*2.4;r=.106*sqrt(i/23);x=r*cos(ang);y=r*sin(ang)
        z=.528-.113*(i/23)+.033*sin(2.238*i)
        rod((.28*x,.28*y,.154),(x,y,z),.005,'pine',6)
        with at((x,y,z),(.593*sin(ang),-.48*cos(ang),ang)):
            for j in range(7):
                with at(r=tau*j/7):
                    col=['bone','red','paper','red','yellow'][i%5]
                grid(4,6,lambda u,v:(.037*v,.038*(u-.5)*sin(pi*v)**.53+.001*u,.007+.017*v*v+.015*(u-.5)**2-.009*sin(v*pi)),col)
                ball((.012,.002,.014),(.028,.019,.022),col,(0,-.471,.172),8)
            ball((0,0,.009),(.026,.026,.025),'yellow',n=8)
        if i>8:
            with at((x*.57,y*.57,z-.12),ang):
                grid(5,7,lambda u,v:(v*.127,(u-.5)*(.002+.047*sin(v*pi)),.05*sin(v*pi)+.013*abs(u-.5)-.026*v),'pine')
def bread_slice(scale=1.,thickness=.012,seed=0):
    # A pan loaf narrows just below the puffy top. Thin crust surrounds
    # a recessed porous face. The crumb side faces out along negative Y.
    outline=[(-.049,0),(.049,0),(.054,.003),(.056,.01),(.057,.082),(.059,.085),(.063,.09),(.064,.096),(.061,.104),(.055,.11),(.044,.115),(.021,.119),(-.006,.120),(-.031,.118),(-.049,.114),(-.059,.107),(-.064,.098),(-.063,.091),(-.057,.083),(-.055,.009),(-.053,.003)]
    n=len(outline)
    outline=[(x*scale*(1+.016*sin(i*4.3+seed)),z*scale*(1+.011*cos(i*2+seed))) for i,(x,z) in enumerate(outline)]
    outer=[(x,y,z) for y in [-thickness,thickness] for x,z in outline]
    emit(outer,[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],'sponge',True)
    for s in [-1,1]:
        inner=[(x*.933,s*(thickness+.00043),z*.935+.0038*scale) for x,z in outline]
        verts=[(x,s*thickness,z) for x,z in outline]+inner
        rim=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        center=[(n,i,(i+1)%n) for i in range(n)]
        if s>0:
            rim=[p[::-1] for p in rim];center=[p[::-1] for p in center]
        emit(verts,rim,'sponge')
        inside=inner+[(0,s*(thickness+.00043),.058*scale)]
        uv=[(inside[j][0]*7+.5,inside[j][2]*7+.06) for f in center for j in f]
        emit(inside,center,'crumb',False,uv)
def loaf():
    for i in range(15):
        with at((.0016*sin(i*3),-.12+.0152*i,.002),(.079-.0061*i,.009*sin(i),.017*sin(i+2))):
            bread_slice(1+.015*cos(i),.0074,i)
    def sack(t,v):
        a=t*tau; m=1-.89*exp(-((v-.822)/.081)**2)
        cr=.0012*sin(a*13+v*21)+.0014*cos(7*a-v*16)+max(0,v-.69)*.016*sin(9*a+v*24)
        return (.073*m+cr)*spower(cos(a),.61),-.14+.34*v,.068+(.067*m+cr)*spower(sin(a),.59)-.028*max(0,v-.75)
    grid(36,18,sack,'bag_plastic',True,True)
    # Two factory folds on the heel. Thin film catches only along these creases.
    def end(u,v):
        x,y,z=sack(u,0)
        return x*(1-v),y-.008*sin(v*pi)-.0027*sin(4*tau*u)*sin(v*pi),z*(1-v)+(.066+.013*sin(tau*u))*v
    grid(36,5,end,'bag_plastic',True)
    for s in [-1,1]:
        def fold(u,v):
            return (u-.5)*.137,-.141-sin(u*pi)*.011-v*.001,.066+s*(.008+abs(u-.5)*.079)*(1-v)+.004*v
        grid(9,3,fold,'bag_plastic',rev=s>0)
        tube([fold(i/10,0) for i in range(11)],.001,'bag_plastic',4)
    for t in [.489,.012]:
        tube([sack(t,i/25) for i in range(26)],.00094,'bag_plastic',3)
    tube([fold(i/10,1) for i in range(11)],.00135,'cream',4)
    for j in range(5):
        t=.094*j+.07
        tube([sack(t+.003*sin(i*3),.855+i*.0145) for i in range(11)],.001,'bag_plastic',4)
    for b in [.062,.41,.45,.66]:
        grid(36,1,lambda u,v:Vector(sack(u,b+v*.024))+Vector((cos(u*tau)*.0014,0,sin(u*tau)*.0014)),'red' if b<.42 else 'bone',True,True)
    hoop((0,.139,.061),.012,.003,'red',(pi/2,0,0),14)
    grid(17,7,lambda u,v:Vector(sack(acos(.91*spower(2*u-1,1/.61))/tau,v*.294+.103))+Vector((0,0,.0022)),'parcel',uvfn=lambda u,v:(.47*u+.002,1-(1634-325*v)/2048))
def visitors():
    with group('st_supper',(2.25,7.1,.758)):
        parcel_dish((.023,.347,0),-.085,0)
        with at((-.485,.195,0),-.21):cake()
        with at((.532,.291,0),.232):bunch()
        with at((-.546,-.291,0),-.33):loaf()
        cup((.591,-.041,0),.902,'bone')
        # Cards and mail, corners lifting where the fold bears on the cloth
        for j in range(3):
            with at((.484,-.355,.0017+j*.002),[-.114,.201,.068][j]):
                box((0,0,0),(.204,.107,.0018),'paper',.0007)
                if j==2:slip((0,0,.00167),.202,.106,(978,696,2044,1375),(-pi/2,0,0))
        with at((.439,.022,.002),.622):
            for s in [-1,1]:
                with at((0,s*.0379,.0635),(s*.54,0,0)):
                    if s>0:
                        box((0,0,0),(.162,.0019,.148),'paper',.0008)
                    else:
                        # Print directly on the front. A separate layer 0.15 mm
                        # from the board disappeared when the web mesh was packed.
                        outline=[(-.081,-.074),(.081,-.074),(.081,.074),(-.081,.074)]
                        ends=[(x,y,z) for y in (-.00095,.00095) for x,z in outline]
                        sides=[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)]
                        emit(ends,sides+[(7,6,5,4)],'paper')
                        slip((0,-.00095,0),.162,.148,(978,0,2047,688))
        with at((-.162,-.392,.001),.056):
            box((0,0,.004),(.194,.138,.009),'scarf',.004)
            for i in range(5):rod((-.088,-.059+.029*i,.008),(.088,-.059+.029*i,.008),.0015,'cream',5)
            hoop((.095,0,.005),.016,.002,'scarf',n=12)
    with group('st_cooking',(0,0,.911)):
        parcel_dish((1.387,9.491,0),.047,2)
        # Radio with a propped aerial, woven speaker, two dials and a red needle.
        with at((1.365,9.734,0),-.051):
            box((0,0,.094),(.341,.143,.188),'walnut',.013,q=4)
            box((0,-.072,.096),(.319,.011,.157),'bronze',.005)
            box((-.053,-.081,.076),(.194,.007,.096),'cream',.002)
            for i in range(25):
                box((-.145+i*.0077,-.085,.076),(.003,.004,.089),'ebony',.001,q=1)
            box((0,-.079,.145),(.295,.008,.03),'ink',.003)
            for i in range(46):
                box((-.136+i*.006,-.0835,.142),(.001,.001,.017 if i%5==0 else .009),'bone',.0003,q=1)
            box((-.034,-.084,.145),(.002,.001,.028),'red',.0003)
            for x in [.081,.128]:
                drum((x,-.094,.073),.021,.022,'chrome',(pi/2,0,0),18)
                drum((x,-.106,.073),.016,.004,'iron',(pi/2,0,0),18)
            # Short telescoping aerial tilted away from the curtain. The top cap
            # and both sleeves stay in front of the deepest fold at the sill.
            ball((.126,.025,.19),(.024,.023,.027),'chrome',n=10)
            rod((.126,.025,.19),(-.008,.017,.279),.008,'chrome',9)
            rod((-.008,.017,.279),(-.167,.008,.384),.005,'chrome',8)
            ball((-.167,.008,.384),(.009,.009,.009),'iron',n=8)
        for i,(x,y,k) in enumerate([(.52,9.524,'red'),(.719,9.491,'cream')]):
            with at((x,y,0),.12-.27*i):
                drum((0,0,.089),.079,.176,k,n=32,b=.007)
                for z in [.008,.171,.183]:drum((0,0,z),.081,.007,'chrome',n=28)
                grid(24,2,lambda u,v:(.08*sin(2.86*(u-.5)),-.08*cos(2.86*(u-.5)),.047+v*.078),'parcel',uvfn=lambda u,v:(u*.468+.003,1-((680 if i==0 else 856)-(285 if i==0 else 166)*v)/2048))
        cup((.932,9.41,0),2.13,'teal')
        cup((2.784,9.765,.012),.17,'bone',-1)
        cup((2.975,9.766,.012),-.347,'teal',-1)
        # Basin sunk inside the shallow steel sink
        with at((2.001,9.614,-.055),-.051):
            lathe((0,0,0),[(0,.001),(0,.132),(.113,.166),(.126,.17),(.13,.166),(.129,.152),(.022,.128),(.012,.001)],'teal',40,scale=(1,.959))
            drum((0,0,.046),.134,.004,'water_wet',n=30)
            rod((-.064,.013,.031),(.147,.076,.153),.016,'honey')
            ball((.142,.076,.148),(.069,.041,.016),'honey',(0,-.51,.21),12)
        # Old salt and pepper on the sill, a small cluster of coloured tins above the cabinets
        for i,x in enumerate([.478,.647,.874,1.031,1.192]):
            with at((x,9.734+.03*cos(3*i),1.464),.085*i):
                jar((0,0,0),.064+.01*sin(i*2),[.114,.159,.118,.156,.104][i],['teal','cream','red','bone','teal'][i])
        for j in range(2):jar((3.302+.099*j,9.431,0),.033,.081,['bone','ink'][j])
    with group('st_bin',(3.773,5.574,.002)):
        lathe((0,0,0),[(0,.119),(.012,.129),(.39,.157),(.433,.162),(.442,.144),(.057,.111)],'teal',30)
        drum((0,0,.439),.159,.023,'cream',n=30,b=.008)
        rod((-.044,0,.457),(.044,0,.457),.021,'chrome')
        box((0,.154,.029),(.091,.071,.016),'iron',.006)
    with group('st_kibble',(.49,7.919,.003)):
        lathe((0,0,0),[(0,.112),(.012,.113),(.059,.09),(.063,.079),(.012,.068),(.011,.001)],'red',28)
        hoop((0,0,.060),.085,.003,'bone',n=30)
        for i in range(35):
            t=i*2.39;r=.058*sqrt(i/34)
            ball((r*cos(t),r*sin(t),.018+.007*cos(5*i)),(.018,.016,.011),'sponge' if i%2 else 'terracotta',n=6)
        for x,y in [(.126,.079),(.141,.086),(.157,-.053)]:ball((x,y,.002),(.012,.011,.009),'sponge',n=6)
    # The stick rests on the fixed edge of the oilcloth at z=.70. The east
    # chair can slide out from the table without intersecting the hook.
    with group('st_cane',(3.1176,6.58,.001)):
        drum((0,0,.024),.021,.047,'iron',n=16)
        rod((0,0,.042),(-.153,.138,.876),.024,'walnut',14)
        tube(bez([(-.15,.135,.859),(-.178,.162,.99),(-.146,.316,.94),(-.152,.283,.86)],18),.016,'walnut',10)
        hoop((-.146,.132,.839),.013,.002,'bronze',(-.16,-.18,0),18)
