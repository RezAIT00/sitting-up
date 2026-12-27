"""Joinery for the doors and double-hung windows."""
def localbatch(g,name,pivot=(0,0,0),bev=0):
    q=Batch(name,g.M@Vector(pivot),bev)
    q.M=g.M.copy();q.flip=g.flip
    return q
def screw(g,x,y,z,s,r=.0035,m='brass',axis='y'):
    with g.at(frame((x,y,z),(-s*pi/2 if axis=='y' else s*pi/2),'X' if axis=='y' else 'Y')@frame(ang=rng.uniform(-pi,pi))):
        g.lathe(m,0,0,[(-r*.47,r),(0,r),(r*.12,r*.94)],12)
        for sign in (-1,1):
            path=[(cos(a*pi/20)*r*.94,sign*sin(a*pi/20)*r*.94) for a in range(1,20,2)]
            g.sweep(m,(0,0,r*.10),(1,0,0),(0,1,0),(0,0,1),path,r*.215)
def jamb_detail(g,d,a,b,h,hinge,swing):
    # Butt hinges and strike keep live in the fixed frame
    x=a+.016 if hinge==a else b-.016
    s=1 if hinge==a else -1
    m='brass' if d['id']!='basement' else 'iron'
    metal=localbatch(g,'st_'+d['a']+'_keepers_'+d['id'])
    for z in [.286,h*.52,h-.225]:
        X=x+s*.002
        metal.box(m,min(x,X),-.019,z-.044,max(x,X),.019,z+.044)
        for j in range(5):metal.lathe(m,X,.024*swing,[(z-.045+j*.018,.0055),(z-.02745+j*.018,.0055)],10)
        for k in [-1,1]:metal.lathe(m,X,.024*swing,[(z+k*.046-.002,.006),(z+k*.046+.002,.006)],10)
        for j in (-1,0,1):screw(metal,X,j*.006,z+.032*j,s,.0031,m,'x')
    X=(b-.016 if s==1 else a+.016)
    for i,j in [(.899,.937),(.970,1.002)]:
        metal.box(m,X-.0019,-.023,i,X+.0019,.026,j)
        screw(metal,X-s*.002,0,(i+j)/2,-s,.0035,m,'x')
    metal.box(m,X-.0019,-.020,.937,X+.0019,-.010,.970)
    metal.box(m,X-.0019,.010,.937,X+.0019,.026,.970)
    metal.box('black',X-.0015,-.010,.937,X+.0015,.010,.970)
    metal.box(m,X-.0026,min(.023*swing,.068*swing),.926,X+.0026,max(.023*swing,.068*swing),.978)
    metal.finish()
def bevel_panel(g,m,x,X,z,Z):
    lost_paint(g,m,x,X,z,Z)
    widths=[(0,.0199),(.003,.020),(.006,.019),(.008,.015),(.010,.014),(.014,.014),(.017,.011),(.018,.008),(.024,.008),(.041,.014),(.044,.0145)]
    # Matching shoulders on both faces around a solid raised field
    for s in (1,-1):
        for i,(o,r) in enumerate(widths):
            coords=[(x+o,s*r,z+o),(X-o,s*r,z+o),(X-o,s*r,Z-o),(x+o,s*r,Z-o)]
            k=g.points(coords)
            if i:
                for j in range(4):
                    a=k+j;b=k+(j+1)%4
                    ids=[a-4,b-4,b,a]
                    if s>0:ids.reverse()
                    uv=None
                    if m=='cream' and j in (0,2):
                        pts=[g.M.inverted()@(Vector(g.verts[k])+g.pivot) for k in ids]
                        uv=[(q.z+q.y*.5,q.x) for q in pts]
                    g.face(ids,m,uv)
            else:first=k
        g.face([k,k+1,k+2,k+3][::(-s)],m)
        if s>0:other=first
    for j in range(4):
        nxt=(j+1)%4
        g.face([first+j,other+j,other+nxt,first+nxt],m)
