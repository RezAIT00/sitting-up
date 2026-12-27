"""CPU Cycles torch tests. Dial distance from the front of the cloth, in metres."""
import bpy,sys,os,numpy as np,math
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2];tmp=root/'tmp/up'
folder=tmp if '--draft' in sys.argv else root/'blender/up'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.render.threads_mode='FIXED';sc.render.threads=4
sc.cycles.device='CPU';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
sc.render.resolution_percentage=100;sc.render.resolution_x=1064;sc.render.resolution_y=1096
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Night');sc.world.color=(.004,.008,.019)
def obj(name,data):
    o=bpy.data.objects.new(name,data);sc.collection.objects.link(o);return o
def aim(o,at,target):
    o.location=at;o.rotation_euler=(Vector(target)-Vector(at)).to_track_quat('-Z','Y').to_euler()
def mat(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=.84
    return m
def plain(name,c,sz,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c)
    o=bpy.context.object;o.scale=sz;o.data.materials.append(m);o.name=name
    return o
def xyz(v):return np.ascontiguousarray(v.reshape(-1,3)[:,[0,2,1]]*[1,-1,1],dtype='f')
wood=mat('Walnut',(.115,.059,.036));paint=mat('Distemper',(.23,.196,.152))
plain('Floor',(0,0,-.026),(14,18,.052),wood)
plain('Partition',(0,1.479,1.473),(14,.06,3),paint)
plain('Skirting',(0,1.428,.064),(14,.046,.125),wood)
plain('Moulding',(0,1.426,.128),(14,.058,.012),wood)
for s in [-1,1]:
    plain('Side',(s*3.6,0,1.49),(.085,18,3),paint)
    plain('Skirting',(s*3.553,0,.061),(.03,18,.119),wood)
cam=obj('Player',bpy.data.cameras.new('Player'));cam.data.lens=34;cam.data.clip_start=.015;sc.camera=cam
torch=obj('Torch',bpy.data.lights.new('Torch','SPOT'));torch.data.color=(1,.92,.776);torch.data.shadow_soft_size=.058
torch.data.spot_size=1.311;torch.data.spot_blend=.898
bounce=obj('Window',bpy.data.lights.new('Window','AREA'));bounce.data.energy=3.5;bounce.data.size=1.4;bounce.data.color=(.6,.74,1)
aim(bounce,(-1.44,.49,2.1),(0,0,.93))
h=177;w=160
faces=[(j*w+i,(j+1)*w+i,(j+1)*w+(i+1)%w,j*w+(i+1)%w) for j in range(h-1) for i in range(w)]
faces.append(tuple(range(w)))
init=np.load(folder/'standing_rest.npy')
g=bpy.data.meshes.new('opal_percale');g.from_pydata(xyz(init).tolist(),[],faces);g.update()
uv=g.uv_layers.new()
uv.data.foreach_set('uv',np.asarray([a for j in range(h-1) for i in range(w) for k,b in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)] for a in (4*k/w,1-5*b/(h-1))]+[0]*(2*w),'f'))
g.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
cloth=obj('Percale',g)
m=mat('Old cotton',(.638,.581,.462));nodes=m.node_tree.nodes;link=m.node_tree.links.new
bs=nodes['Principled BSDF'];bs.inputs['Sheen Weight'].default_value=.19
tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(root/'game/assets/nana/cotton.webp'))
nor=nodes.new('ShaderNodeTexImage');nor.image=bpy.data.images.load(str(root/'game/assets/nana/cotton-n.webp'));nor.image.colorspace_settings.name='Non-Color'
nrm=nodes.new('ShaderNodeNormalMap');nrm.inputs['Strength'].default_value=.43;link(nor.outputs[0],nrm.inputs['Color']);link(nrm.outputs[0],bs.inputs['Normal'])
j,i=np.indices((h,w))
a=2*np.pi*(i/w-.5);hh=init[:,:,1]
def blob(x,y,u,v):
    return np.exp(-((a-x)/u)**2-((hh-y)/v)**2)
