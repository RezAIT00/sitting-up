"""Opal's pen. Authored stroke paths, irregular hand pressure, age tremor and paper grain.
python -I blender/up/pen.py
"""
from pathlib import Path
import json,random,math
from math import sin,cos,pi,exp
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
root=Path(__file__).resolve().parents[2]
dest=root/'game/assets/paper'
# Character advances, then interpolated nib positions, in x heights of ten units.
script={
'a':(12,'0,-3 3,-8 7,-10 9,-8 7,-10 3,-9 1,-5 1,-1 4,0 8,-3 9,-9 8,-3 9,0 12,-3'),
'b':(11,'0,-3 4,-12 6,-19 4,-20 2,-15 1,-6 1,-1 4,0 8,-2 9,-7 7,-10 5,-8 7,-6 11,-7'),
'c':(11,'0,-3 2,-8 5,-10 7,-9 7,-7 7,-9 5,-10 2,-8 1,-3 2,0 6,0 11,-3'),
'd':(12,'0,-3 3,-8 6,-10 9,-8 6,-10 2,-8 1,-3 2,0 6,-1 9,-7 11,-21 9,-12 8,-4 9,0 12,-3'),
'e':(9,'0,-3 6,-7 6,-10 3,-9 1,-5 2,-1 5,0 9,-3'),
'f':(9,'0,-3 5,-11 7,-18 5,-21 2,-17 2,-6 4,6 3,11 1,10 0,6 2,0 5,-3 9,-4'),
'g':(12,'0,-3 4,-9 7,-10 9,-8 6,-10 2,-8 1,-4 2,0 5,0 9,-6 9,-10 8,1 8,8 6,12 2,13 0,10 3,6 12,-3'),
'h':(12,'0,-3 5,-14 5,-20 3,-19 2,-14 1,0 3,-6 6,-10 9,-9 9,-2 10,0 12,-3'),
'i':(6,'0,-3 3,-10 2,-4 3,0 6,-3|3,-15 3.4,-16'),
'j':(6,'0,-3 3,-9 3,-2 3,7 1,11 -3,11 -4,9 0,4 6,-3|3,-15 3,-16'),
'k':(12,'0,-3 5,-13 6,-20 4,-20 2,-15 1,0 2,-5 6,-10 9,-10 10,-8 7,-5 4,-5 7,-4 9,0 12,-3'),
'l':(7,'0,-3 5,-13 6,-19 4,-21 2,-16 1,-7 2,-1 4,0 7,-3'),
'm':(18,'0,-3 2,-9 2,-1 4,-7 7,-10 8,-8 8,-1 10,-7 13,-10 15,-8 14,-2 15,0 18,-3'),
'n':(12,'0,-3 2,-10 2,0 4,-6 7,-10 9,-9 9,-2 10,0 12,-3'),
'o':(11,'0,-3 2,-8 6,-10 8,-8 6,-10 2,-8 1,-3 3,0 6,0 9,-5 8,-9 6,-10 7,-7 11,-6'),
'p':(11,'0,-3 3,-11 2,7 1,11 2,-4 5,-9 8,-10 10,-7 9,-2 6,0 4,-1 5,-2 8,0 11,-3'),
'q':(11,'0,-3 3,-9 7,-10 9,-8 6,-10 2,-8 1,-3 3,0 7,-2 9,-9 8,0 8,10 10,5 11,-3'),
'r':(9,'0,-3 3,-9 3,-11 2,-9 4,-8 7,-9 6,-4 6,0 9,-3'),
's':(10,'0,-3 5,-9 5,-11 5,-9 8,-4 7,-1 4,0 1,-1 3,-2 6,0 10,-3'),
't':(8,'0,-3 3,-11 4,-17 2,-6 3,-1 5,0 8,-3|-1,-10 8,-11'),
'u':(12,'0,-3 3,-10 2,-2 3,0 6,-1 9,-7 9,-10 8,-3 9,0 12,-3'),
'v':(11,'0,-3 2,-10 3,-4 5,0 8,-3 10,-9 9,-10 8,-8 11,-6'),
'w':(16,'0,-3 2,-10 2,-3 4,0 7,-4 8,-9 8,-3 10,0 13,-3 15,-9 14,-10 13,-8 16,-6'),
'x':(11,'0,-3 2,-9 4,-9 7,-1 9,0 11,-3|10,-10 1,0'),
'y':(12,'0,-3 3,-10 2,-3 3,0 6,-1 9,-7 9,-10 9,-1 8,8 6,12 2,12 1,9 4,5 12,-3'),
'z':(10,'0,-3 4,-9 8,-9 8,-6 4,-3 8,-4 9,-1 7,5 3,11 0,11 1,7 10,-3'),
'A':(17,'-1,-1 1,0 5,-8 10,-20 11,-19 13,-5 15,0|2,-7 14,-8'),
'B':(17,'2,0 3,-19|0,-16 5,-20 12,-20 15,-17 13,-12 6,-10 12,-10 15,-7 14,-3 9,0 4,-1'),
'C':(17,'14,-14 15,-19 12,-21 7,-20 2,-14 1,-6 3,-1 9,0 15,-5'),
'D':(18,'2,0 3,-18|0,-15 2,-19 8,-21 15,-18 17,-12 15,-5 10,-1 4,0 1,-1 6,-3'),
'E':(15,'14,-20 3,-20 2,-18 2,-2 3,0 14,-1|2,-10 12,-11'),
'F':(15,'2,0 3,-19|-1,-19 14,-20|1,-10 12,-11'),
'G':(18,'15,-15 13,-20 8,-20 3,-15 2,-7 4,-1 10,0 15,-4 15,-10 9,-9|15,-10 16,0'),
'H':(18,'3,-20 2,0|15,-20 15,0|1,-9 16,-11'),
'I':(10,'0,-19 9,-20|5,-19 4,0|0,0 9,-1'),
'J':(15,'3,-18 14,-20|11,-20 10,-4 8,0 2,0 0,-5'),
'K':(17,'2,-19 2,0|15,-20 3,-9 7,-10 15,0'),
'L':(15,'3,-20 2,-4 2,0 14,-1'),
'M':(22,'1,0 3,-19 4,-20 9,-4 11,-7 18,-20 18,-11 20,0'),
'N':(18,'2,0 3,-20 6,-16 15,-1 16,-4 16,-21'),
'O':(18,'9,-20 4,-18 1,-12 2,-4 6,0 12,-1 16,-8 16,-16 13,-20 8,-20'),
'P':(16,'2,0 3,-18|0,-15 4,-20 11,-20 15,-16 13,-11 6,-9 3,-10'),
'Q':(18,'8,-20 3,-17 1,-10 3,-2 8,0 14,-3 16,-11 14,-19 8,-20|10,-6 18,3'),
'R':(17,'2,0 3,-19|0,-17 6,-20 13,-19 14,-14 10,-10 4,-9 9,-8 15,0'),
'S':(15,'13,-15 14,-19 10,-21 4,-19 2,-15 5,-11 11,-8 13,-4 10,0 4,0 1,-3 2,-5'),
'T':(16,'-1,-19 5,-20 16,-20|8,-20 7,0'),
'U':(18,'2,-20 1,-7 4,-1 9,0 14,-4 16,-20'),
'V':(17,'1,-20 6,0 15,-20'),
'W':(24,'1,-19 5,0 8,-3 12,-14 16,0 22,-21'),
'X':(17,'2,-20 15,0|15,-20 2,0'),
'Y':(16,'0,-20 7,-9 15,-20|7,-9 7,0'),
'Z':(16,'2,-20 15,-20 1,0 15,-1'),
'1':(13,'2,-14 7,-19 7,0'),
'2':(14,'1,-13 3,-18 8,-19 12,-16 11,-11 2,-1 5,0 13,-1'),
'3':(14,'1,-16 5,-19 10,-18 12,-14 9,-10 6,-10 10,-10 12,-6 9,-1 4,0 1,-3'),
'4':(15,'8,-20 1,-6 14,-7|10,-17 10,0'),
'5':(14,'13,-19 4,-19 3,-10 9,-11 12,-7 11,-2 6,0 1,-2'),
'.':(6,'2,-1 2.45,-.25 3,-1'),
',':(6,'3,-1 3,1 1,4'),
"'":(7,'1,-20 -.35,-14'),
' ':(10,''),
}
rnd=random.Random(5917)
noise=np.random.default_rng(481)
def g(d):return rnd.gauss(0,d)
alternates={
    'e':['0,-3 4,-6 7,-9 5,-10 2,-8 1,-3 3,0 8,-2','0,-3 3,-4 5,-7 4,-10 2,-9 1,-6 1,-2 4,0 9,-4','0,-4 5,-6 6,-8 4,-9 2,-8 1,-5 2,-1 6,-1 9,-3'],
    'n':['0,-4 2,-9 1,-2 3,-6 7,-10 8,-9 8,-4 9,-1 11,-2','0,-4 2,-10 3,-7 2,-1 4,-8 7,-10 9,-7 8,-3 10,0 12,-4'],
    's':['0,-3 4,-8 6,-10 6,-8 7,-3 5,-1 2,-1 1,-2 4,-1 10,-3'],
    't':['0,-3 4,-14 3,-17 2,-4 3,-1 6,-2 8,-4|-2,-10 5,-10 8,-9'],
    'l':['0,-3 5,-10 5,-18 4,-19 2,-16 2,-2 4,0 7,-2','0,-3 3,-11 4,-19 3,-18 1,-6 2,-2 4,-1 7,-3'],
    'r':['0,-4 2,-7 3,-11 3,-9 7,-10 8,-8 6,-4 6,-1 9,-4'],
    'o':['0,-3 3,-8 7,-9 5,-10 2,-7 1,-3 2,0 6,-1 8,-4 8,-7 7,-10 7,-7 11,-5']
}
def roller(draw,pts,width,shake=.16):
    pts=np.array(pts);prior=None;phase=rnd.random()*6.28
    sx,sy=0,0;fade=0
    for j in range(len(pts)-1):
        a,b,c,d=pts[max(j-1,0)],pts[j],pts[j+1],pts[min(len(pts)-1,j+2)]
        steps=max(4,round(math.dist(b,c)/max(1.6,.318*width)))
        for i in range(steps):
            t=i/steps
            p=.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t)
            phase+=.77+g(.13)
            sx=.76*sx+g(.36);sy=.81*sy+g(.35)
            p=(p[0]+shake*(.54*sin(phase)+sx),p[1]+shake*(.46*cos(phase*1.137)+sy))
            if prior is not None:
                flow=.79+.15*sin(phase*.131)+.082*cos(phase*.039)+.21*(p[1]>prior[1])+g(.053)
                if rnd.random()<.007:fade=rnd.randint(2,5)
                if fade>0:flow*=.42;fade-=1
                ink=round(min(255,max(74,177+34*sin(phase*.116)+g(11)+36*flow)))
                w=max(1,round(width*flow))
                draw.line((prior,p),fill=ink,width=w)
                if rnd.random()<.0037:
                    r=width*rnd.uniform(.48,.83)
                    draw.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=244)
            prior=p
