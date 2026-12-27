"""The surrounding streets, used only for the distant Cycles exposures."""
from winterlight import *
from math import sin,cos,sqrt,atan2,hypot
import random
from mathutils import Matrix
from contextlib import contextmanager
rng=random.Random(1934)
def pose(x,y,z=0,ang=0):return Matrix.Translation((x,y,z))@Matrix.Rotation(ang,4,'Z')
TINT={
    'snow':'e3e8eb','drift':'d7e1e6','frost':'b2c1ce','dust':'989b9a','glass':'211e1d',
    'skyglass':'394044','vinyl':'dddbce','cedar':'8b745b','cream':'c0a778','slate':'637482',
    'grey':'979591','brick':'895042','soot':'302e2b','bark':'483c35','alt':'62564d','ice':'828d93',
    'pine':'2a3634','juniper':'35433c','deep':'20282b','trim':'c7c3b0','frame':'806a52',
    'door':'643329','board':'594745','steel':'717574','concrete':'6c6967','lamp':'ffe7ba',
    'spruce':'506261','darkred':'674337','darkwood':'3a3733'
}
def convert(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
M={}
def mat(key):
    if key in M:return M[key]
    m=M[key]=bpy.data.materials.new('far_'+key);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    col=convert(TINT[key])
    b.inputs['Base Color'].default_value=(*col,1.)
    b.inputs['Roughness'].default_value={'snow':.47,'glass':.056,'skyglass':.11,'ice':.19,'steel':.26}.get(key,.74)
    if key in ('bark','snow','frame','grey','slate','vinyl','cedar','cream','brick','drift'):
        t=m.node_tree
        noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.1 if key=='snow' else 3.33
        t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0])
        mult=t.nodes.new('ShaderNodeMixRGB');mult.inputs[1].default_value=(*[a*.71 for a in col],1)
        mult.inputs[2].default_value=(*[a*1.29 for a in col],1.)
        t.links.new(noise.outputs['Fac'],mult.inputs[0]);t.links.new(mult.outputs[0],b.inputs['Base Color'])
        bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.35
        bump.inputs['Distance'].default_value=.058 if key=='snow' else .021
        t.links.new(noise.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs[0],b.inputs['Normal'])
    return m
class District:
    def __init__(self):
        self.p=[];self.f=[];self.slots={};self.ind=[];self.m=Matrix.Identity(4);self.sm=[]
    @contextmanager
    def at(self,t):
        old=self.m
        self.m=old@t
        try:yield
        finally:self.m=old
    def verts(self,v):
        k=len(self.p);self.p.extend(tuple(self.m@Vector(p)) for p in v);return k
    def face(self,k,idx,m,s=False):
        self.f.append(tuple(k+i for i in idx));self.ind.append(self.slots.setdefault(m,len(self.slots)));self.sm.append(s)
    def block(self,m,x,y,z,X,Y,Z):
        k=self.verts([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)])
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):self.face(k,f,m)
    def shed(self,m,x,y,z,X,Y,Z,t):
        k=self.verts([(x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z),(x,y,z+t),(X,y,Z+t),(X,Y,Z+t),(x,Y,z+t)])
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):self.face(k,f,m)
    def rod(self,m,a,b,r,R=None,n=6):
        a=Vector(a);b=Vector(b);t=(b-a).normalized()
        if not t.length:return
        u=t.orthogonal().normalized();v=t.cross(u).normalized()
        if R is None:R=r
        pts=[u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)]
        k=self.verts([a+p*r for p in pts]+[b+p*R for p in pts])
        self.face(k,range(n-1,-1,-1),m);self.face(k,range(n,n*2),m)
        for i in range(n):
            j=(i+1)%n
            self.face(k,(i,j,j+n,i+n),m,True)
    def finish(self,sc,name):
        me=bpy.data.meshes.new(name);me.from_pydata(self.p,[],self.f)
        for m in self.slots:me.materials.append(mat(m))
        me.polygons.foreach_set('material_index',self.ind)
        me.polygons.foreach_set('use_smooth',self.sm)
        me.update()
        o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o

