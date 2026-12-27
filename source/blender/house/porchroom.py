"""Mudroom. Simulated coat shells with tailored plackets, cuffs, lapels and closures."""
import numpy as np
for m,base in [('melton','coat'),('loden','coat'),('fawn','knit'),('cran','coat'),('wheat','knit')]:
    maps[m]=(.51,.49,'yarn_'+m,'yarn_'+base)
    palette[m]=palette['coat']
maps.update({'rubber':(.41,.356,'rubber'),'thaw':(1,1,'thaw')})
palette.update({'rubber':('342f29',.36),'thaw':('38322a',.22)})
def clothgrid(g,m,nx,ny,fn,w,h,flip=False,mm=.00185):
    # Surface thickened along its simulated normals. Close all four selvedges.
    A=np.array([[list(fn(i/nx,j/ny)) for i in range(nx+1)] for j in range(ny+1)])
    N=np.cross(np.gradient(A,axis=1),np.gradient(A,axis=0));N/=np.maximum(1.e-7,np.linalg.norm(N,axis=-1)[:,:,None])
    if flip:N=-N
    a=g.points((A+N*mm).reshape(-1,3));b=g.points((A-N*mm).reshape(-1,3));W=nx+1
    for j in range(ny):
        for i in range(nx):
            p=W*j+i
            uv=[(i*w/nx,j*h/ny),((i+1)*w/nx,j*h/ny),((i+1)*w/nx,(j+1)*h/ny),(i*w/nx,(j+1)*h/ny)]
            for k,d in [(a,1),(b,-1)]:
                s=-d if flip else d
                g.face([k+p,k+p+1,k+p+1+W,k+p+W][::s],m,uv[::s],True)
    loop=list(range(W))+list(range(W*2-1,(ny+1)*W,W))+list(range((ny+1)*W-2,ny*W-1,-1))+list(range((ny-1)*W,0,-W))
    for i,j in zip(loop,loop[1:]+loop[:1]):
        g.face([a+i,b+i,b+j,a+j][::-1 if flip else 1],m)
