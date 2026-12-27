"""Plaster, ash, firebrick and split char. World scale is set in grate.py."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
n=1024
u,v=np.meshgrid(np.arange(n)/n,np.arange(n)/n)
fog=field(7);f=field(58);fine=field(412);fleck=field(860)
def pulse(x,w):return np.exp(-(x/w)**2)
def edge(d,r):return np.clip(1-d/r,0,1)
# The projecting chimney picked up lamp smoke and brush marks. The cross hides
# a clean rectangle, a little off its current place, and two old hanging holes.
lime=field(341,19)
dirt=.23*edge(v,.093)**1.6+.14*edge(1-v,.055)+.055*(edge(u,.051)+edge(1-u,.048))
dirt+=.072*pulse(u-.561,.13)*edge(v,.17)
dirt+=.018*fog+.011*f+.018*lime+.009*fleck
mask=pulse(u-.513,.018)*pulse(v-.161,.092)+pulse(u-.512,.057)*pulse(v-.143,.018)
dirt-=.064*mask
height=.14*fleck+.19*fine+.31*lime+.26*f
for x,y in [(.468,.09),(.592,.175),(.338,.136),(.335,.137),(.926,.8),(.877,.243)]:
    nail=pulse(u-x,.0018)*pulse(v-y,.0019)
    dirt+=.57*nail+.12*pulse(u-x,.004)*pulse(v-y,.004)
    height-=3*nail
for x0,ph in [(.208,.23),(.727,.6),(.94,.903)]:
    x=x0+.07*v+.005*np.sin(v*58+ph*15)+.0011*np.sin(v*303+ph*18)
    crack=pulse(u-x,.00064)*np.clip((.22+ph*.23-v)*8,0,1)
    dirt+=.19*crack;height-=.85*crack
write('lime',rgb((220,204,175),1-dirt))
normal('lime',height,.21);write('lime_r',187+height*19)
# Firebrick, with a cooler hearth where ashes sat and a curtain of soot
# deposited from the throat down. The individual pieces share a UV projection.
a=np.clip(1.27-1.33*v+.139*fog+.083*f,0,1)
chips=np.clip((.49*fine+.27*fleck-.54)*2,0,1)
silt=np.clip((v-.68)*3+.21*fog+.077*f,0,1)
s=1+.132*f+.085*fleck+.11*fine-.28*chips+.11*fog
brick=rgb((137,92,58),s)
soot=rgb((36,31,28),1+.14*f+.074*fine)
ash=rgb((93,86,75),s+.06*lime)
write('fireclay',(brick*(1-a[...,None])+soot*a[...,None])*(1-.72*silt[...,None])+ash*.72*silt[...,None])
normal('fireclay',f*.32+.21*fine+.18*fleck-chips*1.1,.65);write('fireclay_r',201+14*fog-23*chips)
# A split end curls as moisture leaves the firewood. Cross fractures open
# through the ashy outer skin, long narrow gaps run with the grain.
a,b=field(19,182),field(61,385)
cracks=pulse(np.sin(19*np.pi*u+.23*field(41)+.14*f),.11)*np.clip(field(10,36)+.66,0,1)
seam=np.clip((-.65-a-.23*b)*1.51,0,1)
seam=np.maximum(seam,np.clip((-.46-field(32,12)-.33*f)*1.45,0,1)*pulse(np.sin(14*np.pi*v+.52*fog+.24*f+.18*fine),.17))
scale=.66*fog+.35*field(30,68)+.19*b
coat=np.clip((scale-.01)*1.65,0,1)
z=rgb((43,36,31),1+.218*fine+.22*b+.16*a)+rgb((72,74,76),coat)
write('cinder',z*(1-.63*np.maximum(seam,cracks))[...,None])
normal('cinder',.32*b+.38*a+.12*fleck+.45*coat-1.28*seam-1.14*cracks,.59)
write('cinder_r',206+19*coat+16*b)

# Pale loose ash. Keep flecks small and leave clumps of charcoal in the hollows.
l=field(8);m=field(72);g=field(403)
toner=.36+np.clip(.56+.12*l+.18*m+.14*g+.25*fleck,.015,1.28)
char=np.clip((.68*m+.28*g+.12*l-.43)*1.6,0,1)
write('embers',rgb((103,99,91),toner*(1-.64*char)))
normal('embers',.19*m+.16*fleck+.175*g-.34*char,.79)
write('embers_r',217+10*l+13*g)
