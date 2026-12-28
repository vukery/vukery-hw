# Proximity rollover switch, through-hole (rev A, draft)

<img src="../../docs/renders/proximity-rollover-switch-tht.png" width="100%" alt="Proximity rollover switch, through-hole, 3D render">

The hand-soldered version of the [proximity rollover switch](../proximity-rollover-switch/): the
same idea (it senses the steel ball **through the playfield**, screwed under ½" plywood with no
hole or notch, and reports it like a closed rollover switch), with every part through-hole so it
can be built at home from bare boards. The SMT board stays as it is, for factory assembly.

Status: **rev A designed, on hold** (the assembled SMT board is cheaper for now). It passes ERC,
DRC and schematic parity, but **has not had a pre-order review**: before ordering, bring over the
SMT board's review fixes (a PTC on the board's own branch, a TVS after it, the 12 V sense after
the fuse) and review it the same way ([SMT review](../proximity-rollover-switch/REVIEW.md)).
Firmware: [firmware/prox-tht](../../firmware/prox-tht/) (detection tested on a computer; the chip
code is not yet compiled or run). Rev A is a test batch: it proves the reach through 13 mm of ply
before any are fitted to a game.

| Item | Value |
|---|---|
| Parts | 22, all through-hole, on a 2.54 mm grid or wider: **87 solder joints** a board |
| Parts cost | about $7 a board at 5 boards (`bom/PROX-THT.md`); the AVR is $2.58 of it |
| Outline | 98 × 33 mm (33 mm wide at most: 35 is the limit), four #4 wood-screw holes |
| Build | `tools/build.sh proximity-rollover-switch-tht` (needs Freerouting) |
| Power | 12 V on **XT30** IN and OUT, wired straight through so one feed chains every rollover |
| Output | 2 wires to a switch board: SW (pulled low = ball) and GND |
| Programming | 5-pin header (GND, 5V, UPDI, TX, RX) and a USB-serial adapter: `make -C firmware/prox-tht flash PORT=...` |

## How it senses

- **Coil + oscillator:** the sensing coil and two 1 nF C0G capacitors make a resonant circuit,
  kept oscillating by one gate of a 74HCU04 (unbuffered inverter, a Pierce oscillator: 1 MΩ bias,
  1 kΩ into the tank). Two more gates square its output for the micro. A steel ball near the coil
  lowers its inductance a little and raises the frequency.
- **Timing, in hardware:** the AVR32DA28's TCA0 counts oscillator cycles; every batch of them
  (about 0.5 ms) it makes TCB0 capture the time at 24 MHz and start again. Captures follow each
  other with no gap, so a sum of them is exact to one tick, and no interrupt delay gets in.
- **Deciding:** the detection is shared with the SMT board (`firmware/prox/prox_sense.c`): it
  follows the slow baseline, so every board calibrates itself, and a ball is a fast rise above it.
  The 24 MHz clock is half the SMT board's 48, so it sums 8 samples (4 ms) instead of 4 to keep the
  same 10 ppm step.
- **The coil is etched on the board**, exactly as on the SMT board: a spiral 28 mm across, 16 turns
  on each copper layer. The two layers meet at the centre through **NT1, two plated holes joined in
  copper**: nothing to fit there. No copper pour within 3 mm of the coil, and no parts or solder
  joints under it, so that end of the board sits flat on the wood.

## Circuit

- **Power:** XT30 IN (male) and OUT (female) straight through. From the 12 V line a 1N5819
  blocks reverse polarity, then a 78L05 makes 5 V for the AVR and the inverter.
- **Feed the chain from a protected output:** the 12 V for every rollover on the chain passes
  through each board on a 1.2 mm track. Feed it from a fused or PTC output of **1.1 A or less**
  (the core power board's NODE or 12 V AUX outputs), never straight off a power supply, so a short
  anywhere on the chain trips that instead of heating a lead or track under the playfield.
- **Output:** a 2N7000 pulls SW to ground while a ball is seen (60 V; the node's 4.7 kΩ pull-up
  sets the current). 100 kΩ holds it off while the AVR starts or is being programmed. A red LED
  lights with it, for setting up.
- **PROG header:** GND, 5V, UPDI, TX, RX. The 5V pin powers the board from the adapter through a
  second 1N5819 (about 4.7 V), so it can be programmed on the bench without 12 V. TX/RX are the AVR's
  serial port at 115200: `info`, `live`, `recal`, `thr` (see the firmware README).

## Building one

1. Solder the low parts first (resistors, capacitors, diodes upright as drawn), then the two DIPs
   (pin 1 by the notch on the silkscreen), the TO-92s (flat face as drawn), the LED (flat side =
   cathode, by the square pad), and the connectors last.
2. **Trim every lead flush** on the back: that side goes against the playfield.
3. Program it (firmware README), then check `info` shows the oscillator frequency.

The DIPs can go in sockets if you like (same footprint); soldered in is better against vibration.

## To prove with rev A

- Reach: a ball on ½" ply over the coil, centred and off-centre, at playfield speed.
- False triggers: flippers, slings and pops firing nearby; a ball passing in the next lane.
- Stability from a cold start to a warm machine.
- That TCA0 counts PA2's edges through the event system as set up (the one part of the timing not
  checked against hardware yet), and the oscillator frequency with this coil (expected about 2 MHz).
- The board's tilt: the coil end sits flat, but the solder joints at the other end lift it a little.
  If that costs reach, a washer under the two far screws evens it out.
