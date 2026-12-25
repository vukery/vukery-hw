# Core power board (rev A)

<img src="../../docs/renders/core-power-board.png" width="100%" alt="Core power board, 3D render">

The machine's power hub. It takes the 48 V supply twice (one feed for coils, one for logic),
holds the coil bank, keeps the coils off while the coin door is open, and shares out 12 V from a
48 → 12 V module (or the owner's own 12 V supply). It is also the machine's single ground point.
Build: `tools/build.sh core-power-board` (needs Freerouting).

| Item | Value |
|---|---|
| Outline | 100 × 100 mm (D-082), 1 mm corners, M3 holes on 92 × 92 mm |
| Layers | 2, 1.6 mm, 1 oz (2 oz worth considering); GND poured on both |
| Assembly | none: through-hole, hand-soldered |
| Routing | high-current paths routed by hand in `gen.py` and locked; the rest autorouted by Freerouting |
| Height | the coil-bank cans stand about 52 mm |

## Circuit

- **COIL IN (J1, left edge, 24 A terminal):** F1 (5×20 slow-blow, value per machine), 1.5KE68A
  TVS after the fuse, NTC inrush limiter TH1 (SL15, 2.5 Ω), then the **coil bank: C1 + C2,
  2 × 10,000 µF 80 V** snap-in (D-033, D-083). Bleeder R1 4.7 kΩ 2 W (bank below 5 V in
  about 4 minutes) and a red **BANK HV** light.
- **Coin-door interlock:** Q1 (IRFB4110, 100 V 3.7 mΩ) switches the bank onto the coil bus on the
  high side. Its gate comes from PS1, an isolated TME 1212S whose output rides on the coil bus,
  through optocoupler U1. U1's LED is lit from 12 V only while the **COIN DOOR** terminal (J12)
  is closed: door open, no 48 V on the coil outputs. JP1 shorts the door input for machines
  without a door switch. R7 10 kΩ holds the gate off; D5 (15 V zener) clamps it; D4 (SB5100)
  catches the bus when Q1 opens with a coil firing.
- **COIL ON:** a red light and U2's isolated transistor (J13, C and E) are on while the coil bus is
  live. Wire J13 to a switch input (E to the switch ground, C to the input) so the game knows
  the coils have power.
- **Coil outputs:** F2 and F3 (5×20 slow-blow) feed **OUT 1** and **OUT 2** (XT60 female) for the
  driver boards. A red **OUT 1** / **OUT 2** light after each fuse (22 kΩ) is lit while that
  output has 48 V: dark with the door closed means a blown fuse.
- **LOGIC IN (J2):** F4, TVS, NTC TH2 (SL12, 15 Ω), a 1000 µF bank with bleeder and a red
  **LOGIC HV** light, then **48 OUT** on J4 to the 48 → 12 V module.
- **12 V (J4 12 IN):** from the module, or the owner's own 12 V supply. P6KE16A TVS, 470 µF, green
  **12 V** light. Shared out as:
  - **NODE 1–3:** XT30 female, each on a 1.1 A PTC (the node has its own 0.75 A PTC too);
  - **12 V AUX** (J11): 2-way terminal on a 1.1 A PTC;
  - **RAILS:** XT60 female on a 5×20 slow-blow fuse (F5, value per rails load, ≤ 10 A) to the rails
    board.
- **GROUND (J3):** 3-way 24 A terminal: the machine's one ground point. Every input, output and
  the coil and logic returns share this board's ground pour.

## Wiring

| Terminal | Pins |
|---|---|
| COIL IN, LOGIC IN | + top, − bottom; both from the 48 V supply, separate leads |
| J4 (front) | 48 OUT, GND to the module input; 12 IN, GND from the module output |
| COIN DOOR | the door switch (closed = door shut); or fit JP1 |
| COIL ON | C, E: an isolated contact, closed while the coils have power |

## Check before ordering

- NTC lead pitch: SL152R509 and SL12 15004 have 7.8 mm leads on 7.5 mm footprints (bend to fit). SL152R509 is
  2.5 Ω, 9 A, 40 J; the coil bank's power-on charge is about 29 J.
- TME 1212S pinout (1 GND, 2 +Vin, 3 −Vout, 4 +Vout) against Traco's datasheet. Mornsun B1212S-1WR3 has the same
  pinout per its datasheet but DigiKey sells it only in tubes of 43.
- XT60 and XT30 vertical parts against the Amass footprints.
- Coil-bank can datasheet: 10 mm snap-in pitch, ripple rating (D-083).

## Check on the bench

- Inrush: the 48 V supply must start into the bank through TH1 without shutting down. Choose a
  supply that limits current or restarts by itself after an overload; one that latches off may
  never start into the bank.
- TH1 when cold: flipper strength in the first minutes after power-on, and the voltage drop
  across TH1 during a flipper hit, cold and warm. If the coils are weak while it is cold, add a
  bypass that shorts TH1 once the bank has charged.
- Interlock: door open → coil outputs at 0 V within milliseconds; door closed → Q1 fully on
  (gate ~12 V above the source).
- Q1 and TH1 temperature with both flippers held and a busy multiball.
- Bleed-down time with the supply off (both HV lights out).
