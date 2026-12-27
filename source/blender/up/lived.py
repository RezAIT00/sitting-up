"""Secondary form and relief for the published rooms. Uses build.py's coordinate stack."""
def textiles():
    mat('brocade','975951',.83,0,'brocade',.38)
    mat('braid','654139',.85,0,'braid')
    mat('cent','a75c37',.32,.86,'cent')
    mat('week','39668f',.36,0,'week')
    mats['case']=mats['burl'];scales['case']=.31
    mat('pomade','c29c59',.2,.35,alpha=.81)
    mat('smoke','969e91',.16,.14,alpha=.66)
def cent_cap(j,x,y):
    with xf((x,y,.65841),.251 if j==1 else -1.171):
        def head(u,v):
            r=.00879*(1-v)+.000003
            return r*cos(u*tau),r*sin(u*tau),0
        count=48
        points=[head(i/count,0) for i in range(count)]
        mesh(points,[tuple(range(count))],'cent',False,[(.5+x/.018,.5+y/.018) for x,y,z in points])
def week_day(i):
    mesh([(-.011,-.038,.0031),(.011,-.038,.0031),(.011,-.002,.0031),(-.011,-.002,.0031)],[(0,1,2,3)],'week',False,[(i/7,0),((i+1)/7,0),((i+1)/7,1),(i/7,1)])
def petals():
    with xf((.71,3.239,.65)):
        for k in (0,1,2):
            with xf(rot=k*tau/3+.411):
                for x in [-.007,0,.007]:
                    y=.0465+abs(x)*.273
                    with xf((x,y,.00921+(y-.042+x*x/.094)*.82),(.695,-x*12,0)):
                        for i in range(5):
                            t=i*tau/5
                            oval((.0021*cos(t),.0021*sin(t),0),(.0038,.0024,.0004),'rose',t,n=8)
                        oval((0,0,.00022),(.0026,.0026,.00045),'brass',n=8)
                for s in [-1,1]:
                    oval((.014*s,.046,.01435),(.01,.0037,.00041),'mint',(.742,-s*.22,0),n=10)
