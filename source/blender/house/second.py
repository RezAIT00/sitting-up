"""Second pass. Object-space timber finishes and relief for proof rooms."""
palette.update({'pressed':palette['brass'],'stop':palette['cream'],'lowrail':palette['cream'],'palm':palette['rail'],'toggle':palette['porcelain']})
maps.update({'cream':(.476,.476,'enamel'),'porcelain':(.472,.472,'enamel'),'stile':(.128,2.08,'lockboard'),
             'lowrail':(.8,.2,'lowrail'),'stop':(.128,2.08,'stop'),'brass':(.16,.16,'alloy'),'pressed':(.056,.236,'pressed'),
             'palm':(.45,.92,'palm'),'toggle':(.08,.125,'toggle')})

# Reproject the assembled backplate in one plane. Keep chased details and
# polished high points on the brighter alloy used for the fasteners.
def plate_uv(g,x):
    inv=g.M.inverted()
    p=[inv@(Vector(v)+g.pivot) for v in g.verts]
    off=0
    for j,ids in enumerate(g.faces):
        if g.ids[j]==g.slots.get('brass'):
            if all(abs(p[i].y)<.02262 for i in ids) and len(ids)==4 and max(abs(p[i].x-x) for i in ids)>.005:
                g.ids[j]=g.slots.setdefault('pressed',len(g.slots))
                for k,i in enumerate(ids):
                    pt=p[i]
                    g.uv[off+k]=((pt.x-x+.028)/.056,(pt.z-.794)/.236)
        off+=len(ids)
def doorstop(g,a,b,swing,h,hinge):
    for x in [a+.016,b-.028]:
        l,r=(-.037,-.022) if swing>0 else (.022,.037)
        if (x==a+.016)==(hinge==a) or draft:g.box('cream',x,l,0,x+.012,r,h-.016)
        else:
            with g.at(frame((x+.012 if hinge==b else x,0,0),pi if hinge==b else 0)):
                if hinge==b:l,r=-r,-l
                g.box('stop',0,l,0,.012,r,h-.016,grain='z')
def lost_paint(g,m,x,X,z,Z):
    # A flat ridge pools at the foot of the raised field. The dribble
    # immediately under it remains attached to the edge of the rail.
    if m!='cream':return
    for sign in (-1,1):
        stream=random.Random(int(x*6127+z*1148+sign))
        for i in range(stream.randrange(1,3)):
            px=x+stream.uniform(.004,.019) if i==0 else X-stream.uniform(.005,.015)
            d=stream.uniform(.006,.026)
            q=localbatch(g,'paint',g.M.inverted()@g.pivot)
            q.lathe(m,px,sign*.01928,[(z-d,.00052),(z-d+.00074,.00104),(z-d+.0017,.00123),(z-d*.62,.00087),(z-.001,.00091),(z+.001,.00037)],7)
            g.wear.append(q)

papers=('hall','landing','nana','living','sewing','kitchen')
for m in papers:
    w,h,p,*_=maps[m]
    maps[m]=(w,h,'rag_'+p,'laid')
