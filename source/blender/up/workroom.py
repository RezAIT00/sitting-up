"""The last things she made. Invoked by build.py, all measures in metres."""
def work_fabrics():
    for key,color,rep in [('calico','668181',.304),('mourning','262225',.352),('scorch','b0a381',1.15),('hem','e2d7c0',.135),
                          ('ruth','dfceae',.106),('yours','dfceac',.109),('tissue','d4bc8f',.39),('tissueB','cfb089',.45)]:
        mat(key,color,.793,0,key,rep).name='up_'+key+'_thin'
    mat('satin','393438',.39,.09)
    mat('jet','241e27',.196,.21)
    mat('baste','cfac81',.78)
    mat('thimble','8a7762',.26,.74)
    mat('tomato','ac3934',.84)
    mat('felt','3d5439',.89)
    mat('thread','983331',.8)
    mat('jar','bad1b5',.099,.04,alpha=.19).name='up_button_glass'
    mat('ginger','a07651',.75)
    mat('year','772625',.61)
    mat('fir','415745',.63)
def burial_dress(body):
    # Same padded shape as the canvas. Extra seam allowance over the adjustment
    # wheels at both hips. Cloth in the lower half hangs from a gathered waist.
    def top(u,v,lift=0):
        a=u*tau
        x,y,z=body(u,.379+.491*v)
        ripple=.0023*sin(11*a+1.3*sin(6*v+3*a))+.0015*cos(19*a+7*v)
        dart=.0038*exp(-((abs(x)-.071)/.011)**2)*max(0,sin(a))*sin(pi*v)
        r=.015+.0053*(1-v)**2+ripple+dart+.005*exp(-((z-1.206)/.071)**2)+lift
        return x+r*cos(a),y+r*sin(a),z+.008*C01((v-.73)/.13)
    def skirt(u,v,lift=0):
        x,y,z=top(u,0,lift)
        a=u*tau
        p=1-v
        # Bias-cut panels are pinned up higher on one side.
        flare=.089*(1-exp(-p*4.4))+.073*p
        gathers=p**.64*(.018*sin(a*12+sin(p*3+a*3)+.53*sin(a*5))+.009*cos(a*24-3*p)+.013*cos(a*7+2*p)+.007*sin(3*a))
        x+=cos(a)*(flare+gathers)-.007*p*sin(2*p)
        y+=sin(a)*(.93*flare+gathers)+.019*p*sin(4*p)-.014*sin(pi*p)
        z-=p*(.72+.021*cos(a*2+.44)+.013*sin(a*6+1.07)+.008*sin(a*9+p)+.015*cos(a))
        z+=.048*C01((cos(a+.51)+.29)/.52)*p**5
        return x,y,z
    surface('mourning',top,88,45,(2.78,1.03),wrap=True)
    surface('mourning',skirt,100,35,(4.46,2.21),wrap=True)
    for fn,v in [(top,1),(top,0),(skirt,.011)]:
        line([fn(i/94,v,.0011) for i in range(95)],.0015,'satin',5)
    # Satin waist facing, a scalloped collar and jet buttons with warm worn rims.
    surface('satin',lambda u,v:top(u,v*.045,.0038),84,3,wrap=True)
    for s in [-1,1]:
        def lapel(u,v):
            k=.25+s*(.008+u*.278)
            low=.538+.388*u**.68+.025*sin(21*u)*sin(pi*u)
            return top(k,low+(1-low)*v,.0028+.011*(1-v))
        surface('satin',lapel,32,13,rev=s<0)
        line([lapel(j/46,0) for j in range(47)],.00133,'jet',6)
        for t in [.165,.36]:
            line([top(.25+s*t,j/43,.0006) for j in range(44)],.0009,'satin',4)
            line([skirt(.25+s*t,j/30,.0007) for j in range(31)],.00083,'satin',4)
        # Short sleeves with a curved sleeve head eased into the shoulder.
        def sleeve(u,v):
            a=u*tau
            fullness=.047+.021*sin(pi*v)+.003*sin(7*a+v*5)
            x=s*(.226-.049*v+fullness*cos(a)-.016*v*v)
            y=.001+(fullness+.018)*sin(a)
            z=1.076+.27*v+.009*sin(2*a)*((1-v)**2)-.029*cos(a)*v**3+.009*cos(a+1.02)*(1-v)
            # Pull the inside seam behind the dress panel while clearing the form.
            X=.167+.017*exp(-((z-1.28)/.13)**2)
            x=s*max(s*x,X-.024*(y/.081)**2-.014*C01((z-1.347)/.017))
            return (x,y,z)
        surface('mourning',sleeve,36,23,(1.27,.93),rev=s<0,wrap=True)
        for v in [0,.044]:
            line([sleeve(j/36,v) for j in range(37)],.00164,'satin',5)
        shoulder=0 if s==1 else .5
        def shoulder_cap(u,v):
            return tuple(V(sleeve(u,1)).lerp(V(top(shoulder+.08*sin(u*tau)*s,.893+.031*cos(u*tau),.008)),v)+V((0,0,.008*sin(v*pi))))
        surface('mourning',shoulder_cap,36,7,(1.081,.24),rev=s<0,wrap=True)
    for i in range(5):
        x,y,z=top(.25,.067+i*.11,.0024)
        with xf((x,y,z),(-pi/2,0,0)):
            lathe((0,0,0),[(0,.003),(.002,.007),(.004,.0068),(.005,.005),(.006,0)],'jet',15)
            hoop((0,0,.004),.0065,.00061,'thimble',n=14)
            for s in [-1,1]:rod((.0016*s,0,.005),(.0016*s,0,.0065),.0008,'ebony',n=6)
    # Basting stops mid-panel. A loosely hanging length of cotton is still threaded.
    for j in range(72):
        a=.032+j*.005
        line([skirt(a,.058,.0016),skirt(a+.0035,.058,.0016)],.00049,'baste',4)
        if j%9==1:
            pos=V(skirt(a,.068,.003))
            rod(skirt(a,.045,.0016),pos,.00054,'nickel',n=6)
            oval(pos,(.0042,.0042,.0042),'tomato' if j%2 else 'bone',n=7)
    x,y,z=skirt(.392,.058,.001)
    line([(x+.006*sin(i*.29),y+.031*sin(.115*i),z-i*.0038) for i in range(33)],.0005,'baste',4)
    # A scrap of the lined pad, pinned to the left side of the bodice.
    def scrap(u,v):
        a=.234+.121*u+.0049*(1-v)
        point=V(top(a,.28+.206*v,.009+.008*(1-v)**2))
        point.z+=.011*(u-.5)+.0022*sin(7*u)*(1-v)
        point.y+=.007*abs(2*u-1)**2+.0025*sin(7*u+2*v)
        return tuple(point)
    surface('hem',scrap,26,10)
    x,y,z=scrap(.42,.912)
    rod(scrap(.504,.838),(x,y+.0019,z),.00058,'nickel',n=7)
    oval((x,y+.002,z),(.0049,.005,.0049),'tomato',n=11)


