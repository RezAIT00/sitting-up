"""PBR sets for basement and mudroom. Source images from the HOUSE CC0 scans."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).parent),str(Path(__file__).parents[1]/'up')]
from surfaces import *
from PIL import Image,ImageDraw,ImageFont
import pen
rng=np.random.default_rng(9188)
def blend(a,b,m):return a+rgb(m)*(b-a)
def F(n):
    return noise(n,[(1,.34),(2.75,.4),(7,.4),(15,.41),(37,.48),(91,.44)])
def macro(p,tint,rough):
    save(p+'_m.png',np.dstack((tint,128+rough)))
def walls():
    rand(1106)
    n=(2048,1024)
    x,y=xy(n);x*=2160;y*=1120
    grit=stan(g(scan('white_plaster_02',n)))
    pore=stan(g(scan('concrete_floor_worn_02',n)))
    f=F(n)
    # Common brick, beds wander by a millimetre. Lime bridges the joint at random.
    yy=y+1.55*fld(n,104)+.58*f
    row=np.floor(yy/80)
    xx=x+108*(row%2)+2.9*fld(n,152)+.79*f
    col=np.floor(xx/216)
    r=rng.standard_normal((14,10)).astype('f')[row.astype(int)%14,col.astype(int)%10]
    a=abs(xx%216-108)-102+r*1.3
    b=abs(yy%80-40)-35+.6*r
    dist=5.-np.sqrt(np.maximum(a+5,0)**2+np.maximum(b+5,0)**2)-np.minimum(np.maximum(a+5,b+5),0)+pore*.55
    mortar=sat(.62-dist*.12+.12*grit)
    m=F(n)
    lift=sat((m*.73+f*.45+.39*grit+.32*pore+r*.22-1.23)*3.5)
    # Chalk, a second grey coat, broken-through brick and recessed joints.
    coat=[179,175,159]+rgb(f*5.2+grit*6.5+r*3.3+pore*3)
    raw=[133,105,85]+rgb(8*pore+5.3*grit+8*f+9*r)
    c=blend(coat,raw,lift)
    c=blend(c,[107,103,93]+rgb(pore*7+grit*7+f*8),mortar*(.53+.32*lift))
    h=.36*grit+.31*pore+.37*f+.55*r-4.6*mortar-2.15*lift
    setmaps('wash',c,197+grit*8+m*7+lift*18,h,.85)
    x,y=xy(n);u=x*2%1;z=y*2%1*2.15
    f=F(n);f2=fld(n,64);d=F(n)
    top=.58+fld(n,184,10)*.078+fld(n,21,20)*.029+d*.023
    wet=sat((top-z)*9+.48+f*.22)
    salt=sat(1.-abs(z-top+.035)/.168)*sat(.71+.54*f+.31*d)
    holes=sat((wet*.67+.48*f+.37*d-.99)*3.2)
    grime=14*np.exp(-np.minimum(u,1.-u)*31)+13*np.exp(-z*9)+10*np.exp(-(2.15-z)*6)
    bleed=np.exp(-((u-.23)/.096)**2)*sat((1.25-z)*3)*sat(.51+.38*fld(n,7,14))
    soot=np.exp(-((u-.856)/.157)**2-((z-1.68)/.73)**2)*(x<.5)*(y<.5)
    val=128-grime+2.7*f+2*f2-24*wet-18*holes+salt*37-20*bleed-33*soot
    macro('wash',np.dstack((val+holes*7,val-wet*2-holes*6,val-bleed*9-wet*4-holes*12)),f*6-wet*30+salt*17)
def slab():
    rand(1917)
    n=2048
    src1=scan('concrete_floor_worn_02',n)
    f=stan(g(src1))
    setmaps('slab',np.array([118,113,104])+rgb(f*12+fld(n,2)*2),174+f*14,f,.52)
    n=(2048,1024)
    x,y=xy(n);x*=7.2;y*=5.5
    f=F(n);t=F(n)
    mask=np.zeros(x.shape,'uint8')
    def path(a,b,h):
        if math.dist(a,b)<.018:
            def px(p):return round(p[0]/7.2*n[0]),round((1-p[1]/5.5)*n[1])
            cv.line(mask,px(a),px(b),int(240*h),1,cv.LINE_AA)
        else:
            s=math.dist(a,b)**.81*.066
            m=tuple(.5*(i+j)+rng.normal(0,s) for i,j in zip(a,b))
            path(a,m,h);path(m,b,h)
    for pts in [[(.25,3.09),(1.26,3.38),(1.94,3.14),(3.34,3.0),(3.77,2.41),(4.68,2.32),(5.45,2.03),(6.48,.25)],[(3.77,2.41),(3.43,1.11),(2.84,.70),(2.68,.25)],[(1.94,3.14),(2.21,3.88),(2.14,5.1)],[(4.68,2.32),(4.41,3.54),(4.95,4.561),(5.41,5.1)]]:
        for a,b in zip(pts,pts[1:]):path(a,b,rng.uniform(.58,1))
    crack=mask.astype('f')/255
    halo=cv.GaussianBlur(crack,(0,0),2)
    v=np.hypot(x-1.94,(y-3.14)*1.24)+f*.023+.08*t
    ring=np.exp(-abs(v-.542)*43)
    drip=np.exp(-((x-1.94-(y-3.14)*.65)**2/.012))*sat((3.14-y)*24)*sat((y-2.13)*8)
    stain=sat((.55-v)*17)+drip*.48;pool=sat((.21-v)*16)+drip*.41
    dust=sat((1.29-np.hypot(x-1.31,y-4.08))*.95+f*.19)*sat((4.66-x)*1.6)
    edge=np.exp(-np.minimum.reduce([abs(x-.25),abs(y-.25),abs(x-6.95),abs(y-5.1)])*7)
    value=128-23*edge-38*dust-18*stain-23*pool-19*ring-49*crack-56*halo+5*f+2*t
    macro('slab',np.dstack((value+stain*4,value,value-7*stain)),f*6-104*pool-27*stain+19*dust)
def other():
    rand(79)
    n=512
    x,y=xy(n)
    pat=stan(g(scan('rusty_metal_04',n)));f=F(n)
    linen=stan(g(scan('rough_linen',n)))
    grease=stan(g(read('scans/Smear*Rough*',n)))
    ox=sat((f*.47+pat*.82-1.03)*1.65)
    for name,c,k in [('cast',[65,61,57],.23),('zinc',[131,137,133],.055),('ox',[110,74,49],.27)]:
        setmaps(name,blend(c+rgb(pat*8+f*4),[107,68,40]+rgb(pat*7+f*11),ox*.77),117+grease*15+f*9+ox*47,pat+f+.6*ox,k)
    grid=np.cos(2*np.pi*(y*8.+x*2))
    setmaps('tape',[188,180,154]+rgb(8*linen+9*f+6*pat+7*grid),193+f*9,linen*.49+f*.34+2*sat((grid-.74)*5),.37)
    setmaps('felt',[168,163,147]+rgb(linen*9+f*11),174+pat*10,linen+.3*f,.17)
    for name,c in [('claret',[65,24,25]),('pickles',[72,72,34]),('peach',[133,67,32])]:
        setmaps(name,c+rgb(f*7+fld(n,38)*9+pat*5),45+grease*7+f*7,f,.04)
if __name__=='__main__':
    for name in sys.argv[1:]:globals()[name]()
