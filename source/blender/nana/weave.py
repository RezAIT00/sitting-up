"""Construct, simulate, and sample the cotton in Blender 5.2. Run via tools/gate.py build."""
import bpy,numpy as np,sys,time
from pathlib import Path
from numpy import sin,cos,exp,pi,abs,maximum as mx,minimum as mn
t0=time.perf_counter()
tmp=Path(__file__).resolve().parents[2]/'tmp/nana'
name=sys.argv[sys.argv.index('--')+1]
bed=name=='bed'
data=np.load(tmp/(name+'_collision.npz'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=1
scene.frame_end=100
def xyz(v):
    return np.ascontiguousarray(v.reshape(-1,3)[:,[0,2,1]]*[1,-1,1],np.float32)
def obj(label,verts,faces):
    g=bpy.data.meshes.new(label);g.from_pydata(xyz(verts).tolist(),[],faces);g.update()
    o=bpy.data.objects.new(label,g);scene.collection.objects.link(o);return o
def poses(o,frames,tracks):
    k=o.shape_key_add(name='Rest')
    for i,(f,v) in enumerate(zip(frames,tracks)):
        if i==0:continue
        k=o.shape_key_add(name=str(f),from_mix=False)
        k.data.foreach_set('co',xyz(v).ravel())
        for frame,val in [(frames[i-1],0),(f,1)]+([(frames[i+1],0)] if i+1<len(frames) else []):
            k.value=val;k.keyframe_insert('value',frame=int(frame))
def collider(o,mu):
    o.modifiers.new('Surface','COLLISION')
    o.collision.thickness_outer=.003
    o.collision.thickness_inner=.002
    o.collision.cloth_friction=mu
    o.collision.use_culling=False
actor=obj('Opal mechanical stand-in',data['v'][0],data['f'].tolist())
poses(actor,data['frame'],data['v']);collider(actor,14)
def slab(x,y,z,w,d,h,label):
    v=np.array([[x+sx*w,y+sy*h,z+sz*d] for sy in [-1,1] for sz in [-1,1] for sx in [-1,1]])
    o=obj(label,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)])
    collider(o,3)
slab(0,-.04 if name!='stairs' else -.27,0,3,3,.04,'Floor')
def sat(x):return np.clip(x,0,1)
def smooth(x):
    t=sat(x);return t*t*(3-2*t)
def g(x,c,w):return exp(-((x-c)/w)**2)
def standing():
    # Pinned crown and tiny pressure areas on nose and clavicles. The rest slides freely.
    U,V=100,104
    t,a=np.mgrid[0:1:complex(V),-pi:pi:complex(U+1)];a=a[:,:-1];t=t[:,:-1]
    h=1.581-.935*t**1.45-.665*t**1.15
    knots=np.array([[-.05,.32,.329,-.079],[.18,.292,.278,-.048],[.52,.264,.221,-.006],
    [.84,.26,.218,.02],[1.10,.252,.171,.012],[1.21,.232,.169,.014],[1.295,.216,.16,.009],
    [1.337,.188,.146,.006],[1.359,.142,.135,.019],[1.38,.104,.119,.036],
    [1.415,.088,.107,.052],[1.449,.087,.108,.059],[1.474,.088,.109,.06],
    [1.505,.086,.105,.064],[1.535,.079,.096,.065],[1.555,.065,.077,.066],
    [1.57,.049,.052,.069],[1.578,.025,.028,.069],[1.581,.003,.003,.069]])
    w,d,b=[np.interp(h,knots[:,0],c) for c in knots.T[1:]]
    front=sat(cos(a))
    a=a+.035*sin(5*a+3*t)+.018*cos(9*a-2*t)+.045*t
    # Unequal fold sizes and several much deeper folds over the arms.
    f=a+.13*t*sin(a*2+1)+.058*sin(a*3-1.3*h)+.032*sin(4*h-5*a)+.012*sin(9*h+6*a)
    F=.019*sin(f*11+.5)+.014*sin(15*f+h*1.2)+.006*sin(f*24+2.1*h)+.003*sin(f*33-3*h)
    folds=smooth((1.585-h)/.37)*(.73+.46*t+.18*cos(3*a))
    dr=(F+.017)*folds+.0025*sin(12*f+2*h)*smooth(t*14)
    x=sin(a)*(w+dr)
    z=b+cos(a)*(d+dr)
    mask=front**8
    z+=mask*(.015*g(x,0,.018)*g(h,1.458,.022)-.003*g(x,0,.036)*g(h,1.419,.023))
    y=h+smooth((.31-h)/.32)*(.115*front**2+.022*sin(5*a+1)-.02+.012*cos(a*11))
    y+=.018*sin(3*a+1.7*h)*folds
    pool=mx(0,.009-y)
    x+=sin(a)*pool*.75;z+=cos(a)*pool
    y=mx(y,.008)+.017*sin(pool*45)
    pin=mx(smooth((h-1.532)/.038),.93*mask*g(h,1.464,.031)*g(x,0,.026))
    pin=mx(pin,.69*g(abs(x),.156,.059)*g(h,1.328,.024)*g(z,0,.068))
    v=np.stack([x,y,z],-1)
    tracks=[]
    for n in data['frame']:
        k=smooth((n-17)/32)
        target=v.copy()
        if name=='chair':target[:,:,1]-=.332*k
        if name in ['walk','stairs']:
            target[:,:,0]+=.017*sin(2*pi*(n-23)/32)*sat((n-15)/8)
        tracks.append(target)
    return v,pin,tracks
