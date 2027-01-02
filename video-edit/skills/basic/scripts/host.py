"""
What differs between a Mac and a PC, in one place: where ffmpeg with captions is, where the
person's fonts are, how a path is written inside an ffmpeg filter, which program finds faces.

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "basic" / "scripts"))
    from host import FFMPEG, subtitles, look_cmd

  python3 host.py            prints what it found on this computer
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAC, WIN = sys.platform == "darwin", sys.platform == "win32"

# Homebrew keeps the ffmpeg that has libass apart; everywhere else the plain one has it
FFMPEG = next((p for p in ("/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg", "/usr/local/opt/ffmpeg-full/bin/ffmpeg")
               if os.path.exists(p)), "ffmpeg")


def font_dirs():
    """Folders with fonts, the person's own first."""
    if MAC:
        d = [Path.home() / "Library/Fonts", "/Library/Fonts", "/System/Library/Fonts"]
    elif WIN:
        d = [Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / "Microsoft/Windows/Fonts",
             Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"]
    else:
        d = [Path.home() / ".local/share/fonts", Path.home() / ".fonts", "/usr/share/fonts"]
    return [Path(x) for x in d]


def in_filter(path):
    """A file path as the value of an ffmpeg filter option: C:\\a b\\x.ass has a colon and backslashes,
    which mean something else there."""
    p = str(path).replace("\\", "/") if WIN else str(path).replace("\\", "\\\\")
    p = p.replace(":", "\\:").replace("'", "\\'")
    return "'" + p.replace("'", "'\\''") + "'"


def subtitles(ass, fontsdir=None):
    """The filter that burns an .ass file, with the person's fonts."""
    d = Path(fontsdir) if fontsdir else font_dirs()[0]
    return f"subtitles={in_filter(ass)}" + (f":fontsdir={in_filter(d)}" if d.is_dir() else "")


def fix_cv2():
    """On Windows cv2.imread / imwrite fail, without an error, on a path with a letter like č or ć
    (C:\\Users\\Anić). Call once; after it they work with any path."""
    if not WIN:
        return
    import cv2
    import numpy as np

    def imread(path, flags=cv2.IMREAD_COLOR):
        try:
            return cv2.imdecode(np.fromfile(str(path), np.uint8), flags)
        except (OSError, cv2.error):
            return None

    def imwrite(path, img, params=()):
        ok, buf = cv2.imencode(os.path.splitext(str(path))[1], img, list(params))
        if ok:
            buf.tofile(str(path))
        return ok
    cv2.imread, cv2.imwrite = imread, imwrite


def look_cmd(swift, binary, mode):
    """The command that finds faces and hands: Apple Vision on a Mac (compiled on first use),
    look.py elsewhere. Both print the same lines. LOOK=python tries look.py on a Mac."""
    swift, binary = Path(swift), Path(binary)
    if MAC and os.environ.get("LOOK") != "python" and shutil.which("swiftc"):
        if not binary.exists() or binary.stat().st_mtime < swift.stat().st_mtime:
            binary.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["swiftc", "-O", str(swift), "-o", str(binary)], check=True)
        return [str(binary)]
    return [sys.executable, str(HERE / "look.py"), mode]


if __name__ == "__main__":
    print("ffmpeg:", shutil.which(FFMPEG) or FFMPEG)
    print("fonts: ", *[d for d in font_dirs() if d.is_dir()], sep="\n  ")
