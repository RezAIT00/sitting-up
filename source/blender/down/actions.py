"""Check the two play captures. The kitchen test fails if the simulation fell back to SCARES' stand-in."""
from pathlib import Path
from math import radians,dist
import json
root=Path(__file__).resolve().parents[2]
proof=root/'review'/'DOWN'
def capture(name):
    data=json.loads((proof/'work'/(name+'.result.json')).read_text(encoding='utf-8-sig'))
    shot,=data
    assert shot['ok'] and not shot.get('missing') and not shot.get('console')
    assert (proof/Path(shot['out']).name).stat().st_size>0
    return shot
def chair(name='fall'):
    trace=capture(name)['js']
    scene=trace['r']
    assert scene['how']=='ok'
    t=[s[1] for s in scene['shots']]
    assert len(t)==4 and t[0]<0<t[1]<1<t[2]<1.9<t[3]
    assert trace['poses']>5 and trace['start'][1]==0
    moving,end=trace['moving'],trace['end']
    # 27 intervals at 30 Hz. Compare animation time to the actual phone turn, ignoring warm-up.
    hold=moving[0]-scene['hit']-moving[1]/30
    assert 0<moving[1]<27 and abs(hold-1)<.07 and end[1]==27 and end[0]-scene['hit']>=1.85
    assert dist(moving[2],end[2])<.001 and dist(end[2],[3.782,0,-7.067])<.005
    assert abs(end[3]-radians(25))<.01
    print('Kitchen chair finished on shape 27. Hold %.3f s, first motion sampled at %.3f s, last image %.3f s.'%(hold,moving[0]-scene['hit'],t[-1]))
    return t
def sofa():
    clip=capture('sit')
    a=clip['after']
    assert a['room']=='living' and not a['sitting'] and a['layers']['living.tv']>0
    assert [e['seated'] for e in a['events']]==[True,False]
    start,end=[e['now'] for e in a['events']]
    assert 2.9<end-start<3.5 and a['audio']=='running'
    assert abs(a['cues']['sofa_sit']-start)<.22 and abs(a['cues']['sofa_rise']-end)<.22
    assert clip['clip']['sound'] and max(clip['loudness'])>-60
    print('Sofa occupied %.3f s, both squeaks active. TV layer %.2f.'%(end-start,a['layers']['living.tv']))
if __name__=='__main__':
    if (proof/'fall2.png').exists():chair('fall2')
    else:chair()
    sofa()