def pressed_sheet():
    # All the way round the mattress from the hanging hem, across the body and down again.
    group('st_nana_pressed_sheet')
    # Tapered wrinkles with loose clusters rather than parallel corrugation.
    local=random.Random(421)
    stress=[]
    for i in range(62):
        x=local.uniform(.03,.98);y=local.uniform(.07,.93)
        angle=local.uniform(-1,1) if i<24 else local.uniform(-2.2,2.2)
        stress.append((x,y,cos(angle),sin(angle),local.uniform(.039,.16),local.uniform(.005,.014),local.uniform(.0018,.0086)))
    def cotton(u,v):
        b=2*v-1
        x=.448+1.887*u+.007*sin(11*v+u*3)
        w=abs(b)
        q=max(0,(w-.626)/.374)
        side=copysign(1,b)
        ripple=.6*sin(57*u+4*q+2.1*sin(24*u+q))+sin(98*u-2.4*q+3*sin(24*u))*.56+.4*sin(143*u+q*4+2*sin(17*u))
        flutter=.006*sin(25*u-q*8)+.0085*ripple+.006*cos(16*u+q*3)
        y=2.15+side*(.716*min(1,w/.626)+.102*(1-exp(-7.4*q))+q*flutter)
        z=.624-.436*q**1.44
        z+=.009*sin(8*u+q*5)*q+.019*sin(19*u+q*3)*q**2+.003*ripple*q
        # Tensile wrinkles from each tucked corner, long puckering at waist.
        def pleat(a,f,s,p):return exp(-a*a/(s*s))*sin(f*a+p)
        strain=.0048*pleat(u-.272+.172*sin(5*v)+v*.037,115,.097,.5)+.0061*pleat(v-.417-.135*sin(u*3),86,.138,.26)
        strain+=.0053*pleat(v-.25-.079*cos(9*u),116,.049,2*u)+.0031*pleat(u-.57-.08*cos(7*v),163,.115,0)
        strain+=.0032*sin(33*u+27*v+sin(41*v))*sin(57*u-31*v)+.0021*cos(111*v+12*sin(7*u+v))
        z+=strain*(.33-.19*q)
        for x0,y0,a,b,h,k,r in stress:
            p=u-x0;t=v-y0
            if p*p+t*t>h*h*3:continue
            g=(a*p+b*t)/h;l=(b*p-a*t)/k+.31*sin(g*4)
            if abs(l)>3:continue
            z+=r*exp(-g*g-l*l)*(1.37-2.8*l*l)*(.67+.38*sin(7*g))
        z-=.016*exp(-((x-1.3)**2/.19+(y-2.336)**2/.053))
        return x,y,z
    # Keep the ridges broad enough for the low, nearly grazing flame.
    # Sub-pixel crests used to shadow single triangles within lit cotton.
    import numpy as np
    sheet=np.asarray([[cotton(i/162,j/117) for i in range(163)] for j in range(118)])
    z=sheet[22:96,:,2]
    for axis,reps in ((0,2),(1,4)):
        for _ in range(reps):
            padded=np.pad(z,1,mode='edge')
            neighbors=(padded[2:,1:-1]+padded[:-2,1:-1] if axis==0 else padded[1:-1,2:]+padded[1:-1,:-2])
            z[:]=z*.5+neighbors*.25
    for _ in range(14):
        for left,right,limit in [(z[:,:-1],z[:,1:],.00102),(z[:-1,:],z[1:,:],.00179)]:
            diff=right-left
            excess=.45*(diff-np.clip(diff,-limit,limit))
            left+=excess
            right-=excess
    surface('washed',lambda u,v:sheet[round(117*v),round(162*u)],162,117,(2.94,3.79))
    for v in [.009,.015,.984,.99]:
        line([cotton(i/160,v) for i in range(161)],.0017,'linen',5)
    # Antique folded Ohio star counterpane lying just beyond her feet.
    group('st_nana_quilt')
    def layer(u,v,k):
        w=2*v-1
        q=max(0,(abs(w)-.736)/.264)
        side=copysign(1,w)
        drop=max(0,(u-.496)*1.985)
        x=2.211+.193*min(1,u/.496)+(.041+k*.013)*(1-exp(-drop*5))+.006*sin(6*v+.4)+.007*sin(15*v+5*u)+.008*q-.004*(k-1)
        x+=.022*exp(-((v-.594)/.134)**2)*(1-u)+.006*sin(29*v+2*u)*drop
        z=.634+.017*k-.292*q**1.54+.004*sin(pi*u)-.17*drop**1.36-.025*drop*sin(7*v)
        z+=.022*exp(-((v-.201)/.049)**2)*u
        y=2.15+side*(min(1,abs(w)/.736)*.711+(.116+.018*k)*(1-exp(-q*7)))
        # The post presses back on the outer layer. Slack at the corner
        # hangs in two broad flutes. The left corner turns farther under.
        a=u+.039*side
        diagonal=sin(9*a-1.72*q+.64*side)+.44*cos(16*a+q+.8*side)
        gather=q*q*(3-2*q)
        turn=min(1,max(0,(abs(w)-.653)/.32))
        depth=.029*diagonal*turn*(.31+.69*q)
        x+=.014*sin(8*v+3*u)*q+.036*turn*sin(pi*u)+.037*gather*(1-u)*cos(3*a+q)
        x+=.038*gather*(.78+.22*side)*sin(6*u+.2*side)+.025*gather*drop
        y+=side*(depth+.031*gather*sin(4*u-.86*q)-.036*drop*gather)
        z+=.134*gather*drop+.084*gather*(.5+.5*cos(6.1*u+.68*side))+.033*turn*drop
        z+=.027*gather*sin(7*u+1.3*side)-.012*turn*diagonal
        z+=.004*sin(32*v-2*u)+.0025*(sin(u*21+8*v)+cos(v*134-6*u))+.002*sin(92*v-11*u)+.014*sin(11*u+4*v)*q
        return x,y,z
    # Only the top and visible folded edges are drawn.
    surface('quilt',lambda u,v:layer(u,v,2),49,162,(.241,1.218))
    for side in [0,1]:
        def roll(u,v):
            k=2-2*v
            x,y,z=layer(side,u,k)
            return x+(side*2-1)*.004*sin(2*pi*v)**2,y,z-.002*side*sin(2*pi*v)**2
        surface('velvet',roll,126,12,(4.69,.075),side==1)
        for k in range(3):
            line([layer(side,j/126,k) for j in range(127)],.0033,'velvet',6)
        surface('velvet',lambda u,v:layer(u,side,2*v),28,4,(.841,.07),side==1)
        line([layer(j/34,side,2) for j in range(35)],.005,'velvet')
    # Stored latching case, tucked well behind the rail.
    group('st_nana_case')
    with xf((1.25,2.33,0),.067):
        box((0,0,.066),(.739,.417,.132),'case',.032,4)
        box((0,0,.138),(.741,.417,.042),'burl',.017)
        for x in [-.245,.245]:
            box((x,.21,.12),(.044,.011,.052),'brass',.006)
        line([(-.102,.212,.093),(-.09,.253,.093),(.09,.253,.093),(.102,.212,.093)],.012,'ebony',9)
def worn_art(where,w,h,material,tilt=0,face=pi/2):
    with xf(where,(0,tilt,face)):
        box((0,.013,0),(w,.024,h),'walnut',.004)
        box((0,-.001,0),(w-.023,.005,h-.023),'pages',.001)
        for s in [-1,1]:
            for t,o,r in [('walnut',.008,.016),('brass',.018,.004),('burl',.024,.007)]:
                box((s*(w/2-o),-.006,0),(r,.017,h-2*o+r),t,.002,2)
                box((0,-.006,s*(h/2-o)),(w-2*o,.017,r),t,.002,2)
        surface(material,lambda u,v:((u-.5)*(w-.077),-.0043,(v-.5)*(h-.077)),1,1)
        box((0,-.0061,0),(w-.054,.00155,h-.054),'glass',.0005)