def strips(g,room,axis,line,s,start,a,b,lo,hi,u,v):
    if room not in papers or draft:
        g.side=(0 if s>0 else 1)+(0 if axis=='x' else 2)
        g.box(room,a,u,lo,b,v,hi)
        del g.side
        return
    # Wall itself stays unbroken behind the separate laps. Never leave
    # exposed backs on either side of an opening.
    g.side=(0 if s>0 else 1)+(0 if axis=='x' else 2)
    g.box(room,a,u if s>0 else .0021,lo,b,v if s<0 else -.0021,hi)
    def unique(seq):
        v=[]
        for k in sorted(seq):
            if not v or k-v[-1]>.00006:v.append(k)
        return v
    for strip in range(max(0,math.floor((a-start)/.53)),math.ceil((b-start)/.53)):
        base=start+strip*.53
        left=max(a,base);right=min(b,base+.53)
        if right-left<.0001:continue
        # The loose edge by the front door, and beside Nana's radiator.
        loose=None
        if room=='hall' and g.side==0 and strip==1:loose=(1.076,.094,.0068)
        if room=='hall' and g.side==2 and strip==3:loose=(.34,.079,.0053)
        if room=='nana' and g.side==2 and strip in (2,4):loose=(.389,.074,.0089)
        if room=='living' and g.side==2 and strip==3:loose=(.29,.059,.0057)
        miss=.003 if room=='hall' and g.side==0 and strip==1 else 0
        us=[left,right]+[base+t for t in (.002,.010) if left<base+t<right]
        zs=[lo,hi]
        if loose:
            h,d,r=loose
            us.extend([base+t for t in (.004,.017,.028,.038,.046,.056,.068,.081,.094,.115) if left<base+t<right])
            zs.extend([h+d*i/6 for i in range(-13,14) if lo<h+d*i/6<hi])
        us=unique(us);zs=unique(zs)
        rows=[];coords=[]
        for z in zs:
            for x in us:
                t=x-base
                v=.00011+max(0,1-t/.009)*(.00061+.00015*sin(z*18))
                if loose:
                    h,d,r=loose
                    v+=r*math.exp(-((z-h)/d)**4)*math.exp(-(t/.017)**2)*(.83+.17*cos(58*z))
                    v+=.0031*math.exp(-((t-.059)/.022)**2-((z-h+.024)/.043)**2)
                    v+=.0017*math.exp(-((t-.034)/.014)**2-((z-h-.054)/.020)**2)
                coords.append((x,s*v,z))
        k=g.points(coords);n=len(coords);w=len(us)
        g.points([(x,-.0023*s,z) for x,y,z in coords])
        for j in range(len(zs)-1):
            for i in range(w-1):
                q=j*w+i
                ids=[q,q+1,q+w+1,q+w][::-s]
                uv=[(coords[t][0],coords[t][2]+R[room]['z']+miss) for t in ids]
                g.face([k+t for t in ids],room,uv,True)
                g.face([k+n+t for t in ids[::-1]],room,uv[::-1])
        loop=list(range(w))+list(range(2*w-1,n,w))+list(range(n-2,n-w-1,-1))+list(range(n-2*w,0,-w))
        for i,j in zip(loop,loop[1:]+loop[:1]):
            g.face([k+i,k+j,k+j+n,k+i+n][::s],room)
    del g.side
def evidence():
    for m,a,b,z in [('hall',1.82,1.734,0),('landing',4.15,1.57,2.95)]:
        g=Batch('st_'+m+'_old_hook')
        pt=(4.713,a,b+.203+z)
        g.rod('iron',(4.696,a,b+.198+z),pt,.00144,9)
        g.rod('iron',pt,(4.714,a,b+.2036+z),.00335,12)
        g.finish()
    g=Batch('st_hall_ceil_hairline')
    k=g.points([(x,y,2.64945) for x,y in [(4.703,1.115),(4.703,1.705),(5.883,1.705),(5.883,1.115)]])
    g.face([k,k+1,k+2,k+3],'fissure',[(0,0),(0,1),(1,1),(1,0)])
    g.finish()
    g=Batch('st_hall_pencil')
    # The left flat of the kitchen casing as seen from the hall.
    k=g.points([(4.71954,y,z) for y,z in [(5.6505,.828),(5.705,.828),(5.705,1.532),(5.6505,1.532)]])
    g.face([k,k+1,k+2,k+3],'pencil',[(0,0),(1,0),(1,1),(0,1)])
    g.finish()
palette['fissure']=('675446',.95)
maps['fissure']=(1,1,'fissure')
palette['pencil']=('5f5449',.89)
maps['pencil']=(1,1,'pencil')

