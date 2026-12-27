"""Original cutting tissue, viscose print, scorching and Opal's notes.
python -I blender/up/textiles3.py. Does not regenerate the story card or photos.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from surfaces import *
from pen import text,script,rnd
from PIL import ImageFont
rnd.seed(3226)
def tag(name,lines,holly=False):
    n=1024;h=512
    im=Image.new('L',(n,h),0)
    d=ImageDraw.Draw(im)
    for words,x,y,sz in lines:
        end=text(d,words,x,y,sz,width=1.25,drift=-.8,tremor=.17)
        assert end<n-6,(words,end)
    ink=gaussian_filter(np.asarray(im,F)/255,.93)
    Y,X=np.mgrid[:h,:n].astype(F)
    edge=np.minimum(np.minimum(X,n-X),np.minimum(Y,h-Y))
    base=col((229,211,175))+T(6*N(n,6,h)+3*N(n,40,h)+7*N(n,n,h)-34*np.exp(-edge/12))
    if holly:
        m=Image.new('RGB',(n,h),(222,210,179))
        p=ImageDraw.Draw(m)
        for x,y in [(828,89),(165,403)]:
            for ang in [.4,2.3,3.5]:
                p.polygon([(x+cos(ang)*a-sin(ang)*b,y+sin(ang)*a+cos(ang)*b) for a,b in [(0,0),(23,-20),(29,-14),(50,-29),(60,-18),(91,-5),(110,0),(68,8),(57,19),(31,13),(20,22)]],fill=(57,83,53))
            for j in range(3):
                a=j*2.094;b=x+cos(a)*16;c=y+sin(a)*16
                p.ellipse((b-14,c-14,b+14,c+14),fill=(146,41,26))
        base+=np.asarray(m,F)-col((222,210,179))
    else:
        for y in [212,404]:
            base-=T(32*np.exp(-((Y-y-.4*np.sin(X/192))/2.5)**2))*col((1.3,1,.48))
        base-=T(np.exp(-((X-.11*Y-347)/7)**2))*16
    write(name,base*(1-T(ink))+(col((32,44,65))+T(N(n,438,h))*9)*T(ink))
def tissue(name,no,part):
    n=1024
    im=Image.new('L',(n,n),0);p=ImageDraw.Draw(im)
    font=lambda s:ImageFont.truetype('times.ttf',s)
    p.rectangle([13,12,1011,1013],outline=210,width=2)
    for i in range(40):
        for x in [36,983]:p.line([x,24*i+41,x,24*i+54],180,2)
        for y in [40,977]:p.line([24*i+41,y,24*i+52,y],180,2)
    for x in [97,945]:
        for y in [195,222,804]:
            p.polygon([(x-12,y-10),(x,y+10),(x+12,y-10)],214)
    p.line([(343,143),(342,853)],193,3)
    for y,s in [(143,1),(853,-1)]:
        p.polygon([(343,y),(334,y+22*s),(351,y+22*s)],212)
    p.text((579,401),str(no),205,font=font(103),anchor='mm')
    p.text((579,492),part,205,font=font(38),anchor='mm')
    p.text((579,551),'CUT  TWO',207,font=font(24),anchor='mm')
    for y in [660,665,912]:
        p.line([(52,y),(969,y)],168,width=2)
    p.text((574,685),'LENGTHEN  OR  SHORTEN  HERE',202,font=font(20),anchor='mm')
    for x in [226,783]:
        p.line([(x-33,49),(x+3,282),(x+27,49)],200,width=2)
        p.ellipse((x-4,268,x+8,281),190)
    ink=gaussian_filter(np.asarray(im,F)/255,.66)
    Y,X=np.mgrid[:n,:n].astype(F)
    patina=3*N(n,32)+8*N(n,n)+8*N(n,5)
    for d in [Y+.012*X,X-.017*Y]:
        for i in range(1,4):
            dx=d-i*256+N(n,5)
            patina+=22*np.exp(-((dx+3)/5)**2)-20*np.exp(-(dx/4)**2)
    write(name,col((200,171,128))+T(patina-ink*137))
    norm(name,patina,.008)
def calico():
    n=1024
    im=Image.new('RGB',(n,n),(88,120,126));d=ImageDraw.Draw(im)
    for j in range(14):
        for i in range(14):
            a0=rng.random()*tau
            x,y=(i+.32+.43*(j%2))*n/14+rng.gauss(0,5),(j+.5)*n/14+rng.gauss(0,5)
            for a in [a0,a0+.8,a0-2.9]:
                d.polygon([(x+h*cos(a)-w*sin(a),y+h*sin(a)+w*cos(a)) for h,w in [(3,1),(14,-5),(32,-3),(26,3),(19,7)]],fill=(55,83,69))
                d.line([(x,y),(x+24*cos(a),y+24*sin(a))],(167,156,120),width=2)
            for k in range(2):
                f=1 if k==0 else .48
                X=x+k*23*cos(a0+2);Y=y+k*23*sin(a0+2)
                for l in range(6):
                    a=l*tau/6+a0
                    xx=X+f*10*cos(a);yy=Y+f*10*sin(a);r=f*rng.uniform(5,9)
                    d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(222,202,161) if (i+j)%3 else (172,95,78))
                d.ellipse((X-6*f,Y-6*f,X+6*f,Y+6*f),fill=(113,68,46))
                d.ellipse((X-3*f,Y-3*f,X+2*f,Y+2*f),fill=(232,166,86))
            d.ellipse((x-38,y-2,x-33,y+3),fill=(220,204,184))
    fiber=ph('rough_linen','Diffuse',n);fiber=(fiber-fiber.mean())/fiber.std()
    write('calico',gaussian_filter(np.asarray(im,F),(.78,.78,0))+T(fiber*8+4*N(n,n)+4*N(n,25)))
    norm('calico',fiber,.15)
    weave=ph('knitted_fleece','Diffuse',512)
    weave=(weave-weave.mean())/weave.std()
    write('tomato',col((153,43,33))+T(weave*8+N(512,21)*4+N(512,512)*3))
    norm('tomato',weave,.246)
    loops=ph('terry_cloth','Diffuse',512)
    loops=(loops-loops.mean())/loops.std()
    Y,X=np.mgrid[:512,:512].astype(F)
    for i,c in enumerate([(152,131,101),(159,98,76),(101,128,119)]):
        band=C((np.cos((X-69+18*i)/5)-.1)*2)*C((37-abs(X-69+18*i))/4)
        write('towel'+str(i),col(c)+T(loops*13+N(512,10)*4+N(512,512)*4+band*46))
        norm('towel'+str(i),loops,.211)
    crepe=ph('crepe_georgette','Diffuse',n)
    crepe=(crepe-crepe.mean())/crepe.std()
    Y,X=np.mgrid[:n,:n].astype(F)
    fern=abs(np.sin(X*.146+1.4*np.cos(Y*.063)))**18
    write('mourning',col((38,34,37))+T(crepe*4+2*N(n,17)+fern*5))
    norm('mourning',crepe+.68*fern,.177)
def scorch():
    n=1024;h=512
    Y,X=np.mgrid[:h,:n].astype(F)
    # Outline left by an iron, at a slight angle to the feed.
    x=X-642;y=Y-235;u=x*.966-y*.259;v=x*.259+y*.966
    d=np.maximum(abs(v)-72+((u+65)/18)**2*.72,-u-108)
    d=np.maximum(d,np.hypot((u+88)*.88,v)-76-np.maximum(u+88,0))
    d+=N(n,114,h)*1.2
    burn=(.27*C(.4-d/14)+.48*np.exp(-(d/6)**2)+.21*np.exp(-(d/21)**2))*(1+N(n,16,h)*.31)
    fiber=ph('rough_linen','Diffuse',n)[:h];fiber=(fiber-fiber.mean())/fiber.std()
    cloth=col((179,169,146))+T(fiber*7+N(n,18,h)*5+8*np.sin(X*.235)*np.cos(Y*.235))
    write('scorch',cloth-T(burn)*col((92,109,104)))
    norm('scorch',fiber,.14)
if __name__=='__main__':
    tag('hem',[('for me,',118,197,7.2),('hem 2 inches',86,385,6.42)])
    tag('yours',[('for you',122,320,10.6)],True)
    tag('ruth',[('Ruth',189,326,11.5)],True)
    tissue('tissue',3,'BODICE  FRONT');tissue('tissueB',5,'SLEEVE')
    calico();scorch()