def in_progress():
    # Coordinates measured at the bed of the machine. A gathered dress panel
    # is still underneath the foot. The skirt falls over the rounded table edge.
    def panel(u,v):
        wave=sin(u*22+v*3+.76*cos(u*17+3*v))+.57*cos(u*42+5*v)+.32*sin(u*76-4*v)
        across=(u-.601)
        back=.117
        cloth=.843*v
        y=back-cloth
        x=-.154+across*(.369+.106*v+.096*sin(3.4*v)**2)-.068*v
        hold=1-exp(-((x+.154)/.077)**2-(y/.057)**2)
        gather=hold*(.014+.013*min(v*4,1))*(.68+.53*sin(7*v+u))
        falls=C01((cloth-.419)/.08)
        drop=max(0,cloth-.449)
        z=.0738+.0005*cos(12*v)
        # Plate to machine bed, then a cascade down over the plinth.
        z-=.005*C01((abs(x+.132)-.068)/.023)
        z-=.06*C01((max(-x-.246,-y-.119))/.076)
        z+=gather*(.936+.63*wave+.147*cos(89*u+v*15))*(1-falls)
        z+=.0008+.012*falls-.013*falls*falls-drop
        z+=.024*drop*cos(20*u+v)+v**6*(.019*sin(6*u)+.032*cos(14*u+1.82))
        y=max(-.345,y)-falls*(.017+.03*wave+.039*sin(pi*u)+.006*sin(84*u+4*v))
        x+=.016*sin(12*v+u*7)*v
        return x,y,z
    surface('calico',panel,52,60,(1.86,2.81),rev=True)
    def lip(u,v):
        x,y,z=panel(u,v)
        return x,y-.001*C01((v-.511)/.039),z+.001*(1-C01((v-.507)/.039))
    for k in [.006,.98]:
        line([lip(k,j/60) for j in range(61)],.0016,'wool',6)
    for k in [.011,.014,.968,.973]:
        line([lip(j/52,k) for j in range(53)],.00115,'wool',5)
    for j in range(52):
        t=.1647+.00598*j
        line([lip(.61,t),lip(.61,t+.0043)],.00055,'wax',4)
    # Lacquered foot, narrow split for the needle, take-up and thread trail.
    rod((-.154,0,.0738),(-.154,0,.113),.00072,'nickel',n=8)
    rod((-.154,0,.111),(-.154,0,.219),.0052,'nickel',n=14)
    rod((-.154,.02,.083),(-.154,.02,.224),.0043,'nickel')
    rod((-.167,-.009,.114),(-.151,.003,.114),.0047,'nickel',n=9)
    for s in [-1,1]:
        line([(-.154,.019,.095),(-.154+.006*s,.01,.081),(-.154+.006*s,-.017,.078),(-.154+.006*s,-.025,.081)],.0024,'nickel',7)
    line([(-.154,-.008,.086),(-.154,0,.076),(-.149,-.003,.076),(-.139,-.006,.076),(-.12,-.013,.077)],.00039,'thread',5)
    for y in [.112,-.112]:
        box((0,y,.035),(.437,.0014,.0017),'brass',.0003)
    for i in [-1,1]:
        with xf((.135,-.051,.187+.013*i),(.113,0,.189)):
            for j in range(4):
                oval((.011*cos(j*pi/2),0,.011*sin(j*pi/2)),(.009,.003,.004),'brass',rot=(0,j*pi/2,0),n=7)
