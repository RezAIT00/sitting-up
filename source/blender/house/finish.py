"""Materials, finish carpentry & building services. Executed in build.py."""
sys.path.insert(0,str(HERE.parent/'light'))
import sitmat
maps.update({
 'cream':(.485,.485,'paint'),'porcelain':(.42,.42,'paint'),'stile':(.128,2.08,'stile'),
 'brass':(.177,.177,'brass'),'iron':(.33,.33,'iron','brass'),'steel':(.25,.25,'steel','brass'),
 'rail':(.64,.97,'rail','oak'),'mahogany':(.90,.99,'rail','oak'),'oak':(1.64,1.96,'oak'),
 'hem':(.98,1,'rough'),'runner':(.625,3.04,'carpet'),'plaster':(.96,.96,'plaster','wall'),
 'hall':(.98,1.025,'paper','wall'),'landing':(.98,1.025,'paper','wall'),'nana':(.83,.83,'floral','wall'),
 'living':(.96,.96,'living','wall'),'sewing':(.94,.94,'sewing','wall'),'kitchen':(.96,.96,'kitchen','wall'),
 'closet':(.95,.95,'plaster','wall'),'mudroom':(.86,.86,'mudroom','wall'),'bath':(.59,.59,'bath','tiled'),
 'basement':(1.39,1.39,'basement'),'concrete':(1.92,1.92,'concrete'),'bark':(1.12,1.12,'bark'),
 'glass':(.76,.76,'glass'),'obscure':(.27,.27,'glass','wall'),'cutglass':(.132,.132,'cutglass'),
 'ice':(1.,1.,'ice'),'vinyl':(1.,1.,'vinyl','wall'),'tiled':(.62,.62,'tiled'),
 'tweed':(.39,.39,'tweed','linen'),'melton':(.43,.43,'melton','linen'),'waxed':(.46,.46,'waxed','linen'),
 'linen':(.48,.48,'linen'),'labels':(1.,1.,'labels'),'coat':(.52,.52,'coat','linen'),
 'green':(.51,.51,'green','paint'),'red':(.6,.6,'red','paint'),'blue':(.7,.7,'blue','paint'),
 'trim':(.57,.57,'trim','paint'),'black':(.51,.51,'black','paint'),'snow':(.95,.95,'snow','wall'),'salt':(.39,.39,'snow','wall')
})
palette.update({'tweed':palette['coat'],'melton':palette['coat'],'waxed':palette['coat'],'stile':palette['cream'],'salt':palette['snow'],'bark':('463e34',.82),'ice':('afc2bf',.51),'labels':('cfbe9e',.94)})
macros=list(R)+['oak','plaster','hem','runner','rail','cream','iron','green','snow','vinyl','concrete']
def mapped(m):
    w,h,p,*override=maps[m]
    d=HERE/'maps'
    def path(base,s,alt):
        f=d/(base+'_'+s+('.png' if s in ('n','m') or base in ('ice','pencil','fissure','web') or (base in ('thaw','lampblack','rime') and s=='c') else '.jpg'))
        tier=f.with_name(f.stem+'_web'+f.suffix)
        return str(tier) if tier.exists() else str(f) if f.exists() else alt
    h,r,met,alpha=(list(palette[m])+[0.,1.])[:4]
    if len(palette[m])==3: alpha=1.
    suffix={'fissure':'_decal','pencil':'_decal','ice':'_decal','cutglass':'_glass','obscure':'_frost','snow':'_wet','mica':'_glass','melt':'_wet','label':'_thin','web':'_decal'}.get(m,'')
    strength={'brass':.73,'steel':.22,'iron':.85,'cream':.72,'porcelain':.24,'oak':.68,'rail':.66,'mahogany':.42,'plaster':.52,'cutglass':.12,'tiled':.63,'glass':.55,'ice':.58,'bath':.58,'snow':.3}.get(m,.62)
    if m in ('thaw','lampblack','rime'):suffix='_decal'
    if m in ('bare','arrival','crust','glaze','slush','maple'):suffix='_wet'
    if m=='sleet':suffix='_glass'
    if m in papers:strength=.217
    if m=='bath':strength=.96
    if m=='basement':strength=1.06
    if m in ('plaster','skim'):strength=.182
    mac='age_'+m if m in papers or m in ('oak','oakup','plaster','skim','cream') else m
    if m in ('basement','concrete','vinyl'):mac=p
    mat=mats[m]=sitmat.make('house_'+m+suffix,col=path(p,'c',srgb(h)),rgh=path(p,'r',r) if m!='obscure' else r,
        nrm=path(override[0] if override else p,'n',None),met=met,macro=path(mac,'m',None) if m in macros else None,
        alpha=True if m in ('ice','rime') else (alpha if alpha<1 else None),normal_strength=strength)
    if m in ('glass','cutglass','obscure'):
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['IOR'].default_value=1.55
        if m=='cutglass':
            bs.inputs['Base Color'].default_value=(.94,.91,.834,1.)
            bs.inputs['Transmission Weight'].default_value=.986
            bs.inputs['Roughness'].default_value=.027
            bs.inputs['Alpha'].default_value=1.
    return mat
