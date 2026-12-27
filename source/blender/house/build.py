"""Build from project root via tools/gate.py. Metric coordinates in all routines.
Local X runs across an opening, local Y through it. All mesh batches have real
world UVs and explicit pivots. Building does not need a display or the GPU.
"""
import bpy, math, random, json, sys, os, functools, time
from pathlib import Path
from math import pi, sin, cos, sqrt, atan2, hypot, radians
from mathutils import Vector, Matrix
from contextlib import contextmanager

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/'blender/publish'
P = json.loads((ROOT/'plan.json').read_text(encoding='utf-8-sig'))
R = P['rooms']
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft = 'draft' in argv
rng = random.Random(1928)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.render.threads_mode='FIXED'
    share=json.loads((ROOT/'tools/lanes.json').read_text(encoding='utf-8-sig')).get('share')
    scene.render.threads=max(1,share['cpuThreads']//share['cpuPlaces']) if share else 4
    mats.clear()
    rng.seed(1928)

# Display colours are sRGB. Scanned maps are shared by every publication.
palette={
 'oak':('744934',.34),'rail':('4d3021',.24),'mahogany':('513324',.36),'hem':('754c34',.48),
 'cream':('d7c6a9',.43),'trim':('ac946e',.46),'black':('221d1a',.57),'porcelain':('e5dbc1',.26),
 'brass':('b28747',.32,.88),'iron':('53483d',.45,.72),'steel':('8f8c82',.31,.84),
 'glass':('b3cad0',.10,0,.14),'cutglass':('c0beb3',.16,0,.68),'obscure':('d4d6c7',.52,0,.65),
 'plaster':('cdc2ad',.88),'basement':('726758',.89),'concrete':('80776a',.77),
 'vinyl':('afa588',.41),'tiled':('c7bfa8',.43),'runner':('6d2622',.87),'runner_gold':('b08d63',.70),
 'hall':('b6a282',.86),'living':('a8a180',.83),'kitchen':('d7cfab',.72),'mudroom':('939582',.68),
 'landing':('b6a282',.86),'nana':('c9b194',.85),'closet':('c8bfa8',.82),'sewing':('c1b298',.80),
 'bath':('98a795',.62),'snow':('e0e1e1',.75),'red':('79312a',.52),'blue':('4b666d',.39),
 'coat':('3a3734',.84),'linen':('cbbda2',.90),'green':('637061',.52),'fire':('ffa04a',.8)
}
maps={}
mats={}
def srgb(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def material(name):
    if name in mats: return mats[name]
    if name in maps and not draft: return mapped(name)
    m=mats[name]=bpy.data.materials.new('house_'+name)
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    h,r,t,a=(list(palette[name])+[0,1])[0:4] if len(palette[name])==2 else (*palette[name],*([1.] if len(palette[name])==3 else []))
    m.diffuse_color=srgb(h)[:3]+(a,)
    b.inputs['Base Color'].default_value=srgb(h)
    b.inputs['Roughness'].default_value=r
    b.inputs['Metallic'].default_value=t
    if a<1:
        b.inputs['Alpha'].default_value=a
        m.surface_render_method='DITHERED'
    if name=='fire':
        b.inputs['Emission Color'].default_value=srgb(h)
        b.inputs['Emission Strength'].default_value=4

    return m

I=Matrix.Identity(4)
def frame(o=(0,0,0),ang=0,axis='Z'):
    return Matrix.Translation(o) @ Matrix.Rotation(ang,4,axis)
def orient(axis,d,z=0):
    if axis=='y': return frame((0,d,z))
    return Matrix(((0,1,0,d),(1,0,0,0),(0,0,1,z),(0,0,0,1)))
class Batch:
    def __init__(self,name,pivot=(0,0,0),bevel=0):
        self.name=name; self.pivot=Vector(pivot); self.bevel=bevel
        self.verts=[]; self.faces=[]; self.uv=[]; self.slots={}; self.ids=[]; self.sm=[]
        self.M=I; self.flip=False; self.macro=[]
    @contextmanager
    def at(self,m):
        p=self.M
        self.M=p@m
        self.flip=self.M.is_negative
        try: yield self
        finally: self.M=p;self.flip=p.is_negative
    def points(self,coords):
        start=len(self.verts)
        self.verts.extend(tuple(self.M@Vector(p)-self.pivot) for p in coords)
        return start
    def face(self,idx,m,uv=None,sm=False):
        if uv is None:
            v=[self.verts[i] for i in idx]
            n=(Vector(v[1])-Vector(v[0])).cross(Vector(v[2])-Vector(v[0]))
            ax=max(range(3),key=lambda i:abs(n[i]))
            a,b=[(1,2),(0,2),(0,1)][ax]
            uv=[(q[a],q[b]) for q in v]
        if self.flip: idx,uv=idx[::-1],uv[::-1]
        self.faces.append(idx)
        self.ids.append(self.slots.setdefault(m,len(self.slots)))
        self.sm.append(sm)
        w,h=maps.get(m,(1,1))[:2]
        self.uv.extend((x/w,y/h) for x,y in uv)
        if not draft: self.macro.extend(macro_uv(m,self,idx))
    def box(self,m,x,y,z,X,Y,Z,shift=(0,0),grain=None):
        if min(X-x,Y-y,Z-z)<1e-6: return
        i=self.points([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)])
        for side,f in enumerate(((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))):
            ids=[i+k for k in f]
            uv=None
            if grain or shift!=(0,0):
                # Coordinates along local faces for boards, rails & texture atlases
                pts=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
                a,b=((0,1),(0,1),(0,2),(1,2),(0,2),(1,2))[side]
                if grain in ('x','y') and b==2 or grain=='x' and b==1: a,b=b,a
                uv=[(pts[k][a]+shift[0],pts[k][b]+shift[1]) for k in f]
            self.face(ids,m,uv)
    def lathe(self,m,x,y,profile,n=16,sm=True):
        # Radius at increasing local Z
        start=self.points([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for z,r in profile for i in range(n)])
        end=start+n*(len(profile)-1)
        self.face(list(range(start,start+n))[::-1],m)
        self.face(list(range(end,end+n)),m)
        for j,((z,r),(Z,R)) in enumerate(zip(profile,profile[1:])):
            k=start+n*j
            for i in range(n):
                a=k+i;b=k+(i+1)%n
                u=2*pi*r*i/n;U=2*pi*r*(i+1)/n
                self.face([a,b,b+n,a+n],m,[(u,z),(U,z),(U,Z),(u,Z)],sm)
    def rod(self,m,a,b,r,n=12,r2=None):
        d=Vector(b)-Vector(a)
        if d.length<1e-6:return
        with self.at(Matrix.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4()):
            self.lathe(m,0,0,[(0,r),(d.length,r if r2 is None else r2)],n)
    def sweep(self,m,o,u,v,w,path,dist):
        # Closed cross section in plane (u,v) extruded by w. Path CCW.
        U,V,W=map(Vector,(u,v,w));O=Vector(o)
        winding=sum(a*d-c*b for (a,b),(c,d) in zip(path,path[1:]+path[:1]))
        if winding*U.cross(V).dot(W)<0: path=path[::-1]
        k=self.points([O+a*U+b*V+s*W for s in (0,dist) for a,b in path])
        n=len(path)
        self.face(list(range(k,k+n))[::-1],m,path[::-1])
        self.face(list(range(k+n,k+n*2)),m,path)
        t=0
        for i,(a,b) in enumerate(path):
            j=(i+1)%n;c,d=path[j]
            l=hypot(c-a,d-b)
            skin='palm' if m=='rail' and self.name=='st_hall_walnut' and (b+d)*.5>-.023 else m
            self.face([k+i,k+j,k+j+n,k+i+n],skin,[(t,0),(t+l,0),(t+l,dist),(t,dist)])
            t+=l
    def finish(self):
        if not self.faces:return
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts,[],self.faces)
        for m in self.slots: me.materials.append(material(m))
        me.polygons.foreach_set("material_index",self.ids)
        me.polygons.foreach_set("use_smooth",self.sm)
        uv=me.uv_layers.new(name="UVMap")
        from array import array
        uv.uv.foreach_set("vector",array('f',(t for p in self.uv for t in p)))
        if not draft and any(m in macros for m in self.slots):
            macro=me.uv_layers.new(name='macro')
            macro.uv.foreach_set('vector',array('f',(t for p in self.macro for t in p)))
            me.uv_layers.active_index=0
            me.uv_layers[0].active_render=True
        me.update()
        o=bpy.data.objects.new(self.name,me)
        bpy.context.collection.objects.link(o)
        o.location=self.pivot
        if self.bevel and not draft:
            mod=o.modifiers.new('eased arrises','BEVEL')
            mod.width=self.bevel
            mod.segments=2 if self.bevel>.0011 else 1
            mod.use_clamp_overlap=False
            mod.limit_method='ANGLE'
            mod.angle_limit=.9
            mod.harden_normals=True
            bpy.context.view_layer.objects.active=o
            bpy.ops.object.modifier_apply(modifier=mod.name)
        return o

