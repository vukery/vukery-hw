"""Generate the vukery-hw RGB board (rev A): schematic, PCB, routing, pours (MIT).

4 channels, each an LED chain (WS2812 class, JST-SM pigtail on solder pads) or a hobby servo
(3-pin header): plug in one or the other, never both. All through-hole (hand-soldered short run).
Spec: README.md in this folder. Decisions: D-060, D-064, D-065, D-066, D-068.
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'rgb-board', 'A'
W, D = 75.0, 50.0   # D-075
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)          # board-relative mm -> KiCad mm

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
RJ = (('Connector_RJ', 'RJ45_Amphenol_54602-x08_Horizontal'), 'RJ45 8P8C', 'R-RJ45S08P-A004', 'Ckmtw unshielded 8P8C (LCSC C2902702), same holes as Amphenol 54602-908LF; either fits')
XIN = (('Connector_AMASS', 'AMASS_XT30UPB-M_1x02_P5.0mm_Vertical'), 'XT30 male (5 V IN)', 'XT30UPB-M', 'Amass, vertical PCB')
XOUT = (('Connector_AMASS', 'AMASS_XT30UPB-F_1x02_P5.0mm_Vertical'), 'XT30 female (5 V OUT)', 'XT30UPB-F', 'Amass, vertical PCB')
BUF = (('Package_DIP', 'DIP-20_W7.62mm'), 'SN74HCT241N', 'CD74HCT241E', 'TI CD74HCT241E (same pinout as SN74HCT241N); HCT so 3.3 V inputs read high at 5 V; socket optional')
PTC = (('Fuse', 'Fuse_Bourns_MF-RG500'), 'PTC 5 A hold', 'MF-RG500-0', 'Bourns, 16 V; verify hold vs strips (D-065)')
CB = (('Capacitor_THT', 'CP_Radial_D8.0mm_P3.50mm'), '680uF 10V', 'EEU-FR1A681', 'Panasonic FR or any low-ESR 8 mm, 3.5 mm pitch')
CD = (('Capacitor_THT', 'C_Disc_D3.0mm_W1.6mm_P2.50mm'), '100nF', '178MU0006', 'KNSCHA 100 nF 50 V X7R (LCSC C5632430), or any 100 nF 50 V X7R, 2.5 mm pitch')
RV = ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical')
RSER = (RV, '330R', 'MFR-25FBF52-330R', 'Yageo 1/4 W, mounted upright')
RPD = (RV, '10k', 'MFR-25FBF52-10K', 'Yageo 1/4 W, mounted upright')
RLED = (RV, '1k', 'MFR-25FBF52-1K', 'Yageo 1/4 W, mounted upright')
LED = (('LED_THT', 'LED_D3.0mm'), 'LED green 3 mm (EN)', '204-10SYGD/S530-E2', 'Everlight green diffused 3 mm, or any 3 mm green')
HDR = (('Connector_PinHeader_2.54mm', 'PinHeader_1x03_P2.54mm_Vertical'), 'Servo header 1x3', 'PREC040SAAN-RC', 'cut from a 40-pin 2.54 mm strip')
PADS = (('Connector_Wire', 'SolderWire-0.5sqmm_1x03_P4.8mm_D0.9mm_OD2.3mm'), 'JST-SM 3-pin pigtail',
        'JST-SM 3P pigtail', 'the mating half of the strip plug; solder to pads')

# universal jack pinout: 1/3/4/7 = SIG1-4, 2/5 = GND, 6 = BENCH (left open here), 8 = EN
RJ_NETS = {'1': 'SIG1', '2': 'GND', '3': 'SIG2', '4': 'SIG3', '5': 'GND', '7': 'SIG4', '8': 'EN'}
RJ_NC6 = kigen.nc_net('Connector', '8P8C', 'J1', '6')
# '241 half b (OEb active high) does the work; half a is disabled (OEa high) with inputs grounded
BUF_NETS = {'19': 'EN', '20': '+5VF', '10': 'GND', '1': '+5VF', '2': 'GND', '4': 'GND', '6': 'GND', '8': 'GND',
            '17': 'SIG1', '15': 'SIG2', '13': 'SIG3', '11': 'SIG4',
            '3': 'Y1', '5': 'Y2', '7': 'Y3', '9': 'Y4'}
BUF_NC = ['12', '14', '16', '18']
NC_NETS = {'12': 'unconnected-(U1-O3a-Pad12)', '14': 'unconnected-(U1-O2a-Pad14)',
           '16': 'unconnected-(U1-O1a-Pad16)', '18': 'unconnected-(U1-O0a-Pad18)'}
PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3]}

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw RGB board', REV, '4 LED chains or servos, outputs wait for EN (D-060, D-065)')
sy = {}
sy['J1'] = s.symbol('Connector', '8P8C', 'J1', RJ[1], ':'.join(RJ[0]), 40, 60, fields=F(RJ), label_pins=RJ_NETS, nc_pins=['6'])
sy['J2'] = s.symbol('Connector_Generic', 'Conn_01x02', 'J2', XIN[1], ':'.join(XIN[0]), 40, 110, fields=F(XIN), label_pins={'1': 'GND', '2': '+5V'})
sy['J3'] = s.symbol('Connector_Generic', 'Conn_01x02', 'J3', XOUT[1], ':'.join(XOUT[0]), 40, 130, fields=F(XOUT), label_pins={'1': 'GND', '2': '+5V'})
sy['F1'] = s.symbol('Device', 'Polyfuse', 'F1', PTC[1], ':'.join(PTC[0]), 80, 110, fields=F(PTC), label_pins={'1': '+5VF', '2': '+5V'})
sy['C1'] = s.symbol('Device', 'C_Polarized', 'C1', CB[1], ':'.join(CB[0]), 100, 110, fields=F(CB), label_pins={'1': '+5VF', '2': 'GND'})
sy['C2'] = s.symbol('Device', 'C', 'C2', CD[1], ':'.join(CD[0]), 115, 110, fields=F(CD), label_pins={'1': '+5VF', '2': 'GND'})
sy['U1'] = s.symbol('74xx', '74LS241', 'U1', BUF[1], ':'.join(BUF[0]), 110, 60, fields=F(BUF), label_pins=BUF_NETS, nc_pins=BUF_NC)
sy['R5'] = s.symbol('Device', 'R', 'R5', RPD[1], ':'.join(RV), 80, 140, fields=F(RPD), label_pins={'1': 'EN', '2': 'GND'})
sy['R6'] = s.symbol('Device', 'R', 'R6', RLED[1], ':'.join(RV), 95, 140, fields=F(RLED), label_pins={'1': 'EN', '2': 'LED_A'})
sy['D1'] = s.symbol('Device', 'LED', 'D1', LED[1], ':'.join(LED[0]), 110, 140, fields=F(LED), label_pins={'1': 'GND', '2': 'LED_A'})
for k in range(1, 5):
    x = 150 + (k - 1) * 30
    sy['R%d' % k] = s.symbol('Device', 'R', 'R%d' % k, RSER[1], ':'.join(RV), x, 40, fields=F(RSER), label_pins={'1': 'Y%d' % k, '2': 'OUT%d' % k})
    sy['R%d' % (k + 6)] = s.symbol('Device', 'R', 'R%d' % (k + 6), RPD[1], ':'.join(RV), x, 65, fields=F(RPD), label_pins={'1': 'OUT%d' % k, '2': 'GND'})
    sy['J%d' % (k + 3)] = s.symbol('Connector_Generic', 'Conn_01x03', 'J%d' % (k + 3), HDR[1], ':'.join(HDR[0]), x, 90, fields=F(HDR),
                                   label_pins={'1': 'OUT%d' % k, '2': '+5VF', '3': 'GND'})
    sy['J%d' % (k + 7)] = s.symbol('Connector_Generic', 'Conn_01x03', 'J%d' % (k + 7), PADS[1], ':'.join(PADS[0]), x, 115, fields=F(PADS),
                                   label_pins={'1': 'OUT%d' % k, '2': '+5VF', '3': 'GND'})
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 40 + i * 15, 165, in_bom=False) for i in range(4)]
s.power_flag('+5V', 60, 100, 1); s.power_flag('GND', 60, 150, 2); s.power_flag('EN', 60, 75, 3); s.power_flag('+5VF', 80, 95, 4)
s.text('Channel k: buffer -> 330R -> servo header pin 1 and strip pad 1 (DATA). 10k pulls it low while EN is off.', 140, 140)
s.text('Plug a strip OR a servo into each channel, never both (D-066). 5 V only on the XT30s.', 140, 146)
s.text('XT30: IN male, OUT female, wired straight through; F1 protects only this board (D-064).', 140, 152)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
kigen.lib_tables(HERE, ['Connector', 'Connector_Generic', 'Mechanical', 'Device', '74xx', 'power'],
                 ['Connector_RJ', 'Connector_AMASS', 'Connector_PinHeader_2.54mm', 'Connector_Wire', 'Package_DIP',
                  'Fuse', 'Capacitor_THT', 'Resistor_THT', 'LED_THT', 'MountingHole'])

# ------------------------------------------------------------------ board
h = kigen.board_helpers(pcbnew)
b = h['new_board'](W, D, SCH)
names = ['GND', '+5V', '+5VF', 'EN', 'LED_A'] + ['SIG%d' % k for k in range(1, 5)] + ['Y%d' % k for k in range(1, 5)] + ['OUT%d' % k for k in range(1, 5)]
nets = h['nets'](b, ['/' + n for n in names] + list(NC_NETS.values()) + [RJ_NC6])
N = lambda n: nets['/' + n]
h['holes'](b, W, D, hp, SCH)
fps = {}


def put(ref, part, x, y, rot, pad_nets, hide_ref=True):
    fp = h['place'](b, *part[0], ref, part[1], *A(x, y), rot=rot, path=sy[ref], sch_file=SCH,
                    pad_nets=PN(pad_nets), netmap=nets, fields=F(part))
    if hide_ref:
        fp.Reference().SetVisible(False)
    fps[ref] = fp
    return fp


P = lambda ref, n: h['pad_xy'](fps[ref], n)
FC, BC = pcbnew.F_Cu, pcbnew.B_Cu
T = lambda net, pts, layer, w=kigen.RULES['track']: h['track'](b, N(net), [A(*p) for p in pts], layer, w)

# back edge: RJ45 (left), XT30 IN and OUT (right). OUT is turned 180 so the + pads sit side by side.
put('J1', RJ, 22.0, 14.2, 180, RJ_NETS)
for pad in fps['J1'].Pads():
    if pad.GetNumber() in ('2', '5'):
        pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    if pad.GetNumber() == '6':
        pad.SetNet(nets[RJ_NC6])     # BENCH: never grounded here, or this board would turn bench mode on
put('J2', XIN, 46.0, 4.0, 0, {'1': 'GND', '2': '+5V'})
put('J3', XOUT, 63.0, 4.0, 180, {'1': 'GND', '2': '+5V'})
for ref in ('J2', 'J3'):
    for it in list(fps[ref].GraphicalItems()):
        if isinstance(it, pcbnew.PCB_TEXT) and it.GetText() == '+':
            fps[ref].Remove(it)
put('F1', PTC, 65.6, 15.3, 90, {'1': '+5VF', '2': '+5V'})
put('C1', CB, 61.0, 16.0, 180, {'1': '+5VF', '2': 'GND'})
# buffer: rows run along x; pin 1 bottom-left, pin 20 above it
X0, YB, YT = 30.0, 19.0, 11.38
put('U1', BUF, X0, YB, 90, BUF_NETS, hide_ref=False)
for pad in fps['U1'].Pads():
    if pad.GetNumber() in NC_NETS:
        pad.SetNet(nets[NC_NETS[pad.GetNumber()]])
px = lambda pin: X0 + 2.54 * ((pin - 1) if pin <= 10 else (20 - pin))   # column of a DIP pin
put('C2', CD, 30.0, 23.0, 180, {'1': '+5VF', '2': 'GND'})
# EN pull-down and EN light, left of channel 1
put('R5', RPD, 3.0, 19.6, -90, {'1': 'EN', '2': 'GND'})
put('R6', RLED, 6.2, 19.6, -90, {'1': 'EN', '2': 'LED_A'})
put('D1', LED, 6.2, 27.3, 90, {'1': 'GND', '2': 'LED_A'})

# front: 4 channels at a 13.6 mm pitch. Per channel, left to right: R (series over pull-down),
# servo header S/+/-, strip pads D/+/-.
CH = [17.6 + 13.6 * i for i in range(4)]
DY = D - 37.5   # the channel row follows the front edge
YR, YH, YP, YBUS = 22.5 + DY, 28.2 + DY, 34.9 + DY, 32.3 + DY
for k, c in enumerate(CH, 1):
    put('R%d' % k, RSER, c - 6.8, YR, -90, {'1': 'Y%d' % k, '2': 'OUT%d' % k})
    put('R%d' % (k + 6), RPD, c - 6.8, YR + 5.2, -90, {'1': 'OUT%d' % k, '2': 'GND'})
    put('J%d' % (k + 3), HDR, c - 2.54, YH, 90, {'1': 'OUT%d' % k, '2': '+5VF', '3': 'GND'})
    put('J%d' % (k + 7), PADS, c - 4.8, YP, 0, {'1': 'OUT%d' % k, '2': '+5VF', '3': 'GND'}).SetExcludedFromBOM(False)

# ------------------------------------------------------------------ routing
# power: 5 V IN+ -> OUT+ (wide, straight); GND IN -> OUT on B.Cu below the plugs
T('+5V', [(51.0, 4.0), (58.0, 4.0)], FC, 3.0)
T('GND', [(46.0, 4.0), (46.0, 7.6), (63.0, 7.6), (63.0, 4.0)], BC, 2.0)
T('+5V', [(58.0, 4.0), (58.0, 7.0), (64.5, 7.0), (66.8, 9.3), (66.8, 10.2)], FC, 1.5)
# fused 5 V: F1 -> C1+, and down the right side on both layers to the channel bus
T('+5VF', [(65.6, 15.3), (65.6, 16.0), (61.0, 16.0)], FC, 1.5)
for layer in (FC, BC):
    T('+5VF', [(65.6, 15.3), (65.6, YBUS)], layer, 1.5)
T('+5VF', [(CH[0], YBUS), (65.6, YBUS)], BC, 1.8)
for vy in (YBUS, YBUS - 1.0, YBUS - 2.0):
    h['via'](b, N('+5VF'), *A(65.6, vy))
# buffer supply: pin 20 <-> pin 1 (OEa off) through the body; pin 1 -> C2 -> channel 2's 5 V pin
T('+5VF', [(X0, YT), (X0, YB)], FC, 0.5)
T('+5VF', [(X0, YB), (X0, YH - 2.2), (CH[1], YH - 1.0), (CH[1], YH)], BC, 0.5)
# unused '241 half-a inputs (2, 4, 6, 8) and GND (10) tied on B.Cu inside the body
T('GND', [(px(2), 17.0), (px(10), 17.0)], BC, 0.4)
for pin in (2, 4, 6, 8, 10):
    T('GND', [(px(pin), 17.0), (px(pin), YB)], BC, 0.4)
# EN: RJ pin 8 -> R5, R6 and the '241 OEb (pin 19)
en = P('J1', '8')
ex, ey = en[0] - OX, en[1] - OY
T('EN', [(ex, ey), (ex, 18.7)], BC)
T('EN', [(3.0, 19.6), (3.0, 18.7), (28.0, 18.7), (28.0, 15.0), (px(19), 15.0), (px(19), YT)], BC)
T('EN', [(6.2, 18.7), (6.2, 19.6)], BC)
T('LED_A', [(6.2, 22.14), (6.2, 24.76)], FC)
# signals in: up from the RJ45, under its left mounting hole, up a column, along the top of the
# buffer and down into its pin. Staircased so nothing crosses.
lower = {1: 12.1, 2: 11.4, 3: 10.7, 4: 10.0}
col = {1: 27.7, 2: 27.0, 3: 26.3, 4: 25.6}
top = {1: 10.1, 2: 9.4, 3: 8.7, 4: 8.0}
pin_in = {1: 17, 2: 15, 3: 13, 4: 11}
rj_pin = {1: '1', 2: '3', 3: '4', 4: '7'}
for k in range(1, 5):
    x, y = P('J1', rj_pin[k]); x, y = x - OX, y - OY
    T('SIG%d' % k, [(x, y), (x, lower[k]), (col[k], lower[k]), (col[k], top[k]),
                    (px(pin_in[k]), top[k]), (px(pin_in[k]), YT)], FC)
# signals out: Y pins (3, 5, 7, 9) down to each channel's series resistor
pin_out = {1: 3, 2: 5, 3: 7, 4: 9}
lvl = {1: 20.3, 2: 20.9, 3: 21.5}
for k in (1, 2, 3):
    T('Y%d' % k, [(px(pin_out[k]), YB), (px(pin_out[k]), lvl[k]), (CH[k - 1] - 6.8, lvl[k]), (CH[k - 1] - 6.8, YR)], FC)
T('Y4', [(px(9), YB), (px(9), 20.3), (CH[3] - 6.8, 21.6), (CH[3] - 6.8, YR)], FC)
# per channel: R -> pull-down -> header S -> strip D; header + -> strip + (and the bus); - -> -
for k, c in enumerate(CH, 1):
    T('OUT%d' % k, [(c - 6.8, YR + 2.54), (c - 6.8, YR + 5.2)], FC)
    T('OUT%d' % k, [(c - 6.8, YR + 5.2), (c - 2.54, YH)], FC)
    T('OUT%d' % k, [(c - 2.54, YH), (c - 4.8, YP)], FC, 0.4)
    T('+5VF', [(c, YH), (c, YP)], FC, 1.5)
    h['via'](b, N('+5VF'), *A(c, YBUS))
    T('GND', [(c + 2.54, YH), (c + 4.8, YP)], FC, 1.2)

# ------------------------------------------------------------------ silkscreen
TX = lambda t, x, y, size=0.8, **kw: h['text'](b, t, *A(x, y), size, **kw)
TX('RGB BOARD', 34.0, 2.4, 1.2, bold=True)
TX('4 CHAINS OR SERVOS', 34.0, 4.4)
TX('+', 54.5, 4.0, 1.0, bold=True)
TX('5 V IN', 48.5, 9.6)
TX('5 V OUT', 60.5, 9.6)
TX('EN', 3.0, 26.0, 0.8, bold=True)
for k, c in enumerate(CH, 1):
    TX('CH%d' % k, c + 1.4, 24.6 + DY, 1.0, bold=True)
    for dx, lab in ((-2.54, 'S'), (0, '+'), (2.54, '−')):
        TX(lab, c + dx, 30.7 + DY, 0.8, bold=True)
    for dx, lab in ((-4.8, 'D'), (1.3, '+'), (4.8, '−')):
        TX(lab, c + dx, 33.0 + DY, 0.8, bold=True)
BS = pcbnew.B_SilkS
TX('vukery-hw · RGB BOARD · rev %s · MIT' % REV, 40.0, 13.0, 1.0, layer=BS)
TX('STRIP OR SERVO ON EACH CHANNEL, NEVER BOTH', 40.0, 15.5, 0.8, layer=BS)
TX('5 V ONLY · OUTPUTS WAIT FOR EN', 31.0, 4.4, 0.8, layer=BS)

h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
