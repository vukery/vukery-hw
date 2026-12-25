"""Generate the vukery-hw remote rail (rev A): schematic, PCB, routing, pours (MIT).

A power hub for somewhere else in the game: one bundle runs to it, and nearby loads take their
power from its screw terminals, distribution-block style. Three channels, HIGH, MID and LOW, each
carrying whatever its builder feeds it (5 to 50 V), each on one 5x20 fuse feeding three +
outputs. Returns go to the machine's common ground; two GND poles here take the returns of
boards that need one close by. The fuse is also the source selector: MID's fuse spans its own
input or HIGH, LOW's its own input or MID. The middle clip holds one fuse end only, so a channel
never has two sources. Each channel has a live light that works from 5 to 50 V (a two-transistor
current source). All through-hole, on the component boards' 75 x 50 mm outline and hole pattern,
so the same bracket fits. Spec: README.md in this folder.
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'remote-rail', 'A'
W, D = 75.0, 50.0   # the component boards' outline (D-075)
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
XT60M = (('Connector_AMASS', 'AMASS_XT60-M_1x02_P7.20mm_Vertical'), 'XT60 male (IN)', 'XT60PW-M',
         'Amass vertical PCB; the lead from the power boards ends in an XT60 female')
XT30M = (('Connector_AMASS', 'AMASS_XT30UPB-M_1x02_P5.0mm_Vertical'), 'XT30 male (LOW IN)', 'XT30UPB-M',
         'Amass vertical PCB')
TB3 = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal'), '3-way 5.08 mm terminal',
       '1715734', 'Phoenix MKDS 1,5/ 3-5,08 (order no. 1715734) or any 5.08 mm screw terminal, rated >= 10 A')
TB2 = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'), '2-way 5.08 mm terminal',
       '1715721', 'Phoenix MKDS 1,5/ 2-5,08 (order no. 1715721) or any 5.08 mm screw terminal, rated >= 10 A')
FUSE2 = (('Fuse', 'Fuseholder_Clip-5x20mm_Littelfuse_111_Lateral_P18.80x5.00mm_D1.17mm_Horizontal'), '5x20 fuse clips',
         '01110501Z', 'Littelfuse 111 clips x2; 5x20 fuse, value per use')
FUSE3 = (('vukery', 'Fuseholder_Clip-5x20mm_Selector_3Clips_P18.80mm'), '5x20 fuse selector', '01110501Z',
         'three 5x20 clips: Littelfuse 111 on the sides; the middle clip must have no end stop (check before ordering)')
R04 = ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical')
RES = lambda v, mpn: (R04, v, mpn, 'Yageo 1 % 1/4 W metal film, upright')
Q = (('Package_TO_SOT_THT', 'TO-92_Inline'), '2N5551', '2N5551BU', 'onsemi 2N5551 (160 V NPN), TO-92, pins E B C')
LEDG = (('LED_THT', 'LED_D3.0mm'), 'LED green 3 mm', '204-10SYGD/S530-E2', 'Everlight green diffused 3 mm, or any 3 mm green')

CHANS = ['HIGH', 'MID', 'LOW']
# net classes: name -> (track mm, clearance mm, nets)
CLASSES = {'PWR': (2.5, 0.4, ['/HIN', '/MIN', '/LIN', '/HIGH', '/MID', '/LOW'])}
PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3]}

# ref: (part, symbol lib, symbol name, pin nets)
PARTS = {
    'J1': (XT60M, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'HIN'}),
    'J2': (XT60M, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'MIN'}),
    'J3': (XT30M, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'LIN'}),
    # the fuses: F1 is HIGH's; F2 and F3 are selectors (pin 2 the middle clip, the channel)
    'F1': (FUSE2, 'Device', 'Fuse', {'1': 'HIN', '2': 'HIGH'}),
    'F2': (FUSE3, 'Switch', 'SW_SPDT', {'1': 'MIN', '2': 'MID', '3': 'HIGH'}),
    'F3': (FUSE3, 'Switch', 'SW_SPDT', {'1': 'LIN', '2': 'LOW', '3': 'MID'}),
    # outputs: + only, three per channel; two GND poles for returns
    'J4': (TB3, 'Connector', 'Screw_Terminal_01x03', {'1': 'HIGH', '2': 'HIGH', '3': 'HIGH'}),
    'J5': (TB3, 'Connector', 'Screw_Terminal_01x03', {'1': 'MID', '2': 'MID', '3': 'MID'}),
    'J6': (TB3, 'Connector', 'Screw_Terminal_01x03', {'1': 'LOW', '2': 'LOW', '3': 'LOW'}),
    'J7': (TB2, 'Connector', 'Screw_Terminal_01x02', {'1': 'GND', '2': 'GND'}),
}
# live lights: Q1 passes the LED current, Q2 holds the sense resistor at one Vbe (about 3 mA)
for n, net in enumerate(CHANS, 1):
    PARTS.update({
        'R%d1' % n: (RES('100k', 'MFR-25FBF52-100K'), 'Device', 'R', {'1': net, '2': 'LB%d' % n}),
        'R%d2' % n: (RES('220', 'MFR-25FBF52-220R'), 'Device', 'R', {'1': 'LE%d' % n, '2': 'GND'}),
        'D%d1' % n: (LEDG, 'Device', 'LED', {'1': 'LK%d' % n, '2': net}),
        'Q%d1' % n: (Q, 'Transistor_BJT', 'Q_NPN_EBC', {'1': 'LE%d' % n, '2': 'LB%d' % n, '3': 'LK%d' % n}),
        'Q%d2' % n: (Q, 'Transistor_BJT', 'Q_NPN_EBC', {'1': 'GND', '2': 'LE%d' % n, '3': 'LB%d' % n}),
    })

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw remote rail', REV, 'HIGH / MID / LOW distribution: bring-your-own voltage, fuse-as-selector')
sy = {}
for i, (ref, (part, lib, name, nets)) in enumerate(PARTS.items()):
    x, y = 30 + (i % 10) * 26, 30 + (i // 10) * 28
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=nets)
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 30 + i * 15, 150, in_bom=False)
      for i in range(4)]
s.text('F2 and F3 are fuse selectors: one 5x20 fuse spans the middle clip (pin 2, the channel) and one side.', 30, 165)
s.text('The middle clip holds one fuse end only, so a channel never has two sources. Sharing goes downward only.', 30, 170)
s.text('Outputs are + only: returns go to the machine common ground (one star point, at the core power board).', 30, 175)
s.text('Lights: about 3 mA from 5 to 50 V (0.65 V / 220 ohm).', 30, 180)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
_pro = os.path.join(HERE, NAME + '.kicad_pro'); _j = json.load(open(_pro))
# the terminal blocks' courtyards are trimmed to their bodies (they stand side by side)
_j['board']['design_settings']['rule_severities'] = {'lib_footprint_mismatch': 'ignore'}
_ns = _j['net_settings']; _base = _ns['classes'][0]
for _c, (_w, _cl, _pats) in CLASSES.items():
    _ns['classes'].append(dict(_base, name=_c, track_width=_w, clearance=_cl, via_diameter=1.2, via_drill=0.6, priority=0))
_ns['netclass_patterns'] = [{'netclass': _c, 'pattern': _p} for _c, v in CLASSES.items() for _p in v[2]]
json.dump(_j, open(_pro, 'w'), indent=2)
kigen.lib_tables(HERE, ['Connector', 'Connector_Generic', 'Mechanical', 'Device', 'Switch', 'Transistor_BJT', 'power'],
                 ['TerminalBlock_Phoenix', 'Connector_AMASS', 'Fuse', 'vukery', 'Resistor_THT', 'LED_THT',
                  'Package_TO_SOT_THT', 'MountingHole'])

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

def mm2(v):
    return (pcbnew.ToMM(v.x) - OX, pcbnew.ToMM(v.y) - OY)

L = json.loads(os.environ.get('LAYOUT', '{}'))   # PLACE_ONLY tweaks: {"ref": [x, y, rot]}
def at(ref, x0, y0, rot=0):
    """Place ref so its courtyard's top-left corner sits at (x0, y0)."""
    if ref in L:
        x0, y0, rot = L[ref]
    fp = put(ref, 0, 0, rot)
    l, t, _, _ = cyd(fp)
    fp.SetPosition(h['V'](*A(x0 - (l - OX), y0 - (t - OY))))
    return fp

