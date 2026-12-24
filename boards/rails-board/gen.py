"""Generate the vukery-hw rails board (rev A): schematic, PCB, routing, pours (MIT).

Optional board for the low-voltage rails a machine needs beyond 48 V and 12 V (D-085). 12 V comes
in from the core power board's RAILS XT60 and feeds three LM2596 buck bays (5 V LEDs, 6.3 V GI,
5 V servos, ~3 A each) and a 5x20-fused 12 V pass-through for a driver board. 48 V comes in on
its own fused terminal and feeds one LM2576HV bay making 24 V (~3 A) for motors and shakers; its
220 uH toroid sits in the middle of the board, clamped by a nylon screw through its centre.
Every output has a fuse (PTC on the regulated ones, 5x20 on 12 V), a green light and a test point.
All through-hole (D-074), 100 x 100 mm (D-082). Spec: README.md in this folder.
High-current paths are routed here by hand and locked; Freerouting routes the rest.
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'rails-board', 'A'
W, D = 100.0, 100.0
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
XT60M = (('Connector_AMASS', 'AMASS_XT60-M_1x02_P7.20mm_Vertical'), 'XT60 male (12 V IN)', 'XT60PW-M',
         'Amass vertical PCB; a male-female XT60 lead from the core board RAILS output')
XT60F = (('Connector_AMASS', 'AMASS_XT60-F_1x02_P7.20mm_Vertical'), 'XT60 female (OUT)', 'XT60PW-F',
         'Amass vertical PCB; verify the part matches the footprint')
XT30F = (('Connector_AMASS', 'AMASS_XT30UPB-F_1x02_P5.0mm_Vertical'), 'XT30 female (5 V LEDs)', 'XT30UPB-F',
         'Amass vertical PCB; matches the RGB board XT30 IN')
TB2 = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'), '2-way 5.08 mm terminal',
       '1715721', 'Phoenix MKDS 1,5/ 2-5,08 (order no. 1715721) or any 5.08 mm, rated >= 8 A')
FUSE48 = (('Fuse', 'Fuseholder_Clip-5x20mm_Littelfuse_111_Lateral_P18.80x5.00mm_D1.17mm_Horizontal'), '5x20 fuse clips, 3.15 A T',
          '01110501Z', 'Littelfuse 111 clips x2; 5x20 slow-blow 3.15 A for the 24 V bay')
FUSE12 = (FUSE48[0], '5x20 fuse clips, <= 5 A', '01110501Z',
          'Littelfuse 111 clips x2; 5x20 slow-blow, value per the driver board load (<= 5 A)')
PTC = (('Capacitor_THT', 'C_Disc_D11.0mm_W5.0mm_P5.00mm'), 'PTC 4 A hold', 'MF-R400',
       'Bourns radial PTC, 4 A hold, 30 V; verify body width against the footprint')
REG = (('Package_TO_SOT_THT', 'TO-220-5_P3.4x3.7mm_StaggerOdd_Lead3.8mm_Vertical'), 'LM2596T-ADJ', 'LM2596TVADJG',
       'onsemi LM2596TVADJG (vertical, staggered leads) or TI LM2596T-ADJ/NOPB; 3 A buck, 150 kHz; verify lead form')
REG24 = (REG[0], 'LM2576HVT-ADJ', 'LM2576HVT-ADJ/NOPB', 'TI LM2576HV, 60 V in, 3 A buck, 52 kHz; keep the 48 V supply <= 52 V')
HS = (('Heatsink', 'Heatsink_AAVID_576802B03900G'), 'TO-220 clip heatsink', '576802B03900G',
      'Boyd/Aavid 5768 plug-in, 27 C/W; solder tab to GND (the regulator tab is GND)')
HS24 = (('Heatsink', 'Heatsink_AAVID_Extruded_531002B02500G_34.9x12.7mm_H25.4mm'), 'TO-220 heatsink 13.4 C/W', '531002B02500G',
        'Boyd/Aavid 5310 extruded, 25.4 mm tall; regulator bolted to the web with an M3 screw; no insulator needed (the tab is GND)')
L33 = (('vukery', 'L_Toroid_Vertical_L17.3mm_W10.4mm_P7.37mm_Bourns_2000'), '33uH 3.5A', '2000-330-V-RC',
       'Bourns 2000 series toroid, 33 uH, 3.5 A, 54 mOhm, vertical mount (the -H horizontal part is factory-order only)')
L220 = (('Inductor_THT', 'L_Toroid_Horizontal_D28.0mm_P25.10mm_Bourns_2200'), '220uH 4.4A', '2200LL-221-H-RC',
        'Bourns 2200 series toroid, 220 uH, 4.4 A, 63 mOhm; verify lead pitch; nylon M3 screw + washer through the centre')
CIN = (('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm'), '470uF 25V low ESR', 'EEU-FR1E471',
       'Panasonic FR or any low-ESR 470 uF 25 V, 10 mm, ripple >= 1.5 A')
COUT = (('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm'), '680uF 25V low ESR', 'ERF1EM681G16OT',
        'AISHI ERF 680 uF 25 V 10 x 16 (LCSC C106522), Nichicon UHE1C681MPD, or any low-ESR 680 uF >= 16 V, 10 mm, 5 mm pitch')
CIN24 = (('Capacitor_THT', 'CP_Radial_D12.5mm_P5.00mm'), '220uF 63V low ESR', 'EEU-FR1J221L',
         'Panasonic FR 10 x 20, 1.5 A ripple at 100 kHz; or any low-ESR 220 uF >= 63 V, <= 12.5 mm, 5 mm pitch, ripple >= 1.5 A')
COUT24 = (('Capacitor_THT', 'CP_Radial_D12.5mm_P5.00mm'), '470uF 35V low ESR', 'EEU-FR1V471',
          'Panasonic FR or any low-ESR 470 uF 35 V, <= 12.5 mm')
SB40 = (('Diode_THT', 'D_DO-201AD_P5.08mm_Vertical_AnodeUp'), 'SB540', 'SB540_AY_10001', 'PANJIT SB540 (or MDD SR540), 5 A 40 V Schottky catch diode, upright')
SB100 = (('Diode_THT', 'D_DO-201AD_P5.08mm_Vertical_AnodeUp'), 'SB5100', 'SB5100_AY_10001', 'PANJIT SB5100 (or MDD SR5100), 5 A 100 V Schottky catch diode, upright')
TVS48 = (('Diode_THT', 'D_DO-15_P5.08mm_Vertical_AnodeUp'), 'P6KE56A', 'P6KE56A', '47.8 V stand-off TVS, 600 W, upright')
TVS12 = (('Diode_THT', 'D_DO-15_P5.08mm_Vertical_AnodeUp'), 'P6KE16A', 'P6KE16A', '13.6 V stand-off TVS, 600 W, upright')
R04 = ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical')
RES = lambda v, mpn, note='Yageo 1 % 1/4 W metal film, upright': (R04, v, mpn, note)
LEDG = (('LED_THT', 'LED_D3.0mm'), 'LED green 3 mm', '204-10SYGD/S530-E2', 'Everlight green diffused 3 mm, or any 3 mm green')
LEDR = (('LED_THT', 'LED_D3.0mm'), 'LED red 3 mm', '204-10SDRD/S530-A3-L', 'Everlight red diffused 3 mm, or any 3 mm red')
TP = (('TestPoint', 'TestPoint_Keystone_5010-5014_Multipurpose'), 'test point', '5010', 'Keystone 5010 red (5011 black for GND)')
TPK = (TP[0], 'test point GND', '5011', 'Keystone 5011 black')

# net classes (also written to the project file): name -> (track mm, clearance mm, nets, top layer only)
CLASSES = {
    'HI': (3.5, 0.3, ['/+12V', '/OE'], False),
    'PWR': (2.0, 0.3, ['/V48', '/V48F', '/SW*', '/VO*', '/OA', '/OB', '/OC', '/OD'], True),
}
PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3]}

# the four buck bays: (letter, input net, regulator, heatsink, inductor, Cin, Cout, diode, top R, LED R, output part, output pins)
BAYS = {
    1: ('A', '+12V', REG, HS, L33, CIN, COUT, SB40, RES('3.09k', 'MFR-25FBF52-3K09'), RES('1.5k', 'MFR-25FBF52-1K5'),
        XT30F, {'1': 'GND', '2': 'OA'}),
    2: ('B', '+12V', REG, HS, L33, CIN, COUT, SB40, RES('4.12k', 'MFR-25FBF52-4K12'), RES('2.2k', 'MFR-25FBF52-2K2'),
        XT60F, {'1': 'GND', '2': 'OB'}),
    3: ('C', '+12V', REG, HS, L33, CIN, COUT, SB40, RES('3.09k', 'MFR-25FBF52-3K09'), RES('1.5k', 'MFR-25FBF52-1K5'),
        TB2, {'1': 'OC', '2': 'GND'}),
    4: ('D', 'V48F', REG24, HS24, L220, CIN24, COUT24, SB100, RES('18.7k', 'MFR-25FBF52-18K7'), RES('10k', 'MFR-25FBF52-10K'),
        XT60F, {'1': 'GND', '2': 'OD'}),
}
R1K = RES('1k', 'MFR-25FBF52-1K')

# ref: (part, symbol lib, symbol name, pin nets)
PARTS = {
    'J1': (XT60M, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': '+12V'}),
    'J2': (TB2, 'Connector', 'Screw_Terminal_01x02', {'1': 'V48', '2': 'GND'}),
    'F1': (FUSE48, 'Device', 'Fuse', {'1': 'V48', '2': 'V48F'}),
    'D1': (TVS48, 'Device', 'D_Zener', {'1': 'V48F', '2': 'GND'}),
    'R1': (RES('22k', 'MFR-25FBF52-22K'), 'Device', 'R', {'1': 'V48F', '2': 'L48'}),
    'D2': (LEDR, 'Device', 'LED', {'1': 'GND', '2': 'L48'}),
    'D3': (TVS12, 'Device', 'D_Zener', {'1': '+12V', '2': 'GND'}),
    'TP1': (TP, 'Connector', 'TestPoint', {'1': '+12V'}),
    'TP2': (TPK, 'Connector', 'TestPoint', {'1': 'GND'}),
}
for n, (X, vin, reg, hs, ind, cin, cout, dio, rtop, rled, out, opins) in BAYS.items():
    o = 'O' + X
    PARTS.update({
        'U%d' % n: (reg, 'Regulator_Switching', 'LM2576HVT-12' if n == 4 else 'LM2596T-12',
                    {'1': vin, '2': 'SW%d' % n, '3': 'GND', '4': 'FB%d' % n, '5': 'GND'}),
        'HS%d' % n: (hs, 'Mechanical', 'Heatsink_Pad', {'1': 'GND'}),
        'L%d' % n: (ind, 'Device', 'L', {'1': 'SW%d' % n, '2': 'VO%d' % n}),
        'C%d1' % n: (cin, 'Device', 'C_Polarized', {'1': vin, '2': 'GND'}),
        'C%d2' % n: (cout, 'Device', 'C_Polarized', {'1': 'VO%d' % n, '2': 'GND'}),
        'D%d1' % n: (dio, 'Device', 'D_Schottky', {'1': 'SW%d' % n, '2': 'GND'}),
        'R%d1' % n: (rtop, 'Device', 'R', {'1': 'VO%d' % n, '2': 'FB%d' % n}),
        'R%d2' % n: (R1K, 'Device', 'R', {'1': 'FB%d' % n, '2': 'GND'}),
        'RT%d' % n: (PTC, 'Device', 'Polyfuse', {'1': 'VO%d' % n, '2': o}),
        'R%d3' % n: (rled, 'Device', 'R', {'1': o, '2': 'LED' + X}),
        'D%d2' % n: (LEDG, 'Device', 'LED', {'1': 'GND', '2': 'LED' + X}),
        'TP%d' % (n + 2): (TP, 'Connector', 'TestPoint', {'1': o}),
        'J%d' % (n + 2): (out, 'Connector_Generic' if out is not TB2 else 'Connector',
                          'Conn_01x02' if out is not TB2 else 'Screw_Terminal_01x02', opins),
    })
# E: 12 V pass-through on a 5x20 fuse
PARTS.update({
    'F2': (FUSE12, 'Device', 'Fuse', {'1': '+12V', '2': 'OE'}),
    'R53': (RES('4.7k', 'MFR25SFTF52-4K7'), 'Device', 'R', {'1': 'OE', '2': 'LEDE'}),
    'D52': (LEDG, 'Device', 'LED', {'1': 'GND', '2': 'LEDE'}),
    'TP7': (TP, 'Connector', 'TestPoint', {'1': 'OE'}),
    'J7': (XT60F, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'OE'}),
})

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw rails board', REV, '12 V in: 5 V LEDs, 6.3 V GI, 5 V servos, 12 V out; 48 V in: 24 V out')
sy = {}
for i, (ref, (part, lib, name, nets)) in enumerate(PARTS.items()):
    x, y = 30 + (i % 10) * 26, 30 + (i // 10) * 28
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=nets)
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 30 + i * 15, 250, in_bom=False)
      for i in range(4)]
for n, (net, x) in enumerate([('+12V', 100), ('V48F', 130), ('GND', 160)], 1):
    s.power_flag(net, x, 265, n)
s.text('Vout = 1.23 V x (1 + Rtop / 1k): A 5.03 V, B 6.30 V, C 5.03 V, D 24.2 V. Both 1 % metal film.', 30, 275)
s.text('Bays A-C run from 12 V (LM2596, 150 kHz); bay D from 48 V (LM2576HV, 60 V max: keep the supply <= 52 V).', 30, 280)
s.text('The regulator tabs are GND, so the heatsinks are GND too. L4 is held by a nylon screw through its centre.', 30, 285)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
# the regulator + heatsink pairs carry their own split courtyards and the toroid its clamp hole,
# so those footprints differ from the library on purpose
import json
_pro = os.path.join(HERE, NAME + '.kicad_pro'); _j = json.load(open(_pro))
_j['board']['design_settings']['rule_severities'] = {'lib_footprint_mismatch': 'ignore'}
_ns = _j['net_settings']; _base = _ns['classes'][0]
for _c, (_w, _cl, _pats, _top) in CLASSES.items():
    _ns['classes'].append(dict(_base, name=_c, track_width=_w, clearance=_cl, via_diameter=1.2, via_drill=0.6, priority=0))
_ns['netclass_patterns'] = [{'netclass': _c, 'pattern': _p} for _c, v in CLASSES.items() for _p in v[2]]
json.dump(_j, open(_pro, 'w'), indent=2)
kigen.lib_tables(HERE, ['Connector', 'Connector_Generic', 'Mechanical', 'Device', 'Regulator_Switching', 'power'],
                 ['TerminalBlock_Phoenix', 'Connector_AMASS', 'Fuse', 'Capacitor_THT', 'Diode_THT', 'Package_TO_SOT_THT',
                  'Heatsink', 'Inductor_THT', 'vukery', 'Resistor_THT', 'LED_THT', 'TestPoint', 'MountingHole'])

# ------------------------------------------------------------------ board: placement
h = kigen.board_helpers(pcbnew)
b = h['new_board'](W, D, SCH)
names = sorted({n for _, _, _, nets in PARTS.values() for n in nets.values()})
nets = h['nets'](b, ['/' + n for n in names])
N = lambda n: nets['/' + n]
h['holes'](b, W, D, hp, SCH)
fps = {}

def put(ref, x, y, rot):
    part, _, _, pn = PARTS[ref]
    fp = h['place'](b, *part[0], ref, part[1], *A(x, y), rot=rot, path=sy[ref], sch_file=SCH,
                    pad_nets=PN(pn), netmap=nets, fields=F(part))
    fp.Reference().SetVisible(False)
    fps[ref] = fp
    return fp

def cyd(fp):
    fp.BuildCourtyardCaches()
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    return [pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())]

def box(ref, x0, y0, rot=0):
    """Place ref so its courtyard's top-left corner sits at (x0, y0)."""
    fp = put(ref, 0, 0, rot)
    l, t, _, _ = cyd(fp)
    fp.SetPosition(h['V'](*A(x0 - (l - OX), y0 - (t - OY))))
    return fp

