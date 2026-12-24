# vukery-hw

Open, low-cost pinball controller hardware for [vukery](https://github.com/vukery/vukery). MIT.
The focus is affordability and builder happiness.

An ESP32-S3 **node board** sits in the machine and talks to small **component boards** over
ordinary network patch cables: one cable carries one group of 4 signals (or 7 switches). Nodes
chain to each other over CAN. Every component board is the same size, so one bracket fits all.

| Board | Size | What it does | Status |
|---|---|---|---|
| [Switch board](boards/switch-board/) | 75 × 50 mm | 7 switches + ground on screw terminals; opto 12 V terminals | rev A: checks clean, not ordered |
| [RGB board](boards/rgb-board/) | 75 × 50 mm | 4 LED chains or servos, outputs off until enabled | rev A: checks clean, not ordered |
| [Driver board](boards/driver-board/) | 75 × 50 mm | 4 low-side channels for coils, flashers, motors or GI | rev A: checks clean, not ordered |
| [Node board](boards/node-board/) | 100 × 100 mm | ESP32-S3, 4 switch jacks, 5 universal jacks, chain IN/OUT; 12 V in | rev A: in progress |
| [Core power board](boards/core-power-board/) | 100 × 100 mm | 48 V coil and logic inputs, coil bank, coin-door interlock, 12 V shared out | rev A: checks clean, not ordered |
| [Rails board](boards/rails-board/) | 100 × 100 mm | optional: 5 V LEDs, 6.3 V GI, 5 V servos from 12 V; 24 V from 48 V; fused 12 V out | rev A: checks clean, not ordered |

All boards are through-hole for now, made to be hand-soldered. The component boards share
one M3 hole pattern, 67 × 42 mm, so one bracket fits them all; the node has its own (92 × 92 mm).

## Layout

```
boards/<board>/   KiCad project, gen.py (its generator) and README.md (its spec)
production/       released fab files, one folder per board and revision
bom/              machine BOMs (COMBAT first)
tools/            kigen.py (shared generator helpers), build.sh, release.sh, combat_bom.py
```

## Build

Needs KiCad 10 at `/Applications/KiCad`, and Freerouting 2.6 at
`~/Applications/freerouting/` for boards with autorouted logic (Java 21+). The node board takes
~10 minutes to route; an unchanged board reuses the last route from `out/route/`.

```sh
tools/build.sh driver-board     # generate, ERC, DRC, Gerbers, BOM, PDFs, renders -> boards/driver-board/out/
python3 tools/combat_bom.py     # roll every board's parts list into bom/COMBAT.md
```

Each board is generated from its `gen.py`: a hand edit in KiCad is lost on the next build, so
make changes in the generator. Rebuilding an unchanged generator writes identical files.

## Ordering a board

```sh
tools/release.sh switch-board   # builds clean, copies the files to production/switch-board/rev-A/
```

Then commit and tag as it prints (`switch-board-revA`). Upload the `*-gerbers.zip` to JLCPCB:
2 layers, 1.6 mm, HASL lead-free, black mask, white silk, no assembly. A released revision is
never overwritten: bump `REV` in `gen.py` for the next one, and add it to `CHANGELOG.md`.

## Licence

MIT, like the rest of vukery. Inspired by and building around great ideas from FAST Pinball, OPP,
CobraPin and the homebrew community. Written from scratch: no design files copied.
