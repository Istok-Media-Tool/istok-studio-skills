#!/usr/bin/env python3
"""Put the rendered layers into the video and write a NEW video (same frame count, audio copied).

  python3 comp.py scene.json --test 10,60,120       stills of the finished picture -> test_comp.jpg next to scene.json
  python3 comp.py a.json [b.json ...] --out new.mp4 the whole video with every scene in it
scene.json: {"video": "in.mp4", "start": 1620, "n": 137, "layers": "out/scene", "matte": "mattes/scene", "track": "track.json",
  "clean_edge": true,              the person has a light rim of old wall in front of a dark figure: give the soft edge the person's own colour
  "matte_shrink": 1,               the matte itself is too wide: make it 1-2 pixels smaller (look at the fingers after it)
  "surface_edge": [[x,y],[x,y]],   back layer is visible only above this line (the far edge of the table), ref-frame pixels
  "in_front": ["mask.png"],        white = real things that stay in front of every layer, ref-frame pixels
  "face": [x0,y0,x1,y1],           the person's face in the reference frame, for the check in qa.py
  "text": "label/frames",          folder of transparent PNGs, one per scene frame in name order (HyperFrames --format png-sequence), on top; follows the
                                   camera unless "text_fixed": true
  "shadow_on": [[x,y],...],        shadows only inside this polygon (a table top, not the wall behind it)
  "grade": {"sat": .9, "gain": [.97,.98,.99], "blur": .6, "grain": 2, "shadow": 1}}
Order: video < back < person < front < in_front.  Paths are relative to scene.json."""
import argparse, json, os, subprocess as sp, sys
import os; os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from vid import Reader, Codec, info, encoder, one, need_constant
rng = np.random.default_rng(1)