def tomato():
    def velvet(u,v):
        a=tau*u
        height=.028-.028*cos(pi*v)-.009*exp(-((1-v)*13)**2)
        r=.048*sin(v*pi)**.74*(1-.091*cos(6*a)**7)
        return r*cos(a),r*sin(a)*.959,height
    surface('tomato',velvet,48,20,wrap=True)
    for j in range(6):
        line([velvet(j/6,v/23) for v in range(24)],.00092,'felt',6)
        with xf((0,0,.049),j*tau/6+.27):
            oval((.008,0,.004),(.027,.009,.004),'felt',(0,-.182,.006),n=8,p=.84)
    rod((0,0,.049),(.003,0,.061),.0031,'felt',.0015,9)
    rng=random.Random(97)
    for j in range(24):
        a=rng.random();t=rng.uniform(.554,.83)
        n=V((cos(tau*a),sin(tau*a),.7+3.9*(t-.554))).normalized()
        here=V(velvet(a,t))
        out=here+n*rng.uniform(.018,.033)
        rod(here-.006*n,out,.00039,'nickel',n=5)
        oval(out,(.0044,.0044,.0044),rng.choice(['wax','gum','mint','rose','bone','year']),n=7)
    # The little emery strawberry is tied to the cushion by a braided cord.
    line([(.008,0,.055),(.038,-.018,.05),(.054,-.021,.026),(.057,-.019,.013),(.067,-.011,.012)],.0012,'felt',6)
    with xf((.068,-.011,.013),(0,pi/2,-.41)):
        lathe((0,0,0),[(-.007,0),(-.006,.008),(0,.013),(.011,.01),(.025,.002),(.025,0)],'tomato',14)
        oval((0,0,-.006),(.019,.021,.008),'felt',n=8)
