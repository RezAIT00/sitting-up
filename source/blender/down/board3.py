"""Assemble unmodified game screenshots beside the photographs used as references."""
from pathlib import Path
import json,sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from compare import first, real, picture, proof, section, write, out
meta=json.loads((out/'round3.json').read_text(encoding='utf-8-sig')) if (out/'round3.json').exists() else {}
def game(name,title):
    p='r3_'+name
    r=meta[p+'.png']
    assert r['ok'] and (out/(p+'.png')).is_file()
    # The hall batch straddled the renderer switchover. Tag only those specific captures.
    if r.get('id') in ('1798383140289-45992-0','1798383140289-45992-1'):
        title+='  /  earlier renderer'
    return first(p,title+'  /  '+format(r['triangles'],',')+' triangles across all passes  /  '+str(r['calls'])+' calls')
def lily():
    return picture('https://www.bafloristonline.com/system/images/cache/c20085f93042c2e8e6d569b579c601bf.370x493.jpg','Loose lilies  /  Blooming Artistry','https://www.bafloristonline.com/product/fresh-cut-lily-bouquet')
def vinyl():
    return picture('https://plasticcoversandupholstery.com/assets/sofa-8.webp','Fitted cover example  /  Ideal Home Upholstery','https://plasticcoversandupholstery.com/plastic-covers/')
def kitchen():
    return [section('Kitchen from the doorway',real('kitchen',1),game('door','The evening of December 26')),
        section('Flowers still in the wrap',lily(),game('lilies','Condolence bouquet')),
        section('The chair and the table edge',game('cardigan','Dropped sleeves'),game('table','Sewn hem and the walking stick')),
        section('The bread bag and the kitchen wall',game('bread','Polythene around a sliced loaf'),game('plate','Salt and pepper sets')),
        section('The refrigerator',game('notes','What she kept'),game('card','What she left for him')),
        section('The kitchen phone at 30 cm',real('phone',0),game('receiver','Touch-Tone receiver and cradle'))]
def living():
    return [section('Living room from the hall',real('living',0),game('living','View into the front room')),
        section('Clear fitted vinyl',vinyl(),game('vinyl','Where the cover lifts from the arm')),
        section('In front of the television',game('sofa','Pressure marks under the plastic'),game('television','Screen facing the sofa')),
        section('Nana’s chair',game('chair','Recliner and footstool'),game('plaid','Lap rug')),
        section('The end table',game('telephone','The silent extension'),game('pills','Sunday still open')),
        section('Her things',game('basket','Knitting in progress'),game('glasses','The TV guide'))]
def weekender():
    return picture('https://di2ponv0v5otw.cloudfront.net/posts/2026/11/25/6b0715073fce2b536f9f7740/m_6b071a6a1ae1adfc95bc2225.jpeg','Leather weekender  /  Poshmark','https://poshmark.com/listing/Vintage-Brown-Genuine-Leather-Weekender-Duffle-Bag-6b0715073fce2b536f9f7740')
def hall():
    return [section('Entrance',real('hall',0),game('start','First view')),
        section('The coat chair',proof('coat','Cycles'),game('coat','Baked light')),
        section('At the chair',proof('wool','Cycles'),game('wool','Wool in the game'))]
def ready(f):
    batch={'start':'h3','door':'k3','living':'l3'}[f]
    views=json.loads(Path(__file__).with_name(batch+'.json').read_text(encoding='utf-8-sig'))
    return all(meta.get(Path(v['out']).name,{}).get('ok') and (out/Path(v['out']).name).is_file() for v in views)
sections=[]
if ready('start'):
    h=hall()
    if meta.get('r3_bag.png',{}).get('ok'):
        h.append(section('The overnight bag',weekender(),game('bag','30 cm in the preview build')))
    write('round3-hall',h)
    sections+=h[:1]
if ready('door'):
    k=kitchen();write('round3-kitchen',k)
    sections+=k[:2]+k[-1:]
if ready('living'):
    l=living();write('round3-living',l+[section('Sweets',proof('sweets30','Cycles'),game('sweets','Cellophane and pressed glass'))])
    sections+=l[:2]
write('round3-cycles',[section('Kitchen',real('kitchen',1),proof('kitchen','The doorway')),section('Condolence bouquet',lily(),proof('flowers','Hanging lily and film')),section('Clear fitted vinyl',vinyl(),proof('elbow','Heat seal by the lamp')),section('Nana’s chair',real('living',2),proof('chairwide','Lap rug and workbasket')),section('What she put down',proof('weekly','Reading glasses'),proof('pills','Pill organiser')),section('Overnight bag',weekender(),proof('luggage','Beside the coat chair')),section('Handles and zipper',proof('luggage','Worn handles'),proof('zip','Brass teeth'))])

# These shots use the packed geometry in the game and two angles on the source solve.
def strip(title,frame):
    return section(title,frame).replace('class="pair"','style="display:block"').replace('<img ','<img style="aspect-ratio:auto" ')
sheet=[strip('Over the front of the chair',proof('sheet_test9F_37','Cycles  /  0, 7, 14 and 27')),
       strip('From the wall telephone',proof('sheet_test9F_162','Cycles  /  0, 6, 15 and 27'))]
