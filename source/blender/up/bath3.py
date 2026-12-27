"""Water left in the denture tumbler, a brush, stockings on the rolled bath rim."""
def last_bath():
    mat('dental','bc938c',.317)
    mat('tooth','e4dcc4',.248)
    mat('stocking','ac8871',.866,0,'hosiery',.31).name='up_hosiery_thin'
    mat('stockseam','91755e',.842)
    mat('cup','a0aea9',.126,.03,alpha=.208).name='up_tooth_glass'
    mat('tablet','9ab9ac',.063,.01,alpha=.259).name='up_soak_glass'
    mat('greyhair','988e7c',.49)
    mat('sepiahair','564238',.487)
    group('st_bath_glass')
    with xf((4.901,8.235,.851),-.293):
        # Moulded foot and flutes catch the light of the tube.
        lathe((0,0,0),[(0,0),(0,.029),(.002,.036),(.007,.037),(.01,.034),(.021,.035),(.082,.041),(.091,.042),(.093,.041),(.093,.0385),(.089,.038),(.045,.034),(.017,.031),(.014,.027),(.014,0)],'cup',41,.986)
        for j in range(12):
            a=j*tau/12
            line([(.035*cos(a),.035*sin(a),.012),(.036*cos(a),.036*sin(a),.03),(.039*cos(a),.039*sin(a),.059)],.0012,'cup',5)
        hoop((0,0,.0923),.04,.0013,'cup',n=41)
        lathe((0,0,0),[(.014,0),(.014,.027),(.022,.031),(.061,.0346),(.067,.0355),(.066,.031),(.066,0)],'tablet',35)
        # Upper plate, leaning back at the bottom of the tumbler.
        with xf((0,0,.045),(.12,1.23,.092)):
            def gum(u,v):
                a=-1.905+u*3.81;t=tau*v
                return (.024+.005*cos(t))*cos(a)-.008,(.025+.004*cos(t))*sin(a),.0043*sin(t)
            surface('dental',gum,37,12)
            for k in range(13):
                a=(k-6)*.29
                oval((.026*cos(a)-.008,.026*sin(a),.0068),(.0067,.0067,.0107), 'tooth',(0,.092,a),n=9,p=.545)
        for i in range(21):
            a=i*2.399
            x=.0329*cos(a);y=.0329*sin(a)
            oval((x,y,.065+.0006*sin(a*12)),(.0018,.0018,.0016),'cup',n=6)
    group('st_bath_hairbrush')
    with xf((4.818,8.541,1.045),pi/2):
        box((0,0,0),(.337,.172,.018),'china',.007)
        for s in [-1,1]:
            rod((.114*s,.086,-.083),(.114*s,-.052,-.009),.007,'nickel')
            oval((.114*s,.084,-.084),(.038,.014,.043),'china',n=9)
        with xf((.022,-.019,.022),-.173):
            oval((.037,0,.004),(.12,.067,.034),'burl',n=23,p=.81)
            oval((.037,0,.016),(.107,.061,.016),'ink',n=19)
            rod((-.128,0,0),(.006,0,.003),.0124,'burl',.009,11)
            oval((-.124,0,0),(.034,.026,.022),'burl',n=12)
            for j in range(-4,5):
                for k in range(-7,8):
                    if (k/7.5)**2+(j/4.5)**2>1:continue
                    a=(.037+k*.0067,j*.0064,.021)
                    b=(.037+k*.0074,j*.0073,.045+.0024*sin(j*4+k))
                    line([a,b],.00094,'ebony',5)
                    oval(b,(.00194,.00194,.00186),'bone',n=5)
            for i in range(23):
                def stray(t):
                    return .036+.061*cos(t*6.1+i)+.006*cos(i*.48+t*9),.021*sin(t*7.4+i)+.005*sin(t*14+2*i),.031+.007*cos(t*13+i)
                line([stray(t/38) for t in range(39)],.000159,'greyhair' if i%3 else 'sepiahair',4)
            for j in range(3):
                line([(-.013+.082*t/30,-.014-.042*t/30,.039-.052*(t/30)**2+.006*sin(t*.57+j)) for t in range(31)],.00015,'greyhair',4)
    group('st_bath_drying')
    for j,(x0,y0,e) in enumerate([(6.428,7.22,.083),(6.654,7.215,-.12)]):
        def cloth(u,v):
            a=tau*u;d=(v-.5)*.815
            y=y0+max(-.057,min(.087,d))
            z=.619+.011*j-max(0,abs(d-.015)-.061)
            t=C01((v-.806)/.194)
            x=x0+.013*sin(v*6+j*2)+.006*cos(v*17+3*j)
            toe=C01((v-.81)/.17)
            x+=toe*e
            z+=.026*sin(3*v)*t+.046*toe-.021*j*(1-v)
            y+=.015*sin(v*13+j)*C01(abs(d)*6)+.072*toe
            r=.063-.028*v+.009*exp(-((v-.056)/.069)**2)-.008*exp(-((v-.779)/.11)**2)
            r*=1-.78*C01((v-.952)/.048)**2
            wave=.0034*sin(6*a+11*v)+.0023*sin(13*a+v*8)+.0064*sin(3*a+4*v+j)
            b=.0086*sin(a)+wave
            k=C01((abs(d-.015)-.061)/.021)
            return x+r*cos(a),y+b*k*(1 if d<0 else -1),z+b*(1-k)+.0035*cos(v*28+a)
        surface('stocking',cloth,34,65,(.52,2.63),wrap=True)
        for v in [.004,.072,.081,.89,.974]:
            line([cloth(i/34,v) for i in range(35)],.00158,'stockseam',5)
        line([cloth(.246,i/56) for i in range(57)],.0008,'stockseam',4)
    # Dark iron deposits fan out from one of the three overflow apertures.
    group('st_bath_mineral')
    decal('oxide')
    track=[(.71,.054),(.716,.104),(.74,.136),(.805,.158),(.843,.168)]
    def streak(u,v):
        k=min(3,int(v*4))
        z,r=track[k];Z,R=track[k+1];t=v*4-k
        a=pi+(u-.5)*.415
        q=r+(R-r)*t-.00125
        return 4.958+q*spow(cos(a),.72),8+1.24*q*spow(sin(a),.72),z+(Z-z)*t+.0007
    surface('oxide',streak,24,20,rev=True)

