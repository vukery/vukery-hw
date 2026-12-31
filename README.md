# vukery-hw

Open, low-cost pinball controller hardware for [vukery](https://github.com/vukery/vukery). MIT.
The focus is affordability and builder happiness.

An ESP32-S3 **node board** sits in the machine and talks to small **component boards** over
ordinary network patch cables: one cable carries one group of 4 signals (or 7 switches). Nodes
chain to each other over CAN. Every component board is the same size, so one bracket fits all.

| Board | Size | What it does | Status |
|---|---|---|---|
| [Switch board](boards/switch-board/) | 75 × 50 mm | 7 switches + ground on screw terminals; opto 12 V terminals | rev A: checks clean, not ordered |
| [RGB board](boards/rgb-board/) | 75 × 50 mm | 4 LED chains or servos, outputs off until enabled | rev A: checks clean, not ordered |
| [Driver board](boards/driver-board/) | 75 × 50 mm | 4 low-side channels for coils, flashers, motors or GI | rev A: checks clean, not ordered |
| [Node board](boards/node-board/) | 100 × 100 mm | ESP32-S3, 4 switch jacks, 5 universal jacks, chain IN/OUT; 12 V in | rev A: in progress |
| [Core power board](boards/core-power-board/) | 100 × 100 mm | 48 V coil and logic inputs, coil bank, coin-door interlock, 12 V shared out | rev A: checks clean, not ordered |
| [Rails board](boards/rails-board/) | 100 × 100 mm | optional: 5 V LEDs, 6.3 V GI, 5 V servos from 12 V; 24 V from 48 V; fused 12 V out | rev A: checks clean, not ordered |
| [Remote rail](boards/remote-rail/) | 75 × 50 mm | power hub elsewhere in the game: HIGH / MID / LOW in, 3 + outputs each and GND; the fuse picks each channel's source | rev A: checks clean, not ordered |
| [Proximity rollover switch](boards/proximity-rollover-switch/) | 86 × 33 mm | senses the ball through ½" plywood; acts as a rollover switch; flashed through a WCH-LinkE | rev A: checks clean, not ordered |
| [Proximity rollover switch, through-hole](boards/proximity-rollover-switch-tht/) | 98 × 33 mm | the same, every part through-hole for building at home; programmed with a USB-serial adapter | rev A: checks clean, not ordered |

All boards are through-hole for now, made to be hand-soldered, except the proximity rollover
switch, which is factory-assembled surface-mount (its through-hole version is hand-soldered too). The component boards share
one M3 hole pattern, 67 × 42 mm, so one bracket fits them all; the node has its own (92 × 92 mm).

<table>
<tr><td align="center"><a href="boards/switch-board/"><img src="docs/renders/switch-board.png" width="400" alt="Switch board, 3D render"></a><br>Switch board</td><td align="center"><a href="boards/rgb-board/"><img src="docs/renders/rgb-board.png" width="400" alt="RGB board, 3D render"></a><br>RGB board</td></tr>
<tr><td align="center"><a href="boards/driver-board/"><img src="docs/renders/driver-board.png" width="400" alt="Driver board, 3D render"></a><br>Driver board</td><td align="center"><a href="boards/node-board/"><img src="docs/renders/node-board.png" width="400" alt="Node board, 3D render"></a><br>Node board</td></tr>
<tr><td align="center"><a href="boards/core-power-board/"><img src="docs/renders/core-power-board.png" width="400" alt="Core power board, 3D render"></a><br>Core power board</td><td align="center"><a href="boards/rails-board/"><img src="docs/renders/rails-board.png" width="400" alt="Rails board, 3D render"></a><br>Rails board</td></tr>
<tr><td align="center"><a href="boards/remote-rail/"><img src="docs/renders/remote-rail.png" width="400" alt="Remote rail, 3D render"></a><br>Remote rail</td><td align="center"><a href="boards/proximity-rollover-switch/"><img src="docs/renders/proximity-rollover-switch.png" width="400" alt="Proximity rollover switch, 3D render"></a><br>Proximity rollover switch</td></tr>
<tr><td align="center"><a href="boards/proximity-rollover-switch-tht/"><img src="docs/renders/proximity-rollover-switch-tht.png" width="400" alt="Proximity rollover switch, through-hole, 3D render"></a><br>Proximity rollover switch, through-hole</td><td></td></tr>
</table>

Rendered in KiCad's 3D viewer from one camera by `tools/renders.sh`; each board fills its frame, so
sizes are not to scale. Parts KiCad has no 3D model for (the RJ45 jacks, XT30s, fuse clips,
heatsinks, toroids and a few more) are simple stand-ins at their real size, made by
`tools/models3d.py`.

## Status: designed, not yet proven

No board has been built yet. Everything below is how the boards are designed to behave; none of it
has been measured on real hardware, and **nothing here should go into a machine until the tests
listed are done and their results published here.**

**Coil safety**
- *What the hardware does:* every driver's gate drivers run from EN, and with EN off they are
  unpowered and 10 kΩ pulls each gate low. EN is live only while two things hold:
  - the node's **watchdog** (a CD4538 one-shot) keeps getting retriggered by the firmware. If the
    firmware stops, or the pin sticks high or low, EN drops within about 50 ms.
  - the **enable loop** through every node is closed. A pulled chain cable, the coin door or an
    e-stop opens it, and EN drops on every node.
- On the core power board the coin-door interlock disconnects the coil bank from the coil outputs,
  so an open door means no 48 V at the coils. Each coil output and each driver board has a fuse.
- *What it does not do:* nothing in hardware limits how long one coil stays on. The watchdog
  catches firmware that stops, not firmware that keeps running with a coil held on. The maximum
  pulse time per coil, and releasing every coil when the host goes quiet, are firmware jobs. Until
  that firmware is tested on hardware, the fuses are the last line of defence.
- *To prove:* EN drop time when the watchdog stops or the loop opens; coil outputs at 0 V with the
  door open; a forced stuck-on coil caught by firmware before it overheats, with the fuse as backup.

**CAN communication**
- *Designed:* MCP2562 transceivers, a 120 Ω terminator by jumper at each end of the chain.
- *To prove:* timing and dropped frames with several nodes busy at once (switch storms, many
  coils firing together), and behaviour when a node drops off the bus.

**Power distribution**
- *Designed:* the core power board is the machine's single ground point; inputs have fuses, TVS
  diodes and inrush limiters; 12 V branches have resettable fuses; driver boards join node ground
  to power ground where the gate drivers need it.
- *To prove:* inrush at power-on, ground noise while coils fire, and fuse ratings against real
  coil loads.

**Firmware**
- *Written:* the node firmware's v0 ([firmware/](firmware/README.md)) enforces a maximum pulse
  time and hold limit per coil, keeps every output off until it is configured, releases every coil
  when the host goes quiet for 250 ms, and toggles the watchdog only while that holds. Each of
  these has a test that runs on a computer.
- *To prove:* the firmware has not run on a board or driven a physical pinball mechanism yet.
  Bench tests come first: one board and one coil, then a full test rig, before any machine.

**Serviceability**
- *Designed:* every node reads its node number from a 4-way DIP switch, and boards connect by
  patch cables and screw terminals. Replacing a node should mean setting the same number and
  plugging the cables back in, with the game's configuration kept on the host rather than in the node.
- *To prove:* a node swapped in a working setup with no other changes.

## Wiring: power and ground

- **One star point.** Every supply's negative meets at one place, the core power board. Power
  returns go back there on wires sized for their current, directly or through a remote rail's
  ground; several voltages may share that common ground.
- **Every board's XT − is connected.** Driver, RGB and node boards join the network cable's ground
  to their power ground (the logic needs the reference), so a board run without its XT − sends its
  return current through the patch cable.
- **Switch and logic grounds stay in their cables.** A switch jack carries 7 switches and their own
  ground, so switch current never shares a path with coil or lamp returns.
- **AC lamp circuits** (GI straight from a transformer winding) are their own circuit, off the DC
  ground.

## Layout

```
boards/<board>/   KiCad project, gen.py (its generator) and README.md (its spec)
production/       released fab files, one folder per board and revision
bom/              machine BOMs (COMBAT first)
firmware/         node firmware (ESP-IDF, C) and its protocol; firmware/prox/ and prox-tht/ for the rollover switches
tools/            kigen.py (shared generator helpers), build.sh, release.sh, combat_bom.py, prox_bom.py, flash.py, prox_flash.py
```

## Build

Needs KiCad 10 at `/Applications/KiCad`, and Freerouting 2.6 at
`~/Applications/freerouting/` for boards with autorouted logic (Java 21+). The node board takes
~10 minutes to route; an unchanged board reuses the last route from `out/route/`.

```sh
tools/build.sh driver-board     # generate, ERC, DRC, Gerbers, BOM, PDFs, renders -> boards/driver-board/out/
python3 tools/combat_bom.py     # roll every board's parts list into bom/COMBAT.md
```

Each board is generated from its `gen.py`: a hand edit in KiCad is lost on the next build, so
make changes in the generator. Rebuilding an unchanged generator writes identical files.

## Ordering a board

```sh
tools/release.sh switch-board   # builds clean, copies the files to production/switch-board/rev-A/
```

Then commit and tag as it prints (`switch-board-revA`). Upload the `*-gerbers.zip` to JLCPCB:
2 layers, 1.6 mm, HASL lead-free, black mask, white silk, no assembly. A released revision is
never overwritten: bump `REV` in `gen.py` for the next one, and add it to `CHANGELOG.md`.

## Licence

MIT, like the rest of vukery. Inspired by and building around great ideas from FAST Pinball, OPP,
CobraPin and the homebrew community. Written from scratch: no design files copied.