def centre(ref, cx, cy, rot=0):
    fp = put(ref, 0, 0, rot)
    l, t, r, bt = cyd(fp)
    fp.SetPosition(h['V'](*A(cx - ((l + r) / 2 - OX), cy - ((t + bt) / 2 - OY))))
    return fp

def mm2(v):
    return (pcbnew.ToMM(v.x) - OX, pcbnew.ToMM(v.y) - OY)

def padxy(ref, num, i=0):
    ps = sorted([p for p in fps[ref].Pads() if p.GetNumber() == num], key=lambda p: (p.GetPosition().y, p.GetPosition().x))
    return mm2(ps[i].GetPosition())

def mount(u, hs):
    """Put regulator u against heatsink hs: tab on the mounting face, pins centred on it. The
    regulator's courtyard joins the heatsink's (one outline for the pair)."""
    hf, uf = fps[hs], fps[u]
    hx, hy = mm2(hf.GetPosition())
    a = math.radians(hf.GetOrientationDegrees())
    rot = lambda vx, vy: (vx * math.cos(a) + vy * math.sin(a), -vx * math.sin(a) + vy * math.cos(a))
    big = 'Extruded' in PARTS[hs][0][0][1]
    fx, fy = rot(0.0, 0.75) if big else rot(-0.405, 0.0)        # mounting face, heatsink frame
    dx, dy = rot(0.0, -1.0) if big else rot(1.0, 0.0)           # from the regulator body towards the face
    for r in (0, 90, 180, 270):
        uf.SetOrientationDegrees(r)
        p1, p2, p3 = (mm2(next(p for p in uf.Pads() if p.GetNumber() == k).GetPosition()) for k in '123')
        # tab direction: from the pin row towards pin 2's (rear) row
        tx, ty = p2[0] - (p1[0] + p3[0]) / 2, p2[1] - (p1[1] + p3[1]) / 2
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        if abs(tx - dx) < 0.01 and abs(ty - dy) < 0.01:
            break
    # tab back is 8.2 mm behind the front pin row (pins 1, 3, 5) on this footprint
    bx, by = p3[0] + 8.2 * tx, p3[1] + 8.2 * ty
    ux, uy = mm2(uf.GetPosition())
    uf.SetPosition(h['V'](*A(ux + (hx + fx) - bx, uy + (hy + fy) - by)))
    # courtyards: the regulator keeps its own rectangle, trimmed to stop 0.6 mm short of the
    # face (clear of the heatsink's pin); the heatsink's is its outline with that rectangle cut out
    hb, ub = cyd(hf), cyd(uf)
    face = (hx + fx + OX, hy + fy + OY)
    ax = 0 if abs(dx) > 0.5 else 1
    d = dx if ax == 0 else dy
    ub = list(ub)
    if d > 0:     # regulator on the low side of the face
        ub[ax + 2] = face[ax] - 0.6
    else:
        ub[ax] = face[ax] + 0.6
    def ring(bb):
        sp = pcbnew.SHAPE_POLY_SET(); sp.NewOutline()
        for x, y in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])):
            sp.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
        return sp
    hs_poly = ring(hb); hs_poly.BooleanSubtract(ring(ub))
    # the heatsink's outline marks the pair on the silkscreen; the regulator's own would cross it
    for it in uf.GraphicalItems():
        if it.GetLayer() == pcbnew.F_SilkS:
            it.SetLayer(pcbnew.F_Fab)
    for fp, poly in ((uf, ring(ub)), (hf, hs_poly)):
        for it in fp.GraphicalItems():
            if it.GetLayer() == pcbnew.F_CrtYd:
                it.SetLayer(pcbnew.F_Fab)
        for k in range(poly.OutlineCount()):
            sh = pcbnew.PCB_SHAPE(fp); sh.SetShape(pcbnew.SHAPE_T_POLY); sh.SetLayer(pcbnew.F_CrtYd)
            sh.SetWidth(pcbnew.FromMM(0.05)); sh.SetFilled(False)
            one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(poly.Outline(k)); sh.SetPolyShape(one)
            fp.Add(sh)
    return max(hb[3], ub[3]) - OY

