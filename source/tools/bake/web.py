"""Stage 4 (no Blender): raw.glb + spec.json -> rooms/<room>.glb with KTX2 textures beside it, and the line in index.json.
python web.py <room> <state unbaked|draft|good|final>"""
import sys, json, struct, subprocess, hashlib, os, time, shutil, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; ROOM,STATE=sys.argv[1:3]; FAST='fast' in sys.argv[3:]; QUICK=[0]; NEW=os.environ.get('SIT_NEW')=='1'; SAME=os.environ.get('SIT_SAME','1')=='1'; WORK=Path(os.environ.get('SIT_WORK') or ROOT/'blender/light/work')/ROOM; TRY=os.environ.get('SIT_TRY')=='1'; FN=f'zt_{ROOM}.glb' if TRY else f'{ROOM}_new.glb' if NEW else f'{ROOM}.glb'; OUT=ROOT/'game/assets/rooms'; TEX=OUT/'tex'; TEX.mkdir(parents=True,exist_ok=True)
CACHE=ROOT/'blender/light/work/texcache'; CACHE.mkdir(exist_ok=True); GP=str(ROOT/'downloads/LIGHT/gltfpack/gltfpack.exe'); T0=time.time(); log=lambda *a: print(f'[web {time.time()-T0:5.1f}s]',*a,flush=True)
J=json.loads((WORK/'tasks.json').read_text()); SP=json.loads((WORK/'spec.json').read_text())['materials']; CFG=json.loads((ROOT/'blender/light/lights.json').read_text(encoding='utf-8'))
def rglb(p):
    b=Path(p).read_bytes(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); r=b[20+n:]; return j,(r[8:8+struct.unpack('<I',r[:4])[0]] if r else b'')
def wglb(p,j,b):
    s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); b+=b'\0'*(-len(b)%4); t=Path(str(p)+'.tmp'); t.write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(s)+(8+len(b) if b else 0))+struct.pack('<I4s',len(s),b'JSON')+s+(struct.pack('<I4s',len(b),b'BIN\0')+b if b else b'')); os.replace(t,p)
# ------------------------------------------------ textures: one small dummy file per picture through gltfpack (Basis)
def ktx(img,cls,q,name,maxs=2048):
    """img PIL image; cls col|nrm|orm. Returns file name in rooms/tex"""
    w,h=img.size; f=min(1,maxs/max(w,h)); p2=lambda x: max(4,2**round(np.log2(max(4,x*f)))); 
    if (p2(w),p2(h))!=(w,h): img=img.resize((p2(w),p2(h)),Image.LANCZOS)
    k=hashlib.sha1(img.tobytes()+f'{img.size}{img.mode}{cls}{q}v2'.encode()).hexdigest()[:10]; fn=k+'.ktx2'; c=CACHE/(k+'.ktx2')
    if FAST and not c.exists():          # quick stand-in, the good one follows by itself
        QUICK[0]+=1; im=img if max(img.size)<=1024 else img.resize((max(4,img.size[0]*1024//max(img.size)),max(4,img.size[1]*1024//max(img.size))),Image.BILINEAR); fn=f'q_{k}'+('.png' if img.mode=='RGBA' else '.jpg')
        if not (TEX/fn).exists(): im.save(TEX/fn,**({} if img.mode=='RGBA' else dict(quality=90)))
        return fn
    if not c.exists():
        import threading; d=CACHE/f't_{k}_{os.getpid()}_{threading.get_ident()}'; d.mkdir(exist_ok=True); img.save(d/'i.png',compress_level=1); m={'pbrMetallicRoughness':{}}; t={'index':0}
        if cls in('col','mac'): m['pbrMetallicRoughness']['baseColorTexture']=t; m['alphaMode']='BLEND' if img.mode=='RGBA' else 'OPAQUE'
        elif cls=='nrm': m['normalTexture']=t
        else: m['pbrMetallicRoughness']['metallicRoughnessTexture']=t
        b=struct.pack('<9f6f3f3f3f',0,0,0,1,0,0,0,1,0, 0,0,1,0,0,1, 0,0,1,0,0,1,0,0,1)
        g={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],'meshes':[{'primitives':[{'attributes':{'POSITION':0,'TEXCOORD_0':1,'NORMAL':2},'material':0}]}],'materials':[m],'textures':[{'source':0}],'images':[{'uri':'i.png'}],'buffers':[{'uri':'b.bin','byteLength':len(b)}],
           'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':36},{'buffer':0,'byteOffset':36,'byteLength':24},{'buffer':0,'byteOffset':60,'byteLength':36}],'accessors':[{'bufferView':0,'componentType':5126,'count':3,'type':'VEC3','min':[0,0,0],'max':[1,1,0]},{'bufferView':1,'componentType':5126,'count':3,'type':'VEC2'},{'bufferView':2,'componentType':5126,'count':3,'type':'VEC3'}]}
        (d/'b.bin').write_bytes(b); (d/'i.gltf').write_text(json.dumps(g)); a=[GP,'-i',str(d/'i.gltf'),'-o',str(d/'o.glb'),'-tj','2','-tq',str(q)]+(['-tu'] if cls=='mac' or (cls=='nrm' and q>=9) else ['-tc'])
        r=subprocess.run(a,capture_output=True,text=True)
        if r.returncode: raise RuntimeError(r.stdout+r.stderr)
        jj,bb=rglb(d/'o.glb'); v=jj['bufferViews'][jj['images'][0]['bufferView']]; o=v.get('byteOffset',0); tmp=d/'o.ktx2'; tmp.write_bytes(bb[o:o+v['byteLength']]); os.replace(tmp,c); shutil.rmtree(d,ignore_errors=True)
    if not (TEX/fn).exists(): shutil.copyfile(c,TEX/fn)
    return fn