maps.update({'oak':(1.245,1.8,'strip'),'oakup':(1.245,1.8,'strip'),'rail':(.56,1.18,'walnut'),'mahogany':(.73,1.06,'walnut')})
palette['oakup']=palette['oak']
macros.append('oakup')
def boards(room,x,y,X,Y,z,holes):
    r=random.Random(574+sum(ord(i) for i in room))
    m='oakup' if z>2 else 'oak'
    g=Batch('st_'+room+'_strip_oak')
    nails=Batch('st_'+room+'_cut_nails')
    i=0
    while x<X-.0001:
        end=min(x+.057,X)
        if X-end<.006:end=X
        length=r.uniform(.36,2.041)
        # One repaired joint by the short side of the hall runner.
        if room=='hall' and i==15:length=1.132
        start=y
        while start<Y-.0001:
            stop=min(start+length,Y)
            if Y-stop<.245:stop=Y
            ox,oy=r.uniform(.01,1.22),r.uniform(.01,1.79)
            lean=r.uniform(-.00044,.00021)
            cup=r.uniform(.00019,.00064)
            slope=r.uniform(-.00034,.00031)
            for a,b,c,d in rectangles(x,end,start,stop,holes):
                if b-a<.002 or d-c<.002:continue
                a+=r.uniform(.00021,.00054);b-=r.uniform(.00019,.00045)
                c+=r.uniform(.00017,.00043);d-=r.uniform(.00021,.00058)
                def elev(f,t):
                    return z+lean+cup*((f-.5)*2)**2-.00016+slope*(f-.5)-.00048*sin(a*2.07+t*1.62)
                xs=(0,.016,.056,.5,.944,.984,1)
                ys=(c,c+.0012,d-.0012,d)
                v=[]
                for j,t in enumerate(ys):
                    for k,f in enumerate(xs):
                        ease=(.00079,.00021,0,0,0,.00021,.00079)[k]
                        v.append((a+(b-a)*f,t,elev(f,t)-ease-(.00061 if j in (0,3) else 0)))
                off=g.points(v);w=len(xs)
                def skin(ids,sm=False):
                    uv=[(g.verts[i][0]-a+ox,g.verts[i][1]-c+oy) for i in ids]
                    g.face(ids,m,uv,sm)
                for j in range(3):
                    for k in range(w-1):
                        p=off+w*j+k
                        skin([p,p+1,p+w+1,p+w],False)
                # Dark filled joint under the eased tongue. The long perimeter
                # faces share their complete loops with the top skin.
                p=g.points([(a,c,z-.011),(b,c,z-.011),(b,d,z-.011),(a,d,z-.011)])
                for j,loop in enumerate([list(range(off,off+w)),[off+(k+1)*w-1 for k in range(4)],list(range(off+4*w-1,off+3*w-1,-1)),[off+k*w for k in reversed(range(4))]]):
                    g.face(loop[::-1]+[p+j,p+(j+1)%4],'black')
                g.face([p+3,p+2,p+1,p],'black')
                repair=room=='hall' and i==15 and abs(d-1.382)<.002
                if r.random()<.165 or repair:
                    for f in ([.22,.79] if repair or r.random()<.29 else [r.choice((.195,.809))]):
                        t=d-r.uniform(.015,.026)
                        xx=a+(b-a)*f
                        h=elev(f,t)+.00012
                        # Oxide halo, shallow upset wood and the chamfered head.
                        rad=r.uniform(.00156,.00231)
                        nails.lathe('black',xx,t,[(h-.0016,rad*1.42),(h+.00024,rad*1.27)],8,False)
                        nails.lathe('iron',xx,t,[(h+.00014,rad),(h+.00039,rad),(h+.00053,rad*.79)],8,False)
            start=stop;length=r.uniform(.79,2.362)
        x=end;i+=1
    g.finish();nails.finish()

maps['plaster']=maps['skim']= (1.02,1.02,'calcimine')
palette['skim']=palette['plaster']
macros.append('skim')

def wallplate(g,u,s):
    # Moulded ivory phenolic. Broad rolled edge gives a narrow specular lip
    # above the ivory skirt, then an almost flat face. Dished screw bosses.
    rings=[]
    for dep,edge,r in [(.00003,0,.0048),(.0027,0,.0048),(.0039,.00052,.0046),(.0063,.00354,.0043),(.00692,.00511,.0037),(.007,.00681,.0033)]:
        w=.035-edge;h=.057-edge
        path=[]
        for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for j in range(5):
                f=(i+j/4)*pi/2
                path.append((u+a*(w-r)+r*cos(f),dep*s,b*(h-r)+r*sin(f)))
        start=g.points(path)
        uv=[(x-u+.04,z+.0625) for x,y,z in path]
        if rings:
            old,uv0=rings[-1]
            for i in range(20):
                j=(i+1)%20
                ids=[old+i,old+j,start+j,start+i]
                g.face(ids[::-s],'toggle',[uv0[i],uv0[j],uv[j],uv[i]][::-s],True)
        else:g.face(list(range(start,start+20))[::s],'toggle',uv[::s])
        rings.append((start,uv))
    g.face(list(range(start,start+20))[::-s],'toggle',uv[::-s])
maps['bath']=(.59,.59,'celadon')
