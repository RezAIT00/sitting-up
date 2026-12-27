"""Check free UV space across every room that uses our common porcelain and metal atlases."""
import bpy,numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
n=512
maps={k:np.zeros((n,n),'u1') for k in ['down_enamels','down_hardware']}
for room in ['hall','kitchen','living']:
    bpy.ops.wm.open_mainfile(filepath=str(here.parent/'publish'/(room+'.blend')),load_ui=False)
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        m=o.data
        for k,key in enumerate(m.materials):
            if key.name not in maps:continue
            occ=maps[key.name]
            tex=m.uv_layers[0].data
            for p in m.polygons:
                if p.material_index!=k:continue
                u,v=zip(*(tex[i].uv for i in p.loop_indices))
                x0,x1=int(min(u)*n),int(max(u)*n)
                y0,y1=int((1-max(v))*n),int((1-min(v))*n)
                occ[max(0,y0-2):y1+3,max(0,x0-2):x1+3]=1
for name,mask in maps.items():
    q=4 if 'enamels' in name else 2
    print(name,mask.reshape(q,n//q,q,n//q).mean(axis=(1,3)).round(2),flush=True)
    heights=np.zeros(n+1,'i');best=(0,0,0,0,0)
    for j,row in enumerate(mask):
        heights[:n]=(heights[:n]+1)*(1-row)
        stack=[]
        for i,y in enumerate(heights):
            a=i
            while stack and y<stack[-1][1]:
                a,h=stack.pop()
                best=max(best,((i-a)*h,a,j+1-h,i,j+1))
            if not stack or y>stack[-1][1]:stack.append((a,y))
    print(name,best,flush=True)