def save(name):
    scene=bpy.context.scene
    scene['house_source']='blender/house/build.py'
    scene['house_revision']='draft' if draft else 'finish'
    stats={}
    for o in scene.objects:
        assert o.name.startswith(('dy_','st_','ac_','mi_','sp_','la_','co_')),o.name
        if o.type!='MESH':continue
        assert o.data.uv_layers and all(math.isfinite(t) for v in o.data.vertices for t in v.co),o.name
        stats[o.name]=[len(o.data.vertices),sum(len(p.vertices)-2 for p in o.data.polygons),len(o.material_slots),list(o.location)]
    print(name,len(stats),'meshes',sum(r[1] for r in stats.values()),'tris',sum(r[2] for r in stats.values()),'slots')
    (HERE/(name+'.json')).write_text(json.dumps(stats,indent=1))
    dest=OUT/(name+'.blend') if 'test' not in argv else HERE/(name+'.blend')
    tmp=dest.parent/('_house_'+name+'.blend')
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath:
            im.filepath='//'+os.path.relpath(im.filepath,dest.parent).replace('\\','/')
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)
    os.replace(tmp,dest)

def cuts(lo,hi,holes,keys=(0,1)):
    s={lo,hi}
    for h in holes:
        for k in keys:
            if lo<h[k]<hi:s.add(h[k])
    return list(zip(sorted(s),sorted(s)[1:]))