def window(g,x,z,w,h,frame='trim',shutters=False):
    a=x-w/2;b=x+w/2
    g.block(frame,a-.093,-.071,z-.07,b+.093,.004,z+h+.113)
    g.block('darkwood',a-.027,-.092,z-.014,b+.027,-.073,z+h+.031)
    g.block('glass',a,-.104,z,b,-.089,z+h*.48)
    g.block(rng.choice(['skyglass','glass','glass']),a,-.101,z+h*.49,b,-.088,z+h)
    g.block(frame,a-.046,-.121,z+h*.478,b+.035,-.098,z+h*.522)
    g.block(frame,x-.013,-.118,z+h*.5,x+.013,-.101,z+h)
    g.block(frame,a,-.118,z+h*.756,b,-.093,z+h*.77)
    g.block(frame,a-.12,-.185,z-.096,b+.122,-.012,z-.026)
    g.block('snow',a-.114,-.197,z-.039,b+.131,-.088,z+.046)
    g.block('snow',a-.096,-.109,z+h+.111,b+.084,-.021,z+h+.154)
    if shutters:
        for i in (a-.387,b+.115):
            g.block('soot',i,-.079,z-.085,i+.27,-.031,z+h+.081)
            for j in range(10):g.block('board',i+.012,-.095,z+j*h/10,i+.254,-.076,z+j*h/10+.031)
def gable(g,x,y,w,d,e,rise,m,roof='snow',ov=.355):
    a=x-w*.5;b=x+w*.5
    k=g.verts([(a,y,e),(b,y,e),(x,y,e+rise),(a,y+d,e),(b,y+d,e),(x,y+d,e+rise)])
    for f in [(0,1,2),(5,4,3),(0,2,5,3),(2,1,4,5)]:g.face(k,f,m)
    slope=2*rise/w
    for x1,x2 in ((a-ov,x),(x,b+ov)):
        z1=e+rise-abs(x1-x)*slope;z2=e+rise-abs(x2-x)*slope
        g.shed('trim',x1,y-ov,z1-.095,x2,y+d+ov,z2-.095,.14)
        g.shed('soot',x1-.025,y-ov-.034,z1+.04,x2+.025,y+d+ov+.039,z2+.04,.044)
        g.shed(roof,x1-.042,y-ov-.049,z1+.074,x2+.042,y+d+ov+.072,z2+.074,rng.uniform(.153,.21))
        g.block('trim',x1 if x1<x else x2-.086,y-ov,e-ov*slope-.18,x1+.085 if x1<x else x2,y+d+ov,e-ov*slope+.063)
def columns(g,a,b,y,base,H,entry):
    g.block('concrete',a,y,base-.504,b,.064,base-.062)
    g.block('snow',a-.056,y-.095,base-.062,b+.05,.011,base+.032)
    count=max(2,int((b-a)/1.91)+1)
    points=list(np.linspace(a+.122,b-.122,count))
    for x in points:
        g.block('trim',x-.083,y+.026,base,x+.083,y+.191,H)
        g.block('trim',x-.123,y-.008,base,x+.123,y+.221,base+.728)
        g.block('vinyl',x-.152,y-.036,base+.727,x+.152,y+.251,base+.805)
        g.block('trim',x-.118,y-.012,H-.149,x+.118,y+.213,H-.028)
    for A,B in zip(points,points[1:]):
        if A<entry<B:continue
        g.block('trim',A,y+.063,base+.697,B,y+.168,base+.776)
        g.block('snow',A,y+.061,base+.771,B,y+.187,base+.877)
        g.block('trim',A,y+.077,base+.077,B,y+.144,base+.134)
        for x in np.arange(A+.161,B-.14,.152):
            g.block('trim',x-.022,y+.081,base+.128,x+.021,y+.14,base+.741)
    for i in range(3):
        g.block('concrete',entry-.72,y-.287*(i+1),base-.66,entry+.72,y+.022,base-.14*(i+1))
        g.block('snow',entry-.741,y-.302*(i+1),base-.14*(i+1),entry+.733,y-.27*i,base-.14*(i+1)+.064)
