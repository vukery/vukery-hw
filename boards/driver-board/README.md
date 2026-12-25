# Driver board (rev A)

<img src="../../docs/renders/driver-board.png" width="100%" alt="Driver board, 3D render">

Four low-side channels from one universal jack: coils, flashers, motors, relays, magnets or GI
strings, set per channel in the config. The load sits between **+** and **n** at whatever
voltage is on POWER IN (48 V maximum). Build: `tools/build.sh driver-board` (needs Freerouting).

| Item | Value |
|---|---|
| Outline | 75 × 50 mm, 1 mm corners, M3 holes on 67 × 42 mm |
| Layers | 2, 1.6 mm, 1 oz (2 oz worth considering for GI boards); GND poured on both |
| Assembly | none: through-hole, hand-soldered |
| Routing | power paths routed by hand in `gen.py` and locked; logic autorouted by Freerouting |

## Circuit

- **RJ45:** pins 1/3/4/7 = SIG 1–4, 2/5 = GND, 6 = BENCH, 8 = EN. The node ground joins the power ground
  here, because the gate drivers reference the MOSFET sources. So **the XT60 − must always be
  connected**: without it, coil current returns through the patch cable.
- **Gate drivers U1, U2 (MIC4427, DIP-8; TC4427ACPA fits):** powered from EN, so with EN off they
  are unpowered. Inputs pulled down by RN1 (4 × 10 kΩ).
- **Per channel:** JMTC320N10A or IRL540N (TO-220, 100 V logic-level), 10 Ω gate resistor, 10 kΩ gate pull-down
  (holds the gate off with the driver unpowered), UF4007 flyback to V+, amber LED (lit while the
  gate is driven).
- **Power:** XT60 IN (male) and OUT (female) wired straight through; 5×20 mm fuse clips (F1) feed
  the 4 channels; red HV light after the fuse (out = no power or fuse blown).
- **Terminals (J4, front):** pairs **+ 1, + 2, + 3, + 4**.
- **BENCH switch (SW1, top-left by the RJ45):** ON grounds RJ45 pin 6, and the node this board
  is plugged into runs its saved bench profile with no host: flippers, slings and pops for
  testing a playfield, still with every coil limit (firmware/PROTOCOL.md, rule 7). Other nodes
  need their own switch on. Off for normal play.

## Check on the bench

- EN supply: the MIC4427 needs ≥ 4.5 V; measure EN under load.
- Gate-driver input hysteresis with 1–2 m of cable, a flipper and a PWM hold.
- MOSFET and terminal heat at the GI limits (~3 A per channel, ~8–10 A per board).
- Ground shift: scope node ground against this board's ground while a flipper fires at full power,
  with a 1–2 m patch cable and both boards returned to the same star point. Tens of millivolts is
  fine; hundreds eat into the gate drivers' input margin (2.4 V threshold against 3.3 V). If it
  fails: a few ohms in series with the RJ45 ground here, to push pulse current onto the XT60 −.
