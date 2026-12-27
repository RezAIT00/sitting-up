"""The other end of the linen press. Local z measured from upper floor."""
def linen_extras():
    for i in range(3):
        name='towel'+str(i)
        mat(name,['94805f','955f49','5e8478'][i],.916,0,name,.394).name='up_'+name+'_thin'
    mat('rosebag','762e27',.827)
    mat('roseedge','933a31',.83)
    mat('herb','867490',.871)
    mat('tin','443751',.328,.34)
    mat('tinfoil','d6bd86',.378,.56)
    mat('marble','e2d9be',.633)
    mat('buttoncard','b89b75',.8)
    group('st_linen_history')
    # Old striped pillow squeezed between the cartons, one corner kicked up.
    with xf((5.023,.535,.575),.053):
        def pillowtop(u,v):
            a=tau*u;b=pi*v
            w=.238*spow(sin(b),.59)*spow(cos(a),.398)
            y=.181*spow(sin(b),.65)*spow(sin(a),.376)
            bunch=.0038*sin(a*22+5*b)+.0069*cos(a*13+2*b)
            z=.142-.148*spow(cos(b),.658)-.083*exp(-((w-.081)/.079)**2-((y-.036)/.126)**2)*v*v
            z+=.019*sin(w*11)*v+.063*exp(-((w+.194)/.06)**2)*(v**.64)
            return w+bunch*cos(a),y+bunch*sin(a),z+.7*bunch
        surface('waffle',pillowtop,61,32,(3.95,1.8),wrap=True)
        for v in [.526,.548]:line([pillowtop(i/61,v) for i in range(62)],.0031,'washed',6)
        for u in [.148,.153,.172]:
            line([pillowtop(u,i/40) for i in range(41)],.0022,'wool',5)
    # Moulded rubber hot water bottle, left on its edge with the cap half turned.
    with xf((5.359,.533,1.356),(-.028,.054,-.313)):
        lathe((0,0,0),[(-.001,0),(0,.053),(.012,.071),(.038,.079),(.194,.077),(.218,.067),(.24,.043),(.255,.024),(.268,.022),(.281,.037),(.289,.038),(.289,.022),(.279,.016),(.268,.014),(.267,0)],'rosebag',34,.476,.736)
        for s in [-1,1]:
            line([(s*x,0,z) for x,z in [(.015,0),(.056,.001),(.076,.011),(.082,.027),(.082,.199),(.071,.218),(.047,.239),(.026,.253),(.026,.267)]],.0034,'roseedge',7)
            for i in range(19):
                x=(i-9)*.0067
                y=s*.0364*(1-abs(x/.077)**2.71)**.369
                line([(x,y*.891,.035),(x,y,.054),(x,y,.19),(x,y*.89,.207)],.0017,'roseedge',5)
        lathe((0,0,.277),[(0,.012),(.015,.013),(.017,.016),(.021,.016),(.021,0)],'shell',18)
        box((0,0,.305),(.028,.009,.019),'bone',.003,rot=.695)
        hoop((0,0,.289),.037,.0018,'roseedge',ratio=.51,n=29)
    # Lavender sachet gathered with piping and a faded draw cord.
    with xf((5.461,.67,1.355),-.312):
        def sachet(u,v):
            x=tau*u
            r=.014+.043*sin(pi*v)**.68-.033*exp(-((v-.759)/.132)**2)+.027*exp(-((v-.959)/.082)**2)
            r+=.005*cos(13*x+v)*v+.003*cos(7*x+2*v)
            return r*cos(x)+.025*v**2,.74*r*sin(x),.147*v+.007*cos(6*x)*v**4
        surface('brocade',sachet,34,21,wrap=True)
        for z in [.11,.112,.114]:hoop((.014,0,z),.016,.0013,'herb',ratio=.756,n=19)
        for s in [-1,1]:
            line([(.013,.014,.111),(.014+.032*s,.039,.116),(.017+.022*s,.042,.101),(.012,.019,.111),(.013+.029*s,.042,.079),(.044*s,.046,.024)],.0014,'herb',6)
        for j in range(8):
            a=j*2.399
            p=(.016+.019*cos(a),.012*sin(a),.115)
            q=(.026+.034*cos(a),.021*sin(a),.153+.024*cos(j))
            rod(p,q,.00072,'wool',n=5)
            for i in range(5):oval(V(q)+V((.002*cos(i*2),.002*sin(i*2),.0028*i)),(.004,.006,.007),'herb',n=6)
    for x,y,d in [(5.576,.599,.016),(5.593,.594,.018),(5.635,.629,.017),(5.562,.639,.014)]:
        oval((x,y,1.355+d*.5),(d,d,d),'marble',n=14)
    # Butter biscuit tin, with the lid behind it and a short tape measure spilling out.
    with xf((5.632,.525,1.355),.116):
        lathe((0,0,0),[(0,0),(0,.103),(.003,.109),(.008,.107),(.083,.107),(.087,.109),(.089,.105),(.081,.104),(.011,.104),(.009,0)],'tin',43)
        for z in [.005,.011,.071,.078,.087]:hoop((0,0,z),.1075,.00133,'tinfoil',n=41)
        for i in range(25):
            with xf(rot=i*tau/25):
                for j in range(4):
                    a=j*pi/2
                    oval((.1074,.0041*sin(a),.045+.008*cos(a)),(.001,.005,.008),'tinfoil',(.057+a,0,0),n=6)
        with xf((.003,-.121,.108),(1.306,0,0)):
            lathe((0,0,0),[(0,.107),(.013,.11),(.014,.106),(.014,0)],'tin',39)
            for r in [.092,.104]:hoop((0,0,.014),r,.0017,'tinfoil',n=39)
        for i in range(8):
            a=tau*i/8
            with xf((.07*cos(a),.066*sin(a),.033),(.27*cos(i),.23*sin(i),a)):
                for z in [0,.052]:rod((0,0,z),(0,0,z+.004),.019,'buttoncard',n=13)
                rod((0,0,.004),(0,0,.052),.016,['velvet','wool','rosebag','waffle'][i%4],n=17)
        for k in range(3):
            hoop((0,.012,.066+k*.009),.035,.008,'linen',n=30)
        line([(0,.043,.08),(-.038,.057,.09),(-.031,.086,.098),(-.023,.114,.093),(-.013,.116,.037),(.013,.126,.009),(.041,.171,.006)],.0051,'baste' if 'baste' in mats else 'linen',6)

