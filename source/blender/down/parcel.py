"""One atlas for the old telephone and the food and letters brought after lunch."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
from math import *
from random import Random
root=Path(__file__).resolve().parent/'tex'
a=Image.new('RGB',(2048,2048),'#e7dac2');d=ImageDraw.Draw(a);rng=Random(479)
def text(x,y,t,h=44,c='#332924',font='georgia'):
    d.text((x,y),t,fill=c,font=ImageFont.truetype(font+'.ttf',h),anchor='mm')
def panel(x,y,w,h,c):
    d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def rose(x,y,s):
    for j in range(5):
        a=j*2*pi/5;u=x+.8*s*cos(a);v=y+.8*s*sin(a)
        d.ellipse((u-s*.61,v-s*.61,u+s*.61,v+s*.61),'#ac5b54')
    d.ellipse((x-s*.41,y-s*.41,x+s*.41,y+s*.41),'#d9a44b')
for j,t in enumerate(['REW','PLAY','STOP','MEMO']):
    panel(244*j,0,244,104,['#464341','#773c36','#454342','#4f5352'][j])
    text(122+j*244,50,t,47,'#f8edcf','arialbd')
panel(0,104,976,124,'#292624')
text(485,163,'AUTOMATIC   ANSWERING   SYSTEM',43,'#f6e8d3','arialbd')
panel(0,228,976,158,'#eed5a7')
text(488,303,'555 - 0136',102,'#3d3945','segoesc')
panel(0,386,976,300,'#8f342a')
for y in [406,659]:panel(12,y,952,6,'#e1c489')
text(488,495,'Morning Star',119,'#f4e7c5','georgiab')
text(488,604,'R O A S T E D    C O F F E E',41,'#f4e7c5','arialbd')
panel(0,686,976,173,'#e7ded0')
text(488,771,'S U G A R',102,'#43635e','timesbd')
for j,t in enumerate(['Hill','Reed','M. Ellis']):
    panel(0,860+148*j,704,147,'#e3d09c')
    text(350,929+j*148,t,99,'#3f4158','segoesc')
panel(976,0,1072,690,'#f8efe0')
d.rectangle((998,18,2022,665),outline='#836d47',width=6)
text(1510,159,'With deepest',98,'#575445','georgiai')
text(1510,284,'sympathy',126,'#575445','georgiai')
for i in range(11):
    x=1181+i*66;y=444+74*sin(i*.62)
    d.line([(1510,620),(x,y)],'#6e793c',6)
    rose(x,y,rng.randrange(20,40))
panel(976,694,1072,684,'#e6dfcf')
# A neighbour walked the card over with the food that afternoon.
text(1513,1084,"To Opal's family",63,'#424257','segoesc')
panel(0,1304,976,335,'#2f5d77')
text(490,1411,'Daily Bread',104,'#f4e8c9','georgiab')
text(490,1546,'W H I T E   •   S L I C E D',47,'#f4e8c9','arialbd')
panel(0,1639,976,400,'#524038')
text(488,1782,'HONEY  &  LEMON',69,'#e7cd94','georgiab')
text(488,1910,'C O U G H   D R O P S',46,'#f8e7c8','georgia')
panel(976,1380,1072,668,'#e5e1d3')
text(1504,1492,'First Methodist Church',76,'#584249','timesbd')
text(1504,1574,'Christmas Service',64,'#2f5342','georgiai')
text(1504,1660,'D E C E M B E R   2 5',39,'#8d3f32','arialbd')
for j in range(10):panel(1074,1753+j*22,rng.randint(684,865),6,'#a79a8a')
if '--net' not in sys.argv:a.save(root/'parcel.jpg',quality=94,subsampling=0)
if '--paper' in sys.argv:raise SystemExit(0)
# Crocheted pineapple motif. Transparent negative space and a continuous chain stitch.
a=Image.new('RGBA',(2048,2048),(220,210,186,0));d=ImageDraw.Draw(a)
def stitch(pts,w=9):
    d.line(pts,fill=(155,139,112,255),width=w+3,joint='curve')
    d.line(pts,fill=(230,216,191,255),width=w,joint='curve')
    d.line(pts,fill=(246,231,205,255),width=max(1,w//4),joint='curve')
def p(r,t):return 1024+r*cos(t),1024+r*sin(t)
for r in [41,81,125,225,232,245,302,320,334,459,461,479,620,632,647,786,796,806]:
    stitch([p(r+3*sin(i*.5),i*pi/512) for i in range(1025)],8)
for j in range(48):
    t=j*pi/24
    for r0,r1 in [(5,239),(241,319),(326,466),(475,626),(633,796),(800,964)]:
        for s in [-1,1]:
            stitch([p(r0+(r1-r0)*i/24,t+s*.051*sin(i*pi/24)) for i in range(25)],9)
    for r in [246,302,474,633,787]:
        stitch([p(r+27*sin(i*pi/12),t+i*pi/576) for i in range(25)],7)
    if not j%2:
        for rad in [165,150,128]:
            stitch([p(800+rad*sin(pi*i/42),t+(i/42-.5)*pi/12) for i in range(43)],9)
if '--net' not in sys.argv:a.resize((1024,1024),Image.Resampling.LANCZOS).save(root/'doily_cut.png')

# Lighter backlit nets. Work on the coverage alone. Every texel, including
# those in the open parts of the lace, stores the same colour of cotton.
a=Image.new('L',(2048,2048),0);d=ImageDraw.Draw(a)
for x in range(-2048,4097,32):
    for s in (-1,1):
        d.line((x,0,x+s*2048,2048),170,width=4)
for j in range(-1,5):
    for k in range(-1,5):
        x0=j*512+256
        y0=k*512+144+256*(j%2)
        def chain(r,twist,ph=0,w=7):
            d.line([(x0+cos(a)*(r+twist*sin(6*a+ph)),y0+sin(a)*(r+twist*sin(6*a+ph))) for a in (tau*i/144 for i in range(145))],226,width=w,joint='curve')
        chain(26,2,w=9)
        chain(77,19,-pi/2)
        for p in range(6):
            t=p*tau/6
            def floss(a):
                r=20+65*sin(pi*a)
                return x0+sin(t)*r+cos(t)*16*sin(tau*a),y0+cos(t)*r-sin(t)*16*sin(tau*a)
            d.line([floss(i/40) for i in range(41)],231,width=8,joint='curve')
            x,y=x0+sin(t)*118,y0+cos(t)*118
            d.ellipse((x-10,y-10,x+10,y+10),fill=211)
        # Little knots between motifs, no long opaque path down a fold.
        for dx,dy in ((256,-128),(256,128)):
            x,y=x0+dx,y0+dy
            d.line([(x,y-18),(x+18,y),(x,y+18),(x-18,y),(x,y-18)],222,width=8,joint='curve')
a=a.resize((1024,1024),Image.Resampling.LANCZOS)
cloth=Image.new('RGB',(1024,1024),(237,229,213))
cloth.putalpha(a)
cloth.save(root/'net_cut.png')
