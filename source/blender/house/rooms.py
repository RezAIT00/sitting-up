"""Side rooms and the house exterior cladding. Executed in build.py's namespace."""
def collision(name,bounds):
    g=Batch('co_'+name);g.box('black',*bounds);g.finish()
def bulb(name,x,y,z,ceiling,shade=False):
    g=Batch('st_'+name+'_socket')
    g.rod('black',(x,y,z+.083),(x,y,ceiling),.005,8)
    g.lathe('porcelain',x,y,[(z+.043,.017),(z+.058,.021),(z+.088,.022),(z+.098,.011),(z+.115,.010)])
    g.lathe('iron',x,y,[(ceiling-.024,.022),(ceiling-.01,.06),(ceiling,.061)])
    if shade:g.lathe('green',x,y,[(z+.035,.164),(z+.042,.168),(z+.094,.065),(z+.098,.032)],32)
    g.finish()
    g=Batch('la_lamps_'+name)
    g.lathe('porcelain',x,y,[(z-.031,.006),(z-.026,.018),(z-.016,.027),(z,.031),(z+.017,.027),(z+.034,.017),(z+.049,.014)],20)
    g.finish()
def basement():
    reset()
    g=Batch('st_basement_joists',bevel=.0019)
    for i in range(12):g.box('hem',.25,.292+i*.404,-.417,6.046,.348+i*.404,-.297,shift=(i*.192,i*.821),grain='x')
    for i in range(27):g.box('hem',.25+i*.214,.25,-.317,.462+i*.214,5.10,-.30,shift=(i*.27,i*.55),grain='y')
    g.box('plaster',1.845,.25,-2.449,3.43,.265,-.395)
    g.box('iron',1.826,.25,-2.449,1.858,.284,-.395)
    g.box('iron',3.42,.25,-2.449,3.448,.284,-.395)
    g.finish()
    pipes()
    furnace()
    fusebox()
    storage()
    if not draft:cellar_details()
    bulb('house1',4.8,2.60,-.52,-.305)
    bulb('house3',2.3,3.,-.52,-.305)
    save('basement')
def pipes():
    g=Batch('st_basement_pipes')
    for i,(x,y,z,X,Y,Z,r) in enumerate([(.32,1.04,-.55,6.04,1.04,-.55,.052),(.28,4.58,-.52,6.03,4.58,-.52,.046),
                 (.38,.25,-.61,.38,5.11,-.61,.057),(1.84,.25,-.466,1.84,5.11,-.466,.032),(.48,1.13,-.502,6.04,1.13,-.502,.019),
                 (1.06,4.51,-1.37,1.06,4.51,-.526,.064),(.36,3.62,-2.45,.36,3.62,-.575,.064),
                 (5.91,5.02,-2.45,5.91,5.02,-.43,.048),(.53,4.63,-1.48,.53,4.63,-.56,.047)]):
        A=Vector((x,y,z));B=Vector((X,Y,Z));dir=(B-A).normalized()
        mat='brass' if i in (3,4) else 'iron'
        g.rod(mat,A,B,r,18)
        for t in [.038,.32,.58,.73,.96]:
            v=A.lerp(B,t)
            g.rod(mat,v-dir*r*.54,v+dir*r*.54,r*1.25,12)
            if z==Z:g.rod('iron',v,v+Vector((0,0,-.30-z)),.006,7)
    # Staples in the north face of the last joist. At maximum sag the cable
    # underside stays above 1.99 m on the route round the sheets.
    clips=(1.,1.65,2.523,3.26,4.218,5.04,5.82)
    for i in range(4):
        y=4.803+.002*i
        z=-.336-.021*i
        for x in clips:
            g.rod('steel',(x,4.786,z),(x,y+.008,z),.0037,8)
        for span,(x,X) in enumerate(zip(clips,clips[1:])):
            sag=(X-x)**2*(.024+.008*i+.009*sin(span*4.6+i*5.1))
            def cord(t):
                return (x+(X-x)*t,y+.004*sin(t*pi),z-4.*sag*t*(1.-t))
            for k in range(10):
                g.rod('black',cord(k/10),cord((k+1)/10),.0055,8)
    for x in (5.38,3.90,2.42):
        for y in (1.20,4.40):
            g.rod('iron',(x,y,-.309),(x,y,-.465),.011)
            g.rod('steel',(x,y,-.331),(x,y,-.31),.034)
        for i in range(20):
            def line(t):return (x,1.20+t*3.20,-.45-.16*t*(1-t))
            g.rod('linen',line(i/20),line((i+1)/20),.0031,7)
    g.finish()
