"""Sixteen cut paper wraps for the cabinet shelves, printed on an off-white stock."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
from PIL import ImageFont
names=['TALC','Salve','COLD CREAM','VITAMINS','Antacid','MINTS','LOTION','EYE DROPS','Hand Cream','ASPIRIN','Balm','OINTMENT','RUB','LINIMENT','Face Powder','TABLETS']
inks=['#315055','#774237','#994e43','#30394b','#3d635d','#592c2d','#395477','#6b7961','#9f5846','#944b36','#375e5a','#374154','#764335','#456154','#814d46','#2f485d']
canvas=Image.new('RGB',(2048,1024),(218,203,170))
for i,(word,ink) in enumerate(zip(names,inks)):
    paper=[(222,212,186),(215,201,171),(210,206,185),(226,215,196)][i%4]
    tile=Image.new('RGB',(512,256),paper)
    d=ImageDraw.Draw(tile)
    if i%3==0:
        d.rectangle((0,15,512,54),fill=ink)
        d.rectangle((0,207,512,234),fill=ink)
        d.line((0,190,512,190),ink,3)
    elif i%3==1:
        d.rectangle((4,7,507,248),outline=ink,width=6)
        d.ellipse((89,21,423,235),outline=ink,width=4)
        d.ellipse((97,28,415,228),outline=ink,width=2)
    else:
        d.rectangle((0,67,512,182),fill=ink)
        d.line((0,54,512,54),ink,5)
        d.line((0,201,512,201),ink,3)
    family=['georgiab.ttf','georgiai.ttf','ARIALNB.TTF','timesbd.ttf','arialbd.ttf'][i%5]
    font=ImageFont.truetype(family,54)
    scale=min(1,240/font.getlength(word))
    font=ImageFont.truetype(family,round(54*scale))
    d.text((256,129),word,fill=paper if i%3==2 else ink,font=font,anchor='mm')
    for k in range(2):
        x=46+418*k
        for j in range(6):
            rad=11+(i+j)%4
            y=87+15*j
            d.ellipse((x-rad,y-3,x+rad,y+3),fill=paper if i%3==2 else ink)
    if i%3!=2:
        d.line((198,172,314,172),ink,3)
        for j in range(5):
            t=j*tau/5
            x=256+8*cos(t);y=77+8*sin(t)
            d.ellipse((x-5,y-5,x+5,y+5),fill=ink)
    canvas.paste(tile,((i%4)*512,(i//4)*256))
y,x=np.indices((1024,2048),dtype=F)
paper=np.asarray(canvas,F)+T(N(2048,2048,1024)*5+N(2048,120,1024)*4)
wear=C(.67*N(2048,71,1024)+.3)*np.exp(-np.minimum(y%256,255-y%256)/18)
Image.fromarray(sat(paper-T(wear)*col((39,46,51)))).save(OUT.parents[2]/'game/assets/paper/cabinet.jpg',quality=92,subsampling=0)

