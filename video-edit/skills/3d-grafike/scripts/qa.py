#!/usr/bin/env python3
"""Checks of the finished video.   python3 qa.py original.mp4 new.mp4 scene.json [more.json] --out qa/
Prints PASS / LOOK lines and writes, per scene: qa/<scene>_sheet.jpg (12 moments), qa/<scene>_feet.jpg (fast strip of consecutive frames)."""
import argparse, glob, json, os, re, subprocess as sp, sys
import os; os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "lib")); sys.path.insert(0, HERE)
from vid import Reader, info
from comp import Scene
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("old"); ap.add_argument("new"); ap.add_argument("scenes", nargs="+"); ap.add_argument("--out", default="qa"); ap.add_argument("--strip", type=int, help="scene frame where the strip of eight frames starts (a landing, a grab); default: the fastest moment"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); bad = 0


def say(ok, t):
    global bad; bad += not ok; print(("PASS  " if ok else "LOOK  ") + t, flush=True)


md5 = lambda f: sp.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-map", "0:a?", "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True).stdout.strip()
for f in (a.old, a.new):
    if not os.path.exists(f) or f.endswith(".json"):
        sys.exit(f"{f} is not a video; the order is: qa.py original.mp4 new.mp4 scene.json")
A, B = info(a.old), info(a.new)
say(A["n"] == B["n"], f"frame count {A['n']} -> {B['n']}"); say(A["rate"] == B["rate"], f"frame rate {A['rate']} -> {B['rate']}")
say((A["width"], A["height"]) == (B["width"], B["height"]), f"size {B['width']}x{B['height']}"); say(md5(a.old) == md5(a.new), "sound is identical"); say(abs(A["late"] - B["late"]) < .012, f"sound and picture start together as before ({1000 * A['late']:.0f} -> {1000 * B['late']:.0f} ms)")
e = sp.run(["ffmpeg", "-nostdin", "-v", "error", "-i", a.new, "-f", "null", "-"], capture_output=True, text=True).stderr.strip(); say(not e, "whole file decodes" + (": " + e[:200] if e else ""))
fc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml") if hasattr(cv2, "CascadeClassifier") else None      # gone in OpenCV 5
for f in a.scenes:
    s = Scene(f); nm = os.path.splitext(os.path.basename(f))[0]; ro, rn = Reader(a.old, s.start, A), Reader(a.new, s.start, B)
    pick = set(np.linspace(0, s.n - 1, 12).astype(int).tolist()); T, area, hit, F, box, off, out = [], [], [], [], [], [], []
    face = s.c.get("face"); zk = [float(np.hypot(s.m(k)[0, 0], s.m(k)[1, 0])) for k in range(s.n)]
    cut = [k for k in range(1, s.n) if np.abs(s.m(k) @ np.float32([s.W / 2, s.H / 2, 1]) - s.m(k - 1) @ np.float32([s.W / 2, s.H / 2, 1])).max() > .04 * s.W or abs(zk[k] / zk[k - 1] - 1) > .05]
    for k in range(s.n):
        x, y = ro.get(s.start + k), rn.get(s.start + k); e = s.frame(k, x)                       # e = what this frame should look like
        d = cv2.GaussianBlur(np.abs(x - e).max(2), (0, 0), 1.5) > 10; area.append(int(d.sum()))  # where the graphics are (real difference, not encoder noise)
        r = np.abs(y - e).mean(2); off.append(float(r[d].mean()) if d.any() else 0.); out.append(float(r[~d][::7].mean()) if (~d).any() else 0.)
        ys, xs = np.flatnonzero(d.any(1)), np.flatnonzero(d.any(0)); box.append((xs[0], ys[0], xs[-1], ys[-1]) if len(xs) else None)
        Q = []
        if face:
            q = np.float32([[face[0], face[1]], [face[2], face[3]]]) @ s.m(k)[:, :2].T + s.m(k)[:, 2]; Q = [[*q[0], *q[1]]]
        elif fc is not None and k % 8 == 0:
            Q = [(u + w // 6, v + h // 6, u + w * 5 // 6, v + h) for u, v, w, h in fc.detectMultiScale(cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY), 1.15, 6, minSize=(s.H // 9, s.H // 9))]
        for u, v, w, h in Q:
            c = d[max(0, int(v)):int(h), max(0, int(u)):int(w)]
            if c.size and c.mean() > .03:
                hit.append(k)
        if k in pick:
            z = cv2.resize(y.astype(np.uint8), (640, 640 * s.H // s.W), interpolation=cv2.INTER_AREA); cv2.putText(z, f"{k}  {(s.start + k) / A['fps']:.2f}s", (10, 26), 0, .7, (255, 255, 255), 2); T.append(z)
        F.append(cv2.resize(y.astype(np.uint8), (s.W // 2, s.H // 2), interpolation=cv2.INTER_AREA))
    ro.close(); rn.close(); mx = max(area) or 1
    say(max(off) < 9 and max(out) < 6, f"[{nm}] the video shows exactly the planned picture (graphics {max(off):.1f}, rest {max(out):.1f} of 255)" + ("" if max(off) < 9 and max(out) < 6 else ": old render, wrong start frame, or another version of the video"))
    say(mx > .015 * s.W * s.H, f"[{nm}] big enough to read (largest {100 * mx / s.W / s.H:.1f} % of the picture)")
    edge = lambda b: b is None or ((b[0] < 6 or b[1] < 6 or b[2] > s.W - 7 or b[3] > s.H - 7) and (b[2] - b[0]) * (b[3] - b[1]) < .45 * max((q[2] - q[0]) * (q[3] - q[1]) for q in box if q))
    say(area[0] < .10 * mx or edge(box[0]), f"[{nm}] first frame: nothing pops in ({100 * area[0] / mx:.0f} % visible)")
    say(area[-1] < .10 * mx or edge(box[-1]), f"[{nm}] last frame: nothing pops out ({100 * area[-1] / mx:.0f} % visible)" + ("; fine only when the shot itself ends here" if area[-1] >= .10 * mx else ""))
    q = [v / z / z for v, z in zip(area, zk)]; J = [k for k in range(1, s.n) if abs(q[k] - q[k - 1]) > .22 * max(q)]; say(not J, f"[{nm}] no sudden jump of size" + (f" (frames {J[:8]})" if J else ""))
    if "face" in s.c and s.c["face"] is None:
        print(f"INFO  [{nm}] no face in this shot (face: null)")
    elif face or fc is not None:
        say(not hit, f"[{nm}] nothing over the face" + (f" (frames {hit[:8]}; false alarm if the character is only BEHIND the person)" if hit else ""))
    else:
        say(False, f'[{nm}] face not checked: add "face": [x0, y0, x1, y1] (reference-frame pixels) to {os.path.basename(f)}')
    # planted feet: how far the placed root / scale jumps
    P = [json.load(open(f"{s.dir}/{k:05d}.ok"))["placed"] if os.path.exists(f"{s.dir}/{k:05d}.ok") else {} for k in range(s.n)]; mv = np.zeros(s.n)
    for r in sorted({r for p in P for r in p}):
        q = [p.get(r) for p in P]; h = [max(1, v[2]) * 6 if v else 1 for v in q]
        J = [k for k in range(1, len(q)) if q[k] and q[k - 1] and max(abs(q[k][0] - q[k - 1][0]), abs(q[k][1] - q[k - 1][1])) > .22 * h[k] and -300 < q[k][0] < s.W + 300 and -300 < q[k][1] < s.H + 300]
        say(not J, f"[{nm}] {r} moves without teleporting" + (f" (frames {J[:8]})" if J else ""))
        for k in range(1, s.n):                                # where does something move while it is well inside the frame
            if q[k] and q[k - 1] and area[k] > .25 * mx and .07 * s.W < q[k][0] < .93 * s.W and 0 < q[k][1] < s.H:
                mv[k] += abs(q[k][0] - q[k - 1][0]) + abs(q[k][1] - q[k - 1][1])
    while len(T) < 12: T.append(np.zeros_like(T[0]))
    cv2.imwrite(f"{a.out}/{nm}_sheet.jpg", np.vstack([np.hstack(T[j:j + 3]) for j in range(0, 12, 3)]), [1, 90])
    w = np.convolve(mv, np.ones(8), "valid") if s.n >= 8 else mv; k0 = int(np.argmax(w)) if w.max() > 0 else int(np.clip(np.argmax(area) - 4, 0, max(0, s.n - 8)))
    if a.strip is not None: k0 = int(np.clip(a.strip, 0, max(0, s.n - 8)))
    if cut:
        L = [np.hstack([F[k - 1], F[k]]) for k in cut[:4]]; cv2.imwrite(f"{a.out}/{nm}_cuts.jpg", np.vstack(L), [1, 88]); print(f"INFO  [{nm}] cuts in the shot at scene frames {cut}: look at {nm}_cuts.jpg, the figure must stay on its spot")
    b = next((box[min(s.n - 1, k0 + j)] for j in (4, 3, 5, 2, 6) if box[min(s.n - 1, k0 + j)]), (0, 0, s.W, s.H)); ft = [v for r in sorted({r for p in P for r in p}) for v in [P[min(s.n - 1, k0 + 4)].get(r)] if v]
    cx, cy = ((int(ft[0][0]) // 2, int(ft[0][1]) // 2 + 60) if ft else ((b[0] + b[2]) // 4, b[3] // 2)); hw = min(240, s.W // 4); hh = min(270, s.H // 4); x0 = int(np.clip(cx - hw, 0, s.W // 2 - 2 * hw)); y0 = int(np.clip(cy - 2 * hh + 30, 0, s.H // 2 - 2 * hh))
    L = [F[min(s.n - 1, k0 + j)][y0:y0 + 2 * hh, x0:x0 + 2 * hw] for j in range(8)]; cv2.imwrite(f"{a.out}/{nm}_feet.jpg", np.vstack([np.hstack(L[:4]), np.hstack(L[4:])]), [1, 90]); print(f"INFO  [{nm}] feet strip: scene frames {k0}-{k0 + 7}")
print("RESULT", "all automatic checks passed" if not bad else f"{bad} to look at", "- now LOOK at the sheets in", a.out)
