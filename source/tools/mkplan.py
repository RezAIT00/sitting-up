"""Writes plan.json, the measured house. Metres. Blender axes: +X east, +Y north, +Z up. three.js = (x, z, -y)."""
import json, os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G,U,B=0.0,2.95,-2.45
rooms={
 # x0,y0,x1,y1 = inside faces of the walls
 'hall':    dict(floor='ground',z=G,h=2.65,rect=[4.70,0.25,6.95,6.60],owner='DOWN'),
 'living':  dict(floor='ground',z=G,h=2.65,rect=[0.25,0.25,4.56,5.10],owner='DOWN'),
 'kitchen': dict(floor='ground',z=G,h=2.65,rect=[0.25,5.24,4.56,9.95],owner='DOWN'),
 'mudroom': dict(floor='ground',z=G,h=2.65,rect=[4.70,6.74,6.95,9.95],owner='HOUSE'),
 'landing': dict(floor='upper',z=U,h=2.50,rect=[4.70,1.70,6.95,6.60],owner='UP',note='open stairwell x 6.00-6.95, y 1.70-5.45; walkway x 4.70-6.00 with a balustrade along x=6.00'),
 'closet':  dict(floor='upper',z=U,h=2.50,rect=[4.70,0.25,6.95,1.56],owner='UP',note='linen closet'),
 'nana':    dict(floor='upper',z=U,h=2.50,rect=[0.25,0.25,4.56,5.10],owner='UP',note="Nana's bedroom"),
 'sewing':  dict(floor='upper',z=U,h=2.50,rect=[0.25,5.24,4.56,9.95],owner='UP',note='sewing room, where the player sleeps'),
 'bath':    dict(floor='upper',z=U,h=2.50,rect=[4.70,6.74,6.95,9.95],owner='UP'),
 'basement':dict(floor='basement',z=B,h=2.15,rect=[0.25,0.25,6.95,5.10],owner='HOUSE',note='stairs come down inside it along the east wall; a black crawl-space opening in the north wall, x 1.2-2.2, 0.5 m high, 0.9 m above the floor'),
}
# axis = the wall's normal axis; at = the two wall faces; span = opening along the wall; bottom/top above that floor
doors=[
 dict(id='front',   a='hall',b='outside',axis='y',at=[0.0,0.25],span=[4.95,5.90],top=2.10,hinge=[4.95],swing='into hall',kind='old oak front door, oval bevelled glass, brass letter slot and peephole'),
 dict(id='living',  a='hall',b='living',axis='x',at=[4.56,4.70],span=[2.60,4.10],top=2.20,kind='cased opening, no door'),
 dict(id='kitchen', a='hall',b='kitchen',axis='x',at=[4.56,4.70],span=[5.70,6.50],top=2.05,hinge=[6.50],swing='into kitchen',kind='painted panel door, glass knob'),
 dict(id='mudroom', a='hall',b='mudroom',axis='y',at=[6.60,6.74],span=[4.95,5.75],top=2.05,hinge=[4.95],swing='into mudroom',kind='painted panel door'),
 dict(id='back',    a='mudroom',b='outside',axis='y',at=[9.95,10.20],span=[5.40,6.30],top=2.05,hinge=[6.30],swing='into mudroom',kind='back door, upper half glass, thin curtain, loose latch'),
 dict(id='basement',a='hall',b='basement',axis='y',at=[5.45,5.59],span=[6.05,6.80],top=2.00,hinge=[6.80],swing='into the back hall (north)',kind='narrow plank door, slide bolt on the hall side'),
 dict(id='nana',    a='landing',b='nana',axis='x',at=[4.56,4.70],span=[1.95,2.75],top=2.05,hinge=[1.95],swing="into Nana's room",kind='six-panel door, many coats of cream paint, crystal knob'),
 dict(id='closet',  a='landing',b='closet',axis='y',at=[1.56,1.70],span=[4.90,5.60],top=2.05,hinge=[5.60],swing='onto the landing',kind='panel door'),
 dict(id='sewing',  a='landing',b='sewing',axis='x',at=[4.56,4.70],span=[5.70,6.50],top=2.05,hinge=[6.50],swing='into sewing room',kind='panel door'),
 dict(id='bath',    a='landing',b='bath',axis='y',at=[6.60,6.74],span=[4.95,5.70],top=2.05,hinge=[4.95],swing='into bathroom',kind='panel door, frosted upper pane'),
]
windows=[
 dict(id='living_s', room='living', axis='y',at=[0.0,0.25],span=[1.30,3.30],bottom=0.65,top=2.15,kind='pair of double-hung sashes, sheer curtains, heavy drapes'),
 dict(id='living_w', room='living', axis='x',at=[0.0,0.25],span=[0.70,1.60],bottom=0.65,top=2.15,kind='double-hung'),
 dict(id='kitchen_n',room='kitchen',axis='y',at=[9.95,10.20],span=[1.50,2.90],bottom=1.05,top=2.10,kind='over the sink, cafe curtain'),
 dict(id='kitchen_w',room='kitchen',axis='x',at=[0.0,0.25],span=[6.20,7.10],bottom=0.90,top=2.10,kind='double-hung'),
 dict(id='nana_s',   room='nana',   axis='y',at=[0.0,0.25],span=[1.30,2.90],bottom=0.60,top=2.05,kind='pair of double-hung sashes, lace; this is the window that opens at the end'),
 dict(id='nana_w',   room='nana',   axis='x',at=[0.0,0.25],span=[3.90,4.60],bottom=0.75,top=2.05,kind='double-hung'),
 dict(id='sewing_n', room='sewing', axis='y',at=[9.95,10.20],span=[1.60,2.90],bottom=0.70,top=2.05,kind='double-hung'),
 dict(id='bath_n',   room='bath',   axis='y',at=[9.95,10.20],span=[5.50,6.20],bottom=1.10,top=2.05,kind='frosted'),
 dict(id='stair_e',  room='landing',axis='x',at=[6.95,7.20],span=[3.00,4.00],bottom=0.75,top=2.05,kind='tall sash over the stairs, streetlight and moving branch shadows fall through it onto the steps'),
 dict(id='base_w',   room='basement',axis='x',at=[0.0,0.25],span=[2.20,2.90],bottom=1.75,top=2.10,kind='shallow hopper window at ground level, half buried in snow'),
]
stairs=[
 dict(id='main',x=[6.00,6.95],y_bottom=1.70,y_top=5.45,z0=G,z1=U,risers=16,going=0.25,note='climbs north along the east wall. Walking DOWN you face the big hall mirror'),
 dict(id='basement',x=[6.05,6.95],y_top=5.30,y_bottom=2.30,z0=B,z1=G,risers=13,going=0.25,note='directly under the main stairs, descends south from the basement door; open wooden treads'),
]
mirrors=[
 dict(id='hall',room='hall',pos=[6.48,0.27,1.10],size=[0.78,1.75],normal=[0,1,0],note='THE mirror. Full length, heavy old frame, foxed silver. South wall beside the front door, faces the stairs'),
 dict(id='mantel',room='living',pos=[0.62,3.20,1.75],size=[1.10,0.75],normal=[1,0,0],note='over the fireplace'),
 dict(id='vanity',room='nana',pos=[4.52,3.95,1.25],size=[1.05,0.80],normal=[-1,0,0],panels=3,note='three folding panels. The bed is behind you when you face it'),
 dict(id='bath',room='bath',pos=[4.72,8.00,1.55],size=[0.45,0.60],normal=[1,0,0],note='medicine cabinet door, opens'),
 dict(id='cheval',room='sewing',pos=[3.95,9.40,0.95],size=[0.50,1.45],normal=[-0.707,-0.707,0],note='tilting floor mirror in the corner'),
 dict(id='basement',room='basement',pos=[0.55,0.80,0.80],size=[0.70,1.30],normal=[0.80,0.60,0],note='the one you missed: leans behind the shelves, cracked, not on the list until late'),
]
clocks=[dict(id='grandfather',room='hall',pos=[4.95,4.95,0]),dict(id='mantel',room='living',pos=[0.55,3.20,1.28]),dict(id='kitchen',room='kitchen',pos=[2.40,5.26,1.95])]
photos=[dict(id='p1',room='living',where='mantel, left end'),dict(id='p2',room='living',where='on top of the TV'),dict(id='p3',room='living',where='side table beside the armchair'),
 dict(id='p4',room='hall',where='wall along the stairs, by step 5'),dict(id='p5',room='hall',where='wall along the stairs, by step 11'),dict(id='p6',room='landing',where='wall beside the sewing-room door'),dict(id='p7',room='nana',where='bedside table')]
