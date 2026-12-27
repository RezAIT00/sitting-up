"""Would you jump? Measures how a scare arrives: python tools/look/jump.py clip.mp4 [...]
Sound: loudness in steps of 20 ms; a hit is a steep rise above the 0.12 s before it, hits where the picture changes too come first. Picture: change from frame to frame (0..100 % of the picture range).
A jump needs: 0.1 s of quiet, a rise of 18 dB or more, and the picture changing within 0.1 s of the sound. It only compares moments: WHAT jumps in the picture has to be looked at (a lamp going out counts as well)."""
import subprocess, sys, re, json
import numpy as np
LATE = -.032  # in the busy game the clip recorder writes sound 26 to 41 ms too late, middle 32 (tools/look/synctest-game.mjs, 9 flashes on a shared machine; an empty calm page gave 70 ms too early)
def run(*a): return subprocess.run(a, capture_output=True).stdout
def sound(f):
    x = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', '48000', '-af', 'aresample=async=1:first_pts=0', '-f', 'f32le', '-'), 'f4')
    n = 960; w = x[:len(x) // n * n].reshape(-1, n); return (20 * np.log10(np.sqrt((w ** 2).mean(1)) + 1e-5), np.abs(x)) if len(x) else (None, None)
def picture(f):
    info = json.loads(run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames,duration', '-of', 'json', f))['streams'][0]
    v = np.frombuffer(run('ffmpeg', '-v', 'error', '-threads', '4', '-i', f, '-vf', 'fps=60,scale=96:54,format=gray', '-f', 'rawvideo', '-'), 'u1').reshape(-1, 54 * 96).astype('f4'); return v
for f in sys.argv[1:]:
    (db, x), v = sound(f), picture(f); print('\n' + f.replace('\\', '/').split('/')[-1], f'{len(v) / 60:.1f} s')
    ch = np.r_[0, np.abs(np.diff(v, axis=0)).mean(1)] / 2.55
    # change over 100 ms, so a slow fade does not count as a hit
    ch6 = np.array([np.abs(v[min(i + 6, len(v) - 1)] - v[i]).mean() / 2.55 for i in range(len(v))]); pi = int(ch6.argmax())
    print(f'  picture: biggest change {ch6[pi]:.1f} % within 100 ms at {pi / 60:.2f} s, usual {np.median(ch6):.1f} %')
    ch3 = np.array([np.abs(v[i] - v[max(0, i - 3)]).mean() / 2.55 for i in range(len(v))]); on = [i for i in range(3, len(v)) if ch3[i] >= 4 and ch3[i - 1] < 4]   # moments where the picture jumps (4 % in 50 ms)
    if db is None or db.max() < -90: print('  NO SOUND'); continue
    hits = []
    for i in range(6, len(db) - 5):
        before = float(np.median(db[i - 6:i])); after = db[i:i + 5].max(); k = int((i * .02 + LATE) * 60); near = ch6[max(0, k - 6):k + 4].max(initial=0)
        if after - before >= 12 and after > -32: hits.append((min(after - before, 45) + 2 * min(near, 20), i, before, after))
    hits.sort(reverse=True); seen = []
    for _, i, b, a in hits:
        d = a - b
        if all(abs(i - j) > 40 for j in seen): seen.append(i)
        else: continue
        lo = max(0, (i - 1) * 960); w = x[lo:lo + 7680]; t = (lo + int(np.argmax(w > max(.03, .3 * w.max())))) / 48000 + LATE   # exact to the sample: first moment at a third of the peak
        j = min(on, key=lambda o: abs(o / 60 - t), default=0); q = next((q for q in range(max(1, j - 3), j + 1) if ch[q] >= 2), j); pt = q / 60; near = float(ch6[max(0, j - 3):j + 3].max(initial=0)); gap = (t - pt) * 1000
        top = db[max(0, i - 5):i + 15].max(); start = next((j for j in range(i, min(i + 40, len(db))) if db[j] > top - 3), i)
        why = [w for w, c in (('too little rise', d < 18), ('nothing jumps in the picture', abs(gap) > 700), (f'sound {abs(gap):.0f} ms {"after" if gap > 0 else "before"} the picture', 100 < abs(gap) <= 700)) if c]
        print(f'  {t:5.2f} s: {b:4.0f} -> {a:3.0f} dB (+{d:.0f}), picture jumps {near:.0f} % at {pt:.2f} s  {"JUMP" if not why else "no: " + ", ".join(why)}')
        if len(seen) == 4: break