if (out/'cycles'/'sheet_repeatF_162.png').is_file():
    sheet=[strip('From the wall telephone',proof('sheet_repeatF_162','Cycles  /  washed cotton, poses 0, 9, 17 and 27')),
           strip('At the seat',proof('sheet_repeatF_0_detail','30 cm  /  the joint between the two widths of percale'))]
    if (out/'cycles'/'sheet_repeatF_37.png').is_file():
        sheet.insert(0,strip('Over the front of the chair',proof('sheet_repeatF_37','Cycles  /  washed cotton, poses 0, 7, 14 and 27')))
if any((out/f).is_file() and meta.get(f,{}).get('ok') for f in ['fall.png','fall2.png']):
    from actions import chair
    current='fall2' if meta.get('fall2.png',{}).get('ok') else 'fall'
    t=chair(current)
    tag='Browser' if current=='fall2' else 'Browser with the earlier cloth surface'
    sheet.insert(0,strip('The kitchen chair',first(current,f'{tag}  /  before the turn, seated at {t[1]:.3f} s, dropping at {t[2]:.3f} s, settled at {t[3]:.3f} s')))
    sections.insert(0,sheet[0])
    if current=='fall2' and (out/'fall.png').exists():
        write('linen',[strip('First cloth surface',first('fall','Earlier screening')),sheet[0],*sheet[1:]])
elif frames:=sorted((out.parent/'SCARES').glob('*_r5_kitchen_chair.png')):
    sheet.insert(0,strip('The kitchen chair',picture(frames[-1],'Browser  /  scene test from SCARES')))
    sections.insert(0,sheet[0])
write('sheet',sheet)
if (out/'cycles'/'grate30.png').is_file():
    ref=picture('https://chimneymonkey.com/wp-content/smush-webp/2026/11/01-original-firebox-before-rebuild-des-plaines-300.jpg.webp','Before relining  /  Chimney Monkey','https://chimneymonkey.com/firebox-rebuild-des-plaines/')
    fire=[section('Inside the firebox',ref,proof('grate','Fireplace in Cycles')),
          section('View from the room and the hearth',proof('fireplace','From beside the doorway'),proof('grate30','The ends of the grate, 30 cm'))]
    if meta.get('r3_hearth.png',{}).get('ok'):
        fire.insert(0,section('Back in the room',game('chimney','From the doorway, baked light'),game('hearth','Above the ash, baked light')))
        sections+=fire[:1]
    write('fire',fire)
if sections:write('round3',sections)
# CHECK's fixed camera survey uses a single set of coordinates for every room.
# Keep it separate from the authoring batch above and name the bake it shows.
walk=out.parent/'CHECK'/'walk3'/'next'
def seen(room,i,title):
    return picture(walk/room/(str(i)+('_close' if i>5 else '')+'.png'),title+'  /  first final bake')
if all((walk/r/'6_close.png').exists() for r in ['kitchen','hall','living']):
    checked=[section('Standing in the hall',real('hall',0),seen('hall',1,'Entrance')),
             section('The grandfather clock',proof('dial30','Clock face in Cycles'),seen('hall',6,'Clock face at 30 cm')),
             section('A table full of food',real('kitchen',1),seen('kitchen',3,'Kitchen')),
             section('The wall telephone',real('phone',0),seen('kitchen',7,'The coil by the mouthpiece at 30 cm')),
             section('The corner by her chair',real('living',0),seen('living',5,'Living room')),
             section('Clear covers',vinyl(),seen('living',6,'Floral fabric through vinyl at 30 cm'))]
    write('walk',checked)
    if (out/'cycles'/'pinion.png').is_file() and (out/'cycles'/'pad.png').is_file():
        updates=[section('The telephone',seen('kitchen',7,'Earlier handset and cord'),proof('wire','New coil, earpiece and keys')),
            section('The edge of the cushion',seen('kitchen',6,'Earlier seat pad'),proof('pad','One continuous top panel with a rolled edge')),
            section('At the fridge',seen('kitchen',8,'Earlier magnets'),proof('magnets','New shapes in Cycles')),
            section('In the kitchen',seen('kitchen',3,'The foil at the far end of the table'),proof('aluminium','Folded foil over the dish')),
            section('By the sofa',seen('living',4,'Earlier shade and lamp'),proof('ginger','The glazed base and bound shade')),
            section('The mantel clock',seen('living',8,'Earlier pin and hands'),proof('pinion','New dome and spindle')),
            section('Beside the clock',proof('angels','Porcelain musicians'),proof('fireplace','The flue and hearth')),
            section('Clear covers',seen('living',6,'Existing cover on the cushions'),proof('fitted','Fitted under the rail'))]
        if (out/'cycles'/'glare.png').is_file():
            updates.append(section('Where each fold ends',proof('glare_old','First fold under the inspection light'),proof('glare','Tapered fold, same light')))
        write('detail',updates)
        write('detail-kitchen',updates[:4])
        write('detail-living',updates[4:])