furniture=[ # floor footprints of what everybody must agree on: x0,y0,x1,y1
 dict(id='bed',room='nana',rect=[0.35,1.35,2.40,2.95],h=0.62,note='old double bed, headboard on the WEST wall, she lies with her head to the west, feet pointing at the door'),
 dict(id='nightstand',room='nana',rect=[0.35,3.02,0.80,3.45],h=0.65,note='candle, dish with the two pennies, photo p7, water glass with dentures, pill organiser'),
 dict(id='vigil_chair',room='nana',rect=[1.35,3.15,1.95,3.75],h=0.95,note='the chair you sit in, turned to the bed; checkpoint'),
 dict(id='vanity',room='nana',rect=[4.05,3.35,4.56,4.55],h=0.76),
 dict(id='wardrobe',room='nana',rect=[1.80,4.50,3.10,5.10],h=1.95),
 dict(id='sofa',room='living',rect=[1.25,0.75,3.35,1.65],h=0.85,note='floral, clear plastic cover, back to the front window'),
 dict(id='armchair',room='living',rect=[3.30,4.15,4.15,5.00],h=1.00,note="Nana's recliner, body-shaped hollow, crocheted blanket"),
 dict(id='tv',room='living',rect=[1.30,4.45,2.10,5.00],h=1.05,note='big CRT in a wooden cabinet, screen faces south'),
 dict(id='fireplace',room='living',rect=[0.25,2.45,0.70,3.95],h=1.25),
 dict(id='kitchen_table',room='kitchen',rect=[1.55,6.60,2.95,7.60],h=0.75,note='four chairs; one is always slightly pulled out'),
 dict(id='counter',room='kitchen',rect=[0.25,9.33,3.55,9.95],h=0.91,note='sink under the window'),
 dict(id='stove',room='kitchen',rect=[0.25,8.40,0.90,9.16],h=0.91),
 dict(id='fridge',room='kitchen',rect=[3.75,9.20,4.52,9.95],h=1.70,note='rounded old fridge; the card hangs on its door'),
 dict(id='phone',room='kitchen',rect=[4.45,7.55,4.56,7.80],h=1.60,note='yellow wall telephone with a long curled cord; answering machine on the small shelf under it'),
 dict(id='bathtub',room='bath',rect=[6.15,7.20,6.95,8.90],h=0.60,note='clawfoot, shower curtain on a ring'),
 dict(id='sink',room='bath',rect=[4.70,7.70,5.20,8.30],h=0.85), dict(id='toilet',room='bath',rect=[4.70,8.80,5.40,9.30],h=0.80),
 dict(id='single_bed',room='sewing',rect=[0.30,8.00,1.25,9.90],h=0.55), dict(id='sewing_table',room='sewing',rect=[1.70,9.25,2.85,9.90],h=0.76),
 dict(id='dress_form',room='sewing',rect=[2.90,5.32,3.40,5.82],h=1.55,note='dressmaker dummy under a white sheet'),
 dict(id='furnace',room='basement',rect=[0.40,3.70,1.50,4.80],h=1.90,note='old converted boiler, fire visible through a slot'),
 dict(id='fusebox',room='basement',rect=[2.70,0.25,3.20,0.40],h=1.70,note='south wall, ten breakers; working at it your back is to the whole room'),
 dict(id='laundry_lines',room='basement',rect=[2.20,1.20,5.60,4.40],h=2.00,note='three lines of hanging white bed sheets between the stairs and the fuse box'),
 dict(id='washer',room='mudroom',rect=[4.70,7.60,5.35,8.90],h=0.90,note='washer and dryer'),
 dict(id='coat_hooks',room='mudroom',rect=[6.70,7.10,6.95,8.60],h=1.80,note='coats and a hat that look like a person'),
]
start=dict(room='hall',pos=[5.42,0.75,0],yaw_deg=90,note='just inside the front door, facing north. yaw 0 = +X, counter-clockwise')
plan=dict(units='m',axes='Blender: +X east, +Y north, +Z up. three.js = (x, z, -y)',eye=1.62,outer=[0,0,7.20,10.20],levels=dict(basement=B,ground=G,upper=U),
 rooms=rooms,doors=doors,windows=windows,stairs=stairs,mirrors=mirrors,clocks=clocks,photos=photos,furniture=furniture,start=start)