def personal():
    group('st_nana_pictures')
    worn_art((.278,1.505,1.571),.394,.297,'etchtrees',.019)
    worn_art((.278,3.034,1.648),.288,.409,'lily',-.031)
    worn_art((.278,3.379,1.441),.266,.222,'thicket',.043)
    worn_art((1.009,5.074,1.589),.645,.476,'wood',.014,0)
    with xf((.266,2.162,1.691),pi/2):
        box((0,.003,0),(.038,.021,.324),'ebony',.003)
        box((0,.003,.059),(.215,.022,.036),'ebony',.003)
        box((0,-.008,0),(.025,.006,.307),'brass',.002)
        box((0,-.008,.059),(.201,.006,.023),'brass',.002)
        for x,z in [(-.087,.059),(.087,.059),(0,.139),(0,-.138)]:
            oval((x,-.012,z),(.014,.005,.014),'brass',n=10)
        hoop((0,-.014,.059),.04,.0025,'brass',(pi/2,0,0))
    # Hand-carved leaf crest on the headboard.
    group('st_nana_crest')
    with xf((.431,2.15,1.218),pi/2):
        for s in [-1,1]:
            line([(s*(.044+.154*u/24),-.006,.006+.047*sin(u/24*pi*1.44)) for u in range(25)],.015,'walnut',9)
            for j in range(5):
                a=(j+1)*.278*s
                oval((.074*sin(a),-.019,.073*cos(a)),(.04,.033,.122-.011*j),'burl',(0,a,0),12)
                line([(.038*sin(a),-.038,.038*cos(a)),(.084*sin(a),-.036,.084*cos(a)),(.122*sin(a),-.027,.122*cos(a))],.0028,'walnut',5)
        oval((0,-.027,.003),(.096,.051,.067),'walnut')
        hoop((0,-.046,.003),.031,.003,'burl',(pi/2,0,0),.71)
    # Hand-braided bedroom mat. Spiral weft is baked into the tile.
    group('st_nana_mat')
    with xf((2.411,3.642,.003),-.251):
        lathe((0,0,0),[(0,0),(0,.555),(.003,.561),(.009,.558)],'wool',90,.68)
        v=[(.559*cos(t*tau/92),.38*sin(t*tau/92),.009) for t in range(92)]
        mesh(v,[tuple(range(92))],'braid',False,[(.5+x/1.121,.5+y/.763) for x,y,z in v])
        hoop((0,0,.006),.56,.0048,'velvet',ratio=.68,n=95)
    group('dy_vigil_chair')
    with xf((1.65,3.45,0),-.18):
        def blanket(u,v):
            x=.038+u*.153+.008*sin(6*v+3*u)
            y=.271+.052*math.tanh((v-.5)*31)+.007*sin(23*u+6*v)+.006*cos(31*u-5*v)
            z=.938-.694*abs(v-.5)**1.2+.006*sin(23*u+4*v)
            return x,y,z
        surface('wool',blanket,24,46,(.39,1.5))
        for i in [0,1]:
            for k in range(29):
                x,y,z=blanket(k/28,i)
                line([(x,y,z),(x+U(-.002,.002),y+.003,z-.019),(x+U(-.008,.008),y+.008,z-U(.035,.063))],.0012,'terry',4)
def scan(k,loc,a=0,scale=1.):
    """Read only source mesh data, remap materials explicitly and discard foreign nodes."""
    path=ROOT/'downloads/UP/ph'/k
    with bpy.data.libraries.load(str(next(path.glob('*.blend'))),link=False) as (src,dst):
        dst.objects=[k]
    o=dst.objects[0];data=o.data
    geom_mat=mat('scan_'+k,'b2a486',.48,.76 if k=='round_spectacles' else 0)
    nt=geom_mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    for i,(suffix,slot) in enumerate([('diff','Base Color'),('rough','Roughness'),('nor_gl','Normal')]):
        im=next((path/'textures').glob(k+'_'+suffix+'_1k.*'))
        Tex=nt.nodes.new('ShaderNodeTexImage');Tex.image=bpy.data.images.load(str(im),check_existing=True)
        Tex.location=(-780,400-i*354);output=Tex.outputs[0]
        if i:Tex.image.colorspace_settings.name='Non-Color'
        if im.suffix=='.exr':
            dst=MAPS/(k+'_'+suffix+'.png')
            if not dst.exists():
                _ = Tex.image.pixels[0];Tex.image.filepath_raw=str(dst);Tex.image.file_format='PNG';Tex.image.save()
            Tex.image=bpy.data.images.load(str(dst),check_existing=True);Tex.image.colorspace_settings.name='Non-Color'
        if slot=='Normal':
            normal=nt.nodes.new('ShaderNodeNormalMap');normal.location=(-463,-151)
            nt.links.new(output,normal.inputs['Color']);output=normal.outputs[0]
        nt.links.new(output,bs.inputs[slot])
    v=[p.co.copy() for p in data.vertices];low=min(p.z for p in v)
    vs=[(p.x*scale,p.y*scale,(p.z-low)*scale) for p in v]
    uv=[tuple(u.uv) for u in data.uv_layers.active.data]
    with xf(loc,a):
        group('st_'+room+'_'+k)
        for i,srcmat in enumerate(data.materials):
            polys=[p for p in data.polygons if p.material_index==i]
            if not polys:continue
            mesh(vs,[tuple(p.vertices) for p in polys],'glass' if 'glass' in srcmat.name.lower() else 'scan_'+k,[p.use_smooth for p in polys],[uv[j] for p in polys for j in p.loop_indices])
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.meshes.remove(data)

