"""The browser uses a ray intersection in sky.js. This is its camera-only Cycles equivalent."""
import math,bpy
from math import radians,pi,cos,sin,tan,atan
from winterlight import CAM,REVIEW
def screen(sc):
    p=[];f=[];uv=[]
    n=640
    radius=17.2
    join=math.degrees(atan((-0.35-CAM[2])/radius))
    levels=[-22.5+(-22.5-join)*(-j/56) for j in range(56)]+[join+(45.-join)*j/88 for j in range(89)]
    for i,el in enumerate(levels):
        r=radius if el>=join else (-.35-CAM[2])/tan(radians(el))
        z=CAM[2]+r*tan(radians(el))
        for j in range(n+1):
            a=(j/n-.5)*pi*2
            p.append((CAM[0]+sin(a)*r,CAM[1]+cos(a)*r,z))
            if i and j:
                k=len(p)-1
                f.append((k-n-2,k-n-1,k,k-1))
                for u,l in ((j-1,i-1),(j,i-1),(j,i),(j-1,i)):uv.extend([u/n,(levels[l]+22.5)/67.5])
    me=bpy.data.meshes.new('registered horizon')
    me.from_pydata(p,[],f)
    tex=me.uv_layers.new(name='UVMap')
    tex.uv.foreach_set('vector',uv);me.update()
    o=bpy.data.objects.new('panoramic foreground match',me)
    sc.collection.objects.link(o)
    for prop in ['visible_shadow','visible_glossy','visible_diffuse','visible_volume_scatter','visible_transmission']:
        setattr(o,prop,False)
    mat=bpy.data.materials.new('horizon');mat.use_nodes=True
    t=mat.node_tree;n=t.nodes;l=t.links
    im=n.new('ShaderNodeTexImage');im.extension='EXTEND'
    e=n.new('ShaderNodeEmission');l.new(im.outputs[0],e.inputs[0]);l.new(e.outputs[0],n.get('Material Output').inputs[0])
    me.materials.append(mat)
    def show(state):
        # Keep the wall behind every mesh. The browser fills background pixels
        # only. Dilating about the lens leaves the projected coordinates intact.
        o.scale=(7,7,7)
        o.location=-6*sc.camera.location
        im.image=bpy.data.images.load(str(REVIEW/'sky'/('proof_'+state+'.exr')),check_existing=True)
    return show
