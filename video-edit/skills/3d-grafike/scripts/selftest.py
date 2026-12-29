"""selftest.py : proves that this computer reads and writes video frame for frame (run once after installing, or when a scene looks one frame off)"""
import os, subprocess as sp, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from vid import Reader, info, encoder, need_constant
t = tempfile.mkdtemp(); bad = 0
def make(name, fps, size, vf="", extra=()):
    f = f"{t}/{name}.mp4"
    # the brightness steps 8 levels per frame in a 24-frame cycle: every frame can be told from its neighbours
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={size}:r={fps}:d=8", "-f", "lavfi", "-i", "sine=d=8", "-vf",
            "geq=lum='24+8*mod(N,24)':cb=128:cr=128" + vf, *extra, *encoder(80), "-pix_fmt", "yuv420p", "-c:a", "aac", f], check=True)
    return f
for name, fps, size in (("25", "25", "640x360"), ("30", "30", "360x640"), ("2997", "30000/1001", "640x360"), ("24", "24000/1001", "640x360")):
    f = make(name, fps, size); i = info(f); r = Reader(f, 0, i); full = []
    while True:
        b = r.raw()
        if b is None: break
        full.append(b)
    r.close(); e = 0
    for s in (1, 7, 33, 50, 101, 150):
        q = Reader(f, s, i)
        e += sum(q.raw() != full[s + k] for k in range(20)); q.close()
    bad += e + (len(full) != i["n"]); print(f"{name:>5} fps {size}: {len(full)} frames, wrong after seeking: {e}")
f = make("25b", "25", "640x360"); g = f"{t}/late.mp4"          # the picture starts 40 ms after the sound, as in many camera files
sp.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-itsoffset", "0.04", "-i", f, "-map", "1:v", "-map", "0:a", "-c", "copy", g], check=True); i = info(g); r = Reader(g, 0, i); full = [r.raw() for _ in range(80)]; r.close(); e = 0
for s in (1, 7, 33, 50):
    q = Reader(g, s, i); e += sum(q.raw() != full[s + k] for k in range(20)); q.close()
bad += e + (abs(i["late"] - .04) > .002); print(f"picture later than sound: {1000 * i['late']:.0f} ms found, wrong after seeking: {e}")
f = make("phone", "30", "640x360", ",select='not(eq(mod(n,7),3))+lt(n,90)'", ("-fps_mode", "vfr"))
try:
    need_constant(f, info(f)); bad += 1; print("changing frame rate: NOT noticed")
except SystemExit:
    print("changing frame rate: noticed")
print("SELFTEST", "OK" if not bad else "FAILED"); sys.exit(bool(bad))
