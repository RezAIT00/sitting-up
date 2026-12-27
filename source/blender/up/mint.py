"""Die displacement, four different wear masks, and stamped Philadelphia dates."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
from PIL import ImageFont
from scipy.ndimage import minimum_filter, maximum_filter
n=512
field=resize(OUT.parents[2]/"reference/UP/mint.png",2*n,n)
y,x=np.indices((n,n),dtype=F)
r=np.hypot(x-255.5,y-255.5)/255.5
A=np.arctan2(y-255.5,x-255.5)
maps=[[],[],[],[]]
for year in (1941,1958):
    age=1 if year==1941 else .46
    for face in (0,1):
        # Never use stamped shadow or lighting as base colour.
        depth=C((field[:,face*n:(face+1)*n]-39)/184)
        if face==0:
            digits=Image.new('L',(n,n),0)
            d=ImageDraw.Draw(digits)
            font=ImageFont.truetype("arialbd.ttf",36)
            d.text((411,331),str(year),fill=238,font=font,anchor='mm',stroke_width=0)
            depth=np.maximum(depth,np.asarray(digits,F)/255)
        depth[r>.962]=0
        # Smooth half-millimetre collar, battered edge, dented dies.
        surface=grunge(n)
        grain=N(n,n)
        tarnish=C(.64+surface*.38+N(n,19)*.27)
        flecks=C((.45-tarnish)*3)
        pit=C((grain-.98)*1.5)*flecks
        wear=.68*age+.31*tarnish
        die=gaussian_filter(depth,1+age*.68)
        die=C((depth*(1-wear)+die*wear)*1.17)
        crest=C(die*2.1)
        rim=C((r-.947)*113)*(1-C((r-.986)*113))
        rim*=.95-.32*C((N(n,74)+N(n,92)-1.14)*.9)
        nib=C(.74*np.cos(57*A)+.52*np.cos(87*A)+.33*np.sin(36*A)-1.16)
        rim*=1-nib
        h=die*(.94-.25*age)+rim*.94
        hair=Image.new('L',(n,n),0)
        d=ImageDraw.Draw(hair)
        for j in range(155):
            a,b=rng.randint(7,502),rng.randint(5,502)
            t=rng.uniform(-.6,2.7);l=rng.uniform(1,27)
            d.line([(a,b),(a+l*cos(t),b+l*sin(t))],fill=rng.randint(69,234),width=1)
        cut=gaussian_filter(np.asarray(hair,F)/255,.36)
        seam=C((maximum_filter(die,11)-die)*1.5)
        bright=C((die*.84+rim*.83)*(1.23-.3*tarnish)+C((grain-1.48)*.8)*.21)
        crust=seam*C((surface+.8*N(n,36)+.28*grain-.62)*1.8)
        verdigris=crust*(.63 if year==1941 else .38)
        warm=col((76,53,40) if year==1941 else (94,65,45))
        colour=warm+T(7*grain+surface*13-16*seam-16*tarnish-12*pit)+T(bright)*col((65,58,41))+T(cut)*col((65,53,38))
        # Against the dark bedroom the reflective fields show almost no environment.
        # Thumb-polished ridges are warm exposed copper. Leave the deep patina intact.
        polish=C(.99*bright+.4*rim+.16*crest)*(.85+.15*C(1-tarnish))
        colour+=T(polish)*col((52,44,32))+T(crest)*col((6,5,4))
        # Age the copper by field, not by reflection alone. A worn coin
        # viewed straight on in the candlelight still has a diffuse return.
        colour+=col((49,32,21))+T(rim)*col((18,14,9))
        colour=(1-T(verdigris))*colour+T(verdigris)*col((84,133,102))
        rough=124+26*tarnish+12*surface+13*grain-62*bright-27*cut+26*crust
        bump=gaussian_filter(h,.54)*3.04-.15*cut-.119*pit+.029*grain+.12*surface
        maps[0].append(colour);maps[1].append(rough);maps[2].append(bump);maps[3].append(gaussian_filter(h,2.82))
def tile(d):return np.concatenate([np.concatenate(d[:2],axis=1),np.concatenate(d[2:],axis=1)],axis=0)
write('wheat',tile(maps[0]))
write('wheat',tile(maps[1]),'rough')
norm('wheat',tile(maps[2]),1.04)
np.save(OUT/'die.npy',np.stack(maps[3]))