def jam_jars():
    # Three preserves jars: pearl shirt buttons, blue glass and dark coat buttons.
    group('st_sewing_buttons')
    rng=random.Random(8231)
    for j,(x,y,h,r,colors) in enumerate([(2.763,9.769,.132,.044,['ink','ginger','amber','jet']),
                   (2.646,9.8,.143,.046,['wax','shell','bone']), (2.532,9.783,.10,.041,['mint','rose','gum'])]):
        with xf((x,y,.7602),.186*j):
            lathe((0,0,0),[(0,0),(0,r*.74),(.004,r*.97),(.012,r),(h-.032,r),(h-.018,r*.82),(h-.004,r*.82),(h-.004,r*.73),(h-.018,r*.73),(h-.032,r-.003),(.011,r-.003),(.008,r*.76),(.008,0)],'jar',24)
            for k in range(3):hoop((0,0,h-.016+.003*k),r*.829,.0012,'jar',n=18)
            lathe((0,0,h-.012),[(0,r*.86),(.003,r*.878),(.013,r*.878),(.016,r*.81),(.014,0)],'fir' if j==0 else 'thimble' if j==1 else 'year',24)
            hoop((0,0,h+.002),r*.699,.0012,'brass',n=21)
            # Thin button discs, different thicknesses, some on edge against glass.
            for layer in range([5,7,4][j]):
                for k in range(10):
                    a=tau*k/10+layer*.327+rng.uniform(-.09,.09)
                    d=rng.uniform(.0068,.0109)
                    x1=(r-.014)*cos(a);y1=(r-.014)*sin(a);z=.016+layer*.011+rng.uniform(-.002,.003)
                    with xf((x1,y1,z),(rng.uniform(-.7,.5),rng.uniform(.07,1.51),a)):
                        lathe((0,0,0),[(-.002,0),(-.002,d*.97),(.002,d),(.0026,d*.79),(.001,d*.62),(.001,0)],rng.choice(colors),9)
                        if y1<-.013:
                            for s in [-1,1]:
                                p=[(s*.0022+.001*cos(k*tau/7),.001*sin(k*tau/7),.00135) for k in range(7)]
                                mesh(p,[(0,1,2,3,4,5,6)],'ink')
                rod((0,0,.011+.011*layer),(0,0,.022+.011*layer),r-.018,rng.choice(colors),n=12)
    with xf((2.541,9.322,.761),.08):
        lathe((0,0,0),[(0,.009),(.002,.0094),(.003,.0087),(.016,.0072),(.018,.006),(.018,0)],'thimble',21)
        for j in range(4):hoop((0,0,.006+j*.0025),.00835-j*.00029,.00045,'brass',n=17)
        for k in range(7):
            with xf((.013+k*.012,.016*sin(k*5),0),.12*k):
                lathe((0,0,0),[(0,0),(0,.008),(.003,.008),(.003,.006),(.0016,.005),(.0016,0)],'shell' if k%3 else 'jet',14)
                for s in [-1,1]:rod((s*.0018,0,.0001),(s*.0018,0,.0019),.0009,'ink',n=6)
    # Loose ends curl over the table edge and the scissors' tissue.
    for x,y,z,l,m in [(2.442,9.374,.761,.102,'thread'),(2.595,9.303,.761,.128,'wool'),(2.648,9.533,.782,.081,'year'),(2.46,9.312,.761,.135,'thread')]:
        def curl(t):
            p=y-t*l+.012*sin(t*15)
            return x+.019*sin(13*t+.49)+.036*t,max(p,9.247),z+min(0,p-9.25)+.0004*cos(t*27)
        line([curl(i/35) for i in range(36)],.00062,m,4)


