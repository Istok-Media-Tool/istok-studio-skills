#!/usr/bin/env python3
"""
A small real edit from start to finish, to see that the video skills work on this computer: cut, zoom,
captions moved off a face, burn, B-roll-free final render, music stretch, hands and faces.

  python3 tests/edit_test.py [--work DIR]

GitHub runs it on a real Windows after install_windows.ps1 (.github/workflows/windows.yml). On a Mac,
LOOK=python VENC=x264 takes the same way as a PC. The folder has a space and č in its name on purpose.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import numpy as np

SK = Path(__file__).resolve().parents[1] / "video-edit" / "skills"
for s in ("basic", "music"):
    sys.path.insert(0, str(SK / s / "scripts"))
import host
import cv2
host.fix_cv2()
FACE = "https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/astronaut.png"  # NASA, public domain
ok = True


def check(name, good, note=""):
    global ok
    ok &= bool(good)
    print(("OK      " if good else "FAILED  ") + name + (f"  ({note})" if note else ""), flush=True)


def run(*cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, **kw)
    if r.returncode:
        print(f"  exit {r.returncode}: {' '.join(str(c) for c in cmd)[:200]}\n{(r.stdout + r.stderr)[-2500:]}", flush=True)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=tempfile.mkdtemp(prefix="istok_"))
    d = Path(ap.parse_args().work) / "Ana Anić proba"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    os.chdir(d)
    py = sys.executable

    # a speaker: a real face in a 9:16 frame, 10 s, with a tone as the voice
    Path("face.png").write_bytes(urllib.request.urlopen(FACE, timeout=60).read())
    img = cv2.imread(str(d / "face.png"))
    check("picture opens from a folder with č in its name", img is not None)
    fr = np.full((1920, 1080, 3), 90, np.uint8)
    fr[300:1380] = cv2.resize(img, (1080, 1080))
    check("picture is written to that folder", cv2.imwrite(str(d / "frame.png"), fr) and (d / "frame.png").exists())
    run("ffmpeg", "-y", "-loop", "1", "-framerate", "25", "-i", "frame.png", "-f", "lavfi", "-i", "sine=220:r=48000", "-t", "10",
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "raw.mp4")

    # cut, with the command as it is written in the skills
    Path("cuts.txt").write_text("1.0\t4.0\n6.0\t9.0\n", encoding="utf-8")
    r = run(shutil.which("bash"), (SK / "basic/scripts/cut_and_concat.sh").as_posix(), "raw.mp4", "cuts.txt", "cut.mp4", "build")
    n = run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", "cut.mp4").stdout.strip()
    check("cut_and_concat.sh", r.returncode == 0 and n.strip(",") == "173", f"{n} frames, 173 expected")
    check("zoom's cut_and_concat.sh", run(shutil.which("bash"), (SK / "zoom/scripts/cut_and_concat.sh").as_posix(), "raw.mp4", "cuts.txt", "cut2.mp4").returncode == 0)

    # faces and hands
    shutil.copy("frame.png", "a b.png")
    out = subprocess.run([*host.look_cmd(SK / "subtitle/scripts/vision_look.swift", Path.home() / ".cache/claude-skills/vision_look", "boxes"), str(d / "a b.png")],
                         capture_output=True, encoding="utf-8")
    face = out.stdout[len(str(d / "a b.png")):].split()
    check("the face is found", face[:1] == ["F"] and 380 < int(face[1]) + int(face[3]) / 2 < 560, " ".join(face[:5]))
    check("hands are looked for", "hands are not checked" not in out.stderr, out.stderr.strip()[-200:] if "not checked" in out.stderr else "")
    r = run(py, SK / "illustrated-story/scripts/track_anchors.py", "cut.mp4", "track.json", "--every", "20")
    check("track_anchors.py", r.returncode == 0 and all(p["face"] for p in json.load(open("track.json"))["pts"]), r.stdout.strip())

    # the whole render from a plan: zoom, captions off the face, burn, contact sheet
    style = "Style: Default,Inter ExtraBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,4,0,8,60,60,600,1"
    texts = ["Ovo je čista proba", "i radi na PC-u", "žuta šolja", "na kraju"]
    ev = "".join(f"Dialogue: 0,0:00:{i * 1.76 + .1:05.2f},0:00:{i * 1.76 + 1.6:05.2f},Default,,0,0,0,,{t}\n" for i, t in enumerate(texts))
    Path("captions.ass").write_text("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, "
        "PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        f"Alignment, MarginL, MarginR, MarginV, Encoding\n{style}\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n{ev}", encoding="utf-8")
    sent = [" ".join(texts[:2]), " ".join(texts[2:])]
    words = [[w, round(k * 3.52 + .2 + j * .4, 2), round(k * 3.52 + .5 + j * .4, 2)] for k, s in enumerate(sent) for j, w in enumerate(s.split())]
    Path("words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    Path("pos.json").write_text("[[470, 330], [470, 330]]")
    Path("project.json").write_text(json.dumps({"source": str(d / "raw.mp4"), "cuts": "cuts.txt", "positions": "pos.json", "ass": "captions.ass",
                                                "words": "words.json", "durations": [3.52, 3.52], "alternate": True}), encoding="utf-8")
    Path("reply.txt").write_text('PLAN_JSON: [{"s":0,"m":{"2":1}},{"s":0,"m":{}}]\nSENTENCES_JSON: ' + json.dumps(sent, ensure_ascii=False) + "\n", encoding="utf-8")
    r = run(py, SK / "plan-editor/scripts/render_from_plan.py", "project.json", "reply.txt", "work", "final.mp4")
    check("render_from_plan.py", r.returncode == 0 and Path("final.mp4").exists() and Path("work/sheet.jpg").exists())
    moved = json.load(open("work/caption_pos_auto.json")) if Path("work/caption_pos_auto.json").exists() else {}
    ass = Path("work/captions.ass")
    if ass.exists() and Path("final.mp4").exists():
        mv = {l.split(",", 9)[7] for l in ass.read_text(encoding="utf-8").splitlines() if l.startswith("Dialogue")}
        check("captions were moved off the face", moved or mv != {"0"}, f"{len(moved)} moved, heights {sorted(mv)}")
        again = run(py, SK / "subtitle/scripts/check_caption_overlap.py", ass, "work/zoom.mp4")
        check("no caption covers a face", again.returncode == 0)
        a, b = (np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", f, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                                             capture_output=True).stdout, np.uint8).astype(int) for f in ("work/zoom.mp4", "final.mp4"))
        px = int((abs(a - b) > 60).sum())
        check("captions are in the picture", px > 2000, f"{px} pixels")
        log = subprocess.run([host.FFMPEG, "-v", "verbose", "-f", "lavfi", "-i", "color=s=1080x1920:d=1", "-vf", host.subtitles(ass), "-f", "null", "-"],
                             capture_output=True, encoding="utf-8", errors="replace").stderr
        fonts = [l.split("->", 1)[1].strip() for l in log.splitlines() if "fontselect" in l and "->" in l]
        check("in the font Inter", fonts and all("Inter" in f for f in fonts), "; ".join(fonts)[:200])
        r = run(py, SK / "subtitle/scripts/check_safe_zone.py", ass)
        check("check_safe_zone.py", "screens checked" in r.stdout, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "")

    # music: a beat, its map, and a stretch with Rubber Band
    t = np.arange(48000 * 16) / 48000
    beat = np.sin(2 * np.pi * 60 * t) * np.exp(-((t * 2) % 1) * 8)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-ac", "2", "beat.wav"], input=beat.astype("<f4").tobytes(), check=True)
    r = run(py, SK / "music/scripts/track_map.py", "beat.wav", "--out", "map.json")
    check("track_map.py", r.returncode == 0)
    import arrange_music
    x = arrange_music.load_stereo("beat.wav")
    y = arrange_music.stretch(x, 1.1)
    check("Rubber Band", abs(len(y) / len(x) - 1.1) < .01, f"{len(y) / len(x):.3f}")

    print("\nEverything works." if ok else "\nSomething failed.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
