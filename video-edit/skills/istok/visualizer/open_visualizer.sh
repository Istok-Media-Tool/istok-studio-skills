#!/bin/bash
# Open an edit visualizer folder full screen (separate Chrome window in kiosk mode).
# Close it with Cmd+Q while it is in front - this closes only this window, not the main Chrome.
DIR="$(cd "${1:-.}" && pwd)"
case "$(uname -s)" in MINGW*|MSYS*)   # Windows: Alt+F4 closes it
  DIR="$(cd "$DIR" && pwd -W)"; B="$PROGRAMFILES/Google/Chrome/Application/chrome.exe"
  [ -f "$B" ] || B="$(cygpath "$LOCALAPPDATA")/Google/Chrome/Application/chrome.exe"
  [ -f "$B" ] || B="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"   # every Windows has it
  "$B" --user-data-dir="$(cygpath -w "$HOME/.cache/claude-edit-visualizer")" --kiosk \
    --autoplay-policy=no-user-gesture-required --allow-file-access-from-files \
    --no-first-run --no-default-browser-check "file:///$DIR/index.html?auto${2:+&d=$2}" >/dev/null 2>&1 &
  exit 0;;
esac
open -na "Google Chrome" --args --user-data-dir="$HOME/.cache/claude-edit-visualizer" --kiosk \
  --autoplay-policy=no-user-gesture-required --allow-file-access-from-files \
  --no-first-run --no-default-browser-check "file://$DIR/index.html?auto${2:+&d=$2}"