def pieces():
    group('st_sewing_cuttings')
    # Tissue follows the rug, with a curled edge rising where a corner was stepped on.
    for x,y,z,w,h,a,m in [(2.08,7.811,.010,.448,.557,-.379,'tissue'),(2.918,8.506,.0014,.37,.416,.369,'tissueB')]:
        with xf((x,y,z),a):
            def paper(u,v):
                width=.96-.24*C01((v-.563)/.298)+.133*cos(12*v)*exp(-((v-.767)/.15)**2)
                if m=='tissueB':width=.648+.273*sin(pi*v)+.051*v
                px=(u-.5)*w*width;py=(v-.5)*h
                if m=='tissue':py-=.077*exp(-((1-u)/.246)**2)*v**6
                else:py+=.087*sin(pi*u)*v**2
                ripple=.0022*sin(u*13+v*16)+.0023*cos(v*26-3*u)
                fold=.005*sum(exp(-((q-.25*round(q*4))/.022)**2) for q in [u,v])
                return px,py,.0033+ripple+fold+.067*(u*v)**7+.02*((1-u)*(1-v))**17
            surface(m,paper,32,42)
    rng=random.Random(1789)
    for j in range(17):
        x,y=rng.choice([(1.735,7.784),(2.701,8.145),(2.7,9.011),(1.34,7.375)])
        x+=rng.uniform(-.185,.165);y+=rng.uniform(-.204,.187)
        with xf((x,y,.0091 if x<2.54 else .0015),rng.uniform(-pi,pi)):
            w,h=rng.uniform(.032,.071),rng.uniform(.092,.244)
            def offcut(u,v):
                return (.5-u)*w*(.12+.81*v)+.008*sin(9*v),(.5-v)*h,.0023+.009*(u*v)**4+.005*cos(16*v+2*u)**2
            surface(rng.choice(['calico','mourning','linen','calico','mourning']),offcut,5,13,(.11,.7))
            if j%2==1:line([offcut(0,t/14) for t in range(15)],.00056,'baste',4)
