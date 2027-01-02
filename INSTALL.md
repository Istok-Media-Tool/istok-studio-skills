# Install everything for Istok Studio

For Claude. The member pasted one sentence that points here. Do all of it for them, in this order.

**First, are you in the right place?** This works only in the **Code** part of the Claude app, in a session that runs
commands on the member's own computer. In a normal chat or in Cowork, or when your commands run in a cloud machine
(for example `uname` says Linux although they use a Mac), stop here and install nothing. Say only this, in their
language: "This is the normal chat, the installation works in Code. Click the **</>** button (Code) at the top left of the Claude app,
choose the Documents folder and paste the same message there. Under the message box you should see the folder's name
and Local." Don't read their brand or call other tools: the installation doesn't need them.

How to talk while you do it:

- Talk to the member in their language, in plain words. Don't explain the tools (FFmpeg, Homebrew, Node)
  unless they ask. Say "I'm installing what's needed for video", not a list of packages.
- Before you start, say in two sentences what will happen: you install the skills and the free programs they
  use, it takes a while, and the Mac may ask for their password once or twice. Ask for **one** yes for all of it.
- Never ask for the Mac password or a key in the chat, and never type one for them.
- Skip what is already there. If a step fails, fix it or say in one sentence what is left; don't stop the rest.

## Mac

**Look at the processor first:** `uname -m`. `arm64`: do steps 1 to 5. `x86_64` (Intel): steps 1 and 2, then "Intel
Mac" below in place of 3 and 4, then 5. Everything works on both. Don't tell a member with an Intel Mac that something
won't work, that it is risky or that they need another computer.

1. **Apple's basic tools.** `xcode-select -p`. If it fails, run `xcode-select --install`. A window opens: tell the
   member to click Install and to write when it is done. Everything below needs it.

2. **The skills**, for all folders:

   ```bash
   C="$(command -v claude || find "$HOME/Library/Application Support/Claude/claude-code" -maxdepth 6 -type f -name claude -perm +111 2>/dev/null | sort -V | tail -1)"
   "$C" plugin marketplace add Istok-Media-Tool/istok-studio-skills
   "$C" plugin marketplace update istok-studio-skills
   for p in video-edit web-design brand; do "$C" plugin install "$p@istok-studio-skills" --scope user; done
   "$C" plugin list
   ```

   Then turn on automatic updates, so new versions arrive by themselves. This adds one line to the member's own
   Claude settings and keeps everything else in them:

   ```bash
   /usr/bin/python3 - <<'PY'
   import json, os, pathlib, shutil
   p = pathlib.Path(os.path.expanduser("~/.claude/settings.json"))
   s = json.loads(p.read_text(encoding="utf-8")) if p.exists() and p.read_text(encoding="utf-8").strip() else {}
   m = s.setdefault("extraKnownMarketplaces", {}).setdefault("istok-studio-skills", {})
   m.setdefault("source", {"source": "github", "repo": "Istok-Media-Tool/istok-studio-skills"})
   if m.get("autoUpdate") is not True:
       m["autoUpdate"] = True
       p.parent.mkdir(parents=True, exist_ok=True)
       if p.exists(): shutil.copy(p, p.with_name("settings.json.before-istok-studio"))
       p.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
   print("automatic updates: on")
   PY
   ```

   If it stops with an error, the settings file is not valid JSON: don't overwrite it, say so and go on. Include
   the automatic updates in the two sentences you say before you start.

   If no `claude` is found, the member does it by hand: `+` next to the message box, Add plugins, add the
   marketplace `Istok-Media-Tool/istok-studio-skills`, install all the plugins in it and choose User.

