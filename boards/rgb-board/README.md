# RGB board (rev A)

<img src="../../docs/renders/rgb-board.png" width="100%" alt="RGB board, 3D render">

Four outputs from one universal jack: each channel drives an LED chain (WS2812 class, JST-SM
pigtail) **or** a hobby servo (3-pin header), never both. Build: `tools/build.sh rgb-board`.

| Item | Value |
|---|---|
| Outline | 75 × 50 mm, 1 mm corners, M3 holes on 67 × 42 mm |
| Layers | 2, 1.6 mm, 1 oz; GND poured on both; 5 V bus on the back |
| Assembly | none: through-hole, hand-soldered (~85 joints) |

## Circuit

- **RJ45 (universal jack):** pins 1/3/4/7 = SIG 1–4, 2/5 = GND, 8 = EN. Pin 6 (BENCH) is left
  open: grounding it would start bench mode.
- **Buffer U1, SN74HCT241N:** the half with the active-high enable drives the channels, enabled
  by EN, so outputs stay off until the node's watchdog turns EN on. HCT, so 3.3 V reads high at
  5 V. The other half is disabled with its inputs grounded.
- **Per channel:** 330 Ω series resistor, 10 kΩ pull-down (strips dark and servos still while EN is
  off), servo header **S + −** and strip pads **D + −**.
- **5 V:** XT30 IN (male) and OUT (female) wired straight through; a 5 A PTC (F1) and 680 µF
  (C1) on this board's own feed. Check the PTC against the strips and servos fitted.
- **EN light (green):** on when the outputs are enabled.
- Power the 5 V before the node, so the buffer is never fed only through its inputs.
- **The XT30 − must always be connected:** the RJ45 ground joins the 5 V ground here (the strip data
  needs it), so without it the strips' return current goes through the patch cable.
