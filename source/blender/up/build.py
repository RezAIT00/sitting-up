"""SITTING UP | Rooms above the hall. Run through tools/gate.py build.
Usage after -P blender/up/build.py -- [nana landing closet bath sewing]
Geometry authored in true metres. Local Z measured from upper floor until commit().
"""
import bpy, bmesh, json, math, random, sys, os
from math import pi, sin, cos, tau, radians, sqrt, exp, atan2, copysign
from mathutils import Vector as V, Matrix as M, Euler
from pathlib import Path
from functools import lru_cache
from contextlib import contextmanager
DIR=Path(__file__).resolve().parent
ROOT=DIR.parent.parent
MAPS=DIR/'maps'
PAPER=ROOT/'game/assets/paper'
PLAN=json.loads((ROOT/'plan.json').read_text(encoding='utf-8-sig'))
Z=PLAN['levels']['upper']
FURN={i['id']:i for i in PLAN['furniture']}
MIR={i['id']:i for i in PLAN['mirrors']}
R=random.Random()
U=R.uniform
EZ=V((0,0,1))
I=M.Identity(4)
T=I
def linear(col):
    return tuple(((i/255+.055)/1.055)**2.4 if i>10 else i/3294.6 for i in bytes.fromhex(col))+(1,)
def mat(k,color='ffffff',rough=.48,metal=0,source='',scale=1,alpha=1,em=0):
    m=bpy.data.materials.new('up_'+k); m.use_nodes=True
    m.diffuse_color=linear(color); m.roughness=rough; m.metallic=metal
    mats[k]=m; scales[k]=scale
    if k in ('p6','p7'):m.name='photo_'+k
    elif k in ('linen','terry','dress','quilt'): m.name+='_thin'
    elif k=='lace':m.name+='_cut'
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    for slot,val in [('Base Color',linear(color)),('Roughness',rough),('Metallic',metal),('Alpha',alpha)]:
        bs.inputs[slot].default_value=val
    if em:
        bs.inputs['Emission Color'].default_value=linear(color)
        bs.inputs['Emission Strength'].default_value=em
    if not source and (MAPS/(k+'_col.jpg')).exists():source=k;scales[k]=.149
    if k in ('walnut','burl','shellac','linen','paint','velvet','quilt','terry','waffle','runner','dress','wool','enamel','china','brass'):m['macro']=str(MAPS/'patina_col.png')
    if source:
        for q,(suffix,slot) in enumerate([('col','Base Color'),('nor','Normal'),('rough','Roughness'),('metal','Metallic')]):
            path=source if isinstance(source,Path) and not q else MAPS/f'{source}_{suffix}.jpg' if isinstance(source,str) else None
            if suffix=='nor' and isinstance(source,str) and (MAPS/(source+'_detail.png')).exists():path=MAPS/(source+'_detail.png')
            if path and path.with_suffix('.png').exists():path=path.with_suffix('.png')
            if not path or not path.exists(): continue
            img=tree.nodes.new('ShaderNodeTexImage'); img.image=bpy.data.images.load(str(path),check_existing=True); img.location=(-790,300-q*340)
            if q: img.image.colorspace_settings.name='Non-Color'
            elif k=='lace': tree.links.new(img.outputs['Alpha'],bs.inputs['Alpha'])
            out=img.outputs[0]
            if slot=='Normal':
                normal=tree.nodes.new('ShaderNodeNormalMap');normal.location=(-435,-60)
                tree.links.new(out,normal.inputs['Color']);out=normal.outputs[0]
            tree.links.new(out,bs.inputs[slot])
    return m
def palette():
    mat('walnut','543320',.32,0,'walnut',.92)
    mat('burl','764529',.35,0,'burl',.94)
    mat('ebony','2d211b',.26,0,'ebony',.45)
    mat('brass','b58749',.29,.85,'brass',.21)
    mat('copper','9c5837',.36,.87,'copper',.036)
    mat('nickel','b9b7ac',.22,.92,'nickel',.36)
    mat('glass','8da2a4',.084,.35,alpha=.25)
    mat('silver','cbd0c6',.012,1)
    mat('linen','ded5bf',.8,0,'linen',.39)
    mat('lace','e6ddc9',.85,0,'lace',.22)
    mat('quilt','9b6154',.84,0,'quilt',1.7)
    mat('velvet','59302e',.8,0,'velvet',.46)
    mat('dress','282637',.71,0,'dress',.4)
    mat('wool','455354',.8,0,'wool',.5)
    mat('terry','b5a38d',.9,0,'terry',.45)
    mat('runner','763f39',.8,0,'runner')
    mat('china','e4dfcc',.21,0,'china',.3)
    mat('paint','c6bda0',.49,0,'paint',.74)
    mat('enamel','939d94',.34,0,'enamel',.51)
    mat('wax','f2deac',.53)
    mat('gum','b86c64',.31)
    mat('shell','d0bca2',.26)
    mat('ink','1b1817',.46)
    mat('amber','6e3215',.14,.13)
    mat('mint','718d88',.3)
    mat('rose','a46d66',.32)
    mat('bone','efdebc',.34)
    mat('pages','c1a480',.83)
    mat('flame','ffac50',.27,em=8)
    mat('tube','ffe9bf',.27,em=4)
    mat('top','693d21',.36,0,'top',.438)
    mat('sink','e2dbca',.29,0,'sink',.52)
    mat('shower','d5c3a8',.76,0,'shower',1.87).name='up_shower_thin'
    mat('tag','d3b689',.72,0,'tag').name='up_tag_thin'
    mat('shade','d8c199',.6,0,'linen',.37).name='up_frosted_shade'
    mat('waffle','d6c4af',.84,0,'waffle',.41).name='up_waffle_thin'
    for k in ['lily','etchtrees','wood','thicket','birds','mountain','cliff','forest']:mat(k,'ada87b',.51,0,k)
    mat('p6','d4bda5',.18,0,PAPER/'p6.jpg')
    mat('p7','c09a79',.18,0,PAPER/'p7.jpg')
@contextmanager
def xf(c=(0,0,0),rot=0):
    global T
    prev=T
    T=T@M.Translation(V(c))@(rot.to_matrix().to_4x4() if hasattr(rot,'to_matrix') else Euler(rot if isinstance(rot,tuple) else (0,0,rot)).to_matrix().to_4x4())
    try: yield
    finally:T=prev
def group(name,p=(0,0,0)):
    global key
    key=name
    if key not in geom: geom[key]=[T@V(p),[],[],[],[],[]]
def mesh(v,f,m,smooth=False,uv=None):
    pivot,verts,faces,indices,shading,coords=geom[key]
    base=len(verts)
    verts.extend(T@V(point)-pivot for point in v)
    faces.extend(tuple(base+i for i in face) for face in f)
    indices.extend([m]*len(f)); shading.extend(smooth if isinstance(smooth,list) else [smooth]*len(f))
    if uv is not None:
        coords.extend(uv)
        return
    # Grain follows the longest edge. Keep UVs in metric units across face boundaries.
    dim=[max(p[i] for p in v)-min(p[i] for p in v) for i in range(3)]
    sc=scales[m];a,b=U(.1,.91),U(.1,.91)
    for face in f:
        n=(V(v[face[1]])-V(v[face[0]])).cross(V(v[face[2]])-V(v[face[0]]))
        h=max(range(3),key=lambda i:abs(n[i]))
        x,y=sorted([i for i in range(3) if i!=h],key=dim.__getitem__)
        coords.extend((v[i][x]/sc+a,v[i][y]/sc+b) for i in face)