def rectangles(x,X,y,Y,holes):
    for a,b in cuts(x,X,holes):
        active=[h for h in holes if h[0]<b and h[1]>a]
        for c,d in cuts(y,Y,active,(2,3)):
            if not any(h[2]<d and h[3]>c for h in active):yield a,b,c,d
def edges(room):
    x,y,X,Y=R[room]['rect']
    return [('x',x,1,y,Y),('x',X,-1,y,Y),('y',y,1,x,X),('y',Y,-1,x,X)]
def openings(room,axis,line):
    doors=[d for d in P['doors'] if room in (d['a'],d['b']) and axis==d['axis'] and line in d['at'] and d['id']!='basement']
    wins=[d for d in P['windows'] if room==d['room'] and axis==d['axis'] and line in d['at']]
    holes=[(*d['span'],d.get('bottom',0),d['top']) for d in doors+wins]
    if room=='basement' and line==5.1:holes.extend([(1.2,2.2,.9,1.4),(6.05,6.95,0,2.15)])
    if room in ('bath','sewing') and axis=='x' and line in (4.56,4.7): holes.append((7.79,8.21,1.27,1.83))
    return holes
def structure():
    for room,r in R.items():
        x,y,X,Y=r['rect'];z=r['z'];h=r['h']
        walls=Batch('st_'+room+'_walls')
        for axis,line,s,a,b in edges(room):
            thick=.25 if line in (.25,6.95,9.95) or room=='basement' else .07
            u,v=sorted((0,-s*thick))
            holes=openings(room,axis,line)
            with walls.at(orient(axis,line,z)):
                for i,j,k,l in rectangles(a,b,0,h,holes):
                    strips(walls,room,axis,line,s,a,i,j,k,l,u,v)
                if room=='sewing' and line==4.56:
                    walls.box(room,7.79,0,1.27,8.21,.016,1.83)
                if room=='basement' and line==5.1:
                    walls.box('basement',6.05,.20,0,6.95,.45,h)
                    walls.box('basement',5.8,.25,0,6.05,.45,h)
                    walls.box('basement',6.95,0,0,7.20,.45,h)
                    walls.box('black',1.15,1.42,.83,2.25,1.46,1.52)
                    for x0,x1 in [(1.15,1.2),(2.2,2.25)]:walls.box('basement',x0,.25,.84,x1,1.42,1.5)
                    for z0,z1 in [(.84,.9),(1.4,1.5)]:walls.box('basement',1.2,.25,z0,2.2,1.42,z1)
        walls.finish()
        slab=Batch('st_'+room+'_slab')
        floor_holes={'landing':[(6,6.95,1.7,5.45)],'hall':[(6.05,6.95,2.3,5.30)]}.get(room,[])
        ceil_holes={'hall':[(6,6.95,1.7,5.45)],'basement':[(6.05,6.95,2.3,5.30)]}.get(room,[])
        fm={'basement':'concrete','mudroom':'vinyl','kitchen':'vinyl','bath':'tiled'}.get(room,'oak')
        for a,b,c,d in rectangles(x,X,y,Y,floor_holes):
            slab.box('black' if fm=='oak' else fm,a,c,z-.15,b,d,z-.012 if fm=='oak' and not draft else z)
            if fm=='oak' and draft: slab.box('oak',a,c,z,b,d,z+.0001)
        if room=='basement':
            # The return under the stair extends past the main foundation.
            slab.box('concrete',6.05,5.1,z-.15,6.95,5.3,z)
        if fm=='oak' and not draft: boards(room,x,y,X,Y,z,floor_holes)
        for a,b,c,d in rectangles(x,X,y,Y,ceil_holes):
            slab.box(('skim' if z>2 else 'plaster') if room!='basement' else 'basement',a,c,z+h,b,d,z+h+.15)
        slab.finish()
        if not draft: trims(room)
    # Junctions and rim joists. Keep the floor cutbacks true at both flights.
    core=Batch('st_hall_blocking')
    for z,h,ys in [(0,2.65,[(5.1,5.24),(6.6,6.74)]),(2.95,2.5,[(5.1,5.24),(6.6,6.74),(1.56,1.7)])]:
        for a,b in ys:
            core.box('plaster',4.56 if a==5.1 else 4.63,a,z,4.63 if a==5.1 else 4.7,b,z+h)
        for a,b in [(0,.25),(9.95,10.2)]:
            for i,j in [(0,.25),(4.56,4.7),(6.95,7.2)]:core.box('plaster',i,a,z,j,b,z+h)
        core.box('plaster',0,5.10,z,.25,5.24,z+h)
        core.box('plaster',6.95,6.6,z,7.2,6.74,z+h)
    core.box('landing',6.95,1.56,2.95,7.2,1.7,5.45)
    for z in (-.30,2.65,5.45):
        for a,b,c,d in [(0,0,7.2,.25),(0,9.95,7.2,10.2),(0,.25,.25,9.95),(6.95,.25,7.2,9.95)]:
            if z==2.65 and a==6.95:
                core.box('hall',a,b,z,c,1.70,z+.3)
                core.box('hall',a,1.70,z,c,5.45,z+.3)
                core.box('hall',a,5.45,z,c,d,z+.3)
            else:core.box('plaster',a,b,z,c,d,z+.3)
        core.box('plaster',4.56,.25,z,4.7,9.95,z+.3)
        core.box('plaster',.25,5.1,z,4.56,5.24,z+.3)
        core.box('plaster',4.7,6.60,z,6.95,6.74,z+.3)
    for a,b in [(0,.25),(6.95,7.20)]:
        core.box('basement',a,0,-2.45,b,.25,-.30)
        if a==0:core.box('basement',a,5.1,-2.45,b,5.35,-.30)
    core.box('plaster',4.7,1.56,2.8,6.95,1.7,2.95)
    core.box('plaster',4.7,1.56,5.45,6.95,1.7,5.60)
    # End of basement is against earth, except at the stair.
    core.box('basement',.25,5.1,-.30,6.05,6.74,-.15)
    core.box('basement',6.05,5.3,-.30,6.95,6.74,-.15)
    core.box('basement',.25,6.74,-.30,6.95,9.95,-.15)
    core.finish()

