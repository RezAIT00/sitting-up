"""A single spatial weathering mask for the full snow field."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from surfaces import *
rand(2172)
n=1024
x,y=xy(n)
streaks=fld(n,27,3.6)*.64+fld(n,5,6)*.26+fld(n,53,1.6)*.66+fld(n,2)*.15
h=2.6*streaks+1.6*fld(n,50)
save('crust_m.png',np.dstack((128+h*1.4,128+h*1.2,128+h*.89,128+streaks*13)))