# centre: the 24 V toroid
centre('L4', 50.0, 50.0, 180)     # pad 1 (switch node) faces the 24 V regulator

def bay(n, x0, ytop_hs, lx, ly, flip=False):
    """One LM2596 bay. Column 1 (x0..x0+15): heatsink, regulator below it, then Cin right under
    the VIN/GND pins and the feedback resistors. Column 2 at (lx, ly): the inductor (leads
    vertical), then the catch diode (on the regulator's side) and Cout."""
    box('HS%d' % n, x0, ytop_hs, 90)
    put('U%d' % n, 0, 0, 0)
    yb = mount('U%d' % n, 'HS%d' % n) + 0.4
    if not flip:
        box('C%d1' % n, x0, yb); box('R%d1' % n, x0 + 11.0, yb, 90); box('R%d2' % n, x0 + 11.0, yb + 5.4, 90)
    else:
        box('C%d1' % n, x0 + 4.4, yb); box('R%d1' % n, x0, yb, 90); box('R%d2' % n, x0, yb + 5.4, 90)
    box('L%d' % n, lx, ly, 90)
    if not flip:
        box('D%d1' % n, lx, ly + 19.8, 90); box('C%d2' % n, lx + 6.3, ly + 19.8)
    else:
        box('D%d1' % n, lx + 12.1, ly + 19.8, 90); box('C%d2' % n, lx + 1.1, ly + 19.8)

