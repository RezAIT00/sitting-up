"""Stock for the nightstand and the vanity."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
from PIL import ImageFont
n=512
y,x=np.indices((n,n),dtype=F)/n
gold=grunge(n)
dust=N(n,n)
polish=N(n,218)
spots=C((gold*1.25+polish*.36+N(n,38)*.34-1.13)*1.91)
oxide=C((gold+N(n,9)*.31+.2*dust-.13)*.84)
turn=np.tile(R.normal(0,1,(n,1)).astype(F),(1,n))
gouge=scuffs(n,513)
write('spun',col((192,152,88))+T(7*gold+2*dust+turn*2.9-gouge*16)-T(spots)*col((71,57,42))-T(oxide)*col((40,41,25)))
write('spun',61+turn*6+spots*52+oxide*48+dust*4+gold*13+acg('Fingerprints001','Opacity',n)*48,'rough')
write('spun',235-oxide*46-spots*60,'metal')
norm('spun',gold*.013+turn*.016+spots*.015+dust*.008-gouge*.093,.84)
for key,base in [('smoulder',(39,32,25)),('stearin',(218,191,137)),('wickglow',(245,206,145)),('melt',(202,167,94)),('ivory',(231,222,194)),('acrylic',(166,74,71)),('rim',(165,171,164)),('oxidized',(68,48,29)),('sepia',(99,69,46)),('cardigan',(119,104,76)),('stool',(151,154,147)),('webbing',(111,108,94)),('clothblue',(72,85,107))]:
    shade=grunge(256)
    write(key,col(base)+T(shade*6+N(256,256)*2))
    if key in ('acrylic','stearin','cardigan','clothblue','webbing'):norm(key,shade*.03+N(256,256)*(.014 if key in ('acrylic','stearin') else .092),1)
def plate(key,lines,base,ink):
    im=Image.new('RGB',(512,512),base);pen=ImageDraw.Draw(im)
    pen.rectangle((18,18,493,493),outline=ink,width=6)
    pen.rectangle((29,29,482,482),outline=ink,width=2)
    for word,cy,size in lines:
        pen.text((256,cy),word,fill=ink,font=ImageFont.truetype('georgiab.ttf',size),anchor='mm')
    write(key,np.asarray(im,F)+T(grunge(512)*10+N(512,512)*2))
plate('hymnal',[('HYMNS',152,78),('OF FAITH',219,38),('1907',411,23)],(76,39,36),(184,143,77))
plate('balm',[('ROSE',178,69),('HAND',288,81),('CREAM',372,62)],(216,204,178),(130,64,61))


falloff=np.clip(1-y,.0,1)**3.75
write('wick',col((15,10,7))+T(falloff)*col((240,135,46)),'emission')
for k,tone in enumerate([(224,220,203),(189,179,151),(204,203,181),(195,201,196),(214,195,181),(198,188,164)]):
    wear=grunge(512)
    shade=C(.57+wear*.32+N(n,17)*.16)
    band=np.exp(-((y-.5)/.121)**2)
    fibre=N(n,n)
    color=col(tone)+T(wear*7+fibre*2.7)-T(band*shade)*col((18,23,33))
    if k in (3,4,5):
        for yy in [.332,.34,.364]:
            color-=T(np.exp(-((y-yy)/.0028)**2))*col((36,51,42))
    write('fold'+str(k),color)
norm('fold0',grunge(n)*.054+N(n,n)*.067+N(n,88)*.016,1)


# December on a local feed store's bird calendar. No printed year.
im=Image.new('RGB',(512,1024),(223,210,181))
pic=Image.open(OUT/'birds_col.jpg').convert('RGB').resize((490,416),Image.Resampling.LANCZOS)
im.paste(pic,(11,14));p=ImageDraw.Draw(im)
coffee=(66,45,32);red=(120,44,35)
def gtext(pos,txt,size=21,c=coffee):
    p.text(pos,txt,anchor='mm',font=ImageFont.truetype('georgiab.ttf',size),fill=c)
gtext((256,465),'DECEMBER',48,red)
for i,a in enumerate('S M T W T F S'.split()):gtext((48+i*69,522),a,25,red if i==0 else coffee)
for k in range(8):p.line((14+k*69,542,14+k*69,945),fill=(134,118,95),width=1)
for k in range(6):p.line((14,542+80*k,497,542+80*k),fill=(134,118,95),width=1)
for i in range(1,32):
    row,day=divmod(i,7)
    gtext((48+69*day,575+row*80),str(i),31,red if day==0 else coffee)
for k in range(2):
    p.ellipse((361+k*3,708+k,425,767),outline=(46,57,82),width=2)
gtext((256,980),'HILL & SON  \u2022  FEED AND SEED',23,red)
write('jan',np.asarray(im,F)+T(N(512,512,1024)*3))
# Fine trails of face powder, a crescent left by the container, and old furniture impressions.
t=np.arange(512,dtype=F)/512-.5
v,u=np.meshgrid(t,t,indexing='ij')
r=np.hypot(u,v);noise=N(512,512)
grain=grunge(512);clumps=C(.3+grain+.28*noise)
powder=C((.49-np.hypot(u*1.10,v*1.34))*4.2)**2*clumps
powder+=C(.51+grain*.55)*np.exp(-((np.hypot(u-.134,v-.017)-.238)/.014)**2)
write('powder',np.dstack([col((224,193,161))+T(grain*9+noise*7),211*C(powder)]),'col',True)
ring=np.exp(-((r-.315)/.066)**2)*(.53+.14*grain)
write('dent',np.dstack([col((51,37,26))+T(grain*12+noise*6),C(ring+C((.32-r)*53)*.3)*156]),'col',True)

