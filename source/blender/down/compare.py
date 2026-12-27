"""Read-only visual review. The reference photos load from their sites outside the game."""
from pathlib import Path
from html import escape
import json
here=Path(__file__).resolve().parent
out=here.parents[1]/'review'/'DOWN'
look=out/'cycles'
refs=json.loads((here/'refs.json').read_text(encoding='utf-8-sig'))
spokane='https://sweethousedreams.blogspot.com/2020/04/1899-victorian-in-spokane-washington.html'
retro='https://retrorenovation.com/2017/10/24/two-1948-kitchens-mary-duanes-time-capsule-house/'
phone='https://www.prc68.com/I/WE2554.html'
def picture(uri,label,site=None):
    uri=str(uri).replace(chr(92),'/')
    src=uri if site else 'file:///'+uri
    image=f'<img alt="{escape(label)}" src="{escape(src)}" referrerpolicy="no-referrer">'
    if site:image=f'<a href="{escape(site)}" target="_blank">{image}</a>'
    else:image=f'<button type="button" aria-expanded="false" onclick="this.setAttribute(\'aria-expanded\',this.getAttribute(\'aria-expanded\')!==\'true\')">{image}</button>'
    return f'<figure>{image}<figcaption>{escape(label)}</figcaption></figure>'
def proof(n,label):return picture(look/(n+'.png'),label)
def first(n,label):return picture(out/(n+'.png'),label)
def section(h,*figs,body=''):
    return '<section><h2>'+h+'</h2><div class="pair">'+''.join(figs)+'</div>' + ('<p>'+escape(body)+'</p>' if body else '')+'</section>'
def real(room,i):
    source=phone if room=='phone' else retro if room=='kitchen' and i==0 else spokane
    name='Western Electric 2554  ·  PRC68' if source==phone else 'Mary and Duane’s kitchen  ·  Retro Renovation' if source==retro else 'Spokane  ·  Sweet House Dreams'
    return picture(refs[room][i],name,source)
def page(parts):
    start="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sitting Up | Downstairs review</title>