@lru_cache(maxsize=700)
def boxdata(d,r,n):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for pt in bm.verts:pt.co=V(tuple(pt.co[i]*d[i] for i in range(3)))
    if r:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(r,min(d)*.493),segments=n,profile=.5,affect='EDGES')
    bm.verts.index_update(); bm.normal_update()
    v=[tuple(a.co) for a in bm.verts];f=[tuple(a.index for a in face.verts) for face in bm.faces]
    sm=[max(map(abs,face.normal))<.9999 for face in bm.faces]
    bm.free();return v,f,sm
def box(c,d,m,r=.002,n=2,rot=0):
    with xf(c,rot):
        v,f,sm=boxdata(tuple(d),r,n)
        mesh(v,f,m,sm)
def surface(m,func,nx,ny,uvscale=(1,1),rev=False,wrap=False,sm=True,levels=None):
    n=nx if wrap else nx+1
    v=[func(i/nx,j/ny) for j in range(ny+1) for i in range(n)]
    f=[];uv=[]
    for j in range(ny):
        for i in range(nx):
            a=i+j*n;b=(i+1)%n+j*n
            face=(a,b,b+n,a+n)
            x,y=i*uvscale[0]/nx,j*uvscale[1]/ny
            p,q=(i+1)*uvscale[0]/nx,(j+1)*uvscale[1]/ny
            if levels:y,q=levels[j:j+2]
            u=((x,y),(p,y),(p,q),(x,q))
            f.append(face[::-1] if rev else face);uv.extend(u[::-1] if rev else u)
    mesh(v,f,m,sm,uv)
def spow(x,t):return copysign(abs(x)**t,x)
def lathe(c,profile,m,n=24,ratio=1,power=1,rot=0,sm=True):
    # Sections (z,radius) from foot to lip. Negative slopes form the interior.
    with xf(c,rot):
        def sec(i,j):
            a=tau*i;z,r=profile[round(j*(len(profile)-1))]
            return max(r,.000011)*spow(cos(a),power),max(r,.000011)*ratio*spow(sin(a),power),z
        levels=[0.]
        for a,b in zip(profile,profile[1:]):levels.append(levels[-1]+math.dist(a,b)/scales[m])
        surface(m,sec,n,len(profile)-1,(tau*max(r for z,r in profile)/scales[m],1.),wrap=True,sm=sm,levels=levels)
def oval(c,d,m,rot=0,n=20,p=1):
    prof=[(d[2]*.5*spow(-cos(pi*j/12),p),d[0]*.5*spow(sin(pi*j/12),p)) for j in range(13)]
    lathe(c,prof,m,n,d[1]/d[0],p,rot)
def rod(a,b,r,m,r2=None,n=14):
    delta=V(b)-V(a);h=delta.length
    if h<1e-6:return
    q=r if r2 is None else r2
    lathe(a,[(0,0),(0,r),(.001,r),(h-.001,q),(h,q),(h,0)],m,n,rot=delta.to_track_quat('Z','Y'))
def line(points,r,m,n=7):
    pts=[V(x) for x in points]
    rings=[];prev=None
    for i,p in enumerate(pts):
        d=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
        a=d.orthogonal().normalized() if prev is None else (prev-prev.dot(d)*d).normalized()
        b=d.cross(a);prev=a
        rings.append([(p+r*(a*cos(t*tau/n)+b*sin(t*tau/n))) for t in range(n)])
    surface(m,lambda u,v:rings[round(v*(len(pts)-1))][round(u*n)%n],n,len(pts)-1,(r*tau/scales[m],sum((x-y).length for x,y in zip(pts,pts[1:]))/scales[m]),wrap=True)
def hoop(c,r,w,m,rot=0,ratio=1,n=32):
    with xf(c,rot):line([(r*cos(t*tau/n),r*ratio*sin(t*tau/n),0) for t in range(n+1)],w,m)
def marker(name,pos):
    o=bpy.data.objects.new('sp_'+name,None); o.empty_display_size=.04
    bpy.context.collection.objects.link(o);o.location=T@V(pos)+EZ*Z
def proxy(name):
    a=FURN[name];x,y,X,Y=a['rect'];center=((x+X)/2,(y+Y)/2,a['h']/2)
    group('co_'+name,center);box(center,(X-x,Y-y,a['h']),'ink',0)
def commit():
    tris=0
    for name,(p,v,f,mi,sm,uv) in geom.items():
        if not f: continue
        data=bpy.data.meshes.new(name);data.from_pydata(v,[],f);data.update()
        lookup=list(dict.fromkeys(mi))
        for k in lookup:data.materials.append(mats[k])
        data.polygons.foreach_set('material_index',[lookup.index(x) for x in mi])
        data.polygons.foreach_set('use_smooth',sm)
        layer=data.uv_layers.new(name='UVMap')
        layer.uv.foreach_set('vector',[x for pair in uv for x in pair])
        if any(mats[k].get('macro') for k in lookup):
            layer=data.uv_layers.new(name='macro',do_init=False)
            macro=[]
            for face in f:
                for idx in face:
                    x,y,z=v[idx]+p
                    macro.extend((x*.39+y*.21+z*.061,y*.32+z*.39-x*.16))
            layer.uv.foreach_set('vector',macro)
        obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
        obj.location=p+EZ*Z
        # The lightmap would otherwise span a whole tooth or a rivulet of wax
        # in a single texel, losing the candle's return on the rounded edge.
        if name in ('st_nana_water','st_nana_candlestick','dy_candle_nana','dy_penny_1','dy_penny_2','st_landing_vent_lips','st_landing_extension'):obj['lm_density']=4
        if name=='dy_cabinet_bath':obj['open']=-105;obj['axis']='z';obj['kind']='hinge'
        if name in ('dy_sheets_pile','dy_penny_1','dy_penny_2','dy_vigil_chair','ac_vigil_chair'):obj['wanders']=1
        if name.startswith('co_'):obj.hide_render=True;obj.display_type='WIRE'
        tris+=sum(len(face)-2 for face in f)
    pairs=[('ac_vigil_chair','dy_vigil_chair'),('mi_bath','dy_cabinet_bath'),('mi_cheval','dy_cheval'),('mi_vanity_l','dy_vanity_l'),('mi_vanity_r','dy_vanity_r'),('ac_sheets','dy_sheets_pile'),('dy_dresscloth','dy_dressform')]
    for child,parent in pairs:
        ch=bpy.data.objects.get(child);pr=bpy.data.objects.get(parent)
        if ch and pr:
            ch.location=ch.location-pr.location
            ch.parent=pr
    print('COMMIT',room,len(geom),'groups,',tris,'triangles',flush=True)
def photo(id,base,w,angle,lean=0):
    # Frame local front -Y. The pivot is the bottom front edge.
    h=w*.69
    with xf(base,angle):
        with xf((0,0,0),(lean,0,0)):
            group('dy_photo_'+id,(0,.011,h/2) if id=='p6' else (0,0,0))
            box((0,.013,h/2),(w,.017,h),'walnut',.003)
            for s in [-1,1]:
                box((s*(w/2-.006),.005,h/2),(.012,.011,h),'brass',.002)
                box((0,.005,h/2+s*(h/2-.006)),(w-.013,.011,.012),'brass',.002)
            surface(id,lambda u,v:((u-.5)*(w-.026),.003,h/2+(v-.5)*(w-.026)/1.5),1,1)
            box((0,.00192,h/2),(w-.024,.0011,h-.024),'glass',.00043)
            if lean:box((0,.041,h*.26),(w*.22,.004,h*.59),'ebony',.001,rot=(.58,0,0))
