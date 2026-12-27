palette.update({'pressed_glass':('e7e9e3',.021,0,.64),'cellophane_plastic':('fff7e4',.107,.28,.19),'boots_wet':('404333',.28),'vase':('d4bd90',.23),'apple':('dd5229',.4),'glasses':('56483b',.22,.44),'spoon':('956646',.47),'throw':('928373',.87),
'bulb':('ffdda1',.35),'fox_decal':('895f36',.8),'scarf':('853733',.91),'mirror':('e7eeee',.045,1),'water_wet':('3d3028',.105,.41,.56),'blanket':('796148',.82)})
def scan(source,obj,k,pos,r=0,sc=1,glass=False):
    folder=Path('D:/Blender Videos/backyard-pov/assets/ph')/source
    with bpy.data.libraries.load(str(next(folder.glob('*.blend'))),link=False) as (src,dst):dst.objects=[obj]
    ob=dst.objects[0]
    mesh=ob.data
    # Collapse only the source scans with dense hidden surfaces, before moving
    # their origin. Preserve the original material groups and UV islands.
    if room!='hall' and k in ('apple','spoon','glasses','throw'):
        bpy.context.collection.objects.link(ob)
        dec=ob.modifiers.new('Small prop','DECIMATE')
        dec.ratio={'apple':.216,'spoon':.235,'glasses':.33,'throw':.35}[k]
        dec.use_collapse_triangulate=True
        deps=bpy.context.evaluated_depsgraph_get()
        clean=bpy.data.meshes.new_from_object(ob.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
        ob.modifiers.clear();ob.data=clean
        bpy.data.meshes.remove(mesh)
        mesh=clean
    rot=transform(r=r)
    points=[rot @ (v.co*sc) for v in mesh.vertices]
    center=Vector([.5*(min(v[i] for v in points)+max(v[i] for v in points)) if i<2 else min(v[i] for v in points) for i in range(3)])
    verts=[v-center+Vector(pos) for v in points]
    for part in range(2 if glass else 1):
        polys=[p for p in mesh.polygons if not glass or p.material_index==part]
        if not polys:continue
        uv=mesh.uv_layers.active.data
        emit(verts,[tuple(p.vertices) for p in polys],k if not part else 'glass',True,[tuple(uv[l].uv) for p in polys for l in p.loop_indices])
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(mesh)
def portrait(index,w,h,y):
    col=index%3;row=2-index//3
    l=.018;u=.982
    uv=[((col+a)/3,(row+b)/3) for a,b in [(l,l),(u,l),(u,u),(l,u)]]
    quad([(-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2)],'relatives',uv)
def bez(p,n=24):
    p=list(map(Vector,p))
    return [p[0]*(1-t)**3+3*p[1]*t*(1-t)**2+3*p[2]*t*t*(1-t)+p[3]*t**3 for t in [j/n for j in range(n+1)]]
def circles(x,y,z,rs,mat,r=0,n=48):
    for i,(radius,width) in enumerate(rs):hoop((x,y,z),radius,width,mat,r,n)
def medallion(p,size,k,n=8):
    with at(p):
        for j in range(n):
            a=tau*j/n
            ball((size*sin(a)*.57,0,size*cos(a)*.57),(size*.34,size*.27,size*.89),k,(0,a,0),8)
        ball((0,-.004,0),(size*.71,size*.36,size*.71),'bronze',n=10)
def turning(x,y,start,end,k,rad=.024):
    h=end-start
    profile=[(0,.68),(.027,1),(.061,1),(.07,.74),(.106,.68),(.17,.84),(.45,.63),(.534,.61),(.56,.9),(.586,.9),(.6,.71),(.626,.68),(.667,1.04),(.72,1.13),(.771,1.02),(.83,.65),(.858,.65),(.879,.93),(.904,.95),(.925,.71),(1,.71)]
    lathe((x,y,start),[(a*h,b*rad) for a,b in profile],k,14 if room=='hall' else 10)
def rimbox(p,w,h,rail,material='walnut'):
    with at(p):frame(w,h,rail,rail*.88,material)
def lightshade(p,radius,h,fringe=False):
    with at(p):
        lathe((0,0,0),[(-h*.5,radius),(-h*.48,radius),(-h*.21,radius*.79),(h*.31,radius*.59),(h*.5,radius*.55)],'shade',96,flute=.045)
        for z,r in [(-h*.5,radius),(h*.5,radius*.55)]:
            tube([(r*(1+.045*cos(12*tau*j/96))*cos(tau*j/96),r*(1+.045*cos(12*tau*j/96))*sin(tau*j/96),z) for j in range(97)],.0036,'bronze',5)
        if fringe:
            for j in range(144):
                a=tau*j/144;r=radius*(1+.045*cos(a*12))
                x=r*cos(a);y=r*sin(a);z=-h*.5
                tube([(x,y,z+.003),(x,y,z-.035),(x+.004*sin(j),y+.003*cos(j),z-.082+.005*sin(11*a))],.0017,'lace',4)
def ornate_hand(length,hour,id):
    w=length*(.078 if hour else .043)
    if id=='kitchen':
        box((0,0,length*.403),(w*1.27,.003,length*1.207),'iron',.001)
        return
    # pierced spade, arched ornamental wrought iron, bronze winding pin.
    box((0,0,length*.178),(w*.65,.0027,length*.693),'iron',.001)
    drum((0,0,0),w*1.35,.003,'iron',(pi/2,0,0),24)
    hoop((0,0,-.159*length),w*.814,w*.222,'iron',(pi/2,0,0),18)
    for s in [-1,1]:
        path=bez([(0,0,length*.455),(w*.74*s,0,length*.568),(w*1.936*s,0,length*.61),(0,0,length*.77)],14)
        tube(path,[w*(.203+.091*sin(i*pi/14)) for i in range(15)],'iron',8)
    tube([(0,0,length*t) for t in [.728,.775,.807,.848,1.01]],[w*.32,w*.29,w*.516,w*.41,.00025],'iron',10)
    if hour:ball((0,0,length*.613),(w*.57,.003,w*.61),'bronze',n=10)

def label(p,w,h,cut,r=0):
    l,t,R,b=cut
    with at(p,r):quad([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],'labels',[(x/1024,1-y/1024) for x,y in [(l,b),(R,b),(R,t),(l,t)]])
def drape(id):
    win=next(w for w in plan['windows'] if w['id']==id)
    a,b=win['span'];top=win['top']+.115;bottom=win['bottom']
    w=b-a;mid=(a+b)*.5
    living=win['room']=='living'
    pos=(mid,9.827,top) if id=='kitchen_n' else ((mid,.388,top) if id=='living_s' else (.372,mid,top))
    angle=0 if id=='kitchen_n' else (pi if id=='living_s' else pi/2)
    with group('dy_curtain_'+id,pos,angle):
        rod((-w/2-.176,0,0),(w/2+.176,0,0),.02,'bronze')
        for s in [-1,1]:
            ball((s*(w/2+.18),0,0),(.048,.043,.042),'gold')
            rod((s*(w/2+.085),0,0),(s*(w/2+.085),.13,-.018),.014,'bronze')
        def panel(center,width,drop,off,mat,nfold,seed,missing=-1):
            def pt(u,v):
                t=u*nfold
                sag=max(0,1-abs(t-missing-.5)*.66) if missing>=0 else 0
                a=tau*(t+.092*sin(9*u+2.1*v+seed)+.031*cos(seed+5*v)+.024*sin(23*u+v))
                x=center+(u-.5)*width*(1+.157*v**1.5)+.016*v*sin(seed+4*v)+.008*sin(14*u+seed)*v
                y=off+(.018+.008*v+.003*sin(t*2+seed))*sin(a)+.003*cos(2*a+v)+.004*sin(8*v+4*u)
                z=-drop*v-.058*sag**1.4*(1-.59*v)+.006*cos(a+seed)*v+.014*v**2*cos(t*1.491+seed)-.014*sin(pi*(t-.5))**2*(1-.64*v)-.009
                return x,y,z
            grid(7*nfold,6 if drop<.5 else 10,pt,mat,False,True,uvfn=lambda u,v:(u*(width*4 if mat=='cranberry' else (width*2.33 if mat=='net_cut' else 1)),(1-v)*(drop*2.33 if mat=='net_cut' else 1)))
            for v in [.009,1]:tube([pt(j/(6*nfold),v) for j in range(6*nfold+1)],.00135,'lace',4)
            for j in range(nfold):
                if j==missing:continue
                x,y,z=pt((j+.5)/nfold,0)
                hoop((x,off,0),.016,.00175,'bronze',(0,pi/2,0),8)
                rod((x,off,-.016),(x,y,z-.009),.003,'bronze',5)
        rod((-w/2-.115,-.089,0),(w/2+.115,-.089,0),.014,'bronze')
        panel(0,w+.206,.211 if living else .237,-.09,'voile_decal',round(w*13),1,3 if id in ('kitchen_n','living_s') else -1)
        for s in [-1,1]:
            panel(s*w*.438,w*(.251 if living else .193),top-(.106 if living else bottom+.032),-.009,'cranberry' if living else 'voile_decal',5,s+len(id))
            if living:panel(s*w*.237,w*.46,top-.41,.043,'net_cut',10,s)
