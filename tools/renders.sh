#!/bin/sh
# Render every board in KiCad's 3D viewer from one common camera, for the README.
# Usage: tools/renders.sh [board ...]       (default: every board; writes docs/renders/<board>.png)
# Run after a board's layout changes. Needs KiCad 10 at /Applications/KiCad. MIT.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
OUT="$ROOT/docs/renders"
mkdir -p "$OUT"
[ $# -gt 0 ] || set -- $(cd "$ROOT/boards" && ls -d */ | tr -d /)
for B in "$@"; do
  # the same angle, lens and frame for every board; each board fills the frame
  "$K" pcb render -o "$OUT/$B.png" -w 1000 -h 667 --rotate '-40,0,30' --perspective --zoom 0.85 \
    --quality high --background transparent "$ROOT/boards/$B/$B.kicad_pcb" >/dev/null
  echo "rendered $B"
done
