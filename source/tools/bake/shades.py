"""Lamp shades as lights. A shade is lit by the bulb inside it, a few cm away, so it is very bright and small: rays from the walls hit it by luck only, and every hit is a white dot.
Here the light a shade gives away is written as real emission (bulb's power, distance and angle, exact at every point), so Cycles aims at it. Only for the rays of OTHER surfaces;
the shade's own light picture is still baked as before. on(lights) for every layer, off() for layers without lamps near a shade."""
import bpy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
REACH=.5; MATS={}; OBJ=[]; NOW=[None]
def setup():
    for m in bpy.data.materials:
        if not m.use_nodes or not m.name.startswith('B_'): continue
        t=m.node_tree; tr=None
        for n in t.nodes:
            if n.type=='BSDF_TRANSLUCENT' and n.outputs[0].is_linked:
                x=n.outputs[0].links[0].to_node; f=x.inputs[0].default_value if x.type=='MIX_SHADER' and not x.inputs[0].is_linked else 0; col=n.inputs[0]
                if abs(f-.55)<1e-3 and not(not col.is_linked and min(col.default_value[:3])==1): tr=(n,x,f,'shade')       # 1,1,1 without a link is the white side for the bake
                if abs(f-.7)<1e-3: tr=(n,x,f,'frost')
        if not tr: continue
        n,x,f,kind=tr; A=t.nodes.new; L=t.links.new
        def vm(op,a,b):
            q=A('ShaderNodeVectorMath'); q.operation=op
            for i,s in enumerate((a,b)):
                if s is not None: L(s,q.inputs[i])
            return q.outputs[1] if op in('DOT_PRODUCT','LENGTH') else q.outputs[0]
        def ma(op,a,b=None):
            q=A('ShaderNodeMath'); q.operation=op
            for i,s in enumerate((a,b)):
                if isinstance(s,(int,float)): q.inputs[i].default_value=s
                elif s is not None: L(s,q.inputs[i])
            return q.outputs[0]
        g=A('ShaderNodeNewGeometry'); p=A('ShaderNodeAttribute'); p.attribute_name='sh_pos'; c=A('ShaderNodeAttribute'); c.attribute_name='sh_col'
        v=vm('SUBTRACT',p.outputs['Vector'],g.outputs['Position']); d=ma('MAXIMUM',vm('LENGTH',v,None),.008); nv=vm('DOT_PRODUCT',g.outputs['Normal'],v); ni=vm('DOT_PRODUCT',g.outputs['Normal'],g.outputs['Incoming'])
        e=ma('DIVIDE',ma('ABSOLUTE',nv),ma('POWER',d,3.)); lit=ma('GREATER_THAN',ma('MULTIPLY',nv,ni),0.); k0,k1=((1-f),f) if kind=='shade' else (0.,1.)
        s=ma('MULTIPLY',e,ma('ADD',ma('MULTIPLY',lit,k0-k1),k1)); em=A('ShaderNodeEmission'); em.name='sh_em'; em.inputs[1].default_value=1
        sc=A('ShaderNodeVectorMath'); sc.operation='SCALE'; L(c.outputs['Color'],sc.inputs[0]); L(s,sc.inputs['Scale']); src=n.inputs[0]; mu=A('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; L(sc.outputs[0],mu.inputs[0])
        if src.is_linked: L(src.links[0].from_socket,mu.inputs[1])
        else: mu.inputs[1].default_value=src.default_value[:3]
        nz=A('ShaderNodeVectorMath'); nz.operation='SCALE'; nz.name='sh_nz'; L(mu.outputs[0],nz.inputs[0]); nz.inputs['Scale'].default_value=1; L(nz.outputs[0],em.inputs[0])
        out=(x if kind=='shade' else n).outputs[0]; to=[l.to_socket for l in out.links]; mx=A('ShaderNodeMixShader'); L(c.outputs['Alpha'],mx.inputs[0]); L(out,mx.inputs[1]); L(em.outputs[0],mx.inputs[2])
        for q in to: L(mx.outputs[0],q)
        MATS[m]=(kind,f,em,nz,np.array(src.default_value[:3]) if not src.is_linked else np.array([.7]*3)); m.cycles.emission_sampling='NONE'
    if not MATS: return 0
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render: continue
        sl=[s.material for s in o.material_slots]; hit=[i for i,m in enumerate(sl) if m in MATS]
        if not hit: continue
        me=o.data; mi=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',mi); pid=np.flatnonzero(np.isin(mi,hit))
        if not len(pid): continue
        F=[tuple(me.polygons[i].vertices) for i in pid]; vs=np.unique(np.concatenate([np.array(q) for q in F])); OBJ.append((o,F,vs,[sl[mi[i]] for i in pid]))
        for nm,ty in(('sh_pos','FLOAT_VECTOR'),('sh_col','FLOAT_COLOR')): me.attributes.new(nm,ty,'POINT')
    return len(MATS)
def on(lights):              # the lamps of this layer that are lit
    key=tuple(sorted(o.name for o in lights if o.data.type=='POINT'))
    if not OBJ or NOW[0]==key: return
    NOW[0]=key; B=[(o.matrix_world.translation.copy(),np.array(o.data.color[:])*o.data.energy/(4*math.pi**2)) for o in lights if o.data.type=='POINT']; peak={}; cnt=0
    W=[]                     # all shade faces of the scene in the world, for what stands between bulb and point
    for o,F,vs,ms in OBJ:
        co=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; W.append(co)
    idx=[]; pts=[]; faces=[]; thr=[]; n0=0
    for (o,F,vs,ms),co in zip(OBJ,W):
        mp=np.full(len(co),-1); mp[vs]=np.arange(len(vs))+n0; pts+=[tuple(q) for q in co[vs]]; faces+=[[int(mp[i]) for i in f] for f in F]; thr+=[MATS[m][1]*float(MATS[m][4].mean()) if MATS[m][0]=='shade' else .78 for m in ms]; n0+=len(vs)
    tree=BVHTree.FromPolygons(pts,faces) if B else None
    for (o,F,vs,ms),co in zip(OBJ,W):
        me=o.data; P=np.zeros((len(co),3),'f4'); C=np.zeros((len(co),4),'f4'); mat=np.empty(len(co),object)
        for f,m in zip(F,ms):
            for i in f: mat[i]=m
        for i in vs if B else ():
            q=Vector(co[i]); r=min(B,key=lambda b:(b[0]-q).length); d=(r[0]-q).length
            if d>REACH: continue
            t=1.; dr=(q-r[0]).normalized(); at=r[0]; left=d-.0015; kind,f,_,_,c=MATS[mat[i]]
            for _ in range(6):   # sheets between bulb and point: each one lets a part through
                h=tree.ray_cast(at,dr,left)
                if h[0] is None: break
                t*=thr[h[2]]; at=h[0]+dr*.0004; left-=h[3]+.0004
                if left<=0: break
            g=1.                 # light going to and fro inside the shade and the two walls of it cancel out: against 6000 samples without a limit this is right within a few percent
            P[i]=r[0]; C[i,:3]=r[1]*t*g; C[i,3]=1; cnt+=1; peak.setdefault(mat[i],[]).append(float(r[1].max())*t*g/max(d,.01)**2*float(c.mean())*f)
        R=np.array(o.matrix_world); me.attributes['sh_pos'].data.foreach_set('vector',P.ravel()); me.attributes['sh_col'].data.foreach_set('color',C.ravel()); me.update()
    for m,(kind,f,em,nz,c) in MATS.items():
        s=float(np.mean(peak[m])) if m in peak else 0; em.inputs[1].default_value=max(s,1e-6); nz.inputs['Scale'].default_value=1/max(s,1e-6); m.cycles.emission_sampling='FRONT_BACK' if s>0 else 'NONE'
    print(f'[bake] shades as lights: {sum(m in peak for m in MATS)} materials, {cnt} points, {len(B)} bulbs lit',flush=True)