def cottage(g,x,y,ang,variant,w,d,m,light=False):
    with g.at(pose(x,y,0,ang)):
        a=-w/2;b=w/2
        floors=1 if variant in (1,3) else 2
        e=(3.28 if floors==1 else 5.93)+rng.uniform(-.163,.18)
        g.block('concrete',a+.064,0,-.58,b-.064,d,.41)
        g.block(m,a,0,.38,b,d,e)
        for j in range(1,int((e-.39)/.154)):
            z=.39+.154*j
            g.block(m,a,-.021,z,b,-.001,z+.016)
            for side in (a-.019,b-.002):g.block(m,side,0,z,side+.021,d,z+.018)
        for X in (a,b-.116):
            for Y in (0,d-.109):g.block('trim',X-.033,Y-.035,.28,X+.139,Y+.132,e+.023)
        # A front gable, a cross gable bungalow and a long side gable.
        if variant in (0,1):
            gable(g,0,0,w,d,e,w*(.272 if floors==2 else .438),m)
            if variant==1:window(g,.0,e+.43,1.06,1.33)
            else:
                for k in range(4):g.block('soot',-.31,-.05,e+.633+.095*k,.31,.01,e+.693+.095*k)
        else:
            with g.at(pose(b,0,0,pi/2)):gable(g,d/2,0,d,w,e,d*.317,m)
            X=a+w*.25
            g.block(m,X-w*.237,-.903,.26,X+w*.237,.03,e-.128)
            gable(g,X,-.917,w*.474,d*.51,e-.129,w*.199,m)
            for i in range(floors):
                with g.at(pose(0,-.922)):window(g,X,1.006+2.715*i,1.46,1.43,shutters=False)
        entry=a+w*(.66 if variant>=2 else .349)
        g.block('trim',entry-.562,-.077,.346,entry+.562,.0,2.717)
        g.block('door',entry-.477,-.093,.394,entry+.477,-.054,2.617)
        for X in (entry-.353,entry+.038):g.block('glass',X,-.105,1.35,X+.316,-.09,2.45)
        for i in range(floors):
            z=1.053+2.704*i
            for j in ([.175,.48,.79] if not variant>=2 else [.647,.851]):
                if i==0 and abs(a+w*j-entry)<1.34:continue
                window(g,a+w*j,z,.944 if variant>=2 else 1.198,1.45,shutters=variant==0)
            for X,A in ((a,-pi/2),(b,pi/2)):
                with g.at(pose(X,d if X==a else 0,0,A)):
                    for j in (.197,.498,.80):window(g,d*j,z,.934,1.313)
        A=a+.334 if variant<2 else .214;B=b-.282
        Y=-1.737 if variant in (0,2) else -2.036
        columns(g,A,B,Y,.354,2.78,entry)
        if variant==1:
            gable(g,(A+B)*.5,Y,.975*(B-A),3.535,2.746,1.59,m,ov=.296)
        else:
            with g.at(pose(B+.237,Y-.173,0,pi/2)):
                g.shed('trim',0,0,2.736,-Y+.252,B-A+.474,3.229,.11)
                g.shed('snow',-.04,-.05,2.829,-Y+.301,B-A+.52,3.325,.167)
        if light:
            # Single lamp under the eave behind a post.
            global LP
            p=(entry+.715,-.272,2.015)
            LP=tuple(g.m@Vector(p))
            g.rod('steel',(p[0],0,2.206),(p[0],-.277,2.206),.032)
            g.rod('lamp',(p[0],-.272,1.935),(p[0],-.272,2.171),.068,.087,n=8)
            g.rod('soot',(p[0],-.272,2.167),(p[0],-.272,2.276),.127,.043,n=8)
        c=a+w*.22;z=e+(w*.37 if variant in (1,3) else w*.311)
        g.block('brick',c,d*.45,e-.7,c+.669,d*.45+.755,z)
        g.block('brick',c-.058,d*.45-.055,z-.164,c+.718,d*.45+.818,z+.058)
        g.block('snow',c-.063,d*.45-.055,z+.049,c+.736,d*.45+.822,z+.182)
        for j in (.16,.48):g.block('soot',c+j-.078,d*.45+.23,z,c+j+.126,d*.45+.435,z+.27)