palette['rime']=('a7b6c6',.45)
maps['rime']=(1.,1.,'rime')
def oval(g,x,X,z,Z):
    c=(x+X)*.5;v=(z+Z)*.5
    w=(X-x)*.5;h=(Z-z)*.5
    N=144
    for s in (1,-1):
        rows=[]
        for r,y in [(0,.020),(.95,.020),(.94,.026),(.91,.028),(.88,.023),(.86,.016),(.835,.012),(.815,.004)]:
            coords=[]
            for i in range(N):
                a=i*pi*2/N+pi/4
                t=r or 1/max(abs(cos(a)),abs(sin(a)))
                coords.append((c+cos(a)*w*t,s*y,v+sin(a)*h*t))
            k=g.points(coords)
            if rows:
                for j in range(N):
                    i=(j+1)%N
                    ids=[k-N+j,k-N+i,k+i,k+j][::(-s)]
                    g.face(ids,'rail',[(p[0]+.327,p[2]-.8) for p in [g.verts[t] for t in ids]],True)
            rows.append(k)
        g.face([k+j for j in range(N)][::(-s)],'glass')
        if s>0:
            # Each point of the frost texture is registered to the inner arris.
            frost=g.points([(a,.0049,b) for a,_,b in coords])
            g.face([frost+i for i in range(N)][::-1],'rime',[(.5+(a-c)/w/.815*.5,.5+(b-v)/h/.815*.5) for a,_,b in coords][::-1])
        if s==1:outer=rows[0];inner=k
    for j in range(N):
        i=(j+1)%N
        for a,b,m in [(rows[0],outer,'rail'),(k,inner,'obscure')]:
            g.face([a+j,b+j,b+i,a+i],m)
def escutcheon(g,x,s,y=.020,m='brass'):
    # A stamped brass plate, blackened keyway and chased fans
    z=.912
    with g.at(frame((x,s*y,z),-s*pi/2,'X')):
        def piece(i,j,a,b,t=.00235,mat=m):g.box(mat,i,j,-.0002,a,b,t)
        def section(lo,hi):
            return sorted((-s*(lo-z),-s*(hi-z)))
        l,h=section(.814,1.012)
        ka,kb=section(.850,.879)
        piece(-.024,l,.024,ka)
        piece(-.024,kb,.024,h)
        for side in (-1,1):
            a,b=sorted((.0056*side,.024*side))
            piece(a,ka,b,kb)
            # Tapered wards inside the slot
            d=.0056*side
            with g.at(frame((0,-s*(.850-z),0))):
                g.sweep(m,(0,0,0),(1,0,0),(0,-s,0),(0,0,1),[(d,0),(.00245*side,.018),(d,.020)],.00255)
            for w,t in ((.022,.00125),(.0199,.0006)):
                g.rod(m,(w*side,l,.00245),(w*side,h,.00245),t,7)
        for i in [-1,1]:
            g.lathe(m,0,i*.095,[(-.0005,.019),(.00247,.019),(.00345,.0178),(.00365,.0162)],28)
            for j in range(11):
                a=j*pi/10
                g.rod(m,(.0052*cos(a),i*(.095+.0052*sin(a)),.0037),
                        (.014*cos(a),i*(.095+.014*sin(a)),.0037),.00086,6,.0005)
        # Keyhole rim
        for i in range(18):
            a=pi*2*i/18;b=a+pi*2/18
            g.rod(m,(.006*cos(a),-s*(.874-z)+.006*sin(a),.0026),
                      (.006*cos(b),-s*(.874-z)+.006*sin(b),.0026),.00087,5)
        g.lathe(m,0,-s*(.954-z),[(.002,.021),(.0037,.021),(.0044,.019),(.0055,.017),(.006,.014),(.009,.012)],28)
    for zz in (.835,.988):screw(g,x,s*(y+.0037),zz,s,.0046,m)
