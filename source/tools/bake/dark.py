"""MANAGER's brightness rule on finished pictures: dark.py [dawn|night] a.png ...   night: at most 35 % of the picture under 2 % brightness. dawn: under 5 % below 3 %"""
import sys,numpy as np; from PIL import Image
m=sys.argv[1]; lim,mx=(.03,5) if m=='dawn' else (.02,35)
for f in sys.argv[2:]:
    a=np.asarray(Image.open(f).convert('RGB').resize((960,540),Image.BOX)).astype('f4')/255@np.array([.2126,.7152,.0722]); p=100*(a<lim).mean(); print(f"{'ok  ' if p<=mx else 'DARK'} {f.replace(chr(92),'/').split('/')[-1]:34} {p:4.0f} % under {int(lim*100)} %, mean {255*a.mean():.0f}/255, brightest 5 % {255*np.percentile(a,95):.0f}")