def windowlamp(sc,enable=True):
    b=mat('lamp').node_tree.nodes.get('Principled BSDF')
    b.inputs['Emission Color'].default_value=(1.,.496,.181,1)
    b.inputs['Emission Strength'].default_value=.86 if enable else 0.
    if enable:point(sc,'neighbour porch',(LP[0]-.216,LP[1],LP[2]-.115),(1.,.476,.159),11.,.14)

def treestock(sc,index,thin=0):
    # Link one crown many times. Each source tree is an undecimated Sapling
    # centreline set, with thin red twigs retained only on the nearer rows.
    cache=np.load(HERE/('tree%d.npz'%index))
    paths=np.split(cache['lines'],np.cumsum(cache['steps'])[:-1])
    g=District()
    for arr in paths:
        if arr[0,3]<thin:continue
        L=arr.tolist()
        for k,((x,y,z,r),(X,Y,Z,R)) in enumerate(zip(L,L[1:])):
            z=z-.044*(x*x+y*y);Z=Z-.044*(X*X+Y*Y)
            d=hypot(x-X,y-Y)
            if abs(z-Z)+d<.001:continue
            g.rod('bark' if r>.03 else 'darkwood',(x,y,z),(X,Y,Z),r*.68+.0041,R*.66+.0036 if k<len(L)-2 else .0036,6 if r>.07 else 3)
            if r>.021 and abs(z-Z)<d*1.73:g.rod('drift',(x,y,z+r*.59),(X,Y,Z+R*.59),r*.483+.008,R*.45+.007 if k<len(L)-2 else .004,4)
    o=g.finish(sc,'sugar maple');o.location=(0,0,-400)
    return o.data
def evergreen(sc,n):
    # Broad spruce boughs carry many short, pendulous side shoots. Icy white
    # pillows break up over exposed needle fans toward the ends of the sprays.
    print('Bowed spruce v2',n,flush=True)
    g=District();h=9.3
    g.rod('bark',(0,0,-.12),(.067,.0,h),.218,.018,9)
    zaxis=Vector((0.,0.,1.))
    def pillow(p,q,v,w,height,m):
        d=q-p
        # Three asymmetric perimeter rings make a rounded, lumpy cap.
        prev=0
        for j,k in enumerate((-.08,.28,.735,1.025)):
            c=p+d*k
            rad=(.48,1.,.83,.24)[j]*rng.uniform(.91,1.084)
            pts=[]
            for l in range(7):
                a=l*2*pi/7
                pts.append(c+(w*math_cos[l]*v+height*math_sin[l]*zaxis)*rad*rng.uniform(.86,1.14))
            start=g.verts(pts)
            if j:
                for l in range(7):
                    a=prev+l;b=prev+(l+1)%7
                    g.face(0,(a,b,b+7,a+7),m,True)
            else:g.face(start,(6,5,4,3,2,1,0),m)
            prev=start
        g.face(start,range(7),m)
    math_cos=[cos(i*2*pi/7) for i in range(7)];math_sin=[sin(i*2*pi/7) for i in range(7)]
    for i in range(21):
        t=i/21;z=.742+(h-.785)*t
        for j in range(7):
            if rng.random()<.139:continue
            a=j*.8976+i*2.399+rng.uniform(-.33,.33)
            u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
            root=Vector((.035,0,z+rng.uniform(-.178,.213)))
            L=(1.-t)**.713*(2.413 if n else 2.037)*rng.uniform(.72,1.153)
            fall=rng.uniform(.27,.53)*(1.-.62*t)
            def limb(k):
                return root+L*(u*k+v*(.053*sin(k*4.85))+zaxis*(.092*sin(k*4.63)-fall*k*k+.052*k**8))
            for k in range(5):g.rod('bark',limb(k/5),limb((k+1)/5),.042*(1-k*.18),.034*(1-k*.18),5)
            for k in range(9):
                f=.135+.092*k
                for side in (-1,1):
                    r=limb(f+rng.uniform(-.021,.019))
                    theta=a+side*rng.uniform(.67,1.18)
                    U=Vector((cos(theta),sin(theta),0));V=Vector((-sin(theta),cos(theta),0))
                    length=L*(.346-.175*f)*rng.uniform(.68,1.21)
                    tip=r+length*(U-zaxis*rng.uniform(.38,.94))
                    shade=rng.choice(['pine','pine','juniper','deep'])
                    g.rod(shade,r,tip,.057*L,.012,5)
                    for side2 in (-1,1):
                        M=U*.62+V*side2*.78
                        for l in range(4):
                            t0=(l+.34)/4
                            bud=r.lerp(tip,t0)
                            end=bud+length*(M*.38-zaxis*rng.uniform(.23,.69))*(1.-.38*t0)
                            # Thin, double-sided needle fans with ragged margins.
                            mid=bud.lerp(end,.63)
                            width=.031*L
                            ix=g.verts([bud,mid-V*width,mid+V*width,mid+zaxis*width,end,
                                end-V*(.44*width)-zaxis*(.45*width),end+V*(.58*width)+U*(.42*width)])
                            for tri in ((0,1,3),(0,3,2),(1,5,3),(3,5,4),(2,3,6),(6,3,4)):g.face(ix,tri,shade)
                    if rng.random()<.84:
                        p=r+zaxis*L*.048
                        q=r.lerp(tip,rng.uniform(.58,.973))+zaxis*L*.028
                        pillow(p,q,V,L*rng.uniform(.052,.088),L*rng.uniform(.032,.069),rng.choice(['drift','snow','drift']))
    o=g.finish(sc,'spruce');o.location=(0,0,-400)
    return o.data
