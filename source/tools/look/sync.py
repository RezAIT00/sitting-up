import subprocess, sys, numpy as np
f = sys.argv[1]; run = lambda *a: subprocess.run(a, capture_output=True).stdout
x = np.abs(np.frombuffer(run('ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '48000', '-af', 'aresample=async=1:first_pts=0', '-f', 'f32le', '-'), 'f4'))
v = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=240,scale=16:9,format=gray', '-f', 'rawvideo', '-'), 'u1').reshape(-1, 144).mean(1)
def on(b, rate, gap):
    i = np.flatnonzero(b); return [float(i[0] / rate)] + [float(i[k] / rate) for k in range(1, len(i)) if i[k] - i[k - 1] > gap * rate] if len(i) else []
P = on(v > (200 if '--game' in sys.argv else 120), 240, .5); D = []
for p in P:   # first moment within half a second round the flash where the sound rises clearly above what was there before
    lo = max(0, int((p - .2) * 48000)); w = x[lo:lo + 33600]; base = x[max(0, lo - 9600):lo + 2400].max(initial=0); k = np.flatnonzero(w > max(.05, base * 2.5)); D.append(round((lo + k[0]) / 48 - p * 1000) if len(k) else None)
print('flashes at', [round(p, 2) for p in P]); print('sound comes after the picture by', D, 'ms (minus = before)')
