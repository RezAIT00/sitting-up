"""clay.py: the baked light of a room as a picture, on the processor: no card, no browser queue, about half a minute. No colours of the things, only the light on them: clouds, seams, wrong edges and the balance of two layers show at once.
python tools/bake/clay.py <room> try|live layer=1,layer=1 out.png "<at>" "<to>" fov ["<at>" "<to>" fov ...]"""
import sys,os,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
if 'bpy' not in sys.modules and '--in' not in sys.argv:
    import numpy as np; sys.path.insert(0,str(R/'tools/bake')); from unblt import read
    a=sys.argv[1:]; room,pre,lay,out=a[0],'zt_' if a[1]=='try' else '',a[2],Path(a[3]).resolve(); T=R/f'blender/light/work/tmp/clay_{os.getpid()}'; T.mkdir(parents=True,exist_ok=True); os.environ['SIT_CLAY']=str(T); s=0        # a folder of its own: two of these may run side by side
    for q in lay.split(','):
        n,k=q.split('='); f=read(str(R/f'game/assets/rooms/{pre}{room}_{n}.bch'))[...,:3].astype('f4')*float(k)
        if isinstance(s,int): s=f
        else:
            if f.shape[0]<s.shape[0]: f=f.repeat(s.shape[0]//f.shape[0],0).repeat(s.shape[0]//f.shape[0],1)
            elif f.shape[0]>s.shape[0]: s=s.repeat(f.shape[0]//s.shape[0],0).repeat(f.shape[0]//s.shape[0],1)
            s=s+f
    np.save(T/'clay.npy',s[::-1].astype('f4')); B=os.environ.get('SIT_BLENDER','D:/Blender/blender-5.2.0-windows-x64/blender.exe')
    r=subprocess.run([sys.executable,str(R/'tools/gate.py'),'preview','--',B,'-b','--factory-startup','--python-exit-code','1',str(R/f'blender/light/work/{room}/bake.blend'),'--python',__file__,'--','--in',*a[4:]],cwd=R,capture_output=True,text=True,encoding='utf-8',errors='replace')
    if r.returncode: print((r.stdout+r.stderr)[-1500:]); sys.exit(1)
    from pic import develop; from PIL import Image; import OpenEXR
    P=[]
    for i in range(len(a[4:])//3):
        e=OpenEXR.File(str(T/f'clay_{i}.exr')).channels(); c=e['RGB'].pixels if 'RGB' in e else np.stack([e[k].pixels for k in'RGB'],2) if 'R' in e else e['RGBA'].pixels[...,:3]; p=develop(np.asarray(c,'f4')*.55); P.append(np.asarray(p[0] if isinstance(p,tuple) else p))
    P=[p if p.dtype==np.uint8 else (np.clip(p,0,1)*255).astype('u1') for p in P]; out.parent.mkdir(exist_ok=True); Image.fromarray(np.concatenate(P,0)).save(out); print('written',out.name,len(P),'views'); [f.unlink() for f in T.glob('clay*')]; T.rmdir(); sys.exit()
import bpy,numpy as np,math
from mathutils import Vector
A=sys.argv[sys.argv.index('--in')+1:]; T=Path(os.environ['SIT_CLAY']); L=np.load(T/'clay.npy'); S=L.shape[0]
im=bpy.data.images.new('clay',S,S,float_buffer=True,is_data=True); im.pixels.foreach_set(np.concatenate([L,np.ones((S,S,1),'f4')],2).ravel()); im.update()
m=bpy.data.materials.new('clay'); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); l=m.node_tree.links; o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); t=n.new('ShaderNodeTexImage'); u=n.new('ShaderNodeUVMap'); u.uv_map='lightmap'; t.image=im; l.new(u.outputs[0],t.inputs[0]); l.new(t.outputs[0],e.inputs[0]); l.new(e.outputs[0],o.inputs[0])
sc=bpy.context.scene; sc.view_layers[0].material_override=m; sc.world=None
for x in bpy.data.objects:
    if x.type=='LIGHT' or (x.type=='MESH' and 'lightmap' not in x.data.uv_layers): x.hide_render=True
    elif x.type=='MESH': x.hide_render=False
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=6; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1120,630,100; sc.render.threads_mode='FIXED'; sc.render.threads=6; sc.render.use_compositing=False; sc.render.image_settings.media_type='IMAGE' if hasattr(sc.render.image_settings,'media_type') else None; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.view_settings.view_transform='Raw' if False else sc.view_settings.view_transform
c=bpy.data.objects.new('clay_cam',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.sensor_fit='VERTICAL'; c.data.clip_start=.02
for i in range(len(A)//3):
    at,to=[Vector([float(v) for v in A[i*3+j].split(',')]) for j in(0,1)]; c.location=at; c.rotation_euler=(to-at).to_track_quat('-Z','Y').to_euler(); c.data.angle_y=math.radians(float(A[i*3+2])); sc.render.filepath=str(T/f'clay_{i}.exr'); bpy.ops.render.render(write_still=True)
