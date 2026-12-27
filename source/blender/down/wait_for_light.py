"""Run once per final room. Never changes light settings, snapshots or renderer files."""
import json,sys,time,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent;root=here.parents[1]
rooms=root/'game/assets/rooms'
def state(room):
    try:
        d=json.loads((rooms/'index.json').read_text(encoding='utf-8-sig'))[room]
        return d['state'],int(d['triangles']),d['v']
    except (OSError,ValueError,KeyError):return ('waiting',0,'')
def capture(room,name):
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(here))
    from capture import capture as run_camera
    run_camera(name)
    subprocess.run([sys.executable,'-I',str(here/'board3.py')],check=True,cwd=root)
def run():
    demand={k:v for k,v in [('kitchen','k3'),('living','l3'),('hall','h3')] if k in sys.argv}
    prior={}
    while demand:
        for room in list(demand):
            m=state(room)
            if prior.get(room)!=m:
                print(time.strftime('%H:%M:%S'),room,m,flush=True);prior[room]=m
            if m[0]=='final':
                capture(room,demand.pop(room))
                print(time.strftime('%H:%M:%S'),room,'captured',flush=True)
        if demand:time.sleep(35)
if __name__=='__main__':run()
