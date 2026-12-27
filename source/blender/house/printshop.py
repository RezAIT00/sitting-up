"""Labels for the basement and utility shelf. x,y,w,h in pixels from the upper left."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from utility import *
rand(259)
N=2048
im=Image.new('RGB',(N,N),(160,143,111));d=ImageDraw.Draw(im)
ink='#282c2d';red='#8f3525';blue='#224256';yellow='#eec974';paper='#ddcc9b';ivory='#ecdcb7'
def box(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
def text(x,y,string,s,c=ink,face='arialbd',anchor='mm'):
    d.text((x,y),string,fill=c,font=ImageFont.truetype(face+'.ttf',s),anchor=anchor)
def hand(x,y,s,w,h,c='#253858'):
    mask=Image.new('L',(1800,400));p=ImageDraw.Draw(mask)
    pen.text(p,s,45,288,10.8,.29,1.43,1.04)
    m=mask.crop(mask.getbbox());im.paste(c,(x,y,x+w,y+h),m.resize((w,h),Image.Resampling.LANCZOS))
# Centre each paper label after it is wrapped around the jar.
for i,title in enumerate(['Cherries','Dill pickles','Peaches','Beets','Plum butter','Bread and butter']):
    x=(i%2)*512;y=(i//2)*128
    box(x,y,512,128,ivory if i%3 else paper)
    for off in [7,119]:box(x+7,y+off,498,2,red)
    w=min(len(title)*34,446);hand(x+243-w//2,y+20,title,w,73)
    text(x+440,y+101,["'91","'95","'98","'01","'03","'93"][i],19,ink,'courbd')
# Blue shop ticket with sloppy handwritten dates
box(1024,0,384,512,'#cdbf94')
box(1040,17,352,104,'#2d4857')
text(1216,50,'K E L L E R',46,ivory,'georgiab')
text(1216,95,'HEATING  &  SHEET METAL',23,ivory)
text(1216,154,'CLEANING   RECORD',29)
for i,(date,op) in enumerate([('11-02-83','E.J.'),('Oct 1987','Jay'),('9/17/91','Jay'),('10-23-99','Ed'),('05/12/03','Art')]):
    y=191+i*52
    box(1041,y+44,350,2,blue);box(1240,y,2,45,blue)
    text(1145,y+25,date,34,'#3e4857','segoepr')
    hand(1270,y+5,op,82,38)
text(1216,478,'KEEP THIS CARD ON UNIT',20,red)
# Furnace enamel badge
box(1408,0,640,192,ink)
for p in [6,11]:d.rounded_rectangle((1408+p,p,2047-p,191-p),27,outline=yellow,width=2)
text(1728,73,'NORTHLAND',76,yellow,'georgiab')
text(1728,140,'N o .   3 4     •     D U L U T H',27,ivory)
# Boxes, dated papers and paint labels
for i,s in enumerate(['Xmas lights','Tree balls','Kitchen','Candles']):
    x=512*(i%2);y=384+(i//2)*128
    box(x,y,512,128,paper);hand(x+29,y+9,s,439,102)
for i,(title,sub,c) in enumerate([('PORCH','FLOOR ENAMEL',red),('DAIRY','WHITE • GLOSS',blue),('LARCH','Wood Sealer','#336050')]):
    x=336*i;y=640
    box(x,y,336,256,ivory);box(x,y+35,336,112,c);box(x,y+222,336,25,c)
    text(x+168,y+18,'CLEARWATER   •   MINN.',16)
    text(x+168,y+85,title,56,ivory,'georgiab')
    text(x+168,y+127,'INTERIOR   /   EXTERIOR',17,yellow)
    text(x+168,y+177,sub,28,c);text(x+168,y+207,'OIL BASE     1 U.S. QUART',13)
# A yellowed local weekly. Fold line is in the woodcut.
box(1408,192,640,384,'#b7ad99')
text(1728,246,'The County Post',60,ink,'georgiab')
box(1423,285,608,3,ink)
text(1728,302,'VOL. LXVI      WEDNESDAY, OCTOBER 28, 1987       TWENTY FIVE CENTS',14)
box(1423,315,608,2,ink)
text(1728,357,'Early frost hits the valley',41,ink,'georgiab')
for j in range(5):
    for i in range(18):
        w=103 if i%6 else int(rng.uniform(43,98))
        box(1429+j*120,400+i*9,w,4,'#5e5a50')
for i in range(24):
    x=1680+i*9
    d.polygon([(x-19,535),(x,415+rng.uniform(0,93)),(x+21,535)],fill='#3f433d')
box(1658,525,246,19,'#484638')
# 40 inch shop peg board on 1 inch centres. White paint marks absent tools.
box(1024,576,1024,576,'#836042')
for j in range(22):
    for i in range(40):
        x=1037+25.6*i;y=590+j*25.6;d.ellipse((x-3,y-3,x+3,y+3),fill='#271c14')
def outline(path):
    d.line([(1024+i,576+j) for i,j in path+path[:1]],fill='#c7b889',width=5,joint='curve')
outline([(62,65),(232,63),(223,112),(166,97),(155,120),(155,467),(123,469),(120,118),(105,111),(64,115)])
outline([(311,62),(364,60),(345,116),(345,338),(373,370),(374,415),(319,391),(285,411),(285,363),(311,341)])
outline([(763,72),(811,50),(822,109),(812,259),(861,456),(839,462),(795,300),(753,464),(732,451),(775,260),(751,117)])
# Six shelf labels
for i,(title,sub,base,band) in enumerate([('FLECK','Laundry Powder',blue,'#bc5433'),('BRISK','Heavy Duty',red,blue),('SNOW','Liquid Bleach',blue,red),('WREN','Soft Rinse','#594a68','#c27c77'),('SODA','Washing Crystals','#a84623','#1f6656'),('FENN','Linseed Oil','#345040','#773a1e')]):
    x=(i%3)*336;y=896+i//3*312
    box(x,y,336,312,ivory)
    d.polygon([(x,y+63),(x+335,y+18),(x+335,y+185),(x,y+215)],fill=band)
    d.polygon([(x,y+86),(x+335,y+32),(x+335,y+160),(x,y+193)],fill=base)
    text(x+168,y+118,title,64,'#fff0bc','arialbi')
    text(x+168,y+232,sub,30,base,'georgiab')
    text(x+168,y+272,'FRESH     •     CONCENTRATE',15)
    box(x,y+292,336,13,band)
# Washer and dryer console under a thick clear lens
for i in range(2):
    x=0;y=1520+256*i
    box(x,y,1536,256,'#34312b');box(x,y,1536,12,'#978675');box(x,y+244,1536,12,'#978675')
    text(83,y+120,'◆',52,ivory,'seguisym')
    for j,q in enumerate([239,598,1226]):
        r=[70,72,114][j]
        for k in range(55):
            a=k*.105-2.7
            p=5 if k%5 else 12
            d.line((q+(r-p)*np.sin(a),y+124-(r-p)*np.cos(a),q+r*np.sin(a),y+124-r*np.cos(a)),fill=ivory,width=3)
        if j<2:
            text(q,y+220,[['LOAD SIZE','WASH / RINSE'],['SIGNAL','FABRIC']][i][j],19,ivory)
            text(q,y+26,[['SMALL   MED   LARGE','COLD   WARM   HOT'],['OFF   LOW   LOUD','AIR   LOW   HIGH']][i][j],13,paper)
    text(846,y+85,'Belmont',57,paper,'georgiaz')
    text(846,y+144,['AUTOMATIC  18','ELECTRIC  18'][i],18,ivory)
    text(846,y+191,'•   fabric care   •',20,paper,'georgiai')
    for j,t in enumerate([['HEAVY','NORMAL','RINSE','SPIN','OFF'],['TIMED','PRESS','DAMP','COOL','OFF']][i]):
        text(1407,y+38+j*42,t,22,ivory)
    for j,t in enumerate(['OFF','LIGHT','DELICATE']):text(1042,y+64+j*48,t,18,paper)
# Feed mill calendar
box(1536,1152,512,768,ivory)
box(1550,1171,484,121,'#375348')
text(1792,1214,'MILL CREEK',54,ivory,'georgiab')
text(1792,1268,'FEED  •  SEED  •  SUPPLY',27,paper)
for j in range(22):
    x=1554+j*22
    h=rng.uniform(30,98)
    d.polygon([(x-8,1396),(x+7,1396-h),(x+20,1396)],fill='#627665')
box(1551,1392,482,6,red)
text(1792,1441,'DECEMBER',43,red,'georgiab')
for j in range(7):
    text(1592+j*66,1499,'SMTWTFS'[j],23,red)
    for i in range(5):
        dt=7*i+j
        if 0<dt<=31:text(1592+j*66,1553+i*62,str(dt),35,red if j==0 else blue,'georgia')
text(1792,1875,'Free delivery every Tuesday',22,ink,'georgiai')
for i,title in enumerate(['ROCK SALT','BIRD SEED']):
    x=1024;y=1152+i*180;box(x,y,512,180,paper);box(x,y+8,512,9,red)
    text(x+256,y+72,title,69,blue,'georgiab')
    text(x+256,y+137,'MILL  CREEK    •    25 LB',29,red)
box(1536,1920,512,128,blue);text(1792,1976,'KEEP DRY',51,ivory)
n=2048;x,y=xy(n)
a=np.array(im).astype('f')
wear=fld(n,1)*4+fld(n,24)*3+fld(n,5)*2
save('print_c.jpg',a+rgb(wear))
save('print_r.jpg',rs(177+wear*1.4,512))
norm('print',rs(wear,512),.042)

# Filaments in the protected joist corners. Several unconnected, dusty sails.
img=Image.new('L',(2048,2048));d=ImageDraw.Draw(img)
for k in range(4):
    a=1024*(k%2);b=1024*(k//2)
    anchors=[(a+rng.uniform(4,971),b+rng.uniform(0,27)) for _ in range(14)]
    anchors+=[(a+rng.uniform(0,26),b+rng.uniform(61,975)) for _ in range(17)]
    def thread(start,end,w,alpha):
        path=[]
        for t in np.linspace(0,1,26):
            path.append((start[0]*(1-t)+end[0]*t,start[1]*(1-t)+end[1]*t+4*t*(1-t)*math.dist(start,end)*.063))
        d.line(path,fill=int(alpha),width=w)
        if rng.random()<.55:
            for _ in range(rng.integers(2,12)):
                x,y=path[rng.integers(2,23)];r=rng.uniform(1,5);d.ellipse((x-r,y-r,x+r,y+r),fill=int(alpha))
        return path
    pts=[]
    for i in range(26):
        path=thread(anchors[rng.integers(0,14)],anchors[rng.integers(14,31)],int(rng.integers(1,4)),rng.integers(60,165))
        pts+=path[2:22:4]
    for i in range(148):
        p=pts[rng.integers(len(pts))];q=pts[rng.integers(len(pts))]
        if math.dist(p,q)<348:thread(p,q,1,rng.integers(50,124))
a=np.array(img.resize((1024,1024),Image.Resampling.LANCZOS))
save('web_c.png',np.dstack([np.full_like(a,i) for i in (190,178,147)]+[a]))