bay(1, 0.5, 8.0, 16.0, 0.5)                 # A: 5 V LEDs
bay(2, 0.5, 42.0, 16.0, 31.3)               # B: 6.3 V GI
bay(3, 84.5, 8.0, 66.1, 0.5, flip=True)     # C: 5 V servos

# D: 24 V. Heatsink along the right edge, regulator facing the toroid
box('HS4', 85.5, 42.0, 270)
put('U4', 0, 0, 0)
mount('U4', 'HS4')
box('C41', 71.8, 40.4)
box('D41', 76.4, 55.0, 90)
box('R41', 76.6, 66.4, 90); box('R42', 80.2, 66.4, 90)
box('C42', 36.0, 64.6)

# top middle: inputs
box('J1', 34.5, 0.5)
box('J2', 52.3, 0.3, 180)      # wire entry faces the top edge
box('F1', 34.5, 12.0)
box('D1', 59.0, 12.0, 90)
box('R1', 34.8, 20.6, 90); box('D2', 38.4, 20.8)
box('D3', 43.6, 20.6, 90)
box('TP1', 49.5, 20.8); box('TP2', 54.5, 20.8)

# bottom: five outputs (A, B, E, D, C left to right); PTC above, then light, resistor, test point
COLS = [(1, 8.0), (2, 23.0), (5, 41.0), (4, 59.0), (3, 77.0)]
for n, x in COLS:
    X = 'ABCDE'[n - 1]
    if n != 5:
        box('RT%d' % n, x, 78.4)
    box('R%d3' % n, x, 84.9); box('D%d2' % n, x + 5.4, 84.2); box('TP%d' % (n + 2), x + 10.6, 84.4)
    jr = 'J%d' % (n + 2)
    kind = PARTS[jr][0]
    hgt = {XT30F: 6.3, XT60F: 9.3, TB2: 10.75}[kind]
    box(jr, x + (1.0 if kind is XT30F else 0.0), D - 0.5 - hgt)