json.dump(plan,open(os.path.join(root,'plan.json'),'w'),indent=1)
# checks
bad=[]
def inside(r,R,e=0.12): return r[0]>=R[0]-e and r[1]>=R[1]-e and r[2]<=R[2]+e and r[3]<=R[3]+e
def hit(a,b): return a[0]<b[2]-1e-6 and b[0]<a[2]-1e-6 and a[1]<b[3]-1e-6 and b[1]<a[3]-1e-6
for f in furniture:
    if not inside(f['rect'],rooms[f['room']]['rect']): bad.append(('outside',f['id']))
for i,a in enumerate(furniture):
    for b in furniture[i+1:]:
        if a['room']==b['room'] and hit(a['rect'],b['rect']): bad.append(('overlap',a['id'],b['id']))
for d in doors: # clear zone 0.8 m in front of doors
    for side in ('a','b'):
        rn=d[side]
        if rn=='outside': continue
        R=rooms[rn]['rect']; s=d['span']
        if d['axis']=='x': z=[d['at'][0]-0.8,s[0],d['at'][0],s[1]] if R[2]<=d['at'][0]+1e-6 else [d['at'][1],s[0],d['at'][1]+0.8,s[1]]
        else: z=[s[0],d['at'][0]-0.8,s[1],d['at'][0]] if R[3]<=d['at'][0]+1e-6 else [s[0],d['at'][1],s[1],d['at'][1]+0.8]
        for f in furniture:
            if f['room']==rn and hit(f['rect'],z): bad.append(('blocks door',f['id'],d['id'],rn))
