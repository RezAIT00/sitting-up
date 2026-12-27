"""Cycles picture(s) of a view from the bake scene. blender -b bake.blend --python truth.py -- <room> <views.json> <outdir> <GPU|CPU> <seconds>
views.json: [{"name","pos":[..],"look":[..],"fov_y":deg,"w","h","spp","layers":{"lamps":1,"night":1}|null(= each layer alone)}]"""
import bpy, sys, json, math, time
from pathlib import Path
from mathutils import Vector
AV=sys.argv[sys.argv.index('--')+1:]; argv=AV; sys.argv=['x','--',argv[0],'draft','0',argv[3]]
exec(open(Path(__file__).with_name('cyc.py'),encoding='utf-8').read().split("jobs=[('_nrm'")[0])
VI=json.loads(Path(AV[1]).read_text()); OD=Path(AV[2]).resolve(); OD.mkdir(parents=True,exist_ok=True)
for m in bpy.data.materials:
    if m.node_tree and 'TRUTH' in m.node_tree.nodes: m.node_tree.nodes['BAKEOUT'].is_active_output=False; m.node_tree.nodes['TRUTH'].is_active_output=True
o=bpy.data.objects.get('T_probes'); o.hide_render=True
if bpy.data.objects.get('T_decal'): 
    d=bpy.data.objects['T_decal']; d.visible_glossy=True
bf.default_value=0; cy.max_bounces=8; cy.diffuse_bounces=8; cy.glossy_bounces=5; cy.texture_limit_render='2048'; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_use_gpu=AV[3]=='GPU'
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=.02
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Standard'; sc.render.resolution_percentage=100
for v in VI:
    if time.time()-T0>float(AV[4]): print('[truth] time is up'); break
    cam.location=v['pos']; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(Vector(v['look'])-Vector(v['pos'])).to_track_quat('-Z','Y'); sc.render.resolution_x=v.get('w',960); sc.render.resolution_y=v.get('h',540); cam.data.sensor_fit='VERTICAL'; cam.data.angle=math.radians(v['fov_y']); cy.samples=v.get('spp',256)
    TT={t['id']:t for t in J['tasks']}; sets=[(k,{k:1}) for k in TT] if not v.get('layers') else [('mix',v['layers'])]
    for nm,ls in sets:
        ls={k:x for k,x in ls.items() if k in TT}; f=OD/f"{v['name']}_{nm}.exr"
        if f.exists() and not v.get('redo'): continue
        en={o.name:(o.data.energy,tuple(o.data.color)) for o in lights}; w=None; on=[]; dd={}
        GN=json.loads((ROOT/'blender/light/gains.json').read_text())
        for k,x in ls.items():
            x=float(x)*np.array(GN.get(ROOM+':'+k,GN.get(J['info'].get(k,{}).get('src',k),1)),float)*np.ones(3)
            on+=TT[k]['lights']; dd.update(TT[k]['doors']); 
            if TT[k]['world']: w=[[p,[c*q for c,q in zip(col,x)]] for p,col in TT[k]['world']]
            for n in TT[k]['lights']: d=bpy.data.objects[n].data; d.energy=en[n][0]*x.max(); d.color=[c*q/max(x.max(),1e-9) for c,q in zip(en[n][1],x)]
        setup(dict(lights=on,world=w,doors=dd)); t1=time.time(); sc.render.filepath=str(f); bpy.ops.render.render(write_still=True); print('[truth]',f.name,round(time.time()-t1,1),'s',flush=True)
        for o in lights: o.data.energy=en[o.name][0]; o.data.color=en[o.name][1]
