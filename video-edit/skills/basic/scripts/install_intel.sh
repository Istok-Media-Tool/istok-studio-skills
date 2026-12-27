#!/bin/bash
# Everything the video skills need on a Mac with an Intel processor. Homebrew no longer makes ready-built
# programs for Intel, so these come ready-made from their own makers. No password, nothing is built from
# source, nothing already on the Mac is changed: all of it goes into ~/.local/istok-studio.
#
#   bash install_intel.sh          safe to run again: what is already there is skipped
#
# Needs Apple's basic tools (xcode-select --install). Ends with exit code 1 if a part failed, and names it.
set -uo pipefail
ROOT="$HOME/.local/istok-studio"; BIN="$ROOT/bin"; FAILED=()
mkdir -p "$BIN" "$HOME/Library/Fonts"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# get <url> <sha256> <file>: a download counts only if it is exactly the file that was tested
get() {
  curl -fL --retry 3 --connect-timeout 20 -sS -o "$TMP/$3" "$1" || return 1
  echo "$2  $TMP/$3" | shasum -a 256 -c - >/dev/null 2>&1 || { echo "  $3: not the file that was expected, not installed"; return 1; }
}

# FFmpeg 9.1 with captions (libass), and Apple's hardware encoder. ffmpeg.org links to these builds.
ffmpeg_part() {
  "$BIN/ffmpeg" -version 2>/dev/null | grep -q "version 9" && "$BIN/ffprobe" -version >/dev/null 2>&1 && return 0
  get https://evermeet.cx/ffmpeg/ffmpeg-9.1.zip 9962f7b3c01af9ac89673c91df9ef998343a280ac0857c295e2d2a301820598a ffmpeg.zip &&
  get https://evermeet.cx/ffmpeg/ffprobe-9.1.zip fe81b028c213d6387a5c6b315692b3ceddcd31eb6dae55bbcae257a862573918 ffprobe.zip &&
  unzip -qo "$TMP/ffmpeg.zip" ffmpeg -d "$BIN" && unzip -qo "$TMP/ffprobe.zip" ffprobe -d "$BIN" &&
  chmod +x "$BIN/ffmpeg" "$BIN/ffprobe" && "$BIN/ffmpeg" -version >/dev/null
}

# Rubber Band from its authors. (The rubberband filter inside FFmpeg shifts the pitch, so the music skill needs this one.)
rubberband_part() {
  [ -x "$BIN/rubberband" ] && "$BIN/rubberband" --version >/dev/null 2>&1 && return 0
  get https://breakfastquay.com/files/releases/rubberband-4.0.0-gpl-executable-macos.tar.bz2 0dc91509a31a94c1144436cc20e6f1d165bdab39fe125f9be7d46139921b733f rb.tar.bz2 &&
  tar -xjf "$TMP/rb.tar.bz2" -C "$BIN" --strip-components 1 rubberband-4.0.0-gpl-executable-macos/rubberband &&
  "$BIN/rubberband" --version >/dev/null 2>&1
}

# Node.js from nodejs.org. Version 26 needs macOS 13.5, older systems get version 22.
node_part() {
  "$BIN/node" --version >/dev/null 2>&1 && "$BIN/npx" --version >/dev/null 2>&1 && return 0
  local v=v26.15.1 sum=e03baed9ebdf74d98987bff133984d3546458ace517fe6669c6e995ff0c61a32
  if [ "$(sw_vers -productVersion | cut -d. -f1)" -lt 14 ]; then
    v=v22.24.0; sum=c31d8e8e0312aa534472f9bbc08745cc00df11ec32038a29a52c34a486478741
  fi
  get "https://nodejs.org/dist/$v/node-$v-darwin-x64.tar.gz" "$sum" node.tar.gz &&
  rm -rf "$ROOT/node" && mkdir -p "$ROOT/node" && tar -xzf "$TMP/node.tar.gz" -C "$ROOT/node" --strip-components 1 &&
  for n in node npm npx; do ln -sf "$ROOT/node/bin/$n" "$BIN/$n"; done && "$BIN/node" --version >/dev/null
}

python_part() {
  /usr/bin/python3 -c "import numpy, scipy, cv2, fontTools" 2>/dev/null && return 0
  /usr/bin/python3 -m pip install --user --quiet --disable-pip-version-check --no-warn-script-location --prefer-binary \
    --only-binary numpy,scipy,opencv-python numpy scipy opencv-python fonttools &&
  /usr/bin/python3 -c "import numpy, scipy, cv2, fontTools"
}

font_part() {
  [ -f "$HOME/Library/Fonts/InterVariable.ttf" ] && [ -f "$HOME/Library/Fonts/Inter-Bold.otf" ] && return 0
  get https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip 9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e inter.zip &&
  unzip -qoj "$TMP/inter.zip" 'InterVariable*.ttf' 'extras/otf/*.otf' -d "$HOME/Library/Fonts"
}

# In front of older copies (an old Homebrew, for example), in every new shell.
path_part() {
  local line='export PATH="$HOME/.local/istok-studio/bin:$PATH"  # Istok Studio'
  for f in "$HOME/.zprofile" "$HOME/.zshrc" "$HOME/.bash_profile"; do
    [ "$f" = "$HOME/.bash_profile" ] && [ "${SHELL##*/}" != bash ] && continue
    grep -qF '.local/istok-studio/bin' "$f" 2>/dev/null || printf '\n%s\n' "$line" >> "$f" || return 1
  done
}

export PATH="$BIN:$PATH"
xcode-select -p >/dev/null 2>&1 || { echo "Apple's basic tools are missing: run xcode-select --install first."; exit 1; }
for p in "ffmpeg_part|video and sound" "rubberband_part|music tempo" "node_part|titles and animations" "python_part|music, captions and faces" "font_part|the Inter font" "path_part|settings"; do
  echo "- ${p#*|}"
  "${p%%|*}" || { echo "  FAILED: ${p#*|}"; FAILED+=("${p#*|}"); }
done
[ ${#FAILED[@]} -eq 0 ] && { echo "Done."; exit 0; }
printf 'Not finished: %s\n' "${FAILED[@]}"; exit 1