def linen_corner():
    group('st_closet_side')
    for y in [.785,1.4585]:
        box((6.613,y,1.025),(.59,.026,2.05),'paint',.003)
    box((6.610,1.471,1.024),(.59,.022,2.048),'paint',.004,rot=.009)
    box((6.312,1.462,1.025),(.028,.052,2.05),'paint',.004,rot=.036)
    for z in [.117,.52,.885,1.441,1.961]:
        box((6.616,1.126,z),(.56,.654,.026),'paint',.004)
    group('co_side_press',(6.61,1.126,1.02));box((6.61,1.126,1.02),(.596,.723,2.04),'ink',0)
    group('st_closet_side')
    with xf((6.336,1.142,.896),-pi/2):
        box((0,-.002,0),(.128,.006,.032),'brass',.002)
        box((0,-.005,0),(.113,.004,.022),'pages',.002)
    # The player reaches from the west, through the open front of these shelves.
    for z,h,n in [(.13,.042,6),(.533,.0425,5),(1.454,.045,6)]:
        for j in range(n):
            soft_stack((U(6.568,6.64),U(1.056,1.165),z+h*(j+.5)),U(.435,.512),U(.389,.453),h+.005,['towel1','washed','fold5','waffle','towel0','towel2'][j],pi/2+U(-.05,.061))
    with xf((6.588,1.027,.899),pi/2):
        group('ac_sheets',(0,.222,.158))
        group('dy_sheets_pile',(0,.117,.146))
        for k in range(7):
            soft_stack((U(-.016,.016),U(-.014,.011),.0245+k*.048),U(.363,.43),U(.412,.465),.051,['washed','waffle','fold0','washed','fold3','linen','washed'][k],U(-.05,.05),lace_target=k==3)
    marker('sheets',(6.59,1.027,1.048))
def folded_towel(c,w,length,cl,az=0):
    with xf(c,az):
        def hanging(u,v):
            s=v-.5
            x=(u-.5)*w+.009*cos(v*9+u*5)+.009*sin(v*2.3)
            y=(.021+.012*abs(s))*math.tanh(36*s)+(.007*cos(17*u+6*v)+.012*sin(31*u-v*3))*abs(s)*1.5
            z=.026-length*abs(s)**1.184+.005*cos(19*u+v*4)*abs(s)+s*.106
            return x,y,z
        surface(cl,hanging,43,42,(1,2.4))
        for v in [.015,.072,.094,.963,.988]:
            line([hanging(i/46,v) for i in range(47)],.0028,'linen',6)
