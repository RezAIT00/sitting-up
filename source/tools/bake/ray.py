"""What does a picture point of a views.json camera hit?  blender -b <work>/<room>/bake.blend --python ray.py -- room view fx fy [view fx fy ...]"""
import bpy,sys,json,math; from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]; vs={v['name']:v for v in json.load(open((__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))).replace('\\','/')+'/blender/light/views.json')))[a[0]]}; dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for i in range(1,len(a),3):
    v=vs[a[i]]; x,y=float(a[i+1])*2-1,1-2*float(a[i+2]); p=V(v['pos']); f=(V(v['look'])-p).normalized(); r=f.cross(V((0,0,1))).normalized(); u=r.cross(f); t=math.tan(math.radians(v['fov_y'])/2); d=(f+r*x*t*1.6+u*y*t).normalized(); o=p
    for k in range(4):
        h,q,n,fi,ob,_=sc.ray_cast(dg,o,d)
        if not h: print('RAY',a[i],a[i+1],a[i+2],'-> NOTHING (sky)'); break
        m=ob.material_slots[ob.data.polygons[fi].material_index].name if ob.material_slots and ob.type=='MESH' else '-'; print('RAY',a[i],a[i+1],a[i+2],'->',ob.name,m,[round(c,2) for c in q],'dist',round((q-p).length,2),'facing' if n.dot(d)<0 else 'BACK'); o=q+d*.002
