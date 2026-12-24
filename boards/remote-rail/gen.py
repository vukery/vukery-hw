"""Generate the vukery-hw remote rail (rev A): schematic, PCB, routing, pours (MIT).

A power hub for somewhere else in the game: one bundle runs to it, and nearby boards take their
power from its screw terminals. Three channels, HIGH, MID and LOW, each carrying whatever its
builder feeds it (5 to 50 V), each on one 5x20 fuse feeding four 2-way 5.08 mm screw outputs.
The fuse is also the source selector: MID's fuse spans its own input or HIGH, LOW's its own
input or the LOW source, and the LOW source's fuse spans MID or a local 5 V buck (LM2576HV, fed
from MID). The middle clip holds one fuse end only, so a channel never has two sources. Each
channel, and the local 5 V, has a live light that works from 5 to 50 V (a two-transistor current
source). All through-hole, 100 x 100 mm. Spec: README.md in this folder.
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'remote-rail', 'A'
W, D = 100.0, 100.0
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
XT60M = (('Connector_AMASS', 'AMASS_XT60-M_1x02_P7.20mm_Vertical'), 'XT60 male (IN)', 'XT60PW-M',
         'Amass vertical PCB; the lead from the power boards ends in an XT60 female')
XT30M = (('Connector_AMASS', 'AMASS_XT30UPB-M_1x02_P5.0mm_Vertical'), 'XT30 male (LOW IN)', 'XT30UPB-M',
         'Amass vertical PCB')
TB2 = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'), '2-way 5.08 mm terminal',
       '1715721', 'Phoenix MKDS 1,5/ 2-5,08 (order no. 1715721) or any 5.08 mm screw terminal, rated >= 10 A')
FUSE2 = (('Fuse', 'Fuseholder_Clip-5x20mm_Littelfuse_111_Lateral_P18.80x5.00mm_D1.17mm_Horizontal'), '5x20 fuse clips',
         '01110501Z', 'Littelfuse 111 clips x2; 5x20 fuse, value per use')
FUSE3 = (('vukery', 'Fuseholder_Clip-5x20mm_Selector_3Clips_P18.80mm'), '5x20 fuse selector', '01110501Z',
         'three 5x20 clips: Littelfuse 111 on the sides; the middle clip must have no end stop (check before ordering)')
REG = (('Package_TO_SOT_THT', 'TO-220-5_P3.4x3.7mm_StaggerOdd_Lead3.8mm_Vertical'), 'LM2576HVT-5', 'LM2576HVT-5.0/NOPB',
       'TI LM2576HV, fixed 5 V, 60 V in, 3 A buck, 52 kHz; verify lead form')
HS = (('Heatsink', 'Heatsink_AAVID_Extruded_531002B02500G_34.9x12.7mm_H25.4mm'), 'TO-220 heatsink 13.4 C/W', '531002B02500G',
      'Boyd/Aavid 5310 extruded, 25.4 mm tall; regulator bolted to the web with an M3 screw; no insulator (the tab is GND)')
L220 = (('Inductor_THT', 'L_Toroid_Horizontal_D28.0mm_P25.10mm_Bourns_2200'), '220uH 4.4A', '2200LL-221-H-RC',
        'Bourns 2200 series toroid, 220 uH, 4.4 A; verify lead pitch; nylon M3 screw + washer through the centre')
CIN = (('Capacitor_THT', 'CP_Radial_D12.5mm_P5.00mm'), '220uF 63V low ESR', 'EEU-FR1J221L',
       'Panasonic FR or any low-ESR 220 uF >= 63 V, <= 12.5 mm, 5 mm pitch, ripple >= 1.5 A')
COUT = (('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm'), '680uF 25V low ESR', 'ERF1EM681G16OT',
        'AISHI ERF 680 uF 25 V 10 x 16 (LCSC C106522) or any low-ESR 680 uF >= 16 V, 10 mm, 5 mm pitch')
SB100 = (('Diode_THT', 'D_DO-201AD_P5.08mm_Vertical_AnodeUp'), 'SB5100', 'SB5100_AY_10001',
         'PANJIT SB5100 (or MDD SR5100), 5 A 100 V Schottky catch diode, upright')
R04 = ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical')
RES = lambda v, mpn: (R04, v, mpn, 'Yageo 1 % 1/4 W metal film, upright')
Q = (('Package_TO_SOT_THT', 'TO-92_Inline'), '2N5551', '2N5551BU', 'onsemi 2N5551 (160 V NPN), TO-92, pins E B C')
LEDG = (('LED_THT', 'LED_D3.0mm'), 'LED green 3 mm', '204-10SYGD/S530-E2', 'Everlight green diffused 3 mm, or any 3 mm green')
TP = (('TestPoint', 'TestPoint_Keystone_5010-5014_Multipurpose'), 'test point', '5010', 'Keystone 5010 red (5011 black for GND)')
TPK = (TP[0], 'test point GND', '5011', 'Keystone 5011 black')

CHANS = ['HIGH', 'MID', 'LOW']
# net classes: name -> (track mm, clearance mm, nets, top layer only)
CLASSES = {
    'PWR': (3.0, 0.4, ['/HIN', '/MIN', '/LIN', '/HIGH', '/MID', '/LOW', '/LSRC', '/V5'], False),
    'SW': (2.0, 0.4, ['/SW'], True),
}
PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3]}

# ref: (part, symbol lib, symbol name, pin nets)
PARTS = {
    'J1': (XT60M, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'HIN'}),
    'J2': (XT60M, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'MIN'}),
    'J3': (XT30M, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'LIN'}),
    # the fuses: F1 is HIGH's; F2-F4 are selectors (pin 2 the middle clip, the channel)
    'F1': (FUSE2, 'Device', 'Fuse', {'1': 'HIN', '2': 'HIGH'}),
    'F2': (FUSE3, 'Switch', 'SW_SPDT', {'1': 'MIN', '2': 'MID', '3': 'HIGH'}),
    'F3': (FUSE3, 'Switch', 'SW_SPDT', {'1': 'LIN', '2': 'LOW', '3': 'LSRC'}),
    'F4': (FUSE3, 'Switch', 'SW_SPDT', {'1': 'V5', '2': 'LSRC', '3': 'MID'}),
    # local 5 V from MID
    'U1': (REG, 'Regulator_Switching', 'LM2576HVT-12', {'1': 'MID', '2': 'SW', '3': 'GND', '4': 'V5', '5': 'GND'}),
    'HS1': (HS, 'Mechanical', 'Heatsink_Pad', {'1': 'GND'}),
    'L1': (L220, 'Device', 'L', {'1': 'SW', '2': 'V5'}),
    'C1': (CIN, 'Device', 'C_Polarized', {'1': 'MID', '2': 'GND'}),
    'C2': (COUT, 'Device', 'C_Polarized', {'1': 'V5', '2': 'GND'}),
    'D1': (SB100, 'Device', 'D_Schottky', {'1': 'SW', '2': 'GND'}),
    'TP5': (TPK, 'Connector', 'TestPoint', {'1': 'GND'}),
}
# live lights: Q1 passes the LED current, Q2 holds the sense resistor at one Vbe (about 3 mA)
LIGHTS = {1: 'HIGH', 2: 'MID', 3: 'LOW', 4: 'V5'}
for n, net in LIGHTS.items():
    PARTS.update({
        'R%d1' % n: (RES('100k', 'MFR-25FBF52-100K'), 'Device', 'R', {'1': net, '2': 'LB%d' % n}),
        'R%d2' % n: (RES('220', 'MFR-25FBF52-220R'), 'Device', 'R', {'1': 'LE%d' % n, '2': 'GND'}),
        'D%d1' % n: (LEDG, 'Device', 'LED', {'1': 'LK%d' % n, '2': net}),
        'Q%d1' % n: (Q, 'Transistor_BJT', 'Q_NPN_EBC', {'1': 'LE%d' % n, '2': 'LB%d' % n, '3': 'LK%d' % n}),
        'Q%d2' % n: (Q, 'Transistor_BJT', 'Q_NPN_EBC', {'1': 'GND', '2': 'LE%d' % n, '3': 'LB%d' % n}),
        'TP%d' % n: (TP, 'Connector', 'TestPoint', {'1': net}),
    })
for c, net in enumerate(CHANS, 1):
    for k in range(1, 5):
        PARTS['J%d%d' % (c, k)] = (TB2, 'Connector', 'Screw_Terminal_01x02', {'1': net, '2': 'GND'})

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw remote rail', REV, 'HIGH / MID / LOW hub: bring-your-own voltage, fuse-as-selector, local 5 V')
sy = {}
for i, (ref, (part, lib, name, nets)) in enumerate(PARTS.items()):
    x, y = 30 + (i % 10) * 26, 30 + (i // 10) * 28
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=nets)
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 30 + i * 15, 250, in_bom=False)
      for i in range(4)]
for n, (net, x) in enumerate([('MID', 100), ('GND', 130)], 1):
    s.power_flag(net, x, 265, n)
s.text('F2-F4 are fuse selectors: one 5x20 fuse spans the middle clip (pin 2, the channel) and one side.', 30, 275)
s.text('The middle clip holds one fuse end only, so a channel never has two sources. Sharing goes downward only.', 30, 280)
s.text('U1 makes 5 V from MID (8 to 50 V). Lights: about 3 mA from 5 to 50 V (0.65 V / 220 ohm).', 30, 285)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
_pro = os.path.join(HERE, NAME + '.kicad_pro'); _j = json.load(open(_pro))
# the regulator + heatsink pair carries its own split courtyard and the toroid its clamp hole
_j['board']['design_settings']['rule_severities'] = {'lib_footprint_mismatch': 'ignore'}
_ns = _j['net_settings']; _base = _ns['classes'][0]
for _c, (_w, _cl, _pats, _top) in CLASSES.items():
    _ns['classes'].append(dict(_base, name=_c, track_width=_w, clearance=_cl, via_diameter=1.2, via_drill=0.6, priority=0))
_ns['netclass_patterns'] = [{'netclass': _c, 'pattern': _p} for _c, v in CLASSES.items() for _p in v[2]]
json.dump(_j, open(_pro, 'w'), indent=2)
kigen.lib_tables(HERE, ['Connector', 'Connector_Generic', 'Mechanical', 'Device', 'Regulator_Switching', 'Switch',
                        'Transistor_BJT', 'power'],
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
    """Put regulator u against the extruded heatsink hs: tab on the mounting face, pins centred
    on it. The regulator keeps its own courtyard, stopped short of the face; the heatsink's is its
    outline with the regulator's cut out (as on the rails board)."""
    hf, uf = fps[hs], fps[u]
    hx, hy = mm2(hf.GetPosition())
    a = math.radians(hf.GetOrientationDegrees())
    rot = lambda vx, vy: (vx * math.cos(a) + vy * math.sin(a), -vx * math.sin(a) + vy * math.cos(a))
    fx, fy = rot(0.0, 0.75)
    dx, dy = rot(0.0, -1.0)
    for r in (0, 90, 180, 270):
        uf.SetOrientationDegrees(r)
        p1, p2, p3 = (mm2(next(p for p in uf.Pads() if p.GetNumber() == k).GetPosition()) for k in '123')
        tx, ty = p2[0] - (p1[0] + p3[0]) / 2, p2[1] - (p1[1] + p3[1]) / 2
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        if abs(tx - dx) < 0.01 and abs(ty - dy) < 0.01:
            break
    bx, by = p3[0] + 8.2 * tx, p3[1] + 8.2 * ty
    ux, uy = mm2(uf.GetPosition())
    uf.SetPosition(h['V'](*A(ux + (hx + fx) - bx, uy + (hy + fy) - by)))
    hb, ub = cyd(hf), cyd(uf)
    face = (hx + fx + OX, hy + fy + OY)
    ax = 0 if abs(dx) > 0.5 else 1
    d = dx if ax == 0 else dy
    ub = list(ub)
    if d > 0:
        ub[ax + 2] = face[ax] - 0.6
    else:
        ub[ax] = face[ax] + 0.6
    def ring(bb):
        sp = pcbnew.SHAPE_POLY_SET(); sp.NewOutline()
        for x, y in ((bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])):
            sp.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
        return sp
    hs_poly = ring(hb); hs_poly.BooleanSubtract(ring(ub))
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

