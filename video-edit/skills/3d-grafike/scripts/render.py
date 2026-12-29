#!/usr/bin/env python3
"""Render a scene file to transparent layers (outside Blender; resumable, several jobs queue behind one lock).

  python3 render.py scene.py out/scene --check                 errors, boxes and feet of 30 moments in seconds, no rendering: do this first
  python3 render.py scene.py out/scene --preview 10,20,30 --over video.mp4 --start 1620     quick shaded forms over the real shot (no wool, no shadows, no queue)
  python3 render.py scene.py out/scene --test 10,60,120        a few frames on grey -> out/scene/test.jpg
  python3 render.py scene.py out/scene [--track track.json]    the whole scene, frames 0..N-1
The scene file defines  N = number of frames  and  build() -> (stage, frame)  where frame(k) returns
{"back": [...], "front": [...]} : which objects are visible in which layer (see examples/)."""
import argparse, glob, json, os, re, shutil, subprocess as sp, sys, tempfile, time
import os; os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def blender():
    for p in (os.environ.get("BLENDER"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender",
              r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe", r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"):
        if p and os.path.exists(p):
            return p
    sys.exit("Blender nije nadjen / Blender not found: run scripts/check_setup.py")


class Lock:
    """one Blender at a time: two of them on one GPU are slower than one after another and can run out of graphics memory"""
    def __enter__(s):
        s.f = open(os.environ.get("BLENDER_LOCK") or os.path.join(tempfile.gettempdir(), "3d-grafike.lock"), "a")
        try:
            import fcntl
            fcntl.flock(s.f, fcntl.LOCK_EX)
        except ImportError:
            pass
    def __exit__(s, *a):
        s.f.close()


def run(scene, out, frames, chunk=40, track=None, spp=None, scale=1, force=False):
    os.makedirs(out, exist_ok=True)
    base = dict(scene=os.path.abspath(scene), out=os.path.abspath(out), frames=frames, max=chunk, track=track and os.path.abspath(track), spp=spp, scale=scale)
    t0 = time.time(); oom = 0
    if force:                                      # forget the old frames ONCE; if Blender itself were forced, every chunk would start from the beginning again
        for k in frames:
            for p in glob.glob(f"{glob.escape(out)}/{k:05d}.ok") + glob.glob(f"{glob.escape(out)}/{k:05d}_*.png"):      # the pictures too: a frame may have become empty
                os.remove(p)
    while True:
        with Lock():
            r = sp.run([blender(), "-b", "--factory-startup", "-P", os.path.join(HERE, "lib", "runner.py"), "--", json.dumps(base)], capture_output=True, text=True)
        o = r.stdout + r.stderr
        done = sum(os.path.exists(f"{out}/{k:05d}.ok") for k in frames)
        print(f"{done}/{len(frames)} frames, {time.time() - t0:.0f} s", flush=True)
        if re.search(r"(?i)insufficient memory|out ?of ?memory|command buffer not completed", o) and oom < 4:
            oom += 1; print(f"the graphics card ran out of memory (another program is using it): waiting 20 s, try {oom} of 4", flush=True); time.sleep(20); continue
        if "SCENE_ERROR" in o or ("MORE" not in o and "DONE" not in o):
            print(re.sub(r"(?m)^(Fra:|Saved:|Time:|Blender |Read prefs).*\n?", "", o)[-3500:])
            sys.exit(1)
        if "DONE" in o:
            return


def check(scene, frames, track=None, say=1):
    """builds the scene and calls frame() without rendering: no queue, no graphics card; finds errors in seconds"""
    base = dict(scene=os.path.abspath(scene), out=tempfile.gettempdir(), frames=frames, max=10 ** 6, track=track and os.path.abspath(track), force=True, check=True, say=say)
    r = sp.run([blender(), "-b", "--factory-startup", "-P", os.path.join(HERE, "lib", "runner.py"), "--", json.dumps(base)], capture_output=True, text=True); o = r.stdout + r.stderr
    print("\n".join(l for l in o.split("\n") if l.strip() and not re.match(r"Blender |Read|Info|Warning|Fra:|Saved|Time:|DONE|MORE|Color|\d\d:\d\d", l)) if "SCENE_ERROR" not in o else o[-3000:]); return "SCENE_ERROR" not in o and "DONE" in o


def preview(scene, frames, dst, track=None, over=None, start=0, w=960, crop=None):
    """shaded forms without wool and shadows, drawn by the processor over the real video: seconds instead of minutes, no queue"""
    from lib.vid import one, info
    with tempfile.TemporaryDirectory() as d:
        base = dict(scene=os.path.abspath(scene), out=d, frames=frames, max=10 ** 6, track=track and os.path.abspath(track), force=True, preview=True)
        r = sp.run([blender(), "-b", "--factory-startup", "-P", os.path.join(HERE, "lib", "runner.py"), "--", json.dumps(base)], capture_output=True, text=True); o = r.stdout + r.stderr
        if "SCENE_ERROR" in o or "DONE" not in o:
            print(o[-3000:]); return False
        T = []
        for k in frames:
            z = np.load(f"{d}/{k:05d}.npz"); W, H = map(int, z["size"]); P, C, L = z["P"], z["C"], z["key"]
            im = np.clip(one(over, start + k), 0, 255).astype(np.uint8).copy() if over else np.full((H, W, 3), (140, 150, 156), np.uint8)
            if len(P):
                n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; f = n[:, 1] < 0; P, C, n = P[f], C[f], n[f]
                s = np.clip((n * (L / np.linalg.norm(L))).sum(1), 0, 1) * .8 + .3; c = np.clip(np.clip(C * s[:, None], 0, 1) ** (1 / 2.2) * 255, 0, 255)[:, ::-1]
                q = np.round(np.stack([P[..., 0], -P[..., 2]], -1) * 1600).clip(-10 ** 6, 10 ** 6).astype(np.int32)
                for i in np.argsort(-P[:, :, 1].mean(1)):
                    cv2.fillConvexPoly(im, q[i], c[i].tolist(), shift=4)
            if crop:
                x0, y0, x1, y1 = crop; im = im[max(0, y0):y1, max(0, x0):x1]; W, H = im.shape[1], im.shape[0]
            im = cv2.resize(im, (w, w * im.shape[0] // im.shape[1]) if W >= H else (w // 2, w // 2 * im.shape[0] // im.shape[1]), interpolation=cv2.INTER_AREA); cv2.putText(im, str(k), (14, 34), 0, .9, (255, 255, 255), 2); T.append(im)
    c = 2 if W >= H else 4; T += [np.zeros_like(T[0])] * (-len(T) % c); cv2.imwrite(dst, np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]), [1, 90]); return True


def sheet(out, frames, dst, bg=(140, 150, 156), w=960):
    T = []
    for k in frames:
        im = None
        for l in ("back_noshadow", "back", "front", "front_noshadow", "top"):
            p = cv2.imread(f"{out}/{k:05d}_{l}.png", -1)
            if p is None:
                continue
            if im is None:
                im = np.full(p.shape[:2] + (3,), bg, np.float32)
            a = p[..., 3:].astype(np.float32) / 255
            im = im * (1 - a) + p[..., :3] * a
        T.append((k, im))
    z = next((i.shape for _, i in T if i is not None), (1080, 1920, 3)); T, L = [], T
    for k, im in L:
        im = np.full(z, bg, np.float32) if im is None else im
        im = cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (w, int(w * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.putText(im, str(k), (14, 34), 0, .9, (255, 255, 255), 2)
        T.append(im)
    h = max(t.shape[0] for t in T)
    T += [np.zeros_like(T[0])] * (-len(T) % 2)
    cv2.imwrite(dst, np.vstack([np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)]), [1, 90])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene"); ap.add_argument("out"); ap.add_argument("--test"); ap.add_argument("--check", action="store_true"); ap.add_argument("--preview"); ap.add_argument("--over"); ap.add_argument("--crop", help="x0,y0,x1,y1: only this part of the picture in the preview, larger"); ap.add_argument("--start", type=int, default=0); ap.add_argument("--track"); ap.add_argument("--frames")
    ap.add_argument("--spp", type=int); ap.add_argument("--scale", type=float, default=1); ap.add_argument("--force", action="store_true"); ap.add_argument("--chunk", type=int, default=40)
    a = ap.parse_args()
    m = re.search(r"(?m)^N\s*=\s*([^#\n]+)", open(a.scene).read())
    N = int(eval(m.group(1), {"round": round, "int": int})) if m else sys.exit("the scene file needs a line  N = <number of frames>")
    if a.check:
        ks = sorted({min(N - 1, int(x)) for x in a.test.split(",")}) if a.test else list(range(N))          # every frame: that is how a leap of a hand is found
        ok = check(a.scene, ks, a.track, 1 if a.test else max(1, N // 30)); print("SCENE OK" if ok else "SCENE HAS AN ERROR"); sys.exit(not ok)
    if a.preview:
        ks = [min(N - 1, int(x)) for x in a.preview.split(",")]; os.makedirs(a.out, exist_ok=True); d = os.path.join(a.out, "preview.jpg")
        ok = preview(a.scene, ks, d, a.track, a.over, a.start, crop=a.crop and [int(x) for x in a.crop.split(",")]); print("SHEET " + d if ok else "SCENE HAS AN ERROR"); sys.exit(not ok)
    if a.test:
        ks = [min(N - 1, int(x)) for x in a.test.split(",")]
        d = os.path.join(a.out, "test"); shutil.rmtree(d, ignore_errors=True)
        run(a.scene, d, ks, track=a.track, spp=a.spp, scale=a.scale, force=True)
        sheet(d, ks, os.path.join(a.out, "test.jpg")); print("SHEET", os.path.join(a.out, "test.jpg"))
    else:
        ks = list(range(N))
        if a.frames:
            x, y = map(int, a.frames.split("-")); ks = list(range(x, y + 1))
        run(a.scene, a.out, ks, a.chunk, a.track, a.spp, a.scale, a.force); print("RENDERED", a.out)
