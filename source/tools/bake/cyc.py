"""Blender stage 2: bakes open jobs of one room until the time is up. Every finished image is a file, so it can stop at any time.
blender -b --factory-startup work/<room>/bake.blend --python cyc.py -- <room> <quality> <seconds> <GPU|CPU>"""
import bpy, sys, json, time, math, os
import numpy as np
from pathlib import Path
from mathutils import Matrix
T0=time.time(); HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
argv=sys.argv[sys.argv.index('--')+1:]; ROOM,QUAL,SECS,DEV=argv[0],argv[1],float(argv[2]),argv[3]
WORK=Path(os.environ.get('SIT_BASE') or ROOT/'blender/light/work')/ROOM; J=json.loads((WORK/'tasks.json').read_text()); OUT=Path(os.environ.get('SIT_OUT') or WORK/('b_'+QUAL)); OUT.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(HERE)); import jobs as JB
if QUAL[:4]=='test': J['size']=int(os.environ.get('SIT_TEST','1024'))
Q=JB.setting(QUAL,J['size'])
SX=float(os.environ.get('SIT_SPPX','1')); Q['spp']=max(1,round(Q['spp']*SX)); Q['dir']=max(1,round(Q['dir']*SX))      # dress rehearsal: SIT_BASE = another work folder, SIT_SPPX = share of the samples
sc=bpy.context.scene; cy=sc.cycles; sc.render.engine='CYCLES'
if DEV=='GPU':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=d.type=='OPTIX'
    cy.device='GPU'
else: cy.device='CPU'
PIC=[i for i in bpy.data.images if i.source=='FILE' and not i.packed_file and i.users]; LOST=[i.filepath for i in PIC if not os.path.exists(bpy.path.abspath(i.filepath))]
if len(LOST)>max(3,.15*len(PIC)): sys.exit(f'FATAL Error: {len(LOST)} of {len(PIC)} pictures not found, e.g. {LOST[0]}: without them every wall is a pink mirror and the light grows without end')
sc.render.use_simplify=True; cy.texture_limit_render=Q['tex']; cy.use_adaptive_sampling=False; cy.use_denoising=False; cy.caustics_reflective=False; cy.caustics_refractive=False
cy.max_bounces=Q['bounces']; cy.diffuse_bounces=Q['bounces']; cy.glossy_bounces=3; cy.transmission_bounces=4; cy.transparent_max_bounces=12; cy.sample_clamp_indirect=6; cy.sample_clamp_direct=0; cy.blur_glossy=1; cy.use_light_tree=True; cy.seed=3
sc.render.use_persistent_data=True; sc.render.bake.margin=0; sc.render.bake.use_clear=True; sc.render.bake.target='IMAGE_TEXTURES'
g=bpy.data.node_groups['SIT_MODE']; tilt=g.nodes['tilt']; bf=g.nodes['bf'].outputs[0]; ramp=sc.world.node_tree.nodes['ramp'].color_ramp; bg=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
lights=[o for o in bpy.data.objects if o.type=='LIGHT' and not o.name.startswith('portal')]; portals=[o for o in bpy.data.objects if o.name.startswith('portal')]
img=bpy.data.images['BAKE']; TH=math.radians(40)
GN=json.loads((ROOT/'blender/light/gains.json').read_text())
def three():                   # all three tilted normals in one picture: the red part of the white surface looks along the first, green the second, blue the third
    nn=g.nodes.new; lk=g.links.new; se=tilt.outputs[0].links[0].to_node; src=[next(i for i in se.outputs[k].links[0].to_node.inputs if i.type=='VECTOR' and i.is_linked).links[0].from_socket for k in range(3)]; go=next(n for n in g.nodes if n.type=='GROUP_OUTPUT')
    rgb=nn('ShaderNodeValue'); rgb.name='rgb'; g.interface.new_socket('rgb',in_out='OUTPUT',socket_type='NodeSocketFloat'); lk(rgb.outputs[0],go.inputs['rgb'])
    for d in(1,2,3):
        p=None
        for s,f in zip(src,(math.sin(TH)*math.cos(2.0944*(d-1)),math.sin(TH)*math.sin(2.0944*(d-1)),math.cos(TH))):
            m=nn('ShaderNodeVectorMath'); m.operation='SCALE'; lk(s,m.inputs[0]); m.inputs['Scale'].default_value=f; q=m.outputs[0]
            if p: a=nn('ShaderNodeVectorMath'); a.operation='ADD'; lk(p,a.inputs[0]); lk(q,a.inputs[1]); q=a.outputs[0]
            p=q
        a=nn('ShaderNodeVectorMath'); a.operation='NORMALIZE'; lk(p,a.inputs[0]); g.interface.new_socket(f'N{d}',in_out='OUTPUT',socket_type='NodeSocketVector'); lk(a.outputs[0],go.inputs[f'N{d}'])
    c=0
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t=m.node_tree; gr=next((n for n in t.nodes if n.type=='GROUP' and n.node_tree==g),None)
        if not gr: continue
        for w in [n for n in t.nodes if n.type=='BSDF_DIFFUSE' and n.inputs['Normal'].is_linked and n.inputs['Normal'].links[0].from_node==gr]:
            to=[l.to_socket for l in w.outputs[0].links]; s=None
            for d in(1,2,3):
                b=t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(d==1,d==2,d==3,1); t.links.new(gr.outputs[f'N{d}'],b.inputs['Normal']); q=b.outputs[0]
                if s: a=t.nodes.new('ShaderNodeAddShader'); t.links.new(s,a.inputs[0]); t.links.new(q,a.inputs[1]); q=a.outputs[0]
                s=q
            x=t.nodes.new('ShaderNodeMixShader'); t.links.new(gr.outputs['rgb'],x.inputs[0]); t.links.new(w.outputs[0],x.inputs[1]); t.links.new(s,x.inputs[2]); c+=1
            for k in to: t.links.new(x.outputs[0],k)
    print(f'[bake] three directions in one picture, {c} materials',flush=True); return rgb.outputs[0]
