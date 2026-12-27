"""Blender stage 1 (no rendering): publish files -> work/<room>/{raw.glb, spec.json, bake.blend, tasks.json}
blender -b --factory-startup --python prep.py -- <room> <atlas size> <quality>"""
import bpy, sys, os, json, math, time, subprocess, re
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; sys.path.insert(0,str(HERE))
argv=sys.argv[sys.argv.index('--')+1:]; ROOM=argv[0]; SIZE=int(argv[1]); QUAL=argv[2]
VERSION=4   # raise it when the result changes: every room is then prepared again
PUB=Path(__import__('os').environ.get('SIT_PUB') or ROOT/'blender/publish'); TEST=ROOT/'blender/light/test'; WORK=Path(__import__('os').environ.get('SIT_WORK') or ROOT/'blender/light/work')/ROOM; WORK.mkdir(parents=True,exist_ok=True)
PLAN=json.loads((ROOT/'plan.json').read_text(encoding='utf-8-sig')); CFG=json.loads((ROOT/'blender/light/lights.json').read_text(encoding='utf-8'))
T0=time.time(); log=lambda *a: print(f'[prep {time.time()-T0:5.1f}s]',*a,flush=True)
KINDS=('glass','frost','shade','thin','sheet','plastic','wet','decal','cut')
RC=dict(CFG['rooms'].get(ROOM,{})); rooms=PLAN['rooms']; rooms['outside']=dict(floor='ground',rect=[-48,-45,48,45],z=-1.2,h=16)      # the yard is a room too
if ROOM in rooms:
    r=rooms[ROOM]; x0,y0,x1,y1=r['rect']; BOX=((x0,y0,r['z']),(x1,y1,r['z']+r['h']))
else: BOX=tuple(map(tuple,RC['box']))
DOORS={d['id']:d for d in PLAN['doors']} if ROOM in rooms else {}
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.context.preferences.filepaths.save_version=0

# ---------------------------------------------------------------- load
def load(path,src):
    if not path.exists(): return []
    with bpy.data.libraries.load(str(path),link=False) as (a,b): b.objects=list(a.objects); names=list(a.objects)
    out=[]
    for o,n in zip(b.objects,names):
        if o is None: continue
        o['_n']=n; o['_src']=src; sc.collection.objects.link(o); out.append(o)
    return out
near=set()
if ROOM in rooms:
    for d in DOORS.values():
        if ROOM in (d['a'],d['b']): near|={d['a'],d['b']}
    if ROOM in('hall','landing'): near|={'hall','landing'}
    near-={ROOM,'outside'}; near|=set(RC.get('near',[]))
    if ROOM=='outside': near=set()
    objs=load(PUB/'shell.blend','shell')+load(PUB/f'{ROOM}.blend',ROOM)
    for n in sorted(near): objs+=load(PUB/f'{n}.blend',n)
    if ROOM!='outside': objs+=load(PUB/'outside.blend','outside')
else: objs=load(TEST/f'{ROOM}.blend',ROOM)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for m in bpy.data.materials:
    if '_n' not in m: m['_n']=re.sub(r'\.\d{3}$','',m.name)
log(len(objs),'objects from',ROOM,'+ shell, outside,',sorted(near))

# ---------------------------------------------------------------- materials -> plain description
def spec(m):
    s=dict(name=m['_n'],color=[.6,.6,.6],rough=.6,metal=0.,col=None,rgh=None,met=None,nrm=None,normalScale=1.,macro=None,alpha=1.,trans=0.,kind='opaque',tex_alpha=False)
    for k in KINDS:
        if s['name'].lower().endswith('_'+k): s['kind']=k
    if not m.use_nodes: s['color']=list(m.diffuse_color[:3]); return s
    b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not b: return s
    def img(sock):
        if not sock.is_linked: return None
        n=sock.links[0].from_node
        if n.type=='NORMAL_MAP': s['normalScale']=n.inputs[0].default_value; return img(n.inputs[1])
        while n.type not in('TEX_IMAGE',):
            l=[i.links[0].from_node for i in n.inputs if i.is_linked]
            if not l: return None
            n=l[0]
        if not (n.image and n.image.filepath): return None
        p=bpy.path.abspath(n.image.filepath,library=n.image.library)
        if not Path(p).exists(): p=str((ROOT/'blender/publish'/__import__('os').path.relpath(p,PUB)).resolve())      # the frozen copies lie in another folder: pictures are looked for from where the file was published
        return p
    I=b.inputs
    s['col']=img(I['Base Color']); s['rgh']=img(I['Roughness']); s['met']=img(I['Metallic']); s['nrm']=img(I['Normal'])
    s['color']=list(I['Base Color'].default_value[:3]); s['rough']=I['Roughness'].default_value; s['metal']=I['Metallic'].default_value
    s['alpha']=I['Alpha'].default_value; s['tex_alpha']=I['Alpha'].is_linked; s['trans']=I['Transmission Weight'].default_value
    if m.get('macro'): s['macro']=m['macro']
    if s['kind']=='opaque':
        if s['tex_alpha']: s['kind']='cut'
        elif s['trans']>.3 or s['alpha']<.95 or 'glass' in s['name'].lower(): s['kind']='frost' if s['rough']>.35 or 'obscure' in s['name'] else 'glass'
    return s
SPEC={}
def sp(m):
    if m is None: return None
    k=m.name
    if k not in SPEC: SPEC[k]=spec(m); SPEC[k]['key']=k
    return k

