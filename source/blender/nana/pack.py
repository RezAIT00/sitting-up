"""Filter and quantize the sampled cloth and export the bare feet. Original procedural cotton maps."""
from pathlib import Path
import numpy as np,struct,gzip,sys
from numpy import sin,cos,exp,pi
from scipy.ndimage import gaussian_filter as blur, map_coordinates
from PIL import Image
root=Path(__file__).resolve().parents[2]
dest=root/'game/assets/nana';tmp=root/'tmp/nana'
sys.path.insert(0,str(Path(__file__).parent))
from cut import standing,bedform
def sat(x):return np.clip(x,0,1)
def smooth(x):
    a=sat(x);return a*a*(3-2*a)
def bell(x,c,w):return exp(-((x-c)/w)**2)
def clothset(bed=False):
    # Browser sample order: complete bed motion, or upright rest / gait / stairs / chair / reach.
    buf=[]
    def take(n):return np.load(tmp/(n+'_cloth.npy'))
    source=take('bed' if bed else 'walk')
    if bed:buf=list(source[21:54:2])
    else:
        rest=source[15];buf.append(rest)
        for n in ['walk','stairs']:
            a=take(n)
            for i in range(0,32,2):
                k=smooth(i/32)
                buf.append(a[54+i]*(1-k)+a[22+i]*k)
        for n in ['chair','reach']:
            a=take(n)
            for i in range(1,13):
                idx=round(16+38*i/12);k=smooth(i/5)
                buf.append(a[idx]*k+rest*(1-k))
    H,W=source.shape[1:3]
    h,w=(164,126) if bed else (177,160)
    y,x=np.mgrid[0:h,0:w]
    ids=np.array([y/(h-1)*(H-1),x/(w-1 if bed else w)*(W-1 if bed else W)])
    mode=('nearest','nearest' if bed else 'wrap','nearest')
    def sample(a):
        al=blur(a,[.46,.57,0],mode=mode)
        return np.stack([map_coordinates(c,ids,order=3,mode='nearest' if bed else 'grid-wrap') for c in al.transpose(2,0,1)],-1)
    out=[]
    for f,src in enumerate(buf):
        # Prevent the wrap filter blending the hem into the crown.
        if not bed:
            pad=6
            sampledata=np.pad(blur(src,[.46,.56,0],mode=mode),((pad,pad),(0,0),(0,0)),mode='edge')
            v=np.stack([map_coordinates(c,ids+np.array([pad,0])[:,None,None],order=3,mode='grid-wrap') for c in sampledata.transpose(2,0,1)],-1)
        else:v=sample(src)
        X,Y,Z=v.transpose(2,0,1)
        t=y/(h-1);u=x/(w-1 if bed else w)
        if bed:
            # Resolve the dented pillow and mattress as soft contact surfaces.
            edge=np.maximum(np.abs(X)/.365,np.abs(Z+.63)/.265)
            full=np.maximum(0,(1-(X/.365)**2)*(1-((Z+.63)/.265)**2))**.405
            height=.005+(.065+full*(.096-.084*bell(X,0,.141)*bell(Z,-.65,.130)))*smooth((1.12-edge)/.164)
            Y[:]=np.maximum(Y,height+.11*np.maximum(0,height-Y))
            # Pull the slack in at the throat and below the rib cage while she lies flat.
            chin=(1-smooth(f/9))*bell(X,0,.135)*smooth((Y-.16)/.09)
            Y[:]+=chin*(.012*bell(Z,-.550,.029)-.064*bell(Z,-.462,.061)+.017*bell(Z,-.642,.035))
            Y[:]-=.039*bell(Z,-.088,.38)*smooth((Y-.145)/.13)*(1-smooth(f/13))
            # Patellae at different heights. The lower legs drop away into two small ankle ridges.
            leg=smooth((t-.575)/.15)*smooth((Y-.083)/.087)
            knee=bell(abs(X),.086,.046)*bell(Z,.368+.21*X,.073)
            Y[:]+=leg*(.035*knee-.031*bell(Z,.506,.117)-.033*bell(X,0,.047)*bell(Z,.365,.135))
            hold=smooth((Z-.433)/.283)
            X[:]*=1-.105*hold*smooth((abs(X)-.114)/.196)
            ankle=.009+.101*exp(-(abs(X)/.163)**4)+.069*bell(abs(X),.084,.047)
            Y[:]=Y*(1-.92*hold)+hold*(ankle+.39*(Y-blur(Y,3)))*.92
            Z[:]+=hold*(.038*bell(X,0,.156)+.022*bell(abs(X),.088,.047))
        else:
            # Stabilize the contact patch on the face. Less than 2cm of slip here is very obvious.
            if f==0:head=v.copy()
            shift=max(0,1.581-Y.max())
            sway=X[0].mean()
            goal=head.copy();goal[:,:,1]-=shift;goal[:,:,0]+=sway*.83
            v+=(goal-v)*smooth((.279-t)/.136)[:,:,None]
            ax=X-sway*.83;ay=Y+shift
            front=smooth((Z-.096)/.038)*smooth((ay-1.285)/.11)
            mask=front*bell(ax,0,.052)*bell(ay,1.418,.094)
            zface=.155+.010*bell(ay,1.507,.056)+.023*bell(ax,0,.018)*bell(ay,1.456,.029)
            zface+=.007*bell(ax,0,.024)*bell(ay,1.417,.016)+.008*bell(ax,0,.032)*bell(ay,1.39,.021)
            zface+=.006*bell(ay,1.495,.014)*bell(abs(ax),.027,.024)-.006*bell(ay,1.479,.012)*bell(abs(ax),.03,.015)
            Z[:]+=(zface-Z)*sat(1.7*mask)
            Z[:]-=.015*front*bell(ay,1.353,.059)*bell(ax,0,.061)
            # Distort the silhouette with finger joints dragging down inside the cotton.
            if 45<=f:
                hand=smooth((f-45)/11)*smooth((Z-.24)/.17)*bell(Y,1.176,.12)
                reach=bell(abs(X),.149,.051)
                Z[:]+=hand*reach*(.026+.008*sin(337*X+6*Y))
            X[:]+=.011*bell(ay,1.23,.22)*sin((ay-1.1)*5)
            Y[:]+=.009*np.tanh(X*11)*bell(ay,1.31,.154)
            X[:]*=1-.036*bell(ay,1.31,.084)
            # Cotton crumpled on the floor, uneven front hem just brushing bare feet.
            front=smooth((Z+.05)/.24)
            lift=(.078+.014*sin(23*u)+.012*cos(51*u))*front**2
            Y[:]+=smooth((t-.81)/.19)*lift
            if not 17<=f<=32:
                Y[:]=np.maximum(.0025,Y)
                Y[:]-=np.minimum(.09,Y[-1:].clip(0,.12))*.89*smooth((t-.86)/.14)*(1-front)
            else:
                Y[:]=np.maximum(Y,-.075-.025*front+.15*(1-front)*smooth((-Z-.03)/.19))
        pressure=bedform(v,t,u,f) if bed else standing(v,t,u,f)
        def norm(v):
            return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
        normals=norm(np.cross(np.gradient(v,axis=0),np.gradient(v,axis=1)))
        if not bed:normals[0]=[0,1,0]
        # Long and short crease occlusion in the cloth. No illumination is baked into the colour.
        cavity=np.sum((blur(v,(3,3,0),mode=mode)-v)*normals,axis=2)
        fine=np.sum((blur(v,(1.35,1.35,0),mode=mode)-v)*normals,axis=2)
        ao=np.clip(1-22*cavity-50*fine,.4,1)
        ao*=pressure*(.66+.34*smooth(Y/.102))
        if not bed:ao[:5]=1
        wrinkle=(.00051*sin(168*u+7*sin(14*t+13*u)+11*t)+.00039*sin(247*u-25*t+5*cos(27*u+30*t))
          +.00027*cos(213*t+41*u+4*sin(54*u+13*t))+.00063*sin(84*t+56*u+14*sin(22*u+7*t)))
        if not bed:
            wrinkle+=.00083*sin(222*t+55*u+sin(32*u+31*t)+2*sin(57*t-27*u)) + .00035*cos(493*t+81*u+sin(51*u))
            # Short folded ridges run into the longer drape. Use the
            # original grid coordinates to keep each crease on the same
            # thread across the sequence, including the breath and turn.
            upper=smooth(t/.098)*smooth((.69-t)/.33)
            path=2*pi*19*u+3.38*sin(2*pi*5*u+4*t)+2.17*sin(17*t+4*pi*u)
            gather=exp(-((cos(path)-.52)/.42)**2)
            pinch=exp(-((cos(path+.45)-.52)/.51)**2)
            wrinkle+=upper*(.00118*gather-.00091*pinch)*(.66+.34*sin(47*t+21*u))
            wrinkle*=smooth(t/.19)
            ao*=1-upper*(.16*pinch+.034*gather)
            ao*=np.clip(1.-19*cavity-13*fine,.73,1.04)
        v+=normals*wrinkle[:,:,None]
        if bed:
            # Keep a soft landing on the bed, easing the hem down onto the low
            # crests in UP's latest washed linen. Check against the room in contact.mjs.
            floor=.0117+.0057*bell(abs(X),.399,.144)
            floor+=.0042*bell(abs(X),.312,.064)*bell(Z,.24,.15)
            Y[:]=floor+.5*((Y-floor)+np.sqrt((Y-floor)**2+.000014))
            Y[:]-=.0075*smooth((.066-Y)/.04)*smooth((Z+.445)/.098)
        # Put scalar channels into separate delta streams for efficient gzip packing.
        values=np.empty((h,w,4),np.int16)
        values[:,:,:3]=np.rint(np.clip(v,-1.63,1.63)*20000)
        values[:,:,3]=np.round(ao*255)
        out.append(values)
    a=np.array(out)
    if bed:
        # UP's simulation is at full bed width and includes the folded hands.
        # Carry the difference field through the first part of the movement,
        # keeping the draped excess until the waist starts pulling on it.
        linen=root/'blender/up/bed_rest.npy'
        if linen.exists():
            p=np.load(linen).astype(float)
            assert p.shape==(h,w,3) and np.isfinite(p).all()
            delta=p-a[0,:,:,:3]/20000
            secs=smooth((abs(p[:,:,0])-.14)/.39)
            for i,sample in enumerate(a):
                u=i/16
                # The head clears the cushion before the drape leaves the rail.
                wt=1-smooth(u/(.406+.589*secs))
                cloth=sample[:,:,:3]/20000+wt[:,:,None]*delta
                X,Y,Z=cloth.transpose(2,0,1)
                if i:
                    # A corner must clear the wooden rail before it can slide inwards.
                    over=smooth((abs(X)-.567)/.061)
                    Y[:]+=np.maximum(0,.002-Y)*(1-over)
                d=norm(np.cross(np.gradient(cloth,axis=0),np.gradient(cloth,axis=1)))
                fold=((blur(cloth,(2.3,2.3,0),mode='nearest')-cloth)*d).sum(2)
                c=np.clip(1-34*fold,.51,1)*(.916+.084*smooth(Y/.086))
                sample[:,:,3]=np.rint(sample[:,:,3]*(1-wt)+255*wt*c)
                sample[:,:,:3]=np.rint(cloth*20000).clip(-32767,32767)
    version=1
    if not bed:
        from standing_transfer import transfer
        version=transfer(a,'draft' in sys.argv)
    a[1:]=a[1:]-a[:-1]
    raw=struct.pack('<4H',w,h,len(a),version)+a.transpose(0,3,1,2).astype('<i2').tobytes()
    name='bed' if bed else 'upright'
    packed=gzip.compress(raw,compresslevel=5,mtime=0)
    path=(tmp if 'draft' in sys.argv else dest)/(name+'.bin')
    part=path.with_suffix('.bin.part')
    part.write_bytes(packed)
    part.replace(path)
    print(name,a.shape,len(packed),flush=True)
