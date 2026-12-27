"""Cached physics, standing collars and compressed, creased sleeves."""
import numpy as np
palette.update({'knit':('617968',.89),'voile_decal':('ecd4b1',.91,0,.66),'enamel':('e1d9c7',.25),'butter':('e7ba63',.24),
'paint0':('cabc9e',.35),'paint1':('cabc9e',.39),'foil':('c5c7c8',.27,.92),'clear_glass':('e7ede6',.055,0,.39),
'ring_decal':('71401d',.44,0,.3),'smoke_glass':('211b1c',.18,.15,.44),'doily_cut':('e5dbc2',.9)})
def garment(k):
    coat=k=='coat'
    a=np.load(here/(k+'_drape.npy')); ny,nx,_=a.shape
    if not coat:
        # The knit gathers below the two grip points on the chair rail. Preserve
        # the simulated contact while drawing the loose back in towards the hem.
        for row in range(46,ny):
            t=(row-46)/(ny-47)
            drop=min(1,t*5)**1.6
            for col in range(nx):
                u=col/(nx-1)
                wave=0
                for i,(start,end,gain) in enumerate([(.223,.174,.037),(.349,.398,.024),(.538,.60,.044),(.796,.807,.036),(.955,.985,.024)]):
                    mid=start+(end-start)*t+.016*sin(i*4.1+3*t)
                    w=.038+.012*t+.006*cos(i*2.31)
                    wave+=gain*exp(-((u-mid)/w)**2)
                a[row,col,0]-=(u-.5)*.051*t
                a[row,col,1]+=(.003+wave*1.62)*drop*(.38+.62*sqrt(t))
                a[row,col,2]+=t*t*(.013*sin(16*u)+.25*wave)
    n=np.cross(np.gradient(a,axis=1),np.gradient(a,axis=0))
    n/=np.maximum(.00001,np.linalg.norm(n,axis=-1)[:,:,None])
    def pt(u,v,h=.002):
        x,y=min(nx-1,max(0,u*(nx-1))),min(ny-1,max(0,v*(ny-1)))
        i=min(nx-2,int(x));j=min(ny-2,int(y))
        f=x-i;t=y-j
        def mix(p):return (p[j,i]*(1-f)+p[j,i+1]*f)*(1-t)+(p[j+1,i]*(1-f)+p[j+1,i+1]*f)*t
        return Vector(mix(a)+mix(n)*h)
    uv=lambda u,v:(u*1.42,v*3.05)
    grid(nx-1,ny-1,pt,k,uvfn=uv)
    if coat:grid(nx-1,ny-1,lambda u,v:pt(u,v,-.002),k,rev=True,uvfn=uv)
    for s in [0,1]:
        grid(nx-1,1,lambda u,v:pt(u,s,.002-.004*v),k,rev=s==0)
        grid(ny-1,1,lambda v,u:pt(s,v,.002-.004*u),k,rev=s==1)
        tube([pt(u/56,s*.981+.009,.0028) for u in range(57)],.0023,k,5)
    if not coat:
        # Narrow ribbing, bar tack and a little sag between the shoulders.
        grid(nx-1,5,lambda u,v:pt(u,.959+v*.041,.004+.0016*sin(pi*v)),k,rev=False,uvfn=lambda u,v:(u*1.4,v*.08))
        tube([pt(j/68,.959,.0042) for j in range(69)],.0019,k,5)
        for j in range(49):
            u=.008+j*.0205
            tube([pt(u,.961+v*.012,.0054) for v in range(4)],.0016,k,4)
    center=.521 if coat else .416
    high=.604 if coat else .555
    # Front opening, stitched edge, horn buttons and welt pocket.
    for s in [-1,1]:
        def edge(v):
            return center+s*(.007+.146*max(0,(v-.274)/.315)**1.31)+.015*sin(11*v)
        def seam(u,t):
            v=t*(high-.01)
            w=.043+(.124 if coat else .034)*max(0,1-abs(v-.485)*6)
            return pt(edge(v)+s*w*u,v,.005+.003*(1-u)+.011*sin(u*pi)*max(0,1-abs(v-.486)*6.2))
        grid(6,59,seam,k,rev=s<0,uvfn=lambda u,v:(.18*u,v*1.74))
        for u in [.055,.975]:tube([seam(u,j/62) for j in range(63)],.00165,k,5)
        if s<0:
            for j in range(4):
                v=.061+j*.069;x=edge(v)+s*.029
                p=pt(x,v,.011);direction=(pt(x,v,.015)-pt(x,v,.002)).normalized()
                ang=tuple(direction.to_track_quat('Z','Y').to_euler())
                with at(p,ang):
                    drum((0,0,0),.0108 if coat else .0086,.004,'ebony' if coat else 'bone',n=16)
                    hoop((0,0,.002),.0084 if coat else .0062,.0009,'bronze',n=18)
                    for b in [-.0019,.0019]:drum((b,0,.0024),.001,.0005,k,n=6)
        if not coat:
            # Both raglan sleeves slipped to the back of the chair. The left
            # elbow crumples against the post. The other arm hangs nearly free.
            def arm(u,v):
                t=tau*u
                f=.507+s*(.339-.074*v-.061*v*v+.041*sin(5*v+s))
                width=.126-.043*v+.008*cos(v*13+s)
                w=width*cos(t+.23*sin(v*3+s))
                w+=.007*cos(16*v+2.21*sin(t))+.008*sin(v*26+.48*s)
                vert=.505+v*.602+.012*sin(t*2+s+v*5)+.009*cos(v*12)
                a=pt(f+w,min(1,vert),0)
                if vert>1:a.z-=(vert-1)*1.02
                a.x+=s*(.014*sin(v*pi)+.022*v**3)
                elbow=exp(-((v-.546)/.173)**2)
                radius=(.021+.005*cos(6*t+2.31*v)+.006*cos(4*t+v*8))*(1-.29*v)
                a.y+=min(1,v*5)*(.026+.021*v+.009*sin(v*8+s))
                a.y+=sin(t)*radius+.009*cos(19*v+cos(t)*4.31)*(.35+elbow)
                a.y+=elbow*.007*cos(44*v+sin(t+.87)*3.64)
                a.z+=.009*sin(7*t+v*3)*elbow+.022*cos(t+s)*v**5+.037*s*v
                return a
            grid(18,43,arm,'elbow',True,True)
            for v in [.9,.923,.989,.999]:
                tube([arm(j/24,v) for j in range(25)],.0027,'knit',5)
            tube([arm(.014,j/43) for j in range(44)],.0016,'knit',4)
            grid(18,3,lambda u,v:arm(u,.909+v*.09)+Vector((.003*cos(u*tau),.003*sin(u*tau),0)),'knit',True,True,uvfn=lambda u,v:(u*.53,v*.24))
            continue
        def sleeve(t,v):
            # A flattened empty arm, with a folded cuff. Its underside rides the body.
            w=.115-.019*v+.009*cos(12*v)
            ang=t*tau
            u=(.50+s*(.318-.064*v+.052*sin(pi*v)) if coat else .48+s*(.339-.11*v+.023*sin(4*v)))
            if coat and s==1:u-=.193*v**2.01
            u+=cos(ang)*w
            u+=.016*cos(15*v+s+2*sin(ang))+.011*sin(25*v)
            y=(high-.028)*(1-v)+(.065 if s==1 else .133)*v
            y+=.012*cos(ang+v*5)+.009*sin(5*v)+v**4*.018*cos(ang)
            flat=.010+.008*exp(-((v-.08)/.131)**2)+.004*cos(v*24+2*tau*t)
            h=.017+.005*sin(18*v+cos(ang)*4)+flat*sin(ang)
            h+=.005*cos(v*51+cos(ang)*2.3)*max(0,1-abs(v-.55)*3)
            return pt(u,y,h+.006*v*v)
        grid(20,44,sleeve,k,True,False,lambda u,v:(u*.79,1.46*v))
        for v in [1,.984,.921]:
            tube([sleeve(j/26,v) for j in range(27)],.0026,k,5)
        tube([sleeve(.016,j/42) for j in range(43)],.00164,k,5)
        for j in range(2 if coat else 0):
            p=sleeve(.26,.948-.038*j)
            ball(p,(.011,.009,.009),'ebony',n=9)
    # Turned collar on top of the rail.
    def collar(u,v):
        x=center+(u-.5)*(.39+.126*v)
        t=high-.022+.065*v-(2*u-1)**4*(.071+.013*v)
        return pt(x,t,.006+.011*sin(v*pi)+.008*v)
    grid(35,8,collar,k)
    for v in [.04,.982]:tube([collar(j/38,v) for j in range(39)],.0025,k,6)
    if coat:
        def scarf(u,v):
            t=.124+.864*v
            height=.011+.043*min(1,max(0,(.663-t)*12))*min(1,max(0,(t-.083)*14))
            x=.164+u*.193+.034*sin(v*8.71-.63)
            q=pt(x,t,0)
            # Average the rail normals over a few elements to bridge sharp folds.
            norm=Vector((0,0,0))
            for i in [-.031,0,.031]:
                for j in [-.027,0,.027]:norm+=pt(x+i,t+j,.1)-pt(x+i,t+j,0)
            return q+norm.normalized()*(height+.008*sin(8*u+4*v)+.004*sin(u*14+.3))
        grid(14,47,scarf,'scarf',uvfn=lambda u,v:(.34*u,3.45*v))
        for j in range(23):
            p=scarf(j/23,0)
            tube([p,p+Vector((.004*sin(j),-.021,.003)),p+Vector((.006*sin(j),-.046,-.001-.003*cos(j)))],.0015,'scarf',4)
