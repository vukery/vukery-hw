# Remote rail (rev A, draft)

A power hub for somewhere else in the game. One bundle runs from the power boards to it, and the
boards nearby take their power from its screw terminals instead of each running a lead back.

Status: **spec only, not designed yet.**

| Item | Value |
|---|---|
| Outline | about 100 × 75 mm, M3 holes in the corners |
| Assembly | none: through-hole, hand-soldered |
| Channels | **HIGH**, **MID**, **LOW**: bring your own voltage on each (5–50 V) |

## Channels

Each channel is whatever its builder feeds it: HIGH might be 48 V coil power, 24 V or 12 V; MID
12 V or 5 V; LOW 5 V. Two channels can carry the same voltage (two 5 V lines, say).

| Channel | Input | Outputs | Fuse |
|---|---|---|---|
| HIGH | XT60 male | 4 × 2-way 5.08 mm screw terminal (+ and −) | one 5×20, value per use |
| MID | XT60 male | 4 × 2-way | one 5×20 |
| LOW | XT30 male | 4 × 2-way | one 5×20 |

- **One fuse per channel** feeds all four of its outputs.
- **A live light per channel** that works at any voltage from 5 to 50 V (a constant-current LED
  driver, not a resistor sized for one voltage).
- Coil power on HIGH must come from the core power board's coil outputs, after the coin-door
  interlock, never straight from the supply.

## Choosing a channel's source: the fuse is the selector

A lower channel can share the line above it instead of having its own input. The **channel's
fuse chooses**: three fuse clips sit in a row, the channel in the middle, its own input on one
side and the line above on the other. The fuse spans the middle clip and one side. The middle clip
holds one fuse end only, so **a channel can never be fed from two sources at once**, even with
both inputs plugged in at different voltages; the unused input is simply disconnected.

| Channel | Fuse toward one side | Fuse toward the other |
|---|---|---|
| HIGH | own input | (no other source) |
| MID | own input | HIGH |
| LOW | own input | the **LOW source** selector below |
| LOW source | MID | the local 5 V |

Sharing only goes downward: a channel can take the line above it, never the line below. Move a
fuse with the power off.

## Local 5 V

A through-hole buck regulator (LM2576HV family, rated to 60 V in, about 3 A) fed from MID makes
5 V, one of LOW's sources. It survives whatever MID carries, up to 48 V; it needs MID at 8 V or more
to hold 5 V. It can be left unfitted when LOW always has its own input.

## Check before ordering

- The middle clip of each selector row must take a fuse from either side: clips without an end
  stop, or a footprint that turns it to suit.
- Clip and terminal current ratings against the heaviest use (coil power on HIGH).
- Silkscreen that makes the selector obvious: which side is which source, at a glance.