3. **Homebrew**, only if neither `/opt/homebrew/bin/brew` nor `/usr/local/bin/brew` exists. Use its normal Mac
   installer, so nobody has to open Terminal:

   ```bash
   D="$(mktemp -d)" && curl -fL -o "$D/Homebrew.pkg" https://github.com/Homebrew/brew/releases/latest/download/Homebrew.pkg \
     && pkgutil --check-signature "$D/Homebrew.pkg" && open "$D/Homebrew.pkg"
   ```

   Open it only if the signature check says it is signed and notarized. Tell the member: click Continue until the
   end, the Mac asks for its password, and write when it is done.

4. **The programs for video**, all free:

   ```bash
   B="$(ls /opt/homebrew/bin/brew /usr/local/bin/brew 2>/dev/null | head -1)"; eval "$("$B" shellenv)"
   brew install ffmpeg ffmpeg-full rubberband node
   brew install --cask font-inter
   /usr/bin/python3 -m pip install --user numpy scipy opencv-python fonttools
   ```

   Run it in the background and say now and then that it is still going. If `brew` is not found in a new shell,
   add `eval "$(<path to brew> shellenv)"` to `~/.zprofile`.

5. **Check.** Run `setup_check.py` from the installed `video-edit` plugin (`skills/basic/scripts/`) and fix what is
   MISSING. A missing transcription key is expected: that is the member's next step, not a failure.

### Intel Mac: in place of steps 3 and 4

Don't install, update or use Homebrew here, also when an old one is already there: it no longer makes ready-built
programs for Intel, and building them takes hours. This script brings the same programs ready-made, in a few minutes,
without a password, into the member's own folder:

```bash
bash "$(find "$HOME/.claude/plugins" -path '*video-edit*' -name install_intel.sh 2>/dev/null | sort -V | tail -1)"
```

It needs about 1 GB free and is safe to run again. If a part fails, run it once more; if it fails again, say in one
sentence what is left and go on with the rest. If the member asks about speed: rendering takes longer than on the newest
Macs, and the result is the same.

## Windows

Everything works on a PC with Windows 10 or 11, video editing too. Don't tell the member that something works only on
a Mac. One script does the whole job: Git, the programs for video, the Inter font, the skills and their automatic
updates. It needs about 3 GB free, no administrator and no password, and puts everything in the member's own folder.

1. Say the two sentences and ask for the one yes (on Windows nothing asks for a password). Then run this in PowerShell,
   in the background, and say now and then that it is still going:

   ```powershell
   $f = "$env:TEMP\install_windows.ps1"
   curl.exe -fsSL -o $f https://raw.githubusercontent.com/Istok-Media-Tool/istok-studio-skills/main/video-edit/skills/basic/scripts/install_windows.ps1
   powershell -NoProfile -ExecutionPolicy Bypass -File $f
   ```

   From bash, the same through `powershell.exe -NoProfile -Command "..."`.

2. It ends with `Done.` or names what failed. Run it once more then: it skips what is already there. If the skills
   fail because no `claude` is found, the member adds them by hand, as described under Mac, step 2. If anything else fails
   again, solve it with what this computer has (`winget`, another build of the same program) and go on with the rest.

3. **Check**, in a new PowerShell with the new settings:

   ```powershell
   $env:Path = [Environment]::GetEnvironmentVariable('Path','User') + ';' + [Environment]::GetEnvironmentVariable('Path','Machine'); $env:PYTHONUTF8 = '1'
   $s = Get-ChildItem "$env:USERPROFILE\.claude\plugins" -Recurse -Filter setup_check.py | Where-Object FullName -like '*video-edit*' | Sort-Object LastWriteTime | Select-Object -Last 1
   python3 $s.FullName
   ```

   A missing transcription key is expected: that is the member's next step. Anything else that is MISSING, fix.

Claude must be quit and reopened after this, or it doesn't see the new programs. Closing the window is not enough on
Windows: right-click its icon by the clock, then Quit.

## At the end

Tell the member in three short lines: what works now, what is left (if anything), and to **quit and reopen Claude**,
because only then does it see the skills. Then they go back to the setup page for the next step.