def fusebox():
    g=Batch('ac_fusebox',(2.95,.394,-1.10),.002)
    g.box('green',2.70,.268,-1.416,3.20,.371,-.750)
    for z in [-1.406,-.793]:g.box('green',2.705,.371,z,3.195,.407,z+.034)
    for x in [2.705,3.173]:g.box('green',x,.371,-1.372,x+.022,.408,-.793)
    g.box('iron',2.728,.371,-1.371,3.172,.379,-.794)
    g.box('black',2.87,.379,-1.348,3.03,.392,-.834)
    g.finish()
    g=Batch('st_basement_conduits')
    for i in range(5):
        x=2.762+.067*i
        g.rod('steel',(x,.307,-.75),(x,.307,-.31),.016,12)
        for z in [-.75,-.535]:g.rod('steel',(x,.307,z),(x,.307,z+.029),.020,8)
    g.rod('iron',(2.77,.315,-2.45),(2.77,.315,-1.415),.023,12)
    for z in [-1.361,-.909]:g.rod('steel',(3.192,.416,z),(3.192,.416,z+.084),.009)
    for i in range(10):
        ix=i%2;z=-.901-(i//2)*.096;x=2.909+ix*.082
        s=1 if ix==0 else -1
        g.box('black',x-.038,.39,z-.045,x+.038,.403,z+.045)
        g.box('iron',x-.03,.403,z-.036,x+.03,.407,z+.036)
        g.box('black',x-.021,.407,z-.032,x+.021,.412,z+.032)
        c=x-.103*s
        # front face plus edge reveal around cellulose tape
        k=len(g.uv)
        g.box('labels',c-.057,.38,z-.018,c+.057,.382,z+.018)
        start=k+4*4
        g.uv[start:start+4]=[(.0,1-(i+1)/10),(1.,1-(i+1)/10),(1.,1-i/10),(.0,1-i/10)]
        for zz in (z-.031,z+.031):screw(g,x+.030,.406,zz,1,.003,'steel')
        h=Batch('dy_breaker_'+str(i+1),(x,.41,z),.0016)
        with h.at(frame((x,.410,z),radians(29),'X')):
            h.box('black',-.016,-.005,-.011,.016,.031,.011)
            h.box('black',-.028,.025,-.011,.028,.039,.011)
            h.box('cream',-.024,.037,-.002,.024,.040,.002)
        b=h.finish();b['kind']='hinge';b['axis']='x';b['open']=-58.
    g.finish()
    g=Batch('dy_fusebox_door',(3.192,.416,-1.096),.002)
    g.box('green',2.708,.414,-1.399,3.19,.429,-.758)
    g.box('green',2.726,.408,-1.38,3.172,.414,-.776)
    for i in range(5):g.box('iron',2.799,.429,-.962+i*.026,3.116,.435,-.956+i*.026)
    g.box('steel',2.719,.43,-1.135,2.757,.449,-1.057)
    g.box('black',2.728,.449,-1.118,2.748,.455,-1.071)
    b=g.finish();b['axis']='z';b['open']=-108.;b['kind']='hinge'
def storage():
    # Block only the short route under the lines. North passage remains open.
    g=Batch('st_basement_trunks',bevel=.003)
    g.box('hem',4.30,.265,-2.45,5.30,1.177,-1.682)
    for a in (4.328,4.946,5.219):
        g.box('iron',a,.255,-2.45,a+.042,1.182,-1.658)
    g.box('hem',4.28,.254,-1.673,5.315,1.187,-1.585,grain='x')
    g.finish()
    collision('basement_trunk',(4.28,.25,-2.45,5.32,1.19,-.81))
    g=Batch('st_basement_freezer',bevel=.004)
    g.box('shellac',.257,1.645,-2.44,.895,2.922,-1.65)
    g.box('black',.259,1.647,-1.65,.893,2.92,-1.632)
    g.box('shellac',.251,1.64,-1.632,.902,2.93,-1.539)
    g.box('steel',.9,2.147,-1.62,.941,2.421,-1.567)
    for i in range(13):g.box('iron',.894,1.716+i*.019,-2.381,.902,1.726+i*.019,-2.241)
    g.finish()
    collision('basement_freezer',(.25,1.64,-2.45,.94,2.93,-1.53))
    g=Batch('st_basement_shelves',bevel=.0024)
    for x in [.315,.991]:
        for y in [1.343,1.538]:g.box('hem',x,y,-2.45,x+.046,y+.048,-.572)
    for j in range(5):g.box('hem',.298,1.334,-2.304+j*.358,1.05,1.597,-2.269+j*.358,grain='x',shift=(j*.2,j*.67))
    g.finish()
    collision('basement_shelves',(.296,1.332,-2.45,1.05,1.599,-.57))
    if not draft:preserves()
    # Cracked silver, one quad with the specified normal and local folding frame
    center=Vector((.55,.80,-1.65))
    xf=frame(center,atan2(-.8,.6))
    g=Batch('mi_basement',center)
    with g.at(xf):
        k=g.points([(-.35,0,-.65),(-.35,0,.65),(.35,0,.65),(.35,0,-.65)])
        g.face([k,k+1,k+2,k+3],'steel',[(0,0),(0,1),(1,1),(1,0)])
    g.finish()
    g=Batch('st_basement_cracks')
    with g.at(xf):
        g.box('hem',-.357,-.031,-.656,.357,-.002,.656)
        for x in [-.37,.35]:g.box('rail',x,-.03,-.675,x+.02,.013,.675)
        for z in [-.675,.65]:g.box('rail',-.35,-.03,z,.35,.013,z+.025)
        for j in range(8):
            x,z=.097,.016;a=j*pi/4+.16
            for i in range(17):
                X=x+cos(a)*.049;Z=z+sin(a)*.049
                if abs(X)>.35 or abs(Z)>.65:break
                g.rod('iron',(x,.001,z),(X,.001,Z),.0008,5)
                x,z=X,Z;a+=rng.uniform(-.20,.20)
    g.finish()

def tubecloth(g,m,rows,n=24,wrinkle=.012):
    # Elliptical rings with folds that track the hanging grain.
    for j,(x,y,z,rx,ry) in enumerate(rows):
        pts=[]
        for k in range(n):
            a=k*2*pi/n
            r=wrinkle*(.45*cos(a*5+.8*z)+.34*sin(a*9-2.0*z)+.43*sin(a*6+z*3))
            pts.append((x+(rx+r)*cos(a),y+(ry+r)*sin(a),z+r*.56))
        i=g.points(pts)
        if j==0:g.face(list(range(i,i+n))[::-1],m)
        else:
            for k in range(n):
                a=i+k;b=i+(k+1)%n
                s=pi*(rx+ry)
                g.face([a-n,b-n,b,a],m,[(s*k/n,rows[j-1][2]),(s*(k+1)/n,rows[j-1][2]),(s*(k+1)/n,z),(s*k/n,z)],True)
    g.face(list(range(i,i+n)),m)
def boots(g,x,y,turn,m):
    with g.at(frame((x,y,0),turn)):
        tubecloth(g,'black',[(0,0,.004,.072,.141),(0,0,.012,.076,.145),(0,0,.02,.075,.144),(0,0,.029,.075,.144),(0,0,.033,.072,.143)],32,.002)
        tubecloth(g,m,[(0,0,.03,.074,.143),(0,0,.051,.071,.142),(0,.004,.072,.069,.138),
            (0,.026,.093,.062,.106),(0,.054,.135,.052,.071),(0,.061,.155,.053,.065),
            (.006,.064,.188,.059,.066),(.003,.072,.252,.063,.071),(.008,.067,.304,.070,.078),(.008,.067,.317,.071,.081),
            (.008,.067,.322,.073,.082),(.008,.067,.326,.070,.079),(.008,.067,.325,.065,.076),
            (.008,.067,.318,.064,.074),(.003,.068,.248,.057,.067),(.004,.058,.153,.046,.061)],36,.0024)
        for z,cx,cy,rx,ry,r in [(.035,0,0,.074,.144,.0028),(.158,0,.061,.053,.066,.0019),(.311,.008,.067,.071,.081,.0023),(.321,.008,.067,.072,.083,.0032)]:
            bend(g,'rubber',[(cx+rx*cos(a),cy+ry*sin(a),z+.0013*cos(5*a)) for a in (2*pi*j/40 for j in range(41))],r,6)
        for i in range(9):
            w=.065*sqrt(1-((i-4)*.212)**2)
            g.box('black',-w,-.121+i*.029,-.0001,w,-.107+i*.029,.008)
        # Folded pull and continuous, overlapping vulcanised band.
        bend(g,'galosh',cubic((.0,.144,.283),(.003,.171,.391),(.014,.099,.37),(.019,.138,.299)),.005,8)
        sign=-1 if y in (7.271,8.116) else 1
        def strap(u,t):
            a=(u*2.32-.12)*pi-pi*.5+sign*.29
            z=.239+.021*t+.002*sin(a*2+sign)
            extra=.0022*cos(a*6)+(.004 if u<.14 else 0)
            return (.003+(.066+.0028*t+extra)*cos(a),.071+(.076+.002*t+extra)*sin(a),z)
        clothgrid(g,'galosh',53,3,strap,.491,.021,mm=.0021)
        for v in [.04,.96]:bend(g,'galosh',[strap(i/61,v) for i in range(62)],.00195,6)
        a=sign*.29-pi*.5
        with g.at(frame((.003+.0745*cos(a),.071+.086*sin(a),.249),a+pi/2)):
            for z in [-.012,.012]:g.rod('brass',(-.014,0,z),(.014,0,z),.00185,8)
            for p in [-.014,.014]:g.rod('brass',(p,0,-.012),(p,0,.012),.00185,8)
            g.rod('plate',(.012,0,0),(-.016,-.002,0),.0013,8)
            g.box('galosh',.016,-.0008,-.013,.023,.008,.013)
            g.rod('black',(0,.001,0),(0,.007,0),.0023,8)
def mudroom():
    reset()
    for i in range(2):
        y=7.605+.649*i
        g=Batch('st_mudroom_machine'+str(i+1),bevel=.0057)
        g.box('black',4.773,y+.016,.001,5.298,y+.621,.072)
        g.box('shellac',4.752,y,.057,5.342,y+.634,.841)
        g.box('black',4.751,y,.839,5.341,y+.634,.851)
        g.box('shellac',4.737,y-.001,.851,5.344,y+.635,.883)
        g.box('shellac',4.735,y,.883,4.851,y+.636,1.054)
        g.box('plate',4.85,y+.019,.897,4.863,y+.617,1.043)
        if i:
            g.box('black',5.34,y+.074,.159,5.361,y+.552,.720)
            g.box('shellac',5.355,y+.082,.168,5.373,y+.543,.711)
            g.box('steel',5.371,y+.487,.388,5.398,y+.522,.54)
            for j in range(4):g.box('iron',5.342,y+.045,.095+.014*j,5.352,y+.573,.102+.014*j)
        else:
            g.box('black',4.877,y+.048,.881,5.286,y+.587,.888)
            g.box('shellac',4.886,y+.057,.883,5.28,y+.579,.894)
            g.box('steel',5.251,y+.251,.891,5.285,y+.379,.914)
        g.finish()
        g=Batch('st_mudroom_dials'+str(i))
        machine(g,i,y)
        g.finish()
    g=Batch('st_mudroom_hooks',bevel=.0025)
    g.box('oak',6.916,7.10,1.65,6.95,8.60,1.811,grain='x')
    g.box('shellac',6.644,7.034,1.946,6.948,8.652,1.984)
    g.box('shellac',4.70,7.51,1.618,4.93,9.032,1.654)
    for y in [7.579,8.923]:
        g.box('iron',4.71,y,1.343,4.731,y+.021,1.618)
        g.rod('iron',(4.721,y,1.358),(4.902,y,1.618),.012)
    g.finish()
    g=Batch('st_mudroom_hangers')
    for i,m in enumerate(('melton','fawn','loden','cran','melton','wheat')):
        y=7.195+.256*i
        g.rod('iron',(6.919,y,1.696),(6.798,y,1.754),.008)
        g.rod('iron',(6.915,y,1.704),(6.85,y,1.679),.008)
        coat(i+1,y,m)
    trappings(g)
    g.lathe('coat',6.799,7.492,[(1.984,.138),(1.994,.138),(2.0,.099),(2.092,.092),(2.109,.063)],22)
    g.finish()
    g=Batch('st_mudroom_boots')
    for j in range(4):boots(g,6.703,[7.271,7.484,8.116,8.337][j],-pi*.5+rng.uniform(-.23,.17),'rubber' if j<2 else 'green')
    g.finish()
    g=Batch('st_mudroom_salt')
    for i in range(269):
        x=rng.gauss(6.30,.27);y=rng.gauss(8.254,.49)
        if not (5.46<x<6.90 and 7.07<y<9.85):continue
        r=rng.uniform(.0009,.0038)
        g.lathe('salt',x,y,[(0,r),(.9*r,r*.65),(1.35*r,.25*r)],5,False)
    g.finish()
    bulb('house2',5.81,8.19,2.38,2.65,True)
    save('mudroom')

def siding():
    g=Batch('st_outside_clapboards')
    for axis,line,s,U in [('y',0,-1,7.2),('y',10.2,1,7.2),('x',0,-1,10.2),('x',7.2,1,10.2)]:
        openings=[]
        for d in P['windows']+P['doors']:
            if d['axis']!=axis or line not in d['at']:continue
            base=R[d.get('room',d.get('a'))]['z']
            a,b=d['span']
            openings.append((a-.065,b+.065,base+d.get('bottom',0)-.009,base+d['top']+.073))
        with g.at(orient(axis,line)):
            g.box('hem',0,min(-s*.001,s*.019),-.308,U,max(-s*.001,s*.019),-.014)
            for j in range(41):
                lo=-.018+j*.14
                for i,k,a,b in rectangles(0,U,lo,lo+.14,openings):
                    if k-i<.003 or b-a<.003:continue
                    g.sweep('green',(i,0,a),(0,s,0),(0,0,1),(1,0,0),
                         [(-.0004,0),(.014,0),(.016,.0018),(.0049,b-a),(-.0004,b-a)],k-i)
            for u in (.037,U-.037):
                g.box('cream',u-.061,min(0,.027*s),-.005,u+.061,max(0,.027*s),5.737)
            g.box('cream',-.27,min(0,.29*s),5.63,U+.27,max(0,.29*s),5.74)
    g.finish()
    g=Batch('st_outside_gables')
    g.sweep('green',(0,0,5.72),(1,0,0),(0,0,1),(0,1,0),[(0,0),(7.2,0),(3.6,1.89)],10.2)
    for s in (-1,1):
        a,b=sorted((3.6,3.6+s*4.04))
        za=7.64-abs(a-3.6)*.525
        zb=7.64-abs(b-3.6)*.525
        for m,d,h in [('hem',0,.116),('snow',.116,.203)]:
            g.sweep(m,(0,-.39,0),(1,0,0),(0,0,1),(0,1,0),[(a,za+d),(b,zb+d),(b,zb+h),(a,za+h)],10.98)
    for x in (-.438,7.638):
        g.rod('steel',(x,-.36,5.55),(x,10.56,5.55),.054)
        X=-.054 if x<0 else 7.254
        y=.177 if x<0 else 10.06
        g.rod('steel',(X,y,-.30),(X,y,5.196),.047)
        g.rod('steel',(X,y,5.196),(x,y,5.55),.047)
        for z in (.4,2.61,4.88):g.rod('iron',(X,y,z),(X,y,z+.04),.052)
    g.box('basement',1.103,3.04,6.84,1.805,3.792,8.162)
    g.box('snow',1.076,3.021,8.162,1.833,3.821,8.227)
    g.finish()
