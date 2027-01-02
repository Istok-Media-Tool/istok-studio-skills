#!/usr/bin/env python3
"""
Faces and hands in pictures without Apple Vision, for Windows (and a Mac without swiftc).
Prints exactly what the Swift helpers print, so the scripts that read them don't care:

  look.py boxes [a.png ...]   as vision_look.swift: path [F x y w h]... [H x y w h]...  (pixels; paths also from stdin)
  look.py anchors DIR         as anchors.swift:     name F x y w h | none  [P side px py size conf]...  (0..1)
  look.py faces DIR           as faces.swift:       name x y w h | none  (0..1, the largest face)
  look.py --get               downloads the hand model (8 MB, once)

Faces: YuNet through OpenCV (models/). Hands: Google's MediaPipe (pip install mediapipe).
"""
import hashlib
import math
import os
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

YUNET = Path(__file__).resolve().parent / "models" / "face_detection_yunet_2023mar.onnx"
HAND = Path.home() / ".cache" / "video-edit" / "hand_landmarker.task"
HAND_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
HAND_SHA = "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"


def get_hand_model():
    if HAND.exists() and hashlib.sha256(HAND.read_bytes()).hexdigest() == HAND_SHA:
        return HAND
    with urllib.request.urlopen(HAND_URL, timeout=120) as r:
        data = r.read()
    if hashlib.sha256(data).hexdigest() != HAND_SHA:
        raise RuntimeError("the hand model is not the file that was expected")
    HAND.parent.mkdir(parents=True, exist_ok=True)
    HAND.write_bytes(data)
    return HAND


def read(path):
    """cv2.imread can't open a path with letters like č on Windows"""
    try:
        return cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)
    except (OSError, cv2.error):
        return None


class Faces:
    def __init__(self):
        # the model is read by us for the same reason: the user's folder may have such a letter in it
        self.net = cv2.FaceDetectorYN.create("onnx", np.fromfile(str(YUNET), np.uint8), np.empty(0, np.uint8), (320, 320), 0.7)

    def __call__(self, img):
        """[(x, y, w, h)] in 0..1, widest first"""
        H, W = img.shape[:2]
        k = min(1.0, 960 / max(H, W))
        im = cv2.resize(img, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA) if k < 1 else img
        h, w = im.shape[:2]
        self.net.setInputSize((w, h))
        _, f = self.net.detect(im)
        out = []
        for b in [] if f is None else f:
            # YuNet's box is narrow and starts at the forehead; Apple's is wider and starts at the brows. The
            # scripts measure hair and chin from Apple's, so bring it to that (medians over 40 frames of 3 reels)
            x, y, bw, bh = map(float, b[:4])
            ah, aw = bh / 1.147, bw / 0.833
            out.append(((x + bw / 2 - aw / 2) / w, (y + bh + 0.034 * ah - ah) / h, aw / w, ah / h))
        return sorted(out, key=lambda b: -b[2])


class Hands:
    def __init__(self, n):
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
        self.mp = mp
        self.net = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=get_hand_model().read_bytes()), num_hands=n,
            min_hand_detection_confidence=0.4))

    def __call__(self, img):
        """[(21 points 0..1, side as Apple Vision names it, confidence)]"""
        r = self.net.detect(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))
        return [(np.array([(p.x, p.y) for p in pts]), side[0].category_name[:1], side[0].score)
                for pts, side in zip(r.hand_landmarks, r.handedness)]


def hands_or_none(n):
    try:
        return Hands(n)
    except Exception as e:      # faces still count; say it, so a close-up of hands is looked at by eye
        print(f"look.py: hands are not checked ({type(e).__name__}: {e}) - python3 -m pip install mediapipe", file=sys.stderr)
        return lambda img: []


def boxes(paths):
    faces, hands = Faces(), hands_or_none(4)
    for p in paths:
        img, out = read(p), str(p)
        if img is not None:
            H, W = img.shape[:2]
            for x, y, w, h in faces(img):
                out += f" F {int(x * W)} {int(y * H)} {int(w * W)} {int(h * H)}"
            for pts, _, _ in hands(img):
                (x0, y0), (x1, y1) = pts.min(0), pts.max(0)
                out += f" H {int(x0 * W)} {int(y0 * H)} {int((x1 - x0) * W)} {int((y1 - y0) * H)}"
        print(out)


def folder(d, mode):
    faces = Faces()
    hands = hands_or_none(2) if mode == "anchors" else None
    for p in sorted(Path(d).glob("*.jpg")):
        img = read(p)
        if img is None:
            continue
        H, W = img.shape[:2]
        f = faces(img)
        box = "%.6f %.6f %.6f %.6f" % f[0] if f else "none"
        if mode == "faces":
            print(p.name, box)
            continue
        out = f"{p.name} " + (f"F {box}" if f else "none")
        for pts, side, conf in hands(img):
            cx, cy = pts[[0, 5, 9, 13, 17]].mean(0)
            size = math.hypot(pts[12][0] - pts[0][0], (pts[12][1] - pts[0][1]) * H / W)
            out += f" P {side} {cx:.6f} {cy:.6f} {size:.6f} {conf:.2f}"
        print(out)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a == ["--get"]:
        print(get_hand_model())
    elif a[:1] == ["boxes"]:
        boxes(a[1:] or [l.strip() for l in sys.stdin if l.strip()])
    elif len(a) == 2 and a[0] in ("anchors", "faces"):
        folder(a[1], a[0])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