def press_board():
    # Padded taper and rolled binding of a folding ironing board.
    group('st_sewing_iron')
    with xf((1.695,5.657,0),.029):
        def pad(u,v):
            f=C01((u-.661)/.339)
            w=.194-.029*f-.155*f**3
            return (u-.5)*1.323-.039*f**3*abs(2*v-1)**2,(2*v-1)*w,.844+.006*(1-(2*v-1)**4)+.0008*sin(14*u+v)
        surface('scorch',pad,41,20)
        surface('waffle',lambda u,v:tuple(V(pad(u,v))-V((0,0,.032))),28,6,(2.8,.77),rev=True)
        for s in [0,1]:
            for e in [0,1]:
                def edge(u,v):
                    x,y,z=pad(u,s) if not e else pad(s,u)
                    return x,y,z-.032*v
                surface('waffle',edge,36,2,(2.77,.072),rev=s==e)
                line([edge(k/40,.015) for k in range(41)],.0032,'wool',6)
        for s in [-1,1]:
            rod((.415*s,-.208,.022),(.415*s,.208,.022),.017,'enamel',n=14)
            for q in [-1,1]:rod((.415*s,.169*q,.022),(.415*s,.219*q,.022),.022,'ink',n=12)
            for q in [-1,1]:
                y=q*(.062 if s==1 else .092)
                rod((.415*s,y,.023),(-.365*s,y,.812),.0115,'enamel',n=14)
                rod((.145*s,y,.289),(.416*s,y,.023),.0139,'enamel',n=14)
            rod((s*.366,-.138,.804),(s*.366,.138,.804),.012,'nickel')
            box((s*.366,0,.814),(.046,.249,.012),'enamel',.004)
        rod((.012,-.131,.421),(.012,.131,.421),.0072,'nickel')
        for q in [-1,1]:
            rod((.012,.106*q,.426),(.012,.122*q,.426),.015,'nickel')
        with xf((-.468,.008,.8505),-.117):
            # Heavy cream enamel iron with a Bakelite handle.
            for j,(matl,z,h,scale) in enumerate([('nickel',0,.014,1),('ink',.014,.006,.982),('china',.02,.042,.949)]):
                def section(u,v):
                    x=(u-.5)*.239;y=.058*(.086+.914*(1-u**2.67))
                    m=(1-.46*v*u**2) if j==2 else 1
                    return x*m,(2*v-1)*y*scale,z+h
                def iron(u,v):
                    x=(u-.5)*.239;y=(2*v-1)*.058*(.086+.914*(1-u**2.67))
                    return x*scale,y*scale,z+h*(1-.42*u**2 if j==2 else 1)
                surface(matl,iron,14,6)
                surface(matl,lambda u,v:(*iron(u,v)[:2],z),14,3,rev=True)
                for s in [0,1]:
                    for e in [0,1]:
                        def wall(u,v):
                            x,y,Z=iron(u,s) if e==0 else iron(s,u)
                            return x,y,Z+(z-Z)*v
                        surface(matl,wall,16,1,rev=s==e)
                        if j==0:line([wall(i/26,0) for i in range(27)],.0017,'thimble',6)
            line([(-.09,0,.047),(-.086,0,.102),(-.076,0,.113),(-.045,0,.119),(.031,0,.116),(.054,0,.109),(.067,0,.092),(.074,0,.048)],.0157,'ebony',13)
            lathe((-.012,0,.057),[(0,.028),(.012,.028),(.016,.024),(.016,0)],'burl',23)
            for j in range(13):
                a=j*.32
                rod((-.012+.021*cos(a),.021*sin(a),.073),(-.012+.026*cos(a),.026*sin(a),.073),.0009,'bone',n=6)
            oval((.047,-.027,.06),(.018,.018,.01),'amber',n=9)
            rod((-.093,0,.033),(-.154,0,.047),.009,'wool',.005,11)
        cord=[(-.611,.026,.897),(-.661,.012,.876),(-.674,-.05,.801),(-.637,-.102,.576),(-.564,-.118,.214),(-.555,-.105,.047),(-.535,-.074,.011),(-.435,.014,.004),(-.23,.081,.004),(-.09,.091,.005),(.046,.047,.005),(.062,-.021,.005),(.018,-.104,.005),(-.108,-.14,.005),(-.227,-.086,.005)]
        line(cord,.0041,'wool',8)
        box((-.249,-.078,.01),(.041,.031,.018),'ebony',.006,rot=-.23)
        for y in [-.087,-.072]:box((-.278,y+.006,.011),(.017,.002,.007),'brass',.00052,rot=-.23)
        # A folded length of bias tape left beside the iron.
        for k in range(3):
            box((-.217+.012*k,.041-.005*k,.857+.012*k),(.19,.223,.013),'calico' if k!=1 else 'linen',.005,rot=.12-.07*k)
        line([(-.26,.033,.893),(-.204,-.03,.893),(-.169,-.076,.891),(-.151,-.106,.851),(-.152,-.183,.849),(-.153,-.202,.838),(-.146,-.206,.783),(-.135,-.221,.568)],.006,'baste',7)
    group('co_sewing_iron',(1.695,5.657,.43))
    box((1.695,5.657,.43),(1.31,.422,.86),'ink',0)


