"""Local process gate for SITTING UP.  python tools/gate.py build|preview -- blender.exe -b ...
build: headless modelling/export without rendering, 3 at once.  preview: Cycles on the CPU, 4 threads, 2 at once.
While tools/lanes.json has "share" (another project goes first): builds and previews together have share.cpuPlaces places and run on share.cpuThreads logical processors in all, whatever --threads says.
Waits for a free place and at least 14 GB of free RAM (12 for builds). Below-normal priority."""
import ctypes as C, json, os, subprocess, sys, time
from ctypes import wintypes as W
k=C.WinDLL('kernel32',use_last_error=True)
k.CreateMutexW.argtypes=[W.LPVOID,W.BOOL,W.LPCWSTR]; k.CreateMutexW.restype=W.HANDLE
k.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD]; k.ReleaseMutex.argtypes=k.CloseHandle.argtypes=[W.HANDLE]
class M(C.Structure): _fields_=[('length',W.DWORD),('load',W.DWORD)]+[(n,C.c_uint64) for n in 'total free page apage virtual avirtual ext'.split()]
def free():
    s=M(); s.length=C.sizeof(s); k.GlobalMemoryStatusEx(C.byref(s)); return s.free/2**30
def take(key):
    h=k.CreateMutexW(None,False,'Local\\SITTINGUP_'+key)
    if k.WaitForSingleObject(h,0) in (0,128): return h
    k.CloseHandle(h)
def drop(h): k.ReleaseMutex(h); k.CloseHandle(h)
if len(sys.argv)<4 or sys.argv[1] not in ('build','preview') or sys.argv[2]!='--': sys.exit(__doc__)
kind=sys.argv[1]; slots,need,threads={'build':(3,12,4),'preview':(2,14,4)}[kind]
cmd=sys.argv[3:]
try: share=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lanes.json'),encoding='utf-8-sig')).get('share')
except (OSError,ValueError): share=None
pool=kind
if share:
    n=share['cpuThreads']; slots=share['cpuPlaces']; pool='shared'; threads=max(1,n//slots); mask=((1<<n)-1)<<(os.cpu_count()-n)
    k.GetCurrentProcess.restype=W.HANDLE; k.SetProcessAffinityMask.argtypes=[W.HANDLE,C.c_size_t]; k.SetProcessAffinityMask(k.GetCurrentProcess(),mask)
    for f in ('--threads','-t'):
        if 'blender' in cmd[0].lower() and f in cmd: cmd[cmd.index(f)+1]=str(threads)
if 'blender' in cmd[0].lower() and '--threads' not in cmd and '-t' not in cmd: cmd=[cmd[0],'--threads',str(threads)]+cmd[1:]
last=-99; held=None
while not held:
    g=take('admit')
    if g:
        f=free()
        if f>=need:
            for i in range(slots):
                held=take(pool+str(i))
                if held: break
            if held: time.sleep(1.5)
        drop(g)
        if not held and time.monotonic()-last>30: print(f'[gate] waiting for a {kind} place ({f:.0f} GB RAM free)',flush=True); last=time.monotonic()
    if not held: time.sleep(1+os.getpid()%7*.1)
env=dict(os.environ,OMP_NUM_THREADS=str(threads),OPENBLAS_NUM_THREADS=str(threads))
sys.exit(subprocess.call(cmd,env=env,creationflags=0x4000))