print('problems:',bad or 'none')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
fig,ax=plt.subplots(1,3,figsize=(17,8.6),facecolor='white')
for a,(fl,t) in zip(ax,[('basement','Basement'),('ground','Ground floor'),('upper','Upstairs')]):
    a.set_title(t,fontsize=15); a.set_aspect('equal'); a.set_xlim(-0.5,7.7); a.set_ylim(-0.5,10.7); a.add_patch(Rectangle((0,0),7.2,10.2 if fl!='basement' else 5.35,fc='#3a3a3a'))
    names=[n for n,r in rooms.items() if r['floor']==fl]
    for n in names:
        x0,y0,x1,y1=rooms[n]['rect']; a.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='#f4efe4')); a.text((x0+x1)/2,(y0+y1)/2+(0.1 if n!='landing' else -1.2),n,ha='center',fontsize=11,weight='bold',color='#555')
    for d in doors+windows:
        fl2={rooms[k]['floor'] for k in (d.get('a'),d.get('b'),d.get('room')) if k in rooms}
        if fl not in fl2 or (d['id']=='basement' and fl!='ground'): continue
        s=d['span'];c='#f4efe4' if d in doors else '#7db7e8'
        a.add_patch(Rectangle((d['at'][0],s[0]) if d['axis']=='x' else (s[0],d['at'][0]),*( (d['at'][1]-d['at'][0],s[1]-s[0]) if d['axis']=='x' else (s[1]-s[0],d['at'][1]-d['at'][0])),fc=c))
    for f in furniture:
        if f['room'] in names:
            x0,y0,x1,y1=f['rect']; a.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc='#cdb89a',ec='#8a7355')); a.text((x0+x1)/2,(y0+y1)/2,f['id'].replace('_','\n'),ha='center',va='center',fontsize=6.5)
    for m in mirrors:
        if m['room'] in names: a.plot(*m['pos'][:2],marker='D',color='#c0392b',ms=9)
    for s in stairs:
        if (s['id']=='main' and fl in('ground','upper')) or (s['id']=='basement' and fl=='basement'):
            y0,y1=min(s['y_bottom'],s['y_top']),max(s['y_bottom'],s['y_top']); n=s['risers']-1
            for i in range(n+1): a.plot(s['x'],[y0+i*s['going']]*2,color='#777',lw=1)
    a.axis('off')
fig.text(0.5,0.02,'red = mirrors, blue = windows, lines = stairs',ha='center',fontsize=12); plt.tight_layout(rect=(0,0.03,1,1)); plt.savefig(os.path.join(root,'reference','plan.png'),dpi=75)