L = json.loads(os.environ.get('LAYOUT', '{}'))   # PLACE_ONLY tweaks: {"ref": [x, y, rot]}
def at(ref, x, y, rot=0, how=box):
    if ref in L:
        x, y, rot = L[ref]
    return how(ref, x, y, rot)

def butt(ref):
    """Trim a terminal block's courtyard to its body (10.16 mm across two poles): these blocks
    are made to stand side by side on a 5.08 mm grid."""
    fp = fps[ref]
    l, t, r, bt = cyd(fp)
    p1, p2 = (mm2(next(p for p in fp.Pads() if p.GetNumber() == k).GetPosition()) for k in '12')
    along_x = abs(p1[0] - p2[0]) > 1
    mid = ((p1[0] + p2[0]) / 2 + OX, (p1[1] + p2[1]) / 2 + OY)
    if along_x:
        l, r = mid[0] - 5.03, mid[0] + 5.03
    else:
        t, bt = mid[1] - 5.03, mid[1] + 5.03
    for it in list(fp.GraphicalItems()):
        if it.GetLayer() == pcbnew.F_CrtYd:
            fp.Remove(it)
    sh = pcbnew.PCB_SHAPE(fp); sh.SetShape(pcbnew.SHAPE_T_RECT); sh.SetLayer(pcbnew.F_CrtYd)
    sh.SetWidth(pcbnew.FromMM(0.05)); sh.SetFilled(False)
    sh.SetStart(h['V'](l, t)); sh.SetEnd(h['V'](r, bt))
    fp.Add(sh)