def crystal(g):
    # Fluted twelve-sided pressed glass, scalloped face, brass rosette visible inside.
    N=24
    rings=[(.027,.012,.011),(.030,.016,.0155),(.034,.022,.020),(.041,.030,.0288),(.054,.031,.0298),
           (.061,.027,.0258),(.064,.021,.020),(.065,.017,.016),(.063,.010,.006),(.066,.003,.003)]
    for i,(z,a,b) in enumerate(rings):
        k=g.points([((a if j%2==0 else b)*cos(j*pi/12),(a if j%2==0 else b)*sin(j*pi/12),z) for j in range(N)])
        if not i:g.face(list(range(k,k+N))[::-1],'cutglass')
        else:
            for j in range(N):
                p=k+j;q=k+(j+1)%N
                g.face([p-N,q-N,q,p],'cutglass')
    g.face(list(range(k,k+N)),'cutglass')
    g.lathe('steel',0,0,[(.026,.009),(.037,.012),(.042,.012),(.044,.001)],12,False)
    for j in range(12):
        a=j*pi/6;g.rod('steel',(.002*cos(a),.002*sin(a),.044),(.018*cos(a),.018*sin(a),.041),.0014,5,.00176)
def knobs(g,d,x,y):
    name=d['id'];mat='iron' if name=='basement' else 'brass'
    b=localbatch(g,'dy_'+name+'_knob',(x,0,.954))
    plate=localbatch(g,'dy_'+name+'__escutcheon',g.M.inverted()@g.pivot)
    # Leave the painted plate with the leaf, only the spindle turns
    for s in [-1,1]:
        escutcheon(plate,x,s,y,mat)
        with b.at(frame((x,s*y,.954),-s*pi/2,'X')):
            b.lathe(mat,0,0,[(.008,.009),(.012,.011),(.014,.010),(.021,.009),(.023,.012),(.024,.0135),(.028,.0135),(.03,.011)],24)
            screw(b,0,-.0093,.018,-1,.0027,mat)
            if name in ('nana','kitchen'):crystal(b)
            else:b.lathe(mat,0,0,[(.027,.011),(.030,.015),(.033,.020),(.037,.024),(.043,.027),(.050,.027),(.057,.024),(.062,.017),(.064,.013),(.066,.012),(.067,.006)],24)
    o=b.finish();o['axis']=d['axis'];o['kind']='hinge'
    # Transfer the unbevelled metalwork to a joined leaf in build.py after bevel.
    if mat=='brass':plate_uv(plate,x)
    return plate.finish()
