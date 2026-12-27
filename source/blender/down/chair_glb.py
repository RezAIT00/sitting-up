"""Export 28 position and normal targets in the exported dy_chair_1 axes."""
from pathlib import Path
from math import pi, sin, cos
import sys,numpy as np,struct,json,subprocess,os
here=Path(__file__).resolve().parent;root=here.parents[1];work=root/'review'/'DOWN'/'work'
def normal(x):
    dy=np.gradient(x,axis=1);dx=np.gradient(x,axis=2)
    v=np.cross(dx,dy)
    return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def make(data,dst):
    frames,h,w,_=data.shape
    assert w*h<=10000 and frames==28
    r=-pi/2+.119;c=cos(r);s=sin(r)
    # The exported kitchen chair already contains its rotation before the pull.
    pos=data@np.array([[c,0,-s],[-s,0,-c],[0,1,0]],dtype='f')
    normals=normal(pos)
    base=pos.mean(axis=0);base_norm=normal(base[None])[0]
    x,y=np.meshgrid(np.linspace(.002,.998,w),np.linspace(.002,.998,h))
    uv=np.stack([x,1.-y],axis=2)
    p=np.arange(w*h).reshape(h,w)[:-1,:-1]
    indices=np.stack([p,p+1,p+w+1,p,p+w+1,p+w],axis=-1)
    buf=bytearray();views=[];access=[]
    def add(a,kind='VEC3',short=False):
        v=a.astype('<u2' if short else '<f4').reshape(-1,{'SCALAR':1,'VEC3':3,'VEC2':2}[kind])
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes,target=34963 if short else 34962))
        buf.extend(v.tobytes());buf.extend(b'\x00'*(-len(buf)%4))
        access.append(dict(bufferView=len(views)-1,componentType=5123 if short else 5126,type=kind,count=len(v),
                           min=v.min(0).tolist(),max=v.max(0).tolist()))
        return len(access)-1
    attributes=dict(POSITION=add(base),NORMAL=add(base_norm),TEXCOORD_0=add(uv,'VEC2'))
    prim=dict(attributes=attributes,material=0,indices=add(indices,'SCALAR',True),
              targets=[dict(POSITION=add(p-base),NORMAL=add(n-base_norm)) for p,n in zip(pos,normals)])
    mesh=dict(name='fx_sinking',primitives=[prim],weights=[1]+[0]*(frames-1))
    mat=dict(name='fx_linen_sheet',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[.68,.61,.51,1],metallicFactor=0,roughnessFactor=.93))
    item=dict(asset=dict(version='2.0',generator='Sitting Up'),scene=0,scenes=[dict(nodes=[0])],
              nodes=[dict(name='fx_sinking',mesh=0)],meshes=[mesh],materials=[mat],accessors=access,
              bufferViews=views,buffers=[dict(byteLength=len(buf))])
    doc=json.dumps(item,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    raw=struct.pack('<4sIII4s',b'glTF',2,len(doc)+len(buf)+28,len(doc),b'JSON')+doc+struct.pack('<I4s',len(buf),b'BIN\x00')+buf
    src=work/'chair_raw.glb';src.write_bytes(raw)
    tmp=work/'chair_compressed.glb'
    pack=root/'downloads'/'LIGHT'/'gltfpack'/'gltfpack.exe'
    subprocess.run([str(pack),'-i',str(src),'-o',str(tmp),'-cc','-vpf','-vp','15','-vn','8','-vtf','-kn','-km','-kv'],check=True)
    packed=tmp.read_bytes();glb=json.loads(packed[20:20+struct.unpack_from('<I',packed,12)[0]])
    pr=glb['meshes'][0]['primitives'][0]
    assert len(pr['targets'])==28 and all('NORMAL' in t and 'POSITION' in t for t in pr['targets'])
    assert glb['materials'][0]['name'].endswith('_sheet') and glb['materials'][0]['doubleSided']
    print('chair',frames,'frames',len(packed),'bytes',glb.get('extensionsUsed'),glb['accessors'][pr['attributes']['POSITION']]['count'],'vertices')
    dst.parent.mkdir(exist_ok=True,parents=True)
    temp=dst.with_suffix('.writing')
    temp.write_bytes(packed);os.replace(temp,dst)
if __name__=='__main__':
    label=sys.argv[1]
    make(np.load(work/(label+'_drop.npy')), (root/'game'/'assets'/'down' if '--publish' in sys.argv else work)/'chair.glb')

