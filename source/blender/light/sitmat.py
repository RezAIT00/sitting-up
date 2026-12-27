"""Material helper for the builders. See blender/README.md.
import sys; sys.path.append(r"D:/demos/sitting-up/blender/light"); import sitmat
m = sitmat.make("m_hall_wallpaper", col="a_col.png", rgh="a_rgh.png", nrm="a_nrm.png", met=0.0, macro="a_macro.png")
Every argument is a file or a plain value. col may be (r,g,b) linear. macro uses the UV map called 'macro'."""
import bpy, os
def _img(path, color):
    p=os.path.abspath(path)
    if not os.path.exists(p): raise FileNotFoundError(p)
    im=bpy.data.images.load(p, check_existing=True)
    im.colorspace_settings.name='sRGB' if color else 'Non-Color'
    return im
def make(name, col=(.5,.5,.5), rgh=.6, nrm=None, met=0.0, macro=None, normal_strength=1.0, alpha=None):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial'); b=t.nodes.new('ShaderNodeBsdfPrincipled'); out.location=(400,0)
    t.links.new(b.outputs[0],out.inputs[0])
    def tex(p,color,label):
        n=t.nodes.new('ShaderNodeTexImage'); n.image=_img(p,color); n.label=label; n.name=label; return n
    if isinstance(col,str):
        c=tex(col,True,'col'); t.links.new(c.outputs[0],b.inputs['Base Color'])
        if alpha is True or name.endswith(('_cut','_decal')): t.links.new(c.outputs[1],b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value=(*col[:3],1)
    if isinstance(alpha,float): b.inputs['Alpha'].default_value=alpha
    for key,val,sock in (('rgh',rgh,'Roughness'),('met',met,'Metallic')):
        if isinstance(val,str): t.links.new(tex(val,False,key).outputs[0],b.inputs[sock])
        else: b.inputs[sock].default_value=float(val)
    if nrm:
        n=t.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value=normal_strength
        t.links.new(tex(nrm,False,'nrm').outputs[0],n.inputs[1]); t.links.new(n.outputs[0],b.inputs['Normal'])
    if macro:                       # kept as a loose node: LIGHT's pipeline and the browser multiply it in
        x=tex(macro,True,'macro'); u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='macro'; t.links.new(u.outputs[0],x.inputs[0])
        m['macro']=os.path.abspath(macro)
    return m
