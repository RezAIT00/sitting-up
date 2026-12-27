"""Embossed lettering and the piecework in the room. All paths authored here."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
from pen import script
def emboss(d,label,x,y,h,th):
    charwidth=[script[ch][0] for ch in label]
    xx=x-(sum(charwidth)+2.1*(len(label)-1))*h/40
    for i,ch in enumerate(label):
        paths=script[ch][1]
        for stroke in paths.split('|'):
            if not stroke:continue
            pts=[]
            for p in stroke.split():
                a,b=map(float,p.split(','))
                pts.append((round(xx+a*h/20),round(y+b*h/20)))
            d.line(pts,fill=237,width=th,joint='curve')
        xx+=(charwidth[i]+2.1)*h/20
def cent():
    n=512
    im=Image.new('L',(n,n),30);d=ImageDraw.Draw(im)
    for i in range(2):
        d.ellipse((12+i*6,12+i*6,499-i*6,499-i*6),outline=235 if not i else 109,width=5)
    emboss(d,'ONE',256,188,63,9)
    emboss(d,'CENT',256,257,57,8)
    emboss(d,'UNITED STATES',256,308,21,4)
    emboss(d,'OF AMERICA',256,339,21,4)
    for s in [1,-1]:
        def wheat(t):return 256+s*200*np.cos(1.22*t),255-207*np.sin(t*1.13)
        d.line([wheat(t/100) for t in range(-110,75)],fill=216,width=5)
        for j in range(12):
            x,y=wheat(j*.078-.21)
            for k in [-1,1]:
                d.polygon([(x,y),(x+s*k*16,y-20),(x+s*k*21,y-38),(x+s*k*8,y-24)],fill=191)
    H=gaussian_filter(np.asarray(im,F)/255,1.7)
    patina=grunge(n);spots=C((patina+N(n,n)*.18-.237)*1.45)
    raw=R.normal(size=(n,n)).astype(F)
    wear=H*C(1.21+patina*.51)
    write('cent',col((137,73,44))+T(patina*14+raw*6+wear*35)-T(spots)*col((50,23,11)))
    write('cent',92+raw*8+patina*32-wear*31,'rough')
    norm('cent',wear*2.27+raw*.039+patina*.073,1.7)
def pill():
    im=Image.new('L',(1024,256),0);d=ImageDraw.Draw(im)
    for i,ch in enumerate('SMTWTFS'):
        emboss(d,ch,round((i+.5)*1024/7),159,69,9)
    raw=R.normal(size=(256,1024))
    a=np.asarray(im,F)/255
    write('week',col((61,124,154))+T(a*132+raw*4+N(1024,35,256)*3))
    norm('week',a*.15+raw*.04,1)
def mat():
    n=1024
    y,x=np.indices((n,n),dtype=F)/n
    X=x-.5;Y=y-.5
    dist=np.sqrt(X*X+Y*Y)
    angle=np.arctan2(X,Y)
    r=(dist+.0015*N(n,9))*58+angle/pi*.5
    ridges=np.cos(tau*r)
    rough=N(n,n);thread=np.sin(4*r+np.floor(4+dist*480)*angle+rough*.3+N(n,42)*.4)
    ink=col([(99,51,46),(139,102,73),(160,129,98),(73,60,47),(128,71,53),(161,139,110),(72,78,72),(73,68,58),(108,61,46)])
    dye=ink[(np.round(r+.12*thread).astype('i')%len(ink))]
    write('braid',dye+T(rough*9+N(n,36)*8+thread*17+ridges*11))
    norm('braid',ridges*.86+thread*.39+rough*.146,1.19)
def paisley():
    n=1024
    y,x=np.indices((n,n),dtype=F)/n
    px=np.sin(2*pi*x*8);py=np.cos(2*pi*y*8+.22*px)
    shape=px*py+np.cos(8*pi*(x+y))*.52+.5*np.cos(16*pi*(x-y))
    body=grunge(n)
    pattern=col((144,92,72))+T(C(shape*7-3))*col((49,73,57))-T(C(-shape*5-1.9))*col((59,22,11))+T(body*13)
    write('brocade',pattern)
    norm('brocade',body*.28+N(n,n)*.12+shape*.32,1.22)
cent();pill();mat();paisley()
