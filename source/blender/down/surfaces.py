"""Offline numerical material bakes for Principled. CC0 source files stay read only."""
import os
os.environ.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2')
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import numpy as np
from math import *
from random import Random
import shutil
here=Path(__file__).resolve().parent;tex=here/'tex'
assets=Path(os.environ.get('SITTING_UP_CC0', here.parents[1]/'downloads'/'CC0'))
ph=assets/'ph'; acg=assets/'other/ambientcg'
random=Random(365)
rng=np.random.default_rng(420)
def write(k,data):
    img=data if isinstance(data,Image.Image) else Image.fromarray(np.clip(data,0,255).astype('uint8'))
    if img.mode=='RGBA' or k.endswith('_n'):img.save(tex/(k+'.png'),compress_level=3)
    else:img.save(tex/(k+'.jpg'),quality=92,subsampling=0)
def field(w,h=None,n=1024):
    return np.array(Image.fromarray(rng.normal(0,1,(h or w,w)).astype('float32')).resize((n,n),Image.Resampling.BICUBIC))
def normal(k,H,strength):
    dx=(np.roll(H,-1,axis=1)-np.roll(H,1,axis=1))*strength
    dy=(np.roll(H,-1,axis=0)-np.roll(H,1,axis=0))*strength
    v=np.dstack([-dx,dy,np.ones_like(dx)])
    write(k+'_n',127.5*(1+v/np.sqrt((v*v).sum(axis=2,keepdims=True))))
def sample(file,n=1024):
    return np.asarray(Image.open(file).convert('L').resize((n,n)),dtype='float32')
def acgmap(name,suffix,n=1024):return sample(next((acg/name).glob('*_'+suffix+'.jpg')),n)
def phmap(name,suffix,n=1024):return sample(next((ph/name).glob('*_'+suffix+'_2k.jpg')),n)
def grain(x):return (x-x.mean())/max(1.,x.std())
def rgb(base,value):return np.maximum(.2,value)[:,:,None]*np.array(base,dtype='float32')
def surfaces():
    dirt=grain(acgmap('SurfaceImperfections003_2K','Color'))
    smear=grain(acgmap('Smear001_2K','Color'))
    fingers=grain(acgmap('Fingerprints001_2K','Color'))
    for k,col in [('walnut',(105,57,31)),('honey',(158,97,49)),('ebony',(59,35,23))]:
        src='oak_veneer_01' if k!='honey' else 'oak_veneer_05'
        v=grain(phmap(src,'Diffuse'))
        if np.abs(np.diff(v,axis=0)).mean()>np.abs(np.diff(v,axis=1)).mean():v=v.T
        figure=.15*v+.034*field(128,10)+.051*field(21,5)+.019*field(1024)
        stain=.038*dirt+.028*smear
        write(k,rgb(col,1+figure+stain))
        write(k+'_r',94+14*grain(phmap(src,'Rough'))+14*smear+7*fingers+8*dirt)
        normal(k,v+.25*dirt,.074)
    patina=.58*dirt+.31*field(9)+.22*field(31)+.17*field(94)+.09*field(1024)
    for k,col,rough in [('gold',(210,161,88),76),('bronze',(141,96,47),95),('chrome',(188,187,178),48),('iron',(50,45,39),98)]:
        ox=np.maximum(patina-.37,0)
        write(k,rgb(col,1-.095*patina-.18*ox+.037*field(1024)))
        write(k+'_r',rough+23*patina+14*smear+14*fingers)
        normal(k,patina,.09)
    wool=grain(phmap('poly_wool_herringbone','Diffuse'))
    for k,col,pattern in [('coat',(80,73,69),wool),('scarf',(118,32,33),wool),('lace',(234,216,188),grain(phmap('rough_linen','Diffuse'))),('leather',(108,66,44),grain(acgmap('Leather026_1K','Color')))]:
        v=.132*pattern+.055*field(14)+.032*field(1024)
        c=rgb(col,1+v)
        if k=='scarf':
            y,x=np.indices((1024,1024))
            t=(x%256<82).astype(float)+(y%256<82)
            c*=1-.34*t[:,:,None]
            c[(x%256<4)|(y%256<4)]=[182,139,85]
        write(k,c);normal(k,pattern,.12)
        write(k+'_r',(112 if k=='leather' else 212)+pattern*13+smear*15)
    for k,col,rough in [('yellow',(228,173,69),84),('cream',(215,204,173),86),('bone',(235,222,191),70),('shade',(239,206,155),142),('red',(127,34,31),94),('teal',(56,95,93),90)]:
        write(k,rgb(col,1+.019*dirt+.009*field(1024)+.012*smear))
        write(k+'_r',rough+15*fingers+11*smear+6*dirt)
        normal(k,dirt+field(1024)*.2,.021)
    write('glass_r',41+7*smear+9*dirt+8*fingers)
    write('plastic_r',34+smear*8+dirt*6)
    normal('plastic',field(26)+.24*field(60)+.13*field(128),.59)
    normal('rose',wool,.104)
    normal('runner',rng.normal(0,1,(4096,1024)).astype('float32'),.072)
    for k,source,basename in [('boots_wet','rubber_boots','rubber_boots_dirty'),('glasses','round_spectacles','round_spectacles'),('vase','ceramic_vase_02','ceramic_vase_02'),('apple','food_apple_01','food_apple_01'),('spoon','wooden_spoon','wooden_spoon'),('throw','throw_pillows_01','throw_pillows_01')]:
        files=ph/source/'textures'
        shutil.copyfile(files/(basename+'_diff_1k.'+('png' if k=='boots_wet' else 'jpg')),tex/(k+('.png' if k=='boots_wet' else '.jpg')))
        if k=='boots_wet':
            shutil.copyfile(files/'rubber_boots_dirty_nor_gl_1k.png',tex/'boots_wet_n.png')
            write('boots_wet_r',66+grain(sample(files/'rubber_boots_dirty_rough_1k.png'))*19+25*smear)
