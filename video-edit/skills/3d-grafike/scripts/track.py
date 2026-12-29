#!/usr/bin/env python3
"""Camera movement of a shot as one matrix per scene frame (reference frame -> frame k).

  python3 track.py video.mp4 track.json --start 1620 --n 137 [--ref 0] [--region "x,y x,y x,y x,y"] [--matte mattes/scene]
--start  video frame of scene frame 0;  --ref  the scene frame in whose pixels you place things
--region polygon (pixels of the ref frame): a SMALL patch of floor or table with things on it, right where the character stands. The whole frame or bare
         wood grain gives errors of 10-25 px when the camera walks; default = whole frame without the person
A hard cut inside the span is reported: make one scene per shot.  A still camera gives exact identity matrices."""
import argparse, json, os, sys
import os; os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from vid import Reader, info, need_constant

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--start", type=int, required=True); ap.add_argument("--n", type=int, required=True)
ap.add_argument("--ref", type=int, default=0); ap.add_argument("--region"); ap.add_argument("--matte"); ap.add_argument("--smooth", type=int, default=1)
a = ap.parse_args()
i = info(a.video); need_constant(a.video, i); S = cv2.SIFT_create(4000); W, H = i["width"], i["height"]
r = Reader(a.video, a.start, i); G = []
for k in range(a.n):
    G.append(cv2.cvtColor(np.clip(r.get(a.start + k), 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY))
r.close()


def feat(k, region=None):
    m = np.full((H, W), 255, np.uint8)
    if a.matte:
        p = cv2.imread(f"{a.matte}/{k:05d}.png", 0)
        if p is not None:
            m[cv2.dilate(p, np.ones((31, 31), np.uint8)) > 20] = 0
    if region is not None:
        q = np.zeros_like(m); cv2.fillPoly(q, [region], 255); m = cv2.min(m, cv2.dilate(q, np.ones((25, 25), np.uint8)))
    return S.detectAndCompute(G[k], m)


if not 0 <= a.ref < a.n:
    sys.exit(f"--ref is a frame of the scene: 0 to {a.n - 1}")
reg = np.int32([[float(v) for v in p.split(",")] for p in a.region.split()]) if a.region else None
kr, dr = feat(a.ref, reg)
if dr is None or len(kr) < 12:
    sys.exit("Too few points in the region: make it larger, or leave --region out")
M, bad, prev = {}, [], None
bf = cv2.BFMatcher()
for k in range(a.n):
    kk, dk = feat(k)
    g = [p for p, q in bf.knnMatch(dr, dk, k=2) if p.distance < .72 * q.distance] if dk is not None and len(dk) > 1 else []
    A = inl = None
    if len(g) >= 8:
        A, inl = cv2.estimateAffinePartial2D(np.float32([kr[p.queryIdx].pt for p in g]), np.float32([kk[p.trainIdx].pt for p in g]), ransacReprojThreshold=2.)
    c = int(inl.sum()) if inl is not None else 0
    if A is None or c < 10:
        bad.append(k); A = prev if prev is not None else np.float64([[1, 0, 0], [0, 1, 0]])
    prev = A; M[k] = A
P = np.array([M[k] for k in range(a.n)])
c = np.array([[0, 0, 1], [W, 0, 1], [W, H, 1], [0, H, 1]], float)
pts = np.einsum("kij,pj->kpi", P, c); off = np.abs(pts - c[None, :, :2]).max((1, 2))
jump = [k for k in range(1, a.n) if np.abs(pts[k] - pts[k - 1]).max() > .12 * W]
# second pass: inside each shot follow the shot's own middle frame (many more common points than with a far reference), then hang the shot on the reference
D3 = lambda A: np.vstack([A, [0, 0, 1]])
for u, v in zip([0] + jump, jump + [a.n]):
    if v - u < 4:
        continue
    key = a.ref if u <= a.ref < v else (u + v) // 2
    q = None if reg is None else np.int32(np.float64(reg) @ P[key][:, :2].T + P[key][:, 2]); k0, d0 = feat(key, q); L = {key: np.eye(3)}
    if d0 is None or len(k0) < 30:
        continue
    for k in range(u, v):
        if k == key:
            continue
        kk, dk = feat(k); g = [x for x, y in bf.knnMatch(d0, dk, k=2) if x.distance < .72 * y.distance] if dk is not None and len(dk) > 1 else []
        if len(g) >= 20:
            A, inl = cv2.estimateAffinePartial2D(np.float32([k0[x.queryIdx].pt for x in g]), np.float32([kk[x.trainIdx].pt for x in g]), ransacReprojThreshold=1.5, maxIters=4000, confidence=.999)
            if A is not None and inl.sum() >= 20:
                L[k] = D3(A)
    if len(L) < .9 * (v - u):
        continue
    base = np.eye(3) if key == a.ref else np.median([np.linalg.inv(L[k]) @ D3(P[k]) for k in L if k not in bad], axis=0)
    for k in range(u, v):
        if k in L:
            P[k] = (L[k] @ base)[:2]
        else:
            P[k] = P[k - 1] if k > u else P[k]
pts = np.einsum("kij,pj->kpi", P, c); off = np.abs(pts - c[None, :, :2]).max((1, 2))
def corners_still():
    """second opinion from the picture itself: do the four corners stand still? (a plain table gives false movement)"""
    w = np.outer(np.hanning(H // 3), np.hanning(W // 4)).astype(np.float32); z = np.float32(G[a.ref])
    for k in sorted({0, a.n // 4, a.n // 2, 3 * a.n // 4, a.n - 1} - {a.ref}):
        v = []
        for y, x in ((0, 0), (0, W - W // 4), (H - H // 3, 0), (H - H // 3, W - W // 4)):
            p, q = z[y:y + H // 3, x:x + W // 4], np.float32(G[k])[y:y + H // 3, x:x + W // 4]
            if p.std() > 12:
                (dx, dy), c_ = cv2.phaseCorrelate(p - p.mean(), q - q.mean(), w[:p.shape[0], :p.shape[1]])
                if c_ > .35: v.append(np.hypot(dx, dy))
        if len(v) < 2 or np.max(v) > .35: return False
    return True


if off.max() < 2.0 or corners_still():
    P[:] = [[1, 0, 0], [0, 1, 0]]; kind = "still camera"
else:
    kind = "moving camera, max shift %.0f px, zoom %.3f..%.3f" % (off.max(), np.hypot(P[:, 0, 0], P[:, 1, 0]).min(), np.hypot(P[:, 0, 0], P[:, 1, 0]).max())
    if a.smooth:                                        # each shot by itself, so a cut stays a cut
        h = 3 * a.smooth; w = np.exp(-.5 * (np.arange(-h, h + 1) / a.smooth) ** 2); w /= w.sum()
        for u, v in zip([0] + jump, jump + [a.n]):
            Q = np.pad(P[u:v], ((h, h), (0, 0), (0, 0)), mode="edge") if v - u < 2 * h + 2 else np.pad(P[u:v], ((h, h), (0, 0), (0, 0)), mode="reflect", reflect_type="odd")
            X = np.array([(Q[j:j + 2 * h + 1] * w[:, None, None]).sum(0) for j in range(v - u)]); res = np.abs(np.einsum("kij,pj->kpi", X, c) - pts[u:v]); res = np.percentile(res.max((1, 2)), 90)
            if res < 2.5:                               # handheld shake must stay, only measuring noise goes
                P[u:v] = X
            else:
                print(f"frames {u}-{v - 1} kept unsmoothed (smoothing would move things {res:.1f} px)")
json.dump(dict(video=os.path.abspath(a.video), start=a.start, n=a.n, ref=a.ref, M={k: P[k].tolist() for k in range(a.n)}), open(a.out, "w"))
print("TRACK", kind, "| frames without enough points:", bad or "none")
if jump:
    print("CUT inside the span at scene frames", jump, "-> same room (a punch-in or a jump cut): keep ONE scene, the track carries the zoom; test both frames at the cut. Another place: split the scene there")