RGB=None
def gain(i): return float(np.max(GN.get(ROOM+':'+i,GN.get(J['info'].get(i,{}).get('src',i),1))))
def world(w):
    if not w: bg.inputs[1].default_value=0; return
    while len(ramp.elements)>1: ramp.elements.remove(ramp.elements[-1])
    ramp.elements[0].position=w[0][0]; ramp.elements[0].color=(*w[0][1],1)
    for p,c in w[1:]: e=ramp.elements.new(p); e.color=(*c,1)
    bg.inputs[1].default_value=1
LEAF={}; CO0=None
def join_leaves():            # every bake call builds the whole scene again (2 s), and each target is a call of its own: so the door leaves move into T_static
    global CO0
    nm=[n for n in J['targets'] if n.startswith('T_door_') and n[7:] in J['rest']]
    if not nm or 'T_static' not in J['targets']: return
    S=bpy.data.objects['T_static']; doors({}); bpy.context.view_layer.update(); assert all(abs(S.matrix_world[i][j]-(i==j))<1e-6 for i in range(4) for j in range(4)),'T_static is not at the origin'
    for i,n in enumerate(nm):
        o=bpy.data.objects[n]; o.data=o.data.copy() if o.data.users>1 else o.data; t=o.data.attributes.new('leaf','INT','POINT'); t.data.foreach_set('value',np.full(len(o.data.vertices),i+1,'i4'))
        for q in(o,S):
            c=q.data.attributes.get('custom_normal'); assert c is None or c.data_type=='INT16_2D',c.data_type      # normals stored relative to the faces turn with them
        assert (o.visible_shadow,o.visible_diffuse,o.visible_glossy,o.hide_render)==(S.visible_shadow,S.visible_diffuse,S.visible_glossy,S.hide_render),n
    S.data.attributes.new('leaf','INT','POINT'); nf=len(S.data.polygons)+sum(len(bpy.data.objects[n].data.polygons) for n in nm)
    for o in bpy.context.view_layer.objects: o.select_set(o.name in nm or o is S)
    bpy.context.view_layer.objects.active=S; bpy.ops.object.join(); me=S.data; assert len(me.polygons)==nf
    v=np.empty(len(me.vertices),'i4'); me.attributes['leaf'].data.foreach_get('value',v); CO0=np.empty(len(v)*3,'f4'); me.vertices.foreach_get('co',CO0); CO0=CO0.reshape(-1,3).astype('f8')
    for i,n in enumerate(nm): LEAF[n[7:]]=(np.flatnonzero(v==i+1),Matrix(J['rest'][n[7:]])); assert len(LEAF[n[7:]][0])
    J['targets']=[n for n in J['targets'] if n not in nm]; print(f"[bake] {len(nm)} door leaves joined, {len(J['targets'])} targets",flush=True)