def text(draw,phrase,x,base,sz,slant=.274,width=1,stretch=1,join=True,drift=0,tremor=.21):
    advance=0;last=None;phi=rnd.random()*6.28
    for idx,c in enumerate(phrase):
        adv,paths=script[c]
        if c in alternates:paths=rnd.choice([paths]+alternates[c])
        fall=.54*sin(advance*.073+phi)+.61*sin(advance*.023+phi)+g(.35)+drift*idx/len(phrase)
        slope=slant+g(.091);aspect=1+g(.102);sy=1+g(.112)
        after=None
        for j,st in enumerate(paths.split('|')):
            if not st:continue
            pts=[]
            for pt in st.split():
                u,v=map(float,pt.split(','))
                pts.append((x+sz*stretch*(advance+aspect*u-slope*v+g(.233)),base+sz*(v*sy+fall+g(.259))))
            if not j and c.islower() and last and join and rnd.random()>.14:pts.insert(0,last)
            if not j and c.islower():after=pts[-1]
            roller(draw,pts,sz*width*rnd.uniform(.83,1.11),sz*tremor)
            if 'ALL' in phrase and phrase.index('ALL')<=idx<phrase.index('ALL')+3:
                roller(draw,[(x1+sz*(.37+g(.32)),y1+sz*(.47+g(.22))) for x1,y1 in pts],sz*width*.857,sz*tremor)
        last=after
        advance+=adv*aspect+(1.32 if c.isupper() else .14)+g(.55)
    return x+advance*sz*stretch