box('F2', 49.6, 69.9)


# ------------------------------------------------------------------ silkscreen
def TX(t, x, y, size=0.8, angle=0, **kw):
    tx = h['text'](b, t, *A(x, y), size, **kw)
    if angle:
        tx.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    return tx
BS = pcbnew.B_SilkS
TX('12 V IN', 42.8, 11.0, 0.8, bold=True)
TX('48 V IN', 64.9, 6.0, 0.8, angle=90, bold=True); TX('+', 63.5, 11.6, 1.0, bold=True)
TX('48 V FUSE 3.15 A T', 46.2, 15.9, 0.8)
TX('48 V', 39.9, 26.6, 0.8)
TX('+12V', 51.5, 25.9, 0.8); TX('GND', 56.5, 25.9, 0.8)
TX('A  5 V', 8.0, 13.5, 1.0, bold=True); TX('B  6.3 V', 8.0, 47.5, 1.0, bold=True)
TX('C  5 V', 92.0, 13.5, 1.0, bold=True)
TX('D  24 V', 96.6, 60.0, 1.0, angle=90, bold=True)
for x, t in ((15.0, '5 V LEDS'), (31.0, '6.3 V GI'), (75.0, '24 V'), (80.6, '5 V SERVOS')):
    TX(t, x, 77.6, 0.8, bold=True)
