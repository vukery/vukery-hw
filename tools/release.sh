#!/bin/sh
# Release one board revision for ordering: build it clean, then copy its fab and review files to
# production/<board>/rev-<REV>/ (REV comes from the board's gen.py). A released revision is never
# overwritten: change REV in gen.py for the next one. MIT.
# Usage: tools/release.sh switch-board
set -eu
B="${1:?board folder under boards/, e.g. switch-board}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

REV=$(sed -n "s/^NAME, REV = '[^']*', '\([^']*\)'.*/\1/p" "boards/$B/gen.py")
[ -n "$REV" ] || { echo "no REV in boards/$B/gen.py"; exit 1; }
DEST="production/$B/rev-$REV"
[ -e "$DEST" ] && { echo "$DEST already released; bump REV in boards/$B/gen.py"; exit 1; }
if [ -n "$(git status --porcelain -- "boards/$B" tools)" ]; then
  echo "boards/$B or tools/ has uncommitted changes: commit them first, so the release names its source"
  exit 1
fi

tools/build.sh "$B"
if [ -n "$(git status --porcelain -- "boards/$B")" ]; then
  echo "the build changed boards/$B (generator and committed files differ): commit, then release"
  exit 1
fi

mkdir -p "$DEST"
O="boards/$B/out"
cp "$O/$B-gerbers.zip" "$O/$B-bom.csv" "$O/$B-schematic.pdf" "$O/$B-layers.pdf" \
   "$O/erc.rpt" "$O/drc.rpt" "$O"/render-*.png "$DEST/"
cat > "$DEST/RELEASE.md" <<EOF
# $B rev $REV

- Source: commit $(git rev-parse --short HEAD), \`boards/$B/\`
- Built: $(date +%Y-%m-%d) with $(/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli version)
- Checks: ERC and DRC clean (\`erc.rpt\`, \`drc.rpt\`)
- Order: upload \`$B-gerbers.zip\` (JLCPCB: 2 layers, 1.6 mm, black mask, white silk, no assembly)
- Parts: \`$B-bom.csv\`
EOF
echo "released $DEST. Next:"
echo "  git add $DEST && git commit -m 'Release $B rev $REV' && git tag $B-rev$REV"