def field(w,h,x,y):
    a=noise.normal(0,1,(y,x)).astype('float32')
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def card(back=False):
    global impressions
    w,h=1536,1024
    yy,xx=np.mgrid[:h,:w].astype('float32')
    if back:xx=w-xx
    raw=field(w,h,w,h);mid=field(w,h,337,243)
    paper=(np.array([232,219,188],np.float32)+(raw*4+mid*2.1+field(w,h,29,19)*2.2+field(w,h,6,5)*3)[:,:,None])
    margin=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))
    age=np.exp(-margin/22)*(.8+field(w,h,35,33)*.33)+np.exp(-margin/4)*1.5
    age+=np.exp(-((xx+yy-1540)/7)**2)*np.clip((xx-1375)/100,0,1)
    for x,y,rx,ry in [(173,863,101,85),(269,901,16,19),(317,932,7,8),(89,795,23,36),(1194,151,31,18),(922,31,7,11)]:
        rad=np.sqrt(((xx-x)/rx)**2+((yy-y)/ry)**2)+mid*.012+field(w,h,86,66)*.045+field(w,h,31,23)*.086
        f=.7*np.clip((1-rad)*5,0,1)+.33*np.exp(-((rad-.92)/.066)**2)
        age+=f
    paper-=age[:,:,None]*np.array([25,34,42],np.float32)
    if not back:
        for k in range(9):
            y=158+k*108
            d=np.exp(-((yy-y+.16*sin(k)+.19*mid)/1.17)**2)
            paper-=d[:,:,None]*np.array([4,63,53] if k==0 else [60,29,3],np.float32)
    ink=Image.new('L',(w*2,h*2))
    d=ImageDraw.Draw(ink)
    lines=[]
    if not back:
        text(d,'WHEN I GO',981,246,7.92,.081,1.031,1.035)
        roller(d,[(967,275),(1281,266),(1716,269),(2085,261)],5,1)
        for n,phrase in enumerate(['Stop the clocks.','Cover the mirrors. ALL of them.','Pennies on my eyes.','Turn our pictures down.',"Sit with me till it's light.","Don't leave me by myself."]):
            b=496+n*216+g(7)
            drift=[3.5,6.7,4.6,3.9,5.7,6.2][n]
            if n<5:text(d,str(n+1)+'.',176+g(9),b,7.44,.114,.91)
            end=text(d,phrase,354+g(16) if n<5 else 439,b,7.11,.232,.954,.993,drift=drift)
            lines.append(dict(id=min(n+1,5),x0=round((161 if n<5 else 397)/(2*w),4),y0=round((b-32)/(2*h),4),x1=round((end+27)/(2*w),4),y1=round((b-38+7.11*drift)/(2*h),4)))
        text(d,'Nana',2035,1937,10.84,.332,.68,1.111)
        (dest/'card.json').write_text(json.dumps(dict(lines=lines),indent=2)+'\n')
    else:
        text(d,"If I get up,",441,880,15.72,.17,.51,.981,drift=4.8,tremor=.271)
        text(d,"it isn't me.",626,1370,16.85,.221,.477,1.02,drift=7.5,tremor=.266)
        # The original ballpoint displaced the paper. Raking light picks up the reverse.
        embossed=np.asarray(impressions,np.float32)[:,::-1]/255
        relief=np.roll(embossed,1,axis=0)-np.roll(embossed,-1,axis=0)
        paper+=(relief*33-embossed*6)[:,:,None]
    if not back:impressions=ink.resize((w,h),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(1.21))
    alpha=np.asarray(ink.resize((w,h),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.45)),np.float32)/255
    k=np.clip(alpha*(1.041+raw*.062+mid*.069),0,1)[:,:,None]
    if back:k*=.781
    paper=paper*(1-k)+k*np.array([49,35,36] if back else [20,36,80],np.float32)
    path=dest/('card_back.png' if back else 'card_front.png')
    Image.fromarray(np.clip(paper,0,255).astype('uint8')).save(path)
