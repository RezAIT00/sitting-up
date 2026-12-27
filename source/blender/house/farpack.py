"""Pack the registered full-float exposures for the browser. Run using tools/bake's venv."""
from pathlib import Path
import sys,os,json,math,io
import numpy as np, OpenEXR, Imath
from scipy.ndimage import gaussian_filter
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'review/house/sky'
DST=ROOT/'game/assets/env'
TAGS=['night','arc','dawn','gold']
# The engine applies the per-layer live animation and scalar only. LIGHT's
# scene calibration belongs here, before WebP quantisation and scale lookup.
GAINS={'night':np.array([.13,.12,.11],'f'),'arc':2.,'dawn':3.,'gold':1.5}
axes={'centre':[5.4,6,3],'low':-22.5,'high':45,'radius':17.2,'ground':-.35}
args=sys.argv[1:]
def opt(k,default):return next((v.split('=',1)[1] for v in args if v.startswith(k+'=')),default)
prefix=opt('tag','')
output=opt('dest',prefix)
def read(name):
    f=OpenEXR.InputFile(str(SRC/(prefix+name+'.exr')))
    h=f.header();box=h['dataWindow']
    H,W=box.max.y-box.min.y+1,box.max.x-box.min.x+1
    keys=list(h['channels'])
    def get(ch):
        name=next(k for k in keys if k.endswith(ch))
        return np.frombuffer(f.channel(name,Imath.PixelType(Imath.PixelType.FLOAT)),np.float32).reshape(H,W)
    c=np.stack([get('Combined.'+s) for s in 'RGBA'],2)
    if any(k.endswith('Depth.Z') for k in keys):d=get('Depth.Z').copy()
    elif name=='depth':d=c[:,:,0].copy()/np.maximum(c[:,:,3],1.e-5)
    elif (SRC/(prefix+'depth.exr')).is_file():_,d=read('depth')
    else:
        if W>2048:raise RuntimeError('Missing co-registered distance field')
        d=np.full((H,W),24.,np.float32)
    f.close()
    print(name,W,H,keys[:8],flush=True)
    return c,d
def check():
    c,d=read('axes')
    h,w=d.shape
    for u,v,k in [(.5,2/3,1),(.75,2/3,0),(.25,2/3,0),(.5,2/9,2)]:
        x=int(u*w);y=int(v*h)
        col=c[y-2:y+2,x-2:x+2].mean(axis=(0,1))
        print(x,y,col,flush=True)
        assert col[k]>.67 and (col[3]>.75)
def horizon(name,h):
    if name=='gold':return np.zeros((h,1,3),np.float32)
    stops={
       'night':[(0,(.030,.042,.066)),(.2,(.060,.085,.130)),(.5,(.034,.050,.085)),(1,(.016,.026,.052))],
       'arc':[(0,(.05,.10,.11)),(.3,(.10,.21,.22)),(1,(.03,.07,.08))],
       'dawn':[(0,(.30,.33,.42)),(.17,(.62,.52,.50)),(.3,(.42,.46,.58)),(1,(.13,.21,.40))]
    }[name]
    z=np.sin(np.radians(45.-(np.arange(h)+.5)*67.5/h));t=(z+.2)/1.2
    return np.array([np.interp(t,[s[0] for s in stops],[s[1][j] for s in stops]) for j in range(3)],'f').T[:,None,:]
def hazed(name):
    c,d=read(name)
    h,w=d.shape
    assert h*16==w*3
    assert np.all(np.isfinite(c))
    rgb=c[:,:,:3]
    alpha=np.clip(c[:,:,3],0,1)
    # The depth pass is single-sampled. At fine twig silhouettes weight it
    # by coverage and recover invalid samples from the nearest occupied pixels.
    valid=(d<160)&(d>2.)
    wd=valid.astype('f')*alpha
    blur=lambda a:gaussian_filter(a,1.25,mode=('nearest','wrap'),truncate=2.75)
    dist=blur(np.where(valid,d,0)*wd)/np.maximum(blur(wd),1e-6)
    dist=np.where(valid,.74*d+.26*dist,np.where(dist<1,36,dist))
    d=np.clip(dist,6,135)
    horizon_rgb=horizon(name,h)
    # Extinction rises out beyond the houses. Keep the near snow unchanged.
    amount=np.maximum(d-9.,0.)
    haze=1.-np.exp(-.0092*amount-.000142*amount*amount)
    haze=np.clip(haze,0,.998)
    skyfade=1-np.clip((d-86)/25,0.,1.)
    rgb*=1.-haze[:,:,None]
    rgb+=horizon_rgb*(haze*alpha)[:,:,None]
    alpha*=skyfade
    rgb*=skyfade[:,:,None]
    rgb[alpha<.002]=0.
    return rgb,alpha,horizon_rgb
