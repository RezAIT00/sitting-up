"""Rebuild with run.ps1. Geometry in metres, canonical furniture faces south."""
import bpy,bmesh,sys,json,random,os
from pathlib import Path
from math import *
from mathutils import Matrix,Vector,Euler
from contextlib import contextmanager
from functools import lru_cache
here=Path(__file__).resolve().parent
root=here.parents[1]
plan=json.loads((root/'plan.json').read_text(encoding='utf-8-sig'))
tex=here/'tex'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
I=Matrix.Identity(4)
def transform(p=(0,0,0),r=0):
    return Matrix.Translation(Vector(p)) @ (Euler(r).to_matrix().to_4x4() if type(r) in (tuple,list) else Matrix.Rotation(r,4,'Z'))
@contextmanager
def at(p=(0,0,0),r=0):
    global M
    prev=M
    M=M @ transform(p,r)
    yield
    M=prev

# Name, sRGB albedo, roughness, metallic, opacity, texture repeat size (m).
palette={
'walnut':('622f18',.33,0,1,.62),'honey':('a86332',.38,0,1,.65),'ebony':('301b14',.34,0,1,.52),
'gold':('d5a35e',.28,.8,1,.29),'bronze':('84613b',.37,.76,1,.36),'chrome':('bec0bb',.19,.92,1,.32),
'iron':('282625',.4,.52),'shadow':('161517',.65),'cream':('dfcfaa',.32),'bone':('f9e9c8',.24),
'mirror':('f2f5ed',.038,1),'glass':('c5d1c7',.14,.06,.12),'dial':('e7d6a8',.44),
'red':('7e2927',.44),'cranberry':('802d37',.77),'coat':('594f48',.87,0,1,.32),'sage':('515440',.75),'ink':('292b33',.82),
'runner':('77332c',.88),'rose':('ac7661',.75),'pine':('236156',.4),'leather':('764632',.4),'lace':('ead6b2',.82),
'paper':('f5e5c1',.75),'teal':('487b76',.35),'yellow':('f5c55d',.35),'plastic':('eae5d4',.17,.09,.115),'screen':('203136',.13,.43),
'cast':('484339',.41,.48),'wax':('efe3bb',.34),'ruby':('f7130b',.32),'navy':('23283a',.72),
'shade':('f8d298',.64),'amber':('a85b1b',.27),'oilcloth':('af9951',.38),'leaves':('695d34',.76)}
def material(k):
    if k in mats:return mats[k]
    h,r,m,alpha,scale=(*palette.get(k,palette['paper']),0,1,.5,.5)[:5] if len(palette.get(k,palette['paper']))==2 else (tuple(palette[k])+(1,.5))[:5]
    name={'screen':'tv_screen','card_front':'card'}.get(k,'photo_'+k if k.startswith('p') and k[1:].isdigit() else 'down_'+k)
    if k in ('coat','lace','scarf','runner','oilcloth','relatives','dial','dial_mantel','dial_kitchen','blanket','paper','shade_tape','labels','parcel','knit','leaves','tape_hill','tape_reed','landscape','guide','frontmat','lily','alps'):name+='_thin'
    a=bpy.data.materials.new(name)
    mats[k]=a
    a.use_nodes=True
    bs=a.node_tree.nodes.get('Principled BSDF')
    color=[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1.]
    a.diffuse_color=(*color[:3],alpha)
    for key,val in [('Base Color',color),('Metallic',m),('Roughness',r),('Alpha',alpha)]:
        bs.inputs[key].default_value=val
    if k in ('ruby','bulb'):
        bs.inputs['Emission Color'].default_value=color
        bs.inputs['Emission Strength'].default_value=2.5 if k=='ruby' else 1.35
    if k in ('pressed_glass','cellophane_plastic','plastic','clear_glass'):
        bs.inputs['Transmission Weight'].default_value=.932 if k=='pressed_glass' else .835
        bs.inputs['Coat Weight'].default_value=.52 if k=='plastic' else .9
        bs.inputs['Coat Roughness'].default_value=.19 if k=='plastic' else .1
        if k=='plastic':bs.inputs['Alpha'].default_value=.34
        if k=='pressed_glass':bs.inputs['IOR'].default_value=1.526
    if k in ('bag_plastic','film_plastic'):
        bs.inputs['Transmission Weight'].default_value=.74
        bs.inputs['Coat Weight'].default_value=.15
        bs.inputs['Coat Roughness'].default_value=.30 if k=='bag_plastic' else .18
    for suffix,slot in [('','Base Color'),('_r','Roughness'),('_n','Normal')]:
        path=tex/(k+suffix+'.jpg')
        if path.with_suffix('.png').exists():path=path.with_suffix('.png')
        if not suffix and (name.startswith('photo_') or name=='card'):
            dest=root/'game/assets/paper'/(k+('.png' if name=='card' else '.jpg'))
            if dest.exists():
                if all(v&(v-1)==0 for v in bpy.data.images.load(str(dest),check_existing=True).size):path=dest
                else:path=tex/(k+'.jpg')
        if not path.exists():continue
        t=a.node_tree.nodes.new('ShaderNodeTexImage')
        t.image=bpy.data.images.load(str(path),check_existing=True)
        if suffix:t.image.colorspace_settings.name='Non-Color'
        out=t.outputs['Color']
        if suffix=='_n':
            norm=a.node_tree.nodes.new('ShaderNodeNormalMap')
            norm.inputs['Strength'].default_value=.58
            a.node_tree.links.new(out,norm.inputs['Color'])
            out=norm.outputs['Normal']
        a.node_tree.links.new(out,bs.inputs[slot])
        if not suffix and k.endswith(('_cut','_decal')):a.node_tree.links.new(t.outputs['Alpha'],bs.inputs['Alpha'])
    return a