def door_detail(g,d,x,X,h,knob,swing):
    name=d['id'];c=(x+X)/2
    m='rail' if name=='front' else ('hem' if name=='basement' else 'cream')
    left=knob<c
    width=.124
    g.wear=[]
    hardware=knobs(g,d,knob,.020)
    g.hardware=hardware
    # Full-height stiles. The age map follows the latch edge regardless of handing.
    for l,a,b in [(True,x,x+width),(False,X-width,X)]:
        with g.at(frame((a if l else b,0,0),0 if l else pi)):
            mat='stile' if l==left and m=='cream' else m
            if l==left:
                # Recessed mortise, lined with a dark ward, not a painted mark.
                mortised_stile(g,mat,width,h)
                g.box('black',.0658,-.008,.849,.0782,.008,.881)
            else:g.box(mat,0,-.020,.016,width,.020,h,grain='z')
    if name=='basement':
        for i in range(5):
            a=x+width+(X-x-2*width)*i/5
            b=x+width+(X-x-2*width)*(i+1)/5
            g.box(m,a,-.020,.016,b-.00055,.020,h,shift=(i*.13,.33*i),grain='z')
        for z in [.28,1.58]:g.box('hem',x+.019,-.048,z,X-.019,-.020,z+.145,grain='x')
        g.sweep('hem',(x+.1,-.048,.425),(1,0,0),(0,0,1),(0,1,0),[(0,0),(.11,0),(X-x-.20,1.155),(X-x-.31,1.155)],.028)
        bolt=localbatch(g,'dy_bolt_basement',(x+.041,.055,1.356))
        bolt.rod('iron',(x-.048,.054,1.356),(x+.122,.054,1.356),.009,14)
        bolt.rod('brass',(x+.077,.054,1.356),(x+.077,.084,1.356),.009,14)
        ob=bolt.finish();ob['axis']='x';ob['open']=.079;ob['kind']='slide'
        for xx in (x+.011,x+.101):
            g.box('iron',xx-.01,.020,1.335,xx+.01,.042,1.377)
            g.rod('iron',(xx-.009,.054,1.356),(xx+.009,.054,1.356),.014)
        return
    L=x+width;U=X-width
    ranges=[(.197,.891),(1.023,1.527),(1.633,h-.118)] if name in ('nana','closet','sewing') else [(.197,.89),(1.032,h-.119)]
    if name=='front':ranges=[(.185,.691),(1.008,h-.109)]
    bot=.016
    for a,b in ranges:
        if m=='cream' and bot==.016:
            g.box('lowrail',L,-.020,bot,U,.020,a,grain='z',shift=(-L,0))
        else:g.box(m,L,-.020,bot,U,.020,a,grain='x',shift=(a*.49,.034))
        if name=='front' and a>1:
            oval(g,L,U,a,b)
        elif a>1 and name in ('back','bath'):
            g.box('glass' if name=='back' else 'obscure',L,-.004,a,U,.004,b)
            for i in (-1,1):
                y=.0105*i
                for q in (L,U-.017):g.box(m,q,y-.0065,a,q+.017,y+.0065,b)
                for q in (a,b-.017):g.box(m,L+.017,y-.0065,q,U-.017,y+.0065,q+.017)
            if name=='back':
                back_curtain(g,c)
                g.box(m,c-.011,-.015,a,c+.011,.015,b)
                g.box(m,L,-.015,(a+b)/2-.012,U,.015,(a+b)/2+.012)
        else:
            g.box(m,c-.039,-.020,a,c+.039,.020,b,grain='z')
            bevel_panel(g,m,L,c-.039,a,b);bevel_panel(g,m,c+.039,U,a,b)
        bot=b
    g.box(m,L,-.020,bot,U,.020,h,grain='x')
    if name=='front':
        for s in (-1,1):
            g.box('brass',c-.159,.024*s-.004,.733,c+.159,.024*s+.004,.814)
            g.box('iron',c-.139,.029*s-.001,.745,c+.139,.029*s+.001,.803)
            g.box('brass',c-.137,.031*s-.001,.750,c+.137,.031*s+.001,.805)
            g.rod('brass',(c,.005*s,.945),(c,.033*s,.945),.013)
            g.rod('black',(c,.033*s,.945),(c,.036*s,.945),.007)
    # Mortise face and curved latch
    edge=x if left else X
    s=-1 if left else 1
    g.box('brass',edge-.0013,-.012,.828,edge+.0013,.012,1.008)
    g.box('brass',edge-.003,-.007,.946,edge+.003,.007,.963)
    for z in [.845,.992]:screw(g,edge+s*.00135,0,z,s,.0032,'brass','x')
def join_hardware(g,o):
    if not hasattr(g,'hardware'):return
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    if g.wear:
        q=Batch('detail_tmp',g.pivot)
        for b in g.wear:
            k=len(q.verts);q.verts.extend(b.verts)
            q.faces.extend([[v+k for v in face] for face in b.faces])
            q.uv.extend(b.uv);q.macro.extend(b.macro);q.ids.extend(b.ids);q.sm.extend(b.sm);q.slots=b.slots
        q.finish().select_set(True)
    for a in [o,g.hardware]:a.select_set(True)
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.join()
    o.select_set(False)

