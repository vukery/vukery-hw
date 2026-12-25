# Node board (rev A)

<img src="../../docs/renders/node-board.png" width="100%" alt="Node board, 3D render">

The logic board every node uses: an ESP32-S3 DevKitC-1 (N16R8) plugged into two sockets, 4 switch
jacks, 5 universal jacks and the chain. No coil current, no power transistors.
Build: `tools/build.sh node-board` (needs Freerouting; routing takes several minutes).

| Item | Value |
|---|---|
| Outline | 100 × 100 mm, 1 mm corners, M3 holes on 92 × 92 mm (corners) |
| Layers | 2, 1.6 mm, 1 oz; GND poured on both |
| Assembly | none: through-hole, hand-soldered. Fit the parts under the dev board before its sockets |
| Power in | 12 V on an XT30 (male) from the power board's 12 V stage, ~0.3 A typical, 0.65 A worst |

**Rev A has no power on the chain:** each node gets its own 12 V. Chain pins 4/5 are left open
for rev B.

## Jacks

| Jacks | Pins |
|---|---|
| **S1–S4** (back edge), switches | 1–7 = switches 1–7, 8 = GND |
| **P1–P5** (front edge), universal | 1/3/4/7 = SIG 1–4, 2/5 = GND, 6 = BENCH, 8 = EN |
| **CHAIN IN** (back left), **CHAIN OUT** (left edge) | 1/2 = CAN-H/L, 3 = loop out, 6 = loop return, 7/8 = GND, 4/5 = open |

P5 uses GPIO 43–46: outputs only (RGB or driver boards, never inputs).

## Circuit

- **Power:** 750 mA PTC, 1N5819 reverse block, 18 V TVS (a 48 V lead plugged in by mistake clamps
  and trips the PTC), R-78E5.0-1.0 makes 5 V for the dev board and EN. The dev board's own
  regulator makes 3.3 V.
- **Switches (12 V sensing):** each line has a 4.7 kΩ pull-up to 12 V (~2.5 mA through a closed
  contact) and a 10 kΩ series resistor into a CD4021B. The four registers are chained:
  32 bits = 28 switches + the 4-way node-number DIP. CLK and LOAD are lifted to 12 V by two
  2N3904s, **so they are inverted** (firmware drives them active-high). DATA comes back through
  10 k / 3.3 k with a BAT85 clamp to 3.3 V.
- **Universal pins:** 330 Ω in series with every signal.
- **BENCH (pin 6 of P1–P5, all five joined):** 10 kΩ pull-up to 3.3 V and 1 kΩ into GPIO 38. A
  driver board's BENCH switch grounds it to start bench mode (firmware/PROTOCOL.md, rule 7). A
  switch board plugged into a universal jack by mistake would turn it on whenever its switch 6
  closes: one more case for the wrong-jack list below.
- **EN (pin 8 of P1–P5):** a BC327 high-side switch and a 100 mA PTC per jack, ~4.8 V. All five
  turn on together only while the watchdog is satisfied.
- **Watchdog:** a CD4538 one-shot (~47 ms) retriggered by edges on GPIO 0. Stopped, stuck high or
  stuck low, EN drops within ~50 ms. The enable loop drives its reset.
- **Enable loop:** the **HEAD** jumper (first node only) feeds 5 V through 1 kΩ onto loop out; it
  passes through every node; the **END LOOP** jumper (last node only) returns it. Every node reads
  the return: open anywhere (cable pulled, coin door, e-stop wired in place of HEAD) and EN drops
  on every node. It is also read on GPIO 2.
- **CAN:** MCP2562 (5 V bus side, 3.3 V logic). **END CAN** jumper fits the 120 Ω terminator.
- **Lights:** PWR (5 V), RUN (GPIO 47), EN.

| GPIO | Use | GPIO | Use |
|---|---|---|---|
| 0 | watchdog toggle | 39 | LOAD (inverted) |
| 1 | DATA | 40 | CLK (inverted) |
| 2 | enable loop | 41 / 42 | CAN RX / TX |
| 3 | board ID (ADC, 10 k / 10 k) | 47 | RUN light |
| 4–7 | P1 | 15–18 | P2 |
| 8–11 | P3 | 12–14, 21 | P4 |
| 43–46 | P5 (outputs only) | 38 | BENCH (pin 6 of P1–P5) |
| | | 48 | spare |

## Check before ordering

- **Measure the dev board:** the sockets are 25.4 mm apart, centre to centre (Espressif's KiCad
  footprint says 22.86). Also check which header is J1 (3V3 … 5V): it goes on the front row.
- The R-78E5.0-1.0 on the 0.5 A part's footprint; the BC327 and 2N3904 pinouts on TO-92 inline.
- The MIC4427 input limit with its supply off (a driver board plugged into a switch jack).
- **Wrong jacks:** every jack on every board is RJ45, so list what happens for each cable in each
  wrong jack (switch, universal port and chain, on the node and on every other board). Anything
  that puts 12 V, 48 V or EN where it can do damage gets fixed before ordering, not documented.
