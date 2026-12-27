"""Independently recompute just the living room detail maps."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surfaces import *
y,x=np.indices((1024,1024),dtype='f')
# Brushed wool with uneven widths over a twill ground.
def warp(t):
    t=np.mod(t/256,1)
    cols=np.array([[154,56,38],[205,175,134],[137,105,59],[59,79,67],[129,40,31],[233,201,164]],'f')
    idx=np.select([t<.078,t<.217,t<.25,t<.302,t<.32,t<.526,t<.548,t<.589,t<.631,t<.8,t<.834,t<.88,t<.909],[0,1,3,1,5,0,2,0,1,3,5,3,0],1)
    return cols[idx]
d=.29*field(11)
A=warp(x+d);B=warp(y+.49*d)
strand=np.cos(x*pi*.51)+np.sin(y*pi*.53)
twill=np.sin((x+y)*.79)*.26
write('tartan_thin',(A*(.5+twill[:,:,None])+B*(.5-twill[:,:,None]))*(1+.087*strand+.08*field(882)+.06*field(141))[:,:,None])
normal('tartan_thin',strand*.47+twill+.33*field(753),.26)
# Dry cracked hide where a forearm rests.
y/=1023;x/=1023
leather=grain(acgmap('Leather026_1K','Color'))
w=np.exp(-((x-.475)/.257)**2-((y-.53)/.282)**2)
wear=w*(1+field(31,7)*.37+field(59)*.23+field(208)*.25+leather*.15)
write('arm_decal',np.dstack([rgb((187,119,73),1+.092*leather+field(167)*.054),np.clip(wear*175,0,213)]))
normal('arm_decal',leather,.09);write('arm_decal_r',135+leather*12+wear*17)
# The air under a loose pocket scatters a little of the light. Oblong arcs
# trace the yellow ridges near the heat seal, interrupted where it clings.
f=field(8,4)+field(17)*.2
selvage=np.clip(1-abs(f)*1.5,0,1)**7
body=np.clip((.57+.19*field(6)+.14*field(24)+.09*field(180)),.04,1)
alpha=np.clip(17+48*selvage+17*body+47*np.exp(-18*y),4,168)
write('cling_decal',np.dstack((rgb((211,179,121),1+.03*field(45)),alpha)))
normal('cling_decal',selvage,.63)
# Long, thin pressure creases interrupted by broad smooth areas where
# the film is pressed against the fabric. No reflective metal in the PVC.
f=field(7,5)+field(9,12)*.32
hard=np.abs(f)-np.minimum(np.abs(f),.26)
soft=field(19,13)*.21+field(83)*.013+abs(field(18,29))*.19
normal('plastic',abs(f)*1.43-hard*.91+soft,.95)
write('plastic_r',34+15*abs(f)+field(13)*4)
write('plastic',rgb((240,220,159),1+.008*field(38)))

# A yarn ball is wound over several axes in successive narrow courses.
# Sphere coordinates keep the strands closed under the texture seam.
a=np.mod(x*2,1)*tau;b=(np.mod((1-y)*2,1)-.5)*pi
px=np.cos(a)*np.cos(b);py=np.sin(a)*np.cos(b);pz=np.sin(b)
h=np.zeros_like(x);layer=np.zeros_like(x)
for j in range(16):
    r=1.61*j; t=j*.82
    w=px*cos(t)*cos(r)+py*sin(t)*cos(r)+pz*sin(r)
    band=np.abs(w)<(.16+.08*cos(1.25*j)) if j else np.ones_like(x,dtype='bool')
    wave=(w+.0028*field(29))*(153+7*cos(j))+.146*field(340)
    h[band]=np.cos(wave[band])+.23*np.cos(2*wave[band])
    layer[band]=j/16
c=np.array([[[213,186,138],[112,85,67]],[[112,149,119],[137,63,69]]],dtype='f')
write('yarn',c[(y>.5).astype(int),(x>.5).astype(int)]*(.877+.17*layer+.15*h+.048*field(813))[:,:,None])
normal('yarn',h+1.42*layer+.16*field(589),.42)