def doors(st):
    for k,m in J['rest'].items():
        a=st.get(k,0)*J['turn'].get(k,1); M=Matrix(m)@Matrix.Rotation(math.radians(a),4,'Z')
        for pre in('T_door_','O_door_'):
            o=bpy.data.objects.get(pre+k)
            if o: o.matrix_world=M
    if LEAF:                                     # leaves that live inside T_static: turn their points about the hinge
        co=CO0.copy()
        for k,(ix,R) in LEAF.items():
            a=st.get(k,0)*J['turn'].get(k,1)
            if a: X=np.array(Matrix(J['rest'][k])@Matrix.Rotation(math.radians(a),4,'Z')@R.inverted()); co[ix]=CO0[ix]@X[:3,:3].T+X[:3,3]
        me=bpy.data.objects['T_static'].data; me.vertices.foreach_set('co',co.astype('f4').ravel()); me.update()
def setup(t):
    for o in lights: o.hide_render=o.name not in t['lights']
    for o in portals: o.hide_render=not t['world']
    world(t['world']); doors(t['doors'])
    if SHADES: shades.on([o for o in lights if not o.hide_render])
UVS={}
if os.environ.get('SIT_JOIN','1')=='1': join_leaves()
import shades; SHADES=shades.setup() if os.environ.get('SIT_SHADE','1')=='1' else 0      # must come before three() rewires the materials
if QUAL[:4]=='test': Q['spp']=int(os.environ.get('SIT_SPP',Q['spp'])); Q['dir']=int(os.environ.get('SIT_DIR',Q['dir'])); J['tasks']=J['tasks'][:1]+[t for t in J['tasks'] if any(k in LEAF or 'T_door_'+k in J['targets'] for k in t['doors'])][:1]
def window(n,k,i,j):                 # tile (i,j) of k x k: the light coordinates are moved so that this part fills the picture
    L=bpy.data.objects[n].data.uv_layers['lightmap'].uv
    if n not in UVS: a=np.empty(len(L)*2,'f4'); L.foreach_get('vector',a); UVS[n]=[a,(1,0,0)]
    if UVS[n][1]!=(k,i,j): L.foreach_set('vector',(UVS[n][0].reshape(-1,2)*k-np.array([i,j],'f4')).ravel()); bpy.data.objects[n].data.update(); UVS[n][1]=(k,i,j)
def run(names,w,h,kind='COMBINED',tile=(1,0,0),**k):
    if (img.size[0],img.size[1])!=(w,h): img.scale(w,h)
    for n in names:
        for o in bpy.context.view_layer.objects: o.select_set(False)
        window(n,*tile); o=bpy.data.objects[n]; o.select_set(True); bpy.context.view_layer.objects.active=o
        sc.render.bake.use_clear=n==names[0]
        o.data.uv_layers.active=o.data.uv_layers['lightmap']; bpy.ops.object.bake(type=kind,**k)
    a=np.empty(w*h*4,'f4'); img.pixels.foreach_get(a); return a.reshape(h,w,4)