def mirror(id,pos,w,h,a,origin=None,frame=None):
    with xf(pos,a):
        group('mi_'+id,origin or (0,0,0))
        surface('silver',lambda u,v:((u-.5)*w,0,(v-.5)*h),1,1)
        group(frame or 'st_'+id+'_bezel',origin or (0,0,0))
        fm='nickel' if id=='bath' else 'walnut'
        box((0,.011,0),(w+.018,.019,h+.018),fm,.007)
        for s in [-1,1]:
            box((s*(w/2+.01),0,0),(.022,.027,h+.04),fm,.005)
            box((0,0,s*(h/2+.01)),(w,.026,.022),fm,.005)
            box((s*(w/2+.001),-.010,0),(.003,.006,h+.013),'brass' if id!='bath' else fm,.001)
def turned(x,y,z,h,r,mat='walnut',n=14):
    lathe((x,y,z),[(a*h,b*r) for a,b in [(0,0),(0,.6),(.03,.75),(.055,.65),(.1,.55),(.205,.66),(.24,1),(.28,1),(.3,.7),(.33,.7),(.37,.94),(.425,1),(.55,.67),(.73,.47),(.765,.5),(.79,.86),(.81,.9),(.83,.76),(.85,.76),(.88,1),(1,1),(1,0)]],mat,n)

