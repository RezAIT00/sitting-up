"""Bake PBR sets and object-space age masks. Run via python -I tools/gate.py build -- python -I blender/house/surfaces.py."""
from pathlib import Path
import sys,os,math
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
import cv2 as cv, numpy as np
cv.setNumThreads(2)
HERE=Path(__file__).resolve().parent
src=HERE.parents[1]/'downloads/HOUSE'
dst=HERE/'maps'
def rand(seed): global rg; rg=np.random.default_rng(seed)
def u8(a):return np.clip(a,0,255).astype('uint8')
def sat(a):return np.clip(a,0.,1.)
def rs(a,s):
    return cv.resize(a,(s,s) if type(s)==int else s,interpolation=cv.INTER_AREA if a.shape[0]> (s if type(s)==int else s[1]) else cv.INTER_CUBIC)
def read(p,n=0):
    a=cv.imread(str(next(src.glob(p))),cv.IMREAD_COLOR)[:,:,::-1]
    return (rs(a,n) if n else a).astype(np.float32)
def save(p,a):
    a=u8(a)
    if a.ndim>2:a=a[:,:,[2,1,0,3] if a.shape[2]==4 else [2,1,0]]
    assert cv.imwrite(str(dst/p),a,[cv.IMWRITE_JPEG_QUALITY,94] if p.endswith('.jpg') else [cv.IMWRITE_PNG_COMPRESSION,4])
def fld(n,k,d=1):
    w,h=(n,n) if type(n)==int else n
    a=rg.standard_normal((max(2,round(h/(k*d))),max(2,round(w/k))),dtype='f')
    return rs(a,(w,h))
def g(a):return a.mean(2)
def rgb(a):return a[:,:,None]
def xy(n):
    w,h=(n,n) if type(n)==int else n
    yy,xx=np.mgrid[0:h,0:w].astype('f')
    return (xx+.5)/w,1-(yy+.5)/h
def noise(n,levels):return sum(fld(n,k)*a for k,a in levels)
def norm(p,height,amt=1):
    y,x=np.gradient(height)
    v=np.dstack((-amt*x,amt*y,np.ones_like(x)))
    save(p+'_n.png',127.5+127.5*v/np.sqrt((v*v).sum(2,keepdims=True)))
def setmaps(p,c,r=None,h=None,k=.1):
    save(p+'_c.jpg',c)
    if r is not None:save(p+'_r.jpg',r)
    if h is not None:norm(p,h,k)
    print(p,flush=True)
def stan(a):
    return (a-a.mean())/max(.01,a.std())
def scan(name,n,slot='Diffuse'):return read('scans/'+name+'_'+slot+'_*.jpg',n)
def paper():
    rand(327)
    n=1024
    wall=scan('white_plaster_02',n)
    height=stan(g(wall))
    norm('wall',height+fld(n,12)*1.3+fld(n,1)*.6,.076)
    setmaps('plaster',[211,203,186]+rgb(height*5+fld(n,86)*3.5),172+height*8)
    # Reconcile the print at tile boundaries while retaining the imperfect registration.
    # Separate paper fibre and wall relief. Vertical seams belong in macro UV.
    for p,bounds,dims,tint,contrast in [('paper',(10,9,1037,1085),(.98,1.025),(195,179,149),.50),('floral',(0,0,1254,1254),(1.,1.),(216,199,175),.95)]:
        a=read(p+'.png')
        x,y,X,Y=bounds
        a=rs(a[y:Y,x:X],n)
        a=(a-a.mean((0,1)))*contrast+np.array(tint,'f')
        for axis in [0,1]:
            if axis:a=a.swapaxes(0,1).copy()
            diff=(a[0:2].mean(0)-a[-2:].mean(0))*.5
            for i in range(16):
                k=(1-i/16)**2
                a[i]-=diff*k
                a[-1-i]+=diff*k
            if axis:a=a.swapaxes(0,1)
        f=height*3.1+fld(n,1)*2.3+fld(n,28)*1.5
        setmaps(p,a+rgb(f),196+f*1.6+stan(g(a))*4)
    for p,col,ink in [('living',[181,177,142],[124,124,92]),('sewing',[201,185,158],[156,126,103]),('kitchen',[211,204,164],[156,155,114])]:
        x,y=xy(n)
        if p=='sewing': mask=np.maximum(sat((np.cos(x*2*np.pi*13)-.78)*4),.6*sat((np.cos(x*2*np.pi*39)-.95)*22))
        if p=='living': mask=sat((np.cos(x*2*np.pi*9)*np.cos(y*2*np.pi*7)-.89)*10)+.40*sat((np.cos((x*9+y*7)*2*np.pi)-.96)*25)
        if p=='kitchen':mask=.55*(np.cos(x*2*np.pi*12)>.3)+.35*(np.cos(y*2*np.pi*12)>.3)
        setmaps(p,np.array(col,'f')+rgb(mask)*(np.subtract(ink,col))+rgb(height*4.2))
