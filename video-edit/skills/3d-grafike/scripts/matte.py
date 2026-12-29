#!/usr/bin/env python3
"""The speaker's matte, one grey PNG per scene frame (white = person), so characters can go BEHIND the person.

  python3 matte.py video.mp4 mattes/scene --start 1620 --n 137
Uses `npx hyperframes remove-background` (free, runs on this computer).  Then look at check.jpg: red = person."""
import argparse, os, shutil, subprocess as sp, sys, tempfile
import os; os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from vid import Reader, info, encoder, need_constant

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--start", type=int, required=True); ap.add_argument("--n", type=int, required=True)
a = ap.parse_args()
i = info(a.video); need_constant(a.video, i); W, H = i["width"], i["height"]; os.makedirs(a.out, exist_ok=True); t = tempfile.mkdtemp(prefix="matte_")
r = Reader(a.video, a.start, i)
w = sp.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", i["rate"], "-i", "-", *encoder(85), "-pix_fmt", "yuv420p", t + "/in.mp4"], stdin=sp.PIPE)
for k in range(a.n):
    b = r.raw()
    if b is None:
        sys.exit(f"the video ends before frame {a.start + k}")
    w.stdin.write(b)
w.stdin.close(); w.wait(); r.close()
npx = shutil.which("npx") or sys.exit("Node.js (npx) is missing: see scripts/check_setup.py")
o = sp.run([npx, "--yes", "hyperframes", "remove-background", t + "/in.mp4", "-o", t + "/cut.webm", "--quality", "best"], capture_output=True, text=True)
if not os.path.exists(t + "/cut.webm"):
    sys.exit("remove-background failed:\n" + (o.stdout + o.stderr)[-1500:])
p = sp.Popen(["ffmpeg", "-nostdin", "-v", "error", "-c:v", "libvpx-vp9", "-i", t + "/cut.webm", "-vf", "alphaextract", "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=sp.PIPE)
n = 0
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H:
        break
    cv2.imwrite(f"{a.out}/{n:05d}.png", np.frombuffer(b, np.uint8).reshape(H, W)); n += 1
if n != a.n:
    print(f"WARNING: {n} mattes for {a.n} frames")
T = []
for k in np.linspace(0, n - 1, 6).astype(int):
    r = Reader(a.video, a.start + int(k), i); x = r.get(a.start + int(k)); r.close(); m = cv2.imread(f"{a.out}/{k:05d}.png", 0)[..., None] / 255.
    x = x * (1 - .45 * m) + np.array([40, 40, 255.]) * .45 * m; T.append(cv2.resize(x.astype(np.uint8), (640, 640 * H // W)))
cv2.imwrite(a.out + "/check.jpg", np.vstack([np.hstack(T[:3]), np.hstack(T[3:])])); shutil.rmtree(t)
print("MATTE", n, a.out + "/check.jpg")