def casing(g,a,b,bot,h,u,v,iswin=False,reverse=None,far_sign=0):
    m='cream'
    for i,j in [(a,a+.016),(b-.016,b)]:g.box(m,i,u,bot,j,v,h)
    g.box(m,a+.016,u,h-.016,b-.016,v,h)
    if iswin:g.box(m,a+.016,u,bot,b-.016,v,bot+.02)
    body=g
    for s,w in [(-1,u),(1,v)]:
        g=reverse if s==far_sign else body
        lo,hi=sorted((w-s*.002,w+s*.019))
        for x in [a-.080,b-.009]:
            g.box(m,x,lo,bot,x+.089,hi,h-.008)
        g.box(m,a-.080,lo,h-.008,b+.080,hi,h+.081,grain='x')
        if iswin:
            lo,hi=sorted((w,w+s*.066))
            g.box(m,a-.108,lo,bot-.032,b+.108,hi,bot+.021)
        if not draft:casing_finish(g,a,b,bot,h,w,s,iswin)

def doors():
    for d in P['doors']:
        ident=d['id']; axis=d['axis'];a,b=d['span'];u,v=d['at'];w=(u+v)/2;z=R[d['a']]['z'];h=d['top']
        coord=orient(axis,w,z)
        g=Batch('st_'+d['a']+'_jamb_'+ident,bevel=.0016)
        with g.at(coord):
            # Keep the other room's casing in its own light map. Otherwise
            # the web exporter sees the face as an exterior wall and cuts it.
            side=1 if ident in ('back','mudroom','bath') else -1
            if d['b'] in R and ident!='basement':
                side=1 if R[d['b']]['rect'][0 if axis=='x' else 1]>w else -1
            far=localbatch(g,'st_'+d['b']+'_door_trim_'+ident,coord.inverted()@g.pivot,g.bevel)
            casing(g,a,b,0,h,u-w,v-w,reverse=far,far_sign=side)
            far.finish()
            g.box('black',a-.004,u-w-.009,-.019,b+.004,v-w+.009,-.001)
            g.box('oak',a+.014,u-w-.003,-.002,b-.014,v-w+.003,.0035,grain='x')
            if 'hinge' in d:
                hinge=d['hinge'][0]
                swing=-1 if ident in ('nana','kitchen','sewing','back') else 1
                doorstop(g,a,b,swing,h,hinge)
                if not draft:jamb_detail(g,d,a,b,h,hinge,swing)
        g.finish()
        if 'hinge' not in d:continue
        pivot=coord@Vector((hinge,0,0))
        leaf=Batch('dy_'+ident,pivot,.00122)
        left=a+.019;right=b-.019;top=h-.020
        knob=(b-.091) if hinge==a else (a+.091)
        with leaf.at(coord):
            if draft:
                mid=(left+right)/2
                for x,X in [(left,left+.10),(right-.10,right)]:leaf.box('cream',x,-.020,.015,X,.020,top)
                for bot,head in [(.015,.185),(.90,1.04),(top-.115,top)]:leaf.box('cream',left+.10,-.020,bot,right-.10,.020,head)
                for bot,head in [(.185,.90),(1.04,top-.115)]:leaf.box('obscure' if bot>1 and ident in ('front','back','bath') else 'cream',left+.10,-.012,bot,right-.10,.012,head)
                leaf.rod('brass',(knob,-.065,.954),(knob,.065,.954),.011)
                for s in (-1,1):leaf.rod('brass',(knob,s*.05,.954),(knob,s*.09,.954),.028)
            else:door_detail(leaf,d,left,right,top,knob,swing)
        obj=leaf.finish()
        if not draft:
            join_hardware(leaf,obj)
            if ident in ("front","bath"):
                sys.path.insert(0,str(HERE))
                import panefit
                panefit.fit(obj)
            for child_id in ['dy_'+ident+'_knob']+(['dy_bolt_basement'] if ident=='basement' else []):
                child=bpy.data.objects[child_id]
                child.parent=obj
                child.matrix_parent_inverse=Matrix.Translation(-pivot)
        obj['house_swing_sign']=swing*(1 if hinge==a else -1)*(1 if axis=='y' else -1)
        obj['house_knob_world']=list(coord@Vector((knob,0,.954)))

