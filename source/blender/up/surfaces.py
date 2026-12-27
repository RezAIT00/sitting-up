"""Synthesize material tiles from CC0 scan channels, paper patterns and physical scale.
python -I blender/up/surfaces.py   (CPU, one worker)
"""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from math import sin,cos,pi,tau
from scipy.ndimage import gaussian_filter
import random,sys
A=Path(os.environ.get('UP_SCAN_ROOT',str(Path(__file__).resolve().parents[2]/'downloads'/'UP')))
OUT=Path(__file__).resolve().parent/'maps'
R=np.random.default_rng(37801)
rng=random.Random(4610)
F=np.float32
def resize(file,w,h,mode='L'):
    return np.asarray(Image.open(file).convert(mode).resize((w,h),Image.Resampling.LANCZOS),dtype=F)
def N(n,k,h=None):
    h=h or n
    return np.asarray(Image.fromarray(R.normal(size=(max(2,round(h*k/n)),k)).astype(F)).resize((n,h),Image.Resampling.BICUBIC))
def col(rgb):return np.array(rgb,dtype=F)
def T(m):return m[:,:,None]
def C(x):return np.clip(x,0,1)
def sat(x):return np.clip(x,0,255).astype('uint8')
def write(name,a,kind='col',png=False):
    im=Image.fromarray(sat(a))
    im.save(OUT/(name+'_'+kind+('.png' if png else '.jpg')),quality=91,subsampling=0,optimize=True,compress_level=3)
def norm(name,h,gain):
    dy,dx=np.gradient(h)
    a=np.stack((-gain*dx,gain*dy,np.ones_like(h)),axis=2)
    a/=T(np.sqrt(np.sum(a*a,axis=2)))
    write(name,127.5*(1+a),'nor',True)
def ph(s,role,n,mode='L'):
    files=sorted((A/'ph'/s).glob('*_'+role+'_*.jpg'))
    return resize(files[-1] if n>=1536 else files[0],n,n,mode)
def acg(s,role,n):return resize(next((A/'other/ambientcg'/f'{s}_2K').glob('*_'+role+'.jpg')),n,n)/255
def grunge(n):
    return N(n,8)*.48+N(n,32)*.26+N(n,130)*.15+N(n,n)*.09
def scuffs(n,seed):
    # Isolated scratches, varying lengths and angles. No tiled textile opacity.
    path=Image.new('L',(n,n))
    pen=ImageDraw.Draw(path)
    rand=random.Random(seed+n)
    for j in range(max(60,int(n*.186))):
        x,y=rand.randrange(n),rand.randrange(n)
        a=rand.uniform(-2.9,3);l=n*rand.uniform(.0011,.079)**1.18
        pen.line([(x,y),(x+l*cos(a),y+l*sin(a))],fill=rand.randrange(44,206),width=1)
    return gaussian_filter(np.asarray(path,F)/255,.39)
def wood(key,source,tone,n=1024):
    print(key,flush=True)
    grain=ph(source,'Diffuse',n)
    grain=(grain-grain.mean())/grain.std()
    worn=scuffs(n,49)
    if key!='ebony':grain=grain.T
    smudge=acg('Smear001','Roughness',n)
    large=grunge(n)
    dust=C((N(n,n)-1.82)*2)*C(large+.33)
    a=col(tone)+T(grain)*col((7.2,5.6,4.6))+T(large)*col((7,6.7,5.4))+T(worn)*col((57,51,41))+T(dust)*35
    write(key,a)
    write(key,94+grain*3+large*20+worn*55+(smudge-smudge.mean())*110+dust*43,'rough')
    norm(key,grain*.025+N(n,n)*.009-worn*.124+dust*.054,1)
def metal(key,tone,n=512):
    print(key,flush=True)
    mark=grunge(n)
    rings=acg('Fingerprints001','Opacity',n)
    scratch=scuffs(n,117)
    tarnish=C((mark+.26*N(n,98)-.37)*2.1)
    grit=N(n,n)
    if key in ['brass','copper','nickel']:
        a=col(tone)+T(mark*8+grit*3-scratch*30)+T(tarnish)*(col((-48,-41,-24)) if key!='nickel' else col((-21,-28,-36)))
        write(key,72+mark*16+grit*6+rings*107+tarnish*95+scratch*48,'rough')
        write(key,238-tarnish*76,'metal')
    else:
        a=col(tone)+T(mark*4+grit*1.5)-T(C((grit-2.89)*1.4))*62-T(tarnish)*col((5,9,14))
        write(key,53+mark*7+tarnish*17+rings*65+scratch*34,'rough')
    write(key,a);norm(key,grit*.009+N(n,117)*.018-scratch*.13,1)
def fabric(name,scan,tone,n=512):
    print(name,flush=True)
    micro=ph(scan,'Diffuse',n);micro=(micro-micro.mean())/micro.std()
    field=grunge(n);stain=C((N(n,8)+field*.25-1.17)*.92)
    write(name,col(tone)+T(micro)*9.5+T(field*6)-T(stain)*col((4,9,16)))
    up=ph(scan,'nor_gl',n,'RGB')
    write(name,.69*up+.31*col((128,128,255)),'nor',True)
    write(name,191+micro*10+field*14,'rough')