def window_detail(g,d,x,X,y,s,l,h,j):
    # Bevelled putty fillets outside the light, glazing beads on the room side.
    A=x+.044;B=X-.044;a=l+.046;b=h-.046
    for sign in (-1,1):
        for xx,side in [(A,1),(B,-1)]:
            g.sweep('cream',(xx,y,a),(side,0,0),(0,sign,0),(0,0,1),[(0,.0016),(.011,.0016),(.010,.006),(.003,.015),(0,.015)],b-a)
        for zz,side in [(a,1),(b,-1)]:
            g.sweep('cream',(A,y,zz),(0,0,side),(0,sign,0),(1,0,0),[(0,.0016),(.011,.0016),(.010,.006),(.003,.015),(0,.015)],B-A)
    if j==1 and h-l>.44:
        for i in [1,2]:
            q=A+(B-A)*i/3;g.box('cream',q-.009,y-.013,a,q+.009,y+.013,b)
        z=a+(b-a)*.59;g.box('cream',A,y-.013,z-.009,B,y+.013,z+.009)
    if not j and d['id']!='base_w':
        mid=(x+X)/2
        g.box('brass',mid-.043,y-.017,h,mid+.043,y+.017,h+.004)
        g.lathe('brass',mid,y,[(h+.004,.016),(h+.013,.016),(h+.018,.011),(h+.019,.009)])
        g.rod('brass',(mid,y,h+.014),(mid+.046,y+.015*s,h+.014),.0055)
        for xx in (x+.106,X-.106):
            g.box('brass',xx-.034,y+s*.022-.002,l+.009,xx+.034,y+s*.022+.002,l+.036)
            g.box('brass',xx-.034,y+s*.035-.012,l+.023,xx+.034,y+s*.035+.012,l+.028)
            for q in [-.025,.025]:screw(g,xx+q,y+s*.024,l+.017,s,.003)
    if d['id']!='bath_n':
        base=len(g.uv)
        # A thin layer of frozen dendrites bonded to the outer glass
        g.box('ice',A,y-s*.0036-.0014,a,B,y-s*.0036+.0014,b,grain='z')
        g.uv[base:]=[(min(1,max(0,(u-A)/(B-A))),min(1,max(0,(v-a)/(b-a)))) for u,v in g.uv[base:]]
def sash_channels(g,d,a,b,s,l,h,spans):
    for A,B in spans:
        for x,sg in [(A,1),(B,-1)]:
            for y in [-.051,0,.051]:g.box('cream',x-.012,y-.005,l+.020,x+.012,y+.005,h-.016)
            x+=sg*.017
            g.rod('linen',(x,s*.047,(l+h)*.5-.164),(x,s*.047,h-.109),.0034,8)
            g.rod('brass',(x-.005,s*.043,h-.103),(x+.005,s*.043,h-.103),.022)

def back_curtain(g,c):
    g.rod('brass',(c-.361,-.054,1.891),(c+.361,-.054,1.891),.006)
    for s in [-1,1]:g.rod('brass',(c+s*.345,-.054,1.891),(c+s*.345,-.02,1.89),.005)
    for i in range(55):
        t=i/54
        a=c-.314+.628*t
        y=-.054+.016*sin(t*pi*18)+.004*cos(t*31)
        k=g.points([(a,y,1.392+.013*sin(t*41)),(a,y+.005,1.392+.013*sin(t*41)),(a,y+.005,1.909),(a,y,1.909)])
        if not i:g.face([k+3,k+2,k+1,k],'linen')
        else:
            for j in range(4):
                v=k+j;w=k+(j+1)%4
                g.face([v-4,w-4,w,v],'linen',sm=j%2==1)
    g.face([k,k+1,k+2,k+3],'linen')

def mortised_stile(g,mat,w,h):
    # Keep the mortise through the whole rail without artificial vertical joints.
    # Four shared coplanar quads per face terminate at the actual keyway.
    outline=[(0,.016),(w,.016),(w,h),(0,h)]
    opening=[(.0658,.849),(.0782,.849),(.0782,.881),(.0658,.881)]
    xz=outline+opening
    start=g.points([(x,y,z) for y in (-.020,.020) for x,z in xz])
    for i in range(4):
        j=(i+1)%4
        for base,sign in [(0,1),(8,-1)]:
            verts=[i,j,j+4,i+4][::sign]
            g.face([start+base+v for v in verts],mat,[xz[v] for v in verts])
        for e,s in [(0,1),(4,-1)]:
            a=start+i+e;b=start+j+e
            dist=h-.016 if i%2 else w
            g.face([a,a+8,b+8,b][::s],mat,[(0,0),(.04,0),(.04,dist),(0,dist)][::s])