def landing():
    group('st_landing_handrail')
    for x,d,h,z,m in [(6,.084,.048,.876,'walnut'),(6,.064,.028,.841,'burl'),(6,.071,.018,.823,'walnut'),(5.983,.089,.032,.016,'walnut')]:
        box((x,3.575,z),(d,3.75,h),m,.012 if h>.03 else .006,4)
    for i in range(1,31):
        y=1.7+3.75*i/31
        turned(6,y,.027,.79,.024,'walnut',12)
    for y in [1.752,5.45]:
        for z,d,h in [(.162,.1,.324),(.318,.105,.026),(.34,.093,.025),(.792,.082,.25),(.915,.106,.024),(.94,.087,.026)]:
            box((6,y,z),(d,d,h),'walnut',.004,3)
        turned(6,y,.342,.337,.044,'burl',20)
        oval((6,y,.984),(.095,.095,.1),'walnut')
        hoop((6,y,.955),.031,.005,'walnut')
    group('co_landing_rail',(6,3.575,.45));box((6,3.575,.45),(.089,3.75,.9),'ink',0)
    group('st_landing_runner')
    with xf((5.353,4.058,.001),-.012):
        box((0,0,.003),(.794,3.978,.006),'velvet',.002)
        # The textile was photographed against a grey card. Keep all coordinates inside the woven border.
        def selvedge(u,v):
            return (u-.5)*.794+.0014*sin(22*v),(v-.5)*3.98,.0073+.0015*exp(-u*35)*sin(v*24)**2+.0021*exp(-((1-u)*12+v*41))
        for a,b,y1,y2 in [(0,.341,.055,.926),(.341,.659,.926,.074),(.659,1,.074,.945)]:
            n=16;m=33
            points=[selvedge(i/n,a+(b-a)*j/m) for j in range(m+1) for i in range(n+1)]
            faces=[(p,p+1,p+n+2,p+n+1) for j in range(m) for i in range(n) for p in [i+j*(n+1)]]
            mesh(points,faces,'runner',True,[(.082+.833*(p%(n+1))/n,y1+(y2-y1)*(p//(n+1))/m) for f in faces for p in f])
        for u in [0,1]:
            line([selvedge(u,j/148) for j in range(149)],.0036,'velvet',6)
            line([selvedge(.006+.988*u,j/148) for j in range(149)],.00121,'terry',5)
        for v in [0,1]:
            line([selvedge(j/48,v) for j in range(49)],.0035,'velvet',6)
        for s in [-1,1]:
            for i in range(98):
                x=(i-48.5)*.008
                line([(x,s*1.99,.005),(x+U(-.002,.002),s*2.006,.0025),(x+U(-.008,.008),s*U(2.012,2.044),.0016)],U(.0009,.0016),'terry',4)
    photo('p6',(4.724,5.089,1.419),.357,pi/2)
    group('st_landing_extension')
    with xf((4.726,3.019,1.972),pi/2):
        box((0,0,0),(.212,.052,.132),'enamel',.012,4)
        for x in [-.055,.055]:
            lathe((x,-.036,0),[(0,.045),(.007,.047),(.021,.044),(.032,.037),(.039,.02),(.04,0)],'brass',32,rot=(pi/2,0,0))
            rod((x,-.068,0),(x,-.082,0),.005,'nickel')
        line([(0,0,-.059),(0,0,-.097),(.028,-.003,-.142),(.033,.019,-.139)],.003,'ink')
        group('dy_bellclapper',(0,-.054,-.049))
        rod((0,-.054,-.049),(0,-.054,.006),.002,'nickel')
        oval((0,-.054,.006),(.014,.014,.014),'nickel',n=12)
    group('st_landing_nightlight')
    box((6.469,6.58,.286),(.074,.044,.114),'china',.01)
    group('la_lamps_2',(6.469,6.547,.328))
    oval((6.469,6.547,.328),(.066,.048,.068),'tube',p=.65)
    group('st_landing_sconce')
    with xf((4.708,3.78,1.825),pi/2):
        oval((0,0,0),(.105,.04,.178),'brass')
        line([(0,-.15*(1-cos(t*pi/20))*.5,-.095*sin(t*pi/20)) for t in range(21)],.009,'brass',10)
        lathe((0,-.15,-.03),[(0,.014),(.034,.025),(.039,.067),(.05,.062),(.055,.041),(.065,.034)],'brass')
        lathe((0,-.15,.038),[(0,.04),(.01,.058),(.022,.068),(.038,.0755),(.047,.0779),(.058,.0788),(.071,.0781),(.084,.076),(.102,.069),(.122,.057),(.126,.0549),(.129,.054),(.133,.0548),(.14,.06),(.143,.063),(.147,.064),(.15,.062),(.15,.0607),(.149,.0595)],'shade',72)
        group('la_lamps_1',(0,-.15,.181))
        oval((0,-.15,.181),(.052,.052,.084),'tube',n=44)
def closet():
    group('st_linen_press')
    for h in [.14,.54,.94,1.34,1.74,2.14]:
        box((5.825,.504,h),(2.18,.467,.03),'paint',.003)
        box((5.825,.735,h-.005),(2.18,.018,.038),'paint',.003)
        for x in (4.765,5.84,6.884):
            box((x,.47,h-.03),(.035,.365,.036),'paint')
    for x in [4.74,5.82,6.914]:
        box((x,.458,1.21),(.03,.363,2.42),'paint')
    group('co_linen_press',(5.825,.515,1.18));box((5.825,.515,1.18),(2.2,.475,2.36),'ink',0)
    linen_press()
    group('st_closet_light')
    lathe((5.52,.92,2.276),[(0,.022),(.037,.026),(.047,.044),(.087,.049),(.145,.03),(.19,.025),(.201,.061),(.22,.066)],'china')
    line([(5.558,.935,2.336),(5.561,.928,2.11),(5.565,.921,1.943),(5.565,.921,1.84)],.0018,'terry')
    lathe((5.565,.921,1.793),[(0,0),(.003,.009),(.015,.011),(.037,.006),(.05,.004)],'burl')
    group('la_lamps_1',(5.52,.92,2.249))
    oval((5.52,.92,2.245),(.067,.067,.097),'tube')
    linen_corner()
def jar(x,y,z,d,h,body='amber',lid='bone',label=False):
    r=d/2
    lathe((x,y,z),[(0,0),(0,r*.87),(.022*h,r*.97),(.052*h,r),(.69*h,r),(.733*h,r*.98),(.795*h,r*.74),(.844*h,r*.72),(.846*h,0)],body)
    lathe((x,y,z),[(.8*h,0),(.8*h,r*.81),(.816*h,r*.86),(.974*h,r*.86),(h,r*.79),(h,0)],lid,20)
    if label:lathe((x,y,z),[(.115*h,r+.00025),(.637*h,r+.00025)],'linen')
def bath():
    # Give the glassy part of the fitting a base of worn-through nickel.
    chrome=mat('worn_chrome','c5c7c2',.24,.52,'faucet',.34)
    mats['nickel']=chrome
    bath_detail()
    group('st_bath_ball_and_claw')
    for x in (6.3,6.8):
        for y in (7.445,8.655):
            with xf((x,y,0)):
                oval((0,0,.042),(.077,.079,.086),'brass')
                lathe((0,0,.045),[(0,.029),(.04,.044),(.07,.034),(.102,.03),(.15,.059),(.198,.072)],'brass',16)
                for j in range(4):
                    with xf(rot=j*pi/2):line([(.041,0,.021),(.042,0,.06),(.031,0,.098),(.028,0,.12)],.007,'brass')
    group('st_bath_tub')
    lathe((6.55,8.05,0),[(.138,0),(.14,.231),(.153,.258),(.187,.28),(.29,.307),(.534,.352),(.555,.361),(.568,.389)],'enamel',64,2.13,.58)
    lathe((6.55,8.05,0),[(.561,.365),(.564,.392),(.578,.396),(.594,.392),(.6,.381),(.596,.352),(.58,.341),(.52,.326),(.31,.282),(.238,.257),(.205,.23),(.196,.204),(.195,0)],'china',64,2.13,.58)
    rod((6.55,8.442,.194),(6.55,8.442,.201),.034,'nickel')
    group('st_bath_pipe')
    rod((6.55,8.896,.04),(6.55,8.896,1.981),.013,'nickel')
    line([(6.55,8.896-.24*(1-cos(i*pi/25))/2,1.982+.133*sin(i*pi/25)) for i in range(26)],.012,'nickel',10)
    lathe((6.55,8.656,1.88),[(0,.061),(.012,.064),(.016,.062),(.064,.021),(.107,.017)],'nickel')
    for x in (6.48,6.62):
        rod((x,8.903,.02),(x,8.903,.717),.012,'nickel')
        rod((x,8.903,.705),(x,8.786,.705),.018,'nickel')
        rod((x-.04,8.781,.705),(x+.04,8.781,.705),.009,'china')
        rod((x,8.781,.665),(x,8.781,.745),.009,'china')
    rod((6.48,8.903,.683),(6.62,8.903,.683),.013,'nickel')
    for y in [7.498,8.651]:
        rod((6.937,y,1.14),(6.835,y,1.14),.022,'nickel')
        rod((6.946,y,1.14),(6.931,y,1.14),.051,'nickel')
        rod((6.164,y,2.04),(6.164,y,2.498),.006,'nickel')
    rod((6.835,7.498,1.14),(6.835,8.651,1.14),.021,'nickel')
    for x in [6.164,6.902]:
        rod((x,7.286,2.04),(x,8.812,2.04),.009,'nickel')
    for y in [7.286,8.812]:rod((6.164,y,2.04),(6.902,y,2.04),.009,'nickel')
    # The rings slide together where she last pulled the curtain open. The free hem
    # is kicked in around the tub. Ripples start between the grommets.
    def rail(u):
        return 7.28+1.481*u-.036*sin(2*pi*u)+.021*sin(5*pi*u)+.009*sin(13*pi*u)
    for j in range(17):
        u=j/16
        hoop((6.164,rail(u),2.011),.043,.0026,'nickel',(pi/2,0,.124*sin(48*u)),.96,18)
    group('dy_shower_curtain',(6.164,8.762,2.04))
    def hanging(u,v):
        d=1-v; lift=min(d*4,1)
        a=16*pi*u
        w=a+lift*(.49*sin(22*u+3*v)+.24*sin(7*v+11*u))+.125*sin(2*a)
        depth=.047+.009*cos(16*u)+.011*sin(43*u+3*v)+.01*lift
        flare=exp(-u*9)*lift
        bow=.027*lift*sin(14*u+3*v)-.039*exp(-((v-.231)/.116)**2)
        x=6.164-depth*sin(w)-.011*sin(2*w)+bow+flare*(.056*sin(8*v-.9)+.016*sin(19*v))
        y=rail(u)+.027*d*sin(12*u+3*v)+flare*(.071+.024*sin(11*v))
        z=.176+1.81*v-.008*sin(a)**2+.031*d*sin(15*u+1.3)+.057*flare*(.53+.42*sin(6*v))
        # Follow the rolled lip of the superelliptic tub with room for the sway in early.js.
        p=2/.58
        edge=6.55-.397*(1-min(1,abs((y-8.05)/.846))**p)**(1/p)
        stop=edge-.056+.18*(x-6.25)+.22*max(0,.455-z)+2.12*max(0,z-.656)**1.29
        x=min(x,stop)-math.log1p(exp(-68*abs(x-stop)))/68
        return (x,y,z)
    surface('shower',hanging,176,53,(1.66,1),True)
    for v in [0,.014,.956,1]:line([hanging(i/176,v) for i in range(177)],.0018,'terry',5)
    for u in [0,1]:line([hanging(u,j/53) for j in range(54)],.002,'terry',5)
    for j in range(17):
        hoop((6.164,rail(j/16),1.97),.007,.0014,'nickel',(pi/2,0,1.21 if j%2 else -1.21),1,12)
    group('st_bath_pedestal')
    lathe((4.925,8,0),[(0,.128),(.032,.128),(.056,.091),(.11,.082),(.58,.089),(.649,.098),(.711,.143),(.714,0)],'china',32,1.1,.72)
    lathe((4.958,8,0),[(.643,0),(.654,.131),(.69,.182),(.751,.214),(.803,.232),(.837,.24),(.852,.231),(.851,.195),(.843,.168),(.805,.158),(.74,.136),(.716,.104),(.71,.054),(.71,0)],'sink',48,1.24,.72)
    # The rear lip of the bowl is flat under the fittings. Return it down into the basin.
    box((4.788,8,.831),(.099,.349,.051),'sink',.023,6)
    rod((4.966,8,.71),(4.966,8,.718),.026,'nickel')
    line([(4.776+.138*(1-cos(pi*i/28))*.5,8,.849+.118*sin(pi*i/28)) for i in range(29)],.013,'nickel',12)
    lathe((4.776,8,.854),[(0,.032),(.009,.032),(.014,.028),(.016,.021),(.024,.018),(.041,.016),(.046,.017),(.049,.014),(.049,.012)],'nickel',28)
    lathe((4.913,8,.827),[(0,.01),(0,.015),(.002,.016),(.009,.016),(.011,.015),(.012,.016),(.017,.016),(.019,.013),(.032,.013)],'nickel',26)
    rod((4.913,8,.828),(4.913,8,.832),.012,'ebony',n=18)
    for y in [7.886,8.114]:
        lathe((4.787,y,.854),[(0,.029),(.007,.031),(.012,.03),(.02,.023),(.033,.019)],'nickel',22)
        lathe((4.787,y,.883),[(0,.017),(.004,.019),(.008,.019),(.011,.015),(.024,.015),(.03,.011),(.032,.008)],'nickel',22)
        with xf((4.787,y,.917),.055 if y<8 else -.21):
            for a in range(4):
                with xf(rot=a*pi*.5):
                    lathe((0,0,0),[(0,.009),(.022,.0083),(.029,.009),(.034,.0105),(.039,.0098),(.041,.007),(.042,.003),(.042,0)],'china',16,rot=(0,pi/2,0))
            lathe((0,0,-.009),[(0,.012),(.014,.0145),(.018,.014),(.02,.013),(.02,.011),(.019,.01),(.019,0)],'nickel',22)
            rod((0,0,.009),(0,0,.011),.0111,'china',n=22)
            if y<8:
                for u in [-.0027,.0027]:line([(u,-.0045,.0111),(u,.0045,.0111)],.0006,'ink',6)
                line([(-.0027,0,.0111),(.0027,0,.0111)],.0006,'ink',6)
            else:
                line([(.00425*cos(.76+t*.25),.00445*sin(.76+t*.25),.0111) for t in range(20)],.0006,'ink',6)
    last_bath()
    group('st_bath_tank')
    box((4.833,9.053,.554),(.195,.463,.44),'china',.038,5)
    box((4.833,9.053,.784),(.21,.479,.032),'china',.015,4)
    lathe((5.129,9.053,0),[(0,.205),(.032,.208),(.078,.165),(.19,.137),(.234,.18),(.29,.219),(.34,.248),(.391,.253),(.411,.242),(.412,0)],'china',40,.773)
    oval((5.146,9.053,.425),(.489,.38,.047),'paint',n=40,p=.68)
    rod((4.929,8.876,.696),(4.956,8.876,.696),.024,'nickel')
    rod((4.956,8.876,.696),(4.956,8.94,.686),.009,'nickel')
    group('st_bath_recess')
    box((4.584,8,1.55),(.011,.415,.554),'paint')
    for s in [-1,1]:
        box((4.649,8+.201*s,1.55),(.113,.011,.554),'paint')
        box((4.649,8,1.55+.27*s),(.113,.4,.012),'paint')
    for h in [1.467,1.642]:box((4.648,8,h),(.104,.4,.006),'glass')
    cabinet_stock()
    mirror('bath',MIR['bath']['pos'],.45,.6,pi/2,(-.234,0,0),'dy_cabinet_bath')
    group('st_bath_tube')
    box((4.744,8,1.98),(.077,.622,.108),'paint',.02)
    for y in [7.722,8.278]:box((4.801,y,1.98),(.071,.034,.072),'china',.012)
    group('la_lamps_1',(4.811,8,1.98))
    rod((4.813,7.732,1.98),(4.813,8.268,1.98),.021,'tube',n=24)

def table(w,d,h,m='walnut'):
    box((0,0,h-.016),(w,d,.032),m,.009,3)
    box((0,0,h-.042),(w-.02,d-.02,.022),'burl',.005)
    for s in [-1,1]:
        for t in [-1,1]:turned(s*(w/2-.05),t*(d/2-.047),0,h-.05,.031,m,16)
        box((s*(w/2-.053),0,h-.116),(.035,d-.084,.126),m,.003)
        box((0,s*(d/2-.051),h-.116),(w-.089,.035,.126),m,.003)
def drawer(x,y,z,w,d,h,m='burl'):
    if room=='nana' and m=='burl':m='shellac'
    box((x,y,z),(w,d,h),m,.004)
    box((x,y-d/2-.003,z),(w-.04,.009,h-.031),m,.004)
    for s in ([-1,1] if w>.5 else [0]):
        a=x+w*.32*s
        if room=='nana':
            # Turned base, beaded surround, neck and a low dome where fingers polish the brass.
            lathe((a,y-d/2-.006,z),[(0,.015),(.002,.017),(.003,.017),(.004,.0167),(.0046,.0159),(.0046,.0147),(.0054,.0143),(.0055,.0138),(.0051,.0131),(.0055,.011),(.0067,.009),(.009,.007),(.012,.006),(.0163,.0062),(.018,.0074),(.020,.0109),(.022,.014),(.0238,.0154),(.026,.016),(.028,.0158),(.0302,.015),(.032,.0139),(.034,.0117),(.0354,.0092),(.0363,.006),(.0368,.003),(.037,0)],'brass',48,rot=(pi/2,0,0))
            continue
        lathe((a,y-d/2-.005,z),[(0,.015),(.006,.016),(.009,.008),(.017,.006),(.02,.012),(.024,.016),(.03,.015),(.036,.008),(.037,0)],'brass',18,rot=(pi/2,0,0))
def sewing():
    work_fabrics()
    sewing_detail()
    scan('wicker_basket_01',(1.503,8.934,0),.162,1)
    group('st_sewing_bed')
    with xf((.775,8.95,0),0):
        for s in [-1,1]:
            for t in [-1,1]:
                turned(.429*s,.89*t,0,.95 if t==1 else .623,.04,'paint')
                oval((.429*s,.89*t,.955 if t==1 else .629),(.091,.091,.091),'paint')
            box((.413*s,0,.245),(.047,1.78,.151),'paint',.006)
        box((0,.891,.638),(.837,.058,.51),'paint',.022)
        box((0,-.891,.417),(.86,.056,.139),'paint',.021)
        box((0,0,.424),(.873,1.726,.256),'terry',.053,5)
        guest_bed()
        oval((-.034,.628,.623),(.73,.403,.174),'linen',(.06,.02,-.08),28,.55)
        with xf((.057,-.316,.598),-.41):
            oval((0,0,.099),(.325,.51,.205),'wool',n=28,p=.53)
            oval((0,-.07,.186),(.278,.302,.117),'dress',p=.6)
            for s in [-1,1]:
                line([(.125*s,.135,.109),(.193*s,.19,.019),(.167*s,.026,.009),(.196*s,-.116,.023),(.146*s,-.166,.095)],.024,'wool',10)
            line([(-.068,.223,.069),(-.04,.31,.018),(.051,.304,.015),(.068,.221,.065)],.012,'ink')
            # Zip lips, nickel pull, worn contrast piping and stitched reinforcement.
            def seam(a,z):
                return .164*spow(cos(a),.53),.257*spow(sin(a),.53),z+.006*cos(3*a)
            for h in [.095,.109]:line([seam(j*tau/72,h) for j in range(73)],.004,'ink',7)
            line([seam(j*tau/72,.102) for j in range(73)],.0027,'nickel',5)
            px,py,pz=seam(5.721,.102)
            line([(px,py,pz),(px+.026,py-.009,pz-.018),(px+.041,py-.009,pz-.054)],.0049,'nickel',7)
            line([(.139*spow(cos(j*tau/64),.6),-.07+.151*spow(sin(j*tau/64),.6),.187) for j in range(65)],.0036,'ebony',7)
            box((.012,-.075,.246),(.064,.051,.004),'burl',.002,rot=.03)
            for i in [-1,1]:box((.012+.012*i,-.075,.248),(.0055,.023,.001),'ink',.0003,rot=.082)
    group('st_sewing_table')
    with xf((2.275,9.575,0)):
        table(1.15,.65,.76)
        drawer(-.29,-.304,.643,.439,.036,.112)
        drawer(.23,-.304,.643,.576,.036,.112)
        with xf((-.058,-.006,.763),-.019):
            box((0,0,.024),(.484,.231,.051),'ebony',.013)
            box((0,0,.057),(.427,.186,.017),'ink',.007)
            box((-.138,0,.068),(.116,.103,.008),'nickel')
            lathe((.138,0,.061),[(0,.079),(.029,.072),(.057,.05),(.151,.045),(.193,.059),(.231,.073),(.26,.049),(.268,0)],'ink',24,.85)
            box((-.003,0,.284),(.33,.092,.077),'ink',.036,5)
            oval((-.148,0,.255),(.10,.102,.136),'ink',p=.68)
            in_progress()
            rod((.148,0,.267),(.229,0,.267),.026,'ink')
            hoop((.221,0,.267),.085,.012,'ink',(0,pi/2,0))
            for i in range(6):rod((.221,0,.267),(.221,.085*cos(i*pi/3),.267+.085*sin(i*pi/3)),.004,'brass')
            for j in range(2):rod((.112,-.045,.271+.026*j),(-.101,-.045,.271+.026*j),.0017,'brass')
            rod((.087,0,.313),(.087,0,.414),.0028,'nickel')
            rod((.087,0,.334),(.087,0,.383),.02,'velvet')
            # Bobbin plate, presser foot, tension wheel, reverse lever and cast flowers.
            for x in [-.18,-.097]:
                rod((x,-.033,.071),(x,-.033,.074),.004,'brass',n=12)
                box((x,-.033,.074),(.006,.001,.001),'ebony',0)
            for r,y,Y in [(.012,-.042,-.055),(.02,-.055,-.061),(.014,-.061,-.074),(.007,-.074,-.083)]:
                rod((-.113,y,.273),(-.113,Y,.273),r,'nickel',n=18)
            line([(.087,-.021,.368),(-.098,-.031,.332),(-.113,-.069,.286),(-.154,-.047,.172),(-.154,-.008,.086)],.00048,'velvet',4)
            for i in range(8):
                a=i*tau/8
                oval((.014+.013*cos(a),-.0466,.284+.009*sin(a)),(.008,.0012,.004),'brass',(0,-a,0),n=7)
            rod((.124,-.039,.165),(.135,-.08,.203),.005,'nickel')
            oval((.135,-.08,.203),(.018,.012,.021),'ebony',n=12)
        for k in range(7):box((.351+U(-.009,.009),-.026+U(-.009,.009),.7614+.0028*k),(.23,.314,.0028),'pages' if k%2==0 else 'linen',.0008,rot=U(-.155,.155))
        with xf((.355,-.023,.7799),.079):surface('tissueB',lambda u,v:((u-.5)*.226,(v-.5)*.304,.0024*(u*v)**5),13,16)
        for i in range(5):
            x=-.356+.087*i
            lathe((x,.207+U(-.04,.04),.761),[(0,0),(0,.023),(.009,.022),(.011,.018),(.056,.017),(.058,.022),(.064,.022),(.064,0)],['rose','bone','mint','velvet','dress'][i])
    jam_jars();pieces();press_board();parcels();sewing_wall()
    group('dy_dressform',(3.15,5.57,0))
    with xf((3.15,5.57,0),.309):
        lathe((0,0,0),[(0,0),(0,.163),(.004,.179),(.013,.182),(.022,.178),(.027,.146),(.037,.141),(.048,.085),(.063,.067),(.065,.041)],'walnut',38)
        turned(0,0,.055,.426,.043,'walnut',22)
        lathe((0,0,.465),[(0,.039),(.012,.045),(.02,.045),(.029,.022),(.252,.021),(.257,.043),(.265,.044),(.269,.083),(.273,.087),(.273,0)],'brass',27)
        dressform()
    group('st_cheval_stand')
    with xf((3.95,9.4,0),-pi/4):
        for s in [-1,1]:
            x=.326*s
            box((x,0,.055),(.06,.472,.073),'walnut',.024)
            turned(x,0,.069,1.372,.034)
            oval((x,0,1.474),(.085,.085,.086),'burl')
            rod((x*1.189,0,.95),(x*.82,0,.95),.017,'brass')
        box((0,0,.147),(.638,.055,.059),'burl',.012)
        box((0,0,.095),(.638,.046,.022),'walnut',.007)
    mirror('cheval',MIR['cheval']['pos'],.5,1.45,-pi/4,frame='dy_cheval')
def pillow(cx,cy,hole=True):
    def cover(u,v,s=1):
        # Cluster seam samples at the shoulder of the pillow. Keep the centre
        # of the head indentation and mattress contact unchanged.
        a=.62*(2*u-1)-.38*cos(pi*u);b=.62*(2*v-1)-.38*cos(pi*v)
        x=a*.265*(1-.061*b*b);y=b*.365*(1-.039*a*a)
        x+=.005*sin(b*4+a*7)*abs(a); y+=.004*sin(a*6+b*3)*abs(b)
        fullness=max(0,(1-a*a)*(1-b*b))**.405
        dent=.084*exp(-((x+.02)**2/.017+(y)**2/.020)) if hole else .004
        folds=.0032*sin(23*a+13*b+sin(7*b))+.0021*cos(21*b-8*a)+.0013*sin(38*b-12*a)
        folds+=.0023*sin(32*b+4*a+sin(8*b))*abs(a)**4+.0019*cos(17*a+4*b)*abs(b)**3
        z=.062+(.095*fullness-dent*fullness if s==1 else -.063*fullness)+folds*(1-.8*fullness)+.014*a*b
        return x,y,z
    with xf((cx,cy,.62),-.012 if hole else .053):
        for s in [1,-1]:surface('washed',lambda u,v:cover(u,v,s),100 if s==1 else 40,128 if s==1 else 50,(.783,1.1),s==-1)
        for side in (0,1):
            line([cover(side,i/128) for i in range(129)],.0024,'washed',9)
            line([cover(i/100,side) for i in range(101)],.0024,'washed',9)
def bed():
    group('ac_bed',(.72,2.35,.695))
    for side in [-1,1]:
        y=2.15+side*.754
        for x,h in [(.405,1.134),(2.35,.443)]:
            turned(x,y,0,h,.043,'walnut',22)
            oval((x,y,h+.029),(.099,.099,.105),'burl')
            lathe((x,y,h+.069),[(0,.031),(.014,.035),(.034,.017),(.052,.014),(.064,0)],'walnut')
        box((1.374,y,.275),(1.935,.057,.168),'walnut',.008)
        box((1.374,y,.217),(1.922,.066,.021),'burl',.006)
    box((.402,2.15,.652),(.061,1.491,.801),'walnut',.018,4)
    box((.437,2.15,.837),(.025,1.383,.341),'burl',.012,4)
    for z in [.697,.72,.984,1.014]:
        box((.455,2.15,z),(.02,1.376,.015),'walnut',.007)
    for y in [1.474,2.826]:
        box((.454,y,.85),(.019,.022,.316),'walnut',.006)
    def arc(u):
        a=2*u-1
        return 1.061+.179*(1-a*a)**2+.041*sin(a*2*pi)**2
    for x in [.375,.434]:
        surface('walnut',lambda u,v:(x,1.421+1.458*u,1.025+v*(arc(u)-1.025)),72,2,(1.49,.2),x<.4)
    surface('burl',lambda u,v:(.375+.059*(1-v),1.421+1.458*u,arc(u)),72,1,(1.49,.071))
    for x,r,z,m in [(.405,.037,0,'walnut'),(.438,.012,-.028,'burl'),(.439,.007,-.049,'walnut')]:
        line([(x,1.421+1.458*i/96,arc(i/96)+z) for i in range(97)],r,m,14)
    box((2.356,2.15,.387),(.058,1.516,.277),'walnut',.016,4)
    box((2.376,2.15,.42),(.041,1.374,.138),'burl',.012,4)
    box((2.353,2.15,.541),(.094,1.499,.042),'walnut',.014,4)
    group('st_nana_linen')
    box((1.383,2.15,.378),(1.87,1.473,.156),'terry',.031,5)
    box((1.384,2.15,.502),(1.872,1.49,.19),'linen',.048,6)
    group('dy_bed_hollow',(.74,2.35,.62))
    pillow(.74,2.35)
    group('st_nana_linen')
    pressed_sheet()
    marker('bed',(.72,2.35,.695))
def chair():
    group('dy_vigil_chair',(1.65,3.45,0))
    with xf((1.65,3.45,0),-.18):
        for side in [-1,1]:
            for t in [-1,1]:
                x=.222*side;y=.208*t
                turned(x,y,-.001,.402,.029,'walnut',16)
                if t==1:
                    rod((x,y,.372),(x,.269,.909),.022,'walnut',.026)
                    oval((x,.269,.913),(.062,.06,.076),'burl')
            rod((.223*side,-.187,.396),(.248*side,-.178,.631),.021,'walnut',.017)
            box((.239*side,.017,.638),(.063,.482,.049),'burl',.022,4,rot=(.056,0,0))
            rod((side*.223,-.212,.147),(side*.223,.212,.147),.012,'burl')
        for j in range(-3,4):
            rod((.049*j,.212,.437),(.056*j,.261,.862),.009,'burl',.011)
        box((0,.263,.874),(.478,.041,.088),'walnut',.017,4,rot=(-.118,0,0))
        box((0,0,.399),(.509,.484,.068),'walnut',.021,3)
        group('ac_vigil_chair',(0,0,.455))
        # The seam runs around a compressed pad. Keep the warp straight over the seat.
        def cushion(u,v):
            a,b=2*u-1,2*v-1
            x=.226*a*(1-.088*b**10)
            y=.22*b*(1-.09*a**10)-.022
            h=(1-a*a)*(1-b*b)
            z=.462+.042*h**.42-.023*exp(-12*(a*a+(b-.16)**2))+.002*sin(13*b+5*a)*sin(7*a)
            return x,y,z
        surface('brocade',cushion,31,31,(1.72,1.67))
        def edge(t):
            k=min(3,int(t*4));p=4*t-k
            return cushion(*[(p,0),(1,p),(1-p,1),(0,1-p)][k])
        for i in range(2):
            def welt(u,v):
                x,y,z=edge(u);a=(1.003-.049*v+.035*sin(pi*v))
                return a*x,(y+.022)*a-.022,z-.039*v
            if i==0:surface('brocade',welt,124,5,(6.32,.149),True,True)
            line([welt(j/124,i*.76) for j in range(125)],.0027,'velvet',6)
        marker('vigil_chair',(0,-.022,.49))

def bedside():
    group('st_nana_nightstand')
    with xf((.575,3.235,0),pi/2):
        table(.43,.45,.65)
        surface('top',lambda u,v:((u-.5)*.413,(v-.5)*.433,.65045),1,1)
        box((0,0,.242),(.389,.406,.031),'burl',.006)
        box((0,0,.194),(.391,.413,.074),'walnut',.009)
        box((0,.188,.381),(.368,.019,.236),'walnut')
        for x in [-.18,.18]:
            box((x,0,.374),(.021,.367,.26),'burl')
        drawer(0,-.201,.531,.372,.027,.127)
        drawer(0,-.203,.201,.364,.028,.099)
        for j in range(3):
            with xf((.038+U(-.007,.011),-.014,.259+j*.042),U(-.09,.1)):
                box((0,0,.021),(.181,.239,.036),'pages')
                for z in [.002,.04]:box((0,0,z),(.188,.245,.004),['wool','velvet','ebony'][j])
                box((0,-.121,.021),(.188,.007,.042),['wool','velvet','ebony'][j])
    votive()
    marker('flame',(.565,3.111,.974));marker('candle',(.565,3.111,.99))
    group('la_candle_1',(.565,3.111,.974))
    lathe((.565,3.111,.974),[(0,0),(.002,.003),(.007,.0052),(.014,.0048),(.025,.0025),(.035,0)],'flame',16)
    group('ac_pennies',(.71,3.239,.662))
    lathe((.71,3.239,.65),[(0,0),(0,.037),(.004,.041),(.006,.043),(.015,.059),(.023,.065),(.027,.066),(.028,.064),(.026,.062),(.021,.057),(.009,.042),(.007,.028),(.007,0)],'china',64)
    hoop((.71,3.239,.6777),.064,.00067,'brass',n=64)
    petals()
    for j,(x,y) in enumerate([(.700,3.232),(.718,3.246)],1):
        struck_coin(j,x,y)
    dentures();keepsakes()
    group('st_nana_friday')
    with xf((.668,3.399,.65),-.067):
        box((0,0,.009),(.188,.041,.018),'mint',.004)
        for j in range(7):
            x=(j-3)*.026
            rot=-1.31 if j==5 else 0
            with xf((x,.019,.019),(rot,0,0)):
                box((0,-.02,.001),(.025,.04,.004),'mint' if j!=5 else 'rose',.0016)
                week_day(j)
            if j==5: oval((x,-.002,.019),(.009,.017,.006),'china',.5,n=10)
    photo('p7',(.453,3.326,.6506),.175,pi/2-.089,-.13)
def wardrobe():
    group('st_nana_armoire')
    with xf((2.45,4.8,0)):
        for x in [-.557,.557]:
            for y in [-.222,.222]:turned(x,y,0,.155,.051)
        box((0,0,1.012),(1.221,.521,1.739),'walnut',.018,4)
        for z,w,d,h,m in [(.128,1.27,.55,.046,'walnut'),(.163,1.249,.552,.037,'burl'),(.387,1.253,.55,.028,'burl'),(1.857,1.249,.555,.053,'burl'),(1.902,1.274,.574,.048,'walnut'),(1.931,1.299,.591,.038,'burl')]:
            box((0,0,z),(w,d,h),m,.009,4)
        for s in [-1,1]:
            x=.277*s
            box((x,-.265,1.112),(.547,.042,1.411),'walnut',.006)
            box((x,-.286,1.14),(.425,.018,1.231),'burl',.007)
            for a in [-1,1]:
                box((x+.221*a,-.291,1.14),(.021,.021,1.272),'walnut',.008)
                box((x,-.291,1.14+a*.625),(.44,.021,.02),'walnut',.008)
            box((.589*s,-.261,1.1),(.063,.058,1.419),'burl',.017)
            for a in range(3):
                box((.59*s+(a-1)*.015,-.29,1.112),(.006,.005,1.304),'walnut',.002)
            oval((.047*s,-.291,1.023),(.035,.017,.126),'brass')
            rod((.047*s,-.29,1.027),(.047*s,-.319,1.027),.009,'brass')
            hoop((.047*s,-.319,.993),.027,.004,'brass',(pi/2,0,0),1.329)
        drawer(0,-.261,.278,1.176,.041,.179)
        with xf((-.329,-.373,0),.031):
            rod((0,.085,1.811),(0,-.02,1.811),.009,'brass')
            line([(.023*cos(t*pi/20),0,1.817+.023*sin(t*pi/20)) for t in range(21)]+[(0,0,1.749)],.003,'brass')
            line([(-.204,0,1.666),(0,0,1.76),(.204,0,1.666),(-.204,0,1.666)],.008,'burl')
            def frock(u,v):
                t=u*tau
                r=.231-.10*v+.056*exp(-((v-.924)/.06)**2)-.089*exp(-((v-1)/.032)**2)+.009*sin(t*13+v*5)+.005*sin(t*23-2*v)
                r+=.021*exp(-((v-.77)/.118)**2)-.026*exp(-((v-.606)/.074)**2)
                g=.012*sin(t*16+v*6+cos(7*v+3*t))+.009*cos(t*8+7*v)+.004*sin(t*32+4*v)+.0038*sin(t*18-v*11)
                return (r*cos(t)+.016*sin(v*pi*1.88),.256*r*sin(t)+g*(1-v*.73)-.044*(1-v),.355+1.394*v+.009*cos(16*t)*(1-v)**4+.016*sin(3*t)*(1-v)**2)
            surface('dress',frock,110,40,(2.27,3.7),wrap=True)
            line([frock(i/110,1) for i in range(111)],.004,'terry')
            line([frock(i/110,.016) for i in range(111)],.0014,'ebony',5)
            def sash(u,v):
                x,y,z=frock(u,.592+.024*v)
                return x+.005*cos(u*tau),y+.005*sin(u*tau),z
            surface('dress',sash,110,5,(1,.06),wrap=True)
            for j in [0,1]:line([sash(i/110,j) for i in range(111)],.0019,'ebony',5)
            bx,by,bz=sash(.729,.5)
            with xf((bx,by-.004,bz),.023):
                for s in [-1,1]:
                    rod((-.021,-.001,.016*s),(.021,-.001,.016*s),.0021,'brass',n=8)
                    rod((.021*s,-.001,-.017),(.021*s,-.001,.017),.0021,'brass',n=8)
            for s in [-1,1]:
                def sleeve(u,v):
                    t=u*tau
                    r=.043+.023*v+.014*exp(-((v-.798)/.124)**2)+.006*sin(9*t+3*v)+.003*sin(13*t-8*v)
                    p=.226-.058*v+.015*sin(3*v+s*.52)
                    return s*p+r*cos(t),-.046+.052*v+.01*sin(7*v+2*s)+r*.64*sin(t),1.096+.553*v+.032*cos(t)*v*(-s)+.013*sin(t+s)*(1-v)
                surface('dress',sleeve,41,21,(.77,1.4),wrap=True)
                line([sleeve(i/41,.062) for i in range(42)],.003,'ebony',6)
                line([sleeve(i/41,0) for i in range(42)],.002,'linen',6)
                oval(sleeve(.75,.024),(.012,.009,.012),'shell',n=10)
                def collar(u,v):
                    x,y,z=frock(.75+s*(u*.137+.008),.987-v*(.042+.037*sin(u*pi)**.56))
                    return x+s*(.002+.003*v),y-.009-.008*v-.013*u*u,z+.0025
                surface('lace',collar,35,16,(.48,.39),s>0)
                line([collar(i/35,1) for i in range(36)],.0018,'terry',5)
                for edge in (0,1):line([collar(edge,i/16) for i in range(17)],.0014,'linen',5)
                line([frock(.75+.014*s,.621+j*.011) for j in range(32)],.0019,'ebony',5)
            # Close the top of the sleeves under the shoulder seams.
            for side in [-1,1]:
                oval((side*.164-.005,.007,1.64),(.128,.084,.101),'dress',(0,side*.32,0),20,.79)
            for i in range(7):
                a,b,z=frock(.75,.674+i*.042)
                oval((a,b-.002,z),(.011,.007,.011),'shell',n=10)
def vanity():
    group('st_nana_vanity')
    with xf((4.305,3.95,0),-pi/2):
        table(1.2,.51,.76)
        for s in [-1,1]:
            box((.416*s,0,.424),(.302,.436,.507),'walnut',.012)
            for j in range(3):drawer(.416*s,-.219,.251+j*.161,.287,.025,.151)
        drawer(0,-.219,.629,.5,.034,.137)
        dresser_bottles()
        with xf((.091,-.131,.778),-.228):
            oval((.061,0,0),(.131,.073,.036),'burl')
            rod((-.102,0,0),(.042,0,0),.013,'walnut',.009)
            for j in range(-3,4):
                for i in range(-6,7):
                    if (i/6.4)**2+(j/3.6)**2<1:
                        rod((.061+.009*i,.008*j,.009),(.061+.0093*i,.0087*j,U(.027,.034)),.0011,'ink',n=5)
            extra_hair()
            for k in range(12):
                line([(.009+i*.00334+.005*sin(i*.29+k),.02*sin(i*.145+k)+k*.00075,.024+.004*sin(k+i*.34)-.004*cos(i*.163+k)) for i in range(34)],.000117,'shell' if k%4 else 'sepia',4)
    for y in [3.747,4.153]:
        rod((4.534,y,.76),(4.534,y,.95),.012,'walnut')
    mirror('vanity_c',MIR['vanity']['pos'],.45,.80,-pi/2)
    for s,tag in [(-1,'r'),(1,'l')]:
        angle=radians(28) if s>0 else 0;w=.30
        mirror('vanity_'+tag,(4.52-.173*sin(abs(angle)),3.95+s*(.248+.173*cos(angle)),1.25),w,.8,-pi/2+angle,(s*(w/2+.021),0,0),'dy_vanity_'+tag)
def curtains():
    for west,w in [(False,1.954),(True,.925)]:
        with xf((.381,4.25,0) if west else (2.1,.399,0),-pi/2 if west else 0):
            group('st_nana_curtain_rail')
            rod((-w*.5-.031,0,2.16),(w*.5+.031,0,2.16),.012,'brass')
            for s in [-1,1]:
                oval((s*(w*.5+.058),0,2.16),(.063,.048,.048),'burl')
                rod((s*(w*.5-.06),-.146,2.16),(s*(w*.5-.06),.013,2.16),.007,'brass')
                group('dy_curtain_'+('nana_w' if west else 'nana_s')+('_l' if s<0 else '_r'),(.5*w*s,0,2.16))
                def lace(u,v):
                    k=tau*u*(5 if west else 9)+.63*sin(v*3.7+u*8.3+s)+.37*sin(14*u-4*v)
                    return (s*(w*.5-w*.342*u*(1-.35*sin(.9*pi*(1-v))**2))+.012*sin(v*7+u*13),.023*sin(k)+.015*cos(.5*k+v*5)+.013*sin(17*u+3*v)+.038*(1-v),(.632 if not west else .239)+(2.17-(.632 if not west else .239))*v+.015*(1-v)*sin(18*u+s))
                surface('lace',lace,112,31,(w*2.69,6),s<0)
                # A flat turned facing remains translucent across the scallops.
                for v in (0,.978):
                    def facing(u,t):
                        x,y,z=lace(u,v+.018*t)
                        return x,y+.0012,z
                    surface('washed',facing,112,2,(w*2.69,.11),s<0)
                    line([facing(i/112,.8) for i in range(113)],.0008,'washed',5)
def nana():
    mat('shellac','764529',.35,0,'shellac',.79)
    mat('washed','d9d4be',.78,0,'washed',.635).name='up_washed_thin'
    mat('quilt','9b6154',.84,0,'patchwork',1.68).name='up_counterpane_thin'
    bed();chair();bedside();wardrobe();bedroom_history();vanity();curtains();personal()
    scan('round_spectacles',(4.283,3.792,.761),-1.3,.96)
    group('dy_slippers',(1.082,3.172,.021))
    for s in [-1,1]:
        with xf((1.082+.073*s,3.172+.022*s,.001),-.196+.087*s):
            oval((0,0,.015),(.099,.236,.029),'ebony',p=.71)
            oval((0,0,.029),(.097,.236,.025),'terry',p=.74)
            oval((0,-.053,.051),(.101,.139,.065),'velvet',p=.83)
            line([(.049*cos(i*pi/24),-.007,.04+.045*sin(i*pi/24)) for i in range(25)],.007,'terry')
exec(compile((DIR/'lived.py').read_text(encoding='utf8'),str(DIR/'lived.py'),'exec'))
exec(compile((DIR/'round2.py').read_text(encoding='utf8'),str(DIR/'round2.py'),'exec'))
exec(compile((DIR/'workroom.py').read_text(encoding='utf8'),str(DIR/'workroom.py'),'exec'))
exec(compile((DIR/'press.py').read_text(encoding='utf8'),str(DIR/'press.py'),'exec'))
exec(compile((DIR/'bath3.py').read_text(encoding='utf8'),str(DIR/'bath3.py'),'exec'))
def run(room_id):
    global geom,mats,scales,room
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.world=None
    geom={};mats={};scales={};room=room_id
    R.seed('Opal.'+room)
    palette();textiles()
    for k,x in FURN.items():
        if x['room']==room:proxy(k)
    globals()[room]()
    if room=='nana': small_things()
    if room=='landing': last_landing()
    if room=='bath':bath_window()
    commit()
    out=(DIR if os.environ.get('UP_DRAFT') else ROOT/'blender/publish')/f'{room}.blend'
    tmp=out.with_suffix('.partial.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=True)
    os.replace(tmp,out)
if __name__=='__main__':
    for rid in (sys.argv[sys.argv.index('--')+1:] or ['nana','landing','closet','bath','sewing']): run(rid)
