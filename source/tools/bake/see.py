"""The finished light maps of baked rooms, drawn by Blender on the processor (no card, no queue). Shows seams, dots, density, brightness. No reflections, no normal maps.
python tools/gate.py preview -- blender -b --factory-startup --python tools/bake/see.py -- <out prefix> <views.json> room=layer:x,layer:x [room=...]    views: [{name,pos,look,fov_y}]"""
import bpy,sys,json,math,os; from pathlib import Path; from mathutils import Vector
R=Path(__file__).resolve().parents[2]; a=sys.argv[sys.argv.index('--')+1:]; out,vf,rooms=a[0],a[1],a[2:]; sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for q in rooms:
    r=q.split('=')[0]; tag=q.split('=')[1]; W=Path(os.environ.get('SIT_BASE') or R/'blender/light/work')/r; SP=json.loads((W/'spec.json').read_text())['materials']; old=set(bpy.data.materials); bpy.ops.import_scene.gltf(filepath=str(W/'raw.glb'),import_shading='NORMALS'); lm=bpy.data.images.load(str(R/f'blender/light/work/tmp/see_{r}_{tag}.exr'))
    for m in set(bpy.data.materials)-old:
        s=SP.get(m.name) or SP.get(m.name.rsplit('.',1)[0]); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); u=N('ShaderNodeUVMap'); u.uv_map='UVMap.001'; i=N('ShaderNodeTexImage'); i.image=lm; i.interpolation='Linear'; t.links.new(u.outputs[0],i.inputs[0]); x=N('ShaderNodeVectorMath'); x.operation='MULTIPLY'; t.links.new(i.outputs[0],x.inputs[0]); t.links.new(x.outputs[0],e.inputs[0]); surf=e.outputs[0]
        if s and s.get('col') and os.path.exists(s['col']) and 'clay' not in out: c=N('ShaderNodeTexImage'); c.image=bpy.data.images.load(s['col'],check_existing=True); v=N('ShaderNodeUVMap'); v.uv_map='UVMap'; t.links.new(v.outputs[0],c.inputs[0]); t.links.new(c.outputs[0],x.inputs[1])
        else: x.inputs[1].default_value=(s['color'][:3] if s and 'clay' not in out else (.7,.7,.7)); c=None
        if s and s['kind'] in('glass','plastic','frost'): surf=N('ShaderNodeBsdfTransparent').outputs[0]
        elif s and s['kind'] in('cut','decal') and c: h=N('ShaderNodeMixShader'); t.links.new(c.outputs[1],h.inputs[0]); t.links.new(N('ShaderNodeBsdfTransparent').outputs[0],h.inputs[1]); t.links.new(surf,h.inputs[2]); surf=h.outputs[0]
        t.links.new(surf,o.inputs[0])
for o in bpy.data.objects:
    if o.name.startswith(('co_','sp_')): o.hide_render=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sc.cycles.max_bounces=0; sc.cycles.transparent_max_bounces=16; sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; sc.render.threads_mode='FIXED'; sc.render.threads=4; sc.render.use_simplify=True; sc.cycles.texture_limit_render='1024'
sc.render.image_settings.file_format='OPEN_EXR'; sc.view_settings.view_transform='Standard'; c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.clip_start=.02; c.data.sensor_fit='VERTICAL'; sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.004,.008,.02,1)
for v in json.loads(Path(vf).read_text()): c.location=v['pos']; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(Vector(v['look'])-Vector(v['pos'])).to_track_quat('-Z','Y'); c.data.angle=math.radians(v.get('fov_y',58)); sc.render.resolution_x,sc.render.resolution_y=v.get('w',1120),v.get('h',700); sc.render.filepath=f"{out}{v['name']}.exr"; bpy.ops.render.render(write_still=True); print('[see]',v['name'])
