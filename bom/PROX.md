# Proximity rollover switches, SMT, 5 boards (generated: `python3 tools/prox_bom.py 5`, do not edit by hand)

Only what 5 proximity rollover switches need, nothing for the main boards. The switch board they
plug into and the 12 V supply are not counted. Part numbers are examples: **verify** stock and
price before ordering. Regenerate after any change to the board.

## 1. JLCPCB: boards, assembled

| Item | Order | Files |
|---|---|---|
| PCB, 2 layers, 1.6 mm, 86 × 33 mm | 5 | `boards/proximity-rollover-switch/out/proximity-rollover-switch-gerbers.zip` |
| Assembly, top side, all 5 boards | 5 | `out/proximity-rollover-switch-jlc-bom.csv` + `out/proximity-rollover-switch-jlc-cpl.csv` |

JLC buys and fits these. Quantity is for 5 boards; JLC adds its own attrition. Check part
rotations in JLC's preview (U1, U2 and the SOT parts especially).
Order Economic assembly: extended parts carry a fee each; basic and preferred extended parts do not.

| Qty | Part | LCSC | Refs | Note |
|---|---|---|---|---|
| 10 | 2.2nF C0G | C28260 | C1,C2 | C0G 50 V: the tank (C0G: no temperature drift or microphonics to speak of); JLC basic part (the 1 nF C0G is extended) |
| 10 | 10uF 25V | C15850 | C3,C4 | X5R 25 V |
| 10 | 100nF | C14663 | C5,C6 | X7R 50 V |
| 5 | SS14 | C2480 | D1 | 1 A 40 V Schottky |
| 5 | SMAJ15A | C19077535 | D3 | clamps spikes and wrong voltages after F1: a sustained one trips F1 instead of reaching the regulator; JLC preferred part (no extended fee) |
| 5 | red | C2286 | D4 | 0603 red: ball seen |
| 5 | PTC 50 mA | C883115 | F1 | BHFUSE 50 mA hold, ~150 mA trip, 60 V: limits a fault on this board (the chain is fused at its source) |
| 5 | 2N7002 | C8545 | Q1 | N-MOSFET 60 V: pulls SW low |
| 5 | 0R | C21189 | R1 | link at the coil centre, between the two spiral layers |
| 5 | 1M | C22935 | R2 | 1 % |
| 10 | 1k | C21190 | R3,R9 | 1 % |
| 5 | 100R | C22775 | R5 | 1 % |
| 15 | 100k | C25803 | R8,R10,R12 | 1 % |
| 5 | 10k | C25804 | R11 | 1 % |
| 5 | CH32X035G8U6 | C7437027 | U1 | WCH RISC-V, internal 48 MHz clock |
| 5 | 74HC04 | C5590 | U2 | Nexperia hex inverter: gate 1 is the oscillator, 2 to 6 unused (inputs to ground); JLC preferred part |
| 5 | HT7533-1 | C14289 | U3 | Holtek 3.3 V, 100 mA, up to 24 V in |

The sensing coil is etched on the board: no part to buy.

## 2. Hand-fitted (LCSC or DigiKey): `bom/prox-bom.csv`

Soldered after the boards arrive. Buy = Need plus spares, in LCSC's packs of 5.

| Buy | Need | Part | MPN (example) | LCSC | Refs | Note |
|---|---|---|---|---|---|---|
| 10 | 5 | XT30 male (12 V IN) | XT30UPB-M | C428721 | J1 | Amass, vertical PCB; hand-fitted |
| 10 | 5 | XT30 female (12 V OUT) | XT30UPB-F | C108769 | J2 | Amass, vertical PCB; hand-fitted |
| 10 | 5 | SW, GND | B2B-XH-A | C158012 | J4 | JST XH 2-pin; hand-fitted |
| 10 | 5 | JST XH 2-pin housing | XHP-2 | C144401 | J4 plug | JST; the plug for J4 (SW, GND) |
| 15 | 10 | JST XH crimp contact | SXH-001T-P0.6 | C140573 | J4 plug | JST, 26-22 AWG; spares for bad crimps |

## 3. Wiring and mounting

| Qty | Item | Note |
|---|---|---|
| 5 | XT30 lead, male–female | 12 V chain: one from the 12 V supply to the first board, then one board to the next; 18–20 AWG, length to suit |
| 1 | Hook-up wire, 22–24 AWG, 2 colours | J4 to the switch board input and GND, length to suit |
| 20 | #4 × ⅜" pan-head wood screw | 4 a board; no longer than ⅜" or it comes through ½" ply |
| 1 | WCH-LinkE programmer and 4 jumper leads (female–male) | flashing, commands and live readings (`python3 tools/prox_flash.py`); one for every board. Hold the male ends in J5's holes, or solder a 4-pin 2.54 mm header in |

Each board takes one switch-board input (SW to the input, GND to GND); the node's pull-up
sets the current. 12 V draw is a few mA a board.
