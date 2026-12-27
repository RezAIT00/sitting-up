"""Round two. True relief in millimetres and the personal objects that carry the scene."""
def struck_coin(j,x,y):
    import numpy as np
    if 'wheat' not in mats:mat('wheat','966948',.38,.36,'wheat',.0381)
    heights=np.load(MAPS/'die.npy')
    group('dy_penny_'+str(j),(x,y,.657775))
    with xf((x,y,.657775),pi/2+(.215 if j==1 else -.344)):
        # A circular disk with nearly uniform triangle size, then a plain rolled edge.
        def tile(u,v,k):
            return (.5*k+.25+.25*u,.75-.5*(j-1)+.25*v)
        n=44
        for k in [0,1]:
            verts=[];coords=[];faces=[]
            for row in range(n+1):
                for col in range(n+1):
                    u=2*col/n-1;v=2*row/n-1
                    if u==v==0:r,a=0,0
                    elif abs(u)>abs(v):r,a=u,pi/4*v/u
                    else:r,a=v,pi/2-pi/4*u/v
                    p=r*cos(a);q=r*sin(a);ax=p*.951;ay=q*.951*(1-2*k)
                    relief=heights[2*(j-1)+k,round((1-ay)*255.5),round((1+ax)*255.5)]
                    z=.000622+.000138*relief*(1-abs(r)**27)
                    verts.append((.009058*p,.009058*q,(1-2*k)*z))
                    coords.append(tile(ax,ay,k))
            for row in range(n):
                for col in range(n):
                    a=row*(n+1)+col;f=(a,a+1,a+n+2,a+n+1)
                    faces.append(f if k==0 else f[::-1])
            mesh(verts,faces,'wheat',True,[coords[i] for f in faces for i in f])
        # Rounded lip is higher than the bust. The face and reverse have separate patinas.
        shape=[(-.622,9.058),(-.706,9.108),(-.775,9.227),(-.775,9.385),(-.72,9.493),(-.664,9.525),(.663,9.525),(.725,9.495),(.775,9.386),(.775,9.224),(.699,9.113),(.622,9.058)]
        points=[];uv=[];faces=[];segments=4*n
        for k,(z,r) in enumerate(shape):
            for i in range(segments):
                a=i*tau/segments
                nick=.037*max(0,cos(11*a+j*.34)**11)*max(0,sin(31*a+j*2.17))
                points.append(((r-nick)*cos(a)*.001,(r-nick)*sin(a)*.001,z*.001))
                if k:
                    p=(k-1)*segments+i;q=(k-1)*segments+(i+1)%segments
                    face=(p,q,q+segments,p+segments)
                    faces.append(face)
                    for idx in face:
                        t=(idx%segments)*tau/segments
                        d=shape[idx//segments][1]
                        rad=min(.982,d/9.525)
                        if k==6:rad=.946+.008*(idx//segments-5)
                        uv.append(tile(rad*cos(t),rad*sin(t)*(-1 if k<6 else 1),int(k<6)))
        mesh(points,faces,'wheat',True,uv)


def votive():
    mat('spun','be9a59',.27,.83,'spun',.127)
    mat('stearin','e4cc91',.39).name='up_stearin_thin'
    glow=mat('wickglow','ffad42',.35,em=.58)
    glow.name='up_wickglow_shade'
    tree=glow.node_tree
    node=tree.nodes.new('ShaderNodeTexImage');node.location=(-880,-470)
    node.image=bpy.data.images.load(str(MAPS/'wick_emission.jpg'),check_existing=True)
    tree.links.new(node.outputs[0],tree.nodes.get('Principled BSDF').inputs['Emission Color'])
    mat('melt','d4a45a',.11,em=.11)
    mat('smoulder','392a1e',.71)
    mat('oxidized','54402d',.55,.5)
    group('st_nana_candlestick')
    with xf((.565,3.111,.65045)):
        profile=[(0,0),(0,47),(.7,51),(2,52.6),(4,53),(6,52.6),(7.5,51),(8,49),(8.4,48),(9,48),(10,49),(11,47),(11.3,40),(12,39),(12,33),(14,32),(17,27),(22,22),(28,18),(32,16),(34,12),(35,12),(36,14),(38,14),(40,12),(46,11),(53,10),(67,9),(81,8.7),(93,9),(96,10),(97,14),(99,14),(100,10),(102,10),(104,16),(108,19),(114,19.5),(118,17),(121,14),(123,11),(126,11),(127,13),(130,13),(130.6,10),(134,10),(137,13),(140,22),(141,32),(144,40),(148,44),(152,46),(154,46),(155,45),(155,43),(153,42),(150,40),(147,34),(146,25),(146,19),(147,18),(149,20),(152,20),(153,18),(157,17.5),(164,18.8),(170,21),(174,22),(177,22),(179,21),(181,20),(183,21),(184,23),(187,23),(188,22),(188,17),(187,16),(185,16),(185,0)]
        lathe((0,0,0),[(z*.001,r*.001) for z,r in profile],'spun',44)
        for z,r in [(8,48),(35,12),(101,10),(131,10),(153.5,18),(181.5,20.5)]:
            hoop((0,0,z/1000),r/1000,.00052,'oxidized',n=32)
        for z,r in [(4,53),(98,14),(154,45.5),(185,23)]:
            hoop((0,0,z/1000),r/1000,.00073,'brass',n=40)
        # Melt clinging to one side of the saucer and over its lip.
        def pool(u,v):
            a=u*tau; r=.020+(.019+.004*sin(a*4)+.002*cos(a*7))*v
            return r*cos(a),r*sin(a),.1506+.0043*v**3+.00052*sin(a*11)-.0038*v**14
        surface('stearin',pool,48,5,(1.7,.25),True,True)
        for a,l in [(-.28,.013),(-.36,.006),(1.9,.019)]:
            line([(r*cos(a),r*sin(a),z) for r,z in [(.037,.153),(.042,.155),(.045,.155),(.046,.153),(.045,.151),(.044,.15-l)]],.0021,'stearin',12)
            oval((.044*cos(a),.044*sin(a),.15-l),(.0057,.0053,.008),'stearin',n=13)
    group('dy_candle_nana',(.565,3.111,.838))
    with xf((.565,3.111,.838)):
        def top(a):return .1305+.0019*sin(5*a)+.0024*sin(2*a+.4)+.00054*sin(11*a)
        def wax(u,v):
            a=u*tau;z,r,d=[(0.,.0169,0),(.002,.0171,0),(.046,.0169,0),(.101,.017,0),(.113,.0168,.17),(.124,.0166,.6),(.1305,.0161,1),(.1308,.0151,1),(.13,.0141,.89),(.126,.0122,.31),(.124,.0105,0),(.124,0,0)][round(v*11)]
            r+=.00024*sin(a*9+2*v)+.00013*sin(13*a+v)
            return r*cos(a),r*sin(a),z+d*(top(a)-.1305)
        surface('wickglow',wax,48,11,(1,.997),wrap=True,levels=[.005,.021,.15,.35,.57,.771,.923,.977,.957,.834,.763,.727])
        lathe((0,0,.124),[(.00044,0),(.0005,.009),(.00091,.011),(.0014,.012)],'melt',48)
        for j,(a,d,rad) in enumerate([(.21,.076,.0026),(.41,.083,.0025),(.68,.041,.0016),(2.3,.033,.0025),(5.31,.12,.0025),(5.18,.096,.0017),(3.65,.081,.002),(.03,.021,.0018)]):
            # Let light pass through the runnels with the same height curve as the candle.
            # A rounded bead settles below the thin, wavering line of a cooled drip.
            def runnel(u,t):
                h=(t-.085)/.915
                b=a+.04*sin(h*9.94+j)+.019*sin(h*21+j*.62)
                r=.0161+.00033*sin(6.3*h+j)-.00142*h**19
                z=top(b)-.0012-d*(1-h)
                thick=rad*(.76+.43*exp(-((t-.085)/.055)**2)+.18*sin(t*8.6+j)+.25*h**4)
                finish=min(1,.004+t*21,.012+(1-t)*14)
                wide=thick*finish*cos(u*tau)*1.12
                r+=thick*finish*sin(u*tau)
                return cos(b)*r+wide*sin(b),sin(b)*r-wide*cos(b),z
            def translucency(t):
                h=(t-.085)/.915
                z=.1293-d*(1-h)
                steps=[(0,.005),(.002,.021),(.046,.15),(.101,.35),(.113,.57),(.124,.771),(.1305,.923)]
                for (z0,v0),(z1,v1) in zip(steps,steps[1:]):
                    if z<=z1:return max(.005,v0+(v1-v0)*(z-z0)/(z1-z0))
                return .923
            surface('wickglow',runnel,8,24,(.08,1),wrap=True,levels=[translucency(k/24) for k in range(25)])
        for a in [0,.18,.26,1.68,1.77,3.22,5.26]:
            # Pooled stearin at the collar, a narrowing strand and a soft bead
            # a little off the vertical where it caught on the rolled rim.
            width=U(.0016,.0033)
            def over_lip(u,v):
                i=round(v*10)
                r,z,m=[(.019,-.037,.015),(.0194,-.035,1.1),(.0198,-.033,1.17),(.020,-.030,.72),(.0207,-.023,.58),(.0213,-.016,.71),(.0217,-.009,.96),(.023,-.004,1.12),(.022,0,1.26),(.018,.001,1.12),(.016,.007,.05)][i]
                b=a+.044*sin(a*11+v*6.1)
                d=width*m
                return (cos(b)*(r+d*cos(tau*u))-sin(b)*d*sin(tau*u),sin(b)*(r+d*cos(tau*u))+cos(b)*d*sin(tau*u),z+.0003*sin(2*tau*u)*m)
            surface('stearin',over_lip,12,10,(.123,.33),wrap=True)
        line([(0,0,.123),(.0007,.0002,.129),(.001,-.001,.134),(.002,-.002,.137),(.0031,-.002,.138)],.00105,'smoulder',8)
        oval((.0032,-.002,.138),(.0023,.003,.0037),'ink',n=8)
        for j in range(13):
            a=U(-pi,pi);r=U(.001,.009)
            oval((r*cos(a),r*sin(a),.12464),(U(.00021,.001),U(.00031,.001),.00032),'smoulder',n=5)

def dentures():
    group('st_nana_water')
    for key,col,op in [('tumbler','d9eff0',.115),('water','d3e7e3',.076),('air','b5d9de',.32)]:
        mat(key,col,.008,0,alpha=op).name='up_'+key+'_glass'
    mat('ivory','ebe6cb',.24);mat('acrylic','af5654',.22)
    with xf((.436,3.107,.65045),1.54):
        lathe((0,0,0),[(.0019,0),(.0018,.021),(.0013,.026),(.00035,.0285),(0,.0297),(.0008,.0315),(.002,.033),(.004,.0334),(.009,.0337),(.103,.0388),(.1077,.03899),(.1083,.0387),(.1087,.038),(.1086,.0373),(.1081,.0369),(.107,.0368),(.018,.0318),(.011,.0312),(.009,.03),(.0078,.027),(.0077,.018),(.0076,0)],'tumbler',52)
        lathe((0,0,0),[(.008,0),(.008,.026),(.0097,.03),(.012,.0311),(.0798,.03503),(.0797,.0346),(.0785,.0339),(.0782,.03),(.07822,0)],'water',52)
        hoop((0,0,.0792),.03464,.00054,'air',n=52)
        hoop((0,0,.0781),.03459,.00026,'smoke',n=52)
        for k in range(27):
            a=U(.13,6.21);z=U(.02,.0776);r=.0304+.0552*z
            d=U(.00036,.0019)
            oval((r*cos(a),r*sin(a),z),(d,d,d*.87),'air',n=5)
        # Two wet plates. The gumline rises into the space between individual crowns.
        for j,(z,angle) in enumerate([(.0189,(.081,.054,.24)),(.0472,(-.127,-.327,-.196))]):
            with xf((-.0006,.001,z),angle):
                sign=1 if j else -1
                def arch(a):return (.0215*sin(a),-.023*cos(a),.0006+.0023*(1-cos(a)))
                path=[arch(-2.17+i*4.34/38) for i in range(39)]
                line(path,.006,'acrylic',12)
                for p in (path[0],path[-1]):oval(p,(.012,.012,.012),'acrylic',n=8)
                if j:
                    oval((0,-.004,.003),(.044,.033,.0055),'acrylic',n=19,p=.81)
                    for i in range(4):
                        line([(.011*sin(k*pi/12),-.012*cos(k*pi/12)-.003+i*.00175,0) for k in range(-4,5)],.00065,'gum',6)
                for k in range(12):
                    a=(k-5.5)*.355;x,y,h=arch(a)
                    w=[.0082,.0074,.0071,.0076,.0077,.0084][int(abs(k-5.5))]
                    depth=.0061+.0032*(abs(k-5.5)/5.5)**1.4
                    height=.0119-.003*abs(a)/2
                    # Rolled pink collar behind each tooth.
                    oval((x,y,h+sign*.0018),(w*1.37,.0125,.0121),'acrylic',(.091*sign,0,a),n=7,p=.75)
                    oval((x+.0024*sin(a),y-.0024*cos(a),h-sign*(.0062+U(-.00044,.0007))),(w,depth,height),('bone' if k in (0,3+j,9) else 'ivory'),(.086*sign,U(-.055,.071),a+U(-.046,.046)),n=10,p=.47)

def keepsakes():
    group('st_nana_prayer')
    mat('hymnal','50292a',.56,0,'hymnal');mat('balm','d6c5a2',.4,0,'balm')
    with xf((.708,3.101,.6505),1.36):
        box((0,0,.013),(.092,.126,.022),'pages',.002)
        for z in (.001,.025):box((0,0,z),(.097,.132,.0024),'velvet',.0011)
        box((-.048,0,.013),(.006,.132,.026),'velvet',.003)
        surface('hymnal',lambda u,v:((u-.5)*.094,(v-.5)*.129,.02629),1,1)
        # Rosary loop, dark wood beads, brass crucifix hanging off the book.
        def chain(a):return (.028*cos(a)+.013+.003*sin(a*3),.052*sin(a)+.002*cos(a*4),.0299)
        line([chain(tau*i/36) for i in range(37)],.00054,'spun',5)
        for i in range(34):
            oval(chain(tau*i/34),(.0061,)*3,'ebony' if i%11 else 'spun',n=6)
        line([chain(pi),(-.035,-.017,.03),(-.028,-.029,.03)],.00061,'spun',5)
        for i in range(3):oval((-.019-.005*i,-.005-.004*i,.0298),(.006,)*3,'ebony',n=6)
        with xf((-.027,-.036,.028),.41):
            box((0,0,0),(.003,.027,.0029),'spun',.00078)
            box((0,.004,.0001),(.016,.003,.003),'spun',.00065)
    with xf((.402,3.189,.65045),1.22):
        jar(0,0,0,.064,.055,'bone','rose')
        surface('balm',lambda u,v:(.03234*sin((u-.5)*1.71),-.03234*cos((u-.5)*1.71),.004+v*.033),14,1)
        hoop((0,0,.047),.0274,.00078,'spun',n=28)
    with xf((.56,3.269,.65045),1.643):
        box((0,0,.011),(.099,.076,.022),'ebony',.01,4)
        box((0,0,.0195),(.09,.066,.008),'velvet',.004)
        box((0,-.038,.021),(.019,.003,.008),'spun',.0013)
        with xf((0,.032,.017),(-1.349,0,0)):
            box((0,-.036,.007),(.098,.074,.014),'ebony',.007,4)
            box((0,-.036,.003),(.088,.062,.005),'velvet',.0024)
        with xf((0,-.006,.024),.71):
            line([(-.015,.007,.006),(-.014,.014,.006),(-.009,.019,.006),(.002,.02,.006),(.012,.017,.006)],.0061,'shell',10)
            line([(.01,.017,.006),(.014,.013,.006),(.015,.006,.006),(.012,-.006,.006),(.007,-.011,.006),(.003,-.011,.006)],.0016,'bone',7)
            oval((.001,-.01,.005),(.014,.011,.01),'bone',n=10)
            oval((-.01,.018,.012),(.004,.003,.0017),'smoulder',n=7)
            oval((.004,.02,.012),(.006,.003,.0015),'spun',n=7)
    with xf((.537,3.394,.651),.437):
        def tissue(u,v):
            return (.085*(u-.5)+.006*sin(8*v+3*u),.064*(v-.5)+.005*sin(10*u+v*7),.001+.004*sin(17*u+2*v)**2+.004*sin(v*7+11*u)**2+.017*u*v)
        for j in range(3):
            with xf((0,0,.001*j),.035*j):surface('linen',tissue,16,12,(.29,.22))


def soft_stack(c,w,d,h,m,t=0,lace_target=False):
    # Each folded bundle has a continuous rolled nose, with the folded ends
    # visible at the sides. Its creases follow the cloth across the whole width.
    with xf(c,t):
        phase=U(0,tau);skew=U(-.013,.013);lean=U(-.007,.007)
        r=h/2
        def fold(u,v):
            a=u*2-1
            if .25<=v<=.75:
                q=(v-.5)*tau
                y=d*.5-r+r*cos(q);z=r*sin(q)
            else:
                y=-d*.5+(d-r)*min(v,1-v)*4;z=r*(-1 if v<.5 else 1)
            edge=abs(a)**8
            x=a*w*.5+.003*sin(7*v+phase)+.004*sin(6*v-4*u)+lean*z/r
            y+=skew*a+.0033*cos(21*u+phase-v)+.0022*sin(11*u+v+phase)-.007*edge
            z*=1-.147*edge
            z+=.0021*cos(6*u+phase)+.0026*sin(17*u+4*v+phase)+.0013*cos(37*u-8*v+phase)
            z+=.00059*sin(57*u+3*v+phase)+.0021*(u-.5)
            z+=.0015*cos(112*u+phase+v*9)*exp(-((u-.45-.17*cos(phase))/.091)**2)
            return x,y,z
        surface(m,fold,39,16,(w/.374,1),True)
        # The lace belongs to the moving bundle. Following its fold avoids
        # a rectangular target poking through its neighbouring sheets.
        if lace_target:
            group('ac_sheets')
            def facing(u,v):
                s=.316+.403*v
                x,y,z=fold(u,s)
                return x,y+.0016*cos((s-.5)*tau),z+.0016*sin((s-.5)*tau)
            surface('lace',facing,39,12,(4.7,.685),True)
            for edge in [0,1]:line([facing(q/39,edge) for q in range(40)],.0011,'linen',5)
            group('dy_sheets_pile')
        # Individual compressed layers meet the front fold. Close the sides
        # by joining the curved edge and the back of the same piece of cloth.
        layers=R.randint(4,6)
        for side in [-1,1]:
            i=(side+1)/2
            def end(u,v):
                angle=.25+.5*v
                a=V(fold(i,u*.25)); b=V(fold(i,1-u*.25))
                p=a.lerp(b,v)
                f=V(fold(i,angle));fa=V(fold(i,.25));fb=V(fold(i,.75))
                p+=u*(f-fa.lerp(fb,v))
                p.x+=side*.0018*(cos(tau*layers*v-.62*sin(7*u))-.31)*sin(pi*v)
                return p
            surface(m,end,7,layers*5,(.86,.12),side<0)
            for k in range(1,layers):
                line([end(q/9,k/layers) for q in range(10)],.00087,'washed',4)
        surface(m,lambda u,v:tuple((1-v)*s+v*q for s,q in zip(fold(u,0),fold(u,1))),14,1,(1,.1))
        if R.random()<.52 and not lace_target:
            u0=U(.13,.86)
            for a in [0,.011]:
                line([fold(u0+a,.22+i*.049) for i in range(13)],.00083,'linen',5)
            for i in range(10):
                line([fold(u0,.31+i*.042),fold(u0+.011,.32+i*.042)],.00075,'washed',4)
def linen_press():
    mat('washed','d9d4be',.78,0,'washed',.635).name='up_washed_thin'
    for i in range(6):
        m='fold'+str(i)
        mat(m,'d9d0bb',.82,0,m,.386).name='up_'+m+'_thin'
        tree=mats[m].node_tree
        bs=tree.nodes.get('Principled BSDF')
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(MAPS/'washed_nor.png'),check_existing=True)
        tex.image.colorspace_settings.name='Non-Color'
        detail=tree.nodes.new('ShaderNodeNormalMap')
        detail.inputs['Strength'].default_value=.89
        tree.links.new(tex.outputs[0],detail.inputs['Color']);tree.links.new(detail.outputs[0],bs.inputs['Normal'])
    linen_extras()
    group('st_linen_stacks')
    # A space on the shelf at eye level interrupted the row of best sheets.
    counts=[[3,0,2,0],[0,5,0,3],[4,2,0,0],[5,0,4,0],[0,2,0,2]]
    for j,z in enumerate([.155,.555,.955,1.355,1.755]):
        for i,x in enumerate([5.036,5.542,6.105,6.635]):
            height=z; offset=U(-.018,.018);tilt=U(-.027,.032)
            for k in range(counts[j][i]):
                h=U(.034,.071) if j!=3 else U(.029,.049)
                x0=x+offset*k*.48+U(-.012,.012)
                yp=.525+U(-.024,.022)
                material=['towel0','towel1','towel2','waffle','washed','terry','fold2','fold3','fold5','linen'][(3*i+5*j+3*k)%10]
                soft_stack((x0,yp,height+h*.5),U(.318,.444),U(.299,.379),h+.0055,material,tilt*k+U(-.065,.069))
                height+=h
                if i==0 and j==3 and k==1:
                    with xf((5.086,.707,height+.004),.23):
                        oval((0,0,0),(.086,.051,.021),'bone',n=18,p=.57)
                        box((0,.002,.002),(.035,.052,.019),'pages',.004)
            if counts[j][i]==0 and (i,j) not in [(1,3),(0,1)]:
                # Storage cartons and bundles, sizes chosen for individual shelves.
                if (i+j)%3==1:
                    with xf((x,.535,z),U(-.068,.041)):
                        for q in range(3):
                            with xf((-.133+q*.127,0,.065),(-pi/2,0,0)):
                                lathe((0,0,-.163),[(0,0),(0,.052),(.01,.061),(.327,.063),(.34,.056),(.342,0)],['towel1','waffle','towel2'][(q+i+j)%3],28,.96)
                                line([((.004+p*.00041)*cos(.197*p),(.004+p*.00041)*sin(.197*p),.179) for p in range(131)],.0044,['towel1','waffle','towel2'][(q+i+j)%3],5)
                else:
                    with xf((x,.495,z),U(-.05,.06)):
                        w=U(.344,.419);h=U(.126,.246)
                        box((0,0,h*.5),(w,.328,h),'pages',.004)
                        box((0,0,h-.007),(w+.011,.338,.033),'paint',.004)
                        box((0,.165,h*.51),(.093,.004,.042),'brass',.002)
                        box((0,.1676,h*.51),(.087,.0015,.036),'linen',.0005)
    with xf((5.086,.747,1.335),(0,-.033,pi)):
        box((0,0,0),(.155,.004,.038),'pages',.001)
        surface('tag',lambda u,v:((u-.5)*.149,-.00255,(v-.5)*.036),1,1)
        for x in [-.068,.068]:oval((x,-.0026,.008),(.005,.003,.005),'brass',n=7)
    for i in range(7):
        x=U(5.404,5.69);y=U(.561,.709)
        line([(x+.003*j,y+.0021*sin(j*.83+i),1.3552) for j in range(8)],.00038,'terry',4)


def decal(key):
    m=mat(key,'fceedd',.73,0,key)
    m.name='up_'+key+'_decal'
    tree=m.node_tree
    b=tree.nodes.get('Principled BSDF')
    tex=b.inputs['Base Color'].links[0].from_node
    tree.links.new(tex.outputs['Alpha'],b.inputs['Alpha'])
def dresser_bottles():
    decal('powder')
    for k,t in [('sea','79a9a4'),('wine','bd7366'),('bottle','d8c4a7')]:
        mat(k,t,.067,.01,alpha=.244).name='up_'+k+'_glass'
    mat('perfume','996435',.115,.05,alpha=.82)
    mat('dust','dec2a9',.73)
    state=R.getstate()
    # Cut facets, fluted pressed glass and a silk bulb. The liquid surface stays level.
    arr=[(-.518,.014,.038,.116,.39,'wine',.78,.64,12),(-.428,.092,.036,.173,.7,'bottle',.86,1,10),
         (-.305,.104,.045,.151,.21,'sea',.73,.45,16),(-.219,.075,.026,.083,.56,'wine',.98,1,14),(-.127,.122,.039,.108,.33,'bottle',.63,.43,18)]
    for i,(x,y,r,h,fill,m,ell,p,n) in enumerate(arr):
        with xf((x,y,.7602),U(-.37,.27)):
            right=[(0,0),(0,.74),(.029,.88),(.075,1),(.56,1),(.65,.84),(.703,.352),(.8,.352),(.81,.28),(.721,.26),(.654,.31),(.582,.79),(.527,.88),(.111,.88),(.081,.67),(.081,0)]
            if i in (0,3):right=[(0,0),(0,.53),(.021,.66),(.057,.64),(.14,.77),(.28,.945),(.39,1),(.45,.963),(.54,.83),(.623,.66),(.667,.4),(.79,.36),(.8,.29),(.707,.26),(.62,.4),(.52,.73),(.39,.888),(.25,.78),(.172,.68),(.084,.515),(.084,0)]
            lathe((0,0,0),[(a*h,b*r) for a,b in right],m,n,ell,p,sm=False)
            z=fill*.552+.082
            lathe((0,0,0),[(a*h,b*r) for a,b in [(.085,0),(.085,.52 if i in (0,3) else .78),(.124,.63 if i in (0,3) else .808),(z,.82 if z<.53 else .756),(z+.004,.79),(z,0)]],'perfume' if i!=2 else 'mint',n,ell,p,sm=False)
            for q in [.70,.755,.768]:
                hoop((0,0,h*q),r*.363,.0011,'spun',ratio=ell,n=24)
            if i==1:
                lathe((0,0,.767*h),[(0,0),(0,.012),(.021,.012),(.023,.01),(.024,0)],'spun')
                line([(.006,0,.781*h),(.029,.003,.78*h),(.045,.002,.739*h),(.057,0,.68*h),(.069,-.012,.61*h),(.078,-.019,.596*h)],.0034,'oxidized',7)
                oval((.089,-.019,.58*h),(.052,.031,.032),'velvet',.176,n=14)
            elif i==2:
                lathe((0,0,h*.76),[(0,0),(0,.013),(.013,.014),(.02,.032),(.041,.04),(.045,.038),(.048,0)],'sea',14,.29,.45,sm=False)
                for j in range(-3,4):
                    rod((.003*j,-.004,.77*h+.006),(.011*j,-.0097,.76*h+.041),.0011,'sea',n=5)
            elif i==4:
                cap=h*.784
                lathe((0,0,cap),[(0,0),(0,.018),(.022,.017),(.024,.016),(.024,0)],'ebony',18,.8,.55,sm=False)
                hoop((0,0,cap+.006),.017,.00091,'spun',ratio=.8)
            else:
                lathe((0,0,h*.756),[(0,0),(0,r*.28),(.009,r*.26),(.017,r*.64),(.026,r*.6),(.033,0)],m,10,.78,.83,sm=False)
    # Open compact, puff, and a part circle where the powder box stood.
    group('st_nana_powder')
    with xf((.399,-.093,.7604),.416):
        surface('powder',lambda u,v:((u-.5)*.224-.032,(v-.5)*.172-.021,.00028),1,1)
        lathe((0,0,0),[(0,0),(0,.038),(.003,.044),(.005,.046),(.016,.046),(.018,.044),(.018,.042),(.016,.04),(.007,.04),(.007,0)],'spun',46)
        lathe((0,0,.012),[(0,0),(0,.04),(.002,.04),(.0028,.037),(.003,0)],'dust',40)
        hoop((0,0,.0149),.034,.00068,'pages',n=37)
        with xf((0,.044,.016),(-1.816,0,0)):
            lathe((0,-.044,0),[(0,0),(0,.044),(.003,.045),(.005,.044),(.009,.035),(.01,0)],'spun',42)
            lathe((0,-.044,-.0005),[(0,0),(0,.041),(.001,.04),(.001,0)],'nickel',40)
        oval((-.052,-.029,.017),(.069,.058,.013),'terry',(.06,.277,.161),n=17,p=.65)
        line([(-.07,-.039,.02),(-.071,-.031,.024),(-.059,-.027,.026),(-.04,-.021,.03),(-.031,-.016,.031)],.0033,'rose',7)
        for i in range(19):
            a=U(3.16,5.976);r=U(.04,.064);s=U(.00073,.0038)
            oval((r*cos(a),r*sin(a),.00067),(s,s*.83,s*.56),'dust',n=5)
    group('st_nana_vanity')
    R.setstate(state)
def extra_hair():
    for k in range(9):
        o=U(-.006,.006)
        def strand(t):
            return (.014+.114*t+.006*sin(8*t+k),o+.018*cos(k+t*5)+.006*sin(11*t),.022+.006*cos(4*t+2*k)-.036*max(0,t-.81)/.19)
        line([strand(i/21) for i in range(22)],.000123,'sepia' if k%2 else 'shell',4)
def tray():
    group('st_nana_bedtray')
    mat('tea','542b0f',.079)
    mat('rx','e6d5ab',.68,0,PAPER/'cabinet.jpg').name='up_rx_thin'
    with xf((.841,4.792,0),-.076):
        # A stool drawn away from the bed, with the last untouched drink.
        for a in [-1,1]:
            for b in [-1,1]:
                rod((.198*a,.136*b,0),(.163*a,.112*b,.541),.016,'walnut',.019,n=12)
            rod((-.192,a*.131,.136),(.192,a*.131,.136),.011,'walnut',n=12)
            rod((a*.186,-.129,.184),(a*.186,.129,.184),.009,'walnut',n=12)
        box((0,0,.544),(.493,.361,.034),'burl',.009)
        with xf((-.013,.007,.561),.103):
            box((0,0,.008),(.49,.339,.016),'enamel',.008)
            for s in [-1,1]:
                box((0,s*.168,.024),(.483,.006,.029),'enamel',.003,3)
                box((s*.242,0,.024),(.006,.335,.029),'enamel',.003,3)
                line([(s*.242,-.059,.033),(s*.254,-.052,.063),(s*.255,-.038,.068),(s*.255,.038,.068),(s*.254,.052,.063),(s*.242,.059,.033)],.006,'nickel',8)
            with xf((.094,-.041,.016),.73):
                lathe((0,0,0),[(0,0),(0,.038),(.003,.041),(.006,.049),(.012,.073),(.016,.077),(.019,.075),(.013,.066),(.007,.046),(.005,.031),(.005,0)],'china',39)
                hoop((0,0,.0183),.075,.0006,'spun',n=39)
                lathe((0,0,.006),[(0,0),(0,.026),(.005,.028),(.009,.025),(.016,.031),(.026,.037),(.046,.043),(.066,.044),(.072,.045),(.074,.044),(.073,.042),(.066,.041),(.046,.04),(.03,.036),(.021,.03),(.011,.021),(.011,0)],'china',38)
                line([(.042+.022*sin(q*pi/17),0,.069-.046*q/17) for q in range(18)],.0037,'china',8)
                lathe((0,0,.054),[(0,.0398),(.001,.039),(.001,0)],'tea',38)
                for a in [.058,.063]:hoop((0,0,a),.041,.00063,'sepia',n=37)
                hoop((0,0,.0796),.044,.00073,'spun',n=39)
                line([(-.017,0,.055),(-.038,.007,.068),(-.043,.004,.081),(-.046,.004,.071),(-.047,.006,.035)],.00043,'linen',5)
                box((-.047,.005,.031),(.001,.017,.02),'pages',.00028,rot=(0,.115,.034))
            with xf((-.121,-.079,.016),-.086):
                for k in range(4):box((0,0,.0016+.002*k),(.155,.124,.0022),'waffle',.001,rot=U(-.014,.025))
                oval((.038,.021,.012),(.049,.031,.007),'nickel',-.212,n=14)
                line([(.022,.024,.012),(.007,.029,.011),(-.058,.042,.011),(-.072,.046,.011)],.003,'nickel',8)
                oval((-.062,.043,.011),(.036,.013,.005),'nickel',-.145,n=9)
            for no,x,y,h,r,theta in [(9,-.159,.064,.11,.023,-1.18),(4,-.108,.091,.092,.019,-.76),(7,-.037,.113,.063,.016,-1.87)]:
                with xf((x,y,.016),theta):
                    jar(0,0,0,r*2,h,'amber','bone' if no!=7 else 'ebony')
                    pts=[((r+.00037)*cos((u/20-.5)*3.18),(r+.00037)*sin((u/20-.5)*3.18),.01+v*r*1.55) for v in (0,1) for u in range(21)]
                    faces=[(u,u+1,u+22,u+21) for u in range(20)]
                    tex=[((no%4+.012+.976*(a%21)/20)*.25,(3-no//4+.012+.976*(a//21))*.25) for f in faces for a in f]
                    mesh(pts,faces,'rx',True,tex)
                    for j in range(15):
                        a=tau*j/15
                        x1=.86*r*cos(a);y1=.86*r*sin(a)
                        rod((x1,y1,h*.83),(x1,y1,h*.964),.00072,'bone' if no!=7 else 'ink',n=5)
            for x,y in [(-.127,.031),(-.083,.022)]:oval((x,y,.0183),(.009,.009,.0047),'bone',p=.58,n=10)
        # Two small books supporting an older volume on the stool's rungs.
        for i in range(3):
            with xf((-.052,.001,.16+i*.032),U(-.063,.102)):
                box((0,0,.002),(.205,.292,.028),'pages',.002)
                for z in [-.013,.017]:box((0,0,z),(.214,.299,.003),['velvet','ebony','wool'][i],.001)
                box((0,-.149,.002),(.213,.004,.031),['velvet','ebony','wool'][i],.001)
    group('co_up_tea',(.841,4.792,.283));box((.841,4.792,.283),(.502,.353,.564),'ink',0)


def folded_frame():
    group('st_nana_walker')
    mat('stool','aca9a1',.28,.68)
    mat('webbing','6d6e65',.88)
    with xf((.746,.408,0),.085):
        for side in (-1,1):
            x=side*.243
            rod((x,0,.256),(x,0,.804),.0126,'stool',n=14)
            y0=-.029 if side<0 else .056
            x2=-.157*side
            line([(x,0,.794),(x,0,.845),(x-side*.005,0,.86),(x-side*.017,y0*.058,.87),(x-side*.041,y0*.091,.876),(x-side*.131,y0*.27,.876),(x-side*.236,y0*.53,.876),(x2+.044*side,y0*.9,.874),(x2+.02*side,y0*.978,.869),(x2+.005*side,y0,.857),(x2,y0,.831),(x2,y0,.69),(x2+.012*side,y0,.224)],.012,'stool',12)
            rod((side*.172,y0*.18,.876),(side*.04,y0*.505,.876),.019,'smoulder',n=18)
            for i in range(11):
                a=i/10
                hoop((side*(.168-a*.122),(.19+.3*a)*y0,.876),.0189,.0011,'ebony',(0,pi/2,.012),n=13)
            for x1,y1 in [(x,0),(x2+.008*side,y0)]:
                lathe((x1,y1,0),[(0,0),(0,.018),(.003,.021),(.013,.021),(.016,.018),(.033,.016),(.036,.012),(.036,0)],'smoulder',14)
                rod((x1,y1,.029),(x1,y1,.298),.0108,'stool')
                for i in range(8):
                    oval((x1,y1+.0105,.084+i*.021),(.005,.002,.005),'ink',n=6)
                lathe((x1,y1,.241),[(0,.013),(.002,.014),(.021,.014),(.023,.013)],'smoulder',12)
                hoop((x1,y1,.242),.0134,.0011,'stool',n=14)
            rod((x,y0*.26,.417),(x2,y0,.504),.0097,'stool',n=12)
            for z in [.443,.693]:
                lathe((x,0,z-.021),[(0,.014),(.002,.018),(.036,.018),(.039,.014)],'smoulder',14)
                oval((x,.018,z),(.011,.005,.011),'stool',n=7)
        for z in [.434,.705]:rod((-.241,0,z),(.241,0,z),.012,'stool',n=14)
        def ambulance(u,v):
            a=v*2-1
            ripple=.009*sin(17*u-1.2*v+sin(4*u))+.007*sin(37*u+4*v)
            return ((u-.5)*.357+.028+.009*sin(7*v),.014+.093*math.tanh(11*a)+ripple+.014*a,.743-.401*abs(a)**1.518+.012*sin(14*u+4*v)+.006*cos(23*u+v)+.074*a)
        surface('wool',ambulance,36,44,(.741,1.732),True)
        for s in (0,1):
            line([ambulance(i/36,s) for i in range(37)],.0043,'webbing',6)
            line([ambulance(s,i/44) for i in range(45)],.0041,'webbing',6)
        for t in [.953,.976]:
            def selvedge(u,v):
                x,y,z=ambulance(u,t+v*.011)
                return x,y+.002,z
            surface('webbing',selvedge,37,2,(2,.034))
    group('co_up_walker',(.746,.42,.443));box((.746,.42,.443),(.566,.278,.883),'ink',0)
def cardigan():
    group('st_nana_cardigan')
    mat('cardigan','77684c',.84,0,'cardigan',.297).name='up_cardigan_thin'
    # One cardigan has been laid over the footboard. The sleeve hangs down over the quilt.
    def drape(u,v):
        k=max(0,(v-.452)/.548)
        x=2.154+.243*min(1,v/.452)+.106*(1-exp(-6*k))+.008*sin(7*u+v)
        y=1.509+u*.421+.016*sin(5*v+2*u)+.015*cos(5*u-4*v)-.031*v
        wrinkle=.013*sin(17*u+sin(4*u+5*v))+.007*sin(33*u-7*v)+.0055*cos(62*u-3*v)
        x+=(wrinkle+.025*exp(-((u-.784)/.084)**2))*k**.47
        z=.684+.032*exp(-((u-.145)/.126)**2)-.298*k**1.417+.007*sin(13*u+v*2)+.013*cos(7*u-v)
        z+=wrinkle*(1-k)+.006*sin(9*u-4*v)+.012*u
        z-=.041*max(0,(.142-v)/.142)+.007*k*sin(15*u+v*3)
        under=.68-.039*C01((2.191-x)/.033)+.022*exp(-((y-1.57)/.108)**2)-.294*C01((x-2.436)/.049)**2
        # Gentle compression over the high ridge of the folded quilt.
        z=.5*(z+under+sqrt((z-under)**2+.000066))
        if v>.45:
            lip=2.4845-.055*exp((min(.727,z)-.677)/.035)
            x=.5*(x+lip+sqrt((x-lip)**2+.000035))
        return x,y,z
    surface('cardigan',drape,56,37,(1.65,2.28))
    for side in (0,1):
        line([drape(side,t/37) for t in range(38)],.004,'webbing',6)
        line([drape(t/56,side) for t in range(57)],.004,'webbing',6)
    def placket(u,v):
        x,y,z=drape(.53+.052*u+.039*cos(6*v),v)
        return x+.0039*v,y,z+.003
    surface('webbing',placket,4,35,(.146,3))
    for i in range(6):
        t=.093+i*.167
        x,y,z=placket(.51,t)
        angle=max(0,(t-.427)*3.05)
        with xf((x+.005*sin(angle),y,z+.005*cos(angle)),(0,angle,0)):
            lathe((0,0,0),[(0,0),(0,.007),(.001,.008),(.003,.0075),(.003,.006),(.0025,.005),(.0025,0)],'shell',13)
            for s in [-1,1]:oval((.0019*s,0,.00263),(.0015,.0015,.0006),'ebony',n=5)
    def sleeve(u,v):
        a=u*tau
        x,y,z=drape(.068+.36*v+.047*sin(4*v),v)
        r=(.091-.041*v)+.0015*sin(11*a+43*v)+.006*cos(3*a-7*v)
        b=.5*pi*C01((v-.421)*3.9)
        return x+sin(b)*(.025+.46*r*sin(a)),y+r*cos(a),z+cos(b)*(.025+.46*r*sin(a))-.072*v**6
    surface('cardigan',sleeve,27,32,(1.457,2.237),wrap=True)
    line([sleeve(q/27,1) for q in range(28)],.006,'webbing',7)
    line([sleeve(q/27,.947) for q in range(28)],.0032,'webbing',7)
def C01(t):return max(0,min(1,t))
def bedroom_history():
    mat('sepia','624d35',.52)
    mat('jan','b59f82',.78,0,'jan').name='up_jan_thin'
    group('st_nana_hatbox')
    with xf((2.657,4.763,1.95),-.123):
        lathe((0,0,0),[(0,0),(0,.2),(.002,.209),(.192,.21),(.193,0)],'brocade',49,.899)
        lathe((0,0,.179),[(0,.209),(.002,.216),(.034,.216),(.037,.214),(.038,0)],'velvet',48,.899)
        for z in [.005,.184,.211]:
            hoop((0,0,z),.216 if z>.18 else .209,.0028,'pages',ratio=.899,n=49)
        for side in [-1,1]:
            oval((side*.127,-.152,.121),(.012,.012,.012),'spun',n=8)
        line([(.127*sin(a*pi/30),-.151-.094*cos(a*pi/30),.121-.15*cos(a*pi/30)) for a in range(-15,16)],.0039,'pages',7)
    group('st_nana_calendar')
    with xf((.26,3.676,1.54),(0,.023,pi/2)):
        box((0,0,0),(.274,.006,.536),'pages',.001)
        def page(u,v):
            return ((u-.5)*.274,-.004-.029*(1-v)**16-.012*u**10*(1-v)**6,(v-.5)*.534)
        surface('jan',page,12,26)
        rod((-.134,-.006,.269),(.134,-.006,.269),.0022,'nickel',n=6)
        line([(-.04,-.003,.27),(0,-.001,.303),(.04,-.003,.27)],.0012,'sepia',5)
        oval((0,-.003,.304),(.007,.005,.007),'spun',n=7)
    group('st_nana_marks')
    decal('dent')
    for x in [.623,2.568]:
        for y in [1.358,2.866]:
            with xf((x,y,.001),U(-pi,pi)):
                surface('dent',lambda u,v:((u-.5)*.139,(v-.5)*.138,0),1,1)
    folded_frame();tray()


def dressform():
    # Dense uniform Catmull-Rom rings in real design space. The stand has
    # clearance all around, including the rolled hem and the fullest hip.
    form=[(.728,.09),(.733,.146),(.78,.154),(.841,.156),(.889,.15),(.956,.128),(1.012,.114),(1.041,.113),(1.098,.12),(1.164,.14),(1.219,.156),(1.267,.162),(1.313,.167),(1.34,.166),(1.348,.154),(1.363,.102),(1.383,.059),(1.399,.049),(1.451,.048)]
    def smooth(curve,v):
        p=v*(len(curve)-1);j=min(len(curve)-2,int(p));w=p-j
        a,b,c,d=[V((curve[t][0],curve[t][1])) for t in (max(0,j-1),j,j+1,min(len(curve)-1,j+2))]
        return .5*((2*b)+(c-a)*w+(2*a-5*b+4*c-d)*w*w+(3*(b-c)-a+d)*w*w*w)
    mat('sizing','cdb58d',.79,0,'fold1',.522)
    mat('flax','b69973',.78)
    mat('linenTape','d8be92',.74)
    def body(u,v):
        z,r=smooth(form,v);a=u*tau
        x=r*spow(cos(a),.929)
        side=spow(sin(a),.981)
        # Contours on the padded canvas mould, in the same coordinates as the seams.
        y=side*r*(.708+.07*exp(-((z-1.028)/.192)**2)+.146*exp(-((z-1.431)/.076)**2))
        y-=.016*exp(-((z-.861)/.093)**2)
        if side>0:
            y+=.038*exp(-((abs(x)-.071)/.065)**2-((z-1.211)/.064)**2)*side**.47
        else:
            y-=.009*exp(-((abs(x)-.065)/.056)**2-((z-1.256)/.096)**2)
        return x,y,z
    surface('sizing',body,84,72,(.971,.981),wrap=True)
    lathe((0,0,.725),[(0,0),(0,.105),(.004,.145),(.009,.148),(.012,.145),(.012,0)],'burl',42,.692)
    # Eight flat felled seams on a separate canvas shell. Lines of stitching
    # sit on top of the fabric and do not cut into the surface.
    def seam(u,v,depth=.00064):
        x,y,z=body(u,v)
        return x+cos(u*tau)*depth,y+sin(u*tau)*depth,z
    for i in range(8):
        a=i*.125
        surface('flax',lambda u,v:seam(a+.0025*(u-.5),v),1,72,(.03,1.74))
        for k in range(1,59):
            v=k/60;v0=v+.007
            line([seam(a,v,.00093),seam(a,v0,.00093)],.00035,'linenTape',4)
    surface('linenTape',lambda u,v:seam(u,.378+.018*v,.0022),84,3,(1.34,.04),wrap=True)
    for v in [.378,.396]:line([seam(i/84,v,.00235) for i in range(85)],.00057,'flax',4)
    for a in [0,.5]:
        for q in [.14,.38,.548]:
            line([seam(a,q+i*.01,.0029) for i in range(15)],.0021,'ebony',5)
            x,y,z=seam(a,q+.07,.003)
            with xf((x,y,z),(0,pi/2 if a==0 else -pi/2,0)):
                lathe((0,0,0),[(0,0),(0,.012),(.003,.013),(.006,.011),(.006,0)],'brass',18)
                box((0,0,.007),(.013,.003,.002),'ebony',.00071)
        oval(seam(a,.619,.001),(.009,.071,.08),'flax',n=19,p=.77)
    lathe((0,0,1.44),[(0,0),(0,.049),(.002,.051),(.019,.051),(.021,.049),(.022,0)],'burl',37,.925)
    for z in [1.442,1.459]:hoop((0,0,z),.051,.0017,'brass',ratio=.925)
    lathe((0,0,1.462),[(0,0),(0,.019),(.004,.021),(.008,.016),(.014,.011),(.022,.01),(.03,.014),(.041,.021),(.048,.022),(.052,.023),(.061,.019),(.068,.014),(.071,0)],'walnut',29)
    hoop((0,0,1.514),.022,.0017,'brass',n=31)
    group('dy_dresscloth',(0,0,1.54))
    burial_dress(body)

    # Both objects move together. Check the complete triangulated shell.
    from mathutils.bvhtree import BVHTree
    def tree(nm):
        pivot,vertices,polygons=geom[nm][:3]
        return BVHTree.FromPolygons([v+pivot for v in vertices],polygons)
    hits=tree('dy_dressform').overlap(tree('dy_dresscloth'))
    if hits:
        p,v,f=geom['dy_dresscloth'][:3]
        bad=[v[f[idx][0]]+p for _,idx in hits]
        bad=[(t[0],t[1],t[2]) for t in bad]
        print('Contacts',len(hits),'minmax world above floor',[(min(a),max(a)) for a in zip(*bad)],flush=True)
        raise RuntimeError('Dressform intersects its black dress')
    print('Checked the full dress form against the black dress, clear.')

