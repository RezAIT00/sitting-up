"""Finish maps in object coordinates. Run with python -I after the scan bakes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
def finish():
    n=1024
    y,x=np.indices((n,n),dtype='f'); x/=1023;y/=1023
    crumb=field(221,n=512)*.61+field(512,n=512)*.39
    pores=np.maximum(0,crumb-1.02)
    write('sponge',rgb((199,137,68),1-.10*crumb-.33*pores+.049*field(18,n=512)))
    write('sponge_r',193+17*crumb);normal('sponge',crumb+pores,.18)
    sand=field(512,n=512)
    write('terracotta',rgb((162,83,48),1+.026*field(9,n=512)+.075*sand+.015*field(8,142,n=512)))
    write('terracotta_r',179+12*sand);normal('terracotta',sand,.062)
    # Matte baked paint and chrome have different spatial scales. No scratch overlay.
    for k,col,rough in [('yellow',(235,193,97),69),('cream',(219,211,188),87),('bone',(237,228,207),60),('red',(122,28,22),72),('teal',(47,94,91),74),('shade',(231,202,164),181),('iron',(47,45,41),104),('chrome',(197,195,189),40),('bronze',(155,104,57),81),('gold',(201,154,87),73)]:
        fog=.6*field(7)+.28*field(31)+.09*field(150)
        metal=k in ['bronze','iron','gold']
        patina=np.maximum(0,fog-.45)*.22 if metal else 0
        shade=(1+fog*(.048 if metal else .012)-patina+field(n)*(.024 if metal else .005))
        write(k,rgb(col,shade));write(k+'_r',rough+fog*(25 if metal else 9)+190*patina+2*field(n))
        normal(k,field(60)+field(412)*.33,.048 if metal else .006)
    # smooth aged baked enamel, touched left side and chipped near the kickplate
    dirt=.49*field(18)+.24*field(77)+.26*field(319)+.15*field(1024)
    edge=np.minimum.reduce([x,1-x,y*2,(1-y)*2])
    finger=np.exp(-((x-.103)/.065)**2-((y-.418)/.115)**4)
    lip=np.maximum(0,1-edge*26)**2
    rust=np.clip(((y-.933)*11+lip*.46+dirt*.19),0,1)**3
    spots=((edge<.009+dirt*.002)&(dirt+field(38)*.24>.78))|((rust>.45)&(dirt>.42))
    al=rgb((223,215,182),1+field(5)*.012+.006*dirt-lip*.075)
    al-=np.dstack((rust*66,rust*111,rust*108))
    al-=np.dstack((finger*13,finger*20,finger*29))*(1+dirt[:,:,None]*.45)
    al[spots]=[69,41,23]
    write('enamel',al);write('enamel_r',54+lip*37+rust*66+finger*(41+dirt*24)+dirt*4)
    normal('enamel',field(45)*.04+rust*.2-spots*.37,.42)
    for i in range(2):
        dist=np.hypot(x-.879,y-.117)
        grab=np.exp(-(dist/.104)**2)
        brush=field(437,6)
        rub=np.clip(grab*(1+.22*field(58)+.31*field(231)+.14*brush)-.73,0,.43)*2.31
        scrape= np.clip((.012-edge)*92+.21*dirt-.49,0,1)**2
        paint=rgb([(214,206,177),(219,210,182)][i],1+brush*.007+field(13)*.01-grab*.113)
        paint-=np.dstack([rub*61,rub*105,rub*117])+np.dstack([scrape*110,scrape*139,scrape*164])
        k='paint'+str(i);write(k,paint)
        write(k+'_r',93+brush*2.6+field(11)*6-grab*33+rub*62+scrape*94)
        normal(k,.017*brush-.13*rub-.19*scrape,.47)
    # Phone surfaces on which her hand rested, polished in the centre, dull by the caps.
    edge=(abs(y-.5)*2)**3
    ridge=np.clip(1-((x-.5)*2)**2,0,1)
    wear=(1-edge)*(.22+.78*ridge)
    write('butter',rgb((231,182,82),1-.088*edge+.042*wear+.009*field(9)))
    write('butter_r',89-53*wear+field(6)*7+field(148)*2)
    normal('butter',field(420),.003)
    for k,col in [('walnut',(108,59,32)),('honey',(142,94,55)),('ebony',(62,36,23))]:
        name='oak_veneer_01' if k!='honey' else 'oak_veneer_05'
        v=grain(phmap(name,'Diffuse'))
        if np.abs(np.diff(v,axis=0)).mean()>np.abs(np.diff(v,axis=1)).mean():v=v.T
        lines=field(522,8)
        grainy=.115*v+.027*field(132,8)+.045*field(21,3)+.034*lines
        pores=np.maximum(0,-v-.89)
        fissures=np.clip(-lines+.73*pores-2.44,0,1)
        age=field(7)+.61*field(30)+field(185)*.13
        write(k,rgb(col,1+grainy+.021*age-.14*fissures))
        write(k+'_r',85+13*age+10*pores+48*fissures)
        normal(k,v*.39+lines*.11-fissures,.052)
    rings=Image.new('RGBA',(512,512),(0,0,0,0))
    d=ImageDraw.Draw(rings)
    for a in range(550):
        theta=random.uniform(0,tau)
        r=random.gauss(208,5)
        if abs(theta-1.2)<.49 or abs(theta-4.1)<.21:continue
        d.arc((256-r,256-r,256+r,256+r),degrees(theta),degrees(theta)+random.uniform(2,22),(104,54,21,random.randrange(14,86)),random.randrange(1,5))
    write('ring_decal',rings)
    # Narrow crinkles in aluminium foil and heat-sealed PVC.
    for k in ['foil','plastic','cellophane_plastic']:
        foil=k=='foil'
        t=field(16 if foil else 4,25 if foil else 7)
        ridges=np.minimum(1,np.abs(t+.17*field(51 if foil else 14)))
        f=field(15,46)+.25*field(83)
        h=ridges+.24*np.abs(f)+.10*abs(field(56 if foil else 24))+.035*field(137)
        normal(k,h,2.21 if foil else (1.86 if k=='plastic' else 3.15))
        write(k+'_r',(67 if foil else 46 if k=='plastic' else 31)+ridges*(33 if k=='plastic' else 16)+6*field(80))
        write(k,rgb((196,197,193) if foil else (241,225,181) if k=='plastic' else (244,240,228),1+(.032 if foil else .006)*field(47)))
    # Uneven, crimped foil with sharp boundaries in multiple directions.
    f=field(19)+.44*field(40)+.27*field(87)+.134*field(176)
    h=abs(f)+.37*abs(field(29)+.55*field(107))+.04*field(478)
    write('foil',rgb((193,194,193),1+.085*f))
    write('foil_r',59+8*field(68));normal('foil',h,1.55)
    write('cranberry',rgb((101,60,52),1+.04*field(22)+.038*field(1024)+.019*field(512,10)))
    write('cranberry_r',208+7*field(840))
    write('pressed_glass_r',6+np.abs(field(42,n=256))*3)
    # Worn, semi-transparent voile and a knitted grey-green cardigan.
    top=np.exp(-y*10)
    hem=((y>.91)&(y<.92))|((y>.951)&(y<.962))|(y<.045)
    tiny=np.sin(x*533)*np.sin(y*982)
    floral=(np.sin(2*pi*x*14+.6*np.sin(y*47))**4*np.cos(y*42)**6)
    base=rgb((238,228,204),1+field(82)*.015+field(1024)*.019+tiny*.022)
    base-=np.dstack((top*10,top*24,top*44))+np.dstack((hem*77,hem*57,hem*92))
    write('voile_decal',np.dstack((base,np.clip(134+floral*62+hem*67+top*65+tiny*30+field(512)*16,7,250))))
    write('voile_decal_r',219+8*tiny)
    knit=np.sin(x*244*pi+2.27*np.cos(y*146*pi))*.4+np.cos(x*122*pi)*.6
    write('knit',rgb((105,133,114),1+.14*knit+.04*field(42)+.039*field(1024)))
    normal('knit',knit,.26)
    write('knit_r',207+knit*17)
    wool=grain(phmap('poly_wool_herringbone','Diffuse'))
    write('coat',rgb((97,78,63),1+.207*wool+.039*field(28)+.047*field(1024)))
    normal('coat',wool,.176);write('coat_r',211+15*wool)
    # Fine pebbled hide and a patch rubbed back by wrists on the chair arms.
    hide=grain(acgmap('Leather026_1K','Color'))
    write('leather',rgb((105,62,39),1+.051*hide+.023*field(16)))
    normal('leather',hide,.076)
    write('leather_r',114+hide*9+field(9)*6)
    xx=x[::4,::4];yy=y[::4,::4]
    rub=field(26,7,n=256)+field(99,n=256)*.65
    alpha=np.exp(-((xx-.5)*3.9)**2-((yy-.524)*4.6)**2)
    write('scuff_decal',np.dstack((rgb((176,120,85),1+.045*rub),np.clip((94+rub*42)*alpha,0,180))))
    write('scuff_decal_r',142+rub*13)
    # The last enamel atlas cell is shared by sliced bread and cake crumbs.
    pores=np.maximum(0,crumb-1.02)
    write('crumb',rgb((233,212,166),1-.073*crumb-.51*pores+.026*field(18,n=512)))
    normal('crumb',crumb+pores,.413);write('crumb_r',202+15*crumb)
if __name__=='__main__':finish()
