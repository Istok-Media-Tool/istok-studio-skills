#!/usr/bin/env python3
"""Where is what in the shot:  python3 grid.py video.mp4 ref.jpg --frame 1620 [--to 1820] [--feet x,y --scale 62 [--height 7]]
Writes the frame with a pixel grid (read the table edge, the feet point, the title there). With --to it adds the middle and the last frame of the scene and
prints the cuts inside, so nothing is planned under a title that appears later. --feet draws the box a figure will take (height in puppet units)."""
import argparse, os, sys
os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from vid import Reader, info, need_constant
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--frame", type=int, required=True); ap.add_argument("--to", type=int)
ap.add_argument("--feet"); ap.add_argument("--scale", type=float, default=62); ap.add_argument("--height", type=float, default=7); a = ap.parse_args()
i = info(a.video); need_constant(a.video, i); W, H = i["width"], i["height"]; r = Reader(a.video, a.frame, i); end = min(a.to or a.frame, i["n"] - 1)
show = sorted({a.frame, (a.frame + end) // 2, end}); T, p, cuts, D = [], None, [], []
for n in range(a.frame, end + 1):
    x = r.get(n); s = cv2.resize(x, (96, 96 * H // W), interpolation=cv2.INTER_AREA)
    if p is not None:
        D.append((n, float(np.abs(s - p).mean())))
    p = s
    if n not in show:
        continue
    x = np.ascontiguousarray(x.astype(np.uint8)); st = 100 if W <= 2000 else 200; f = W / 1920 if W > H else W / 1080
    for v in range(0, W, st):
        cv2.line(x, (v, 0), (v, H), (255, 255, 0) if v % (5 * st) == 0 else (150, 150, 90), 1); cv2.putText(x, str(v), (v + 3, int(20 * f)), 0, .55 * f, (0, 255, 255), 1, cv2.LINE_AA)
    for v in range(0, H, st):
        cv2.line(x, (0, v), (W, v), (255, 255, 0) if v % (5 * st) == 0 else (150, 150, 90), 1); cv2.putText(x, str(v), (3, v + int(18 * f)), 0, .55 * f, (0, 255, 255), 1, cv2.LINE_AA)
    if a.feet:
        fx, fy = map(int, a.feet.split(",")); h = int(a.height * a.scale); w = int(1.6 * a.scale); cv2.rectangle(x, (fx - w, fy - h), (fx + w, fy), (80, 80, 255), 3); cv2.putText(x, f"{100 * h / H:.0f} % of the height", (fx - w, fy - h - 8), 0, .7 * f, (80, 80, 255), 2, cv2.LINE_AA)
    cv2.putText(x, f"frame {n}  {n / i['fps']:.2f} s", (int(30 * f), H - 16), 0, .9 * f, (255, 255, 255), 2, cv2.LINE_AA); T.append(x)
for j, (n, d) in enumerate(D):                   # a cut stands out from the frames around it, also a small jump cut
    q = [e for m, e in D[max(0, j - 6):j + 7] if m != n]
    if d > 2.5 and d > 3.2 * (np.median(q) if q else 0) + .8:
        cuts.append(n)
cv2.imwrite(a.out, T[0] if len(T) == 1 else (np.vstack(T) if W > H else np.hstack(T)), [1, 88])
print(f"GRID {a.out}  {W}x{H}, {i['rate']} fps, {i['n']} frames; cuts inside {a.frame}-{end}:", cuts or "none", "(another place = a separate scene; same room = one scene with track.py)" if cuts else "")
