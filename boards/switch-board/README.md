# Switch board (rev A)

<img src="../../docs/renders/switch-board.png" width="100%" alt="Switch board, 3D render">

Takes one switch jack from a node board and puts its 7 switches on screw terminals. No
electronics: the node pulls each line up to 12 V (~3–5 mA through a closed contact), and ground
comes in the cable on pin 8. Build: `tools/build.sh switch-board`.

| Item | Value |
|---|---|
| Outline | 75 × 50 mm, 1 mm corners, M3 holes on 67 × 42 mm (7 mm keep-out) |
| Layers | 2, 1.6 mm, 1 oz; GND poured on both |
| Assembly | none: through-hole, hand-soldered (~23 joints, ~33 with the opto parts) |

## Connections

| RJ45 pin | Net | Terminal (J2, front) |
|---|---|---|
| 1–7 | SW1–SW7 | 1–7 |
| 8 | GND | G ×4 |

**Opto terminals (J3, back edge, fit only where optos are wired):** IN+ / IN− bring 12 V in,
OUT+ / OUT− chain it to the next switch board, E1 / E2 feed emitters through R1 / R2.

- **R1 / R2:** 1 kΩ for a bare IR emitter (~11 mA; check the opto), or a wire link for opto
  boards that have their own resistors.
- **The opto return is its own net**, not the switch GND, so emitter current never flows back
  through pin 8 to the node. **12 V never goes on the RJ45.**
- An opto's output goes on an ordinary SW terminal (collector to SW, emitter to G). Set its
  polarity in the config: trough optos usually read closed at rest, cabinet flipper optos the
  opposite.

## Check on the bench

- **Existing opto boards:** a machine's own opto boards, powered from 12 V or 5 V, read reliably
  through the node's 4.7 kΩ pull-up and 10 kΩ series resistor (a weak opto may not pull the line
  low enough), and never drive a line above 12 V.