def macro_uv(m,g,ids):
    if m not in macros:return [(.5,.5)]*len(ids)
    coords=[g.verts[i] for i in ids]
    if m in ('rail','cream','hem','iron','green'):
        return [((x*.721+y*.93+z*.105)/6.41+.13,(z+.255)/6.41) for x,y,z in coords]
    if m=='runner': return [((x-6.12)/.72,(z+.02)/3.02) for x,y,z in coords]
    if m=='maple':return [(((x+13)*.60+(y+14)*.44)/38,(z+.53)/12.6) for x,y,z in coords]
    if m=='crust':return [((x+13)/34,(y+14)/38) for x,y,z in coords]
    if m=='snow':return [((x+25)/50,(y+25)/50) for x,y,z in coords]
    if m=='concrete':return [(x/7.2,y/5.5) for x,y,z in coords]
    if m in ('oak','oakup','plaster','skim','vinyl'):
        return [(x/7.2,y/10.2) for x,y,z in coords]
    r=R[m];x0,y0,x1,y1=r['rect'];z0=r['z'];h=r['h']
    x,y,z=coords[0]
    side=min(range(4),key=[abs(x-x0),abs(x-x1),abs(y-y0),abs(y-y1)].__getitem__)
    side=getattr(g,'side',side)
    return [(.5*((side%2)+max(.002,min(.998,((y-y0)/(y1-y0) if side<2 else (x-x0)/(x1-x0))))),
             .5*((side//2)+max(.002,min(.998,(z-z0)/h)))) for x,y,z in coords]

def boards(room,x,y,X,Y,z,holes):
    g=Batch('st_'+room+'_strip_oak',bevel=.00056)
    i=0
    while x<X-.0001:
        end=min(x+rng.uniform(.068,.073),X)
        if X-end<.035:end=X
        length=rng.uniform(.46,1.96);start=y
        while start<Y:
            finish=min(start+length,Y)
            if Y-finish<.32:finish=Y
            shift=(rng.uniform(0,1.64),rng.uniform(0,1.96))
            lean=rng.uniform(-.00045,.00025)
            for a,b,c,d in rectangles(x,end,start,finish,holes):
                if b-a<.002 or d-c<.002:continue
                g.box('oak',a+.00035,c+.00036,z-.012,b-.00033,d-.00036,z+lean,shift,'y')
                # Settled stringers, eased side and end joints
                for k in range(len(g.verts)-4,len(g.verts)):
                    xx,yy,zz=g.verts[k]
                    g.verts[k]=(xx,yy,zz-.00083*sin(2.3*xx+.4)*sin(2.5*yy)+.00022*sin(i*17+k%2))
            length=rng.uniform(.84,2.11);start=finish
        x=end;i+=1
    g.finish()

def trims(room):
    if room=='basement':return
    g=Batch('st_'+room+'_mouldings',bevel=.001)
    z=R[room]['z'];h=R[room]['h']
    for axis,line,s,a,b in edges(room):
        holes=openings(room,axis,line)
        jambs=[(max(a,x-.085),min(b,X+.085)) for x,X,l,u in holes if l==0]
        if room=='hall' and line==6.95:jambs.append((1.7,5.59))
        if room=='hall' and line==6.95:high=[(1.7,5.45)]
        else:high=[]
        with g.at(orient(axis,line,z)):
            def trim(lo,hi,path,mat='cream'):
                if hi>lo+.01:g.sweep(mat,(lo,0,0),(0,s,0),(0,0,1),(1,0,0),path,hi-lo)
            for i,j in cuts(a,b,jambs):
                if any(lo<j and hi>i for lo,hi in jambs):continue
                trim(i,j,[(0,-.001),(.031,-.001),(.031,.012),(.029,.016),(.023,.020),(.019,.020),(.019,.125),(.021,.127),(.021,.138),(.015,.141),(.011,.148),(.011,.154),(.007,.157),(0,.157)])
            for i,j in cuts(a,b,high):
                if any(lo<j and hi>i for lo,hi in high):continue
                trim(i,j,[(0,h-.076),(.009,h-.076),(.012,h-.071),(.012,h-.063),(.022,h-.061),(.024,h-.051),(.031,h-.040),(.041,h-.030),(.058,h-.023),(.060,h-.013),(.074,h-.012),(.075,h),(0,h)])
                if room in ('hall','landing','nana','living','sewing'):
                    p=h-.227 if h>2.51 else h-.185
                    trim(i,j,[(0,p),(.007,p),(.014,p+.006),(.015,p+.018),(.023,p+.023),(.023,p+.034),(.019,p+.038),(0,p+.038)])
            if room=='bath':
                g.side=(0 if s>0 else 1)+(0 if axis=='x' else 2)
                # The medicine-cabinet recess starts above the tile cap. Splitting
                # the box there would bevel a vertical groove through intact tiles.
                low=[(x-.08,X+.08,k-.03,l) for x,X,k,l in holes if k-.03<1.16 and l>.154]
                for i,j,k,l in rectangles(a,b,.154,1.16,low):
                    g.box('bath',i,min(0,.012*s),k,j,max(0,.012*s),l)
                    if l==1.16:trim(i,j,[(0,l),(.018,l),(.019,l+.014),(.016,l+.029),(.009,l+.038),(0,l+.038)],'bath')
                del g.side
            if room=='mudroom':
                for i,j in cuts(a,b,jambs):
                    if any(lo<j and hi>i for lo,hi in jambs):continue
                    for k in range(math.ceil((j-i)/.092)):
                        I=i+k*.092;J=min(I+.091,j)
                        g.box('green',I,min(0,.012*s),.155,J,max(0,.012*s),.94)
                    trim(i,j,[(0,.94),(.018,.94),(.024,.948),(.029,.977),(.022,.988),(0,.988)])
    g.finish()

def casing_finish(g,a,b,bot,h,w,s,iswin):
    # Wide casing, moulded inner quirk, plain back band, flat shallow cornice
    for x,sg in [(a-.080,1),(b+.080,-1)]:
        g.sweep('cream',(x,w,bot),(sg,0,0),(0,s,0),(0,0,1),[(0,.018),(.001,.027),(.006,.031),(.018,.031),(.022,.026),(.027,.024),(.028,.018)],h-.008-bot)
        if not iswin:g.box('cream',min(x,x+.093*sg),min(w,w+.034*s),0,max(x,x+.093*sg),max(w,w+.034*s),.196)
    g.sweep('cream',(a-.095,w,h+.08),(0,s,0),(0,0,1),(1,0,0),[(0,0),(.022,0),(.025,.005),(.025,.012),(.031,.018),(.039,.022),(.039,.029),(0,.029)],b-a+.19)
    if iswin:
        g.sweep('cream',(a-.077,w,bot-.109),(0,s,0),(0,0,1),(1,0,0),[(0,0),(.012,0),(.017,.005),(.017,.06),(.028,.066),(.032,.079),(0,.079)],b-a+.154)

def tread(g,i,x,X,y,z,t):
    z-=.004 if i==3 else 0
    g.box('oak',x,y-.018,z-.035,X,y+t,z,grain='x',shift=(.087*i,.43*i))
    g.sweep('oak',(x,y,z),(0,1,0),(0,0,1),(1,0,0),
        [(-.018,-.035),(-.025,-.031),(-.030,-.024),(-.031,-.014),(-.029,-.007),(-.024,-.002),(-.018,0)],X-x)
    g.sweep('cream',(x,y,z),(0,1,0),(0,0,1),(1,0,0),
        [(0,-.053),(-.005,-.052),(-.010,-.043),(-.016,-.042),(-.016,-.035),(0,-.035)],X-x)
def stair_finish(A,B,r,t,n):
    turn=Batch('st_hall_balusters')
    g=Batch('st_hall_walnut',bevel=.0016)
    x=6.045
    for i in range(n-1):
        z=(i+1)*r
        for j in range(2):
            y=A+i*t+.034+.125*j
            if i==0 and not j:continue
            h=.847+(.034+.125*j)*r/t
            turn.lathe('rail',x,y,[(z+p*h,a) for p,a in [
                (0,.023),(.087,.023),(.095,.027),(.109,.027),(.121,.019),(.142,.016),(.152,.017),(.161,.020),(.18,.021),(.198,.017),(.216,.016),(.248,.021),(.28,.020),(.34,.016),(.51,.011),(.62,.010),(.68,.013),(.70,.019),(.715,.019),(.73,.015),(.745,.014),(.764,.017),(.80,.018),(.82,.014),(.85,.012),(.925,.016),(.94,.022),(.956,.022),(.962,.017),(1.012,.017)]],12)
    # Carved newel, raised fields and turned finial
    y=A+.012
    g.box('rail',x-.073,y-.073,0,x+.073,y+.073,1.093)
    for zz,w,h in [(0,.085,.196),(.193,.091,.028),(.22,.08,.027),(.811,.079,.026),(1.076,.088,.026),(1.102,.096,.024)]:
        g.box('rail',x-w,y-w,zz,x+w,y+w,zz+h)
    for j in range(4):
        with g.at(frame((x,y,0),pi/2*j)):
            g.box('rail',-.048,-.080,.278,.048,-.072,.786)
            for k in (-1,1):g.box('rail',k*.053-.005,-.086,.263,k*.053+.005,-.073,.797)
            for zz in (.26,.787):g.box('rail',-.058,-.086,zz,.058,-.073,zz+.012)
            with turn.at(frame((x,y-.073,.952),pi/2,'X') if j==0 else frame((x,y,.952),pi/2*j)@frame((0,-.073,0),pi/2,'X')):
                turn.lathe('rail',0,0,[(0,.053),(.006,.053),(.009,.047),(.012,.036),(.017,.027),(.018,.014),(.022,.009)],20)
                for q in range(10):
                    a=q*pi/5
                    turn.rod('rail',(.015*cos(a),.015*sin(a),.015),(.044*cos(a),.044*sin(a),.011),.0055,7,.003)
    # Continuous walnut figure through the turned crown and top of the ball.
    # Indexing by circumference had pulled the grain into a radial fan.
    profile=[(1.125,.076),(1.133,.076),(1.135,.075),(1.146,.065),(1.149,.057),(1.15,.049),(1.153,.047),(1.159,.047)]
    profile += [(1.183+.036*sin(t),.061*cos(t)) for t in (-.647+(pi/2+.646)*j/27 for j in range(28))]
    N=72
    def turned(x,y,z):
        return (.146+x*.81+y*.38+z*.127,.27+z*.89+y*.37-x*.245)
    prev=None
    for h,R in profile:
        pts=[(R*cos(j*2*pi/N),R*sin(j*2*pi/N),h) for j in range(N)]
        uv=[turned(a,b,c) for a,b,c in pts]
        start=turn.points([(x+a,y+b,c) for a,b,c in pts])
        if prev is None:turn.face(list(range(start,start+N))[::-1],'rail',uv[::-1])
        else:
            for i in range(N):
                j=(i+1)%N
                turn.face([start-N+i,start-N+j,start+j,start+i],'rail',[prev[i],prev[j],uv[j],uv[i]],True)
        prev=uv
    turn.face(list(range(start,start+N)),'rail',uv,True)
    # Handrail's arched palm surface and thumb groove
    cross=[(-.029,-.068),(-.035,-.063),(-.035,-.055),(-.029,-.051),(-.027,-.042),(-.029,-.037),(-.039,-.033),(-.041,-.025),(-.038,-.014),(-.031,-.006),(-.020,-.002),(0,0)]
    g.sweep('rail',(x,A,r+.90),(1,0,0),(0,0,1),(0,1,r/t),cross+[(-a,b) for a,b in reversed(cross[:-1])],B-A)
    for xx in (5.985,6.906):
        # Right return meets the plaster. A 31 mm projecting nosing rises
        # 23 mm above the riser in this section. Leave 9 mm over the tip.
        lip=r+.031*r/t+.009 if xx>6.9 else .205
        start=.033 if xx>6.9 else 0
        g.sweep('cream',(xx,A-start,-start*r/t),(0,1,r/t),(0,0,1),(1,0,0),[(0,-.046),(B-A+start,-.046),(B-A+start,lip),(0,lip)],.047 if xx>6.9 else .034)
    # Trim the long open string and underside edge
    g.sweep('cream',(5.982,A,0),(0,1,r/t),(0,0,1),(1,0,0),[(0,-.074),(B-A,-.074),(B-A,-.026),(0,-.026)],.022)
    g.box('cream',5.967,1.77,-.001,5.987,5.58,.146)
    g.finish()
    turn.finish()
    carpet(A,B,r,t,n)

def carpet(A,B,r,t,n):
    g=Batch('st_hall_stair_runner')
    brass=Batch('st_hall_runner_rods')
    x=6.48
    profile=[(A-.074,.007)]
    for i in range(n):
        y=A+i*t;z=(i+1)*r-(.004 if i==3 else 0)
        profile.extend([(y-.029,z-r+.008),(y-.016,z-r+.014),(y-.010,z-r+.024),
                        (y-.009,z-.053),(y-.018,z-.045),(y-.030,z-.036),(y-.036,z-.022),
                        (y-.036,z-.008),(y-.030,z+.001),(y-.020,z+.006),(y-.008,z+.007)])
        if i<n-1:profile.extend([(y+.056,z+.007),(y+.147,z+.006),(y+.197,z+.007)])
        else:profile.append((y+.035,z+.008))
        for s in [-1,1]:
            a=x+s*.331
            brass.rod('brass',(a,y-.039,z-r+.020),(a+s*.021,y-.039,z-r+.020),.010,12,.005)
            brass.rod('brass',(a,y-.039,z-r+.003),(a,y-.039,z-r+.023),.009)
        brass.rod('brass',(x-.331,y-.039,z-r+.02),(x+.331,y-.039,z-r+.02),.006)
    width=[-.312,-.304,-.278,-.213,-.136,-.07,0,.072,.131,.22,.272,.305,.312]
    l=0
    for j,(y,z) in enumerate(profile):
        if j:l+=hypot(profile[j-1][0]-y,profile[j-1][1]-z)
        k=g.points([(x+u+.003*sin(l*2.5),y,z+.00072*sin(37*u+j*1.13)+.0004*cos(u*41)-(.0016 if abs(u)>.3 else 0)) for u in width])
        if j:
            a=k-len(width)
            for i,(u,v) in enumerate(zip(width,width[1:])):
                g.face([a+i,a+i+1,k+i+1,k+i],'runner',[(u+.312,prev),(v+.312,prev),(v+.312,l),(u+.312,l)],True)
        prev=l
    o=g.finish()
    mod=o.modifiers.new('felt backing','SOLIDIFY');mod.thickness=.0049
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    brass.finish()
    pile=Batch('st_hall_binding')
    for s in (-1,1):
        for j,((y,z),(Y,Z)) in enumerate(zip(profile,profile[1:])):
            xx=x+s*.31+.003*sin((j//13)*.43*2.5)
            yy=(Y-y);zz=(Z-z)
            length=hypot(yy,zz)
            off=-zz/length*.002
            lift=yy/length*.002
            pile.rod('red',(xx,y+off,z+lift),(xx,Y+off,Z+lift),.003,6)
            for f in range(round(length*31)):
                k=rng.uniform(.05,.95)
                a=y+yy*k+off;b=z+zz*k+lift
                pile.rod('red',(xx,a,b),(xx+s*rng.uniform(.004,.009),a+rng.uniform(-.002,.003),b+rng.uniform(.0005,.004)),.00052,4,.00017)
    pile.finish()

def radiator(g,x,X,y,z,H):
    # Cast-iron column pairs on through rods with bridge heads and aged bleed plugs
    n=round((X-x)/.071)
    for i in range(n):
        u=x+(X-x)*(i+.5)/n
        for j in (-.032,.032):
            g.lathe('cream',u,y+j,[(z+a*H,r) for a,r in [(.13,.013),(.147,.023),(.17,.028),(.22,.029),(.27,.022),(.32,.019),(.79,.019),(.83,.023),(.88,.029),(.94,.029),(.965,.024),(.982,.015),(.987,.008)]],9)
            if i in (1,n-2):g.rod('iron',(u,y+j,z),(u,y+j,z+.165*H),.015,8)
        for k in (.2,.91):g.rod('cream',(u,y-.032,z+k*H),(u,y+.032,z+k*H),.027,10)
    for k in (.21,.91):g.rod('cream',(x-.024,y,z+k*H),(X+.024,y,z+k*H),.021)
    g.rod('iron',(x-.061,y,z),(x-.061,y,z+.166),.014)
    g.rod('brass',(x-.061,y,z+H*.21),(x-.023,y,z+H*.21),.017)
    g.lathe('brass',x-.061,y,[(z+.09,.017),(z+.103,.025),(z+.136,.024),(z+.139,.013),(z+.155,.012)],8,False)
    g.lathe('black',x-.061,y,[(z+.153,.031),(z+.158,.033),(z+.166,.031),(z+.17,.023)],12)
    g.rod('iron',(X+.023,y,z+.91*H),(X+.04,y,z+.91*H),.012,6)
def outlet(g,axis,line,s,u,z,switch):
    with g.at(orient(axis,line,z)):
        def plate(m,x,y,a,X,Y,b):
            g.box(m,u+x,min(s*y,s*Y),a,u+X,max(s*y,s*Y),b)
        wallplate(g,u,s)
        if switch:
            plate('black',-.0083,.00688,-.015,.0083,.0079,.015)
            with g.at(frame((u,s*.008,0),radians(-22*s),'X')):g.box('black',-.006,min(0,.019*s),-.005,.006,max(0,.019*s),.005)
        else:
            for h in (-.020,.020):
                g.rod('cream',(u,.007*s,h),(u,.010*s,h),.017,12)
                for d in (-.006,.006):plate('black',d-.0013,.010,h-.004,d+.0013,.0118,h+.005)
                g.rod('black',(u,.010*s,h-.010),(u,.012*s,h-.010),.0024,8)
        for h in ([-.041,.041] if switch else [0]):screw(g,u,.007*s,h,s,.0031,'steel')
def services():
    jobs={
        'hall':[('x',4.70,1,.81,1.22,1),('x',4.7,1,1.25,.274,0),('x',4.7,1,5.47,1.22,1)],
        'nana':[('x',4.56,-1,2.95,4.19,1),('x',.25,1,3.61,3.233,0),('x',4.56,-1,3.15,3.218,0)],
        'landing':[('x',4.7,1,3.05,4.17,1),('x',4.7,1,5.34,3.22,0)],
        'living':[('x',4.56,-1,2.35,1.22,1),('y',.25,1,3.78,.26,0),('y',5.1,-1,2.15,.26,0)],
        'kitchen':[('x',4.56,-1,6.76,1.22,1),('y',9.95,-1,1.2,1.14,0),('x',4.56,-1,7.26,1.21,0)],
        'bath':[('y',6.74,1,5.94,4.17,1)],'sewing':[('x',4.56,-1,6.75,4.16,1)]}
    for room,parts in jobs.items():
        g=Batch('st_'+room+'_outlets',bevel=.00045)
        for row in parts:outlet(g,*row)
        g.finish()
    for room,x,X,y,z,H in [('nana',1.57,2.65,.352,2.95,.51),('living',1.77,2.79,.36,0,.54)]:
        g=Batch('st_'+room+'_radiator')
        radiator(g,x,X,y,z,H);g.finish()
    g=Batch('st_hall_thermostat')
    with g.at(orient('x',4.7,1.458)):
        for a,b,r,m in [(0,.022,.052,'cream'),(.022,.037,.047,'brass'),(.037,.049,.041,'porcelain'),(.049,.053,.022,'cutglass')]:
            g.rod(m,(4.333,a,0),(4.333,b,0),r,28)
        for i in range(19):
            a=(i-9)*.138
            g.rod('black',(4.333+.029*sin(a),.0492,.029*cos(a)),(4.333+.035*sin(a),.0492,.035*cos(a)),.00065,6)
        g.rod('red',(4.333,.053,0),(4.324,.053,.027),.0012,6)
    g.finish()
    for room,x,y,z in [('hall',4.88,1.14,0),('landing',5.86,4.712,2.95),('nana',3.52,.48,2.95)]:
        g=Batch('st_'+room+'_register',bevel=.0007)
        g.box('iron',x-.093,y-.166,z,x+.093,y+.166,z+.005)
        g.box('black',x-.078,y-.148,z+.005,x+.078,y+.148,z+.007)
        for i in range(19):g.box('iron',x-.078,y-.145+i*.016,z+.007,x+.078,y-.140+i*.016,z+.011)
        g.finish()