def wood():
    rand(234)
    n=2048
    grain=stan(g(scan('oak_veneer_01',n)))
    growth=stan(g(scan('oak_veneer_05',n))).T.copy()
    worn=stan(g(scan('wood_table_worn',n)))
    scratches=stan(fld(n,1.2,31))*.28
    grease=stan(g(read('scans/Smear*Rough*',n)))
    dust=1.1*fld(n,2,19)+.35*fld(n,1)
    figure=(grain*.86+growth*.26+worn*.29)
    colour=rgb(figure*14+scratches*1.4+dust*2+grease*2.2)
    r=82+grease*12+scratches*5-figure*8+worn*7+dust*4
    h=figure+scratches*.15+dust*.25+fld(n,11,4)*.86
    setmaps('oak',colour*[1.1,.9,.61]+[117,76,50],r,h,.145)
    setmaps('rail',rgb(rs(colour[:,:,0],1024))*np.array([.74,.65,.49]).reshape(1,1,3)+[83,48,30],rs(64+grease*10+scratches*6-figure*6+worn*6,1024))
    # A skin of uneven old alkyd, ridges of the last brush coat under the dust.
    n=1024
    grain=rs(grain,n); scratches=rs(scratches,n)
    grime=rs(grease,n)*.42+fld(n,61)*.41+fld(n,9)*.26+rs(worn,n)*.68
    brush=fld(n,1.6,38)*.58+fld(n,4,22)*.52+fld(n,1)*.23+grain*.35+fld(n,22)*.42
    chips=sat((grime+fld(n,3)*.72+fld(n,1)*.52-3.38)*3)
    setmaps('paint',[214,200,174]+rgb(brush*3-grime*5-scratches*1.4-chips*86),
        100+brush*5+grime*13+chips*39+scratches*3,brush-chips*2.5-scratches*.08,.18)
    # Full height latch stile, U=0 always at the outer edge, lower V at the foot.
    n=(512,4096)
    x,y=xy(n);x*=.128;y*=2.08
    finger=stan(g(read('scans/Fingerprints*Opacity*',n)))
    dirt=fld(n,38)*.49+fld(n,5)*.43+fld(n,2)*.34+fld(n,160)*.72
    ring=np.exp(-((x-.071)**2/.0048+(y-.94)**2/.023))
    shoe=np.exp(-y/.15)
    a=fld(n,1.9,20)*.53+fld(n,7,15)*.46+fld(n,1)*.26+fld(n,33)*.72
    chipdepth=.0006+.0008*dirt+.0006*fld(n,10)+.0004*fld(n,3)+.0028*ring*(dirt+.3)+.004*shoe
    chips=sat((chipdepth-x)*5700)+sat((dirt+fld(n,3)*.52+ring*.86+shoe*.62-3.08)*4)*sat((.032-x)*80)
    bare=sat((chipdepth-x-.00075)*3300)+sat((chips-.75)*4)*.3
    stains=sat(ring*(.64+.21*dirt+.06*finger))*.77+shoe*.28+sat(dirt-1.35)*.1
    c=[214,200,174]+rgb(a*3.2-dirt*4)-rgb(chips)*[59,69,69]-rgb(bare)*[54,62,62]-rgb(stains)*[43,56,60]
    setmaps('stile',c,98+stains*43+finger*ring*8+a*4+dirt*8+chips*27,a*.65-chips*2.9-bare*2.4,.29)
