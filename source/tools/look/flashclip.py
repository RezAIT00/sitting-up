# CHECK: counts flashes in a finished clip, the way the web guideline WCAG 2.3.1 describes them:
# a flash = brightness up and down again by a tenth of full white, darker side under 0.8. Too much = more than 3 in one second on more than a quarter of the picture.
#   python tools/look/flashclip.py clip.mp4 [more.mp4]        decode only, no graphics card
import subprocess, sys, numpy as np
W, H, FPS = 64, 36, 60
def one(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '4', '-i', f, '-an', '-vf', f'fps={FPS},scale={W}:{H}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H * W, 3) / 255.0
    a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
    n = len(a); ext = a[0].copy(); d = np.zeros(H * W, int); turn = np.zeros((n, H * W), bool)
    for i in range(1, n):
        v = a[i]; up = d > 0; dn = d < 0
        ext = np.where((up & (v > ext)) | (dn & (v < ext)), v, ext)
        hit = (np.abs(v - ext) >= .1) & (np.minimum(v, ext) < .8); turn[i] = hit; d = np.where(hit, np.sign(v - ext).astype(int), d); ext = np.where(hit, v, ext)
    c = np.cumsum(turn, 0); w = c.copy(); w[FPS:] -= c[:-FPS]; fl = w / 2                                    # flashes in the last second, per spot
    area = (fl > 3).mean(1); t = int(area.argmax()); q = np.quantile(fl, .75, axis=1); s = int(q.argmax())   # q: what a quarter of the picture does at least
    return n / FPS, a.mean(), q[s], s / FPS, area[t], t / FPS
bad = 0
for f in sys.argv[1:]:
    L, m, q, s, ar, t = one(f); b = ar > .25; bad += b
    print(f"{'BAD ' if b else 'ok  '} {f.split('/')[-1]:34s} {L:5.1f} s, mean light {m:.3f}, a quarter of the picture flashes at most {q:.1f}x in one second (at {s:.1f} s), more than 3x on {ar * 100:.0f} % of it (at {t:.1f} s)")
sys.exit(1 if bad else 0)
