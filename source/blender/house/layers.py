"""Object-space paint, oxide, floor finish and paper age maps for the shell.
Run with the project Python via tools/gate.py build. Map names distinct from
the first publication so the lightmap builder can still use it during tests.
"""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
from surfaces import *
import surfaces
R=json.loads((HERE.parents[1]/'plan.json').read_text(encoding='utf-8-sig'))['rooms']
def stream(seed):
    global rnd
    rand(seed);rnd=surfaces.rg
def grain(n,k,elong=1.):
    # Scatter and blur, no interpolated lattice at bristle scale.
    w,h=(n,n) if type(n)==int else n
    f=1 if k<=4 else round(k/2)
    a=rnd.standard_normal((max(3,h//f),max(3,w//f)),dtype='f')
    return stan(rs(cv.GaussianBlur(a,(0,0),max(.3,k/f),sigmaY=min(24,k*elong/f)),(w,h)))
def bell(x,y,a,b,w,h):return np.exp(-(((x-a)/w)**2+((y-b)/h)**2))
def mix(a,b,t):return a+(b-a)*rgb(sat(t))
def lacquer(n):
    x,y=xy(n)
    w,h=x.shape[::-1]
    drift=fld(n,95)*1.38+fld(n,155)*2.8
    u=x*w-.5+drift;v=(1-y)*h-.5
    def bristles(k,run):
        a=stan(fld(n,k,run))
        return cv.remap(a,u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
    comb=bristles(1.14,154)*.62+bristles(2.3,85)*.43+bristles(6.,26)*.54
    dust=grain(n,.7)
    under=bristles(20.,8)
    a=comb*1.75+under*2.1+dust*1.03
    c=np.array([211.,198.,173.],'f')+rgb(a)
    r=86.-comb*3.7+under*2.5+dust*2.2
    h=comb*.19+under*.33+dust*.024
    return c,r,h
def knocks(n,x,y,where):
    # Physical abrasion ellipses in millimetres. Tiny overlaps expose the
    # previous coats, flattened on a scar's outer rim. No global threshold.
    q=np.full_like(x,-4)
    for a,b,w,h,angle in where:
        f=math.radians(angle)
        xx=(x*1000-a);yy=(y*1000-b)
        mask=1-((xx*math.cos(f)+yy*math.sin(f))/w)**2-((yy*math.cos(f)-xx*math.sin(f))/h)**2
        np.maximum(q,mask,out=q)
    t=grain(n,3.2)*.26+grain(n,1.1)*.24+grain(n,.45)*.14
    return q+.92*t
def chip(c,r,h,q,n):
    a=sat((q+.35)*2.3);b=sat((q+.02)*2.5);d=sat((q-.40)*2.7)
    flecks=rgb(grain(n,.67)*10+fld(n,2,6)*12)
    c=mix(c,np.array([176,144,91],'f')+flecks,a)
    c=mix(c,np.array([89,103,80],'f')+flecks,b)
    c=mix(c,np.array([99,60,35],'f')+flecks,d)
    rim=sat(a-b)
    return c+rgb(rim*12),r+62*a,h-a*.51-b*.42-d*.62+rim*.42
def joinery():
    stream(582)
    n=1024
    c,r,h=lacquer(n);setmaps('enamel',c,r,h,.63)
    # Narrow, mortised lock board, 0.50 mm per texel in both directions.
    n=(256,4096);x,y=xy(n);x*=.128;y*=2.08
    c,r,h=lacquer(n)
    oil=stan(g(read('scans/Smear*Rough*',1024)))
    a=rs(oil,(1024,4096))[:,62:318]
    marks=grain(n,3.5)*.09+grain(n,13)*.13+grain(n,1)*.04
    touch=bell(x,y,.071,.944,.053,.092)
    heel=bell(x,y,.048,1.251,.042,.07)
    for i in range(4):heel+=.48*bell(x,y,.015+.021*i,1.331+.024*math.sin(i*.96),.010,.041)
    grease=sat((touch+heel*.78)*(.82+.17*a+marks))
    rub=sat((touch+heel*.74)*(.86+.08*a+marks*.42))
    edge=np.maximum(abs(x-.072)-.0239,abs(y-.912)-.099)
    rim=np.exp(-np.abs(edge)/.0038)
    stain=sat(.34*grease+.37*rim+.14*np.exp(-y/.102))
    c=mix(c,np.array([81,64,49],'f'),stain)
    r+=-41*rub+22*rim
    cracks=np.zeros_like(x)
    for u in (.197,.891,1.023,1.527,1.633):
        cracks+=sat(1-abs(y-u+.00029*grain(n,5))/.00064)*sat((x-.113)*98)
    cracks+=sat((x-.1226)*720)*.84
    c-=rgb(cracks*57);h-=cracks*.9
    scars=[(.8,963,4,13,-8),(.3,974,2,10,2),(.2,930,2.5,9,0),(2,922,2.2,4.6,14),
           (.4,1010,1.8,5,2),(.6,1289,2,8,4),(1,491,2.6,13,6),(.2,464,4,17,-6),
           (5,462,3,6,8),(.5,106,3.3,10,4),(2,95,5,9,-14),(.1,34,7,17,5),
           (96,871,2.8,4,6),(95,877,2.7,2,5),(48,979,2,4,-17),(50,983,2,2,4),
           (49,837,2.1,4,-5),(60,814,6,2,3),(81,811,2,1.7,0),(99,911,1.5,2.2,0)]
    q=knocks(n,x,y,scars)
    c,r,h=chip(c,r,h,q,n)
    setmaps('lockboard',c,r,h,.77)
    # Painted stop on each latch side, with a long scrape and a worn heel.
    n=(256,2048);x,y=xy(n);x*=.128;y*=2.08
    c,r,h=lacquer(n)
    q=knocks(n,x,y,[(1,958,3.9,14,2),(1,939,2.2,8,-5),(.5,912,2,8,3),(1,1004,2,5,1),(.4,448,2,13,3),(.2,73,4,32,5)])
    m=bell(x,y,0,.946,.021,.109)
    c-=rgb(m*26);r-=m*16
    setmaps('stop',*chip(c,r,h,q,n),.74)
    # Broad bottom rail. Dirty foot scuffs and a few dings on its lowest edge.
    n=(2048,512);x,y=xy(n);x*=.8;y*=.2
    c,r,h=lacquer(n[::-1]);c=c.swapaxes(0,1);r=r.T;h=h.T
    q=knocks(n,x,y,[(76,19,19,3,3),(30,17,6,2,0),(374,17,18,5,2),(392,21,5,3,12),(280,62,6,1.2,27),(281,60,8,1.3,30),(516,18,10,4,0)])
    shoe=sat(bell(x,y,.344,.053,.136,.045)*(.5+grain(n,11)*.16+grain(n,3)*.12)+np.exp(-y/.054)*.57)
    c-=rgb(shoe*48);r+=shoe*32
    setmaps('lowrail',*chip(c,r,h,q,n),.71)
if 'wood' in sys.argv:joinery()

def metal():
    stream(719)
    n=(256,1024);x,y=xy(n);x=x*.056-.028;y=y*.236+.794
    p=grain(n,1.5)*.25+grain(n,7)*.18+grain(n,.65)*.10
    rim=np.exp(-((abs(x)-.020)/.0038)**2)
    corner=sat((abs(y-.912)-.067)*23)*(.59+.29*rim)
    fan=np.hypot(x,abs(y-.912)-.095)
    flutes=bell(x,y,0,1.011,.011,.012)+bell(x,y,0,.812,.011,.012)
    collar=np.hypot(x,y-.954)
    key=np.hypot(x,y-.874)
    recess=np.exp(-((collar-.021)/.002)**2)+np.exp(-((key-.006)/.0026)**2)+np.exp(-((fan-.016)/.0025)**2)
    edge=sat(.69*rim+.6*corner+.59*flutes+.71*recess)
    oxide=sat(edge*(.98+p))
    high=sat((1-rim)*(.86+fld(n,15)*.22))
    scratch=np.zeros_like(x)
    for _ in range(261):
        a,b=rnd.integers(0,256),rnd.integers(0,1024)
        r=rnd.uniform(3,48);f=rnd.normal(-.29,.64)
        cv.line(scratch,(a,b),(int(a+r*math.cos(f)),int(b+r*math.sin(f))),float(rnd.uniform(.08,.8)),1)
    scratch=cv.GaussianBlur(scratch,(3,3),.53)
    marks=grain(n,.54)*3.3+fld(n,1.8,28)*4+grain(n,21)*5.4
    c=np.array([203.,160.,91.],'f')+rgb(marks+scratch*18+high*17)
    c=mix(c,np.array([54.,40.,22.],'f'),oxide)
    c=mix(c,np.array([70.,95.,73.],'f'),sat((p-.41)*3)*oxide)
    r=78+oxide*65-high*19+marks*.72+scratch*26
    h=grain(n,19)*1.33+grain(n,2)*.066+grain(n,.58)*.067-scratch*.45-oxide*.31
    setmaps('pressed',c,r,h,.58)
    n=512
    p=grain(n,1)*1.5+grain(n,9)*5+grain(n,41)*7
    scratch=grain(n,1.1,13)*.086
    setmaps('alloy',np.array([190.,146.,81.],'f')+rgb(p+scratch*12),73+p+scratch*28,grain(n,.58)*.051+grain(n,11)*.64-scratch*.21,.63)
    # The continuous glossy rubbed strip follows the crown of the rail.
    n=1024
    c=read('scans/oak_veneer_01_Diffuse*.jpg',n)
    oak=stan(g(c));p=grain(n,12)*2.2+grain(n,1)*1.1
    t=stan(g(read('scans/Smear*Rough*',n)))
    setmaps('palm',np.array([64.,35.,21.],'f')+rgb(oak*11+p),47+oak*4+t*6+p,oak*.052+t*.025+grain(n,13)*.69,.53)
    n=256
    x,y=xy(n);x=(x-.5)*.08;y=(y-.5)*.125
    film=sat(.64*np.exp(-np.maximum(0,np.minimum(.035-abs(x),.057-abs(y)))/.004)+.55*bell(x,y,-.003,-.002,.019,.022))*(.8+grain(n,3)*.16+grain(n,.8)*.19)
    c=np.array([219.,207.,178.],'f')+rgb(grain(n,1)*2.8-64*film)
    setmaps('toggle',c,69+film*48+grain(n,1.4)*4,grain(n,1.4)*.059-film*.12,.62)
if 'metal' in sys.argv:metal()

def box(x,y,X,Y,w,h,blur=.008):
    return sat(.5-np.maximum(abs(x-X)-w*.5,abs(y-Y)-h*.5)/blur)
def agedpaper():
    stream(1403)
    n=1024
    stock=stan(g(scan('white_plaster_02',n)))
    fibre=grain(n,.47)*.43+grain(n,1.18)*.26+grain(n,5)*.2
    for name in ('paper','floral','kitchen','living','sewing'):
        a=cv.imread(str(dst/(name+'_c.jpg')))[:,:,::-1].astype('f')
        ink=stan(g(a))
        # Make the pattern a little washed and lower contrast than the paper.
        c=a*.91+.09*np.array([202,187,167],'f')+rgb(fibre*2.06)
        r=np.clip(222+ink*3+fibre*4.3+stock*1.2,206,239)
        setmaps('rag_'+name,c,r)
    norm('laid',fibre*.081+grain(n,8)*.48+stock*.053+grain(n,33)*1.21,1.)
    for i,name in enumerate(['hall','landing','nana','living','sewing','kitchen']):
        w=2048 if name in ('hall','landing','nana') else 1024
        n=(w,1024)
        u,v=xy(n)
        x0,y0,x1,y1=R[name]['rect'];H=R[name]['h']
        side=(u>=.5).astype(int)+2*(v>=.5).astype(int)
        span=np.where(side<2,y1-y0,x1-x0).astype('f')
        x=((u*2)%1)*span;y=((v*2)%1)*H
        X=x+np.where(side<2,y0,x0).astype('f')
        dust=noise(n,[(1,.41),(3,.43),(10,.43),(32,.64),(70,.45)])
        seam=(x+.0007*fld(n,26))%.53
        line=-(1-.31*fld(n,7,5))*sat(1-seam/.007)*7+sat(1-abs(seam-.008)/.006)*2
        edges=np.minimum(np.minimum(x,span-x),np.minimum(H-y,y))
        foot=np.exp(-y/.32)
        smoke=np.exp((y-H)/.55)
        fade=(side=={'hall':3,'nana':3,'landing':0,'living':1,'kitchen':2,'sewing':2}[name])*bell(x,y,np.mean([x1-x0,y1-y0])*.5,1.3,1.37,1.36)
        t=128+line+dust*1.65-9*np.exp(-edges/.088)-foot*(9+1.8*dust)+7*fade
        t+=np.sin(x*24.323+.14*dust)*.62
        warm=foot*4+smoke*(10+1.8*dust)-4*fade
        rough=dust*1.85+smoke*4+foot*5
        switches={'hall':[(0,.81,1.22),(0,5.47,1.22)],'landing':[(0,3.05,1.22)],'nana':[(1,2.95,1.24)],'kitchen':[(1,6.76,1.22)],'living':[(1,2.35,1.22)],'sewing':[(1,6.75,1.21)]}
        for wall,a,b in switches[name]:
            marks=(side==wall)*(bell(X,y,a,b,.093,.132)*.75+.59*box(X,y,a,b,.097,.142,.056))
            t-=marks*(15+dust*3.5);warm+=marks*7;rough-=marks*6
        if name in ('hall','landing'):
            # The body grazes the outside wall at a height set by each tread.
            dh=y+R[name]['z']-(1.34+(X-1.705)*.787)
            shoulders=(side==1)*np.exp(-(dh/.20)**2)*sat((X-1.2)*2)*sat((5.7-X)*2)
            t-=shoulders*(11+dust*3);warm+=shoulders*3;rough-=7*shoulders
            for sideid,pos in [(0,1.02),(0,2.275),(0,5.37),(1,5.82),(3,4.825)]:
                for j in range(6):
                    a=pos+rnd.uniform(-.153,.153);b=.203+rnd.uniform(-.039,.034)
                    stroke=bell(X,y+(X-a)*rnd.uniform(-.24,.22),a,b,rnd.uniform(.016,.065),rnd.uniform(.003,.009))
                    t-=stroke*(side==sideid)*(18+dust*5)
            for wall,a,b in [(0,1.82,1.734)] if name=='hall' else [(0,4.15,1.57)]:
                ghost=box(X,y,a,b,.286,.376,.008)*(side==wall)
                t-=ghost*(10+dust*1.7);warm-=ghost*2.1
            if name=='hall':
                p4=box(X,y,2.825,2.336,.302,.215,.005)*(side==1)
                t+=p4*7;warm-=p4*2
                # Run below a leaking upstairs riser, continuing the ceiling mark.
                near=(side==0);fall=H-y
                tracer=X-1.356-.0038*np.sin(fall*19)-.0023*fld(n,12)
                seep=near*(.65*bell(X,y,1.39,H,.157,.115)+np.exp(-(tracer/.008)**2)*sat((.52-fall)*18)*.71)
                seep+=near*bell(X,y,1.41,H-.12,.076,.185)*.72
                t-=seep*(13+3.1*dust);warm+=seep*(21+3*dust)
            else:
                p5=box(X,y,4.325,.481,.273,.196,.005)*(side==1)
                t+=p5*6;warm-=p5*1.5
        if name in ('nana','living'):
            heat=(side==2)*bell(X,y,2.15,.48,.66,.456)
            t-=heat*(12+fld(n,9,6)*4.1);warm+=heat*12
        if name=='living':t-=(side==3)*bell(X,y,3.725,1.01,.345,.139)*(11+3*dust)
        if name=='kitchen':
            cook=(side==0)*bell(X,y,8.78,1.36,.42,.46)
            t-=cook*(10+2*dust);warm+=cook*14
        save('age_'+name+'_m.png',np.dstack((t,t-warm*.39,t-warm,np.clip(128+rough,119,150))))
if 'paper' in sys.argv:agedpaper()

def graphite():
    stream(191)
    # Small, individually written entries. Control points in units of cap height.
    pen={'L':'17 16 15 04 03 02 01 00 20 40','u':'06 04 02 11 21 33 45 46 42 41 50','c':'45 36 15 04 02 11 21 42','y':'06 05 03 12 22 35 46 44 4-1 3-3 2-4 0-4 0-3 1-2 3-1 51',
         'E':'48 28 18 07 06 03 02 01 10 40/14 24 34','d':'34 25 15 03 01 11 21 33 48 49 48 35 32 40 50',
         '1':'16 28 20 20','9':'45 34 14 05 06 27 37 46 45 32 10','7':'07 17 47 36 24 12 10/14 33','6':'47 37 26 14 03 01 10 30 42 43 34 14 03',
         '8':'33 15 06 17 37 46 35 24 03 02 11 20 41 42 33','2':'05 16 27 37 46 45 33 11 00 30 40','3':'06 27 37 46 35 24 34 43 42 31 20 11 00',
         '4':'27 16 03 13 43 43/36 31 30','5':'47 17 14 24 33 42 31 20 00','0':'17 06 03 01 10 20 42 45 37 27 16'}
    alpha=np.zeros((4096,256),'uint8')
    for j,(name,z) in enumerate([('Lucy 1978',.904),('Lucy 1979',.969),('Ed 1981',1.043),('Lucy 1982',1.197),('Ed 1983',1.237),('Ed 1984',1.297),('Lucy 1985',1.384),('Ed 1986',1.46)]):
        x=rnd.uniform(8,20);y=4096-(z-.828)/.704*4096
        slope=rnd.uniform(-.074,.055)
        k=rnd.uniform(135,217)
        cv.polylines(alpha,[np.int32([(q,y+q*slope*.43+rnd.uniform(-1.4,1.4)) for q in range(int(x),int(rnd.uniform(112,244)),14)])],False,k,3,cv.LINE_AA)
        y-=rnd.uniform(9,17)
        for ch in name:
            if ch==' ':x+=11;continue
            w=rnd.uniform(3.04,3.85);h=rnd.uniform(4.1,5.3);slant=rnd.uniform(.37,1.35)
            for path in pen[ch].split('/'):
                pts=[]
                for p in path.split():
                    a,b=int(p[0]),int(p[1:])
                    pts.append([x+a*w+slant*b+rnd.uniform(-1,1),y-b*h+slope*x+rnd.uniform(-1,1)])
                cv.polylines(alpha,[np.int32(pts)],False,k,2 if j%3 else 3,cv.LINE_AA)
            x+=w*6.2
    n=(256,4096)
    v=grain(n,.61)
    save('pencil_c.png',np.dstack((62+v*6,55+v*6,52+v*6,alpha*(.93+.19*v))))
if 'graphite' in sys.argv:graphite()

def worn_oak():
    stream(432)
    n=2048
    light=stan(g(scan('oak_veneer_01',n)))
    dark=stan(g(scan('oak_veneer_05',n))).T.copy()
    stain=stan(g(read('scans/Smear*Rough*',n)))
    pore=stan(g(scan('oak_veneer_01',n,'Rough')))
    thread=grain(n,.48,12)*.58+fld(n,1.4,31)*.29
    t=light*.93+dark*.24+thread*.24
    # Minute gouges and wire brush damage following the fibres. Larger
    # chair scars are in world space, crossing the joins between boards.
    grunge=np.zeros((n,n),'f')
    for i in range(1280):
        x,y=rnd.integers(0,n,2)
        p=rnd.uniform(.13,1.05)
        f=rnd.uniform(-1,1) if i%4 else rnd.uniform(-3,3)
        a=rnd.uniform(5,74)
        cv.line(grunge,(x,y),(int(x+math.sin(f)*a),int(y+math.cos(f)*a)),p,1)
    sc=cv.GaussianBlur(grunge,(3,3),.414)
    c=np.array([132,90,57],'f')+rgb(15.7*t+grain(n,.52)*3.7+stain*2.9+sc*29)*np.array([1,.893,.713],'f')
    r=69+4*stain+7*pore+thread*3.3+sc*46
    height=pore*.106+t*.14+thread*.11-sc*.53+grain(n,14)*.5
    setmaps('strip',c,np.clip(r,47,108),height,.83)
    # No secondary scratches on the satin and dark timber either.
    setmaps('walnut',np.array([87,50,32],'f')+rgb(rs(t,1024)*12),rs(67+6*stain+6*pore,1024),rs(height,1024),.52)
    for floor in ['oak','oakup']:
        n=2048;x,y=xy(n);x*=7.20;y*=10.20
        dirt=grain(n,1)*.29+fld(n,7)*.43+fld(n,24)*.58+fld(n,63)*.36
        def path(a,b,c,d,w):
            stay=sat(((x-a)*(c-a)+(y-b)*(d-b))/((d-b)**2+(c-a)**2))
            return np.exp(-(((x-a-(c-a)*stay)/w)**2+((y-b-(d-b)*stay)/w)**2))
        if floor=='oak':
            strokes=[(5.39,.4,5.42,2.06,.37),(5.4,1.43,6.38,1.43,.37),(5.41,1.94,5.48,5.86,.39),(5.46,5.92,4.32,6.14,.387),(5.43,3.3,2.21,3.04,.396),(3.53,3.086,3.648,4.3,.35)]
            chairs=[(4.932,1.9,1.683),(3.72,4.2,.15),(1.15,2.8,1.1)]
        else:
            strokes=[(6.54,5.81,5.41,5.97,.406),(5.441,6.06,5.35,2.41,.35),(5.4,2.42,2.08,2.5,.41),(2.16,2.53,2.12,4.25,.29),(5.44,6.1,3.096,6.08,.39)]
            chairs=[(3.03,3.4,.12),(1.493,7.313,2.1)]
        traffic=np.maximum.reduce([path(*s) for s in strokes])
        fray=sat((traffic*(.9+dirt*.21+grain(n,1)*.07)-.43)*2.3)
        wear=np.clip(.48*traffic+.52*fray,0.,1.)
        fibre=grain(n,.9,4.3)
        worn=sat(wear*(.87+.16*fibre+.17*fld(n,4,3.6)))
        gloss=np.zeros_like(x)
        for a,b,ang in chairs:
            for i in (-1,1):
                for j in (-1,1):
                    for _ in range(3):
                        m=a+i*.202+rnd.uniform(-.013,.013);k=b+j*.21+rnd.uniform(-.029,.029)
                        f=ang+rnd.uniform(-.06,.06);l=rnd.uniform(.12,.45)
                        point=lambda u,v:(round(u*n/7.2),round(n-v*n/10.2))
                        cv.line(gloss,point(m,k),point(m+math.sin(f)*l,k-math.cos(f)*l),float(rnd.uniform(.35,.89)),1)
        # The undercoat goes grey when the amber finish is worn through.
        grain_age=grain(n,1.6)*.68+fld(n,3)*.54
        value=dirt*2.6+grain_age*2.7+gloss*18-worn*(4.3+grain_age*2.2)
        t=128+value
        a=127.+worn*(67+grain_age*8)+gloss*38+value*1.46
        save('age_'+floor+'_m.png',np.dstack((t-worn*13,t+12*worn,t+49*worn,a)))
if 'oak' in sys.argv:worn_oak()

def plaster():
    stream(1708)
    n=1024
    dust=grain(n,.68)
    stock=stan(g(scan('white_plaster_02',n)))
    wave=grain(n,32)
    c=np.array([219,214,203],'f')+rgb(dust*1.1+stock*.49+wave*.41)
    r=232+3*dust+stock*2
    setmaps('calcimine',c,r,stock*.051+wave*3.6+grain(n,8)*.26+dust*.039,.83)
    for key in ['plaster','skim']:
        n=2048
        x,y=xy(n);x*=7.2;y*=10.2
        f=grain(n,1.2)*.41+fld(n,7)*.42+fld(n,24)*.51
        value=128+f*.36
        tea=np.zeros_like(x)
        if key=='plaster':
            wet=np.hypot((x-4.887)/.253,(y-1.381)/.182)+f*.061+fld(n,11)*.072
            rim=np.exp(-((wet-.96)/.071)**2)*.75+.27*np.exp(-((wet-1.13)/.051)**2)
            tea=(.57*sat((1.01-wet)*3)+rim)*sat(.83+.24*f)
            value-=tea*13
        px,py=(5.46,1.68) if key=='plaster' else (5.78,5.92)
        patch=box(x+.011*f,y+.008*f,px,py,.392,.55,.078)
        value+=2.72*patch+np.sin((x+f*.004)*46)*patch*.41
        # Trace nonrepeating, hairline fractures in world space.
        fissure=np.zeros_like(x)
        def fracture(a,b,angle,N,val):
            pts=[]
            for i in range(N):
                pts.append((int(n*a/7.2),int(n*(1-b/10.2))))
                angle+=rnd.uniform(-.134,.131)
                a+=.025*math.cos(angle)+rnd.uniform(-.004,.004)
                b+=.025*math.sin(angle)+rnd.uniform(-.004,.004)
                if i==N//2 and N>11:fracture(a,b,angle+.78,10,val*.54)
            cv.polylines(fissure,[np.int32(pts)],False,val,1)
        for a,b,f0 in ([(4.922,1.463,.32),(1.393,3.724,1.23),(3.68,7.84,2.21),(5.22,4.75,2.66)] if key=='plaster'
                        else [(4.972,4.156,.84),(1.33,2.568,-1.1),(3.015,8.11,1.75)]):
            fracture(a,b,f0,26,9.)
        value-=fissure*(1.-box(x,y,5.05,1.47,1.07,.58,.08))
        save('age_'+key+'_m.png',np.dstack((value,value-11*tea,value-21*tea,128+patch*3+tea*4+f*1.2)))
if 'plaster' in sys.argv:plaster()

def casing_age():
    stream(511)
    n=512
    x,y=xy(n);z=y*6.41-.255
    f=grain(n,7)*1.35+grain(n,28)*1.51+grain(n,1.2)*.58
    valley=np.minimum(abs(z),abs(z-2.95))
    grime=np.exp(-valley/.169)*(.7+.18*f)
    t=128+f*.78-grime*10
    save('age_cream_m.png',np.dstack((t,t-.7*grime,t-2.6*grime,128+grime*14+f*1.16)))
if 'casing' in sys.argv:casing_age()

def tide_line():
    # Local high resolution mineral edge and hairline through the hall repair.
    stream(37012)
    n=(2048,1024)
    X,Y=xy(n);x=X*1.18+4.703;y=Y*.59+1.115
    spot=grain(n,.78)*.6+grain(n,3.6)*.32+grain(n,19)*.44+fld(n,81)*.54
    d=np.hypot((x-4.887)/.253,(y-1.381)/.182)+.017*spot+.064*fld(n,43)
    wet=np.exp(-abs(d-.972)/.043)*.22+np.exp(-abs(d-1.016)/.011)*.20+np.exp(-abs(d-1.107)/.012)*.16
    wet=sat(wet*(.78+spot*.55))*sat(8*X)*sat(7*Y)*sat(7*(1-Y))
    a=np.zeros_like(x,dtype='uint8')
    def pencil(u,v,l,f,w,level):
        k=0
        for i in range(l):
            k=k*.72+rnd.normal(0,.15);f+=rnd.normal(0,.031)
            d=rnd.uniform(4,16)
            p=u+d*math.cos(f+k);q=v+d*math.sin(f+k)+rnd.uniform(-1.1,1.1)
            cv.line(a,(round(u),round(v)),(round(p),round(q)),int(rnd.uniform(107,193)*sat((l-i)/13)*level),1 if i>l*.6 else w,cv.LINE_AA)
            if i in (23,49,86) and level>.9:pencil(u,v,rnd.integers(17,46),f+rnd.choice([-1,1])*.75,1,.67)
            u,v=p,q
    pencil(5,687,137,-.43,1,1.)
    pencil(503,884,44,-1.46,1,.64)
    crack=a.astype('f')*sat(37*X)*.81
    save('fissure_c.png',np.dstack((112+spot*7-crack*.32,71+spot*5-crack*.14,36+spot*4+crack*.038,wet*228+crack)))
if 'edge' in sys.argv:tide_line()

def ceramic():
    stream(138)
    n=1024
    x,y=xy(n)
    cups=grain(n,1)*.35+grain(n,6)*.48+grain(n,29)*.57
    u=(x*4)%1;v=(y*4)%1
    # 147.5 mm glazed squares with a rounded cushion edge over a gritty joint.
    w=np.minimum.reduce((u,v,1-u,1-v))*.1475
    distance=w+grain(n,.64)*.000125
    bed=sat((.00176-distance)/.0007)
    edge=sat((distance-.0010)/.0035)
    rim=edge*edge*(3-2*edge)
    slope=grain(n,1.2)*.028+grain(n,9)*.18
    r=np.repeat(np.repeat(rnd.uniform(-1,1,size=(4,4)),256,axis=0),256,axis=1)
    surface=rim*2.3+np.sin(u*np.pi)*np.sin(v*np.pi)*.71+slope+bed*grain(n,.58)*.17
    cloud=np.array([144,160,140],'f')+rgb(3.5*cups+r*5.5+rim*4)
    c=mix(cloud,np.array([100,102,91],'f')+rgb(8*cups+6*grain(n,.64)),bed)
    setmaps('celadon',c,76+bed*114+cups*4+r*5,surface,1.)
if 'ceramic' in sys.argv:ceramic()