def pack(name,quality=88):
    rgb,alpha,horizon_rgb=hazed(name)
    h,w=alpha.shape
    rgb*=GAINS[name]
    # Compare against LIGHT's sky without introducing any display transform.
    flat=np.maximum(rgb.max(axis=2),0)
    scale=float(np.quantile(flat,.999))
    assert .00001<scale<1000,scale
    rng=np.random.default_rng(5817)
    pix=np.empty((h,w,4),'uint8')
    noise=rng.uniform(-.5,.5,(h,w)).astype('f')
    for j in range(3):
        pix[:,:,j]=np.clip(np.rint(np.power(np.maximum(rgb[:,:,j]/scale,0.),1/2.2)*255+noise),0,255).astype('uint8')
    pix[:,:,3]=np.clip(np.rint(alpha*255),0,255).astype('uint8')
    tmp=SRC/(output+'far_'+name+'.webp')
    shared=('shared' in args and name!='night')
    out=Image.fromarray(pix[:,:,:3] if shared else pix)
    out.save(tmp,quality=quality,method=5,alpha_quality=100,exact=True)
    decoded=np.asarray(Image.open(tmp).convert('RGBA'))
    if not shared:assert np.array_equal(decoded[:,:,3],pix[:,:,3]),'alpha changed in browser copy'
    preview=(decoded[:,:,:3].astype('f')/255)**2.2*scale
    preview/=GAINS[name]
    preview+=horizon_rgb*(1-alpha)[:,:,None]
    preview*=dict(night=7.68,arc=1.68,dawn=1.16,gold=1.86)[name]
    preview=preview/(1.+preview*.5)
    im=Image.fromarray(np.clip(255*np.power(preview,1./2.20),0,255).astype('uint8'))
    if w>3072:im=im.resize((3072,576),Image.Resampling.LANCZOS)
    im.save(SRC/(output+name+'_view.jpg'),quality=96)
    stats={'scale':scale,'light_gain':np.asarray(GAINS[name]).tolist(),'width':w,'bytes':tmp.stat().st_size,'max':float(np.max(rgb)),'alpha_diff':0,'alpha':'night' if shared else 'own','q':quality,
           'first':float(np.mean(alpha[0])),'last':float(np.mean(alpha[-1]))}
    print(name,stats,flush=True)
    (SRC/(output+name+'_stats.json')).write_text(json.dumps(stats,indent=2))
    return tmp,scale,w
def rgbcopy(names):
    # Only for a shader that reads the night mask separately. Preserve the
    # original VP8 image byte for byte, removing three duplicate ALPH chunks.
    assert output!=prefix and 'shared' in args
    reference=Image.open(SRC/(prefix+'far_night.webp')).getchannel('A').tobytes()
    for k in names:
        src=SRC/(prefix+'far_'+k+'.webp')
        out=SRC/(output+'far_'+k+'.webp')
        info=json.loads((SRC/(prefix+k+'_stats.json')).read_text())
        before=Image.open(src)
        assert before.getchannel('A').tobytes()==reference
        buf=src.read_bytes()
        if k!='night':
            i=12
            while i<len(buf) and buf[i:i+4]!=b'VP8 ':
                n=int.from_bytes(buf[i+4:i+8],'little')
                i+=8+n+(n&1)
            assert buf[i:i+4]==b'VP8 '
            chunk=buf[i:]
            buf=b'RIFF'+(4+len(chunk)).to_bytes(4,'little')+b'WEBP'+chunk
            info['alpha']='night'
        out.write_bytes(buf)
        assert Image.open(out).convert('RGB').tobytes()==before.convert('RGB').tobytes()
        info['bytes']=len(buf)
        print(k,info,flush=True)
        (SRC/(output+k+'_stats.json')).write_text(json.dumps(info,indent=2))
def publish(names):
    DST.mkdir(exist_ok=True,parents=True)
    index=DST/'far.json'
    data={**axes,'scale':{}}
    if index.exists():data=json.loads(index.read_text(encoding='utf-8-sig'))
    data.update(axes)
    pending=[]
    for k in names:
        path=SRC/(output+'far_'+k+'.webp')
        info=json.loads((SRC/(output+k+'_stats.json')).read_text())
        assert info['width']==8192 and info['alpha_diff']==0
        assert np.allclose(info['light_gain'],GAINS[k])
        assert info['bytes']==path.stat().st_size
        assert info['alpha']==('night' if 'shared' in args and k!='night' else 'own')
        data['scale'][k]=info['scale']
        pending.append((path,DST/('far_'+k+'.webp')))
    if 'shared' in args:
        assert 'night' in data['scale']
        data['alpha']='night'
    else:data.pop('alpha',None)
    size=sum(p.stat().st_size for p,_ in pending)+sum((DST/('far_'+n+'.webp')).stat().st_size for n in data['scale'] if n not in names)
    print('Delivery bytes',size,flush=True)
    assert size<=6_000_000
    for src,dst in pending:
        temp=dst.with_suffix('.new');temp.write_bytes(src.read_bytes());os.replace(temp,dst)
    temp=index.with_suffix('.new');temp.write_text(json.dumps(data,indent=1),encoding='utf-8');os.replace(temp,index)
    print('published',data,flush=True)
if __name__=='__main__':
    if 'axes' in args:check()
    selected=[k for k in args if k in TAGS]
    if 'rgbcopy' in args:rgbcopy(selected)
    elif 'packed' not in args:
        for k in selected:pack(k,int(opt('q'+k,opt('q',88))))
    if 'live' in args:publish(selected)
