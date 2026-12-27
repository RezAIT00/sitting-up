"""Build the spatial wear layer at 200 texels/metre. Pre-filter normal detail for the web."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
from pen import text
def age():
    n=512
    y,x=np.indices((n,n),dtype=F)/n
    cloud=grunge(n)
    streak=N(n,20)*.46+N(n,137)*.23
    hand=acg('Fingerprints001','Opacity',n)
    patches=N(n,13)
    warmth=cloud*7+streak*6
    age=col((128,128,128))+T(warmth)+T(patches)*col((.5,1,2))
    write('patina',np.dstack([age,127+cloud*14+hand*31+patches*8]),png=True)
    # Fine glaze lines, water tide marks, coffee staining at the back of a wooden table top.
    n=1024
    y,x=np.indices((n,n),dtype=F)/n
    wear=grunge(n)
    base=ph('wood_table_worn','Diffuse',n)
    a=(base-base.mean())/base.std()
    f=acg('Fingerprints001','Opacity',n);s=scuffs(n,211)
    grain=R.normal(size=(n,n)).astype(F)
    edge=np.minimum.reduce((x,1-x,y,1-y))
    rubbed=C(np.exp(-edge/.025)*(1.1+N(n,53)*.42+grain*.21))
    chips=C((rubbed-.65+N(n,96)*.14)*4.7)
    rings=0
    for cx,cy,r in [( .236,.783,.081),(.242,.778,.09),(.587,.349,.075),(.865,.724,.117)]:
        d=np.sqrt((x-cx)**2+(y-cy)**2)+grain*.00062
        rings=rings+(np.exp(-((d-r)/.0025)**2)+.29*np.exp(-((d-r)/.01)**2))*C(N(n,8)+.43)
    color=col((98,57,32))+T(a)*col((7,5,4))+T(8*wear+grain*2+21*rings+19*rubbed+55*chips+31*s)
    write('top',color)
    write('top',87+13*a+wear*18+f*41+rings*46+chips*41-rubbed*16,'rough')
    norm('top',a*.027+wear*.015+grain*.014-chips*.374-s*.29,.93)
    # Hand soap residue and rusty water line behind sink.
    n=512
    y,x=np.indices((n,n),dtype=F)/n
    st=grunge(n)
    drips=np.asarray(Image.fromarray(R.normal(size=(16,128)).astype(F)).resize((n,n),Image.Resampling.BICUBIC))
    pat=C((np.exp(-((y-.798)/.028)**2)+.47*np.exp(-((y-.46)/.024)**2))*(st+.73)+drips*.14*st)
    grime=C((st+.29*N(n,n)-.62)*2)
    write('sink',col((221,213,191))+T(st*6)-T(grime)*col((9,14,22))-T(pat)*col((43,51,50)))
    write('sink',65+st*13+grime*34+pat*45,'rough')
    norm('sink',N(n,n)*.021+drips*.083-pat*.11,1.13)
    # Reused tideline from water condensing under the seam of an old undyed shower curtain.
    n=2048
    y,x=np.indices((n,n),dtype=F)/n
    st=grunge(n)
    waffle=np.tile(ph('waffle_pique_cotton','Diffuse',n//2),(2,2))
    dirt=C(.5+st)*np.exp(-((y-.964)/.077)**2)
    stripe=np.exp(-((y-.273)/.0019)**2)+np.exp(-((y-.282)/.002)**2)+np.exp(-((y-.307)/.006)**2)
    write('shower',col((209,199,174))+T(st*7+4*(waffle-waffle.mean())/waffle.std())-T(dirt)*col((39,42,39))-T(stripe)*col((64,44,32)))
    write('shower',ph('waffle_pique_cotton','nor_gl',1024,'RGB'),'nor',True)
    # Tiny individually printed textures cost surprisingly little and hold up at arm's length.
    for key,tone in [('ink',(39,36,32)),('amber',(101,46,22)),('wax',(241,218,165)),('mint',(111,140,137)),('rose',(159,104,92)),('bone',(229,212,185)),('shell',(202,184,157)),('gum',(171,93,86)),('pages',(194,174,137))]:
        write(key,col(tone)+T(grunge(256)*9+N(256,256)*2.7))
def lower():
    for k,s in {'walnut':1024,'quilt':1024,'braid':512,'brocade':512,'lace':512,'burl':512,'runner':1024,'shower':512,'top':512,'cent':256}.items():
        p=OUT/f'{k}_nor.png'
        im=Image.open(p)
        h,w=im.height,im.width
        im=im.resize((int(w/max(w,h)*s),int(h/max(w,h)*s)),Image.Resampling.BILINEAR)
        im.save(OUT/f'{k}_detail.png')
    # Sheet in the linen closet.
    pad=Image.new('L',(1024,256));d=ImageDraw.Draw(pad)
    text(d,'good ones',118,158,5.87,.24,1.04,1.25,drift=1.82)
    write('tag',col((217,198,162))+T(N(1024,1024,256)*3)-T(np.asarray(pad,F)/255)*col((185,162,88)))
age();lower()