def coat(num,u,m):
    x=6.798 if num!=6 else 6.741
    g=Batch('dy_coat'+str(num),(x,u,1.754))
    with g.at(frame((x,u,1.754),[.14,-.31,.04,.21,-.43,.04][num-1])):
        A=np.load(HERE/('hanging%d.npy'%(num-1)))
        # Reduce the narrow kinks from the numerical pins. A rounded return
        # running down the opening keeps the facing out of the undercloth.
        for step in range(4):
            B=A.copy()
            A[1:-1,1:-1]=.52*B[1:-1,1:-1]+.12*(B[:-2,1:-1]+B[2:,1:-1]+B[1:-1,:-2]+B[1:-1,2:])
            A[1:-1,[0,-1]]=.55*B[1:-1,[0,-1]]+.225*(B[:-2,[0,-1]]+B[2:,[0,-1]])
        A[:,:,0]=A[:,:,0]*1.05-.028
        for i in range(6):
            for j in [i,-1-i]:
                A[:,j,0]-=.027*(1-i/6.)**2
        A[:,:,1]*=1.07
        ny,nx,_=A.shape
        N=np.cross(np.gradient(A,axis=1),np.gradient(A,axis=0));N/=np.maximum(.0001,np.linalg.norm(N,axis=-1)[:,:,None])
        L=-float(A[0,0,2])
        def coatpt(u,t,s=.0):
            y=t*(ny-1);x=u*(nx-1);i=min(nx-2,int(x));j=min(ny-2,int(y));y-=j;x-=i
            def lerp(q):return (q[j,i]*(1-x)+q[j,i+1]*x)*(1-y)+(q[j+1,i]*x+q[j+1,i+1]*(1-x))*y
            return Vector(lerp(A)+s*lerp(N))
        clothgrid(g,m,nx-1,ny-1,coatpt,.715,L,mm=.00215)
        for j in (0,1):
            def lap(u,t):
                f=.047+.064*math.exp(-((t-.847)/.102)**2)
                k=abs(j-.005-u*f)
                return coatpt(k,t,.002)+Vector((-.006-.006*sin(u*pi)-max(0,.036*(t-.64)),0,0))
            clothgrid(g,m,6,48,lap,.058,L,flip=j==1)
            bend(g,m,[lap(.01,i/52) for i in range(53)],.0025,6)
            for stitch in range(123):
                t=(stitch+.38)/123
                p=lap(.414,t);q=lap(.414,t+.0039)
                g.rod('coat' if num%2 else 'rail',p-Vector((.00235,0,0)),q-Vector((.00235,0,0)),.00051,4)
            if j:
                for t in [.195,.32,.445,.57,.695]:
                    p=lap(.494,t)
                    g.rod('iron',p,p+Vector((-.006,0,0)),.011,18)
                    g.rod('black',p+Vector((-.005,0,0)),p+Vector((-.007,0,0)),.007,12)
        # Collar rolls outward from the pinned neckline. Contrasting lining on two wool coats.
        def collar(u,t):
            a=pi+.45+u*(2*pi-.90)
            r=.05+.067*sin(t*1.95)
            h=-.142+.183*t+.043*cos(a)-.025*cos(2*pi*u)
            return -.034+r*cos(a)+.007*sin(5*a),r*sin(a),h+.01*cos(a*4+num)
        clothgrid(g,m,34,11,collar,.63,.17,mm=.0048)
        bend(g,'fawn' if num==1 else 'wheat' if num==4 else m,[collar(j/44,1) for j in range(45)],.007,8)
        for s in (-1,1):
            # Bent sleeves, flattened in the closely spaced stack. Compressed
            # diagonal folds at the elbow, a rolled cuff and a stitched seam.
            length=.65+.036*sin(num*5+s)
            def point(u,v):
                a=2*pi*u;z=-.135-(1-v)*length
                sinv=sin(v*pi)
                elbow=math.exp(-((v-.514)/.231)**2)
                fold=.004*sin(6*a+num+v*2)+.003*cos(a*9-3*v)
                fold+=elbow*(.008*cos(v*31+2*sin(a))+.006*sin(v*54+2.45*cos(a)))
                fold+=.004*sin(4*a+3*cos(v*7))
                cap=min(1,.23+7.2*(1-v))
                rad=.041+.022*v+fold
                cx=-.107+.057*v-.013*sinv+.018*cos(v*6+s+num)
                cy=s*(.085+.013*sinv-.048*v**8)+.008*cos(v*3+num)
                return Vector((cx+rad*cap*1.245*cos(a),cy+rad*.785*cap*sin(a),z+.008*sin(4*a+3*v)+s*.016*sin(a)))
            clothgrid(g,m,28,40,point,.338,length,mm=.0026)
            def cuff(u,t):
                p=point(u,t*.081);return p+Vector((.006*cos(2*pi*u),.006*sin(2*pi*u),-.009))
            clothgrid(g,m,22,4,cuff,.341,.061,mm=.0036)
            bend(g,m,[point(.53,k/38)-Vector((.0022,0,0)) for k in range(39)],.0024,6)
            bend(g,m,[cuff(k/27,.88) for k in range(28)],.003,6)
            p=cuff(.484,.44)
            g.rod('brass',p,p+Vector((-.007,0,0)),.007,12)
        bend(g,m,[coatpt(i/48,.012,.002) for i in range(49)],.0032,6)
    o=g.finish();o['wanders']=1
    if num==6:o['initially_hidden']=1

