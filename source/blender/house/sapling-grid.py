"""Generate winter maple branch centrelines using the Blender Foundation's Sapling add-on.
Uses a local copy under downloads/HOUSE/sapling. The saved points contain no plug-in code.
"""
import bpy,sys,ast,numpy as np,importlib.util
from pathlib import Path
from types import SimpleNamespace
here=Path(__file__).resolve().parent
src=here.parents[1]/'downloads/HOUSE/sapling'
spec=importlib.util.spec_from_file_location('winter_sapling',src/'utils.py')
utils=importlib.util.module_from_spec(spec)
spec.loader.exec_module(utils)
for i,name in enumerate(['small_maple','japanese_maple','white_birch','small_maple','small_maple']):
    if i<4 and 'new' in sys.argv:continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d=ast.literal_eval((src/'presets'/(name+'.py')).read_text())
    d.update(seed=[71,501,28,165,104][i],scale=8.9 if i==0 else 8.,scaleV=.11,makeMesh=False,bend=0.,windSpeed=0.,windGust=0.,leafDupliObj='',useArm=False,showLeaves=False,bevel=True)
    if i==0:d.update(branches=(0,29,16,0),baseSize=.212,baseSplits=2,ratio=.031,ratioPower=1.09,splitAngle=(18.,24.,19.,0.),curveRes=(12,6,4,1),segSplits=(.22,.31,.38,0))
    if i==4:
        d.update(scale=9.8,branches=(0,48,17,0),levels=3,baseSize=.282,splitHeight=.262,baseSplits=0,
            ratio=.025,ratioPower=1.38,splitAngle=(35.,22.,19.,0.),curveRes=(16,7,4,1),
            segSplits=(.107,.18,.13,0),closeTip=True,attractUp=(.0,-.21,-.4,.0),
            curve=(21.,25.,11.,0),curveV=(22.,34.,27.,0),curveBack=(-31.,-19.,-15.,0.),
            downAngle=(90.,66.,46.,41.),downAngleV=(.0,31.,18.,14.),
            length=(1.,.52,.49,.42),lengthV=(0.,.11,.14,.0),minRadius=.001,rootFlare=1.48)
    utils.addTree(SimpleNamespace(**d))
    cur=max(bpy.data.curves,key=lambda cu:len(cu.splines))
    data=[];n=[]
    for s in cur.splines:
        if len(s.bezier_points)<2:continue
        n.append(len(s.bezier_points))
        for p in s.bezier_points:data.append((*p.co,p.radius))
    a=np.array(data,np.float32)
    print(name,i,len(n),len(a),a.min(0),a.max(0),flush=True)
    np.savez_compressed(here/('tree%d.npz'%i),lines=a,steps=np.array(n,'i'))
