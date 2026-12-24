# Remote rail (rev A)

A power hub for somewhere else in the game. One bundle runs from the power boards to it, and the
boards nearby take their power from its screw terminals instead of each running a lead back.
Build: `tools/build.sh remote-rail` (needs Freerouting).

Status: **designed, not yet ordered.** ERC and DRC are clean; nothing has been built yet.

| Item | Value |
|---|---|
| Outline | 100 × 100 mm, M3 holes 4 mm in from each corner |
| Layers | 2, 1.6 mm, 1 oz; GND poured on both |
| Assembly | none: through-hole, hand-soldered |
| Channels | **HIGH**, **MID**, **LOW**: bring your own voltage on each (5–50 V) |
| Routing | Freerouting with net classes: power 3 mm, the regulator's switch node 2 mm on the top layer |
| Height | the heatsink stands about 25 mm |

## Channels

Each channel is whatever its builder feeds it: HIGH might be 48 V coil power, 24 V or 12 V; MID
12 V or 5 V; LOW 5 V. Two channels can carry the same voltage (two 5 V lines, say). All grounds
are joined.

| Channel | Input | Outputs | Fuse |
|---|---|---|---|
| HIGH | J1, XT60 male | J11–J14, down the left edge | F1, 5×20 |
| MID | J2, XT60 male | J21–J24, bottom edge, left half | F2, 5×20 (selector) |
| LOW | J3, XT30 male | J31–J34, bottom edge, right half | F3, 5×20 (selector) |

- **One fuse per channel** feeds all four of its outputs. Size it for the channel's load and
  wiring; the clips and terminals are the limit (check their ratings against the heaviest use).
- **Outputs:** 2-way 5.08 mm screw terminals, wires leaving over the board edge; **+** and **−**
  are marked beside each one.
- **A live light per channel**, and one for the local 5 V, from 5 to 50 V: a two-transistor
  current source (2N5551, 160 V) holds each LED at about 3 mA whatever the voltage. Each light
  sits by its fuse row, with a test point beside it.
- Coil power on HIGH must come from the core power board's coil outputs, after the coin-door
  interlock, never straight from the supply.

## Choosing a channel's source: the fuse is the selector

A lower channel can share the line above it instead of having its own input. The **channel's
fuse chooses**: three fuse clips sit in a row, the channel in the middle, its own input on the
left and the other source on the right. The fuse spans the middle clip and one side. The middle
clip holds one fuse end only, so **a channel can never be fed from two sources at once**, even with
both inputs plugged in at different voltages; the unused input is simply disconnected.

| Fuse row | Left clip | Middle clip | Right clip |
|---|---|---|---|
| F1 | HIGH IN | HIGH | (two clips only) |
| F2 | MID IN | MID | HIGH |
| F3 | LOW IN | LOW | LOW SRC |
| F4 | local 5 V | LOW SRC | MID |

The silkscreen names every clip under it, the channel in brackets. Sharing only goes downward: a
channel can take the line above it, never the line below. Move a fuse with the power off.

## Local 5 V

U1, an LM2576HVT-5 (fixed 5 V, 60 V in, about 3 A), fed from MID: 220 µF 63 V in, SB5100 catch
diode, 220 µH toroid (L1, clamped by a nylon M3 screw through the 3.2 mm hole in its centre),
680 µF out, on an extruded heatsink up the right edge (the tab is GND, so no insulator). It needs
MID at 8 V or more to hold 5 V, and survives whatever MID carries up to 50 V. It reaches LOW only
through F4 (left) and F3 (right).

Leave out U1, HS1, L1, C1, C2, D1, Q41, Q42, R41, R42, D41 and TP4 when LOW always has its own input.

## Check before ordering

- **The middle clip of each selector row must take a fuse from either side:** a clip without an
  end stop. The footprint spaces the three clips 18.8 mm apart, as Littelfuse 111 pairs are; check
  a 5×20 fuse seats both ways in the clips you buy.
- Clip and terminal current ratings against the heaviest use (coil power on HIGH).
- LM2576HVT lead form against the staggered TO-220-5 footprint; the toroid's lead pitch (25.1 mm
  assumed).