miss=[]
def op(p,mode):
    if not p: return None
    if not os.path.exists(p): miss.append(p); return None
    return Image.open(p).convert(mode)
def maps(s):
    n=s['name'].lower(); hero=2048; r={}
    c=op(s['col'],'RGBA' if s['tex_alpha'] or s['kind'] in('cut','decal') else 'RGB'); 
    if c: r['col']=ktx(c,'col',8,n+'_col',hero)
    x=op(s['nrm'],'RGB')
    if x: r['nrm']=ktx(x,'nrm',9,n+'_nrm',1024 if max(x.size)<=1024 else hero)
    a,b=op(s['rgh'],'L'),op(s['met'],'L')
    if a or b:
        z=(a or b).size; one=Image.new('L',z,255); a=a or Image.new('L',z,round(s['rough']*255)); b=(b or Image.new('L',z,round(s['metal']*255))).resize(z); r['orm']=ktx(Image.merge('RGB',(one,a,b)),'orm',7,n+'_orm',hero)
    m=op(s['macro'],'RGBA')
    if m: r['macro']=ktx(m,'mac',8,n+'_macro',1024)          # nearly neutral and soft: the small format makes colour bands there
    return r
with ThreadPoolExecutor(2) as ex: MP=dict(zip(SP,ex.map(lambda k: maps(SP[k]),SP)))
for p in sorted(set(miss)): log('MISSING TEXTURE',p)
log(len(SP),'materials',sum(map(len,MP.values())),'textures',round(sum((TEX/f).stat().st_size for r in MP.values() for f in r.values())/1e6,1),'MB')
# ------------------------------------------------ geometry
r=subprocess.run([GP,'-i',str(WORK/'raw.glb'),'-o',str(WORK/'pack.glb'),'-cc','-kn','-km','-ke','-kv','-vpf','-vtf','-vt','16','-vn','10'],capture_output=True,text=True)
if r.returncode: sys.exit(r.stdout+r.stderr)
j,b=rglb(WORK/'pack.glb'); j['textures']=[]; j['images']=[]; j['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]; ix={}
def tx(f):
    if f not in ix: ix[f]=len(j['textures']); kt=f.endswith('.ktx2'); j['images'].append({'uri':'tex/'+f,'mimeType':'image/ktx2' if kt else 'image/png' if f.endswith('.png') else 'image/jpeg'}); j['textures'].append({'sampler':0,'extensions':{'KHR_texture_basisu':{'source':ix[f]}}} if kt else {'sampler':0,'source':ix[f]})
    return {'index':ix[f]}
EM={}
for l in J['lights']: EM[l['id']]=l
matnode={}
for n in j.get('nodes',[]):
    if 'mesh' in n and n.get('name','').startswith('la_'):
        for p in j['meshes'][n['mesh']]['primitives']: matnode.setdefault(p.get('material'),n['name'])
ext={'KHR_texture_basisu'}
assert j.get('materials'),'no materials left in the packed file'
lost=[m.get('name') for m in j['materials'] if m.get('name') not in SP]
if lost: log('materials without description',lost)
for i,m in enumerate(j.get('materials',[])):
    s=SP.get(m.get('name')); 
    if not s: continue
    t=MP[m['name']]; pb={'baseColorFactor':[*(s['color'] if 'col' not in t else [1,1,1]),1 if s['kind']!='glass' else .12],'roughnessFactor':1 if 'orm' in t else s['rough'],'metallicFactor':1 if 'orm' in t else s['metal']}
    if 'col' in t: pb['baseColorTexture']=tx(t['col'])
    if 'orm' in t: pb['metallicRoughnessTexture']=tx(t['orm'])
    m['pbrMetallicRoughness']=pb; m.setdefault('extras',{}).update(kind=s['kind'])
    if 'nrm' in t: m['normalTexture']={**tx(t['nrm']),'scale':round(s['normalScale'],3)}
    if 'macro' in t: m['extras']['macro']='tex/'+t['macro']
    if s['kind']=='cut': m['alphaMode']='MASK'; m['alphaCutoff']=.5
    if s['kind'] in('decal','glass','plastic','frost'): m['alphaMode']='BLEND'
    if s['kind'] in('thin','cut','shade','sheet'): m['doubleSided']=True
    if i in matnode:
        l=EM.get(matnode[i]); c=l['color'] if l else [1,.6,.3]; m['emissiveFactor']=[x/max(c) for x in c]; m.setdefault('extensions',{})['KHR_materials_emissive_strength']={'emissiveStrength':CFG['layers'].get(l['layer'],{}).get('glow',12) if l else 12}; ext.add('KHR_materials_emissive_strength')
if not j['textures']: [j.pop(k) for k in('textures','images','samplers')]; ext.discard('KHR_texture_basisu')
j['extensionsUsed']=sorted(set(j.get('extensionsUsed',[]))|ext); wglb(WORK/'game.glb',j,b); size=(WORK/'game.glb').stat().st_size; log('glb',round(size/1e6,2),'MB')
# ------------------------------------------------ index line
if len(set(miss))>max(3,.15*len(set(texs_:=[p for m in SP.values() for p in(m.get('col'),m.get('rgh'),m.get('met'),m.get('nrm')) if p]))): sys.exit(f'FATAL {len(set(miss))} of {len(set(texs_))} pictures are missing: this version does not go into the game')
P=WORK/f'post_{STATE}.json'; post=json.loads(P.read_text()) if P.exists() else None; texs=[f for r in MP.values() for f in r.values()]
line=dict(file=FN,state=STATE,layers=[t['id'] for t in J['tasks'] if t['id'] in post['files']] if post else [],layersInfo=J['info'],box=J['box'],lights=J['lights'],triangles=J['triangles'])
if post: line.update(lm=post['lm'],files=post['files'],probes=post['probes'])
if TRY and post:                                 # SIT_TRY=1: beside the game as zt_<room>*, the index is not touched (review/LIGHT/shots.py --try loads it into a test picture)
    z=lambda f: 'zt_'+f
    for f in [f for q in post['files'].values() for f in q.values()]+[post['probes']['file']]: shutil.copyfile(WORK/'out'/f,OUT/z(f))
    os.replace(WORK/'game.glb',OUT/FN); line.update(files={k:{a:z(f) for a,f in q.items()} for k,q in post['files'].items()},probes={**post['probes'],'file':z(post['probes']['file'])},v=str(int(time.time()))); (OUT/f'zt_{ROOM}.json').write_text(json.dumps(line)); log('trial copy zt_'+ROOM); sys.exit()
if post:                                         # light and geometry change in the same moment
    for f in [f for q in post['files'].values() for f in q.values()]+[post['probes']['file']]:
        if (WORK/'out'/f).exists(): os.replace(WORK/'out'/f,OUT/f); os.utime(OUT/f)      # both got into the game in this moment (checkrooms.mjs compares the times)
os.replace(WORK/'game.glb',OUT/FN)
fs=[OUT/FN]+[TEX/f for f in set(texs)]+([OUT/f for q in post['files'].values() for k,f in q.items() if k in('bch','dirbch')] if post else []); line['bytes']=sum(f.stat().st_size for f in fs); line['v']=hashlib.sha1(b''.join(f.name.encode()+str(f.stat().st_mtime_ns).encode() for f in fs)).hexdigest()[:8]
big=[f.name for f in fs if f.stat().st_size>24e6]
if big: log('TOO BIG',big)
lock=OUT/'index.lock'
for _ in range(100):
    try: fd=os.open(lock,os.O_CREAT|os.O_EXCL); os.close(fd); break
    except FileExistsError:
        if time.time()-lock.stat().st_mtime>20: lock.unlink(missing_ok=True)
        time.sleep(.1)
I=json.loads((OUT/'index.json').read_text()) if (OUT/'index.json').exists() else {}; rd=lambda f: json.loads((OUT/f).read_text()) if (OUT/f).exists() else {}
def wr(f,x): t=OUT/(f+'.tmp'); t.write_text(json.dumps(x,indent=1)); os.replace(t,OUT/f)
X=rd('index_new.json')
if NEW or SAME or ROOM not in X: X[ROOM]=line
if not NEW or I.get(ROOM,{}).get('state','unbaked')=='unbaked': I[ROOM]=line; wr('index.json',I)
for r in I: X.setdefault(r,I[r])
wr('index_new.json',X); lock.unlink(missing_ok=True); (WORK/'tex.todo').write_text(str(QUICK[0])); log('index',ROOM,STATE,f'{QUICK[0]} textures still quick ones,' if QUICK[0] else '',round(line['bytes']/1e6,1),'MB in all')