def windows():
    for d in P['windows']:
        name=d['id'];a,b=d['span'];u,v=d['at'];h=d['top'];l=d['bottom'];w=(u+v)/2;z=R[d['room']]['z']
        s=1 if u==0 else -1
        coord=orient(d['axis'],w,z)
        g=Batch('st_'+d['room']+'_window_'+name,bevel=.0012)
        with g.at(coord):
            casing(g,a,b,l,h,u-w,v-w,True)
            pair='pair' in d['kind'] or b-a>1.25
            mid=(a+b)/2
            if pair:g.box('cream',mid-.029,-.088,l+.02,mid+.029,.088,h-.016)
            spans=[(a+.018,mid-.03),(mid+.03,b-.018)] if pair else [(a+.018,b-.018)]
            for i,(x,X) in enumerate(spans):
                m=(l+h)/2
                ranges=[(l+.021,m+.015),(m-.015,h-.017)] if name!='base_w' else [(l+.021,h-.017)]
                for j,(bottom,top) in enumerate(ranges):
                    y=(.022 if j==0 else -.023)*s
                    key=name+('_east' if i else '')+('_upper' if j else '')
                    sash=Batch('dy_'+key,coord@Vector((x,y,bottom)),.001)
                    with sash.at(coord):
                        for k in (x,X-.044):sash.box('cream',k,y-.02,bottom,k+.044,y+.02,top)
                        for f in (bottom,top-.046):sash.box('cream',x+.044,y-.02,f,X-.044,y+.02,f+.046)
                        sash.box('obscure' if name=='bath_n' else 'glass',x+.044,y-.0017,bottom+.046,X-.044,y+.0017,top-.046)
                        if not draft:window_detail(sash,d,x,X,y,s,bottom,top,j)
                    ob=sash.finish()
                    if key=='nana_s':ob['kind']='slide';ob['axis']='z';ob['open']=.45
            if not draft:sash_channels(g,d,a,b,s,l,h,spans)
        g.finish()