# ---------------------------------------------------------------- meshes -> arrays
def byarea(d):               # wallpaper: every strip has a 9 mm lap at its edge, and its slope was spread over the whole 53 cm by smooth shading (up to 2 deg, bright and dark stripes in grazing light). Large faces now count by their size
    q=d['p'][d['t']].astype('f8'); g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); A=np.linalg.norm(g,axis=1); f=g/np.maximum(A,1e-20)[:,None]; n=d['n'].astype('f8').copy(); v=d['t'].reshape(-1); F=np.repeat(f,3,0); G=np.repeat(g,3,0)
    dv=(n*F).sum(1); smooth=(dv<.999999)&(dv>.9); flat=~smooth
    cand=dv>.9; key=np.round(n*200).astype('i8'); _,grp=np.unique(np.c_[v,key],axis=0,return_inverse=True); grp=grp.reshape(-1)      # corners of one vertex that share a normal belong together
    S=np.zeros((grp.max()+1,3)); np.add.at(S,grp[cand],G[cand]); m=S[grp]; l=np.linalg.norm(m,axis=1); ok=smooth&(l>1e-14); n[ok]=m[ok]/l[ok,None]
    log(d['name'],'wallpaper normals by size:',int(ok.sum()),'corners, largest turn',round(float(np.degrees(np.arccos(np.clip((n*d['n']).sum(1),-1,1))).max()),2),'deg'); return n.astype('f4')
def grab(o):
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); nt=len(me.loop_triangles)
    if not nt: e.to_mesh_clear(); return None
    V=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',V)
    tl=np.empty(nt*3,'i4'); me.loop_triangles.foreach_get('loops',tl); tv=np.empty(nt*3,'i4'); me.loop_triangles.foreach_get('vertices',tv)
    mi=np.empty(nt,'i4'); me.loop_triangles.foreach_get('material_index',mi)
    cn=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)[tl]
    def uv(i):
        a=np.empty(len(me.loops)*2,'f4'); me.uv_layers[i].uv.foreach_get('vector',a); return a.reshape(-1,2)[tl]
    names=[u.name for u in me.uv_layers]; first='UVMap' if 'UVMap' in names else next((n for n in names if n!='macro'),None)
    d=dict(p=V.reshape(-1,3),t=tv.reshape(-1,3),n=cn,uv=uv(first) if first else np.zeros((nt*3,2),'f4'),mac=uv('macro') if 'macro' in names else None,
           m=[sp(s.material) for s in o.material_slots] or [None],mi=mi,M=np.array(o.matrix_world,'f8'),o=o,name=o['_n'])
    d['mi']=np.minimum(d['mi'],len(d['m'])-1); e.to_mesh_clear()
    if o['_src']=='shell' and re.match(r'st_[a-z]+_walls',o['_n']): d['n']=byarea(d)
    q=d['p'][d['t']]; ar=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1); good=(ar>1e-10)&np.isfinite(ar)      # needles without area help nobody
    if not good.all(): d=pick(d,good)
    return d if len(d['t']) else None
def world(d):
    M=d['M']; p=d['p']@M[:3,:3].T+M[:3,3]; N=np.linalg.inv(M[:3,:3]).T; n=d['n']@N.T; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    t=d['t']; 
    if np.linalg.det(M[:3,:3])<0: t=t[:,::-1]
    return p.astype('f4'),n.astype('f4'),t
def pick(d,f):   # keep some triangles
    k=np.repeat(f,3); return {**d,'t':d['t'][f],'n':d['n'][k],'uv':d['uv'][k],'mac':None if d['mac'] is None else d['mac'][k],'mi':d['mi'][f]}
def rootdoor(o):
    while o:
        if o.get('_n','')[3:] in DOORS and o['_n'].startswith('dy_') and o['_src']=='shell': return o
        o=o.parent
def roomof(name,c):
    m=re.match(r'(?:st|dy|ac|co|sp|mi)_([a-z]+)',name)
    if m and m[1] in rooms: return m[1]
    for k,r in rooms.items():
        a=r['rect']
        if a[0]-.15<=c[0]<=a[2]+.15 and a[1]-.15<=c[1]<=a[3]+.15 and r['z']-.2<=c[2]<=r['z']+r['h']+.25: return k
    return 'outside'
T=[]; O=[]; EXTRA=[]; LA=[]
for o in objs:
    n=o['_n']; pre=n[:3]
    if o.type=='EMPTY' or (o.type=='MESH' and pre=='co_'):
        if ROOM not in rooms or o['_src']==ROOM or roomof(n,o.matrix_world.translation)==ROOM and o['_src']=='shell': EXTRA.append(o)
        continue
    if o.type!='MESH': continue
    d=grab(o)
    if d is None: continue
    c=(d['p'].min(0)+d['p'].max(0))/2; c=(d['M'][:3,:3]@c+d['M'][:3,3]); src=o['_src']; d['src']=src; d['kind']=pre[:2]; d['c']=c
    if pre=='la_': d['room']=src if src in rooms or ROOM not in rooms else roomof(n,c); LA.append(d); continue
    dr=rootdoor(o) if DOORS else None
    if dr:                                   # twins: every half of a door belongs to the room it looks into
        D=DOORS[dr['_n'][3:]]; ax=0 if D['axis']=='x' else 1; mid=sum(D['at'])/2; p,_,t=world(d); side=p[t].mean(1)[:,ax]>mid
        lo_is_a=rooms[D['a']]['rect'][ax]<mid and D['id']!='basement'      # behind the basement door the hall lies north
        for who,f in ((D['a'],~side if lo_is_a else side),(D['b'],side if lo_is_a else ~side)):
            if not f.any(): continue
            h=pick(d,f); h['door']=D['id']; h['root']=dr
            (T if who==ROOM else O).append(h)
        continue
    mine=(src==ROOM) or (src=='shell' and roomof(n,c)==ROOM)
    (T if mine else O).append(d)
