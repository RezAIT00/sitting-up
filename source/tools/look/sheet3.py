# python -I sheet3.py <folder with 1.png .. 8_close.png> <real photo> <out.jpg>
import sys,glob,os,time
from PIL import Image,ImageDraw,ImageFont
d,ref,out=sys.argv[1:4]; W,H=1280,720; S=Image.new('RGB',(3*W,3*H)); g=ImageDraw.Draw(S); f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',24); n=0
for i in range(1,9):
    p=os.path.join(d,f"{i}{'_close' if i>5 else ''}.png"); x,y=((i-1)%3)*W,((i-1)//3)*H
    if os.path.exists(p): S.paste(Image.open(p).convert('RGB').resize((W-4,H-4),Image.LANCZOS),(x,y)); g.text((x+10,y+6),f"{i}  {time.strftime('%H:%M',time.localtime(os.path.getmtime(p)))}",fill=(255,220,120),font=f); n+=1
if os.path.exists(ref): S.paste(Image.open(ref).convert('RGB').resize((W-4,H-4),Image.LANCZOS),(2*W,2*H)); g.text((2*W+10,2*H+6),'REAL PHOTO',fill=(120,255,160),font=f)
S.save(out,quality=90); print(n,'pictures',out.replace('\\','/'))