def machine(g,i,y):
    # Painted cabinet seams, capped levelling feet, controls under a clear lens.
    card(g,(0,1520+i*256,1536,256),(4.864,y+.318,.970),.589,.125)
    for p in [y+.02,y+.603]:
        for x in [4.794,5.306]:g.rod('rubber',(x,p,0),(x,p,.022),.018,12)
        g.box('zinc',4.862,p,.899,4.868,p+.011,1.043)
        for z in [.914,1.031]:bolt(g,(4.866,p+.006,z),(1,0,0),'steel',.0031)
    for zz in [.895,1.037]:
        g.box('cast',4.862,y+.024,zz,4.867,y+.613,zz+.006)
    for j,r in enumerate([.022,.024,.039]):
        u=y+.0235+.589*([239,598,1226][j]/1536)
        with g.at(frame((4.864,u,.970),pi/2,'Y')):
            g.lathe('black',0,0,[(0,r*1.07),(.006,r*1.1),(.009,r)],30)
            g.lathe('shellac',0,0,[(.006,r),(.013,r*1.02),(.031,r*.91),(.034,r*.875),(.035,r*.82)],36)
            g.lathe('steel',0,0,[(.035,r*.813),(.036,r*.808),(.037,r*.759)],30)
            for k in range(31):
                a=2*pi*k/31
                g.rod('shellac',(r*cos(a),r*sin(a),.013),(.89*r*cos(a),.89*r*sin(a),.031),.00118,5)
            with g.at(frame((0,0,.037),[1.35,-.38,.66][j]+i*.63)):
                g.box('shellac',-r*.92,-r*.146,0,r*.82,r*.146,.01)
                g.box('red',-r*.89,-.0012,.01,-r*.41,.0012,.011)
    if not i:
        for j,u in enumerate([y+.165,y+.352]):
            # Angle stops. Flared brass nut and copper behind the machine.
            g.rod('zinc',(4.699,u,1.24),(4.722,u,1.24),.042,24)
            g.rod('brass',(4.72,u,1.24),(4.78,u,1.24),.018,18)
            g.rod('brass',(4.748,u,1.24),(4.758,u,1.24),.024,6)
            g.rod('zinc',(4.778,u,1.24),(4.798,u,1.24),.011,12)
            g.rod('steel',(4.762,u,1.17),(4.762,u,1.248),.015,12)
            g.rod('brass',(4.762,u,1.161),(4.762,u,1.198),.024,8)
            for k in range(4):
                v=.035*cos(k*pi/2+.5*j);w=.035*sin(k*pi/2+.5*j)
                g.rod('blue' if j else 'red',(4.798,u,1.24),(4.798,u+v,1.24+w),.006,9,.009)
            bolt(g,(4.8,u,1.24),(1,0,0),'steel',.008)
            bend(g,'rubber',cubic((4.762,u,1.168),(4.765,u,1.109),(4.719,u+.08,1.142),(4.718,u+.055,.834)),.0124,10)
        for u in [y+.114,y+.515]:
            g.rod('steel',(4.88,u,.892),(4.88,u+.047,.892),.007,10)
    else:
        # Corner clips, cloth filter and a stray piece of lint.
        for z in [.245,.622]:
            g.box('zinc',5.37,y+.069,z,5.379,y+.105,z+.044)
            g.rod('steel',(5.38,y+.082,z),(5.38,y+.082,z+.046),.006)
            bolt(g,(5.377,y+.1,z+.021),(1,0,0),'steel',.003)
        g.box('black',4.942,y+.5,.882,5.178,y+.544,.887)
        g.box('shellac',4.945,y+.503,.886,5.175,y+.539,.889)
        g.rod('zinc',(5.027,y+.528,.891),(5.067,y+.528,.891),.005)
        for _ in range(19):
            a=rng.uniform(5.06,5.158);b=rng.uniform(y+.462,y+.50)
            g.rod('felt',(a,b,.884),(a+.011,b+rng.uniform(-.005,.006),.8855),.00056,4)