def font(size,name='times'):return ImageFont.truetype(name+'.ttf',size)
def faces():
    for k in ['dial','dial_mantel','dial_kitchen']:
        n=1024
        y,x=np.indices((n,n),dtype='float32');r=np.hypot(x-512,y-512)
        aging=.032*field(11)+.022*field(37)+.033*field(425)+.015*field(1024)
        aging-=np.clip((r-445)/90,0,1)**2*.31
        aged=rgb((229,210,169) if k=='dial' else (242,227,197),1+aging)
        brass=rgb((197,152,77),1+aging*1.45)
        if k=='dial':aged[(r<288)|(r>471)]=brass[(r<288)|(r>471)]
        img=Image.fromarray(aged.clip(0,255).astype('uint8'));d=ImageDraw.Draw(img)
        ink=(45,32,25); accent=(125,57,41)
        def circle(rad,weight=2,color=ink):d.ellipse([512-rad]*2+[512+rad]*2,outline=color,width=weight)
        for a in ([488,478,462,436,431,303,294,288,268,259,82,74] if k=='dial' else [475,470,420]):circle(a,3 if a in [478,431,294] else 2)
        def point(r,a):return 512+r*sin(a),512-r*cos(a)
        for i in range(60):
            a=i*pi/30
            d.line((point(437 if i%5 else 423,a),point(459,a)),fill=ink,width=3 if i%5 else 7)
            if not i%5:
                j=i//5
                if k=='dial':
                    label=['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI'][j]
                    stamp=Image.new('RGBA',(256,170))
                    ImageDraw.Draw(stamp).text((128,85),label,font=font(104),anchor='mm',fill=ink)
                    stamp=stamp.rotate(-i*6,resample=Image.Resampling.BICUBIC,expand=True)
                    px,py=point(370,a)
                    img.paste(stamp,(round(px-stamp.width/2),round(py-stamp.height/2)),stamp)
                else:d.text(point(351,a),str(j or 12),fill=ink,font=font(112,'georgia' if k=='dial_mantel' else 'GOTHICB'),anchor='mm')
        if k=='dial':
            for j in range(180):
                a=tau*j/180
                d.line((point(271,a),point(285,a+.008)),fill=accent,width=2)
            for j in range(30):
                pts=[point(229+22*cos(tau*i/48),tau*j/30+.092*sin(tau*i/48)) for i in range(49)]
                d.line(pts,fill=accent,width=2)
            d.text((512,381),'H A R R O W   &   S O N',font=font(24),anchor='mm',fill=ink)
            d.text((512,417),'Worcester',font=font(25,'timesi'),anchor='mm',fill=ink)
            d.text((512,650),'No.  3681',font=font(24,'timesi'),anchor='mm',fill=ink)
        else:d.text((512,340),'Briarfield',font=font(51,'FRSCRIPT'),anchor='mm',fill=accent)
        write(k,img);write(k+'_r',98-aging*95+field(15)*7)