TX('12 V OUT', 46.0, 82.2, 0.8, bold=True)
TX('12 V FUSE', 61.3, 69.1, 0.8)
TX('vukery-hw · RAILS BOARD · rev %s · MIT' % REV, 50.0, 39.6, 1.0, layer=BS, bold=True)
TX('A 5 V LEDS · B 6.3 V GI · C 5 V SERVOS', 50.0, 41.6, 0.8, layer=BS)
TX('D 24 V FROM 48 V (SUPPLY <= 52 V) · E 12 V', 50.0, 43.2, 0.8, layer=BS)
TX('OUTPUTS 3 A EACH (E: 5x20 FUSE <= 5 A)', 50.0, 58.2, 0.8, layer=BS)

# the toroid's clamp: a 3.2 mm hole through its centre for a nylon M3 screw
lt = fps['L4']
c1, c2 = padxy('L4', '1'), padxy('L4', '2')
hole = pcbnew.PAD(lt); hole.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); hole.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
hole.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); hole.SetSize(h['V'](3.2, 3.2)); hole.SetDrillSize(h['V'](3.2, 3.2))
hole.SetPosition(h['V'](*A((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2))); hole.SetNumber('')
lt.Add(hole)

for ref, fp in fps.items():
    for p in fp.Pads():
        if p.GetNetname() == '/GND':
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

if os.environ.get('PLACE_ONLY'):
    pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
    items = sorted((r, cyd(f)) for r, f in fps.items())
    for r, (l, t, rr, bt) in items:
        l, t, rr, bt = l - OX, t - OY, rr - OX, bt - OY
        if l < 0.25 or t < 0.25 or rr > W - 0.25 or bt > D - 0.25:
            print('EDGE', r, round(l, 1), round(t, 1), round(rr, 1), round(bt, 1))
    for ref in sorted(fps):
        print(ref, ' '.join('%s:%s(%.2f,%.2f)' % (p.GetNumber(), p.GetNetname().lstrip('/'), *mm2(p.GetPosition()))
                            for p in fps[ref].Pads()))
    sys.exit(0)

# ------------------------------------------------------------------ board: routing
# Freerouting with net classes: the switch nodes, regulator outputs and 48 V stay on the top
# layer so the bottom stays a ground plane apart from the 12 V feed and the feedback lines.
ns = b.GetDesignSettings().m_NetSettings
for c, (w, cl, pats, top) in CLASSES.items():
    nc = pcbnew.NETCLASS(c); nc.SetTrackWidth(pcbnew.FromMM(w)); nc.SetClearance(pcbnew.FromMM(cl))
    nc.SetViaDiameter(pcbnew.FromMM(1.2)); nc.SetViaDrill(pcbnew.FromMM(0.6))
    ns.SetNetclass(c, nc)
    for p in pats:
        ns.SetNetclassPatternAssignment(p, c)
ns.RecomputeEffectiveNetclasses()
b.SynchronizeNetsAndNetClasses(True)

def top_only(dsn):
    for c, v in CLASSES.items():
        if v[3]:
            i = dsn.index('(class %s ' % c); j = dsn.index('(circuit', i)
            dsn = dsn[:j] + '(circuit\n        (use_layer F.Cu)' + dsn[j + len('(circuit'):]
    return dsn

h['edge_keepout'](b, W, D)
if not os.environ.get('HAND_ONLY'):   # HAND_ONLY=1: check the hand routing before autorouting
    kigen.autoroute(pcbnew, b, HERE, NAME, dsn_fix=top_only)
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
