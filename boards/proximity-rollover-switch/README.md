# Proximity rollover switch (rev A, draft)

<img src="../../docs/renders/proximity-rollover-switch.png" width="100%" alt="Proximity rollover switch, 3D render">

An accessory board that senses the steel ball **through the playfield**: screwed under ½" plywood,
no hole or notch, it reports a ball rolling over it like a closed rollover switch. One per rollover.

To build one by hand instead, see the [through-hole version](../proximity-rollover-switch-tht/):
the same sensing, every part through-hole.

Status: **rev A designed, not yet ordered.** The board passes ERC and DRC, and has had its
[pre-order review](REVIEW.md) (one item left open:
check rotations in JLC's preview). Rev A is a test batch:
it proves the reach through 13 mm of ply before any are fitted to a game. Firmware:
[firmware/prox](../../firmware/prox/) (tested on a computer, not yet run on a board).

| Item | Value |
|---|---|
| Target cost | under $5 a board, assembled, at 10 boards; about $3 at 30+ |
| Assembly | **factory-assembled** (JLCPCB, surface-mount), unlike the hand-soldered main boards |
| Outline | 86 × 33 mm (33 mm wide at most: 35 is the limit), four #4 wood-screw holes |
| Build | `tools/build.sh proximity-rollover-switch` (needs Freerouting) |
| Power | 12 V on **XT30** IN and OUT, wired straight through so one feed chains every rollover |
| Output | 2 wires to a switch board: SW (pulled low = ball) and GND |
| Flashing | USB-C, no programmer: `python3 tools/prox_flash.py` |
| Ordering | `out/` has the JLC parts list (`*-jlc-bom.csv`) and placement file (`*-jlc-cpl.csv`); check part rotations in JLC's preview |

## How it senses

- **Coil + oscillator:** the sensing coil and a capacitor make a resonant circuit, kept oscillating
  by a single inverter (74LVC1G04). A steel ball near the coil lowers its inductance a little and
  raises the frequency.
- **Counting:** the microcontroller (WCH CH32X035) times the oscillator against its 48 MHz clock
  about 2,000 times a second.
- **Deciding:** the firmware follows the slow baseline (temperature, nearby fixed steel), so every
  board calibrates itself; a ball is a fast rise above it. A few readings in a row are needed to
  report one, with hysteresis on release.
- **The coil is etched on the board:** a spiral 28 mm across at one end, 16 turns on each copper
  layer, the two layers in series through a 0 Ω link (R1) at the centre so their fields add. No
  copper pour within 3 mm of it. The plain back of the board goes against the playfield, the coil
  under the ball's path; trim the through-hole leads flush.

## Circuit

- **Power:** XT30 IN (male) and OUT (female) straight through. The board's own branch goes
  through **F1, a 50 mA resettable fuse**, so a fault on the board trips F1 rather than drawing on
  the chain; after it a 15 V TVS (D3) clamps spikes and wrong voltages (a sustained one trips F1),
  then a reverse-blocking diode and an HT7533 regulator to 3.3 V. USB power runs it too, so it can
  be tested on the bench with only the USB cable.
- **Feed the chain from a protected output:** the 12 V for every rollover on the chain passes
  through each board on a 1.2 mm track. Feed it from a fused or PTC output of **1.1 A or less**
  (the core power board's NODE or 12 V AUX outputs), never straight off a power supply, so a short
  anywhere on the chain trips that instead of heating a lead or track under the playfield.
- **Output:** a 2N7002 pulls SW to ground while a ball is seen (12 V tolerant; the node's 4.7 kΩ
  pull-up sets the current). A red LED lights with it, for setting up.
- **USB-C:** for flashing and for live readings while mounting it (signal and margin). A small
  **BOOT** button holds USB D+ high at power-up to start the chip's built-in USB bootloader (a
  100 kΩ holds D+ low otherwise, so a board on 12 V alone always starts its firmware); it is
  only needed for the first flash or to recover a board. After that the firmware restarts into
  the bootloader on command.

## To prove with rev A

- Reach: a ball on ½" ply over the coil, centred and off-centre, at playfield speed.
- False triggers: flippers, slings and pops firing nearby; a ball passing in the next lane.
- Stability from a cold start to a warm machine.