def silver():
    n=2048
    y,x=np.indices((n,1024),dtype='float32')
    rim=np.minimum(np.minimum(x,1023-x),np.minimum(y,2047-y))
    m=.7*field(23,n=n)[:,:1024]+.4*field(64,n=n)[:,:1024]+.24*field(240,n=n)[:,:1024]+.32*field(1024,n=n)[:,:1024]
    fox=np.maximum(0,1-rim/55)**3
    chips=(m+fox*2.72>2.51)
    alpha=np.clip(fox*.32+np.maximum(m-.48,0)*fox*.42+chips*.75,0,1)
    alpha[rim>88]=0
    write('fox_decal',np.dstack([rgb((68,52,35),1+.24*m),255*alpha]))
    write('mirror_r',12+fox*35+np.abs(m)*4)
    write('mirror',rgb((235,239,232),1-.038*fox-.73*alpha))
    cracks=Image.new('RGBA',(1024,2048));d=ImageDraw.Draw(cracks)
    def fracture(x,y,a,length,depth):
        while length>0 and -8<x<1032 and -8<y<2056:
            step=random.uniform(6,36)
            direction=a+random.uniform(-.17,.17)
            X=x+step*cos(direction);Y=y+step*sin(direction)
            d.line((x,y,X,Y),fill=(17,22,21,201),width=3 if depth>1 else 1)
            d.line((x+1.6,y,X+1.6,Y),fill=(232,237,228,212 if depth else 143),width=2 if depth==2 else 1)
            if depth and random.random()<.105:fracture(X,Y,a+random.choice([-1,1])*random.uniform(.21,.94),length*random.random()*.53,depth-1)
            length-=step;x=X;y=Y;a+=random.uniform(-.075,.075)
    for i in range(17):fracture(492,774,i*tau/17+random.uniform(-.13,.13),1530 if i%3 else 335,2)
    for j in range(55):fracture(492,774,j*tau/55,random.uniform(12,122),1)
    write('cracks',cracks)
if __name__=='__main__':surfaces();faces();silver()
def accents():
    for k,col,rough in [('shadow',(34,30,29),153),('ink',(46,47,56),173),('cast',(66,64,61),116),('amber',(154,73,25),60),('paper',(225,211,184),198),('cranberry',(104,39,40),183),('leaves',(108,94,46),184),('ruby',(224,39,19),71),('water_wet',(71,50,35),25),('screen',(35,44,48),36),('bulb',(232,214,182),38),('pine',(64,99,72),113),('sage',(96,102,71),125),('wax',(227,209,168),89),('navy',(42,43,56),139)]:
        v=.045*field(6,n=256)+.022*field(40,n=256)+.048*field(256,n=256)
        write(k,rgb(col,1+v));write(k+'_r',rough+v*86)
    y,x=np.indices((512,512),dtype='float32')
    grid=((x%16<3)|(y%16<3))
    lobe=(np.sin(x*pi/64)**2*np.sin(y*pi/64)**2)
    lace=grid|((x%8<4)&(lobe>.28))|(lobe>.72)
    write('net_cut',np.dstack([rgb((219,205,178),1+field(512,n=512)*.06),255*lace]))
    write('mirror_r',4+np.abs(field(270))*1.6+np.abs(field(24))*1.8)
    write('oilcloth_r',94+field(13)*10+field(580)*7)
    normal('oilcloth',field(512)*.4+field(100),.045)
    normal('blanket',grain(phmap('poly_wool_herringbone','Diffuse')),.21)
if __name__=='__main__':
    accents()
    import sys
    sys.path.insert(0,str(here))
    from finish import finish
    finish()