class Batch:
    def __init__(self,name,origin):
        self.name=name
        self.origin=origin
        self.v=[]; self.f=[]; self.uv=[];self.s=[];self.indices=[];self.keys=[]
    def add(self,v,f,key,smooth=False,uv=None):
        i=len(self.v)
        self.v.extend(v)
        start_uv=len(self.uv)
        self.f.extend([tuple(i+j for j in face) for face in f])
        self.s.extend(smooth if isinstance(smooth,list) else [smooth]*len(f))
        if uv is None:
            scale=palette.get(key,[0]*2)
            scale=scale[4] if len(scale)>4 else (.216 if key in ('shadow','ink','cast','amber','paper','cranberry','leaves','ruby','water_wet','screen','bulb','pine','sage','wax','navy') else .57)
            dx,dy=random.random(),random.random()
            for face in f:
                a,b,c=(v[x] for x in face[:3])
                n=(b-a).cross(c-a)
                axis=max(range(3),key=lambda x:abs(n[x]))
                u,w=[(1,2),(0,2),(0,1)][axis]
                self.uv.extend([(v[x][u]/scale+dx,v[x][w]/scale+dy) for x in face])
        else:self.uv.extend(uv)
        if key in tile_lookup:
            key,self.uv[start_uv:]=remap_tile(key,self.uv[start_uv:])
        if key not in self.keys:self.keys.append(key)
        self.indices.extend([self.keys.index(key)]*len(f))
    def finish(self):
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v,[],self.f)
        for k in self.keys:mesh.materials.append(material(k))
        mesh.polygons.foreach_set('material_index',self.indices)
        mesh.polygons.foreach_set('use_smooth',self.s)
        layer=mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set('uv',[x for pair in self.uv for x in pair])
        mesh.update()
        ob=bpy.data.objects.new(self.name,mesh)
        ob.location=self.origin
        bpy.context.collection.objects.link(ob)
        return ob
@contextmanager
def group(name,p=(0,0,0),r=0,pivot=(0,0,0)):
    global G
    prev=G
    with at(p,r):
        origin=M@Vector(pivot)
        if name.startswith('st_') and not name.startswith('st_'+room+'_'):name='st_'+room+'_'+name[3:]
        if name in groups:raise ValueError(name)
        G=groups[name]=Batch(name,origin)
        yield
    G=prev
def emit(v,f,k,s=False,uv=None):
    G.add([M@Vector(p)-G.origin for p in v],f,k,s,uv)
def mark(name,p):
    o=bpy.data.objects.new(name,None);o.location=M@Vector(p)
    o.empty_display_size=.025
    bpy.context.collection.objects.link(o)
@lru_cache(maxsize=2048)
def bevel(d,b,q):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        for i in range(3):v.co[i]*=d[i]
    if b:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(b,min(d)*.49),segments=q,affect='EDGES',profile=.5)
    bm.verts.index_update()
    bm.normal_update()
    res=[tuple(v.co) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],[max(map(abs,f.normal))<.999 for f in bm.faces]
    bm.free();return res