<style>
body{margin:0;color:var(--foreground,inherit);font:14px/1.38 var(--font-sans,Arial,sans-serif)}
h2{font-size:16px;margin:0 0 9px;letter-spacing:-.025em;font-weight:600}
p,figcaption{font-size:12px;line-height:1.4;margin:6px 0;color:var(--muted-foreground,inherit)}
section{padding:12px 0;border-top:1px solid var(--border,#8885);break-inside:avoid}
section:first-of-type{border:0;padding-top:0}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-items:start;gap:10px 12px}
figure{margin:0;min-width:0}
button{display:block;width:100%;background:none;border:none;padding:0;cursor:zoom-in}
figure:has(button[aria-expanded="true"]){grid-column:1 / -1}
button[aria-expanded="true"]{cursor:zoom-out}
button[aria-expanded="true"] img{aspect-ratio:auto}
img{display:block;width:100%;height:auto;object-fit:contain;aspect-ratio:1.5;border-radius:var(--radius,3px)}
@media (max-width:430px){.pair{gap:6px}figcaption{font-size:11px}}
</style><body>"""
    return start+''.join(parts)+'</body></html>'
def write(name,parts): (out/(name+'.html')).write_text(page(parts),encoding='utf8')
if __name__=='__main__':
    k=section('Kitchen',real('kitchen',1),proof('kitchen','Kitchen entrance  ·  Cycles'))
    p=section('Wall telephone',real('phone',0),proof('phoneclose','Cradle and handset  ·  Cycles'))
    c=section('Coat chair',first('coat','First pass'),proof('coat','Simulated wool and folded scarf'))
    l=section('Living room',real('living',0),proof('living','Chintz and fitted vinyl  ·  Cycles'))
    write('side-by-side',[k,p,c,l])
    sections=[k,section('Cabinets and sink',real('kitchen',0),proof('counter','Cabinet finish and dish rack')),section('Worktop and table',real('kitchen',2),proof('table','December 26  ·  Tea and condolence food')),p,section('One message',proof('machine','Answering machine'),proof('cord','Long return loop')),section('The refrigerator',proof('sidephone','Finish near the handle'),proof('card30','Handwritten card on the enamel')),c,section('Entrance',proof('start','Starting view'),proof('wool','Coat detail')),l,section('Sofa and curtains',real('living',1),proof('sofa','Fitted vinyl at the seat')),section('Lamp and recliner',real('living',2),proof('tv','Recliner corner')),section('Coffee table',first('sweets30','First pass'),proof('sweets30','Pressed glass, cellophane and cotton')),section('Within reach',proof('chair','Bell, blanket and teacup'),proof('paper','Newsprint and pencil')),section('Mantel and frames',proof('mantle','Porcelain and flowers'),proof('photos','Mitred frames on the stair wall'))]
    write('photographs',[sections[i] for i in [0,1,2,3,6,8,9,10]])
    extras=[]
    if (look/'knit.png').exists() and (look/'elbow.png').exists():
        extras.append(section('Knit and vinyl',proof('knit','Cardigan on the pulled-out chair'),proof('elbow','Heat-sealed edge at the lamp end')))
    if (look/'condolence.png').exists():
        extras.append(section('Neighbours',proof('condolence','The card and the labelled casserole'),proof('table','The kitchen table')))
    write('kitchen',[sections[i] for i in [0,1,2,3,4,5]]+extras)
    write('hall',[sections[i] for i in [6,7,13]]+[section('Entry lamp and mirror',proof('lantern','Recessed bulb and fluted glass'),proof('mirror','Reflection of the stair')),section('Clock and mirror',proof('dial30','Clock face'),proof('glass30','Mirror glass'))])
    write('living',[sections[i] for i in [8,9,10,11,12]]+extras[:1])
    # Browser review uses the team's new 58 degree vertical setting.
    # Local Cycles stills use 70 degrees horizontally.
    names=[('kitchen2','kitchen','Kitchen entrance'),('kitchenTable','table','Food from the neighbours'),('receiver','phoneclose','Receiver'),('answer','machine','Answering machine'),('chaircoat','coat','Coat and scarf'),('portrait','photos','Stair portraits'),('sitting','living','Living room'),('sofaview','sofa','Vinyl and floral cushions'),('doily','sweets30','Sweets and newsprint')]
    games=[]
    reports=out/'captures.json'
    stats=json.loads(reports.read_text()) if reports.exists() else {}
    for name,render,title in names:
        if not (out/('game_'+name+'.png')).is_file():continue
        report=stats.get('game_'+name+'.png',{})
        label='Browser at 58 degrees vertically'
        if report.get('calls') and report.get('triangles'):
            label+=f" / {report['calls']:,} calls / {report['triangles']/1e6:.2f}M triangles"
        games.append(section(title,proof(render,'Cycles at 70 degrees horizontally'),first('game_'+name,label)))
    if games:
        games.insert(0,'<section><h2>Browser review at 23:13</h2><p>These nine views use the default game. The hall had temporary lights. The kitchen and living room had the first low-sample light maps from the 22:40 snapshot. Bright flecks and dark blocks in both rooms are visible in the browser. The Cycles column shows the newer furniture, including the revised lunch plate, walking stick, cardigan and vinyl edge. The sympathy card was blank in this game capture. Its print is now part of the front face.</p></section>')
        write('in-game',games)
        write('play-kitchen',games[:5])
        write('play-hall',games[:1]+games[5:7])
        write('play-living',games[:1]+games[7:])
    changes=[section('Kitchen before and after',first('kitchen','First pass'),proof('kitchen','Current')),section('Telephone before and after',first('phone','First pass'),proof('phoneclose','Current')),section('Living room before and after',first('living','First pass'),proof('living','Current'))]
    write('compare',sections+extras+changes+games)
