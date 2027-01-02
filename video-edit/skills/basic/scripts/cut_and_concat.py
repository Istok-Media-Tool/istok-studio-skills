#!/usr/bin/env python3
r"""
Cut a list of (start,end[,vf]) segments out of a source video and
concatenate them into one final video, in the order given.

This script exists because non-obvious ffmpeg/bash gotchas bit us the
first few times this was done by hand - bake the fixes in so they don't
need rediscovering:

  1. ffmpeg reads stdin by default (for interactive 'q to quit' etc.), even
     when run non-interactively. A `while read ...; done < file` loop that
     calls ffmpeg will have its OWN input lines silently stolen by ffmpeg,
     corrupting which timestamp gets applied to which clip. Fix: every
     ffmpeg call here uses -nostdin AND has no stdin.

  2. A hard cut right at the detected end of speech, combined with ANY
     audio fade-out, audibly eats the last letter/syllable of a sentence.
     Fix: generous trailing padding (default 0.35s) and NO fade-out at all -
     only a tiny (5ms) fade-IN, just enough to prevent a click/pop at the
     start of the clip.

  4. Joining clips with the concat DEMUXER (-c copy) placed each clip by
     its container duration, not its frames. AAC audio is a few ms shorter
     or longer than the video, so joins got 2-frame timestamp holes (a held
     / stray frame at the cut) and audio drifted ~20ms per clip - 0.4s over
     22 clips, which also put close-ups and captions timed from summed
     durations visibly off. Fix: every clip is cut to a WHOLE number of
     frames with its audio padded/trimmed to exactly that length, and the
     clips are joined with the concat FILTER (re-encode), so clip k starts
     exactly at sum(frames before k) / fps. Use frame counts, never
     container durations, for any timing built on this cut.

  3. Stream-copying a cut (-c copy) only snaps to the nearest keyframe, which
     is nowhere near accurate enough for word-level cuts. Fix: re-encode
     every individual clip (h264/aac), THEN concat those with -c copy
     (safe once all clips share the same codec/parameters).

Usage:
  cut_and_concat.sh <source_video> <selections_file> <output.mp4> [workdir]

selections_file: tab-separated per line, in the exact order they should
appear in the final video (seconds, may have decimals):
  start<TAB>end                  - plain cut, no extra video filter
  start<TAB>end<TAB><vf-filter>  - cut with a video filter chain applied
    (e.g. a crop/scale filter for a punch-in zoom - see the "zoom" skill)

Env overrides: PRE_PAD (default 0.15), POST_PAD (default 0.35),
CRF (default 18), FADE_IN (default 0.005), VENC=x264 to skip VideoToolbox

Encoder: venc.py - Apple VideoToolbox on a Mac, libx264 on a PC.

This is the same script for Mac and PC; cut_and_concat.sh only starts it.
"""
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from venc import venc


def ff(*a):
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *map(str, a)], stdin=subprocess.DEVNULL, check=True)


def probe(path, entry):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", entry, "-of", "csv=p=0", str(path)],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True).stdout
    return o.split()[0].split(",")[0]


def main():
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    src, selections, out = sys.argv[1:4]
    work = Path(sys.argv[4] if len(sys.argv) == 5 else tempfile.mkdtemp(prefix="cut_"))
    pre, post = float(os.environ.get("PRE_PAD") or 0.15), float(os.environ.get("POST_PAD") or 0.35)
    fade_in = os.environ.get("FADE_IN") or "0.005"
    codec = [*venc(float(os.environ.get("CRF") or 18)), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]
    (work / "clips").mkdir(parents=True, exist_ok=True)
    fps = Fraction(probe(src, "stream=r_frame_rate"))

    clips = []
    for line in open(selections, encoding="utf-8-sig"):
        p = line.rstrip("\r\n").split("\t")
        if not p[0].strip():
            continue
        s, e, vf = max(0.0, float(p[0]) - pre), float(p[1]) + post, p[2].strip() if len(p) > 2 else ""
        clip = work / "clips" / f"clip_{len(clips) + 1:03d}.mp4"
        # crops not exactly 9:16 give each clip its own SAR, which the concat filter refuses
        vf_args = ["-vf", f"{vf},setsar=1"] if vf not in ("", "-") else []
        n = max(1, round((e - s) * fps))      # whole frames; audio exactly as long as the video (see 4.)
        dur = float(n / fps)
        ff("-ss", f"{s:.6f}", "-i", src, *vf_args, "-frames:v", n,
           "-af", f"afade=t=in:st=0:d={fade_in},apad,atrim=0:{dur},asetpts=PTS-STARTPTS", "-t", dur, *codec, clip)
        clips.append(clip)
        print(f"{clip.name}: {s:.6g} -> {e:.6g}" + (f" (vf: {vf})" if vf_args else ""), file=sys.stderr)
    if not clips:
        sys.exit(f"{selections}: nothing to cut")
    (work / "concat_list.txt").write_text("".join(f"file '{c}'\n" for c in clips), encoding="utf-8")

    # Join with the concat FILTER (see 4.): frame-exact, no holes, no drift.
    inputs, graph = [], ""
    for k, c in enumerate(clips):
        inputs += ["-i", c]
        # AAC adds up to 1024 samples of padding when decoded; trim to the
        # video's exact length or the concat filter holds frames to cover it
        vd = float(int(probe(c, "stream=nb_frames")) / fps)
        graph += f"[{k}:v]setpts=PTS-STARTPTS[v{k}];[{k}:a]atrim=0:{vd},asetpts=PTS-STARTPTS[a{k}];\n"
    graph += "".join(f"[v{k}][a{k}]" for k in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=1[v][a]"
    # from a file: with many clips the graph is longer than a command line may be on Windows
    (work / "graph.txt").write_text(graph, encoding="utf-8")
    ff(*inputs, "-/filter_complex", work / "graph.txt", "-map", "[v]", "-map", "[a]", "-r", fps, *codec, out)
    print(f"Final video: {out}", file=sys.stderr)
    print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                         capture_output=True, text=True).stdout.strip(), file=sys.stderr)


if __name__ == "__main__":
    main()
