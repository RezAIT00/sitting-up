"""Dry leaves blown in from the maple. Creation in local tangent space."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from surfaces import *
rand(30118)
n=192
x,y=xy(n)
vein=np.minimum(np.abs(np.sin(29*x+34*y+2*np.sin(26*y))),np.abs(np.sin(47*y-19*x)))
detail=fld(n,1)
mottle=.67*fld(n,23)+.44*fld(n,6)+.31*fld(n,2)+.29*detail
core=sat((mottle+.33)*.8)
rim=sat((.15-vein)*6)
rgbcolor=np.array([172.,92.,41.])+rgb(core)*[44.,44.,19.]+rgb(mottle)*[21.,24.,14.]+rgb(rim)*14.-rgb(sat(-mottle-1.3))*46
setmaps('autumn',rgbcolor,155+16*mottle+16*detail,mottle+rim*1.74,.27)
