#!/bin/sh
# Build one vukery-hw board from its generator: KiCad project, checks, JLCPCB files, review set.
# Usage: hw/build.sh switch-board
# Needs KiCad 10 at /Applications/KiCad (MIT).
set -eu
B="${1:?board folder, e.g. switch-board}"
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/$B"
KC=/Applications/KiCad/KiCad.app/Contents
PY="$KC/Frameworks/Python.framework/Versions/Current/bin/python3"
K="$KC/MacOS/kicad-cli"

"$PY" gen.py 2>&1 | grep -v -e wxApp -e stdpbase || true
"$K" sch upgrade "$B.kicad_sch" >/dev/null

mkdir -p review
# electrical rules: must be clean
"$K" sch erc --severity-all --exit-code-violations -o review/erc.rpt "$B.kicad_sch" > review/erc.log || { cat review/erc.log; echo "ERC failed: see review/erc.rpt"; exit 1; }
grep Found review/erc.log
# KiCad's own zone refill, then design rules + schematic parity: must be clean
"$K" pcb drc --refill-zones --save-board --schematic-parity --severity-all --exit-code-violations \
    -o review/drc.rpt "$B.kicad_pcb" > review/drc.log || { cat review/drc.log; echo "DRC failed: see review/drc.rpt"; exit 1; }
grep Found review/drc.log

# parts list, grouped (MPN and Note come from the generator)
"$K" sch export bom --fields 'Reference,Value,Footprint,MPN,Note,${QUANTITY}' --labels 'Refs,Value,Footprint,MPN,Note,Qty' \
    --group-by 'Value,Footprint,MPN' --exclude-dnp -o "review/$B-bom.csv" "$B.kicad_sch" >/dev/null

# JLCPCB: Gerbers + Excellon drill, zipped
rm -rf fab && mkdir fab
"$K" pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
    --subtract-soldermask --no-x2 -o fab/ "$B.kicad_pcb" >/dev/null
"$K" pcb export drill --format excellon --drill-origin absolute --excellon-units mm \
    --excellon-separate-th -o fab/ "$B.kicad_pcb" >/dev/null
rm -f "review/$B-gerbers.zip"; (cd fab && zip -q -r "../review/$B-gerbers.zip" .)

# review set: schematic PDF, layer PDFs, renders
"$K" sch export pdf -o "review/$B-schematic.pdf" "$B.kicad_sch" >/dev/null
"$K" pcb export pdf --layers F.Cu,B.Cu,F.Silkscreen,Edge.Cuts --mode-single -o "review/$B-layers.pdf" "$B.kicad_pcb" >/dev/null
for side in top bottom; do
  "$K" pcb render -o "review/render-$side.png" -w 1400 -h 900 --side $side --quality high --background opaque "$B.kicad_pcb" >/dev/null
done
"$K" pcb render -o review/render-3d.png -w 1400 -h 900 --rotate '-50,0,0' --perspective --zoom 1.1 \
    --quality high --background opaque "$B.kicad_pcb" >/dev/null
echo "built $B: fab/ (JLCPCB), review/"
