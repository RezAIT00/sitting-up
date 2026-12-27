"""blender -b --factory-startup --python check.py -- <room>   Plain words about what is wrong."""
import bpy, sys, json, re, os, math, numpy as np
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]; R=sys.argv[sys.argv.index('--')+1]; P=json.loads((ROOT/'plan.json').read_text(encoding='utf-8-sig')); f=ROOT/f'blender/publish/{R}.blend'
bad=[];warn=[]
if not f.exists(): print('[check] no file',f); sys.exit(1)
bpy.ops.wm.open_mainfile(filepath=str(f)); objs=[o for o in bpy.data.objects if o.name in bpy.context.scene.objects]; tris=0; mats=set(); area_px=[]
OKSHEET=('_thin','_decal','_cut','_glass','_shade','_sheet','_frost','_plastic'); r=P['rooms'].get(R)
for o in objs:
    n=o.name; pre=n[:3]
    if o.type in('CAMERA','LIGHT','ARMATURE','CURVE','FONT','CURVES'): bad.append(f'{n}: {o.type.lower()} does not belong in the file' if o.type in('CAMERA','LIGHT') else f'{n}: is a {o.type.lower()}, turn it into a mesh'); continue
    if o.type=='EMPTY':
        if pre!='sp_' and not o.children: warn.append(f'{n}: empty without sp_ name')
        continue
    if o.type!='MESH': continue
    if pre not in('st_','dy_','ac_','mi_','la_','co_'): bad.append(f'{n}: name must start with st_ dy_ ac_ mi_ la_ co_ sp_')
    if re.search(r'\.\d{3}$',n): warn.append(f'{n}: number at the end, two things with one name?')
    if pre=='la_' and not re.match(r'la_(lamps|tv|candle|furnace|fridge|machine)_\w+',n): bad.append(f'{n}: lamps are called la_<layer>_<n>, layers lamps tv candle furnace fridge')
    s=o.matrix_world.to_scale()
    if max(abs(x-1) for x in s)>1e-3: bad.append(f'{n}: scale {tuple(round(x,3) for x in s)} is not applied')
    if any(m.type not in('WEIGHTED_NORMAL',) for m in o.modifiers): bad.append(f'{n}: modifier {[m.type for m in o.modifiers]} is not applied')
    if pre in('co_','mi_'): continue
    me=o.data; me.calc_loop_triangles(); t=len(me.loop_triangles); tris+=t
    if not t: bad.append(f'{n}: empty mesh'); continue
    ms=[s.material for s in o.material_slots]
    if not ms or None in ms: bad.append(f'{n}: slot without material')
    mats|={m for m in ms if m}
    if 'UVMap' not in me.uv_layers and any(m and any(x.type=='TEX_IMAGE' for x in m.node_tree.nodes) for m in ms): bad.append(f"{n}: no UV map called 'UVMap'")
    c=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',c); c=c.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]
    tv=np.empty(t*3,'i4'); me.loop_triangles.foreach_get('vertices',tv); tv=tv.reshape(-1,3); a=c[tv]; N=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); A=np.linalg.norm(N,axis=1)/2
    if not np.isfinite(c).all(): bad.append(f'{n}: broken points'); continue
    mid=c.mean(0); vol=float((np.einsum('ij,ij->i',a[:,0]-mid,N)).sum()/6); e=np.sort(tv[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1); _,cnt=np.unique(e,axis=0,return_counts=True); openp=(cnt==1).mean()
    soft=all(m and m.name.lower().endswith(OKSHEET) for m in ms)
    if openp==0 and vol<-1e-7 and pre!='la_': bad.append(f'{n}: inside out (normals point inwards)')
    if pre in('st_','dy_') and not soft and openp>.02 and (c.max(0)-c.min(0)).min()<1e-4: bad.append(f'{n}: sheet without thickness, light goes through it from behind. Give it thickness, or end the material name in _thin/_decal/_cut')
    if r and R!='shell' and pre!='la_':
        x0,y0,x1,y1=r['rect']; lo,hi=c.min(0),c.max(0); d=max(x0-lo[0],hi[0]-x1,y0-lo[1],hi[1]-y1,r['z']-lo[2],hi[2]-r['z']-r['h'] if R not in('hall','landing') else -1)
        if d>.3: bad.append(f'{n}: reaches {d:.2f} m out of the room')
    if A.sum()>4 and pre=='st_' and not any(m and m.get('macro') for m in ms): warn.append(f"{n}: {A.sum():.0f} m2 without a 'macro' map")
    if 'UVMap' in me.uv_layers and pre!='la_':
        u=np.empty(len(me.loops)*2,'f4'); me.uv_layers['UVMap'].uv.foreach_get('vector',u); tl=np.empty(t*3,'i4'); me.loop_triangles.foreach_get('loops',tl); q=u.reshape(-1,2)[tl].reshape(-1,3,2); ua=np.abs(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))/2; mi=np.empty(t,'i4'); me.loop_triangles.foreach_get('material_index',mi)
        for i,m in enumerate(ms):
            im=next((x.image for x in m.node_tree.nodes if x.type=='TEX_IMAGE' and x.outputs[0].is_linked and x.outputs[0].links[0].to_socket.name=='Base Color'),None) if m and m.node_tree else None; k=mi==i
            if im and im.size[0] and A[k].sum()>.02:
                d=math.sqrt(max(ua[k].sum(),1e-12)*im.size[0]*im.size[1]/A[k].sum())
                if d<500: warn.append(f'{n}: {m.name} has only {d:.0f} pixels per metre')
for m in mats:
    if not m.node_tree: bad.append(f'material {m.name}: no nodes'); continue
    b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if not b: bad.append(f'material {m.name}: no Principled BSDF'); continue
    proc=[x.type for x in m.node_tree.nodes if x.type.startswith('TEX_') and x.type!='TEX_IMAGE' or x.type in('VALTORGB','BUMP','GROUP','MAPPING')]
    if proc: bad.append(f'material {m.name}: nodes {sorted(set(proc))} do not survive, bake them into pictures')
    for x in m.node_tree.nodes:
        if x.type=='TEX_IMAGE' and x.image:
            p=bpy.path.abspath(x.image.filepath); w,h=x.image.size
            if not os.path.exists(p): bad.append(f'material {m.name}: picture not found {p}')
            elif max(w,h)>4096: bad.append(f'material {m.name}: {os.path.basename(p)} is {w}x{h}, limit 4096')
            elif (w&(w-1)) or (h&(h-1)): warn.append(f'material {m.name}: {os.path.basename(p)} is {w}x{h}, I bring it to powers of two')
    if not b.inputs['Base Color'].is_linked:
        c=b.inputs['Base Color'].default_value
        if max(c[:3])>.85: warn.append(f'material {m.name}: brighter than any real paint ({max(c[:3]):.2f})')
        if not m.name.lower().endswith(('_glass','_plastic','_frost')): warn.append(f'material {m.name}: plain colour, no picture')
if tris>600000: bad.append(f'{tris} triangles, limit 600000')
for x in bad[:60]: print('[check] WRONG ',x)
for x in warn[:40]: print('[check] better',x)
print(f'[check] {R}: {len(objs)} objects, {tris} triangles, {len(mats)} materials, {len(bad)} wrong, {len(warn)} could be better'); sys.stdout.flush(); sys.exit(1 if bad else 0)
