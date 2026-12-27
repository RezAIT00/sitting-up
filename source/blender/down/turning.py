"""Small turned profiles and fitted skirting in the front room."""
def table_base():
    # A glossy ginger jar with a spun foot, a separate cap and an old brass ring.
    profile=[(0,.079),(.003,.092),(.007,.104),(.012,.106),(.022,.106),(.026,.104),(.028,.093),
             (.033,.09),(.038,.087),(.043,.082),(.05,.081),(.061,.082),(.071,.087),
             (.083,.095),(.098,.105),(.118,.117),(.138,.126),(.159,.132),(.181,.1355),
             (.205,.136),(.229,.134),(.25,.129),(.267,.122),(.285,.111),(.298,.098),
             (.31,.082),(.324,.062),(.337,.05),(.348,.045),(.355,.044),(.363,.045),
             (.372,.048),(.38,.055),(.387,.061),(.393,.061),(.395,.059),(.398,.044),(.399,.024)]
    lathe((0,0,0),profile,'teal',48)
    lathe((0,0,.396),[(0,.056),(.005,.057),(.008,.052),(.015,.028),(.019,.023),(.023,.02),(.026,.009)],'bronze',32)
    saved=random.getstate()
    hoop((0,0,.024),.105,.0018,'gold',n=49)
    hoop((0,0,.393),.06,.0013,'bronze',n=33)
    random.setstate(saved)
def pinion():
    # Glass is 35 mm from the face origin, second hand sits at 26 mm.
    with at((0,-.025,0),(pi/2,0,0)):
        lathe((0,0,0),[(0,.008),(.001,.0102),(.002,.0107),(.004,.0106),(.005,.01),(.006,.008),(.007,.005),(.0075,.00005)],'gold',32)
        lathe((0,0,.0071),[(0,.0024),(.0005,.0025),(.00083,.0019),(.00095,.00012)],'bronze',24)
def tucked_cover():
    # Around all three sides in one unbroken sheet. The bead curves back
    # underneath the rails and is hidden around the two end returns.
    def panel(u,v):
        d=(u-.5)*3.727
        s=-1 if d<0 else 1
        a=abs(d)
        corner=1
        if a<.949:
            x,y,nx,ny=d,-.433,0,-1
            corner=exp(-((a-.846+.13*v)/.046)**2)
        elif a<.949+pi*.03:
            t=(a-.949)/.06
            nx=s*sin(t);ny=-cos(t)
            x,y=.949*s+.06*nx,-.373+.06*ny
        else:
            x,y,nx,ny=s*1.009,-.373+a-.949-pi*.03,s,0
            corner=exp(-((a-1.288-.056*v)/.029)**2)
        i=round(v*10)
        z=[.089,.081,.083,.093,.119,.155,.189,.235,.258,.276,.292][i]
        delta=[-.057,-.051,-.043,-.019,-.001,.004,.004,.004,.005,.009,.013][i]
        # Ripple along the base, small creases at the two end turns.
        cr=.0022*sin(37*d+v*5)+.0017*cos(69*d-v*7)+.0018*sin(19*d-v*4)
        gap=delta+.0034+(.005+.014*corner)*sin(v*pi)**2+cr
        return (x+gap*nx,y+gap*ny,z+.0021*sin(39*d+v)+.0013*cos(12*d-v))
    saved=random.getstate()
    grid(196,10,panel,'plastic',uvfn=lambda u,v:(6.87*u,v*.51))
    tube([panel(i/196,.4) for i in range(197)],.0017,'plastic',4)
    tube([panel(i/196,.4) for i in range(197)],.00061,'cream',3)
    for u in [.21,.352,.651,.789]:
        tube([panel(u,j/10) for j in range(11)],.00125,'plastic',4)
    random.setstate(saved)
    for _ in range(26):random.random()
def china_pair(j,h):
    # The two ceramic musicians stay separate from the five figures in the hutch.
    saved=random.getstate()
    def gown(u,v):
        a=u*tau
        t=round(v*12)
        rad=[.028,.033,.035,.034,.033,.031,.024,.021,.019,.021,.023,.016,.008][t]
        s=[0,.009,.03,.065,.136,.22,.481,.568,.669,.798,.885,.937,1][t]
        r=rad*(1+(.021+.079*(1-s))*cos(9*a+v)+.021*cos(4*a+1.9*j+v))
        return (r*cos(a),r*sin(a),h*s)
    grid(36,12,gown,'bone',True)
    tube([gown(i/36,3/12) for i in range(37)],.0011,'gold',3)
    tube([gown(i/36,8/12) for i in range(37)],.00105,'gold',3)
    with at((0,-.001,h+.014),(.21,(-.15 if j else .174),(.2 if j else -.16))):
        ball((0,0,0),(.038,.033,.043),'bone',n=14)
        ball((0,.004,.008),(.043,.033,.037),'honey',n=14)
        for i in range(11):
            a=tau*i/11
            ball((.016*cos(a),.014*sin(a),.014+.002*sin(i*5)),(.012,.012,.013),'honey',n=7)
        for s in [-1,1]:
            tube([(s*.004,-.0161,.0007),(s*.007,-.0159,.0001),(s*.009,-.0149,.001)],.00059,'ebony',3)
            ball((s*.01,-.013,-.0035),(.004,.001,.002),'terracotta',n=6)
        ball((0,-.016,-.002),(.0038,.0036,.004),'bone',n=6)
        ball((0,-.0156,-.0075),(.004,.001,.003),'red',n=6)
        hoop((0,.009,.027),.024,.0016,'gold',(-.27,.16,-.21),n=26)
    for s in [-1,1]:
        for t in range(5):
            a=s*(.631+.21*t)
            ball((s*(.027+.0024*t),.013+.002*t,h+.012-.0086*t),(.014,.009,.073-.008*t),'bone',(0,a,0),n=9)
        tube([(s*.016,0,h-.014),(s*.022,-.009,h-.025),(s*.021,-.019,h-.033),(s*.012,-.025,h-.025)],
             [.008,.01,.009,.007],'bone',8)
        ball((s*.012,-.0326 if j else -.028,h-.025),(.011,.011,.012),'bone',n=10)
    if j:
        for s in (-1,1):box((s*.009,-.031,h-.017),(.019,.004,.025),'gold',.001,(.08,0,s*.37))
    else:
        rod((-.016,-.027,h-.035),(.029,-.038,h+.007),.0045,'gold',8)
        ball((.021,-.028,h-.004),(.021,.012,.029),'honey',(0,.752,0),9)
    random.setstate(saved)
    for _ in range(2):random.random()