stain=blob(.55,1.183,.256,.164)+.5*blob(-.46,.768,.146,.071)+blob(-.916,.301,.294,.148)
stain+=1.3*blob(.741,.059,.46,.088)+.59*blob(-1.1,.03,.296,.201)
stain*=.72+.21*np.sin(29*a+np.sin(62*hh))+.12*np.cos(68*a+31*hh)
stain+=.4*np.exp(-hh/.041)+.05*np.sin(7*a+4*hh)
c=g.color_attributes.new(name='Mended',type='FLOAT_COLOR',domain='POINT')
c.data.foreach_set('color',np.stack((1-.176*stain,1-.292*stain,1-.432*stain,np.ones_like(hh)),-1).astype('f').ravel())
attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Mended'
tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
link(attr.outputs[0],tint.inputs[1]);link(tex.outputs[0],tint.inputs[2]);link(tint.outputs[0],bs.inputs['Base Color'])
trans=nodes.new('ShaderNodeBsdfTranslucent');link(tex.outputs[0],trans.inputs[0])
mix=nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.21;link(bs.outputs[0],mix.inputs[1]);link(trans.outputs[0],mix.inputs[2]);link(mix.outputs[0],nodes['Material Output'].inputs[0])
g.materials.append(m)
body=np.load(tmp/'face_contact.npz')['body'].copy()
# Set the light blocker a centimetre inside the skin. The detailed portrait
# replaces the MHR collision face under the fabric, as it does in bed.
high=np.clip((body[:,1]-1.32)/.083,0,1)
body[:,0]-=(body[:,0]+.017*high)*(.084+high*.139)
body[:,2]-=(body[:,2]-.088*high)*(.116+high*.199)
body[:,1]-=high*.014
mesh=bpy.data.meshes.new('Block light');mesh.from_pydata(xyz(body).tolist(),[],np.load(root/'tmp/nana/standing.npz')['f'].tolist());mesh.update()
actor=obj('Absorption',mesh);actor.visible_camera=False;actor.visible_glossy=False
mesh.materials.append(mat('Absorber',(.04,.018,.012)))
def draw(label,dist,azimuth,p,yaw=0):
    phi=math.radians(azimuth);dd=dist+.18
    x=dd*math.sin(phi);y=-dd*math.cos(phi)
    cam.data.lens=34
    if dist<.75:cam.data.lens=48
    target=(0,0,1.42 if dist<.75 else 1.16 if dist<1.6 else .834)
    aim(cam,(x,y,1.56),target)
    if label=='back':
        aim(torch,(.24,.71,.95),(0,0,1.08));torch.data.spot_size=1.69;torch.data.energy=216
    else:
        aim(torch,(x+.241,y+.133,1.65),target)
        torch.data.energy=24.7*max(.2,dd**1.62);torch.data.spot_size=1.30
    g.vertices.foreach_set('co',xyz(p).ravel());g.update()
    sc.render.filepath=str(root/'review/UP'/('stand-'+label+'.png'))
    bpy.ops.render.render(write_still=True)
for shot in sys.argv[sys.argv.index('--')+1:]:
    if shot.startswith('--'):continue
    if shot.startswith(('walk','reach')):
        key='walk' if shot.startswith('walk') else 'reach'
        pose=np.load(folder/('standing_'+key+'.npy'))[int(shot[len(key):])]
        poses=np.load(root/'tmp/nana/standing.npz')
        # Translate the interior absorber with the actor as it moves. Pull the
        # feet back from underneath the free hem so they cannot cast a shadow
        # into the floor outside their true outline.
        delta=poses[key][int(shot[len(key):])]-poses['rest']
        moving=body+delta
        # Transform the underlying skin using the same stoop and clearance
        # as at rest. A translated shrunken body alone loses that clearance.
        q=poses[key][int(shot[len(key):])]
        x0,y0,z0=q.T
        stoop=np.clip((y0-.783)/.73,0,1)
        stoop=stoop*stoop*(3-2*stoop)
        x1=x0-.017*stoop+.014*np.exp(-((y0-.82)/.203)**2)
        y1=y0-.093*x0*np.exp(-((y0-1.29)/.216)**2)-.007*stoop
        z1=z0+.04*stoop+.023*x0*np.exp(-((y0-.762)/.238)**2)
        x1-=(x1+.017*high)*(.084+high*.139)
        z1-=(z1-.088*high)*(.116+high*.199)
        moving=np.stack((x1,y1-.014*high,z1),-1)
        if key=='reach':
            q=poses[key][int(shot[len(key):])]
            shift=np.clip((q[:,2]-.176)/.117,0,1)
            arm=q.copy()
            arm[:,0]=-.133+.87*(q[:,0]+.133)
            arm[:,1]=1.252+.78*(q[:,1]-1.252) if int(shot[len(key):])>=10 else q[:,1]
            arm[:,2]=q[:,2]-.003
            moving+=shift[:,None]*(arm-moving)
        moving[:,2]*=1-.23*np.clip((.96-moving[:,1])/.5,0,1)
        mesh.vertices.foreach_set('co',xyz(moving).ravel());mesh.update()
        draw(shot,2.25,-26 if key=='walk' else 31,pose);continue
    dist,phi={'1m':(1,8),'2m5':(2.5,16),'5m':(5,0),'jaw':(.432,13),'side':(2.47,-68),'back':(2.53,-2),'hand':(.9,-14)}[shot]
    mesh.vertices.foreach_set('co',xyz(body).ravel());mesh.update()
    draw(shot,dist,phi,init)
