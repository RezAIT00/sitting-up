"""Kitchen pin-ups. Worn areas are located in the actual hinge and knob UVs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
a=Image.new('RGB',(1024,1024),'#d9c698');d=ImageDraw.Draw(a)
def text(x,y,t,h,col='#3a3d45',f='georgia'):
    d.text((x,y),t,font=ImageFont.truetype(f+'.ttf',h),anchor='mm',fill=col)
def crayon(points,col):
    for _ in range(6):
        xx=[]
        for p,q in zip(points,points[1:]):
            n=max(3,int(dist(p,q)/6))
            for i in range(n):xx.append(tuple(round(p[j]+(q[j]-p[j])*i/n+random.gauss(0,1.8)) for j in [0,1]))
        d.line(xx,col,2)
for i in range(26):
    t=i*.245
    crayon([(58+34*cos(t),71+34*sin(t)),(58+random.uniform(44,56)*cos(t),71+50*sin(t))],'#c79132')
for i in range(16):crayon([(37,50+i*2),(72,58+i*2)],'#d99e2a')
for i in range(15):crayon([(10,322+i*2),(97,335+i*2),(210,313+i*2),(380,338+i*2)],'#6c8348')
crayon([(179,305),(180,147),(249,67),(354,145),(348,329),(179,305)],'#805735')
for i in range(18):crayon([(167+i,143),(248,58+i),(367-i,153)],'#a74636')
for x in (193,286):
    crayon([(x,172),(x+45,177),(x+44,222),(x,216),(x,172)],'#50708a')
    crayon([(x+23,172),(x+22,220)],'#50708a')
crayon([(229,302),(226,247),(274,241),(279,316)],'#9b4336')
for x,y,c in [(67,172,'#495470'),(129,217,'#9f4945')]:
    crayon([(x+23*cos(t*.3),y+25*sin(t*.3)) for t in range(23)],'#70452a')
    for xx in [-8,8]:d.ellipse((x+xx-2,y-4,x+xx+2,y),'#482419')
    crayon([(x-9,y+6),(x,y+12),(x+7,y+6)],'#a04339')
    crayon([(x,y+26),(x-19,y+69),(x+20,y+67),(x,y+26)],c)
    crayon([(x-15,y+93),(x,y+65),(x+16,y+92)],c)
    crayon([(x-21,y+56),(x,y+43),(x+24,y+56)],c)
# Written by the same child who drew the house. Keep the rest of the image's random sequence.
state=random.getstate()
for path in [[(114,49),(113,15),(135,45),(137,11)],
             [(144,47),(157,13),(168,47)],[(150,36),(164,34)],
             [(178,45),(181,18),(202,47),(205,12)],
             [(213,48),(225,10),(237,43)],[(219,34),(234,32)]]:
    crayon(path,'#83503d')
random.setstate(state)
red='#93382f';ink='#354754';ivory='#e6ddbb'
d.rectangle((397,0,767,482),'#c7c7b3')
d.rectangle((411,15,752,466),outline=ink,width=3)
text(581,54,'Grace Chapel',43,ink,'georgiab')
text(581,94,'Sunday Worship',24,ink,'georgiai')
d.polygon([(526,258),(526,193),(581,161),(637,193),(637,258)],ink)
d.polygon([(564,176),(580,112),(597,176)],ink)
d.rectangle((573,215,588,265),'#c7c7b3')
d.line((579,130,579,159),ivory,3);d.line((571,141,588,141),ivory,3)
for j,t in enumerate(['Welcome to our church','Morning Service   10 AM','Bible Study   Wednesday','Potluck after worship']):text(581,297+j*42,t,22,ink)
d.rectangle((0,384,387,577),'#c7d4bf')
text(192,424,'DENTAL CLINIC',32,'#266357','arialbd')
text(189,463,'Your next appointment',22)
text(189,516,'Jan. 9    8:30 am',32,'#414c75','segoesc')
d.line((34,539,348,539),ink,1)
d.rectangle((0,588,493,875),'#e5d9b3')
d.rectangle((10,598,482,665),red)
text(244,631,'EMERGENCY   911',43,ivory,'arialbd')
for j,t in enumerate(['RUTH       555-0148','CLINIC     555-0112','TAXI         555-0176']):text(243,701+j*62,t,39,ink,'arialbd')
d.rectangle((505,493,1023,689),'#eed593')
d.rectangle((511,499,1015,683),outline=red,width=5)
text(753,539,'FAMILY MARKET',33,red,'arialbd')
text(637,620,'50\u00a2 OFF',51,red,'arialbd')
text(892,596,'Whole Milk',29,ink)
text(893,636,'ONE GALLON',20,ink,'arialbd')
d.rectangle((504,698,1023,890),'#f2eed7')
text(764,737,'FRESH CUT FLOWERS',33,ink,'arialbd')
for i in range(38):
    x=528+7*i;d.line((x,773,x,857),ink,random.randint(1,6))
text(903,812,'$8.99',63,ink,'arialbd')
for i,t in enumerate(['SUNDAY','MON','TUE','WED','THU','FRI','SAT']):
    x=143*i
    d.rectangle((x,901,x+143,1023),'#b3c7bf' if i else '#c5a69b')
    text(x+72,960,t,31 if i==0 else 44,ink,'arialbd')
# A transferware bluebird on a cherry bough.
d.rectangle((772,0,1023,250),'#e9dfc6')
blue='#435978';pale='#7287a0';dark='#324763'
for j in [0,1,2]:d.arc((775+j*4,4+j*4,1020-j*4,248-j*4),0,360,blue,width=2 if not j else 1)
d.line([(817,196),(853,175),(911,162),(950,135),(986,129)],blue,width=5)
for x0,y0,x1,y1 in [(875,171,851,111),(895,167,919,196),(954,136,969,95),(937,143,952,170),(850,175,819,148)]:
    d.line((x0,y0,x1,y1),pale,width=3)
    for j in [-1,1]:
        x2=(x0+x1)*.5;y2=(y0+y1)*.5
        d.polygon([(x2,y2),(x2+16*j,y2-16),(x2+20*j,y2-2)],pale)
    for j in range(5):
        X=x1+7*cos(tau*j/5);Y=y1+7*sin(tau*j/5)
        d.ellipse((X-6,Y-5,X+6,Y+6),blue)
    d.ellipse((x1-4,y1-4,x1+4,y1+4),'#c19b6b')
d.line([(892,139),(896,165),(889,169)],dark,width=3)
d.line([(907,139),(911,162),(905,167)],dark,width=3)
d.polygon([(889,125),(821,132),(841,145),(887,139)],dark)
d.ellipse((868,93,927,154),pale);d.ellipse((880,106,927,151),'#c9cfce')
d.ellipse((897,77,933,115),blue);d.polygon([(930,93),(946,99),(929,101)],dark)
d.ellipse((919,87,926,94),'#eeddb5');d.ellipse((920,88,925,93),dark)
d.polygon([(912,114),(883,106),(853,133),(889,139)],blue)
for j in range(3):d.line((881+j*7,115,866+j*7,130),pale,width=2)
write('notes_thin',np.asarray(a).astype('f')+(field(43)*3+field(1000)*5)[:,:,None])
if '--paper' in sys.argv:raise SystemExit(0)
y,x=np.indices((1024,1024),dtype='f');x/=1023;y/=1023
dirt=field(67)*.31+field(233)*.29+field(619)*.31
wear=np.exp(-((x-.104)/.071)**2-((y-.414)/.14)**4)
anchors=sum(np.exp(-((x-.104)/.049)**2-((y-v)/.026)**2) for v in [.511,.322])
rust=np.maximum(0,(anchors-.5)*2+wear*dirt*.54-.34)
write('enamel',rgb((223,215,188),1+field(9)*.009+.005*dirt)-np.dstack((rust*68+wear*25,rust*133+wear*31,rust*147+wear*38)))
write('enamel_r',55+wear*(24+dirt*23)+rust*64)
normal('enamel',field(63)*.04-rust*.5,.4)
for j in [0,1]:
    grab=np.exp(-((x-.879)/.115)**2-((y-.117)/.091)**2)
    rub=np.clip(grab*(1+dirt*.65+field(34)*.29)-.51,0,.8)
    brush=field(512,12)
    write('paint'+str(j),rgb([(214,206,177),(219,210,182)][j],1+.006*brush+field(11)*.009-grab*.145)-np.dstack((rub*67,rub*122,rub*132)))
    write('paint'+str(j)+'_r',85+brush*2.7-grab*31+rub*111)
    normal('paint'+str(j),.026*brush-.19*rub,.43)
grease=np.clip((field(167)*.06+field(43)*.10+field(743)*.12+.46)*np.maximum(0,np.sin(x*pi))**1.1*y**2,0,1)
write('splash_decal',Image.fromarray(np.dstack([78+7*dirt,35+4*dirt,8+dirt,grease*186]).clip(0,255).astype('uint8')))

for k,rough,strength in [('bag_plastic',68,.85),('film_plastic',49,1.36)]:
    h=abs(field(18,6,n=512)+.21*field(22,12,n=512))+.17*abs(field(43,21,n=512))
    normal(k,h,strength)
    write(k+'_r',rough+7*h+field(13,n=512)*4)
# Blushed white lilies. Sepals and petals have a celery-green rib and scattered russet speckles.
vv=np.exp(-((x-.5)/.067)**2)*y**.77
vein=np.sin(183*x+3*np.cos(y*8))*np.sin(105*x+5*np.sin(8*y))
v=rgb((243,230,210),1+field(93)*.018+.016*vein)-np.dstack((vv*86,vv*47,vv*124))
v-=np.dstack([y**3*17,y**3*15,y**3*91])
spots=(field(161)>.98)&(field(74)>1.64)&(y>.45)&(abs(x-.5)<.26)
v[spots]=[148,72,40]
write('petals_thin',v);normal('petals_thin',vein,.146)
# Alter just the arm of the cardigan. Stretched open stitches and a lighter patch at the elbow.
stretch=np.exp(-((x-.27)/.127)**2-((y-.466)/.157)**2)
knit=np.sin(x*124*pi+2.11*np.cos(y*177*pi-.83*stretch))*.4+np.cos(x*62*pi)*.6
d=np.clip(stretch*1.23+stretch*.26*field(60),0,1)
write('elbow',rgb((105,133,114),1+.17*knit+.033*field(36)+.058*field(1024))+np.dstack([34*d,26*d,28*d]))
normal('elbow',knit*(1-.49*d),.58);write('elbow_r',221+knit*16-66*d)

