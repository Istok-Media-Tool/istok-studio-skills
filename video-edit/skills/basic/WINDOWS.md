# On a PC with Windows

Everything in this package works on Windows 10 and 11. The skills were written on a Mac, so some commands in them
are for a Mac. This is what to put in their place. Never tell the person that something works only on a Mac.

**Shell.** The commands are for bash. `install_windows.ps1` brings Git Bash, and Claude uses it after it is reopened.
If your commands still run in PowerShell, run them through it: `& $env:CLAUDE_CODE_GIT_BASH_PATH -lc '...'`.
In bash write paths with `/` and in quotes: `"C:/Users/Ana Anić/Videos/raw.mp4"`. `$PWD` inside a file that Python or
ffmpeg reads: use `$(pwd -W)`.

| In a skill | On Windows |
|---|---|
| `brew install ...`, `pip install --user ...`, `xcode-select` | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<basic>/scripts/install_windows.ps1" -NoSkills`, again and again until nothing fails |
| `/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` | `ffmpeg` (it has libass) |
| `-c:v h264_videotoolbox -q:v 85` / `75` / `65` | `-c:v libx264 -preset medium -crf 14` / `18` / `24` (the same quality; `-g 25` stays) |
| `npx hyperframes render ... --gpu` | the same without `--gpu` |
| `swiftc ... faces.swift`, `faces_bin DIR > faces.txt` | `python3 <basic>/scripts/look.py faces DIR > faces.txt` |
| `vision_look.swift`, `anchors.swift`, Apple Vision | nothing to do: the scripts take `look.py` by themselves |
| the `osascript` window for a key | `python3 <basic>/scripts/ask_key.py groq` (or `elevenlabs`; `--language en`) |
| `open FILE` | `start "" FILE` |
| `textutil` for an .rtf | ask for the text as .txt or .docx, or strip the RTF in Python |
| `~/Library/Fonts` | `"$LOCALAPPDATA/Microsoft/Windows/Fonts"` |
| `subtitles=captions.ass` by hand | run ffmpeg from the folder with the .ass and give its bare name: a `C:` inside a filter breaks it. In Python: `from host import subtitles` |
| `-pattern_type glob` | numbered pictures: `-i f_%03d.png` |

**Your own scripts:** `encoding="utf-8"` on every `open`, `sys.executable` instead of `python3`, `shutil.which("npx")`
before you start npx, and never `cv2.imread` on a path with č or ž without `host.fix_cv2()`.

**Speed.** Rendering uses the processor, so a long video takes longer than on a new Mac. Say so once if the person is
waiting, and make previews at half size.

**Something fails:** `python3 <basic>/scripts/setup_check.py`, then fix what is MISSING. Found a Windows problem that is
not here? Solve it, then tell the person in one sentence what it was, so that it can be sent to Istok Studio.
