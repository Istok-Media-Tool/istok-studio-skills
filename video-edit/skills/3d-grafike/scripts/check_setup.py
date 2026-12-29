#!/usr/bin/env python3
"""What is missing for 3D graphics on this computer, and the command that installs it.  python3 check_setup.py"""
import os, platform, shutil, subprocess as sp, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
mac = platform.system() == "Darwin"; miss = []


def row(ok, name, fix):
    print(("OK       " if ok else "MISSING  ") + name + ("" if ok else "   ->  " + fix)); ok or miss.append(name)


try:
    import cv2, numpy; row(hasattr(cv2, "SIFT_create"), f"Python packages (OpenCV {cv2.__version__})", "python3 -m pip install --user -U opencv-python numpy")
except ImportError:
    row(False, "Python packages opencv-python, numpy", "python3 -m pip install --user opencv-python numpy"); print("Install them first, then run this again."); sys.exit(1)
import render
try:
    b = render.blender(); v = sp.run([b, "--version"], capture_output=True, text=True).stdout.split("\n")[0]; ma = tuple(int(x) for x in v.split()[1].split(".")[:2])
    row(ma >= (4, 2), v, "update Blender (4.2 or newer): " + ("brew upgrade --cask blender" if mac else "https://www.blender.org/download/"))
    o = sp.run([b, "-b", "--factory-startup", "--python-expr", f"import sys;sys.path.insert(0,{os.path.join(render.HERE, 'lib')!r});import p3d;print('GPU=',p3d.gpu())"], capture_output=True, text=True).stdout
    g = [l for l in o.split("\n") if l.startswith("GPU=")]; print("INFO     rendering on", g[0][5:] if g else "?", "(None = processor only, about 10x slower)")
except SystemExit:
    row(False, "Blender (free)", "brew install --cask blender" if mac else "https://www.blender.org/download/")
row(bool(shutil.which("ffmpeg") and shutil.which("ffprobe")), "ffmpeg", "brew install ffmpeg" if mac else "https://ffmpeg.org/download.html")
row(bool(shutil.which("npx")), "Node.js (npx, for the person's matte)", "brew install node" if mac else "https://nodejs.org")
print("\nREADY" if not miss else "\nMissing: " + ", ".join(miss)); sys.exit(bool(miss))
