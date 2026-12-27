"""Original dial-pad legends, printed calendar and crossword in the downstairs atlas."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import *
import random
here=Path(__file__).resolve().parent
def font(size,face='georgia'):return ImageFont.truetype(face+'.ttf',size)
atlas=Image.new('RGB',(1024,1024),(226,218,188))
pen=ImageDraw.Draw(atlas)
ink='#37352c';red='#813c34'
def label(x,y,text,h,face='georgia',color=ink):
    pen.text((x,y),text,font=font(h,face),fill=color,anchor='mm')
for i,key in enumerate('123456789*0#'):
    x=42+84*(i%3);y=42+84*(i//3)
    label(x,y-7,key,51,'arialbd')
    label(x,y+23,['','ABC','DEF','GHI','JKL','MNO','PRS','TUV','WXY','','OPER',''][i],15,'arialbd')
pen.rectangle((0,340,254,407),fill='#312e29')
label(128,372,'PLAY   /   STOP',27,'arialbd','#ebe1cc')
label(126,442,'GREYBIRD   210',23,'arialbd')
label(126,493,'Messages',35,'georgiai')
label(126,548,'HILLSIDE',26,'GOTHICB',red)
label(126,601,'PHARMACY',21,'arialbd')
label(126,652,'Take with food',24)
label(126,708,'Opal',31,'georgiai')
label(126,761,'12     03',25)
label(126,830,'Norvale',61,'FRSCRIPT',red)
label(126,921,'L A K E   E R I E',24,'GOTHICB','#405568')
label(126,976,'OHIO',34,'GOTHICB','#4d6551')
pen.rectangle((256,0,1023,510),fill='#f3ead3')
label(640,53,'December',67,'georgiai',red)
for j in range(7):
    label(316+j*108,122,['SUN','MON','TUE','WED','THU','FRI','SAT'][j],20,'arialbd',red if j==0 else ink)
for j in range(6):pen.line((273,150+j*68,1008,150+j*68),fill='#9f8e79',width=2)
for j in range(31):
    x=316+108*((j+1)%7); y=186+68*((j+1)//7)
    label(x,y,str(j+1),33,'georgia',red if (j+1)%7==0 else ink)
    if j==18:
        for i in [0,3]:pen.ellipse((x-41+i,y-25-i,x+43+i,y+25),outline='#aa2b20',width=3)
# Crossword, place one clue per printed line. Answer letters pencilled across intersecting clues.
pen.rectangle((256,512,1023,1023),fill='#eae3ce')
label(640,559,'The Evening Crossword',53,'georgiab')
pen.line((277,595,1005,595),width=4,fill=ink)
n=9;step=43
puzzle=['..##...##','.....#...','...#.....','##...#...','....#....','...#...##','.....#...','...#.....','##...##..']
for j,row in enumerate(puzzle):
    for i,c in enumerate(row):
        x=276+i*step;y=615+j*step
        pen.rectangle((x,y,x+step,y+step),outline=ink,width=2,fill=ink if c=='#' else '#f6efdc')
for i,(a,b) in enumerate([('1. Not on',''),('2. Place to nap',''),('3. Play a part',''),('4. Garden tool',''),('5. First meal',''),('6. After dark',''),('7. On the road',''),('8. By the sea','')]):
    label(834,635+i*48,a,24,'georgia')
for word,i,j in [('OFF',4,0),('COUCH',0,1),('ACT',0,2),('HOE',2,3)]:
    for k,c in enumerate(word):
        x=276+(i+k)*step;y=615+j*step
        label(x+21,y+24,c,28,'Inkfree','#5c625e')
for i,(x,y) in enumerate([(4,0),(0,1),(0,2),(2,3),(4,2),(6,3),(0,4),(3,5)]):
    label(284+x*step,624+y*step,str(i+1),11)
atlas.save(here/'tex'/'labels.jpg',quality=96,subsampling=0)

mag=Image.new('RGB',(768,512),'#eee1c3');p=ImageDraw.Draw(mag)
p.rectangle((0,0,767,135),fill='#96393c')
p.text((384,71),'TV  WEEKLY',anchor='mm',font=font(108,'arialbd'),fill='#fbecd3')
p.text((382,171),'THE VALLEY EDITION      DECEMBER 14 - 20      75¢',anchor='mm',font=font(24,'arialbd'),fill='#2d3435')
for j,(slot,show) in enumerate([('6:00','Evening News'),('6:30','Around the County'),('7:00','A Little Christmas'),('8:00','The Winter Guest'),('9:30','A Place Called Home')]):
    y=214+j*61;p.line((20,y,746,y),fill='#545452',width=2)
    p.text((26,y+28),slot,anchor='lm',font=font(32,'georgiab'),fill='#822c25')
    p.text((217,y+28),show,anchor='lm',font=font(34,'georgia'),fill='#262928')
mag.resize((1024,512)).save(here/'tex'/'guide.jpg',quality=94)