def save(f,a): np.save(OUT/(f+'.tmp.npy'),a); os.replace(OUT/(f+'.tmp.npy'),OUT/(f+'.npy'))
S=J['size']; pr=J['probes']; ALL=JB.jobs(J,QUAL); RGB=three() if any(j[2]==4 for j in ALL) else None; todo=JB.open_(J,QUAL,OUT); per=0
print(f"[bake] {ROOM} {QUAL}: {len(todo)} of {len(ALL)} left, start {time.time()-T0:.0f}s",flush=True)
for f,t,d,tile,s in todo:
    if t and (OUT/(t['id']+'.skip')).exists(): continue
    left=SECS-(time.time()-T0)
    if left<per*1.3+4: break
    t1=time.time(); bf.default_value=0
    if RGB: RGB.default_value=float(d==4)
    tilt.inputs[0].default_value=tilt.inputs[1].default_value=0; tilt.inputs[2].default_value=1; cy.max_bounces=Q['bounces']; cy.diffuse_bounces=Q['bounces']
    if f=='_nrm': cy.samples=1; setup(dict(lights=[],world=None,doors={})); a=run(J['targets'],S,S,'NORMAL',normal_space='OBJECT')
    elif f=='_pos': cy.samples=1; a=run(J['targets'],S,S,'POSITION')
    elif f=='_bf':
        bf.default_value=1; cy.samples={'quick':8,'draft':12}.get(QUAL,24) if SX==1 else 4; cy.max_bounces=1; cy.diffuse_bounces=1; setup(dict(lights=[],world=None,doors={})); a=run(J['targets'],S,S)
        b=run(['T_probes'],pr['w'],pr['h']); save('_bf_p',b[...,:3].astype('f2'))
    elif d==-1: setup(t); cy.samples=1024 if QUAL not in JB.ROUGH and SX==1 else 256; a=run(['T_probes'],pr['w'],pr['h'])
    else:
        setup(t)
        if 0<d<4: tilt.inputs[0].default_value=math.sin(TH)*math.cos(2.0944*(d-1)); tilt.inputs[1].default_value=math.sin(TH)*math.sin(2.0944*(d-1)); tilt.inputs[2].default_value=math.cos(TH)
        cy.samples=Q['dir'] if d else Q['spp']; k={}
        if t['id'] in JB.SPLIT and d==0: cy.max_bounces=cy.diffuse_bounces=0; cy.samples=max(8 if SX==1 else 1,Q['spp']//(4 if t['id'] in('gold','arc') else 1))
        if t['id']=='night' and d==0 and QUAL=='final' and ROOM+':night' in JB.MORE: cy.samples*=8 if S<4096 else 2          # sky through a small window: every ray hits or misses, 256 are salt and pepper; without bounces it is quick
        if t['id'] not in JB.SPLIT and d==0 and QUAL=='final' and ROOM+':'+t['id'] in JB.MORE: cy.samples=int(Q['spp']*JB.more(ROOM,t['id']))
        if d==5: k=dict(pass_filter={'INDIRECT','DIFFUSE','GLOSSY','TRANSMISSION','COLOR','EMIT'}); cy.samples=max(1,int(Q['spp']*{4:16,2:4}.get(S//s,1)*{'draft':2,'final':.5}.get(QUAL,1)*(JB.more(ROOM,t['id'])**(1 if S//s==2 else .5) if QUAL=='final' else 1)))
        a=run(J['targets'],s,s,**k) if tile is None else run(J['targets'],s,s,tile=tile,**k)
    # the peak counts: a wedge of light through a door is small
    if d==-1 and t['id'].startswith('via_') and a[...,:3].max()*gain(t['id'])<.004: (OUT/(t['id']+'.skip')).write_text('too weak'); print('[bake]',t['id'],'too weak to see, skipped',flush=True)
    save(f,a.astype('f4') if f=='_pos' else a.astype('f2')); per=max(per*.7,time.time()-t1); print(f'[bake] {f} {a.shape[1]}x{a.shape[0]} {cy.samples}spp {time.time()-t1:.1f}s mean {a[...,:3].mean():.4f} cover {(a[...,3]>.5).mean():.2f}',flush=True)
left=len(JB.open_(J,QUAL,OUT)); print(f'[bake] left {left} after {time.time()-T0:.0f}s',flush=True)