def box(p,d,k,b=.003,r=0,q=2):
    with at(p,r):
        if max(d)<.049 or min(d)<.0052:q=1
        if room!='hall' and q<3 and (min(d)<.024 or max(d)<.124):
            q=1
            if b<.001 or min(d)<.0021:b=0
        v,f,s=bevel(tuple(d),b,q)
        if k in ('walnut','honey','ebony','paint0','paint1','enamel'):
            uv=[]
            axis=max(range(3),key=lambda i:d[i])
            du,dv=random.random(),random.random()
            for poly in f:
                a,c,e=(Vector(v[j]) for j in poly[:3])
                normal=(c-a).cross(e-a)
                normal=max(range(3),key=lambda j:abs(normal[j]))
                i,j=[t for t in range(3) if t!=normal]
                if k in ('paint0','paint1','enamel'):
                    uv.extend([(.5+.999*v[t][i]/d[i],.5+.999*v[t][j]/d[j]) for t in poly])
                else:
                    if i==axis:i,j=j,i
                    uv.extend([(v[t][i]/.53+du,v[t][j]/.95+dv) for t in poly])
            emit(v,f,k,s,uv)
        else:emit(v,f,k,s)
def quad(v,k,uv=((0,0),(1,0),(1,1),(0,1))):emit(v,[(0,1,2,3)],k,False,uv)
def printface(p,w,h,k,r=0):
    with at(p,r):quad([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],k)