# top edge: the three inputs
at('J1', 12.5, 0.5)
at('J2', 32.0, 0.5)
at('J3', 51.5, 0.5)
# fuse rows (own input on the left clip, the line above on the right)
ROWY = {'F1': 12.5, 'F2': 24.5, 'F3': 36.5, 'F4': 48.5}
for ref, y in ROWY.items():
    at(ref, 13.0, y)
# each row's light and test point at the left edge, beside its fuse
for n, ref in enumerate(['F1', 'F2', 'F3'], 1):
    y = ROWY[ref]
    at('D%d1' % n, 6.3, y + 2.1)
    at('TP%d' % n, 1.0, y + 2.3)
# local 5 V, right edge: heatsink up the edge, regulator on its left, toroid below
at('HS1', 85.3, 7.6, 270)
put('U1', 0, 0, 0)
mount('U1', 'HS1')
at('L1', 85.0, 60.0, 270, how=centre)
at('C1', 69.5, 7.0)
at('D1', 75.0, 31.0, 0)
at('C2', 72.5, 75.6)
at('TP5', 57.2, 41.0)
at('D41', 62.2, 46.7); at('TP4', 57.2, 46.5)
# the lights' current sources, in the free space below the fuses
for n, (x, y) in {1: (14.0, 61.0), 2: (26.0, 61.0), 3: (38.0, 61.0), 4: (50.0, 61.0)}.items():
    at('Q%d1' % n, x, y, 90); at('Q%d2' % n, x + 5.4, y, 90)
    at('R%d1' % n, x, y + 7.0, 90); at('R%d2' % n, x + 4.0, y + 7.0, 90)