def bath_detail():
    group('st_bath_accessories')
    worn_art((4.726,9.037,1.778),.39,.306,'cliff',-.021)
    # Rolled bath tissue with a loose hanging leaf.
    for x in [5.269,5.449]:
        rod((x,9.943,.621),(x,9.842,.621),.013,'nickel')
        rod((x,9.947,.621),(x,9.927,.621),.034,'nickel')
    rod((5.269,9.842,.621),(5.449,9.842,.621),.011,'nickel')
    lathe((5.3,9.842,.621),[(0,.021),(0,.052),(.002,.055),(.111,.055),(.113,.052),(.113,.021)],'linen',36,rot=(0,pi/2,0))
    surface('linen',lambda u,v:(5.3+.111*u,9.787-.018*(1-v)**2+.004*sin(11*u),.475+v*.146+.006*sin(17*u)*(1-v)),24,9,(.29,.38))
    box((4.826,9.033,1.21),(.241,.551,.03),'paint',.005)
    for y in [8.831,9.23]:
        rod((4.714,y,1.032),(4.912,y,1.195),.011,'paint')
        box((4.71,y,1.105),(.02,.03,.182),'paint')
    jar(4.825,8.881,1.225,.115,.147,'china','rose')
    jar(4.809,9.027,1.225,.094,.151,'glass','nickel')
    for i in range(15):
        a=i*tau/5;r=.024 if i%4 else .008
        oval((4.81+r*sin(a),9.027+r*cos(a),1.246+.033*(i//5)),(.039,.039,.041),'linen',n=10)
    # Clear tumbler holding cotton swabs.
    lathe((4.855,9.118,1.225),[(0,0),(0,.031),(.076,.033),(.077,.03),(.009,.027),(.008,0)],'glass')
    for i in range(13):
        a=tau*i/13;z=U(1.312,1.35)
        end=(4.854+.028*cos(a),9.118+.028*sin(a),z)
        rod((4.85+.009*cos(a),9.115+.009*sin(a),1.235),end,.0015,'bone',n=6)
        oval(end,(.006,.006,.014),'linen',n=7)
    # Towel rail beside the basin.
    rod((4.80,7.337,1.208),(4.80,7.666,1.208),.009,'nickel')
    for y in [7.337,7.666]:
        rod((4.711,y,1.208),(4.80,y,1.208),.014,'nickel')
        rod((4.707,y,1.208),(4.735,y,1.208),.031,'china')
    folded_towel((4.797,7.505,1.205),.248,.745,'terry',pi/2)
    # Soap shelf moulded into the backsplash.
    oval((4.784,7.781,.936),(.134,.119,.023),'china',p=.6)
    rod((4.702,7.784,.913),(4.774,7.784,.924),.023,'china')
    oval((4.799,7.785,.961),(.06,.081,.031),'wax',.404,p=.67)
    for s in [-1,0,1]:
        oval((4.823,8.001+s*.024,.803),(.012,.007,.035),'ink',p=.76)
    # Upturned edge on a worn chenille mat, striped bands and knotted ends.
    with xf((5.744,8.194,.0005),-.073):
        box((0,0,.007),(.563,.972,.013),'terry',.006)
        for s in [-1,1]:
            for i in [0,1,3,4,8]:
                box((0,.001+s*(.461-.012*i),.014),(.546,.007,.002),'velvet' if i in (1,4) else 'linen',.0007)
            for k in range(56):
                x=(k-27.5)*.0096
                line([(x,s*.484,.006),(x,s*.492,.003),(x+U(-.007,.007),s*U(.505,.524),.003)],.002,'terry',5)
    # Medicine-cabinet latch and two paint-clogged barrels.
    group('dy_cabinet_bath',(4.741,7.766,1.55))
    for z in [1.353,1.756]:
        rod((4.741,7.766,z-.033),(4.741,7.766,z+.033),.007,'nickel')
    oval((4.745,8.231,1.551),(.031,.033,.052),'nickel')
    group('st_bath_books')
    for i in range(3):
        with xf((4.836,9.08,.801+i*.012),U(-.071,.129)):
            box((0,0,.0055),(.161,.215,.011),'pages',.003)
            surface(['wood','lily','etchtrees'][i],lambda u,v:((u-.5)*.16,(v-.5)*.217,.01163),1,1)
def sewing_detail():
    group('st_sewing_art')
    worn_art((.277,8.743,1.529),.477,.368,'forest',-.019)
    with xf((2.042,8.612,0),-.36):
        for side in [-1,1]:
            for t in [-1,1]:turned(.176*side,.165*t,0,.437,.023,'paint')
            rod((.169*side,-.175,.418),(.169*side,-.232,.849),.016,'paint')
        box((0,0,.437),(.427,.394,.044),'paint',.017)
        box((0,-.212,.765),(.40,.032,.154),'paint',.012,rot=(.128,0,0))
        oval((0,.009,.48),(.387,.366,.074),'brocade',p=.47,n=28)
    group('co_sewing_chair',(2.042,8.612,.39));box((2.042,8.612,.39),(.427,.429,.78),'ink',0)
    group('st_sewing_bobbins')
    with xf((.257,6.395,1.368),pi/2):
        box((0,0,0),(.88,.015,.79),'paint',.011)
        for s in [-1,1]:
            box((s*.413,-.039,0),(.027,.064,.76),'burl',.004)
            for z in [-.353,.353]:rod((s*.413,-.071,z),(s*.413,-.076,z),.006,'brass',n=10)
        for j in range(5):
            z=(j-2)*.14
            box((0,-.039,z-.049),(.816,.067,.014),'burl',.003)
            box((0,-.072,z-.052),(.815,.010,.018),'paint',.002)
            for k in range(9):
                x=(k-4)*.086+U(-.004,.004)
                with xf((x,-.0405,z-.042),(U(.035,.08),U(-.061,.061),.04)):
                    rod((0,0,-.003),(0,0,.074),.004,'walnut',n=8)
                    if R.random()<.146:continue
                    matl=R.choice(['wool','velvet','mint','terry','linen','dress','rose','wax'])
                    tall=U(.052,.085);r=U(.020,.026);r1=U(.52,.94)*r
                    for h in [0,tall-.006]:
                        rod((0,0,h),(0,0,h+.006),r,'pages' if (k+j)%3 else 'burl',n=15)
                    rod((0,0,.006),(0,0,tall-.006),r1,matl,n=20)
                    if (j+k)%4==0:
                        line([(.85*r1,-.45*r1,tall*.67),(.15*r1,-r1,tall*.5),(.114*r1,-.038,.004),(-.008,-.043,-.02),(-.007,-.041,-.041)],.0009,matl,5)
    group('st_sewing_stitches')
    with xf((2.697,9.325,.7601),-.153):
        tomato()
    with xf((2.626,9.555,.7804),.341):
        for s in [-1,1]:
            hoop((.029*s,-.062,.004),.022,.0034,'brass',ratio=1.29,n=22)
            line([(.02*s,-.038,.004),(.006*s,0,.004),(0,.112,.004)],.0036,'nickel')
        rod((0,0,0),(0,0,.012),.007,'brass')
    group('st_sewing_quiltrolls')
    for k in range(5):
        with xf((1.389+k*.057,8.946,.063),U(-.09,.09)):
            rod((0,-.099,0),(0,.10,.026),.03,['linen','dress','quilt','wool','terry'][k],n=20)
    group('st_sewing_lamp')
    lathe((1.796,9.707,.761),[(0,.068),(.013,.071),(.024,.058),(.036,.019),(.236,.012),(.248,.024),(.266,.027)],'brass')
    lathe((1.796,9.707,1.013),[(0,.111),(.009,.113),(.139,.063),(.143,.065)],'shade',36)
    group('la_lamps_1',(1.796,9.707,1.091))
    oval((1.796,9.707,1.091),(.055,.055,.09),'tube')


def small_things():
    # Worn roll-top brass photo moulding, at the same seated angle as the print.
    group('dy_photo_p7')
    with xf((.453,3.326,.6506),pi/2-.089):
        with xf(rot=(-.13,0,0)):
            w=.175;h=.175*.69
            for s in [-1,1]:
                x=s*(w/2-.006)
                rod((x,-.00025,.003),(x,-.00025,h-.003),.00147,'brass',n=10)
                z=h*.5+s*(h/2-.006)
                rod((-w/2+.004,-.00025,z),(w/2-.004,-.00025,z),.00155,'brass',n=10)
                for k in range(24):
                    oval((x,-.00121,.006+k*(h-.012)/23),(.0023,.00142,.0027),'brass',n=6)
                for k in range(36):
                    oval((-.081+k*.162/35,-.00126,z),(.0024,.00152,.0024),'brass',n=6)
            for s in [-1,1]:
                for t in [-1,1]:
                    oval((.081*s,-.00175,h*.5+t*(h/2-.006)),(.007,.003,.007),'brass',n=9)
    # Two stray bent bobby pins and the short end of a hair.
    group('st_nana_vanity')
    for j in range(2):
        with xf((4.137+.041*j,3.692+.012*j,.7613),-.32+.76*j):
            line([(.0017*sin(i*.86),i*.003,.00065) for i in range(16)]+[(.003,.049,.00051),(.006,.045,.00067),(.006,0,.00072)],.0008,'ebony',5)
    # Vanity tray with softly worn gilding. Bottles sit behind it.
    with xf((4.257,4.292,.761),.148):
        lathe((0,0,0),[(0,0),(0,.073),(.008,.082),(.013,.088),(.014,.084),(.006,.073),(.005,0)],'brass',40,1.49)
        hoop((0,0,.014),.087,.0011,'brass',ratio=1.49,n=44)
        for i in range(36):
            a=i*tau/36
            x=.051*cos(a)+.005*sin(3*a)
            y=.079*sin(a)
            oval((x,y,.0101+U(-.00041,.00039)),(.0093,.0093,.0093),'shell',n=7)
        line([(.052*cos(i*tau/36),.079*sin(i*tau/36),.01) for i in range(37)],.00063,'pages',5)
        for x,y in [(-.012,.018),(.017,-.025)]:
            hoop((x,y,.0077),.0104,.0017,'brass',ratio=1.13,n=18)
            oval((x+.012,y,.0102),(.0096,.0092,.0092),'shell',n=10)
    group('st_nana_vanity')
    # A postcard tucked inside the mirror frame, deliberately tilted.
    with xf((4.501,3.84,.926),-pi/2):
        with xf(rot=(-.075,-.114,0)):
            box((0,0,0),(.151,.001,.098),'pages',.00045)
            surface('birds',lambda u,v:((u-.5)*.142,-.00102,(v-.5)*.09),1,1)
    # Slippers are open at the heel. Match their tiny piping to each rand.
    group('dy_slippers')
    for s in [-1,1]:
        with xf((1.082+.073*s,3.172+.022*s,.001),-.196+.087*s):
            line([(.047*spow(cos(t*tau/54),.71),.115*spow(sin(t*tau/54),.71),.027) for t in range(55)],.0048,'velvet')
            for k in range(2):
                with xf((0,-.059,.08),.28+.72*k):
                    line([(.018*sin(t*tau/19),.007*sin(t*tau/19)*cos(t*tau/19),.004+.003*cos(t*tau/19)) for t in range(20)],.00192,'velvet')
def last_landing():
    # Short, scalloped net over the stair sash. Leave the centre free for branch shadows.
    group('st_stair_valance')
    rod((6.827,2.913,2.139),(6.827,4.087,2.139),.008,'brass')
    for s in [-1,1]:
        rod((6.95,3.5+.55*s,2.139),(6.827,3.5+.55*s,2.139),.008,'brass')
        oval((6.827,3.5+.589*s,2.139),(.024,.027,.024),'walnut',n=12)
    def net(u,v):
        a=u*tau*16+.53*sin(16*u+v)
        z=2.149-(.197+.046*cos(2*pi*u)+.033*cos(12*pi*u+.45)+.008*cos(40*pi*u))*(1-v)
        return 6.829+.015*sin(a)+.012*sin(.5*a-.62*v)+.003*cos(4*a),2.95+1.1*u,z
    surface('lace',net,163,11,(5.1,1.1),True)
    for v in [0,.066,.918,1]:line([net(i/163,v) for i in range(164)],.0019,'linen',5)
    for i in range(16):
        hoop((6.827,2.98+i*.069,2.137),.013,.0017,'brass',(pi/2,0,0),1.2,10)

    # Framed print at the closed end, hard to see from the first step.
    group('st_landing_end')
    worn_art((6.345,6.571,1.544),.491,.334,'mountain',-.013,0)
    # Twin-strand wire from old extension bells follows the door trim.
    group('st_landing_extension')
    # Round, faded insulation. Arc around the frame rather than mitring
    # the pair at right angles.
    mat('flex','786854',.58)
    for s in [0,1]:
        pts=[V(p) for p in [(4.741,3.046,1.845),(4.721,3.045,1.795),(4.712,3.021,1.728),(4.709,2.901,1.693),(4.709,2.901,1.563),(4.709,2.901,1.485),(4.709,2.897,1.266),(4.709,2.901,1.02),(4.711,2.904,.798),(4.709,2.901,.451),(4.71,2.902,.231),(4.729,2.902,.189),(4.739,2.901,.151)]]
        for _ in range(2):
            pts=[pts[0]]+[a.lerp(b,t) for a,b in zip(pts,pts[1:]) for t in [.25,.75]]+[pts[-1]]
        line([(x,y+s*.00333,z+.0022*s) for x,y,z in pts],.00138,'flex',9)
    for h in [1.498,1.023,.455]:
        box((4.714,2.907,h),(.011,.019,.003),'brass',.001)
    # Polished edges over HOUSE's nineteen black cast-iron blades.
    group('st_landing_vent_lips')
    mat('worniron','a29278',.58,.21)
    for i in range(19):
        y=4.712-.1425+i*.016
        box((5.86,y,.01111),(.155,.005,.0014),'worniron',.00053,2)
    # Fine ceiling pull loop on the sconce.
    group('st_landing_sconce')
    line([(4.724,3.763,1.823),(4.737,3.782,1.66),(4.734,3.781,1.619)],.0016,'brass',6)
    oval((4.734,3.781,1.606),(.018,.018,.033),'burl',n=10)
def bath_window():
    group('st_bath_window')
    # New growth, thin pinnae, leaf tips that have dried under the glass.
    mat('maidenhair','9aa85c',.48,0,'frond',.04).name='up_maidenhair_thin'
    mat('stipe','888438',.61)
    box((6.029,9.844,1.045),(.433,.208,.022),'paint',.004)
    for x in (5.874,6.162):
        rod((x,9.938,.926),(x,9.778,1.034),.012,'paint')
    with xf((6.039,9.842,1.056),.23):
        lathe((0,0,0),[(0,0),(0,.068),(.005,.076),(.014,.077),(.018,.068),(.024,.053),(.121,.077),(.133,.08),(.139,.076),(.14,.071),(.133,.069),(.106,.062)],'china',32)
        rod((0,0,.105),(0,0,.119),.063,'ebony',n=32)
        for i in range(18):
            a=tau*i/18; h=U(.089,.243);l=U(.128,.215)
            if sin(a+.23)>.2:l=min(l,.064/sin(a+.23))
            with xf((0,0,.109),a):
                def shoot(t):return l*t,.018*sin(pi*t),h*sin(t*2.09)-t*t*.129
                line([shoot(i/14) for i in range(15)],.00136,'stipe',6)
                for side in [-1,1]:
                    for j in range(3,12):
                        x,y,z=shoot(j/12)
                        le=.012+.035*sin(j/13*pi)
                        def leaf(u,v):
                            return x+le*.51*u,y+side*le*u+le*.204*sin(pi*u)*(2*v-1),z+.013*sin(3.6*u)+.003*sin(pi*v)-.009*u*u+.007*u*sin(3*j+i)
                        surface('maidenhair' if i%7 else 'stipe',leaf,4,2,(1,1),False)
    # Back-of-door hooks are avoided so the frosted door can still swing.
    group('st_bath_fartowel')
    rod((6.551,9.952,1.74),(6.551,9.914,1.74),.009,'nickel')
    oval((6.551,9.912,1.74),(.031,.027,.036),'nickel',n=12)
    def towel(u,v):
        return (6.551+(u-.5)*(.119+.239*(1-v))+.027*sin(v*8),9.912+.018*sin(23*u+5*v)+.008*sin(37*u-2*v),.812+.94*v+.094*cos(u*tau*2)*(1-v)-.213*v*(u-.5)**2)
    surface('terry',towel,52,41,(.77,2.05))
    for v in [.034,.06,.117]:line([towel(i/56,v) for i in range(57)],.003,'linen',6)


def guest_bed():
    mat('camp','9aa093',.78,0,'camp',1.36).name='up_camp_thin'
    mat('kilim','795849',.91,0,'kilim',1.26)
    def throw(u,v):
        a=2*u-1
        q=max(0,(abs(a)-.712)/.288)
        body=exp(-((v-.35)/.222)**2-((a-.076)/.385)**2)
        x=copysign(min(abs(a)/.712,1)*.413+.084*(1-exp(-q*7.2)),a)
        x+=q*(.013*cos(v*36+q*4)+.007*sin(v*75-q*3)+.016*sin(v*18+q))
        y=-.843+v*1.478+.008*sin(12*u+7*v)+.021*q*sin(13*v+8*u)
        z=.595-.247*q**1.446+.019*q*cos(11*v+3*u)
        z+=.006*sin(15*u+4*v+sin(23*v))+.003*sin(37*v+2*a)+.0036*cos(51*u+14*v)
        z-=.0015*body
        return x,y,z
    surface('camp',throw,66,78)
    for s in [0,1]:
        line([throw(s,j/78) for j in range(79)],.0033,'terry',6)
        line([throw(j/66,s) for j in range(67)],.0038,'linen',6)
    surface('camp',lambda u,v: (throw(u,1-v*.105)[0],throw(u,1-v*.105)[1],throw(u,1-v*.105)[2]+.012+.009*sin(v*pi)),48,7,(1,.105),True)
    line([(x,y,z+.012) for x,y,z in (throw(j/66,.895) for j in range(67))],.005,'terry',6)
    with xf((1.357,-1.688,.001),.083):
        def strip(u,v):
            return (u-.5)*1.194+.006*cos(v*21),(v-.5)*1.814+.005*sin(14*u),.006+.0019*cos(v*36)+.018*exp(-u*33-(v-.77)**2/.017)
        surface('kilim',strip,19,58)
        for s in [0,1]:
            line([strip(s,i/58) for i in range(59)],.004,'burl',6)
            line([strip(i/19,s) for i in range(20)],.004,'terry',6)
            for j in range(42):
                x,y,z=strip((j+.5+.068*sin(11*j+s))/42,s)
                d=s*2-1
                line([(x,y,z),(x-.001,y+d*.009,.005),(x+.002*sin(j),y+d*.017,.0043),(x+.009*sin(17*j),y+d*(.032+.007*sin(13*j)),.0041)],.0042,'terry',8)

def cabinet_stock():
    mat('labels','ddceb0',.68,0,PAPER/'cabinet.jpg').name='up_pharmacy_thin'
    def label(i,func):
        pts=[func(u/32,v) for v in range(2) for u in range(33)]
        faces=[(u,u+1,u+34,u+33) for u in range(32)]
        tex=[((i%4+.01+.98*(j%33)/32)*.25,(3-i//4+.01+.98*(j//33))*.25) for f in faces for j in f]
        mesh(pts,faces,'labels',True,tex)
    rows=[
       [(0,.053,.142,'bone','nickel'),(1,.048,.059,'amber','ink'),(2,.068,.048,'china','rose'),(3,.049,.103,'mint','bone'),(4,.047,.077,'amber','bone'),(5,.039,.056,'bone','mint')],
       [(6,.058,.15,'mint','nickel'),(7,.033,.09,'amber','ink'),(8,.057,.071,'bone','brass'),(9,.048,.114,'amber','bone'),(10,.049,.061,'rose','nickel'),(11,.042,.138,'pages','china')],
       [(12,.068,.071,'amber','ebony'),(13,.048,.145,'amber','nickel'),(14,.082,.083,'rose','bone'),(15,.053,.13,'china','mint')]]
    for row,shelf in enumerate([1.286,1.47,1.645]):
        for j,(i,w,h,col,cap) in enumerate(rows[row]):
            x=U(4.633,4.663)
            y=[[7.837,7.899,7.967,8.047,8.109,8.163],[7.841,7.901,7.957,8.029,8.091,8.157],[7.85,7.93,8.025,8.119]][row][j]
            with xf((x,y,shelf),U(-.68,.29)):
                r=w/2
                if i in [3,11,15]:
                    box((0,0,h*.5),(w*.79,w,h),'pages' if i==11 else 'bone',.0016)
                    label(i,lambda u,v:(w*.395+.00051,(u-.5)*w,h*(.29+.39*v)))
                    for k in [.071,.086,.758,.955]:
                        box((w*.396,0,k*h),(.00072,w*.93,.00154 if k!=.758 else .009),cap,.00015)
                    box((0,0,h+.0003),(w*.75,w*.976,.00065),'linen',.0003)
                    continue
                ratio=(.914 if h<w*1.63 else .545 if i in [0,6,7,13] else .73)
                neck=h*(.661 if i in [7,13] else .745)
                lathe((0,0,0),[(0,.0),(0,r*.85),(.002,r*.95),(.004,r),(neck-.007,r),(neck,r*.94),(neck+.005,r*ratio),(h*.84,r*ratio)],col,26)
                lid=min(.019,h*.251)
                lathe((0,0,h-lid),[(0,0),(0,(ratio+.079)*r),(lid*.24,(ratio+.099)*r),(lid-.002,(ratio+.112)*r),(lid,(ratio+.04)*r),(lid,0)],cap,24)
                if i==7:oval((0,0,h+.009),(.017,.017,.031),'ebony',n=13)
                if i in (0,6,9):
                    for j in range(22):
                        a=tau*j/22
                        p=r*(ratio+.102)
                        rod((p*cos(a),p*sin(a),h-lid+.003),(p*cos(a),p*sin(a),h-.002),.0006,cap,n=5)
                l=.005+h*.058;top=min(l+w*.756,neck-.007)
                label(i,lambda u,v:((r+.0003)*cos((u-.5)*3.18),(r+.0003)*sin((u-.5)*3.18),l+(top-l)*v))
    # Gauze and a loose safety pin in the gap above the cold cream.
    for i in range(2):
        x=4.65
        with xf((x,8.169,1.663+.036*i),.09):
            lathe((.035,0,0),[(0,.006),(0,.018),(.059,.018),(.061,.017),(.061,.006),(0,.006)],'waffle',23,rot=(0,-pi/2,0))
            hoop((.035,0,0),.012,.00084,'linen',(0,pi/2,0),n=18)
    line([(4.691,7.817,1.2868),(4.693,7.819,1.2868),(4.696,7.855,1.2868),(4.688,7.859,1.2868),(4.687,7.82,1.2868),(4.69,7.817,1.2868)],.00063,'nickel',5)