def grid(nx,ny,fn,k,wrap=False,rev=False,uvfn=lambda a,b:(a,b)):
    sx=nx if wrap else nx+1
    v=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(sx)]
    f=[];uv=[]
    for j in range(ny):
        for i in range(nx):
            x=i+j*sx;y=(i+1)%sx+j*sx
            poly=(x,y,y+sx,x+sx)
            st=[uvfn(a/nx,b/ny) for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            f.append(poly[::-1] if rev else poly);uv.extend(st[::-1] if rev else st)
    emit(v,f,k,True,uv)
def lathe(p,profile,k,n=24,r=0,scale=(1,1),flute=0):
    if room!='hall':
        radius=max(r for _,r in profile)*max(scale)
        n=min(n,6 if radius<.006 else 8 if radius<.011 else 12 if radius<.022 else 16 if radius<.042 else 24 if radius<.08 else n)
    with at(p,r):
        def pos(t,l):
            a=t*tau;z,rad=profile[round(l*(len(profile)-1))]
            rad*=1+flute*cos(12*a)
            return (rad*scale[0]*cos(a),rad*scale[1]*sin(a),z)
        if k in ('walnut','ebony','honey'):
            length=[0.]
            for a,b in zip(profile,profile[1:]):length.append(length[-1]+dist(a,b))
            width=max(x[1] for x in profile)*tau
            du,dv=random.random(),random.random()
            grid(n,len(profile)-1,pos,k,True,uvfn=lambda t,l:(t*width/.56+du,length[round(l*(len(profile)-1))]/.84+dv))
        else:grid(n,len(profile)-1,pos,k,True,uvfn=lambda t,l:(t,l))
def drum(p,rad,h,k,r=0,n=32,b=.001):
    b=min(b,rad*.25,h*.24);a=h*.5
    if rad<.0101 or h<.002:
        n=min(n,10 if rad<.012 else n)
        lathe(p,[(-a,.0001),(-a,rad),(a,rad),(a,.0001)],k,n,r)
        return
    lathe(p,[(-a,.0001),(-a,rad-b),(-a+b,rad),(a-b,rad),(a,rad-b),(a,.0001)],k,n,r)
def ball(p,d,k,r=0,n=16):
    if room!='hall':n=min(n,6 if max(d)<.015 else 8 if max(d)<.035 else 12 if max(d)<.066 else n)
    lathe(p,[(d[2]*.5*sin(a),max(.00006,d[0]*.5*cos(a))) for a in [-pi/2+j*pi/(n//2) for j in range(n//2+1)]],k,n,r,(1,d[1]/d[0]))
def rod(a,b,d,k,n=10):
    v=Vector(b)-Vector(a)
    drum((Vector(b)+Vector(a))*.5,d/2,v.length,k,tuple(v.to_track_quat('Z','Y').to_euler()),n,min(.0008,d*.1))
def tube(path,rad,k,n=7):
    if room!='hall' and not isinstance(rad,list) and rad<.00195:n=min(n,3)
    if not isinstance(rad,list):n=min(n,4 if rad<.0021 else 5 if rad<.0039 else n)
    path=list(map(Vector,path));points=[];f=[];axis=None
    for j,p in enumerate(path):
        normal=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
        x=normal.orthogonal().normalized() if axis is None else normal.cross(axis).normalized()
        axis=x.cross(normal).normalized()
        rr=rad[j] if isinstance(rad,list) else rad
        for i in range(n):
            a=tau*i/n;points.append(p+rr*(x*cos(a)+axis*sin(a)))
            if j:
                l=(j-1)*n+i; m=(j-1)*n+(i+1)%n
                f.append((l,l+n,m+n,m))
    emit(points,f,k,True)
def hoop(p,R,rad,k,r=0,n=40):
    if room!='hall':n=min(n,12 if R<.018 else 17 if R<.04 else 23 if R<.08 else n)
    with at(p,r):tube([(R*cos(tau*i/n),R*sin(tau*i/n),0) for i in range(n+1)],rad,k)
def frame(w,h,rail,d,k,y=0):
    # Four bevelled rails cut on the 45 degree bisectors, grain along each piece.
    for side in (-1,1):
        for vertical in (True,False):
            length,center=(h,w) if vertical else (w,h)
            verts,faces,smooth=bevel((rail,d,length+rail),min(.0035,.12*rail),2)
            points=[]
            for x,a,z in verts:
                along=z*(1+2*side*x/(length+rail))
                cross=side*(center+rail)*.5+x
                points.append((cross,a+y,along) if vertical else (along,a+y,cross))
            if not vertical:faces=[tuple(reversed(t)) for t in faces]
            u,v=random.random(),random.random()
            uv=[(u+(verts[j][0]+verts[j][1]*.74)/.58,v+verts[j][2]/.918) for t in faces for j in t]
            emit(points,faces,k,smooth,uv)
def furniture(id):
    o=next(o for o in plan['furniture'] if o['id']==id)
    x,y,X,Y=o['rect']
    return ((X+x)/2,(Y+y)/2,0),X-x,Y-y,o['h']
def mirror(id):
    obj=next(x for x in plan['mirrors'] if x['id']==id)
    pos=obj['pos'];w,h=obj['size'];a=pi if id=='hall' else pi/2
    with group('mi_'+id,pos,a): printface((0,0,0),w,h,'mirror')
    with group('st_'+id+'_carving',pos,a):
        frame(w,h,.069,.065,'walnut',-.015)
        frame(w,h,.012,.018,'gold',-.044)
        frame(w+.105,h+.105,.012,.016,'bronze',-.049)
        if 'carve' in globals():carve(w,h,id)
def photo(i,p,a,w=.2,h=.15):
    h=w/1.5
    with group('dy_photo_p'+str(i),p,a,(0,0,h/2+.017) if i>3 else (0,-.012,0)):
        with at((0,0,h/2+.017)):
            box((0,.006,0),(w+.022,.012,h+.022),'ebony')
            frame(w,h,.017,.023,'walnut' if i%2 else 'bronze')
            frame(w,h,.003,.006,'gold',-.012)
            printface((0,-.002,0),w,h,'p'+str(i))
            printface((0,-.003,0),w,h,'glass')
        if i<=3:box((0,.044,.055),(.058,.008,.131),'ebony',.002,(.61,0,0))
def clock(id,p,a,r):
    with group('ac_clock_'+id,p,a):
        drum((0,.002,0),r,.016,'cream',(pi/2,0,0),64)
        hoop((0,-.008,0),r,.009,'gold',(pi/2,0,0),72)
        if (tex/'dial.jpg').exists():
            face='dial' if id=='grandfather' else 'dial_'+id
            grid(96,1,lambda t,u: (r*(1-.9998*u)*sin(tau*t),-.0085,r*(1-.9998*u)*cos(tau*t)),face,True,True,
                 lambda t,u:(.5+.5*(1-u)*sin(tau*t),.5+.5*(1-u)*cos(tau*t)))
        else:
            for i in range(12):
                with at(r=(0,pi*i/6,0)):box((0,-.008,r*.81),(.009,.005,r*.15),'iron',.001)
        ball((0,-.029,0),(.023,.016,.023),'gold')
    for part,ratio,angle,off in [('hour',.55,0,.015),('minute',.82,0,.021),('second',.914,0,.026)]:
        with group('dy_clock_'+id+'_'+part,p,a):
            with at((0,-off,0),(0,angle,0)):
                if part=='second':
                    box((0,0,r*.333),(.0022,.0015,r*1.15),'red',.0005)
                else:
                    ornate_hand(r*ratio,part=='hour',id)
def chair(id,p,a,k='honey'):
    with group('dy_hallcoat' if id=='coat_chair' else 'dy_'+id,p,a):
        box((0,0,.432),(.428,.414,.043),k,.018,q=4)
        for s in (-1,1):
            for t in (-1,1):
                turning(s*.167,t*.165,-.001,.438,k,.022)
            rod((s*.18,.176,.415),(s*.19,.228,.918),.034,k,14)
            rod((s*.167,-.165,.17),(s*.167,.165,.17),.021,k)
        box((0,.218,.873),(.424,.039,.093),k,.015)
        for j in range(-2,3):rod((.061*j,.179,.446),(.061*j,.214,.835),.016,k)
        rod((-.18,0,.17),(.18,0,.17),.022,k)
        if id in ('chair_2','chair_4'):
            box((0,-.008,.47),(.399,.382,.044),'rose' if id=='chair_2' else 'sage',.019,q=5)
            for side in [-1,1]:
                tube([(.166*side,.121,.471),(.196*side,.193,.46),(.162*side,.212,.443),(.16*side,.219,.372)],.0034,'lace',5)
        if id=='chair_1':garment('knit')
        if id=='coat_chair':
            box((0,0,.471),(.402,.384,.043),'rose',.02,q=4)
            coat()
def lamp(id,p):
    with group('dy_lamp_kitchen' if id=='kitchen' else 'st_'+id+'_cap',p,0,(0,0,2.65-p[2])):
        drum((0,0,2.63-p[2]),.077,.04,'bronze')
        rod((0,0,.081),(0,0,2.64-p[2]),.006,'ebony')
        if id=='hall':lantern()
        drum((0,0,.105),.052,.06,'bronze')
        lathe((0,0,0),[(-.093,.172),(-.085,.179),(-.078,.172),(-.059,.165),(-.036,.136),(.022,.108),(.053,.083),(.083,.054),(.095,.046)],'shade',96,flute=.041)
        for z,rad in [(-.085,.181),(.048,.089),(.083,.056)]:
            tube([(rad*(1+.041*cos(12*tau*j/96))*cos(tau*j/96),rad*(1+.041*cos(12*tau*j/96))*sin(tau*j/96),z) for j in range(97)],.0034,'bronze',6)
        drum((0,0,.056),.019,.064,'bronze')
    with group('la_lamps_3' if id=='kitchen' else 'la_lamps_1',p):
        # The entry has a recessed pygmy bulb inside a fluted glass shade.
        # Keep the light anchor at the plan position. Only the glass envelope
        # shifts into the brass socket, clear of the view over the bottom rim.
        if id=='hall':ball((0,0,.018),(.052,.052,.062),'bulb',n=24)
        else:ball((0,0,0),(.063,.063,.089),'bulb',n=24)
def coat():
    box((-.028,.181,.724),(.488,.181,.467),'coat',.085,q=5)
    box((-.058,-.018,.5),(.314,.33,.11),'coat',.05,q=4)
    for s in (-1,1):ball((s*.172,.077,.637),(.13,.13,.488),'coat',(-.49,s*.1,0))
def hall():
    mirror('hall')
    photo(4,(6.929,2.825,2.23),-pi/2,.266,.2)
    photo(5,(6.929,4.325,3.334),-pi/2,.24,.18)
    chair('coat_chair',(4.976,1.915,0),pi*.47,'walnut')
    with group('st_runner',(5.509,3.664,0),.006):
        if 'runner' in globals():runner()
        else: box((0,0,.005),(.807,3.92,.01),'runner')
    with group('st_umbrella',(4.89,1.447,0)):
        lathe((0,0,0),[(0,.125),(.025,.128),(.07,.105),(.437,.112),(.451,.119),(.459,.106),(.021,.099)],'bronze')
        for j in [-1,1]:
            rod((0,0,.08),(.11*j,0,.92),.022,'ebony')
            with at((j*.056,0,.45),(0,j*.16,0)):
                lathe((0,0,0),[(-.311,.008),(-.237,.018),(-.123,.036),(.031,.046),(.163,.05),(.272,.039),(.285,.023),(.264,.017)],'ink' if j>0 else 'cranberry',48,flute=.108)
                for z,rad in [(.069,.048),(.087,.051)]:hoop((0,0,z),rad,.002,'ebony',n=26)
                ball((0,-.05,.08),(.012,.006,.012),'bronze',n=10)
    grandfather()
    lamp('hall',(5.38,2.48,2.29))
    if 'hall_detail' in globals():hall_detail()
def grandfather():
    with group('st_clockcase',(4.95,4.95,0),0):
        M[0][0]*=.773
        box((0,.127,1.064),(.512,.079,1.976),'ebony')
        for z,w,d,h in [(.049,.61,.402,.098),(.242,.524,.338,.31),(.411,.567,.378,.048),(1.495,.57,.36,.072),(1.768,.547,.358,.489),(2.019,.603,.399,.054)]:
            box((0,0,z),(w,d,h),'walnut',.009)
        for s in [-1,1]:
            box((s*.237,0,.951),(.051,.32,1.041),'walnut',.006)
            drum((s*.225,-.172,.963),.025,1.085,'honey')
            ball((s*.227,0,2.081),(.069,.069,.083),'gold')
        with group('dy_clock_grandfather_door',(-.2,-.173,.954)):
            with at((.2,0,0)):
                frame(.33,.935,.034,.033,'walnut')
                printface((0,0,0),.33,.935,'glass')
                ball((.18,-.028,.02),(.032,.034,.032),'gold')
        with group('dy_clock_grandfather_pendulum',(0,-.077,1.461)):
            rod((0,0,0),(0,0,-.737),.018,'gold')
            ball((0,0,-.74),(.219,.048,.219),'gold',n=32)
            pendulum_trim()
        M[0][0]=1
        clock('grandfather',(0,-.19,1.766),0,.134)
        M[0][0]=.773
        if 'case_detail' in globals():case_detail()

def table(id,p,w,d,h,k='walnut'):
    with group('st_'+id,p):
        box((0,0,h-.022),(w,d,.044),k,.01)
        box((0,0,h-.07),(w-.11,d-.11,.073),k,.01)
        for s in (-1,1):
            for t in (-1,1):
                lathe((s*(w/2-.078),t*(d/2-.078),0),[(0,.024),(.026,.031),(.053,.023),(.12,.023),(h-.26,.036),(h-.24,.026),(h-.219,.045),(h-.17,.032),(h-.07,.037)],k,16)
def living():
    mirror('mantel')
    p,d,w,h=furniture('fireplace')
    with group('st_fireplace',p,pi/2):
        mantel_details()
        box((0,.055,1.935),(1.377,.333,1.421),'cream',.013)
        box((0,.036,.606),(w-.095,d-.12,1.212),'cream',.007)
        box((0,-.143,.387),(.987,.038,.762),'shadow',.012)
        for i in [-1,1]:
            box((i*.589,-.154,.578),(.172,.114,1.108),'bone',.008)
        box((0,-.119,1.121),(1.38,.115,.157),'cream')
        box((0,-.058,1.224),(w,d+.116,.052),'walnut',.012)
        box((0,-.265,1.193),(w-.035,.114,.029),'walnut',.008)
        box((0,-.249,1.17),(w-.074,.084,.022),'walnut',.006)
        box((0,-.204,.039),(1.442,.488,.078),'cast',.011)
        for j in range(9):rod((-.39+.098*j,-.286,.063),(-.39+.098*j,-.286,.312),.015,'iron')
        rod((-.44,-.286,.312),(.44,-.286,.312),.024,'iron')
        box((0,-.176,1.291),(.398,.097,.082),'walnut',.014)
        drum((0,-.203,1.416),.155,.054,'walnut',(pi/2,0,0),48,.01)
        clock('mantel',(0,-.234,1.416),0,.113)
        with group('dy_clock_mantel_door',(-.126,-.269,1.416)):
            hoop((.126,0,0),.122,.006,'bronze',(pi/2,0,0),54)
            drum((.126,0,0),.119,.002,'glass',(pi/2,0,0),48,.0003)
    photo(1,(.682,2.707,1.25),1.531,.192,.128)
    p,w,d,h=furniture('tv')
    with group('st_tv',p):
        box((0,0,.565),(w,d,.97),'walnut',.021)
        box((0,-.279,.403),(.77,.022,.038),'ebony')
        box((-.07,-.284,.725),(.595,.055,.534),'iron',.024)
        box((-.07,-.293,.725),(.542,.031,.462),'iron',.014,q=3)
        television()
        for i in range(2):drum((.3,-.297,.89-i*.105),.042,.054,'iron',(pi/2,0,0))
        for i in range(15):box((.302,-.28,.46+i*.016),(.132,.018,.008),'ebony',.002)
        for s in (-1,1):
            for t in (-1,1):drum((s*.316,t*.2,.043),.035,.086,'ebony')
    photo(2,(1.51,4.63,1.05),.291,.18,.12)
    table('side',(2.81,4.631,0),.62,.64,.563)
    photo(3,(2.763,4.644,.563),-.41,.183,.122)
    for id in ['sofa','armchair']:
        p,w,d,h=furniture(id)
        couch=id=='sofa'
        k='rose' if couch else 'leather'
        with group('st_'+id if couch else 'dy_recliner',p,pi if couch else -.098):
            upholstery(couch,w,d,h,k)
    table('end',(3.84,1.11,0),.61,.612,.584)
    with group('st_lamp',(3.84,1.11,.584)):
        lathe((0,0,0),[(0,.1),(.028,.113),(.079,.083),(.196,.136),(.28,.114),(.361,.045),(.39,.067),(.42,.023)],'teal',40)
        drum((0,0,.49),.019,.172,'gold')
        with group('la_lamps_2',(0,0,.636)):ball((0,0,0),(.066,.066,.09),'bulb')
        lightshade((0,0,.636),.243,.312,True)
    table('coffee',(2.326,2.384,0),1.31,.583,.422)
    if 'living_detail' in globals():living_detail()
def kitchen():
    clock('kitchen',(2.4,5.306,1.95),pi,.162)
    p,w,d,h=furniture('kitchen_table')
    table('kitchen_table',p,w,d,h,'honey')
    with group('st_oilcloth',p):
        cloth()
    for i,(x,y,a) in enumerate([(2.203,6.403,pi+.042),(3.335,7.122,-pi/2+.119),(2.36,7.796,.093),(1.354,7.06,pi/2+.073)]):
        chair('chair_'+str([3,1,2,4][i]),(x,y,0),a,['honey','honey','walnut','cream'][i])
    lamp('kitchen',(2.25,7.1,1.78))
    p,w,d,h=furniture('fridge')
    with group('st_fridge',p):
        box((0,.323,.88),(.762,.098,1.64),'cream',.042,q=5)
        for s in [-1,1]:box((.353*s,.042,.873),(.056,.594,1.574),'cream',.022,q=4)
        for z in [.117,1.643]:box((0,.035,z),(.761,.592,.114),'cream',.04,q=5)
        box((0,0,.055),(.705,.652,.108),'iron',.009)
        rimbox((0,-.25,.878),.65,1.414,.023,'iron')
        with group('dy_fridge_door',(.371,-.292,.077)):
            with at((-.371,.292,-.077)):
                box((0,-.321,.88),(.766,.108,1.627),'enamel',.051,q=6)
                rod((-.303,-.428,.863),(-.303,-.428,1.173),.034,'chrome')
                for z in [.86,1.17]:rod((-.303,-.42,z),(-.303,-.36,z),.043,'chrome')
                fridge_door()
                for x,z,col in [(.24,1.012,'yellow'),(-.045,1.335,'teal')]:
                    drum((x,-.389,z),.019,.019,col,(pi/2,0,0))
                with group('dy_card',(.049,-.378,1.253),(0,.043,0)):
                    box((0,0,0),(.237,.002,.158),'paper',.0007)
                    printface((0,-.0011,0),.237,.158,'card_front')
        if 'icebox' in globals():icebox()
    p,w,d,h=furniture('counter')
    with group('st_counter',p):
        box((0,.028,.336),(w-.046,d-.077,.664),'cream',.012)
        box((0,-.256,.39),(w-.058,.009,.586),'ebony',.003)
        box((0,-.252,.04),(w-.067,.009,.079),'walnut',.003)
        box((0,.277,.762),(w-.046,.052,.207),'honey',.009)
        for j in range(7):box(((j-3)*.54,.017,.762),(.017,.526,.198),'honey')
        sink()
        for i in range(6):
            x=(i-2.5)*.54
            box((x,-.278,.381),(.531,.035,.58),'paint'+str(i%2),.005)
            rimbox((x,-.296,.381),.45,.493,.009,'cream')
            drum((x+.203,-.297,.603),.025,.007,'bronze',(pi/2,0,0),20)
            ball((x+.203,-.319,.603),(.035,.047,.035),'bronze')
            with group('dy_drawer_'+str(i+1),(x,-.28,.764)):
                box((0,0,0),(.531,.034,.155),'cream')
                for s in [-1,1]:
                    box((s*.238,.226,0),(.019,.427,.113),'honey')
                    rod((s*.063,-.049,0),(s*.063,-.017,0),.013,'chrome')
                box((0,.439,0),(.471,.019,.119),'honey')
                box((0,.221,-.054),(.47,.425,.018),'honey')
                box((0,-.047,0),(.151,.018,.02),'chrome',.008)
    p,w,d,h=furniture('stove')
    with group('st_stove',p,pi/2):
        box((0,.259,.465),(w-.014,.068,.89),'bone',.019,q=4)
        for s in [-1,1]:box((.345*s,.012,.409),(.047,.547,.713),'bone',.014)
        box((0,0,.081),(.739,.527,.151),'cream',.014)
        box((0,.016,.803),(.739,.573,.213),'bone',.019)
        box((0,.213,.432),(.646,.029,.553),'iron')
        for j in range(8):rod((-.319,-.219+.057*j,.355),(.319,-.219+.057*j,.355),.008,'chrome')
        for s in [-1,1]:rod((s*.317,-.218,.349),(s*.317,.183,.349),.012,'iron')
        box((0,.268,.982),(.748,.082,.204),'bone',.025)
        for i in [-1,1]:
            for j in [-1,1]:
                drum((.17*i,.137*j,.925),.113,.029,'iron')
                hoop((.17*i,.137*j,.954),.098,.006,'cast')
        for i in range(4):drum(((i-1.5)*.153,-.296,.813),.038,.042,'iron',(pi/2,0,0))
        range_trim()
        with group('dy_oven_door',(0,-.289,.153)):
            box((0,0,.264),(.724,.067,.54),'cream',.021)
            box((0,-.035,.24),( .593,.019,.337),'iron',.009)
            rod((-.292,-.081,.471),(.292,-.081,.471),.033,'chrome')
            with at((0,.289,-.153)):oven_grip()
        with group('dy_kettle',(.17,-.137,.959),0,(0,0,.225)):
            lathe((0,0,0),[(0,.093),(.018,.109),(.074,.111),(.125,.076),(.13,.061),(.138,.001)],'teal',36)
            tube([(.095*cos(i*pi/16),0,.11+.115*sin(i*pi/16)) for i in range(17)],.013,'iron')
            rod((-.08,0,.063),(-.152,0,.145),.042,'chrome')
    with group('ac_phone',(4.51,7.675,1.422),-pi/2):
        telephone()
    if 'kitchen_detail' in globals():kitchen_detail()

for module in ['detail','hall','kitchen','living','tailor','visitors','parlor','atlas','round3']:
    path=here/(module+'.py')
    if path.exists():exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'))
for room in (args or ['hall','kitchen','living']):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    random.seed(117+len(room))
    M=I.copy();G=None;groups={};mats={}
    globals()[room]()
    for batch in groups.values():
        ob=batch.finish()
        name=ob.name
        if name.startswith(('dy_chair_','dy_boots','dy_receiver','dy_card','dy_phone_cord')):ob['wanders']=1
        if name.startswith('dy_clock_'):
            ob['axis']='y' if 'kitchen' in name else ('-y' if 'grandfather' in name else 'x')
            if name.endswith('_door'):ob['axis']='z';ob['kind']='hinge';ob['open']=-102.
        if name.startswith('dy_drawer_'):
            ob['kind']='slide';ob['axis']='y';ob['open']=-.31
        if name=='dy_oven_door':ob['kind']='hinge';ob['axis']='y';ob['open']=82.
        if name=='dy_fridge_door':ob['kind']='hinge';ob['axis']='z';ob['open']=94.
        if name in ('dy_recliner_seat','dy_recliner_blanket'):
            parent=bpy.data.objects['dy_recliner']
            ob.parent=parent;ob.location=ob.location-parent.location
        if name in ('la_lamps_3','dy_card'):
            parent=bpy.data.objects.get('dy_lamp_kitchen' if name.startswith('la_') else 'dy_fridge_door')
            if parent:
                ob.parent=parent;ob.location=ob.location-parent.location
    tris=sum(sum(len(f)-2 for f in batch.f) for batch in groups.values())
    print('DOWN',room,len(groups),'objects',tris,'tris',len(mats),'materials',flush=True)
    dest=((here/'try') if os.getenv('DOWN_TRIAL') else root/'blender'/'publish')/(room+'.blend')
    dest.parent.mkdir(exist_ok=True)
    temp=dest.with_suffix('.down.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=True)
    os.replace(temp,dest)