def recline():
    V,U=119,83
    t,u=np.mgrid[0:1:complex(V),-1:1:complex(U)]
    x=.52*u+.003*sin(t*18+u*4)
    z=-.895+1.616*t+.009*cos(7*u+2*t)+.006*sin(14*u+4*t)
    # Pin the portion tucked around the back of her skull and guide it through the roll.
    # The loose sides and foot of the sheet are free to snag and slide.
    ax=abs(x)
    q=x+.04*sin(2*x+7*z)+.017*sin(12*x+15*z)
    pleat=.011*sin(66*q+3*z)+.007*cos(82*q+9*z)+.006*sin(134*q-5*z)
    y=.032+(.287-.133*smooth((z+.09)/.64))*np.exp(-(x/.317)**4)+pleat
    y+=.091*g(z,.77,.142)
    head=smooth((-.29-z)/.206)
    center=smooth((.17-ax)/.11)
    face=.273+.017*g(z,-.711,.051)+.028*g(z,-.624,.024)*g(x,0,.019)
    face+=.008*g(z,-.665,.014)-.006*g(z,-.587,.012)
    face+=.01*g(z,-.565,.026)
    face-=.051*sat((ax/.084)**1.75)
    face-=.111*smooth((-.702-z)/.121)
    face-=.019*smooth((-.805-z)/.08)
    hood=.115+.016*sin(59*x+z*5)+.017*cos(44*x-z*6)
    face=face*center+hood*(1-center)+.002*sin(132*x+13*z)
    pin=g(x,0,.24)*.78*smooth((z-.52)/.18)
    pin=mx(pin,.975*g(abs(x),.146,.061)*g(z,-.337,.081))
    pin=mx(pin,head*smooth((.232-ax)/.121))
    tracks=[]
    for f in data['frame']:
        sit=smooth((f-22)/30)
        ang=1.49*sit*smooth((.085-z)/.18)
        y0=y*(1-head)+face*head
        # Control the corner falling down the back as the head lifts.
        cap=smooth((-.676-z)/.139)
        base=np.interp(z,[-.92,-.895,-.85,-.808,-.783,-.738,-.69,-.57,.8],[-.58,-.62,-.705,-.756,-.766,-.738,-.69,-.57,.8])
        zc=z+(base-z)*(.1+.9*smooth(sit*1.54))
        zc+=head*smooth((ax-.029)/.186)*.158*sit
        depth=y0-.12-(.045*cap+.083*smooth((ax-.063)/.155)*head)*sit
        tracks.append(np.stack([x,.12+depth*cos(ang)-zc*sin(ang),zc*cos(ang)+depth*sin(ang)],-1))
    v=tracks[0]
    return v,pin,tracks
v,pin,tracks=(recline if bed else standing)()
V,U=v.shape[:2]
faces=[]
for j in range(V-1):
    for i in range(U if not bed else U-1):
        a=j*U+i;b=j*U+(i+1)%U
        faces.append([a,a+U,b+U,b])
if not bed:faces.append(list(range(U)))
cloth=obj('Washed percale',v,faces)
poses(cloth,data['frame'],tracks)
pins=cloth.vertex_groups.new(name='Friction')
for i,w in enumerate(pin.ravel()):
    if w>.02:pins.add([i],min(1,w),'REPLACE')
sim=cloth.modifiers.new('Cotton','CLOTH')
s=sim.settings;s.quality=5;s.mass=.21;s.air_damping=2.4;s.vertex_group_mass=pins.name;s.pin_stiffness=1
s.tension_stiffness=27;s.compression_stiffness=25;s.shear_stiffness=9;s.bending_stiffness=.095
s.tension_damping=5;s.compression_damping=5;s.shear_damping=4;s.bending_damping=.5
c=sim.collision_settings;c.use_collision=True;c.distance_min=.003;c.collision_quality=3
c.use_self_collision=name=='chair';c.self_distance_min=.005;c.self_friction=3
scene.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
last={'walk':87,'stairs':87,'chair':60,'reach':56,'bed':56,'test':24}[name]
frames=[]
for f in range(1,last+1):
    scene.frame_set(f)
    geom=cloth.evaluated_get(dg).data
    out=np.empty((U*V,3),np.float32)
    geom.vertices.foreach_get('co',out.ravel())
    out=out[:,[0,2,1]]*[1,1,-1]
    frames.append(out.reshape(V,U,3).astype('f4'))
    if f%8==0 or f==last:
        print(name,f,'elapsed',round(time.perf_counter()-t0,1),'range',out.min(0).round(3),out.max(0).round(3),flush=True)
        np.save(tmp/(name+'_cloth.npy'),np.array(frames))