def hardware():
    rand(824)
    n=1024
    patina=stan(g(scan('rusty_metal_04',n)))
    grit=stan(fld(n,1.2))*.37
    grease=stan(g(read('scans/Smear*Rough*',n)))
    fleck=noise(n,[(1,.35),(4,.55),(18,.51),(71,.7)])+.55*patina
    oxide=sat((fleck+.44)*.68)
    c=np.array([191,144,78],'f')-rgb(oxide)*[103,85,48]+rgb(grit*5+grease*4-patina*7)
    setmaps('brass',c,57+oxide*73+grit*6+grease*7+.6*patina,fleck+.58*oxide-.22*grit,.19)
    setmaps('iron',[95,85,73]+rgb(patina*19+grit*3)+rgb(oxide)*[14,0,-9],112+oxide*39+grit*5+patina*13)
    n=512
    x,y=xy(n)
    ripple=fld(n,62)*1.4+fld(n,13)*.25+fld(n,5)*.06
    norm('glass',ripple,.30)
    sm=stan(g(read('scans/Smear*Rough*',n)))
    save('glass_r.jpg',25+sm*6+fld(n,30)*2)
def misc():
    rand(891)
    for p,s,n,t in [('basement','mixed_brick_wall',1024,.73),('concrete','concrete_floor_worn_02',2048,.79),('bark','tree_bark_03',1024,.95),('rough','brown_planks_03',1024,1.0),('linen','rough_linen',1024,.88)]:
        setmaps(p,scan(s,n)*t,g(scan(s,n,'Rough')))
        save(p+'_n.png',scan(s,n,'nor_gl'))
    n=1024
    x,y=xy(n)
    grain=noise(n,[(1,.6),(3,.7),(9,.4),(38,.55)])
    tile=sat((np.maximum(abs((x*4)%1-.5),abs((y*4)%1-.5))-.484)*80)
    stone=[199,193,169]+rgb(grain*6-tile*74)
    setmaps('tiled',stone,84+grain*12+87*tile,grain*.2-tile*4,.24)
    diamonds=(((x+y)*5%1)>.5)^(((x-y)*5%1)>.5)
    setmaps('vinyl',[184,176,144]+rgb(grain*9-diamonds*24),96+grain*11+diamonds*14)
    # Met rug pile re-woven as a narrow, abraded continuous stair carpet
    n=(1024,2048)
    a=read('scans/447487.jpg')[105:3920,192:2417]
    a=rs(a,n)
    x,y=xy(n)
    hilo=stan(g(scan('rough_linen',n)))
    worn=np.exp(-((x-.53)/.31)**2)*(1+fld(n,44)*.18)
    c=a*[1.12,.71,.62]+[10,3,2]+rgb(hilo*7+worn*9)
    c=c*.83+[14,3,3]
    c=rs(np.concatenate((c,c[::-1]),0),n)
    setmaps('carpet',c,202+hilo*11+worn*5,hilo*.6+fld(n,1)*.42+stan(g(c))*.65,.47)
if __name__=='__main__':
    for func in [paper,wood,hardware,misc]:
        if len(sys.argv)==1 or func.__name__ in sys.argv:func()