class Scene:
    def __init__(s, f):
        d = os.path.dirname(os.path.abspath(f)); s.c = c = json.load(open(f)); s.f = f
        P = lambda p: p and (p if os.path.isabs(p) else os.path.join(d, p))
        s.video, s.start, s.n, s.dir, s.mat = P(c["video"]), int(c["start"]), int(c["n"]), P(c["layers"]), P(c.get("matte"))
        s.M = json.load(open(P(c["track"])))["M"] if c.get("track") else {}
        s.i = info(s.video); s.W, s.H = s.i["width"], s.i["height"]
        s.g = dict(sat=.9, gain=[.97, .98, .99], blur=.6, grain=2, shadow=1); s.g.update(c.get("grade", {}))
        s.front = [cv2.imread(P(p), 0).astype(np.float32) / 255 for p in c.get("in_front", [])]
        miss = [k for k in range(s.n) if not os.path.exists(f"{s.dir}/{k:05d}.ok")]
        t = P(c["text"]) if c.get("text") else None
        s.text = sorted(os.path.join(t, f) for f in os.listdir(t) if f.lower().endswith(".png") and not f.startswith("._")) if t else []
        if t and not s.text:
            sys.exit(f"{f}: no PNG files in {t}")
        s.missing = miss; s.testdir = os.path.join(s.dir, "test")

    def m(s, k):
        return np.float32(s.M.get(str(k), [[1, 0, 0], [0, 1, 0]]))

    def poly(s, k, pts):
        q = np.zeros((s.H, s.W), np.float32); cv2.fillPoly(q, [np.int32(np.float32(pts) @ s.m(k)[:, :2].T + s.m(k)[:, 2])], 1.); return cv2.GaussianBlur(q, (0, 0), 1.5)

    def above(s, k):
        (x0, y0), (x1, y1) = np.float32(s.c["surface_edge"]) @ s.m(k)[:, :2].T + s.m(k)[:, 2]
        X = np.arange(s.W, dtype=np.float32)[None]; Y = np.arange(s.H, dtype=np.float32)[:, None]
        return np.clip((y0 + (X - x0) * (y1 - y0) / (x1 - x0) - Y) / 2.4 + .5, 0, 1)

    def layer(s, k, name):
        d = s.dir if os.path.exists(f"{s.dir}/{k:05d}.ok") or not os.path.exists(f"{s.testdir}/{k:05d}.ok") else s.testdir      # stills of render.py --test are good enough for --test
        p = f"{d}/{k:05d}_{name}.png"; im = cv2.imread(p, -1) if os.path.exists(p) else None
        if im is None:
            return None
        if im.shape[:2] != (s.H, s.W):
            im = cv2.resize(im, (s.W, s.H), interpolation=cv2.INTER_LINEAR)
        al = im[..., 3]; r, c = np.flatnonzero(al.max(1)), np.flatnonzero(al.max(0))
        if not len(r):
            return None
        y0, y1, x0, x1 = r[0], r[-1] + 1, c[0], c[-1] + 1; p = im[y0:y1, x0:x1].astype(np.float32); a = p[..., 3:] / 255; h, w = a.shape[:2]
        # soft shadows are cut by the render box: feather them there
        e1 = lambda n, lo, hi: np.minimum(np.arange(n) + 1. if lo else np.full(n, 999.), n - np.arange(n) if hi else np.full(n, 999.))
        e = np.clip(np.minimum(e1(w, x0 > 1, x1 < s.W - 1)[None], e1(h, y0 > 1, y1 < s.H - 1)[:, None]) / 34, 0, 1).astype(np.float32); e = (e * e * (3 - 2 * e))[..., None]
        dark = np.clip((22 - p[..., :3].max(2, keepdims=True)) / 10, 0, 1) * np.clip((1. - a) / .12, 0, 1)      # soft limit: a dense shadow core stays shadow, opaque dark things (eyes) stay untouched
        keep = np.ones((h, w, 1), np.float32)
        if s.c.get("shadow_on"):
            keep = s.poly(k, s.c["shadow_on"])[y0:y1, x0:x1, None]
        a = a * (1 - dark * (1 - e * keep * s.g["shadow"]))
        gy = p[..., :3].mean(2, keepdims=True); col = (gy + (p[..., :3] - gy) * s.g["sat"]) * np.float32(s.g["gain"])
        o = np.zeros((s.H, s.W, 4), np.float32); o[y0:y1, x0:x1] = np.dstack([col * a, a])
        if s.g["blur"]:
            o = cv2.GaussianBlur(o, (0, 0), s.g["blur"])
        if s.g["grain"]:
            o[y0:y1, x0:x1, :3] += cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), .8)[..., None] * s.g["grain"] * o[y0:y1, x0:x1, 3:]
        return o

    def clean_edge(s, x, m, B, ab):
        """the soft edge of the person still holds the colour of the old wall (a light rim in front of a dark figure): put the person's own colour there"""
        cov = 1 - np.prod([1 - L[..., 3] for L in B if L is not None], 0); band = (m > .02) & (m < .98) & (cov > .02)
        if not band.any():
            return 0.
        r, c = np.flatnonzero(band.any(1)), np.flatnonzero(band.any(0)); q = slice(max(0, r[0] - 24), r[-1] + 25), slice(max(0, c[0] - 24), c[-1] + 25)
        w = cv2.erode((m[q] > .97).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); num, den = 0., 0.
        for sg, g in ((2.5, 1.), (8., .02)):                              # the nearest clean colour of the person counts most
            num = num + g * cv2.GaussianBlur(x[q].astype(np.float32) * w[..., None], (0, 0), sg); den = den + g * cv2.GaussianBlur(w, (0, 0), sg)
        F = num / np.maximum(den, 1e-5)[..., None]; ok = np.clip(den / 1e-3, 0, 1) * band[q]
        o = np.zeros_like(x, np.float32); a = ab[q] if isinstance(ab, np.ndarray) else ab; o[q] = ((F - x[q]) * (cov[q] * m[q] * a * ok)[..., None]); return o

    def frame(s, k, x):
        over = lambda b, L, m=None: b if L is None else b * (1 - L[..., 3:] * (1 if m is None else m[..., None])) + L[..., :3] * (1 if m is None else m[..., None])
        mt = cv2.imread(f"{s.mat}/{k:05d}.png", 0) if s.mat else None
        mt = 1 - mt.astype(np.float32) / 255 if mt is not None else np.ones((s.H, s.W), np.float32)
        ab = s.above(k) if s.c.get("surface_edge") else 1.
        y = x
        B = [s.layer(k, "back_noshadow"), s.layer(k, "back")]
        if s.mat and s.c.get("matte_shrink"):                          # a matte that carries a rim of wall: make it n pixels smaller
            q = max(1, round(s.c["matte_shrink"])); mt = cv2.GaussianBlur(cv2.dilate(mt, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * q + 1,) * 2)), (0, 0), .8)
        for L in B:
            y = over(y, L, mt * ab)
        if s.mat and s.c.get("clean_edge") and any(L is not None for L in B):
            y = y + s.clean_edge(x, 1 - mt, B, ab)
        F = [s.layer(k, "front"), s.layer(k, "front_noshadow")]
        if any(f is not None for f in F):
            z = y
            for f in F:
                z = over(z, f)
            for q in s.front:
                q = cv2.warpAffine(q, s.m(k), (s.W, s.H))[..., None]; z = z * (1 - q) + y * q
            y = z
        if k < len(s.text):
            p = cv2.imread(s.text[k], -1)
            if p is not None and p.ndim == 3 and p.shape[2] == 4:
                p = p.astype(np.float32); p[..., 3] /= 255; p[..., :3] *= p[..., 3:]
                if p.shape[:2] != (s.H, s.W): p = cv2.resize(p, (s.W, s.H), interpolation=cv2.INTER_AREA)
                if s.M and not s.c.get("text_fixed"): p = cv2.warpAffine(p, s.m(k), (s.W, s.H), flags=cv2.INTER_CUBIC)
                y = over(y, p)
        return np.clip(y, 0, 255)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="+"); ap.add_argument("--test"); ap.add_argument("--out"); ap.add_argument("--q", type=int, default=75)
    a = ap.parse_args(); S = [Scene(f) for f in a.scenes]
    if a.test:
        s = S[0]; T = []
        for k in map(int, a.test.split(",")):
            x = s.frame(k, one(s.video, s.start + k)).astype(np.uint8); x = cv2.resize(x, (960, 960 * s.H // s.W), interpolation=cv2.INTER_AREA); cv2.putText(x, str(k), (14, 34), 0, .9, (255, 255, 255), 2); T.append(x)
        T += [np.zeros_like(T[0])] * (-len(T) % 2); d = os.path.join(os.path.dirname(os.path.abspath(a.scenes[0])), "test_comp.jpg")
        cv2.imwrite(d, np.vstack([np.hstack(T[j:j + 2]) for j in range(0, len(T), 2)]), [1, 90]); print("SHEET", d); sys.exit()
    if not a.out:
        sys.exit("--out new.mp4 or --test k,k")
    v = S[0].video; i = S[0].i
    need_constant(v, i)
    if any(s.video != v for s in S):
        sys.exit("all scenes must use the same video")
    if os.path.abspath(a.out) == os.path.abspath(v) or os.path.exists(a.out):
        sys.exit("refusing to overwrite " + a.out)
    for s in S:
        if s.missing:
            sys.exit(f"{s.f}: {len(s.missing)} frames not rendered yet (first {s.missing[0]}): run render.py")
    w = sp.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{i['width']}x{i['height']}", "-r", i["rate"], "-i", "-", "-i", v, "-map", "0:v", "-map", "1:a?", "-map_metadata", "1",
                  *encoder(a.q), "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-c:a", "copy", "-movflags", "+faststart", a.out + ".part.mp4"], stdin=sp.PIPE)
    r = Reader(v, 0, i); n = c = 0
    while True:
        b = r.raw()
        if b is None:
            break
        L = [s for s in S if s.start <= n < s.start + s.n]
        if L:
            x = r.bgr(b)
            for s in L:
                x = s.frame(n - s.start, x)
            b = r.yuv(x); c += 1
        w.stdin.write(b); n += 1
    w.stdin.close()
    if w.wait() or n != i["n"]:
        sys.exit(f"failed: {n} of {i['n']} frames")
    if i["late"] > .001:                       # the original picture starts a little after its sound: keep exactly that, without encoding again
        p = a.out + ".late.mp4"
        if sp.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-itsoffset", f"{i['late']:.6f}", "-i", a.out + ".part.mp4", "-i", v, "-map", "0:v", "-map", "1:a?", "-map_metadata", "1", "-c", "copy", "-movflags", "+faststart", p]).returncode:
            sys.exit("failed while putting the sound back")
        os.replace(p, a.out + ".part.mp4")
    os.replace(a.out + ".part.mp4", a.out); print("VIDEO", a.out, n, "frames,", c, "with graphics")
