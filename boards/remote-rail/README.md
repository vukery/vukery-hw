# Remote rail (rev A)

<img src="../../docs/renders/remote-rail.png" width="100%" alt="Remote rail, 3D render">

A power hub for somewhere else in the game, distribution-block style. One bundle runs from the
power boards to it, and the loads nearby take their power from its screw terminals instead of each
running a lead back. Build: `tools/build.sh remote-rail` (needs Freerouting).

Status: **designed, not yet ordered.** ERC and DRC are clean; nothing has been built yet.

| Item | Value |
|---|---|
| Outline | 75 × 50 mm, M3 holes on 67 × 42 mm: the component boards' outline, so the same bracket fits |
| Layers | 2, 1.6 mm, 1 oz; GND poured on both |
| Assembly | none: through-hole, hand-soldered |
| Channels | **HIGH**, **MID**, **LOW**: bring your own voltage on each (5–50 V) |
| Routing | Freerouting; power nets 2.5 mm |

## Channels

Each channel is whatever its builder feeds it: HIGH might be 48 V coil power, 24 V or 12 V; MID
12 V or 5 V; LOW 5 V. Two channels can carry the same voltage (two 5 V lines, say).

| Channel | Input | Outputs (+ only) | Fuse |
|---|---|---|---|
| HIGH | J1, XT60 male | J4, 3 poles | F1, 5×20 |
| MID | J2, XT60 male | J5, 3 poles | F2, 5×20 (selector) |
| LOW | J3, XT30 male | J6, 3 poles | F3, 5×20 (selector) |
| GND | the − of J1–J3 | J7, 2 poles | |

- **One fuse per channel** feeds its three outputs. Size it for the channel's load and wiring.
- **A live light per channel**, from 5 to 50 V: a two-transistor current source (2N5551, 160 V)
  holds each LED at about 3 mA whatever the voltage.
- Coil power on HIGH must come from the core power board's coil outputs, after the coin-door
  interlock, never straight from the supply.

## Ground: + only outputs, common ground

The outputs carry + only, like a distribution block. Loads return to the machine's common ground.

- **One star point:** every supply's negative meets at one place, the core power board. The
  rail's own ground comes in on the − of J1–J3 and goes back there with the feed leads.
- **Every return goes on a wire sized for its current** to the ground bus or to J7. The ground
  wiring carries the sum of all three channels' returns.
- **Every vukery board's XT − must be connected** (driver, RGB, node). A board without it sends its
  return current through the network cable, which is not made for it.
- **J7 (GND, 2 poles)** is for loads with no ground bus close by. It is fed through the board's
  ground pour from J1–J3; heavy returns are better run straight to the ground bus.
- **Switch and logic grounds** (the network cables) are never a power return.
- **AC lamp circuits** (GI straight from a transformer winding) are their own circuit: they don't
  go on this rail or its ground.
- If only HIGH is fed and shared down to MID and LOW, every return comes back through J1's −
  (XT60, about 30 A).

## Choosing a channel's source: the fuse is the selector

A lower channel can share the line above it instead of having its own input. The **channel's fuse
chooses**: three fuse clips sit in a row, the channel in the middle, its own input on the left and
the line above on the right. The fuse spans the middle clip and one side. The middle clip holds
one fuse end only, so **a channel can never be fed from two sources at once**, even with both
inputs plugged in at different voltages; the unused input is simply disconnected.

| Fuse row | Left half (fuse here takes) | Right half (fuse here takes) |
|---|---|---|
| F1 (HIGH) | HIGH IN | (two clips only) |
| F2 (MID) | MID IN | HIGH |
| F3 (LOW) | LOW IN | MID |

The silkscreen names each half's source; the fuse covers the one in use. Sharing only goes
downward. Move a fuse with the power off. 5 V comes from the rails board on LOW's own input (or
from MID, if MID carries 5 V).

## Check before ordering

- **The middle clip of each selector row must take a fuse from either side:** a clip without an
  end stop. The footprint spaces the clips 18.8 mm apart, as Littelfuse 111 pairs are; check a
  5×20 fuse seats both ways in the clips you buy.
- Clip and terminal current ratings against the heaviest use (coil power on HIGH).
- The current J7 can take through the ground pour (not yet worked out).