def strip(names,path):
    width=1024
    mask=Image.new('L',(width*2,len(names)*512));d=ImageDraw.Draw(mask)
    for k,name in enumerate(names):
        glyph=Image.new('L',(width*2,1024))
        text(ImageDraw.Draw(glyph),name,112,560,11.576,.251,.98,1.22)
        l,t,r,b=glyph.getbbox()
        pad=26
        assert r<width*2-pad and l>pad and b-t<=512-2*pad
        ofs=max(pad-t,min(-256,512-pad-b))
        mask.paste(glyph,(0,512*k+ofs),glyph)
    ink=Image.new('RGBA',mask.size,(24,36,75,0));ink.putalpha(mask)
    ink.resize((width,len(names)*256),Image.Resampling.LANCZOS).save(dest/path)
if __name__=='__main__':
    card();card(True)
    strip('Main Hall Parlor Range Icebox Laundry Up Bath Cellar Spare'.split(),'breakers.png')
def tape(name,id):
    w,h=1024,256
    mask=Image.new('L',(2048,512));d=ImageDraw.Draw(mask)
    text(d,name,223 if id=='hill' else 536,365,13.35,.28,1.06,1.11)
    a=np.asarray(mask.resize((w,h),Image.Resampling.LANCZOS),np.float32)[:,:,None]/255
    yy,xx=np.mgrid[:h,:w]
    paper=np.array([220,207,168],np.float32)+(field(w,h,w,h)*5+field(w,h,27,19)*3+field(w,h,7,218)*4-12*np.exp(-np.minimum(yy,h-yy)/12))[:,:,None]
    out=Image.fromarray(np.clip(paper*(1-a)+a*np.array([22,39,76]),0,255).astype('uint8'))
    out.save(dest/('tape_'+id+'.png'))
if __name__=='__main__':
    tape('Reed','reed');tape('Mrs. Hill','hill')
