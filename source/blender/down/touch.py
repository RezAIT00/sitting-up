"""Close views of the kitchen. No changes to the pulled chair or the cardigan."""
palette['tinfoil']=('ddddda',.16,.8)
def cushion(which):
    # The top of the cushion is a single patch. Its last line of stitching is
    # drawn towards the two ties. Leave space in front of the wooden back rods.
    green=which=='chair_4'
    phase=1.86 if green else .47
    mat='sage' if green else 'rose'
    def top(u,v,t=0):
        a=2*u-1;b=2*v-1
        big=abs(a)**6*abs(b)**6
        x=.198*a*(1-.053*big);y=.181*b*(1-.056*big)-.015
        rolls=.0014*sin(20*a+3*b+phase)*abs(b)**5+.001*cos(29*b-4*a+phase)*abs(a)**5
        well=.006*exp(-2.91*((a+.13)**2+(b-.011)**2))
        z=.493+.001*sin(4*a+4*b+phase)-.003*(a**4+b**4)+rolls-well
        return Vector((x,y,z))
    def border(u):
        t=u*4
        return [(t,0),(1,t-1),(3-t,1),(0,4-t)][min(3,int(t))]
    def rolled(u,v):
        a,b=border(u);x,y,z=top(a,b)
        i=round(v*5)
        rad=[0,.007,.011,.0115,.008,.001][i]
        dep=[0,.003,.011,.023,.029,.034][i]
        dx=max(-1,min(1,18*(abs(a-.5)-.431)))*(-1 if a<.5 else 1)
        dy=max(-1,min(1,18*(abs(b-.5)-.431)))*(-1 if b<.5 else 1)
        return (x+rad*dx,y+rad*dy,z-dep)
    grid(16,16,top,mat,uvfn=lambda u,v:(.08+.75*u,.1+.69*v))
    grid(64,5,rolled,mat,True,True,uvfn=lambda u,v:(2.4*u,.15+.073*v))
    tube([rolled(i/64,.4) for i in range(65)],.00152,mat,4)
    grid(64,1,lambda u,v:Vector(rolled(u,1)).lerp(Vector((0,-.011,.452)),v*.999),mat,True,True)
def pressed_foil(idx):
    # Long shallow strain lines radiate from the place where fingers gripped
    # the corners. Across the lip the extra sheet gathers into small pleats.
    def foil(u,v):
        a=2*u-1;b=2*v-1
        rounding=(a*b)**8
        x=.1521*a*(1-.046*rounding)
        y=.0922*b*(1-.071*rounding)
        e=max(abs(a),abs(b))
        p=sin(17*u+11*v+.46*cos(15*v))
        q=cos(13*u-27*v+sin(8*u))
        r=sin(44*v+12*u+sin(23*u+14*v))
        crease=.0017*abs(p)+.0021*abs(q)+(.0009+e**4*.0025)*abs(r)
        return x,y,.0674+.008*(1-a*a)*(1-b*b)+crease
    grid(34,22,foil,'tinfoil')
    for j in range(4):
        def rim(u,v):
            x,y,z=foil(*[(u,0),(1,u),(1-u,1),(0,1-u)][j])
            i=round(v*6)
            fold=sin(99*u+j*2+.7*v)+.68*sin(58*u+v*1.6)+.42*cos(148*u+3*v)
            ear=abs(u-.5)**6*64
            pressure=[0,.0014,.0008,-.0012,-.002,-.0025,-.0032][i]+v*(.0021+.0024*ear)*fold
            length=.022+.003*sin(25*u+j)+.0054*ear+.002*fold
            return (x+pressure*x/.152,y+pressure*y/.092,z-v*length)
        grid((34 if j%2==0 else 22)*2,6,rim,'tinfoil',rev=True,uvfn=lambda u,v:(u,.53+v*.12))
        tube([rim(i/66,1.) for i in range(67)],.0006,'tinfoil',3)
    grid(19,6,lambda u,v:Vector(foil(.253+.49*u,.43+.217*v-.103*u))+Vector((0,0,.00195)),'parcel',uvfn=lambda u,v:(.007+.33*u,1-(1003+idx*148-v*136)/2048))