def woods(sc):
    stock=[treestock(sc,0,.001),treestock(sc,2,.0031),treestock(sc,3,.006),evergreen(sc,0),evergreen(sc,1),treestock(sc,1,.0038),treestock(sc,4,.004)]
    def sap(x,y,z,s,typ,lean=.0):
        o=bpy.data.objects.new('windfall',stock[typ]);sc.collection.objects.link(o)
        o.scale=(s*rng.uniform(.81,1.21),s*rng.uniform(.81,1.21),s*rng.uniform(.88,1.16))
        o.location=(x,y,z-.44);o.rotation_euler=(rng.uniform(-.095,.095),lean,rng.random()*2*pi)
    for x,y,s,index in [(17.76,-7.47,1.52,2),(18.67,1.318,.91,1),(17.33,11.07,1.128,6),(17.15,18.63,.93,5),(18.37,24.9,1.65,2),
                       (18.55,-15.21,1.442,4),(15.96,-22.49,1.14,1),(7.08,-16.04,1.49,0),(-3.08,-14.65,1.247,5),(-7.73,-14.07,.87,3),
                       (-10.46,-4.17,1.079,2),(-13.08,7.84,1.137,0),(-11.97,12.6,.941,1),(-9.54,16.62,1.33,3),(-5.412,20.693,1.247,2),(5.763,23.848,1.55,3)]:
        sap(x,y,0,s,index,rng.uniform(-.11,.11))
    for j in range(4):
        for i in range(53+j*17):
            r=rng.uniform(29,43)+j*11.7;a=i*(2*pi/(53+j*17))+rng.uniform(-.08,.08)
            X,Y=5.4+r*cos(a),6+r*sin(a)
            if 8<X<16.2 and abs(Y)<72:continue
            f=rng.choice([0,1,2,3,3,4,4,6,6])
            sap(X,Y,hill(X,Y),rng.uniform(.85,2.02) if f<3 else rng.uniform(.77,1.79),f,.035)
    for x,y in [(17.7,4.7),(17.7,13.63),(19.99,-7.04),(6.63,-15.05),(-11.41,-3.75),(-10.61,7.58),(-5.21,-13.34)]:
        for j in range(4):sap(x+rng.uniform(-.9,.9),y+rng.uniform(-1.12,1.12),-.092,rng.uniform(.117,.343),rng.choice([2,4,5]))
def hill(x,y):
    r=hypot(x-5.4,y-6)
    return max(0,min(1,(r-33)/44))*(2.38+2.15*cos(y*.123+x*.071)+1.43*cos(x*.171-y*.073)+3.66*sin(y*.024)**2)
