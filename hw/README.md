# vukery-hw PCBs

KiCad 10 projects, generated from Python so every board shares one outline, hole pattern and
rule set (D-068, D-069). MIT.

| Board | Folder | Status |
|---|---|---|
| Switch board (75 × 50 mm) | `switch-board/` | rev A: ERC/DRC clean, Gerbers made, not ordered |
| RGB board (75 × 50 mm) | `rgb-board/` | rev A: ERC/DRC clean, Gerbers made, not ordered |
| COMBAT BOM | `bom/` | `python3 bom/combat.py` after building the boards (D-074) |
| Driver board (75 × 50 mm) | `driver-board/` | in progress |
| Node board (75 × 75 mm) | – | – |

## Build

```sh
hw/build.sh switch-board
```

This runs `gen.py` (schematic + PCB), ERC, DRC with zone refill and schematic parity, then writes:

- `fab/`: Gerbers and Excellon drill for JLCPCB (`review/<board>-gerbers.zip` is the upload);
- `review/`: schematic PDF, layer PDF, top/bottom/3D renders, ERC and DRC reports, and the
  grouped parts list `<board>-bom.csv` (rolled up by `bom/combat.py`).

Open `<board>.kicad_pro` in KiCad to review or hand-edit. A hand edit is lost on the next
generate: make the change in `gen.py` (or stop generating that board).

## Ordering notes (JLCPCB)

2 layers, 1.6 mm, HASL lead-free, **black solder mask, white silkscreen**. The switch board needs
no assembly: every board is through-hole for now (D-074), hand-soldered.
