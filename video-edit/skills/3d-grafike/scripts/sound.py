#!/usr/bin/env python3
"""Add small sounds on exact moments. The picture is copied bit by bit, the voice stays as it is, a NEW file is written.

  python3 sound.py in.mp4 out.mp4 step@64.80 step@65.32 chirp.wav@70.1:-20
Each sound = file or built-in name @ second of the video [: loudness in dB against the loudest moment of the voice, default -20].
Built-in, free: step (small foot on wood), tap (something is put down), pop (something springs up), page (paper), rattle (small wheels, 1 s),
clink (a coin, a glass).
--walk 64.3,66.1,3.7   steps from second to second, so many per second (3.7 for a grown-up; the times are w.t0 and w.t1 of the Walk + scene start)."""
import argparse, os, subprocess as sp, sys
import numpy as np
SR = 48000; rng = np.random.default_rng(5)


def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)


def low(x, f):
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (q / f) ** 2), len(x))


def builtin(name, k):
    r = np.random.default_rng(k + 11); t = np.arange(int(SR * 1.0)) / SR; n = len(t)
    if name in ("step", "tap"):
        f = (190 if name == "step" else 260) * r.uniform(.93, 1.07)
        x = sum(a * np.sin(2 * np.pi * f * m * t) * env(n, .0015, d) for m, a, d in ((1, 1, .035), (2.7, .45, .018), (5.1, .2, .009))) + .5 * low(r.normal(0, 1, n), 2600) * env(n, .001, .012)
    elif name == "pop":
        x = np.sin(2 * np.pi * np.cumsum(260 + 520 * np.minimum(1, t / .09)) / SR) * env(n, .004, .05)
    elif name == "page":
        x = (lambda w: w - low(w, 1400))(low(r.normal(0, 1, n), 6500)) * np.exp(-((t - .13) / .08) ** 2)
    elif name == "clink":
        x = sum(a * np.sin(2 * np.pi * f * r.uniform(.99, 1.01) * t) * env(n, .001, d) for f, a, d in ((3150, 1, .11), (4710, .6, .07), (6930, .4, .04), (8800, .2, .025))) + .25 * low(r.normal(0, 1, n), 7000) * env(n, .0008, .004)
    elif name == "rattle":
        x = low(r.normal(0, 1, n), 700) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.sin(np.pi * np.clip(t, 0, 1)) ** .5
    else:
        sys.exit(f"no sound file and no built-in sound called {name}")
    return np.stack([x, x], 1)


def load(f):
    b = sp.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], stdout=sp.PIPE, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).astype(np.float64)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("sounds", nargs="*"); ap.add_argument("--walk", action="append", default=[])
    a = ap.parse_intermixed_args(); L = list(a.sounds)
    if os.path.exists(a.out): sys.exit("refusing to overwrite " + a.out)
    for w in a.walk:
        x, y, f = map(float, w.split(",")); L += [f"step@{t:.3f}:-24" for t in np.arange(x, y, 1 / f)]
    has = sp.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_name", "-of", "csv=p=0", a.video], stdout=sp.PIPE, text=True).stdout.strip()
    dur = float(sp.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video]))
    v = load(a.video) if has else np.zeros((int(dur * SR), 2)); pk = np.percentile(np.abs(v), 99.9) if has else .3; pk = max(pk, .05); y = v.copy()
    for k, q in enumerate(L):
        nm, at = q.rsplit("@", 1); at, _, db = at.partition(":"); x = load(nm) if os.path.exists(nm) else builtin(nm, k)
        x = x / max(1e-9, np.abs(x).max()) * pk * 10 ** (float(db or -20) / 20); i = int(float(at) * SR); m = min(len(x), len(y) - i)
        if i < 0 or m <= 0: sys.exit(f"{q}: outside the video")
        y[i:i + m] += x[:m]
    top = np.abs(y).max()
    if top > .99: y = np.where(np.abs(y) > .9, np.sign(y) * (.9 + .09 * np.tanh((np.abs(y) - .9) / .09)), y)
    p = sp.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", a.video, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "0", "-movflags", "+faststart", a.out], input=y.astype(np.float32).tobytes())
    print("VIDEO" if not p.returncode else "FAILED", a.out, len(L), "sounds"); sys.exit(p.returncode)