def country(sc):
    g=District()
    # The cabinet-sized yard lamp and nearby wires are in the real-time scene.
    # Continue both sides of the frozen street beyond its cuts.
    g.block('snow',-25,-25,-1.1,9.232,30,-.348)
    g.block('snow',15.011,-25,-1.1,36.,30,-.349)
    g.block('dust',9.232,-88,-.541,15.011,88,-.385)
    for xx in (10.29,11.64,12.793,14.169):
        for i in range(51):
            y=-87+3.44*i
            a=.046*sin(.51*y)+.06*sin(.105*y)
            b=.046*sin(.51*(y+3.44))+.06*sin(.105*(y+3.44))
            g.rod('steel',(xx+a,y,-.474),(xx+b,y+3.44,-.474),.15,.15,7)
    for i in range(14):
        Y=-93.38+16.5*i
        if -14.1<Y<23.1:continue
        g.rod('bark',(8.83,Y,-.621),(8.8,Y,7.14),.126,.084)
        g.block('frame',8.025,Y-.175,6.625,9.586,Y-.077,6.754)
        for xx in (8.093,9.454):
            def knot(t):
                return (xx,Y+16.5*t,6.87-.72*4*t*(1-t))
            if -15.8<Y+16.5<22.5:continue
            for j in range(11):g.rod('darkwood',knot(j/11),knot((j+1)/11),.024,.024,4)
    # Uneven snow-covered pasture and wooded hillside; shadows are entirely Cycles.
    n=91
    def xyz(i,j):
        x=5.4+2.53*(i-n//2);y=6.+2.53*(j-n//2)
        return (x,y,-.501+hill(x,y)+.036*sin(1.45*x-.69*y)+.064*cos(y*.243+x*.84)+rng.uniform(-.027,.031))
    k=g.verts([xyz(i,j) for j in range(n) for i in range(n)])
    for j in range(n-1):
        for i in range(n-1):
            a=i+n*j;g.face(k,[a,a+1,a+1+n,a+n],'snow',True)
    # A staggered line of old telegraph fences. The driveway gaps are intentional.
    for cx,cy,angle,num in [(17.,-22.,pi/2,8),(17.21,9.76,pi/2,7),(-10.76,-17.31,0,7),(-17.74,21.76,0,10)]:
        with g.at(pose(cx,cy,0,angle)):
            for i in range(num):
                x=i*2.26
                g.block('bark',x,-.072,-.48,x+.122,.075,.88)
                g.block('snow',x-.033,-.086,.86,x+.151,.095,.939)
                if i<num-1:
                    for z in (.15,.635):
                        g.block('cedar',x,-.089,z,x+2.26,-.057,z+.122)
                        g.block('snow',x,-.119,z+.114,x+2.26,-.044,z+.18)
    g.finish(sc,'hills')
def district(sc):
    rng.seed(292)
    g=District()
    # Front centres and ridge orientation. No pair of adjacent dwellings repeats.
    for x,y,ang,v,w,d,m,l in [
        (23.6,5.091,-pi/2,0,8.36,10.3,'grey',1),
        (20.8,-6.983,-pi/2,1,8.66,9.88,'cream',0),
        (26.82,-19.047,-pi/2,2,10.34,8.67,'darkred',0),
        (20.71,19.39,-pi/2,3,9.88,8.3,'slate',0),
        (24.28,33.21,-pi/2,2,9.12,9.86,'cedar',0),
        (2.92,-24.32,pi,2,9.79,8.82,'slate',0),
        (-11.13,-21.17,pi,3,9.37,8.32,'vinyl',0),
        (-17.87,-7.05,pi/2,0,8.69,9.08,'brick',0),
        (-20.74,6.06,pi/2,1,8.48,8.369,'grey',0),
        (-16.13,18.22,pi/2,2,9.74,8.73,'cedar',0),
        (-5.47,27.55,0,3,10.12,9.1,'cream',0),
        (7.112,31.8,0,0,8.313,9.09,'darkred',0)]:
        cottage(g,x,y,ang,v,w,d,m,l)
    g.finish(sc,'district')
    country(sc);woods(sc)
    print('District ready',len(sc.objects),'objects',flush=True)