def macros():
    rand(44)
    def macro(p,shade,rough,tobacco=0):
        save(p+'_m.png',np.dstack((128+shade,128+shade-tobacco*.45,128+shade-tobacco,128+rough)))
    def box(x,y,X,Y,w,h,blur=.008):
        return sat(.5-(np.maximum(abs(x-X)-w*.5,abs(y-Y)-h*.5))/blur)
    for p,w,h,H in [('hall',2.25,6.35,2.65),('nana',4.31,4.85,2.50),('landing',2.25,4.90,2.5)]:
        n=(2048,1024)
        u,v=xy(n)
        # quadrants west east south north
        d=(v<.5)
        x=(u*2%1)*np.where(d,h,w).astype('f')
        y=(v*2%1)*H
        length=np.where(d,h,w).astype('f')
        idx=np.floor(u*2)+2*np.floor(v*2)
        f=noise(n,[(1,.34),(3,.50),(9,.41),(25,.65),(65,.63)])
        seam=(x+fld(n,68)*.0015)%.527
        laps=-8*sat(1-seam/.008)+4*sat(1-abs(seam-.009)/.005)
        dist=np.minimum(np.minimum(y,H-y),np.minimum(x,length-x))
        ground=np.exp(-y/.39)
        shade=f*2.6+laps-(11+f*3.8)*np.exp(-dist/.090)-ground*(11+f*2)
        shade+=np.sin(x*5+y)*1.6
        stain=ground*(7+f*2)
        if p=='nana':
            heat=(idx==2)*np.exp(-((x-1.85)/.67)**4)*np.exp(-((y-.63)/.52)**2)
            stain+=heat*20;shade-=heat*(13+fld(n,6,6)*4)
        sx,sy,sid={'nana':(2.70,1.24,1),'landing':(1.35,1.22,0),'hall':(.56,1.22,0)}[p]
        smudge=np.exp(-(((x-sx)/.11)**2+((y-sy)/.20)**2))*(idx==sid)
        stain+=smudge*10;shade-=smudge*(18+fld(n,6)*4+f*3)
        ax,ay,wall={'nana':(.86,1.52,3),'landing':(2.48,1.56,0),'hall':(1.58,1.69,0)}[p]
        ghost=box(x,y,ax,ay,.306,.397,.006)*(idx==wall)
        shade-=ghost*9+box(x,y,ax,ay+.204,.014,.012,.004)*(idx==wall)*50
        stain+=ghost*4
        macro(p,shade,smudge*21+f*3,stain)
    n=(1024,2048)
    x,y=xy(n);x*=7.2;y*=10.2
    f=noise(n,[(1,.4),(4,.35),(11,.41),(23,.67),(49,.48)])
    t=np.exp(-((x-5.41-.12*np.sin(y*2))/.41)**2)*sat((6.6-y)*4)
    t+=np.exp(-((y-3.35)/.4)**2)*np.exp(-((x-4.33)/1.14)**2)
    t+=np.exp(-((y-2.53)/.54)**2)*np.exp(-((x-3.56)/1.49)**2)
    t=sat(t+f*.035)
    wall=np.minimum.reduce([abs(x-c) for c in [.25,4.63,6.95]]+[abs(y-c) for c in [.25,9.95]])
    age=np.exp(-wall/.16)
    macro('oak',5*t+f*3-13*age,16*t-5*age+f*10,age*6+t*4)
    # Ceiling, evaporation fronts and cracks around a repeatedly failed joint
    cr=np.zeros_like(f)
    def crack(pos,ang,dist,depth):
        for i in range(dist):
            ang+=rg.normal(0,.29)
            end=(pos[0]+math.cos(ang)*rg.uniform(2,8),pos[1]+math.sin(ang)*rg.uniform(2,9))
            cv.line(cr,tuple(map(round,pos)),tuple(map(round,end)),float(rg.uniform(13,42)),1)
            if depth and rg.random()<.047:crack(end,ang+rg.choice([-.81,.73]),dist//3,depth-1)
            pos=end
    for c in [(780,1430),(896,1776),(482,1157),(388,1877)]:crack(c,-1.7,52,2)
    s=np.zeros_like(f)
    for a,b,w,h in [(5.72,3.76,.295,.44),(1.12,4.83,.64,.19),(6.2,5.90,.12,.24)]:
        l=np.sqrt(((x-a)/w)**2+((y-b)/h)**2)+f*.089
        s+=sat((1-l)*25)*11+np.exp(-((l-1.05)/.035)**2)*13+np.exp(-((l-.71)/.05)**2)*6
    macro('plaster',f*2.2-s-cr,f*5+s,s)
def hoarfrost():
    rand(83931)
    n=1024
    u,v=xy(n)
    f=noise(n,[(1,.48),(4,.56),(15,.55),(37,.41),(86,.34)])
    g1=stan(fld(n,53));g2=stan(fld(n,8,2))
    # Condensation collects where the bottom rail meets the stiles.
    h=.017+.027*(.54+.34*g1)+.132*np.exp(-u*9)+.073*np.exp(-(1.-u)*6.1)
    depth=h+.008*f+.01*g2-v
    sill=sat(.49+depth*7.7)
    left=sat(.39+(.006+.021*g1+.006*f-u+.04*(1-v)**3)*9)
    right=sat(.39+(.008-.01*g1+.008*f-(1-u)+.034*(1-v)**3)*11)
    edge=np.maximum(left,right)*(.9-.81*v)
    top=sat((v-.979+.007*g2)*18)*sat(.33+.21*g1)
    milky=np.maximum.reduce((sill,edge,top))
    # Finch-sized clusters of branching crystal growth, interrupted by
    # clear areas and a fine, slushy meniscus around each pane.
    alpha=np.zeros_like(f)
    def grow(X,Y,a,L,dep,strength):
        points=[(X,Y)]
        for i in range(9):
            a+=rg.uniform(-.19,.19)
            x,y=points[-1]
            x+=math.cos(a)*L/9;y+=math.sin(a)*L/9
            points.append((x,y))
            if dep and rg.random()<.47:
                for s in [-1,1]:
                    grow(x,y,a+s*rg.uniform(.46,1.06),L*rg.uniform(.29,.69)*(1-i/11),dep-1,strength*.78)
        cv.polylines(alpha,[np.int32(points)],False,float(rg.uniform(.59,1.)*strength),1 if dep<2 else 2)
    for _ in range(670):
        x=rg.uniform(0,n)
        r=rg.random()
        if r<.56:
            X,Y=x,rg.uniform(959,1026)
            depth=68+102*math.exp(-x/124)+68*math.exp(-(1024-x)/91)
            direction=-1.57;weight=1.
        elif r<.95:
            side=rg.random()>.55
            X,Y=(n if side else 0),1024*(1-rg.random()**2.2)
            depth=15+116*(Y/n)**2.9;direction=math.pi if side else 0;weight=.23+.74*Y/n
        else:
            X,Y=x,0;direction=1.57;depth=29;weight=.16
        grow(X,Y,direction+rg.uniform(-1.,1.),rg.uniform(.1,1.4)*depth,2,weight)
    fluff=cv.GaussianBlur(alpha,(11,11),2.3)
    a=milky*(.36+.075*f)+.064*sat(.48+f*.28)*milky+.34*alpha+.42*fluff
    a+=.12*sat(1-abs(u-.032)*39)*sat(.54+.26*g1)*sat(.61-v)
    a+=sat((.015+f*.004-np.minimum.reduce((u,1-u,v,1-v)))*37)*(.49-.33*v)
    a=255*sat(a)
    save('ice_c.png',np.dstack(([176,189,196]+rgb(f*8),a)))
    norm('ice',a,.007)
    save('ice_n_web.png',rs(cv.imread(str(dst/'ice_n.png'))[:,:,::-1],512))
def ice():
    hoarfrost()
    a=cv.imread(str(HERE.parents[1]/'game/assets/paper/breakers.png'),cv.IMREAD_UNCHANGED)
    a=rs(a,(512,1024))
    c=rgb(fld((512,1024),4)*6+fld((512,1024),33)*6)+[216,194,156]
    save('labels_c.jpg',c*(1-rgb(a[:,:,3]/255.))+a[:,:,:3][:,:,::-1]*rgb(a[:,:,3]/255.))
if __name__=='__main__':
    for func in [macros,ice]:
        if len(sys.argv)==1 or func.__name__ in sys.argv:func()

def extra():
    rand(534)
    n=512
    pat=stan(g(scan('rusty_metal_04',n)))
    brushed=stan(g(read('scans/Smear*Rough*',n)))
    f=noise(n,[(1,.47),(4,.44),(12,.32),(67,.55)])
    for k,c,r in [('green',[103,117,100],116),('red',[109,44,38],148),('blue',[67,85,96],119),('black',[35,29,25],122),
                  ('trim',[154,124,88],131),('steel',[154,146,134],83),('coat',[53,48,42],199),('snow',[216,221,225],148),
                  ('mudroom',[174,171,148],175),('bath',[145,161,142],85)]:
        pp=pat if k=='steel' else f
        details=(f*.58+pp*.62+brushed*.25)
        col=c+rgb(details*(4.3 if k!='steel' else 12))
        if k=='bath':
            x,y=xy(n)
            gap=sat((np.maximum(abs((x*4)%1-.5),abs((y*4)%1-.5))-.484)*80)
            col-=rgb(gap*42)
        if k=='coat':col+=rgb(stan(g(scan('rough_linen',n)))*4)
        setmaps(k,col,r+pp*9+brushed*13)
    # Local masks for furniture feet and changing gloss of brushed lacquer
    n=1024
    x,y=xy(n)
    f=noise(n,[(1,.19),(4,.31),(10,.57),(64,.81)])
    for m in ('rail','cream','hem','runner','iron','green','snow','vinyl','concrete'):
        t={'rail':5,'cream':3,'hem':6,'runner':5,'iron':9,'green':6,'snow':5,'vinyl':8,'concrete':10}[m]
        v=f*t+fld(n,24)*1.25
        a=f*8+fld(n,21)*6
        if m in ('cream','hem','rail','green','iron'):
            dist=np.minimum(abs(y-.50),abs(y-.04))
            dust=np.exp(-dist*34)*sat(1.-f*.25)
            v-=dust*(19 if m=='cream' else 13)
            a+=dust*21
        if m=='runner':
            wear=np.exp(-((x-.505)/.211)**2)
            v+=wear*10;a-=wear*8
        if m=='concrete':
            v-=np.exp(-np.minimum.reduce([abs(x-.035),abs(x-.965),abs(y-.05),abs(y-.93)])*35)*22
            a-=sat(1.-np.hypot((x-.18)*5,(y-.73)*8)+f*.27)*67
        if m=='vinyl':
            rng=np.random.default_rng(75)
            for i in range(9):
                u=5.87-.065*i+(.108 if i%2 else -.104)+rng.uniform(-.044,.044);w=9.80-.308*i
                step=sat((1-np.hypot((x*7.2-u)*13,(y*10.2-w)*5.2))*5+f*.32)
                v-=step*(11+f*4);a-=step*(34+f*8)
        save(m+'_m.png',np.dstack((128+v,128+v,128+v*1.2,128+a)))
    for k in ('basement','sewing','kitchen','living','bath','closet','mudroom'):
        n=(1024,512)
        x,y=xy(n)
        f=noise(n,[(1,.48),(5,.62),(36,.77)])
        u,v=x*2%1,y*2%1
        dist=np.minimum.reduce((u,1-u,v,1-v))
        damp=np.exp(-dist*23)*(20+7*f)
        if k=='basement':damp+=np.exp(-v*4)*(28+12*f)+np.exp(-((u-.32)/.12)**2)*(13+fld(n,5,9)*8)
        z=128+f*3-damp
        save(k+'_m.png',np.dstack((z,z-damp*.07,z-damp*.20,128+f*8-damp*.6)))
if __name__=='__main__' and (len(sys.argv)==1 or 'extra' in sys.argv):extra()

def webtiers():
    # Preserve original full-resolution bakes. Bases control colour texel density.
    # Normals for stylised small features and macro grime can be sampled more sparsely.
    for k,maxw in {'brass_n':512,'wall_n':512,'linen_n':512,'concrete_n':1024,'oak_n':1024,'ice_n':512,'rough_n':512,
          'bark_n':512,'basement_n':1024,'runner_m':512,'iron_m':512,'green_m':512,'snow_m':512,'cream_m':512,
          'hem_m':512,'rail_m':512,'vinyl_m':512,'concrete_m':512,'brass_r':512,'iron_r':512,'rail_r':512,'oak_r':1024,
          'concrete_r':512,'tiled_r':512,'plaster_r':512,'vinyl_r':512,'carpet_r':512,'carpet_n':1024}.items():
        ext='.jpg' if k.endswith('_r') else '.png'
        a=cv.imread(str(dst/(k+ext)),cv.IMREAD_UNCHANGED)
        h,w=a.shape[:2];d=min(1,maxw/max(w,h))
        a=rs(a,(round(w*d),round(h*d)))
        cv.imwrite(str(dst/(k+'_web'+ext)),a)
if __name__=='__main__' and (len(sys.argv)==1 or 'webtiers' in sys.argv):webtiers()

def wool():
    rand(1941)
    n=512
    x,y=xy(n)
    linen=stan(g(scan('rough_linen',n)))
    wear=fld(n,28)*.62+fld(n,5)*.38
    for p,c in [('tweed',[99,65,47]),('melton',[54,66,72]),('waxed',[72,72,56])]:
        check=np.zeros_like(x)
        if p=='tweed':
            check+=(np.cos(x*2*np.pi*9)>.11)*7+(np.cos(y*2*np.pi*9)>.11)*5
            check-=(np.sin(x*2*np.pi*27)>.87)*8+(np.sin(y*2*np.pi*27)>.87)*5
        setmaps(p,c+rgb(linen*6+wear*5+check),194+wear*11+linen*7)
if __name__=='__main__' and (len(sys.argv)==1 or 'wool' in sys.argv):wool()