def quilt():
    print('quilt',flush=True)
    n=2048
    y,x=np.indices((n,n),dtype=F)/n
    cloth=ph('rough_linen','Diffuse',n)
    cloth=(cloth-cloth.mean())/cloth.std()
    dx=grunge(n)*.001;dy=grunge(n)*.001
    X=(x+dx)*32;Y=(y+dy)*32
    a=X%1;b=Y%1
    ix=X.astype('i')%32;iy=Y.astype('i')%32
    h=np.minimum.reduce([a,b,1-a,1-b])
    # Eight-point Ohio stars, old dress prints alternating with muslin.
    fx=ix%4;fy=iy%4
    dark=((fx==1)|(fx==2))&((fy==1)|(fy==2))
    arms=((fx==1)|(fx==2))^((fy==1)|(fy==2))
    triangle=(np.where(fx<2,a,1-a)+np.where(fy<2,b,1-b))>1
    dark|=arms&triangle
    seam=np.minimum(h,np.where(arms,np.abs(np.where(fx<2,a,1-a)+np.where(fy<2,b,1-b)-1)*.707,1))
    palette=col([(124,52,44),(118,52,56),(100,49,54),(128,63,65),(115,58,43),(149,81,66),(118,58,48)])
    pale=col([(207,182,147),(221,196,165),(212,175,145),(199,175,145),(198,169,132)])
    colors=np.where(T(dark),palette[R.integers(0,len(palette),(32,32))[iy,ix]],pale[R.integers(0,len(pale),(32,32))[iy,ix]])
    flower=(np.sin(X*26)+np.cos(Y*31)+.8*np.cos(X*37+Y*37)+.75*np.sin(X*39-Y*36))
    pattern=C((flower-1.41)*2.4)*np.where(dark,31,-29)
    crease=np.exp(-(seam/.024)**2); stitches=(np.sin((X+Y)*72)>.14)*np.exp(-((h-.058)/.01)**2)
    relief=.28*np.sin(np.pi*a)*np.sin(np.pi*b)+.1*grunge(n)-.29*crease+.09*cloth+.12*stitches
    write('quilt',colors+T(pattern+cloth*6+grunge(n)*12-10*crease+stitches*12))
    norm('quilt',relief,1.6)
def lace():
    n=1024
    y,x=np.indices((n,n),dtype=F)/n
    def thread(z,th):return C((th-np.abs(z))*.86+.5)
    warp=np.minimum(abs(x*64-np.round(x*64)),abs(y*64-np.round(y*64)))
    net=thread(warp*16,.88)
    mask=Image.new('L',(n,n));d=ImageDraw.Draw(mask)
    def path(fn,count,w):
        pts=[fn(i/count*tau) for i in range(count+1)]
        d.line([(round(x*n),round(y*n)) for x,y in pts],255,width=w,joint='curve')
    for i in range(-1,3):
        for j in range(-1,3):
            cx=.25+i*.5;cy=.25+j*.5
            for k in range(8):
                t=k*tau/8
                a=cx+.095*cos(t);b=cy+.095*sin(t)
                for r in [.035,.025,.016]:
                    path(lambda p:(a+.061*cos(p)*cos(t)-r*sin(p)*sin(t),b+.061*cos(p)*sin(t)+r*sin(p)*cos(t)),36,8)
            for r in [.019,.03,.039,.178,.188]:
                path(lambda p:(cx+r*cos(p),cy+r*sin(p)),92,6)
            for s in [1,-1]:
                path(lambda p:(cx+.25*sin(p),cy+s*(.207+.017*cos(12*p))),128,9)
                path(lambda p:(cx+s*(.207+.017*cos(12*p)),cy+.25*sin(p)),128,7)
    edge=np.asarray(mask,dtype=F)/255
    alpha=np.maximum(net*.88,edge)
    thread_noise=12*np.cos((y+x)*n*1.8)+N(n,n)*7+grunge(n)*7
    write('lace',np.dstack([col((216,202,167))+T(thread_noise),alpha*255]),png=True)
    norm('lace',alpha*.33+edge*.67+thread_noise*.01,1.07)
def runner():
    w,h=1024,4096
    detail=resize(A/'other/met_rug/447487.jpg',w,h,'RGB')
    y,x=np.indices((h,w),dtype=F)
    nap=N(w,w,h);dirt=N(w,17,h)+N(w,93,h)*.26
    wear=C((.85+.24*dirt)*(np.exp(-((x/w-.38)/.193)**2)+.83*np.exp(-((x/w-.66)/.132)**2)))
    color=detail*.70+col((17,10,7))
    write('runner',color*(1-T(wear)*.35)+T(wear)*col((57,47,34))+T(nap*8+dirt*4))
    norm('runner',nap*.17-.15*wear+dirt*.11,1)
def art():
    for key in ['lily','wood','etchtrees','thicket','mountain','birds','cliff','forest']:
        a=resize(A/'props_tex/art'/f'{key}.jpg',512,1024 if key=='lily' else 512,'RGB')
        write(key,.82*a+col((14,8,3)))
if __name__=='__main__':
    wood('walnut','wood_table_worn',(86,48,28),2048)
    wood('burl','oak_veneer_05',(107,62,33),1024)
    wood('ebony','oak_veneer_01',(54,37,27),512)
    for k,t in [('brass',(179,135,76)),('nickel',(174,170,157)),('china',(225,218,197)),('enamel',(144,153,139)),('paint',(202,190,161)),('copper',(166,86,43))]:
        metal(k,t,512 if k!='copper' else 256)
    fabric('linen','rough_linen',(220,213,192),1024)
    fabric('dress','crepe_georgette',(48,45,55))
    fabric('velvet','knitted_fleece',(97,51,49))
    fabric('terry','terry_cloth',(194,173,146))
    fabric('wool','poly_wool_herringbone',(73,85,88))
    fabric('waffle','waffle_pique_cotton',(224,211,187))
    lace();quilt();runner();art()
