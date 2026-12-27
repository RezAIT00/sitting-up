"""Intel Open Image Denoise (the copy inside Blender) from plain Python."""
import ctypes as C, os, numpy as np
D=r"D:\Blender\blender-5.2.0-windows-x64\blender.shared"
os.environ['PATH']=D+';'+os.environ['PATH']; os.add_dll_directory(D)
C.CDLL(os.path.join(D,'tbb12.dll'))
L=C.CDLL(os.path.join(D,'OpenImageDenoise.dll')); V=C.c_void_p; S=C.c_size_t; I=C.c_int; B=C.c_char_p
def f(n,r,*a): x=getattr(L,n); x.restype=r; x.argtypes=a; return x
new=f('oidnNewDevice',V,I); commit=f('oidnCommitDevice',None,V); err=f('oidnGetDeviceError',I,V,C.POINTER(B))
sdi=f('oidnSetDeviceInt',None,V,B,I); nf=f('oidnNewFilter',V,V,B)
img=f('oidnSetSharedFilterImage',None,V,B,V,I,S,S,S,S,S); fi=f('oidnSetFilterInt',None,V,B,I); fb=f('oidnSetFilterBool',None,V,B,C.c_bool)
cf=f('oidnCommitFilter',None,V); ex=f('oidnExecuteFilter',None,V); rf=f('oidnReleaseFilter',None,V)
_dev=None
def device():
    global _dev
    if _dev is None:
        _dev=new(1); check(); sdi(_dev,b'numThreads',4); sdi(_dev,b'setAffinity',0); commit(_dev); check()
    return _dev
def check():
    m=B(); e=err(_dev,C.byref(m))
    if e: raise RuntimeError(f'OIDN {e} {m.value}')
def lightmap(a, normal=None, clean=True):
    """HDR colour h,w,3 (holes already filled). normal = noise-free world normals as guide."""
    a=np.ascontiguousarray(a,np.float32); o=np.empty_like(a); h,w,_=a.shape; d=device(); F=nf(d,b'RT')
    img(F,b'color',a.ctypes.data,3,w,h,0,0,0); img(F,b'output',o.ctypes.data,3,w,h,0,0,0); fb(F,b'hdr',True)
    if normal is not None:
        n=np.ascontiguousarray(normal,np.float32); alb=np.ones_like(n)*.8
        img(F,b'albedo',alb.ctypes.data,3,w,h,0,0,0); img(F,b'normal',n.ctypes.data,3,w,h,0,0,0); fb(F,b'cleanAux',clean)
    cf(F); ex(F); rf(F); check(); return o
if __name__=='__main__':
    import time; a=np.random.rand(1024,1024,3).astype('f'); t=time.time(); o=lightmap(a); print('ok',o.mean(),o.std(),round(time.time()-t,2),'s')