def feet():
    sys.path.insert(0,str(Path(__file__).parent))
    from foot_form import model
    # Select the feet and lower shins from the posed rig, retaining skin scale and toe detail.
    rig=np.load(tmp/'walk_collision.npz')
    v=rig['v'][0];tri=rig['f']
    work=dest/'feet.bin.part'
    with open(work,'wb') as stream:
        for s in [-1,1]:
            sub=tri[((v[:,0]*s>0)&(v[:,1]<.271))[tri].all(1)]
            old,flat=np.unique(sub.ravel(),return_inverse=True)
            p=v[old]-[.074*s,0,-.038]
            # MHR's single forefoot shell ends in a smooth cap. Shorten to the ball and model the digits.
            p[:,2]-=np.maximum(0,p[:,2]-.089)*.607
            pts,faces,parts=model(p,flat.reshape(-1,3),s)
            stream.write(struct.pack('<II',len(pts),len(faces)*3)+np.array(pts,'<f4').tobytes()+np.array(faces,'<u2').tobytes()+np.uint8(np.array(parts)*255).tobytes())
    work.replace(dest/'feet.bin')
def cotton():
    rng=np.random.default_rng(83);n=1024
    def noise(r):
        a=blur(rng.normal(0,1,(n,n)).astype('f'),r,mode='wrap')
        return a/a.std()
    y,x=np.mgrid[:n,:n]
    u=(x+.24*noise(8)+.57*noise(32)+.12*noise((8,.4)))*pi*2*133/n
    v=(y+.24*noise(9)+.58*noise(26)+.12*noise((.3,7)))*pi*2*141/n
    h=.25*cos(2*u)+.23*cos(2*v)+.52*cos(u)*cos(v)+.09*noise(.45)
    h+=.44*noise(3)+1.5*noise(13)+4.5*noise(37)
    h+=1.2*np.maximum(0,noise(21)-1)
    ny,nx=np.gradient(h)
    normal=np.stack([-nx,ny,np.ones_like(nx)*3.95],-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    col=235+noise(9)*2.3+noise(55)*2.2+noise(.4)*3+noise((8,.43))*2+noise((.5,4))*1.8+3*cos(u)*cos(v)
    Image.fromarray(np.uint8((normal*.5+.5)*255)).save(dest/'cotton-n.webp',quality=89,method=5)
    Image.fromarray(np.uint8(col.clip(0,255))).convert('RGB').save(dest/'cotton.webp',quality=84,method=5)
if __name__=='__main__':
    for task in sys.argv[1:] or ['feet','weave','bed','up']:
        if task=='draft':continue
        if task=='feet':feet()
        elif task=='weave':cotton()
        else:clothset(task=='bed')