def stairs():
    main,base=P['stairs']
    g=Batch('st_hall_main_stair',bevel=.0017)
    for flight in [main,base]:
        x,X=flight['x'];n=flight['risers'];t=flight['going'];r=(flight['z1']-flight['z0'])/n
        A=flight['y_bottom'];B=flight['y_top'];H=flight['z1']
        assert abs(B-A-(n-1)*t)<1e-6
        ismain=flight['id']=='main'
        if not ismain:
            g.finish()
            g=Batch('st_basement_steps',bevel=.0018)
        for i in range(n):
            y=A+i*t;z=flight['z0']+r*(i+1)
            if ismain:g.box('cream',x,y,z-r,X,y+.02,z-.034)
            if i<n-1:
                if ismain and not draft:tread(g,i,x,X,y,z,t)
                else:g.box('oak' if ismain else 'hem',x,y-.023,z-.034,X,y+t,z,grain='x',shift=(.09*i,.34*i))
            elif ismain:g.box('oak',x,y-.023,z-.034,X,y,z)
        for xx in (x+.015,X-.065):
            g.sweep('rail' if ismain else 'hem',(xx,A,flight['z0']),(0,1,0),(0,0,1),(1,0,0),[(0,-.15),(B-A,H-flight['z0']-r-.15),(B-A,H-flight['z0']-.06),(0,r-.06)],.05)
        if not ismain:break
        # The solid cheek of the stairwell separates the two flights.
        g.sweep('hall',(5.986,A,0),(0,1,0),(0,0,1),(1,0,0),[(0,0),(B-A,0),(B-A,2.65),(B-A-.32,2.65),(0,r-.028)],.064)
        g.sweep('plaster',(6.05,A,0),(0,1,0),(0,0,1),(1,0,0),[(0,-.106),(B-A,2.95-r-.106),(B-A,2.95-r-.042),(0,-.042)],.90)
        g.box('hall',5.986,B,0,6.05,5.59,2.65)
        g.box('hall',6.8,B,0,6.95,5.59,2.65)
        g.box('hall',6.05,B,2.,6.8,5.59,2.65)
        if draft:
            for i in range(n):
                y=A+t*i;z=(i+1)*r
                g.rod('rail',(6.04,y,z),(6.04,y,z+.90),.022)
            g.rod('rail',(6.04,A,r+.9),(6.04,B,3.85),.042)
        else:stair_finish(A,B,r,t,n)
    g.finish()
def shell():
    reset()
    structure()
    doors()
    windows()
    stairs()
    if not draft:services();evidence()
    save('shell')

if __name__=='__main__':
    for lib in ('finish','hardware','rooms','second','cellar','porchroom','winter'):
        path=HERE/(lib+'.py')
        if path.exists():exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'))
    for target in [k for k in argv if k in ('shell','basement','mudroom','outside')] or ['shell']:
        globals()[target]()