def butt(ref):
    """Trim a terminal block's courtyard to its body (5.08 mm a pole) so blocks stand side by
    side, as they are made to; its silkscreen goes to the fab layer (one outline is drawn for the
    row instead)."""
    fp = fps[ref]
    l, t, r, bt = cyd(fp)
    xs = [pcbnew.ToMM(p.GetPosition().x) for p in fp.Pads()]
    mid, half = (min(xs) + max(xs)) / 2, len(xs) * 5.08 / 2 - 0.05
    for it in list(fp.GraphicalItems()):
        if it.GetLayer() == pcbnew.F_CrtYd:
            fp.Remove(it)
        elif it.GetLayer() == pcbnew.F_SilkS:
            it.SetLayer(pcbnew.F_Fab)
    sh = pcbnew.PCB_SHAPE(fp); sh.SetShape(pcbnew.SHAPE_T_RECT); sh.SetLayer(pcbnew.F_CrtYd)
    sh.SetWidth(pcbnew.FromMM(0.05)); sh.SetFilled(False)
    sh.SetStart(h['V'](mid - half, t)); sh.SetEnd(h['V'](mid + half, bt))
    fp.Add(sh)

# top edge: the three inputs
at('J1', 8.0, 0.5)
at('J2', 26.0, 0.5)
at('J3', 44.0, 0.5)
# fuse rows (own input on the left clip, the line above on the right)
ROWY = {'F1': 10.1, 'F2': 18.8, 'F3': 27.5}
for ref, y in ROWY.items():
    at(ref, 8.0, y)
