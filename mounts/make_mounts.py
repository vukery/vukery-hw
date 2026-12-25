"""Printable mounts for the vukery-hw boards.

  mount_75x50.stl    switch, RGB and driver boards (M3 holes on 67 x 42 mm)
  mount_100x100.stl  node, core power and rails boards (M3 holes on 92 x 92 mm)
  side_75x50.stl, side_100x100.stl   the same boards standing on edge (L-bracket, foot on the wood)
  side_tall_75x50.stl                switch board (any 75 x 50) standing on its short edge

Run:  python make_mounts.py   (needs: pip install manifold3d trimesh numpy)
All sizes in mm. Hole patterns are read from boards/*/ *.kicad_pcb (edge 4 mm in from each side).

How it goes in: screw the mount to the wood first (#6 flat-head wood screws, under the board),
then screw the board onto the standoffs with M3 x 6 screws into M3 heat-set inserts.
Print flat, PLA or PETG, 3 walls, 25 % infill, no supports.
"""
import os

import numpy as np
import trimesh
from manifold3d import Manifold

OUT = os.path.dirname(os.path.abspath(__file__))
SEG = 64

PLATE = 3.0          # base plate thickness
CLEAR = 8.0          # gap between the plate top and the board's underside (through-hole leads)
RAIL = 9.0           # width of the frame rails
STANDOFF_OD = 7.0    # = the boards' 7 mm mounting-hole keep-out, so nothing below the board is touched
INSERT_D = 4.0       # hole for a common M3 heat-set insert (M3 x 5.7, ~4.2 mm OD)
INSERT_DEPTH = 6.0
WOOD_CLEAR = 4.0     # #6 wood screw shank clearance
WOOD_HEAD = 7.6      # #6 flat head, 82 deg countersink
TIE_W, TIE_L = 2.4, 5.0   # zip-tie slot (ties up to ~4.8 mm wide)
CORNER_R = 1.0       # matches the boards' 1 mm corners


def cyl(h, r1, r2=None):
    return Manifold.cylinder(h, r1, r1 if r2 is None else r2, SEG)


def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rounded_rect(w, h, t, r):
    core = box(r, 0, 0, w - r, h, t) + box(0, r, 0, w, h - r, t)
    for x, y in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        core += cyl(t, r).translate([x, y, 0])
    return core


def countersink(x, y):
    """#6 flat-head wood screw from the top: shank through, 82 deg cone at the top face."""
    depth = (WOOD_HEAD - WOOD_CLEAR) / 2 / np.tan(np.radians(41))
    return (cyl(PLATE + 2, WOOD_CLEAR / 2).translate([x, y, -1])
            + cyl(depth + 0.01, WOOD_CLEAR / 2, WOOD_HEAD / 2).translate([x, y, PLATE - depth])
            + cyl(1, WOOD_HEAD / 2).translate([x, y, PLATE]))


def mount(w, h, inset, screws, ties, braces=()):
    """w x h board, M3 holes `inset` from each edge; screws/ties are (x, y[, rotate]) points."""
    plate = rounded_rect(w, h, PLATE, CORNER_R)
    window = box(RAIL, RAIL, -1, w - RAIL, h - RAIL, PLATE + 1)
    for b in braces:
        window -= b
    m = plate - window
    holes = [(inset, inset), (w - inset, inset), (inset, h - inset), (w - inset, h - inset)]
    for x, y in holes:
        # standoff with a flared foot so it doesn't snap off the plate
        m += cyl(PLATE + CLEAR, STANDOFF_OD / 2).translate([x, y, 0])
        m += cyl(2.0, STANDOFF_OD / 2 + 2.0, STANDOFF_OD / 2).translate([x, y, PLATE])
        m -= cyl(INSERT_DEPTH + 0.01, INSERT_D / 2).translate([x, y, PLATE + CLEAR - INSERT_DEPTH])
        m -= cyl(PLATE + CLEAR, 1.7).translate([x, y, -1])   # through-hole: pushes out a bad insert
    for x, y in screws:
        m -= countersink(x, y)
    for x, y, along_x in ties:
        sx, sy = (TIE_L, TIE_W) if along_x else (TIE_W, TIE_L)
        m -= box(x - sx / 2, y - sy / 2, -1, x + sx / 2, y + sy / 2, PLATE + 1)
    return m ^ rounded_rect(w, h, PLATE + CLEAR, CORNER_R)   # trim the feet to the board outline


LIFT = 5.0       # side mounts: board's lower edge above the wood (connectors overhanging the edge)
FOOT = 18.0      # side mounts: depth of the screw foot behind the plate