def bottle(g,x,y,z,k,m,h,r):
    # Blow-moulded, offset neck and handle. Two rounded ribs stiffen the base.
    s=r*.38 if k in (1,2,3) else 0
    rows=[(0,.91,0),(.009,1,0),(.022,1,0),(.026,.976,0),(.03,1,0),(h*.62,1,0),(h*.675,.963,0),(h*.715,.83,-.21*s),(h*.787,.57,-.8*s),(h*.823,.413,-s),(h*.90,.404,-s)]
    n=36
    for j,(a,R,o) in enumerate(rows):
        i=g.points([(x+r*R*cos(t*2*pi/n),y+o+r*R*sin(t*2*pi/n),z+a) for t in range(n)])
        if j==0:g.face(list(range(i,i+n))[::-1],m);continue
        for t in range(n):
            p=i+t;q=i+(t+1)%n
            g.face([p-n,q-n,q,p],m,[(t*.011,rows[j-1][0]),((t+1)*.011,rows[j-1][0]),((t+1)*.011,a),(t*.011,a)],True)
    g.face(list(range(i,i+n)),m)
    if s:
        y1=y+r*.96
        bend(g,m,cubic((x,y1,z+.568*h),(x,y1+.047,z+.81*h),(x,y+.04,z+.82*h),(x,y-s,z+h*.84)),.0095,12)
    cap='shellac' if k in (1,3,5) else 'blue'
    g.lathe(cap,x,y-s,[(z+.861*h,r*.476),(z+.869*h,r*.496),(z+.88*h,r*.409),(z+.885*h,r*.54),(z+.985*h,r*.532),(z+h,r*.476)],30)
    for t in range(28):
        a=t*pi/14;u=x+r*.532*cos(a);v=y-s+r*.532*sin(a)
        g.rod(cap,(u,v,z+.902*h),(u,v,z+.981*h),.0013,5)
    wrapper(g,(336*(k%3),896+312*(k//3),336,312),(x,y,z+.36*h),r+.00085,rng.uniform(-.4,.25),2.40,.47*h)
def trappings(g):
    for x,y,z,Y,s in [(4.93,7.51,1.618,9.032,1),(6.644,7.034,1.946,8.652,-1)]:
        for z1 in [z+.004,z+.031]:
            g.rod('cream',(x,y,z1),(x,Y,z1),.005)
        g.box('cream',x-.004,y,z+.004,x+.004,Y,z+.031,grain='y')
        for v in [y+.11,Y-.14]:
            bolt(g,(x+s*.003,v,z+.018),(s,0,0),'brass',.0035)
            if s<0:
                g.rod('cast',(6.931,v,z-.234),(6.674,v,z-.003),.009,8)
                g.box('cast',6.931,v-.017,z-.241,6.95,v+.017,z)
    # Bleach, fabric softener and two open paper cartons.
    for i,(y,k,m,h,r) in enumerate([(7.877,2,'shellac',.318,.073),(8.104,1,'red',.293,.064),(8.285,3,'blue',.259,.067),(8.704,5,'green',.218,.044)]):
        bottle(g,4.814+.013*cos(i*5),y,1.654,k,m,h,r)
    for y,k,m,h,w in [(7.631,0,'blue',.29,.212),(8.506,4,'trim',.214,.178)]:
        g.box(m,4.743,y-w*.5,1.654,4.866,y+w*.5,1.654+h)
        card(g,(336*(k%3),896+312*(k//3),336,312),(4.867,y,1.654+.5*h),w*.985,h*.985)
        g.box('felt',4.755,y-w*.5+.008,1.654+h,4.853,y+w*.5-.006,1.655+h)
        with g.at(frame((4.866,y,h+1.654),.142,'Y')):
            g.box(m,-.08,-w*.5,-.001,0,w*.5,.0015)
    # A bent enameled cup full of clothes pegs.
    g.lathe('blue',4.813,8.879,[(1.654,.046),(1.659,.051),(1.757,.058),(1.76,.06)],24)
    g.rod('black',(4.813,8.879,1.76),(4.813,8.879,1.761),.054,22)
    for i in range(6):
        with g.at(frame((4.813+.034*cos(i*2.6),8.879+.03*sin(i*2.6),1.757),rng.uniform(-.394,.55),'X')):
            g.box('hem',-.007,-.008,-.01,.007,.008,.036+.017*cos(i))
            g.rod('steel',(-.01,0,.015),(.01,0,.015),.0046,10)
    # Feed mill calendar beside the back door
    g.box('felt',4.895,9.931,1.101,5.259,9.949,1.648)
    card(g,(1536,1152,512,768),(5.077,9.93,1.374),.364,.546,'-y')
    for i in range(24):
        x=4.912+i*.014
        bend(g,'steel',[(x,9.932+.016*cos(t*pi/7),1.639+.013*sin(t*pi/7)) for t in range(15)],.0013,6)
    bolt(g,(5.077,9.929,1.625),(0,-1,0),'brass',.006)
    # Empty collar and braided lead, hanging from a spare wall hook.
    g.box('oak',6.914,8.666,1.425,6.95,8.785,1.54)
    g.rod('brass',(6.925,8.729,1.456),(6.822,8.729,1.498),.009)
    for j in range(2):
        pts=[]
        for i in range(66):
            a=pi*2*i/65
            pts.append((6.827-.016*j+.016*sin(a*3),8.73+.033*sin(a)+.019*sin(6*a+j),1.49-(.36+.063*j)*(1-cos(a))))
        bend(g,'red',pts,.0098,10)
    g.rod('brass',(6.807,8.729,.639),(6.807,8.729,.561),.008)
    bend(g,'brass',[(6.807,8.729+.013*cos(a),.545+.021*sin(a)) for a in (i*.28 for i in range(21))],.004,7)
    bend(g,'rail',[(6.789,8.726+.088*cos(a),1.383+.114*sin(a)) for a in (i*pi/20 for i in range(41))],.013)
    g.rod('brass',(6.774,8.725,1.255),(6.781,8.725,1.255),.023,14)
    # Water over linoleum. Salt crystals are a separate scatter in rooms.py.
    strip(g,'thaw',[(4.71,6.75,.0008),(6.94,6.75,.0008),(6.94,9.94,.0008),(4.71,9.94,.0008)])
    bag(g,4.966,9.552,0,.52,.188,.142)
    bag(g,6.782,7.992,1,.37,.223,.121,1.982)
    for y in [7.814,8.242]:
        for j in range(2):
            g.lathe(['melton','fawn'][j],6.79,y,[(1.984+.046*j,.086),(1.99+.046*j,.096),(2.019+.046*j,.09),(2.03+.046*j,.08)],20)
    collision('mudroom_salt',(4.73,9.375,0,5.167,9.731,.54))
def bag(g,x,y,k,h,w,d,z=0):
    rows=[]
    for j in range(27):
        t=j/26;a=.82+.15*sin(pi*t)+.063*cos(14*t)
        rows.append((x+.011*sin(t*9),y-.023*t,z+.002+t*h,w*a,d*(.99+.1*sin(t*6)-.87*t**7)))
    if k:
        with g.at(frame((x,y,z),-pi*.5)):
            tubecloth(g,'trim',[(X-x,Y-y,Z-z,W,H) for X,Y,Z,W,H in rows],34,.008)
            g.box('felt',-w*.905,-.043,h-.012,w*.927,-.031,h+.014)
            card(g,(1024,1332,512,180),(0,-d*1.09,.557*h),w*1.55,h*.274,'-y')
    else:
        tubecloth(g,'felt',rows,34,.008)
        g.box('trim',x-w*.86,y-.037,z+h-.018,x+w*.91,y-.021,z+h+.008)
        card(g,(1024,1152,512,180),(x,y-d*1.166,z+.53*h),w*1.63,h*.221,'-y')