def parcels():
    # A soft rabbit and a folded winter scarf, labelled before they were wrapped.
    def gift_card(pos,ang,m):
        with xf(pos,ang):
            def corner(u,v):
                return (.101*(u-.5),.054*(v-.5),.004*cos(5*u+v)+.013*(u*v)**5+.011*(1-u)**4)
            surface(m,corner,11,6)
            x,y,z=corner(.073,.514)
            hoop((x,y,z+.0004),.0032,.00073,'brass',n=11)
            rod((x,y,z-.0004),(x,y,z+.0004),.0024,'ink',n=10)
            line([(x,y,z),(-.054,.003,.014),(-.078,.014,.021),(-.082,.038,.006),(-.081,.05,-.012)],.0012,'year',6)
    def folded_roll(x,y,z,w,d,h,m,a=0):
        with xf((x,y,z),a):
            oval((0,0,h*.52),(w,d,h),m,(.008,-.014,0),n=24,p=.348)
            line([((i/18-.5)*w*.939,-.5*d+.003*sin(.837*i),h*.521+.002*cos(1.21*i)) for i in range(19)],.0028,m,5)
    group('st_sewing_fabric')
    with xf((.477,6.856,0),pi/2):
        # An open cupboard made by taking the doors off an old cabinet.
        for s in [-1,1]:
            for t in [-1,1]:box((.85*s,.138*t,.038),(.074,.067,.076),'burl',.011)
            box((s*.91,0,.399),(.035,.372,.672),'paint',.004)
        box((0,.18,.384),(1.817,.017,.688),'burl',.003)
        for k,z in enumerate([.082,.398,.73]):
            box((0,0,z),(1.851+.045*(k==2),.391+.023*(k==2),.037),'paint',.006)
            box((0,-.198,z-.012),(1.84,.012,.014),'burl',.003)
        for x in [-.311,.313]:box((x,0,.396),(.021,.369,.654),'paint',.003)
        for x in [-.82,.803]:
            for z in [.141,.642]:
                box((x,-.196,z),(.037,.014,.056),'thimble',.003)
                rod((x,-.204,z-.025),(x,-.204,z+.023),.005,'brass',n=8)
        rng=random.Random(277)
        for i,(x1,z1,num) in enumerate([(-.59,.103,5),(.007,.105,4),(.585,.419,5),(-.012,.419,6)]):
            for k in range(num):
                h=rng.uniform(.026,.054)
                folded_roll(x1+rng.uniform(-.037,.037),rng.uniform(-.062,.002),z1,rng.uniform(.351,.474),rng.uniform(.303,.376),h,
                            rng.choice(['velvet','waffle','wool','calico','mourning','linen','quilt','terry']),rng.uniform(-.097,.127))
                z1+=h*.958
        for j in range(7):
            x=.366+j*.076;y=-.004+.023*cos(j*17)
            with xf((x,y,.104),(.0,.064-.014*j,.13*sin(32*j))):
                h=.199+.047*cos(j*8)
                rod((0,0,.0),(0,0,h),.036,['calico','linen','wool','terry','velvet','quilt','waffle'][j],n=19)
                for r in [.011,.018,.024,.032]:hoop((0,0,h),r,.0013,'baste',n=16)
                rod((0,0,h-.002),(0,0,h+.001),.008,'burl',n=13)
        # Shallow shoebox and one lid left crooked.
        for i in range(2):
            with xf((-.73+.26*i,-.036,.416),.032-.102*i):
                box((0,0,.074),(.222,.283,.148),'pages',.005)
                box((0,0,.15),(.239,.297,.034),'burl',.003,rot=.114*i)
                box((0,-.145,.081),(.099,.004,.053),'linen',.001)
                box((0,-.149,.082),(.067,.006,.012),'ebony',.002)
                if i:
                    for k in range(4):box((.014*cos(k),0,.17+k*.008),(.18,.251,.009),'pages' if k%2 else 'wool',.003,rot=.121*k)
        for i in range(3):
            with xf((-.739+.221*i,-.037,.748),(.0,.0,(-1)**i*.074)):
                h=.107+.058*i
                lathe((0,0,0),[(0,0),(0,.082),(.014,.093),(h,.094),(h,.088),(h-.019,.086),(.011,.078),(.011,0)],'enamel' if i==1 else 'burl',28)
                for j in range(7):
                    a=j*2.399
                    oval((.057*sin(a),.047*cos(a),h+.013*cos(j*11)),(.099,.078,.071),rng.choice(['wool','terry','calico','velvet','linen','waffle','dress']),(.22*j,.25*j,a),n=12)
                for j in [0,1]:
                    y1=-.089+j*.01
                    line([(-.048+.004*cos(t*.42),y1-.049*sin(min(1,t/4)*1.61),h+.019-.0069*t+.013*sin(t*.46)) for t in range(int((h+.022)/.0069))],.0025,'wool',6)
        group('st_sewing_presents')
        # Pine-coloured winter scarf for the player. A hand-tied ribbon and straight fringe.
        with xf((.202,-.044,.751),-.103):
            for j in range(4):
                folded_roll(.007*cos(j*3),.005*j,j*.026,.324-.008*j,.225,.027,'wool',-.025*j)
            for j in range(21):
                x=(j-10)*.0134
                line([(x,-.072,.101),(x,-.114,.089),(x+.003,-.127,.062),(x+.007*sin(j*7),-.129-.01*sin(j),.019+rng.random()*.015)],.0028,'wool',6)
            for x in [-.083,-.075]:
                line([(x,-.117,.018),(x,-.12,.085),(x,-.097,.109),(x,.102,.109),(x,.129,.091),(x,.131,.015)],.0048,'year',7)
            for i in [-1,1]:
                line([(-.081,.021,.11),(-.081+.057*i,.057,.127),(-.081+.062*i,.051,.139),(-.081+.033*i,.029,.143),(-.081,.019,.122),(-.081+.037*i,-.039,.111)],.0045,'year',6)
            gift_card((.028,-.041,.115),(.096,-.076,-.17),'yours')
        # A hand-sewn rabbit, with one bent ear and two different eyes.
        with xf((.652,-.038,.749),.22):
            oval((0,0,.092),(.151,.164,.193),'waffle',(.176,0,0),n=25)
            oval((.003,-.013,.228),(.164,.144,.141),'waffle',(.00,.118,0),n=27)
            oval((.003,-.077,.21),(.082,.044,.046),'linen',n=15)
            oval((.002,-.1,.222),(.019,.011,.013),'rose',n=10)
            for s in [-1,1]:
                oval((s*.038,-.075,.242-.004*s),(.011,.012,.012),'ebony' if s==1 else 'jet',n=9)
                oval((s*.055,-.088,.034),(.067,.136,.063),'waffle',(.097,-.116,s*.288),n=17)
                oval((s*.058,-.146,.034),(.037,.035,.038),'rose',n=10)
                oval((s*.084,-.047,.115),(.055,.071,.136),'waffle',(-.76,.33*s,.19),n=16)
                with xf((.038*s,-.017,.281),(.246 if s==1 else -.909,.263*s,.03)):
                    oval((0,0,.075),(.058,.027,.177),'waffle',n=17)
                    oval((0,-.011,.079),(.034,.012,.143),'calico',n=15)
                line([(0,-.099,.219),(.003*s,-.099,.208),(.011*s,-.098,.205),(.017*s,-.096,.208)],.00079,'ink',5)
                oval((s*.023,-.071,.173),(.066,.021,.034),'year',(.04,-.46*s,.16),n=13)
            oval((0,-.081,.173),(.024,.023,.026),'thread',n=12)
            gift_card((0,-.137,.097),(.932,0,.042),'ruth')
            line([(-.079,-.089,.123),(-.077,-.071,.142),(-.058,-.051,.166),(-.03,-.06,.178)],.001,'year',6)
    group('co_sewing_presents',(.477,6.856,.374))
    box((.477,6.856,.374),(.413,1.891,.748),'ink',0)

