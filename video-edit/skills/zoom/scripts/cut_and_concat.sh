#!/usr/bin/env bash
# Cuts and joins clips. The work and the notes are in basic/scripts/cut_and_concat.py (one script for Mac and PC);
# this keeps the old command: cut_and_concat.sh <source_video> <selections_file> <output.mp4> [workdir]
exec python3 "$(cd "$(dirname "$0")/../../basic/scripts" && pwd)/cut_and_concat.py" "$@"