def chins(w, h, inset, low_webs):
    """Side mounts print with the foot on the bed, so the standoffs stick out sideways.
    Give each a 45 deg pointed underside (no supports needed); the lower two get a web to the foot."""
    r = STANDOFF_OD / 2
    m = Manifold()
    for x in (inset, w - inset):
        for y in (inset, h - inset):
            sq = box(-r, -r, 0, r, r, CLEAR).rotate([0, 0, 45]).translate([x, y, PLATE])
            m += sq ^ box(x - 2 * r, y - 2 * r, PLATE, x + 2 * r, y, PLATE + CLEAR)
            if y < h / 2 and low_webs:
                m += box(x - 1.5, -LIFT, PLATE, x + 1.5, y, PLATE + CLEAR - 0.6)
            m -= cyl(INSERT_DEPTH + 0.01, INSERT_D / 2).translate([x, y, PLATE + CLEAR - INSERT_DEPTH])
            m -= cyl(PLATE + CLEAR, 1.7).translate([x, y, -1])
    return m ^ box(0, -LIFT, 0, w, h, PLATE + CLEAR)   # keep the chins inside the board's width


def side_mount(w, h, inset, ties, braces, gussets_x, screws_x, gusset_h):
    """The flat frame stood on its long edge: plate vertical, standoffs facing forward (-y),
    a foot behind it (+y) with countersunk wood screws, and triangular gussets."""
    flat = mount(w, h, inset, screws=[], ties=ties, braces=braces)
    flat = flat.translate([0, LIFT, 0]) + box(0, 0, 0, w, LIFT + RAIL, PLATE)
    flat += chins(w, h, inset, True).translate([0, LIFT, 0])
    m = flat.rotate([90, 0, 0])                    # (x, y, z) -> (x, -z, y): plate back face at y = 0
    m += box(0, -PLATE, 0, w, FOOT, PLATE)         # foot
    for x in gussets_x:
        tri = Manifold.hull_points([[x, 0, 0], [x, FOOT - 1, 0], [x, FOOT - 1, PLATE], [x, 0, gusset_h],
                                    [x + 3, 0, 0], [x + 3, FOOT - 1, 0], [x + 3, FOOT - 1, PLATE],
                                    [x + 3, 0, gusset_h]])
        m += tri
    for x in screws_x:
        m -= countersink(x, FOOT / 2 + 1.5)
    return m


def save(m, name):
    mesh = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                        faces=np.asarray(mesh.tri_verts), process=False)
    t.export(os.path.join(OUT, name))
    ext = t.bounds[1] - t.bounds[0]
    print(f"{name:22s} {ext[0]:5.1f} x {ext[1]:5.1f} x {ext[2]:4.1f} mm  "
          f"watertight={t.is_watertight}  {t.volume / 1000 * 1.24:.0f} g PLA solid")


# 75 x 50: wood screws mid-way along the long rails; tie slots on the short rails, which
# leave ~3 mm of rail outside each slot, so a tie wraps the rail edge.
c = RAIL / 2
small = mount(75, 50, 4.0,
              screws=[(37.5, c), (37.5, 50 - c)],
              ties=[(c, 25, False), (75 - c, 25, False), (22, c, True), (53, 50 - c, True)])
save(small, "mount_75x50.stl")

# 100 x 100: one wood screw mid-way along each rail, plus a centre cross under the heavy
# boards (the core power board's coil bank stands 52 mm and carries most of its weight).
mid = 50
cross = [box(mid - 5, 0, -2, mid + 5, 100, PLATE + 2), box(0, mid - 5, -2, 100, mid + 5, PLATE + 2)]
big = mount(100, 100, 4.0,
            screws=[(mid, c), (mid, 100 - c), (c, mid), (100 - c, mid), (mid, mid)],
            ties=[(25, c, True), (75, 100 - c, True), (c, 25, False), (100 - c, 75, False)],
            braces=cross)
save(big, "mount_100x100.stl")

# Side mounts: the 75 x 50 boards stand on a long edge (~55 mm tall), the 100 mm boards on any
# edge (~105 mm tall). Gussets sit between the wood screws.
save(side_mount(75, 50, 4.0,
                ties=[(c, 25, False), (75 - c, 25, False)],
                braces=(), gussets_x=[0, 36, 72], screws_x=[18, 57], gusset_h=30),
     "side_75x50.stl")
save(side_mount(100, 100, 4.0,
                ties=[(c, 25, False), (100 - c, 75, False), (75, 100 - c, True)],
                braces=cross, gussets_x=[0, 32, 65, 97], screws_x=[16, 48.5, 81], gusset_h=50),
     "side_100x100.stl")

# Tall side mount for the switch board (fits any 75 x 50 board): stands on a short edge,
# 50 mm along the wood, ~80 mm tall.
save(side_mount(50, 75, 4.0,
                ties=[(c, 37.5, False), (50 - c, 37.5, False)],
                braces=(), gussets_x=[0, 23.5, 47], screws_x=[12, 38], gusset_h=45),
     "side_tall_75x50.stl")