# faces that look away from the room (outside of the walls, top of the ceiling) only cast shadow
lo_,hi_=np.array(BOX[0]),np.array(BOX[1]); T2=[]; dropped=0
SIGHT=[(lo_,hi_)]              # open spaces somebody can look from: the room, and the stair shaft that reaches through two floors
if ROOM in('hall','landing'): SIGHT.append((np.array([5.85,1.5,0.]),np.array([7.,5.8,5.45])))
if ROOM=='basement': SIGHT.append((np.array([5.95,2.1,-2.45]),np.array([7.,5.8,2.3])))
for d in T:
    if d['kind']!='st' or RC.get('keep_all'): T2.append(d); continue
    p,n,t=world(d); c=p[t].mean(1); e=p[t]; fn=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
    away=np.ones(len(t),bool)
    for l_,h_ in SIGHT: off=c-np.clip(c,l_-.01,h_+.01); L_=np.linalg.norm(off,axis=1); away&=(L_>1e-4)&((off*fn).sum(1)>.3*L_)       # hidden only if it is hidden from every open space
    if away.any(): h=pick(d,away); O.append(h); dropped+=int(away.sum())
    if (~away).any(): T2.append(pick(d,~away))
T=T2
log('hidden faces',dropped,'target',len(T),'other',len(O),'lamps',len(LA),'triangles',sum(len(d['t']) for d in T))

# ---------------------------------------------------------------- lightmap coordinates
LMT=[d for d in T if d['kind'] in('st','dy','ac') and not d['o'].get('wanders')]
def density(d):
    p=world(d)[0]; s=float(np.linalg.norm(p.max(0)-p.min(0))); f=1. if s>1.5 else 1.2 if s>.7 else 1.5 if s>.25 else 1.8
    f*=d['o'].get('lm_density',1.); return f*RC.get('density',{}).get(d['name'],1.)
arr={'n':len(LMT)}
for i,d in enumerate(LMT): p,_,t=world(d); arr[f'p{i}']=p; arr[f't{i}']=t; arr[f'd{i}']=density(d)
np.savez(WORK/'uv_in.npz',**arr)
r=subprocess.run([str(HERE/'venv/Scripts/python.exe'),os.environ.get('SIT_ATLAS') or str(HERE/'uvatlas.py'),str(WORK/'uv_in.npz'),str(WORK/'uv_out.npz'),str(SIZE),'2']+([str(ROOT/f'blender/light/hidden/{ROOM}.npz')] if QUAL=='final' and (ROOT/f'blender/light/hidden/{ROOM}.npz').exists() else []),capture_output=True,text=True)
print(r.stdout,r.stderr[-1500:],flush=True); assert r.returncode==0
z=np.load(WORK/'uv_out.npz'); TPM=float(z['tpm'])
for i,d in enumerate(LMT):
    u=z[f'uv{i}']; d['lm']=u[:, :] if np.linalg.det(d['M'][:3,:3])>0 else u.reshape(-1,3,2)[:,::-1].reshape(-1,2)
log('lightmap uv done')

# ---------------------------------------------------------------- build meshes
def mesh(name,parts,mats,local=False):
    P=[];TR=[];N=[];U=[];L=[];MA=[];MI=[];off=0; hasmac=any(d['mac'] is not None for d in parts); idx={}
    for d in parts:
        if local: p,n,t=d['p'],d['n'],d['t']
        else: p,n,t=world(d)
        flip=(not local) and np.linalg.det(d['M'][:3,:3])<0
        g=(lambda a: a.reshape(-1,3,a.shape[1])[:,::-1].reshape(-1,a.shape[1])) if flip else (lambda a:a)
        P.append(p); TR.append(t+off); off+=len(p); N.append(g(n)); U.append(g(d['uv'])); L.append(g(d['lm']) if 'lm' in d else np.zeros_like(d['uv'])); MA.append(g(d['mac']) if d['mac'] is not None else np.full_like(d['uv'],.5))
        lut=np.array([idx.setdefault(k,len(idx)) for k in d['m']]); MI.append(lut[d['mi']])
    P,TR,N,U,L,MA,MI=map(np.concatenate,(P,TR,N,U,L,MA,MI))
    used,inv=np.unique(TR.reshape(-1),return_inverse=True); P=P[used]; TR=inv.reshape(-1,3)
    me=bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype('f4').ravel())
    me.loops.add(len(TR)*3); me.loops.foreach_set('vertex_index',TR.astype('i4').ravel()); me.polygons.add(len(TR)); me.polygons.foreach_set('loop_start',np.arange(0,len(TR)*3,3,dtype='i4'))
    me.polygons.foreach_set('material_index',MI.astype('i4')); 
    for nm,a in [('UVMap',U),('lightmap',L)]+([('macro',MA)] if hasmac else []): me.uv_layers.new(name=nm,do_init=False).uv.foreach_set('vector',a.astype('f4').ravel())
    for k in idx: me.materials.append(mats(k))
    me.update(); me.validate(); 
    if len(me.loops)==len(N): me.normals_split_custom_set(N.astype('f4'))
    return me