# outputs: HIGH down the left edge, MID then LOW along the bottom (wires leave the board)
for k in range(4):
    at('J1%d' % (k + 1), 0.5, 47.0 + k * 10.16, 90)
    at('J2%d' % (k + 1), 9.1 + k * 10.16, 88.7, 0)
    at('J3%d' % (k + 1), 49.8 + k * 10.16, 88.7, 0)
for c in (1, 2, 3):
    for k in range(1, 5):
        butt('J%d%d' % (c, k))
        for it in fps['J%d%d' % (c, k)].GraphicalItems():   # one outline per group instead (below)
            if it.GetLayer() == pcbnew.F_SilkS:
                it.SetLayer(pcbnew.F_Fab)

def outline(x0, y0, x1, y1):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        sh = pcbnew.PCB_SHAPE(b); sh.SetShape(pcbnew.SHAPE_T_SEGMENT); sh.SetLayer(pcbnew.F_SilkS)
        sh.SetWidth(pcbnew.FromMM(0.15)); sh.SetStart(h['V'](*A(*a))); sh.SetEnd(h['V'](*A(*c)))
        b.Add(sh)
# each output group: its terminals' outline, the wire side open toward the board edge
for g in ('J1', 'J2', 'J3'):
    bb = [cyd(fps['%s%d' % (g, k)]) for k in range(1, 5)]
    l, t = min(v[0] for v in bb) - OX, min(v[1] for v in bb) - OY
    r, bt = max(v[2] for v in bb) - OX, max(v[3] for v in bb) - OY
    outline(l + 0.1, t + 0.1, r - 0.1, bt - 0.1)

# ------------------------------------------------------------------ silkscreen
def TX(t, x, y, size=0.8, angle=0, **kw):
    tx = h['text'](b, t, *A(x, y), size, **kw)
    if angle:
        tx.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    return tx
BS = pcbnew.B_SilkS
# inputs
TX('HIGH IN', 20.8, 11.2, 0.9, bold=True); TX('MID IN', 40.3, 11.2, 0.9, bold=True); TX('LOW IN', 57.1, 8.2, 0.9, bold=True)
# under each fuse row: what each clip is. The fuse goes from the middle clip to ONE side.
CLIPX = (15.9, 34.7, 53.5)
ROWLBL = {'F1': ('HIGH IN', 'HIGH', None), 'F2': ('MID IN', 'MID', 'HIGH'),
          'F3': ('LOW IN', 'LOW', 'LOW SRC'), 'F4': ('LOCAL 5 V', 'LOW SRC', 'MID')}
