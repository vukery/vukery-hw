#!/bin/sh
# Build one vukery-hw board from its generator: KiCad project, checks, fab files, review set.
# Usage: tools/build.sh switch-board        (outputs in boards/<board>/out/, not committed)
# Release an ordered revision with tools/release.sh. Needs KiCad 10 at /Applications/KiCad. MIT.
set -eu
B="${1:?board folder under boards/, e.g. switch-board}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/boards/$B"
KC=/Applications/KiCad/KiCad.app/Contents
PY="$KC/Frameworks/Python.framework/Versions/Current/bin/python3"
K="$KC/MacOS/kicad-cli"

mkdir -p out
"$PY" gen.py > out/gen.log 2>&1 || { grep -v -e wxApp -e stdpbase out/gen.log; echo "gen.py failed: see out/gen.log"; exit 1; }
grep -v -e wxApp -e stdpbase out/gen.log || true
"$K" sch upgrade "$B.kicad_sch" >/dev/null

# keep out/route/ (the autorouter cache); clear the rest
find out -mindepth 1 -maxdepth 1 ! -name route ! -name gen.log -exec rm -rf {} + 2>/dev/null || true
mkdir -p out/gerbers
# electrical rules: must be clean
"$K" sch erc --severity-all --exit-code-violations -o out/erc.rpt "$B.kicad_sch" > out/erc.log || { cat out/erc.log; echo "ERC failed: see out/erc.rpt"; exit 1; }
grep Found out/erc.log
# KiCad's own zone refill, then design rules + schematic parity: must be clean
"$K" pcb drc --refill-zones --save-board --schematic-parity --severity-all --exit-code-violations \
    -o out/drc.rpt "$B.kicad_pcb" > out/drc.log || { cat out/drc.log; echo "DRC failed: see out/drc.rpt"; exit 1; }
grep Found out/drc.log

# parts list, grouped (MPN and Note come from the generator)
"$K" sch export bom --fields 'Reference,Value,Footprint,MPN,Note,${QUANTITY}' --labels 'Refs,Value,Footprint,MPN,Note,Qty' \
    --group-by 'Value,Footprint,MPN' --exclude-dnp -o "out/$B-bom.csv" "$B.kicad_sch" >/dev/null

# JLCPCB: Gerbers + Excellon drill, zipped
"$K" pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
    --subtract-soldermask --no-x2 -o out/gerbers/ "$B.kicad_pcb" >/dev/null
"$K" pcb export drill --format excellon --drill-origin absolute --excellon-units mm \
    --excellon-separate-th -o out/gerbers/ "$B.kicad_pcb" >/dev/null
(cd out/gerbers && zip -q -r "../$B-gerbers.zip" .)

# review set: schematic PDF, layer PDFs, renders
"$K" sch export pdf -o "out/$B-schematic.pdf" "$B.kicad_sch" >/dev/null
"$K" pcb export pdf --layers F.Cu,B.Cu,F.Silkscreen,Edge.Cuts --mode-single -o "out/$B-layers.pdf" "$B.kicad_pcb" >/dev/null
for side in top bottom; do
  "$K" pcb render -o "out/render-$side.png" -w 1400 -h 900 --side $side --quality high --background opaque "$B.kicad_pcb" >/dev/null
done
"$K" pcb render -o out/render-3d.png -w 1400 -h 900 --rotate '-50,0,0' --perspective --zoom 1.1 \
    --quality high --background opaque "$B.kicad_pcb" >/dev/null
echo "built $B: boards/$B/out/ ($B-gerbers.zip is the JLCPCB upload)"