for o in objs: o.name='src_'+o.name
# ---- web
web=bpy.data.collections.new('WEB'); sc.collection.children.link(web); WM={}
def wm(k):
    if k not in WM:
        nm=SPEC[k]['name'] if k else 'none'
        for k2,m2 in WM.items():             # same material brought in by two files
            if (SPEC[k2]['name'] if k2 else 'none')==nm: WM[k]=m2; return m2
        old=bpy.data.materials.get(nm)
        if old: old.name='src_'+nm
        WM[k]=bpy.data.materials.new(nm); WM[k].name=nm; WM[k]['key']=k or ''
    return WM[k]
def add(name,data,M=None,props=None,parent=None):
    o=bpy.data.objects.new(name,data); web.objects.link(o); o.name=name
    if M is not None: o.matrix_world=M
    for k,v in (props or {}).items():
        if not k.startswith('_') and isinstance(v,(int,float,str)): o[k]=v
    return o
W={}
stat=[d for d in T if d['kind']=='st']
isd=lambda d: any(k and SPEC[k]['kind']=='decal' for k in d['m'])
opaque=[d for d in stat if not isd(d)]; dec=[d for d in stat if isd(d)]
if opaque: add('st_'+ROOM,mesh('st_'+ROOM,opaque,wm))
if dec: add('st_'+ROOM+'_decals',mesh('st_'+ROOM+'_decals',dec,wm))
for d in T+[l for l in LA if l['room']==ROOM]:
    if d['kind']=='st': continue
    o=d['o']; w=add(d['name'],mesh(d['name'],[d],wm,True),o.matrix_world,dict(o.items())); w['lm']=int('lm' in d); W[o.name]=w
for o in EXTRA:
    if o.type=='EMPTY': W[o.name]=add(o['_n'],None,o.matrix_world,dict(o.items()))
    else: W[o.name]=add(o['_n'],o.data,o.matrix_world,dict(o.items()))
bpy.context.view_layer.update()
for k,w in W.items():
    p=bpy.data.objects[k].parent
    if p and p.name in W: m=w.matrix_world.copy(); w.parent=W[p.name]; w.matrix_parent_inverse=Matrix(); w.matrix_basis=W[p.name].matrix_world.inverted()@m
for o in sc.collection.all_objects: o.select_set(False)
for o in web.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(WORK/'raw.glb'),export_format='GLB',use_selection=True,export_materials='EXPORT',export_extras=True,export_yup=True,export_apply=False,export_normals=True,export_tangents=False,export_texcoords=True,export_animations=False,export_skins=False,export_morph=False,export_cameras=False,export_lights=False)
used={k for k in WM if k}
log('web export',round((WORK/'raw.glb').stat().st_size/1e6,1),'MB')

# ---------------------------------------------------------------- bake scene
for o in web.objects: o.name='web_'+o.name
g=bpy.data.node_groups.new('SIT_MODE','ShaderNodeTree')
for nm,t in (('N','NodeSocketVector'),('bf','NodeSocketFloat')): g.interface.new_socket(nm,in_out='OUTPUT',socket_type=t)
nn=g.nodes.new; lk=g.links.new; geo=nn('ShaderNodeNewGeometry'); d3=nn('ShaderNodeCombineXYZ'); d3.name='tilt'; d3.inputs[2].default_value=1; bf=nn('ShaderNodeValue'); bf.name='bf'; bf.outputs[0].default_value=0
def vm(op,a,b=None,s=None):
    n=nn('ShaderNodeVectorMath'); n.operation=op; lk(a,n.inputs[0])
    if b is not None: lk(b,n.inputs[1])
    if s is not None: lk(s,n.inputs['Scale'])
    return n.outputs[1] if op=='DOT_PRODUCT' else n.outputs[0]
