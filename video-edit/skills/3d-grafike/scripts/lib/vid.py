"""frame-exact video in and out (bt709 yuv420p), any size, ffmpeg pipes"""
import json, shutil, subprocess as sp
import os; os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np


def info(f):
    j = json.loads(sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
        "stream=r_frame_rate,nb_read_packets,pix_fmt,width,height,color_space,color_transfer,start_time:format=start_time:stream_side_data=rotation", "-of", "json", f]))
    F, j = j["format"], j["streams"][0]
    num = lambda q: float(q) if q not in (None, "N/A") else 0.
    j["late"] = max(0., num(j.get("start_time")) - num(F.get("start_time")))          # many cameras and editors start the picture a little after the sound
    a, b = j["r_frame_rate"].split("/")
    j["rate"], j["fps"], j["n"] = j["r_frame_rate"], int(a) / int(b), int(j["nb_read_packets"])
    for d in j.get("side_data_list", []):
        if abs(int(d.get("rotation", 0))) in (90, 270):
            j["width"], j["height"] = j["height"], j["width"]
    return j


def times(f):
    """time of every frame in seconds, in the order they are shown"""
    o = sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", f], text=True)
    return sorted(float(l.split(",")[0]) for l in o.splitlines() if l and l[0] in "-0123456789" and "D" not in l.split(",")[1])


def need_constant(f, i):
    """phones record with a changing frame rate: sound and picture would drift apart, so ask for a constant copy first"""
    t = np.array(times(f)); d = np.diff(t)
    if len(d) and np.abs(t - t[0] - np.arange(len(t)) / i["fps"]).max() > 1.5 / i["fps"]:
        r = min((24, 25, 30, 50, 60), key=lambda r: abs(r - 1 / np.median(d)))
        raise SystemExit(f"{f} has a changing frame rate (normal for phones). Make a constant copy and work on that one:\n"
                         f'ffmpeg -i "{f}" -fps_mode cfr -r {r} {" ".join(encoder(85))} -pix_fmt yuv420p -c:a copy constant.mp4')


class Codec:
    def __init__(s, w, h):
        s.W, s.H, s.B = w, h, w * h * 3 // 2

    def bgr(s, buf):
        W, H = s.W, s.H
        a = np.frombuffer(buf, np.uint8)
        y = (a[:W * H].reshape(H, W).astype(np.float32) - 16) * 1.164384
        q = lambda i: cv2.resize(a[i:i + W * H // 4].reshape(H // 2, W // 2), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) - 128
        u, v = q(W * H), q(W * H * 5 // 4)
        return np.clip(np.dstack([y + 2.112402 * u, y - .213249 * u - .532909 * v, y + 1.792741 * v]), 0, 255)

    def yuv(s, b):
        B, G, R = [b[..., i].astype(np.float32) for i in range(3)]
        q = lambda x: np.clip(x + .5, 0, 255).astype(np.uint8)
        h = lambda x: q(cv2.resize(x, (s.W // 2, s.H // 2), interpolation=cv2.INTER_AREA))
        return (q(16 + .182586 * R + .614231 * G + .062007 * B).tobytes() + h(128 - .100644 * R - .338572 * G + .439216 * B).tobytes()
                + h(128 + .439216 * R - .398942 * G - .040274 * B).tobytes())


class Reader(Codec):
    """sequential reader; raw() gives the next yuv buffer, get(n) the frame n (n must rise)"""
    def __init__(s, f, start=0, i=None):
        i = i or info(f)
        Codec.__init__(s, i["width"], i["height"])
        # passthrough: without it ffmpeg repeats or drops a frame after -ss and everything is one frame off
        c = ["ffmpeg", "-nostdin", "-v", "quiet"] + (["-ss", f"{max(0, (start - .5) / i['fps'] + i.get('late', 0)):.6f}"] if start else [])
        s.p = sp.Popen(c + ["-i", f, "-an", "-fps_mode", "passthrough", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], stdout=sp.PIPE, bufsize=s.B * 2)
        s.k, s.last = start - 1, None

    def raw(s):
        b = s.p.stdout.read(s.B)
        if len(b) < s.B:
            return None
        s.k += 1
        return b

    def get(s, n):
        while s.k < n:
            b = s.raw()
            if b is None:
                break
            s.last = b
        return s.bgr(s.last)

    def close(s):
        s.p.kill(); s.p.wait()


def one(f, n):
    r = Reader(f, n); x = r.get(n); r.close()
    return x


def encoder(q=75):
    """Apple VideoToolbox on a Mac, NVENC on NVIDIA, libx264 only where neither works"""
    e = sp.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    def ok(c):
        return sp.run(["ffmpeg", "-v", "quiet", "-f", "lavfi", "-i", "color=s=640x360:d=0.2", *c, "-f", "null", "-"]).returncode == 0
    for name, c in (("h264_videotoolbox", ["-c:v", "h264_videotoolbox", "-q:v", str(q)]), ("h264_nvenc", ["-c:v", "h264_nvenc", "-cq", "18", "-preset", "p6"])):
        if name in e and ok(c):
            return c
    return ["-c:v", "libx264", "-crf", "16", "-preset", "medium"]
