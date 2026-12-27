"""The grandchild's block printing. Each PNG covers the whole 3:2 card.
The JSON is the tight ink rectangle, in card units, to guide the cross-out."""
import sys, random, math, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from pen import roller, dest, rnd
from PIL import Image, ImageDraw
import numpy as np
rnd.seed(19398)
rng=np.random.default_rng(1304)
# A single-storey a, flat-topped t, short descenders. Separate letters.
paths={
'a':'7,2 4,0 1,1 0,5 1,9 4,9 7,5 7,0 7,9 8,10',
'b':'1,-6 0,10 1,4 4,1 7,1 8,5 6,9 2,10 0,9',
'c':'7,1 5,0 1,2 0,6 1,9 4,10 7,8',
'd':'7,2 4,0 1,1 0,5 1,9 4,9 7,6 8,-6 7,10',
'e':'0,5 7,4 6,1 3,0 0,3 0,7 2,10 6,9 8,8',
'f':'8,-5 6,-6 3,-3 2,10|0,2 7,1',
'h':'0,-6 0,10 1,4 4,1 6,0 7,2 7,10',
'i':'1,0 1,9 2,10|1,-4 1,-3',
'k':'1,-6 0,10|7,0 1,5 8,10',
'l':'1,-6 0,8 1,10',
'm':'0,0 0,10 1,4 4,0 5,1 6,10 7,4 9,1 11,0 12,3 12,10',
'n':'0,0 0,10 1,4 4,0 6,0 7,3 7,10',
'o':'5,0 2,0 0,4 1,9 5,10 8,6 7,1 4,0',
'p':'1,0 0,16|1,3 5,0 8,2 7,7 4,10 1,9',
'r':'0,0 0,10 1,4 4,1 6,1',
's':'7,1 4,0 1,1 1,4 6,6 7,8 5,10 1,10 0,9',
't':'3,-4 2,8 3,10 6,9|0,1 7,1',
'u':'0,0 0,7 1,10 4,9 7,5 7,0 7,10',
'y':'0,0 1,6 3,8 6,5 7,0 6,12 3,16 0,15',
'7':'0,-4 9,-4 3,10|2,3 8,2',
'1':'0,0 4,-5 4,10',
'0':'5,-5 2,-4 0,4 1,9 5,10 8,6 8,-3 5,-5',
',':'2,8 0,13',':':'1,1 1,2|1,8 1,9','!':'2,-5 1,5|1,9 1,10',' ':''}
def make(id,s,x,y,w,h):
    mask=Image.new('L',(4000,360));draw=ImageDraw.Draw(mask)
    X=44
    for i,c in enumerate(s):
        size=rnd.uniform(13,15)
        slant=.128+rnd.gauss(0,.048)
        Y=164+math.sin(.42*i)*5+rnd.gauss(0,3)-i*.8
        width=0
        for chain in paths[c].split('|'):
            coords=[]
            for pair in chain.split():
                a,b=map(float,pair.split(','))
                width=max(width,a)
                coords.append((X+size*(a-b*slant+rnd.gauss(0,.17)),Y+size*(b-5+rnd.gauss(0,.16))))
            if coords:roller(draw,coords,rnd.uniform(12,15.7),1.72)
        X+=(width+rnd.uniform(2.1,3.25) if c!=' ' else 7.5)*size
    mask=mask.crop(mask.getbbox())
    scale=min(w*1536/mask.width,h*1024/mask.height,.235)
    mask=mask.resize((round(mask.width*scale),round(mask.height*scale)),Image.Resampling.LANCZOS)
    grain=np.array(mask,dtype='float32')*rng.normal(.87,.145,(mask.height,mask.width))
    alpha=Image.fromarray(np.clip(grain,0,255).astype('uint8'))
    note=Image.new('RGBA',(1536,1024),(49,48,46,0))
    full=Image.new('L',note.size);full.paste(alpha,(round(x*1536),round(y*1024)))
    note.putalpha(full);note.save(dest/('note_'+id+'.png'))
    return dict(x=x,y=y,w=mask.width/1536,h=mask.height/1024)
notes={key:make(key,*args) for key,args in {
    'clocks':('kitchen, mantel, hall',.52,.177,.434,.072),
    'sheets':('sheets: linen closet upstairs',.055,.851,.571,.085),
    'breakers':('basement! breakers, all 10',.056,.849,.565,.086),
    'sit':('chair by her bed',.055,.849,.562,.086),
    'pictures':('7 of them',.715,.513,.235,.077)
}.items()}
(dest/'notes.json').write_text(json.dumps(notes,indent=2)+'\n')
for key in ('sheets','breakers','sit'):
    check=Image.open(dest/'card_front.png').convert('RGBA')
    for id in ('clocks','pictures',key):check.alpha_composite(Image.open(dest/('note_'+id+'.png')))
    check.save(dest.parents[2]/'review/UP'/('pencil-'+key+'.png'))

