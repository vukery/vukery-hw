# vukery-hw

An open-hardware pinball controller for [vukery](https://github.com/vukery/vukery): one board
with RP2350B processors, the power, fuses, drivers and connectors. Every coil driver has a spare
through-hole footprint, so an owner can solder in a replacement.

Rev A aims for 77 direct switches (no matrix) plus a 7-input aux bank, 40 coil channels (up to 32 fitted), 192 RGB LEDs and 64
single-colour lamps. Switches are wired over RJ45, RGB LEDs on JST-SM pigtails. Coil power has
bulk filtering and a hardware watchdog that cuts it unless the host is alive. The target is under
$75 to build and $100 to sell.

Written from scratch, with ideas learned from OPP, CobraPin and FAST Pinball.

**Status: planning.** Nothing to build yet.

## Licence

MIT, like the rest of vukery.
