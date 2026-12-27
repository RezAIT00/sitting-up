"""Bed joint dust, salvaged brick, chrome plate and pressed rubber."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from utility import *
rand(27355)
n=1024
p=stan(g(scan('white_plaster_02',n)))
q=stan(g(scan('concrete_floor_worn_02',n)))
f=F(n);s=F(n)
loss=sat((.67*f+.36*q+.61*p-.4)*4)
dirt=sat((.57*q+.57*s-.2)*2)
red=[137,84,61]+rgb(8*f+6*p+10*q)
c=blend([163,156,136]+rgb(s*11+9*q+f*7),red,loss)-rgb(dirt*26)
setmaps('clinker',c,198+q*14+dirt*12,q+.7*p-.85*loss-.46*dirt,.74)
setmaps('grout',[118,113,101]+rgb(12*s+7*p+9*q-23*dirt),210+p*15,q+.9*p+.46*s,.69)
setmaps('shard',red-rgb(dirt*13),187+f*9,p+q,.83)
n=512
x,y=xy(n)
f=F(n);p=stan(g(read('scans/Smear*Rough*',n)))
d=stan(g(read('scans/Fingerprints*Rough*',n)))
k=sat((d+.76*f-.82)*2)
scrape=fld(n,3,157)
setmaps('plate',[195,198,197]+rgb(2*scrape+3*f+4*p-10*k),53+scrape*7+p*11+k*73+f*7,p*.12+scrape*.25+k*.13,.052)
setmaps('galosh',[53,53,46]+rgb(4*f+d*3+scrape*1.045),85+f*12+d*15,p*.29+scrape*.35,.103)
