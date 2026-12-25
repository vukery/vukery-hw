# Rails board (rev A)

<img src="../../docs/renders/rails-board.png" width="100%" alt="Rails board, 3D render">

Optional. Makes the low-voltage rails a machine needs beyond 48 V and 12 V, on its own
through-hole regulators (D-085): 5 V for LEDs, 6.3 V for GI, 5 V for servos and 24 V for motors
and shakers, plus a fused 12 V output for a driver board running 12 V flashers or motors.
Build: `tools/build.sh rails-board` (needs Freerouting).

| Item | Value |
|---|---|
| Outline | 100 × 100 mm (D-082), 1 mm corners, M3 holes on 92 × 92 mm |
| Layers | 2, 1.6 mm, 1 oz; GND poured on both |
| Assembly | none: through-hole, hand-soldered |
| Routing | Freerouting with net classes: 12 V 3.5 mm, regulator nets 2 mm and kept on the top layer, so the bottom stays a ground plane apart from the 12 V feed and the feedback lines |
| Height | the 24 V heatsink stands about 25 mm |

## Circuit

- **12 V IN (J1, XT60 male):** from the core power board's RAILS output (already fused there by
  F5). P6KE16A TVS and a test point.
- **48 V IN (J2, top edge):** a separate lead from the 48 V supply. F1 (5×20, 3.15 A slow-blow),
  P6KE56A TVS and a red **48 V** light. **Keep the supply at 52 V or less:** U4 is rated 60 V in.
- **Bays A, B, C (from 12 V):** LM2596T-ADJ (TI, or onsemi LM2596TVADJG), 150 kHz, about 3 A.
  Each has a 470 µF low-ESR input capacitor under the regulator's pins, an SB540 catch diode, a
  33 µH toroid (Bourns 2000-330-V, 3.5 A, mounted upright), 680 µF low-ESR output and a clip heatsink (Aavid
  576802, 27 °C/W). The regulator tab is GND, so the heatsinks are GND too.
- **Bay D (from 48 V):** LM2576HVT-ADJ, 52 kHz, about 3 A at 24 V. 220 µF 63 V input, SB5100 catch
  diode, **220 µH toroid (Bourns 2200LL-221-H, 4.4 A) in the middle of the board**, 470 µF 35 V
  output, extruded heatsink (Aavid 531002, 13.4 °C/W). The toroid is clamped by a **nylon M3
  screw and washer through its centre** (the 3.2 mm hole).
- **Output voltages:** set by two 1 % resistors per bay, Vout = 1.23 V × (1 + Rtop / 1 kΩ):

  | Bay | Output | Rtop | Vout | Connector |
  |---|---|---|---|---|
  | A | 5 V LEDs | 3.09 kΩ | 5.03 V | XT30 female (matches the RGB board) |
  | B | 6.3 V GI | 4.12 kΩ | 6.30 V | XT60 female, to a driver board |
  | C | 5 V servos | 3.09 kΩ | 5.03 V | 2-way terminal |
  | D | 24 V motors | 18.7 kΩ | 24.2 V | XT60 female, to a driver board |
  | E | 12 V | (no regulator) | 12 V | XT60 female, to a driver board |

  Another voltage is a different Rtop: a 7.5 V or 9 V bay is one resistor change.
- **Every output:** a resettable fuse (Bourns MF-R400, 4 A hold, 30 V) on A–D, a 5×20 slow-blow fuse
  (≤ 5 A) on E; a green light and a test point after the fuse.

## Wiring

| Terminal | Pins |
|---|---|
| 12 V IN | XT60 male–female lead from the core board RAILS |
| 48 V IN | + on the right, − on the left (seen from above, top edge away from you; marked +); own lead from the 48 V supply; leave empty if no 24 V is needed |
| C (servos) | + on the left (pin 1), − on the right (seen from above) |

Bay D can be left unfitted (U4, its heatsink, L4, C41, C42, D41, R41–R43, RT4, D42, TP6, J6,
F1, D1, R1, D2, J2) when the machine has no 24 V parts.

## Check before ordering

- LM2596T / LM2576HVT lead form against the staggered TO-220-5 footprint (TI's bent, staggered
  leads; onsemi's TV vertical-mount version).
- Toroid lead pitch: Bourns 2000 (15.24 mm) and 2200LL-221-H (25.1 mm assumed; a 26.67 mm
  variant exists).
- MF-R400 body width against the 11 mm disc footprint.
- Heatsink pin positions (576802 single tab, 531002 two pins) and the regulator's position on
  each (tab against the face; drawn from the footprints, not a sample).
- XT60 and XT30 vertical parts against the Amass footprints.
- The LM2596 datasheet's feed-forward capacitor advice for the adjustable version (none fitted).

## Check on the bench

- Each output voltage with no load, then under load (an LED strip, GI bulbs, a servo, a 24 V
  motor).
- Regulator temperature at 3 A per bay, lid closed: the 5768 clips are about 27 °C/W, so a bay
  run at its full 3 A in a hot backbox may need a bigger heatsink.
- 24 V bay from a 48 V supply set to 52 V: input ripple and U4 temperature.
- The 12 V input current with everything running (the core board's RAILS fuse must cover it).