N=geo.outputs['Normal']; sx=nn('ShaderNodeSeparateXYZ'); lk(N,sx.inputs[0]); ab=nn('ShaderNodeMath'); ab.operation='ABSOLUTE'; lk(sx.outputs[2],ab.inputs[0]); gt=nn('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.9; lk(ab.outputs[0],gt.inputs[0])
mx=nn('ShaderNodeMix'); mx.data_type='VECTOR'; lk(gt.outputs[0],mx.inputs[0]); mx.inputs[4].default_value=(0,0,1); mx.inputs[5].default_value=(1,0,0)
Tn=vm('NORMALIZE',vm('CROSS_PRODUCT',mx.outputs[1],N)); Bn=vm('CROSS_PRODUCT',N,Tn); se=nn('ShaderNodeSeparateXYZ'); lk(d3.outputs[0],se.inputs[0])
res=vm('NORMALIZE',vm('ADD',vm('ADD',vm('SCALE',Tn,s=se.outputs[0]),vm('SCALE',Bn,s=se.outputs[1])),vm('SCALE',N,s=se.outputs[2])))
go=nn('NodeGroupOutput'); lk(res,go.inputs['N']); lk(bf.outputs[0],go.inputs['bf'])
target=bpy.data.images.new('BAKE',8,8,float_buffer=True,alpha=True); BM={}
def bm(k):
    if k in BM: return BM[k]
    s=SPEC.get(k) or dict(name='none',color=[.5]*3,rough=.7,metal=0,col=None,rgh=None,met=None,nrm=None,macro=None,alpha=1,kind='opaque',tex_alpha=False,normalScale=1)
    m=BM[k]=bpy.data.materials.new('B_'+s['name']); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); A=t.nodes.new; Lk=t.links.new
    def tex(p,color,uv='UVMap'):
        if not p or not os.path.exists(p): return None
        n=A('ShaderNodeTexImage'); n.image=bpy.data.images.load(p,check_existing=True); n.image.colorspace_settings.name='sRGB' if color else 'Non-Color'; u=A('ShaderNodeUVMap'); u.uv_map=uv; Lk(u.outputs[0],n.inputs[0]); return n
    def mixs(a,b,f):
        n=A('ShaderNodeMixShader'); Lk(a,n.inputs[1]); Lk(b,n.inputs[2])
        if isinstance(f,(int,float)): n.inputs[0].default_value=f
        else: Lk(f,n.inputs[0])
        return n.outputs[0]
    kind=s['kind']; c=tex(s['col'],True); mac=tex(s['macro'],True,'macro')
    def colour(sock):
        src=c.outputs[0] if c else None
        if mac:
            q=A('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.inputs[0].default_value=1; q.clamp_result=False
            if src: Lk(src,q.inputs[6])
            else: q.inputs[6].default_value=(*s['color'],1)
            z2=A('ShaderNodeVectorMath'); z2.operation='SCALE'; z2.inputs['Scale'].default_value=1/.2140; Lk(mac.outputs[0],z2.inputs[0]); Lk(z2.outputs[0],q.inputs[7]); src=q.outputs[2]
        if src: Lk(src,sock)
        else: sock.default_value=(*s['color'],1)
    lp=A('ShaderNodeLightPath'); mode=A('ShaderNodeGroup'); mode.node_tree=g
    # what other light sees
    b=A('ShaderNodeBsdfPrincipled'); colour(b.inputs['Base Color']); b.inputs['Roughness'].default_value=s['rough']; b.inputs['Metallic'].default_value=s['metal']
    for key,so in (('rgh','Roughness'),('met','Metallic')):
        n=tex(s[key],False)
        if n: Lk(n.outputs[0],b.inputs[so])
    real=b.outputs[0]; pn=tex(s['nrm'],False)
    if pn: nm=A('ShaderNodeNormalMap'); nm.uv_map='UVMap'; nm.inputs[0].default_value=s['normalScale']; Lk(pn.outputs[0],nm.inputs[1]); Lk(nm.outputs[0],b.inputs['Normal'])
    white=A('ShaderNodeBsdfDiffuse'); white.inputs[0].default_value=(1,1,1,1); Lk(mode.outputs['N'],white.inputs['Normal']); cam=white.outputs[0]; solid=True
    if kind in('shade','thin','sheet'):
        f={'shade':.55,'thin':.45,'sheet':.3}[kind]; tr=A('ShaderNodeBsdfTranslucent'); colour(tr.inputs[0]); real=mixs(real,tr.outputs[0],f)
        wt=A('ShaderNodeBsdfTranslucent'); wt.inputs[0].default_value=(1,1,1,1); cam=mixs(cam,wt.outputs[0],f); solid=False
    if kind in('glass','plastic','wet','frost') and kind!='wet':
        tp=A('ShaderNodeBsdfTransparent'); tp.inputs[0].default_value={'glass':(.9,.92,.91,1),'plastic':(.88,.88,.86,1),'frost':(.94,.95,.95,1)}[kind]
        gl=A('ShaderNodeBsdfAnisotropic'); gl.inputs['Roughness'].default_value=.05; fr=A('ShaderNodeFresnel'); fr.inputs[0].default_value=1.45; mm=A('ShaderNodeMath'); mm.operation='MULTIPLY'; iv=A('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; Lk(lp.outputs['Is Shadow Ray'],iv.inputs[1]); Lk(fr.outputs[0],mm.inputs[0]); Lk(iv.outputs[0],mm.inputs[1])
        real=mixs(tp.outputs[0],gl.outputs[0],mm.outputs[0]); solid=False
        # milk glass lets the sky straight through here: a soft sky looks the same behind it. With two scattering faces 5 % of the light arrived in the bathroom, and the noise of the rest became clouds on the curtain
    if kind in('cut','decal') :
        tp=A('ShaderNodeBsdfTransparent'); solid=False; real=mixs(tp.outputs[0],real,c.outputs[1] if c and s['tex_alpha'] else float(s['alpha']))
    if solid:                                   # back sides glow in the "am I inside something?" pass
        em=A('ShaderNodeEmission'); ge=A('ShaderNodeNewGeometry'); Lk(ge.outputs['Backfacing'],em.inputs[1]); real=mixs(real,em.outputs[0],mode.outputs['bf'])
    else: tb=A('ShaderNodeBsdfTransparent'); real=mixs(real,tb.outputs[0],mode.outputs['bf'])
    o=A('ShaderNodeOutputMaterial'); Lk(mixs(real,cam,lp.outputs['Is Camera Ray']),o.inputs[0])
    # truth picture: material without the white switch
    o2=A('ShaderNodeOutputMaterial'); o2.name='TRUTH'; Lk(real,o2.inputs[0]); o2.is_active_output=False; o.name='BAKEOUT'; o.is_active_output=True
    im=A('ShaderNodeTexImage'); im.name='BAKE'; im.image=target; t.nodes.active=im; im.select=True
    return m
bk=bpy.data.collections.new('BAKE'); sc.collection.children.link(bk)
def addb(name,me,M=None):
    o=bpy.data.objects.new(name,me); bk.objects.link(o)
    if M is not None: o.matrix_world=M
    return o
def isdecal(d): return any(k and SPEC[k]['kind']=='decal' for k in d['m'])
plain=[d for d in LMT if 'door' not in d]
a=[d for d in plain if not isdecal(d)]; b=[d for d in plain if isdecal(d)]
tg=[]
if a: tg.append(addb('T_static',mesh('T_static',a,bm)))
if b:
    o=addb('T_decal',mesh('T_decal',b,bm)); tg.append(o)
    for v in ('diffuse','glossy','transmission','shadow','volume_scatter'): setattr(o,'visible_'+v,False)
hinge={}
def doorobj(lst,prefix):
    by={}
    for d in lst:
        if 'door' in d: by.setdefault(d['door'],[]).append(d)
    for did,ds in by.items():
        R0=ds[0]['root'].matrix_world.copy(); inv=np.array(R0.inverted()); 
        L=[{**d,'M':inv@d['M']} for d in ds]; o=addb(prefix+did,mesh(prefix+did,L,bm),R0); hinge[did]=R0
        if prefix=='T_door_': tg.append(o)
doorobj(LMT,'T_door_'); doorobj(O,'O_door_')
oth=[d for d in O if 'door' not in d and d['kind'] in('st','dy','ac') and not d['o'].get('wanders')]
out=[d for d in oth if d['src']=='outside']; inn=[d for d in oth if d['src']!='outside']
if inn: addb('O_house',mesh('O_house',inn,bm))
if out: addb('O_outside',mesh('O_outside',out,bm))
mir=[d for d in T+O if d['kind']=='mi']
if mir:
    o=addb('O_mirrors',mesh('O_mirrors',mir,bm)); mm=bpy.data.materials.new('B_mirror'); mm.use_nodes=True; p=mm.node_tree.nodes['Principled BSDF']; p.inputs['Metallic'].default_value=1; p.inputs['Roughness'].default_value=.02; p.inputs['Base Color'].default_value=(.82,.83,.82,1)
    for i in range(len(o.data.materials)): o.data.materials[i]=mm
# ---- probes
lo=np.array(BOX[0])+.12; hi=np.array(BOX[1])-.12; st=RC.get('probe_step',.42); PN=np.maximum(2,np.round((hi-lo)/st).astype(int)+1); PAX=[np.linspace(lo[i],hi[i],PN[i]) for i in range(3)]
G=np.array([(x,y,z) for z in PAX[2] for y in PAX[1] for x in PAX[0]]); K=len(G); dirs=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float)
W_=6*int(PN[0]); H_=int(PN[1]*PN[2]); V=[];UVs=[]
u_=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*.0005
for i,p in enumerate(G):
    row,colm=divmod(i,int(PN[0]))
    for f,dv in enumerate(dirs):
        a1=np.roll(np.abs(dv),1); b1=np.cross(dv,a1); 
        for (s1,s2),(uu,vv) in zip(u_,((0,0),(1,0),(1,1),(0,1))): V.append(p+dv*.0005+a1*s1+b1*s2); UVs.append(((colm*6+f+uu)/W_,(row+vv)/H_))
me=bpy.data.meshes.new('T_probes'); me.from_pydata([tuple(v) for v in V],[],[tuple(range(i,i+4)) for i in range(0,len(V),4)]); me.uv_layers.new(name='lightmap').uv.foreach_set('vector',np.array(UVs,'f4').ravel()); me.materials.append(bm(None)); po=addb('T_probes',me)
for v in ('diffuse','glossy','transmission','shadow','volume_scatter'): setattr(po,'visible_'+v,False)
# ---- lights
def hexrgb(c): return c
LD={}
def lightobj(name,kind,loc,cfg,rot=None,size=None):
    LD[name]=[kind,[round(float(x),4) for x in loc],{k:v for k,v in cfg.items() if k!='glow'},[round(float(x),4) for x in (rot or [])],[round(float(x),4) for x in (size or [])]]
    L=bpy.data.lights.new(name,{'point':'POINT','flame':'POINT','area':'AREA','tube':'AREA','spot':'SPOT','sun':'SUN'}[kind]); L.energy=cfg['power']; L.color=cfg['color']; L.use_nodes=False
    if kind in('point','flame','spot'): L.shadow_soft_size=cfg.get('radius',.03)
    if kind=='spot': L.spot_size=math.radians(cfg.get('angle',70)); L.spot_blend=cfg.get('blend',.5)
    if kind in('area','tube'): L.shape='RECTANGLE'; L.size,L.size_y=size or cfg.get('size',(.3,.3))
    if kind=='sun': L.angle=math.radians(cfg.get('angle',1))
    if 'spread' in cfg: L.spread=math.radians(cfg['spread'])
    o=bpy.data.objects.new(name,L); bk.objects.link(o); o.location=loc
    if rot is not None: o.rotation_mode='QUATERNION'; o.rotation_quaternion=rot
    for v in ('camera','glossy'): setattr(o,'visible_'+v,v!='camera' and kind!='sun')
    return o
webl=[]; have={}
DEF=CFG['layers']
for d in LA:
    m=re.match(r'la_([a-z]+)_(\w+)',d['name']); 
    if not m or m[1] not in DEF: continue
    ly,no=m[1],m[2]; key=f"{d['room']}.{ly}.{no}"; c={**DEF[ly],**CFG['lamps'].get(f"{d['room']}.{ly}",{}),**CFG['lamps'].get(key,{})}
    if c.get('off'): continue
    p,_,_=world(d); s=p.max(0)-p.min(0); loc=Vector(c.get('pos',d['c'])); rot=None; size=None
    if c['type'] in('area','tube'):
        dv=Vector(c['dir']); rot=dv.to_track_quat('-Z','Y'); size=c.get('size') or sorted(s)[1:][::-1]; loc=loc+dv*c.get('push',.02)
        if c['type']=='tube' and s[2]>max(s[0],s[1]): size=size[::-1]
    o=lightobj('L_'+key,c['type'],loc,c,rot,size); have.setdefault((d['room'],ly),[]).append(o.name)
    if d['room']==ROOM: webl.append(dict(id=d['name'],layer=ly,pos=list(loc),color=list(c['color']),power=c['power'],type=c['type'],size=list(map(float,s))))
for key,c in CFG['lamps'].items():                       # lamps without a model yet
    q=key.split('.')
    if len(q)==3 and 'pos' in c and 'L_'+key not in bpy.data.objects and not c.get('off') and (q[0]==ROOM or q[0] in near):
        c={**DEF[q[1]],**CFG['lamps'].get('.'.join(q[:2]),{}),**c}; rot=Vector(c['dir']).to_track_quat('-Z','Y') if 'dir' in c else None
        o=lightobj('L_'+key,c['type'],c['pos'],c,rot,c.get('size')); have.setdefault((q[0],q[1]),[]).append(o.name)
        if q[0]==ROOM: webl.append(dict(id=key,layer=q[1],pos=list(c['pos']),color=list(c['color']),power=c['power'],type=c['type']))
# film lamps of one room, here and not in lights.json, so that no other room is baked again. The basement has no window: cold light falls down its open stairs, the second colour beside the fire
FILM={'basement':{'night':[dict(type='area',pos=[6.42,5.2,1.7],size=[.3,.3],dir=[0,-2.9,-4.1],color=[.6,.8,1.],power=8)]}}
sky={}
for ly,c in CFG['outside'].items():
    if ROOM not in rooms and ly not in RC.get('layers',[]): continue
    if 'rooms' in c and ROOM not in c['rooms']: continue
    names=[]
    for i,l in enumerate(c.get('lights',[])+FILM.get(ROOM,{}).get(ly,[])):
        l={'color':(1,1,1),**l}
        if ROOM not in l.pop('rooms',[ROOM]): continue
        rot=Vector(l['dir']).to_track_quat('-Z','Y') if 'dir' in l else None; names.append(lightobj(f'L_{ly}.{i}',l['type'],l.get('pos',(0,0,20)),l,rot,l.get('size')).name)
    sky[ly]=dict(lights=names,world=c.get('world'))
# windows: portals so that the sky is found through them
wr={ROOM}|({'landing','hall'} if ROOM in('hall','landing') else set())|({'living'} if ROOM=='hall' else set())
for w in PLAN['windows'] if ROOM in rooms else RC.get('windows',[]):
    if (w['room'] not in wr and ROOM in rooms) or ROOM=='outside': continue
    a=sum(w['at'])/2; s=w['span']; c=(s[0]+s[1])/2; z_=(w['bottom']+w['top'])/2+(rooms[w['room']]['z'] if ROOM in rooms else 0); wd=s[1]-s[0]; ht=w['top']-w['bottom']
    far=w['at'][0]<1 if ROOM in rooms else w['at'][0]<.5*(BOX[0][0]+BOX[1][0]); sg=1 if far else -1; edge=w['at'][0] if far else w['at'][1]
    loc=(edge-.02*sg,c,z_) if w['axis']=='x' else (c,edge-.02*sg,z_); dv=Vector((sg,0,0) if w['axis']=='x' else (0,sg,0))
    L=bpy.data.lights.new('portal_'+w['id'],'AREA'); L.shape='RECTANGLE'; L.size=wd+.1; L.size_y=ht+.1; L.cycles.is_portal=True; o=bpy.data.objects.new(L.name,L); bk.objects.link(o); o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=dv.to_track_quat('-Z','Y')
sc.world=bpy.data.worlds.new('W'); sc.world.use_nodes=True; wt=sc.world.node_tree; wt.nodes.clear(); wo=wt.nodes.new('ShaderNodeOutputWorld'); bg=wt.nodes.new('ShaderNodeBackground'); wt.links.new(bg.outputs[0],wo.inputs[0])
tc=wt.nodes.new('ShaderNodeTexCoord'); sz=wt.nodes.new('ShaderNodeSeparateXYZ'); wt.links.new(tc.outputs['Generated'],sz.inputs[0]); rp=wt.nodes.new('ShaderNodeValToRGB'); rp.name='ramp'; mp=wt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-.2; mp.inputs[2].default_value=1; wt.links.new(sz.outputs[2],mp.inputs[0]); wt.links.new(mp.outputs[0],rp.inputs[0]); wt.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0
# ---- which layers this room gets
tasks=[]; info={}
def task(id,lights,world=None,doors=None,weight=1.,**i): tasks.append(dict(id=id,lights=lights,world=world,doors=doors or {},weight=weight)); info[id]=i
closed=dict(CFG.get('open_doors',{}))
for (rm,ly),ls in sorted(have.items()):
    if rm==ROOM: task(ly,ls,doors=closed,mains=DEF[ly].get('mains',False),src=f'{rm}.{ly}')
if ROOM in ('hall','landing'):                            # one space over the stairs: light goes up and down without a door
    ot='landing' if ROOM=='hall' else 'hall'
    if (ot,'lamps') in have: task('via_stairs',have[(ot,'lamps')],doors=closed,mains=True,src=f'{ot}.lamps')
for did,D in DOORS.items():
    if ROOM not in(D['a'],D['b']): continue
    ot=D['b'] if D['a']==ROOM else D['a']
    for (rm,ly),ls in sorted(have.items()):
        if rm!=ot or ly not in('lamps','tv','candle','furnace'): continue
        nm='via_'+did+('' if ly=='lamps' else '_'+ly)
        task(nm,ls,doors={**closed,did:90},weight=.6,mains=DEF[ly].get('mains',False),src=f'{ot}.{ly}',door=did if 'swing' in D else None)
for ly,s in sky.items():
    if RC.get('layers') and ly not in RC['layers']: continue
    task(ly,s['lights'],s['world'],doors=closed,mains=False)
tasks[:]=[t for t in tasks if t['id'] not in RC.get('drop',[])]
if len(tasks)>10:                                      # the browser adds up ten at most
    weak=[t for t in tasks if t['id'].startswith('via_')][10-len(tasks):]; log('more than 10 layers, dropped',[t['id'] for t in weak]); tasks[:]=[t for t in tasks if t not in weak]
info={t['id']:info[t['id']] for t in tasks}
# door turning
turn={}
for did,R0 in hinge.items():
    D=DOORS[did]
    if 'hinge' not in D: continue
    ax=0 if D['axis']=='x' else 1; mid=sum(D['at'])/2; h=D['hinge'][0]; c=sum(D['span'])/2; hv=Vector((mid,h,0)) if ax==0 else Vector((h,mid,0)); leaf=Vector((0,c-h,0)) if ax==0 else Vector((c-h,0,0))
    sw=D['swing'].lower(); want=None
    for nm,r in rooms.items():
        if nm in sw.replace("nana's room",'nana').replace('sewing room','sewing').replace('bathroom','bath'): want=(sum(r['rect'][ax::2])/2)>mid
    if 'north' in sw: want=True
    turn[did]=1 if ((Matrix.Rotation(math.pi/2,3,'Z')@leaf)[ax]>0)==want else -1
json.dump(dict(room=ROOM,size=SIZE,quality=QUAL,tpm=TPM,box=BOX,targets=[o.name for o in tg],tasks=tasks,info=info,lights=webl,turn=turn,rest={k:[list(r) for r in v] for k,v in hinge.items()},
    probes=dict(n=[int(i) for i in PN],min=[float(a[0]) for a in PAX],max=[float(a[-1]) for a in PAX],w=W_,h=H_),triangles=int(sum(len(d['t']) for d in T)),
    texel_area=None),open(WORK/'tasks.json','w'),indent=1)
json.dump(dict(materials={SPEC[k]['name']:SPEC[k] for k in used},all={k:v for k,v in SPEC.items()}),open(WORK/'spec.json','w'),indent=1)
for o in list(objs)+list(web.objects): bpy.data.objects.remove(o,do_unlink=True)
for _ in range(3): bpy.ops.outliner.orphans_purge(do_recursive=True)
target=bpy.data.images.get('BAKE')
sc.render.engine='CYCLES'; NOB=__import__('os').environ.get('SIT_LIGHT')=='1'       # only for the game, no bake: the big scene file is not needed
if not NOB: bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'bake.blend'),compress=False,relative_remap=False)          # absolute: this folder is moved from work/fin to work before the final bake
import hashlib
def hsh(ds,full):
    h=hashlib.sha1()
    for d in sorted(ds,key=lambda d:(d['name'],len(d['t']),d.get('door',''))):
        h.update(d['name'].encode()); h.update(np.round(d['p'],4).tobytes()); h.update(np.round(d['M'],4).tobytes()); h.update(d['t'].tobytes())
        if full: h.update(np.round(d['uv'],3).tobytes())
        for k in d['m']:
            if k: h.update(json.dumps({x:y for x,y in SPEC[k].items() if x!='key'},sort_keys=True).encode())
    return h.hexdigest()[:16]
(WORK/'geo.hash').write_text(hsh(T,False)+hsh([d for d in O if d['src']!='outside' and d['kind'] in('st','dy','ac','mi')],False)+hashlib.sha1(json.dumps([RC,SIZE,VERSION],sort_keys=True).encode()).hexdigest()[:16]+'-'+hashlib.sha1(b''.join(z[f'uv{i}'].tobytes() for i in range(len(LMT)))).hexdigest()[:12])      # the layout of the map belongs to it: same shape with another layout is NOT the same
json.dump({t['id']:hashlib.sha1(json.dumps([{k:v for k,v in t.items() if k!='weight'},{n:LD.get(n) for n in t['lights']}],sort_keys=True).encode()).hexdigest()[:12] for t in tasks},open(WORK/'layers.json','w'),indent=1)      # a changed light only throws away the pictures of its own layer
log('bake.blend',0 if NOB else round((WORK/'bake.blend').stat().st_size/1e6,1),'MB; layers',[t['id'] for t in tasks])