# each channel's light by its row, at the right
for n, ref in enumerate(ROWY, 1):
    y = ROWY[ref]
    at('D%d1' % n, 53.0, y); at('Q%d1' % n, 58.0, y, 90); at('Q%d2' % n, 62.9, y, 90)
    at('R%d1' % n, 57.4, y + 5.6, 0); at('R%d2' % n, 62.6, y + 5.6, 0)
# outputs along the bottom edge, wires leaving over it: HIGH, MID, LOW +, then GND
x = 9.8
for ref in ('J4', 'J5', 'J6', 'J7'):
    fp = at(ref, x, 38.4)
    butt(ref)
    l, t, r, bt = cyd(fp)
    fp.Move(h['V'](x - (l - OX), 0))
    x = cyd(fp)[2] - OX

# ------------------------------------------------------------------ silkscreen
def TX(t, x, y, size=0.8, angle=0, **kw):
    tx = h['text'](b, t, *A(x, y), size, **kw)
    if angle:
        tx.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    return tx
BS = pcbnew.B_SilkS

def outline(x0, y0, x1, y1):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        sh = pcbnew.PCB_SHAPE(b); sh.SetShape(pcbnew.SHAPE_T_SEGMENT); sh.SetLayer(pcbnew.F_SilkS)
        sh.SetWidth(pcbnew.FromMM(0.12)); sh.SetStart(h['V'](*A(*a))); sh.SetEnd(h['V'](*A(*c)))
        b.Add(sh)

# each fuse row: the channel's name at the left; in each half of the row, the source the fuse
# takes when it sits there (the fuse covers the one in use)
pin1 = {r: [mm2(p.GetPosition()) for p in fps[r].Pads() if p.GetNumber() == '1'][0] for r in ROWY}
SRC = {'F1': ('HIGH IN', None), 'F2': ('MID IN', 'HIGH'), 'F3': ('LOW IN', 'MID')}
for ref, (left, right) in SRC.items():
    px, py = pin1[ref]
    TX(('HIGH', 'MID', 'LOW')[list(ROWY).index(ref)], 3.9, py + 2.5, 0.9, bold=True)
    TX('< ' + left, px + 9.4, py + 2.5, 0.8)
    if right:
        TX(right + ' >', px + 28.2, py + 2.5, 0.8)