for ref, labels in ROWLBL.items():
    y = ROWY[ref] + 10.1
    for i, t in enumerate(labels):
        if t:
            x = CLIPX[i] - (0.6 if ref == 'F1' and i == 0 else 0) - (0.6 if ref == 'F1' and i == 1 else 0)
            TX(t if i != 1 else '[ %s ]' % t, x, y, 0.8, bold=(i == 1))
TX('FUSE = SOURCE: one fuse from the middle clip to ONE side. Power off to move it.', 42.0, 77.0, 0.8, bold=True)
TX('MID: own input or HIGH.  LOW: own input or LOW SRC.  LOW SRC: local 5 V or MID.', 42.0, 79.0, 0.8)
TX('All GND joined. Coil power on HIGH only from the core board coil outputs.', 42.0, 81.0, 0.8)
TX('LIVE', 8.7, 12.2, 0.8, bold=True)
TX('GND', 63.3, 43.4, 0.8); TX('5 V', 64.7, 52.6, 0.8, bold=True)
TX('LOCAL 5 V', 91.6, 77.2, 1.0, bold=True); TX('FROM MID, 8-50 V', 91.6, 79.0, 0.8)
TX('HIGH OUT', 14.2, 80.0, 0.9, angle=90, bold=True)
TX('MID OUT', 29.5, 86.0, 0.9, bold=True); TX('LOW OUT', 62.5, 86.0, 0.9, bold=True)
for k in range(4):   # + by each output's channel pole, - by its GND pole
    y = 47.0 + k * 10.16
    TX('+', 12.6, y + 8.2, 1.0, bold=True); TX('-', 12.6, y + 3.1, 1.0, bold=True)
    for x0 in (9.1, 49.8):
        x = x0 + k * 10.16
        TX('+', x + 3.1, 87.9, 1.0, bold=True); TX('-', x + 8.2, 87.9, 1.0, bold=True)
TX('vukery-hw · REMOTE RAIL · rev %s · MIT' % REV, 40.0, 77.0, 1.2, layer=BS, bold=True)
TX('HIGH / MID / LOW: bring your own 5-50 V on each', 40.0, 79.4, 0.9, layer=BS)
TX('The fuse is the selector: middle clip to one side only', 40.0, 81.2, 0.9, layer=BS)
TX('Lights: 5-50 V. Local 5 V: LM2576HV from MID (8-50 V)', 40.0, 83.0, 0.9, layer=BS)

# the toroid's clamp: a 3.2 mm hole through its centre for a nylon M3 screw
lt = fps['L1']
c1, c2 = padxy('L1', '1'), padxy('L1', '2')
hole = pcbnew.PAD(lt); hole.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); hole.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
hole.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); hole.SetSize(h['V'](3.2, 3.2)); hole.SetDrillSize(h['V'](3.2, 3.2))
hole.SetPosition(h['V'](*A((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2))); hole.SetNumber('')
lt.Add(hole)

for ref, fp in fps.items():
    for p in fp.Pads():
        if p.GetNetname() == '/GND':
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

if os.environ.get('PLACE_ONLY'):
    for r in os.environ.get('PADS', '').split():
        print(r, ' '.join('%s:%s(%.1f,%.1f)' % (p.GetNumber(), p.GetNetname().lstrip('/'), *mm2(p.GetPosition())) for p in fps[r].Pads()))
    pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
    boxes = {r: [v - o for v, o in zip(cyd(f), (OX, OY, OX, OY))] for r, f in fps.items()}
    for r, (l, t, rr, bt) in sorted(boxes.items()):
        flag = ' EDGE' if l < 0.25 or t < 0.25 or rr > W - 0.25 or bt > D - 0.25 else ''
        print('%-5s %6.1f %6.1f %6.1f %6.1f%s' % (r, l, t, rr, bt, flag))
    rs = sorted(boxes)
    for i, r1 in enumerate(rs):
        for r2 in rs[i + 1:]:
            a1, a2 = boxes[r1], boxes[r2]
            if a1[0] < a2[2] and a2[0] < a1[2] and a1[1] < a2[3] and a2[1] < a1[3]:
                if {r1, r2} != {'U1', 'HS1'}:
                    print('OVERLAP', r1, r2)
    sys.exit(0)

# ------------------------------------------------------------------ board: routing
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
kigen.autoroute(pcbnew, b, HERE, NAME, dsn_fix=top_only)
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
