"""Evaluate the published sheet from the chair under the real candle without a renderer."""
import numpy as np,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(root/'blender/publish/nana.blend'))
ob=bpy.data.objects['st_nana_pressed_sheet']
me=ob.data
def array(data,source):
    a=np.empty(len(data)*3,dtype='f');data.foreach_get(source,a);return a.reshape(-1,3)
n,m=163,118
P=array(me.vertices,'co')[:n*m].reshape(m,n,3)+np.array(ob.location)[None,None,:]
top=P[24:94]
candle=np.array([.565,3.111,3.942])
print("Lowest point of sheet in mm above z=.597 mattress",round((top[:,:,2].min()-3.547)*1000,2))
print("Inverted triangles, triangles facing away from flame, worst cosine:")
for cell in (0,1):
    v=top.reshape(-1,3)
    if cell==0:A,B,C=top[:-1,:-1],top[:-1,1:],top[1:,1:]
    else:A,B,C=top[:-1,:-1],top[1:,1:],top[1:,:-1]
    N=np.cross(B-A,C-A)
    N=N/np.linalg.norm(N,axis=2,keepdims=True)
    L=candle-(A+B+C)/3
    L=L/np.linalg.norm(L,axis=2,keepdims=True)
    D=np.sum(N*L,axis=2)
    print(np.sum(N[:,:,2]<0),np.sum(D<0),D.min(),A[D<0][:12])