TX('LIVE', 55.5, 9.4, 0.8, bold=True)
TX('HIGH IN', 4.0, 9.2, 0.8, bold=True); TX('MID IN', 37.0, 11.2, 0.8, bold=True); TX('LOW IN', 49.6, 8.0, 0.8, bold=True)
TX('FUSE = SOURCE', 41.5, 14.6, 0.8, bold=True); TX('power off to move', 41.5, 16.2, 0.8)
# the outputs: names in the gap above the row, one outline round it
for ref, t in (('J4', 'HIGH +'), ('J5', 'MID +'), ('J6', 'LOW +'), ('J7', 'GND')):
    l, tp, r, bt = cyd(fps[ref])
    TX(t, (l + r) / 2 - OX, 37.5, 0.8, bold=True)
l0 = cyd(fps['J4'])[0] - OX; r0 = cyd(fps['J7'])[2] - OX; t0 = cyd(fps['J4'])[1] - OY
outline(l0 + 0.1, t0 + 0.1, r0 - 0.1, D - 0.6)
# back: in the clear bands above and below the output pads
TX('vukery-hw · REMOTE RAIL · rev %s · MIT' % REV, 37.5, 39.7, 1.0, layer=BS, bold=True)
TX('HIGH / MID / LOW: bring your own 5-50 V each', 37.5, 41.4, 0.8, layer=BS)
TX('Fuse = selector: middle clip to one side. Outputs + only:', 37.5, 46.9, 0.8, layer=BS)
TX('returns to common ground; every board XT - connected', 37.5, 48.4, 0.8, layer=BS)

for ref, fp in fps.items():
    for p in fp.Pads():
        if p.GetNetname() == '/GND':
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

if os.environ.get('PLACE_ONLY'):
    for r in os.environ.get('PADS', '').split():
        print(r, ' '.join('%s:%s(%.1f,%.1f)' % (p.GetNumber(), p.GetNetname().lstrip('/'), *mm2(p.GetPosition())) for p in fps[r].Pads()))
    pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
    boxes = {r: [v - o for v, o in zip(cyd(f), (OX, OY, OX, OY))] for r, f in fps.items()}
    holes = [(4, 4), (W - 4, 4), (4, D - 4), (W - 4, D - 4)]
    for r, (l, t, rr, bt) in sorted(boxes.items()):
        flag = ' EDGE' if l < 0.25 or t < 0.25 or rr > W - 0.25 or bt > D - 0.25 else ''
        if any(l < hx + 3.5 and rr > hx - 3.5 and t < hy + 3.5 and bt > hy - 3.5 for hx, hy in holes):
            flag += ' HOLE'
        print('%-5s %6.1f %6.1f %6.1f %6.1f%s' % (r, l, t, rr, bt, flag))
    rs = sorted(boxes)
    for i, r1 in enumerate(rs):
        for r2 in rs[i + 1:]:
            a1, a2 = boxes[r1], boxes[r2]
            if a1[0] < a2[2] - 0.01 and a2[0] < a1[2] - 0.01 and a1[1] < a2[3] - 0.01 and a2[1] < a1[3] - 0.01:
                print('OVERLAP', r1, r2)
    sys.exit(0)

# ------------------------------------------------------------------ board: routing
ns = b.GetDesignSettings().m_NetSettings
for c, (w, cl, pats) in CLASSES.items():
    nc = pcbnew.NETCLASS(c); nc.SetTrackWidth(pcbnew.FromMM(w)); nc.SetClearance(pcbnew.FromMM(cl))
    nc.SetViaDiameter(pcbnew.FromMM(1.2)); nc.SetViaDrill(pcbnew.FromMM(0.6))
    ns.SetNetclass(c, nc)
    for p in pats:
        ns.SetNetclassPatternAssignment(p, c)
ns.RecomputeEffectiveNetclasses()
b.SynchronizeNetsAndNetClasses(True)

h['edge_keepout'](b, W, D)
kigen.autoroute(pcbnew, b, HERE, NAME)
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
