"""Which light map texel does a picture point see, and what was baked there?  blender -b work/<room>/bake.blend --python dot.py -- room view:fx,fy [...]   (fx,fy 0..1 in the picture)  then plain numpy on the raw bake"""
import bpy,sys,json,math,numpy as np; from pathlib import Path; from mathutils import Vector as V; from mathutils.interpolate import poly_3d_calc
a=sys.argv[sys.argv.index('--')+1:]; room,q=a[0].split('/'); W=Path((__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/')+'/blender/light/work'))/room; B=W/('b_'+q); vs={v['name']:v for v in json.load(open((__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/')+'/blender/light/views.json')))[room]}; dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
bf=np.load(B/'_bf.npy'); S=bf.shape[0]; Z=np.load(W/'uv_out.npz'); C=Z['cell']; L={f.stem[:-2]:np.load(f) for f in B.glob('*_0.npy')}
for k in a[1:]:
    n,p=k.split(':'); v=vs[n]; x,y=(float(t) for t in p.split(',')); x,y=x*2-1,1-2*y; o=V(v['pos']); f=(V(v['look'])-o).normalized(); r=f.cross(V((0,0,1))).normalized(); u=r.cross(f); t=math.tan(math.radians(v['fov_y'])/2); d=(f+r*x*t*1.6+u*y*t).normalized()
    for _ in range(6):
        h,P,nr,fi,ob,M=sc.ray_cast(dg,o,d)
        if not h: print('[dot]',k,'nothing'); break
        if ob.name.startswith('T_'): break
        o=P+d*.002
    if not h: continue
    me=ob.data; pl=me.polygons[fi]; uv=me.uv_layers['lightmap'].uv; w=poly_3d_calc([me.vertices[i].co for i in pl.vertices],M.inverted()@P); U=sum((uv[l].vector*c for l,c in zip(pl.loop_indices,w)),V((0,0))); X,Y=U.x*S,U.y*S; ix,iy=int(X),int(Y); c=np.flatnonzero((C[:,0]<=ix)&(ix<C[:,0]+C[:,2])&(C[:,1]<=iy)&(iy<C[:,1]+C[:,3])); c=int(c[0]) if len(c) else -1
    print('[dot]',k,ob.name,me.materials[pl.material_index].name,[round(t,3) for t in P],'normal',[round(t,2) for t in nr],'area cm2 %.3f'%(pl.area*1e4),'texel %.1f %.1f'%(X,Y),'chart',c,C[c].tolist() if c>=0 else None)
    x0,y0,cw,ch=C[c]; t=(slice(y0,y0+min(ch,8)),slice(max(x0,min(ix-4,x0+cw-8)),max(x0,min(ix-4,x0+cw-8))+min(cw,8))); print('   cover\n',(bf[t][...,3]>.5).astype(int),'\n   back',bf[t][...,0].round(2).tolist())
    for i,E in L.items():
        if E.shape[0]==S: print('   ',i,(E[t][...,:3].mean(-1)*1e3).round(2).tolist())
