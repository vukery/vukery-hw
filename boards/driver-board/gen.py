"""Generate the vukery-hw driver board (rev A): schematic, PCB, routing, pours (MIT).

4 low-side channels (coils, flashers, motors, relays or GI), 100 V logic-level TO-220 MOSFETs, MIC4427 gate drivers
powered from EN, 5x20 fuse, XT60 IN/OUT straight through, 8 terminals in V+/OUT pairs.
All through-hole (D-074), 75 x 50 mm (D-075). Spec: README.md in this folder.
Power paths are routed here by hand and locked; Freerouting routes the logic (kigen.autoroute).
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'driver-board', 'A'
W, D = 75.0, 50.0
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
RJ = (('Connector_RJ', 'RJ45_Amphenol_54602-x08_Horizontal'), 'RJ45 8P8C', 'R-RJ45S08P-A004', 'Ckmtw unshielded 8P8C (LCSC C2902702), same holes as Amphenol 54602-908LF; either fits')
XIN = (('Connector_AMASS', 'AMASS_XT60-M_1x02_P7.20mm_Vertical'), 'XT60 male (POWER IN)', 'XT60PW-M', 'Amass vertical PCB; verify the part matches the footprint')
XOUT = (('Connector_AMASS', 'AMASS_XT60-F_1x02_P7.20mm_Vertical'), 'XT60 female (POWER OUT)', 'XT60PW-F', 'Amass vertical PCB; verify the part matches the footprint')
FUSE = (('Fuse', 'Fuseholder_Clip-5x20mm_Littelfuse_111_Lateral_P18.80x5.00mm_D1.17mm_Horizontal'), '5x20 fuse clips',
        '01110501Z', 'Littelfuse 111 clips x2; fuse 5x20 slow-blow, value per use (D-017)')
DRV = (('Package_DIP', 'DIP-8_W7.62mm'), 'MIC4427YN', 'MIC4427YN', 'Microchip dual non-inverting gate driver; TC4427ACPA fits too')
Q = (('Package_TO_SOT_THT', 'TO-220-3_Vertical'), 'JMTC320N10A', 'JMTC320N10A', 'JieJie 100 V 30 A, 36 mOhm at 4.5 V, TO-220 G-D-S (LCSC C2890433); Infineon IRL540NPBF fits too (D-032)')
DF = (('Diode_THT', 'D_DO-41_SOD81_P2.54mm_Vertical_AnodeUp'), 'UF4007', 'UF4007', 'flyback, 1 A 1000 V ultrafast, mounted upright')
R04 = ('Resistor_THT', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical')
RG = (R04, '10R', 'MFR-12FTF52-10R', 'Yageo 1/6 W, upright')
RGPD = (R04, '10k', 'MFR-12FTF52-10K', 'Yageo 1/6 W, upright')
RLED = (R04, '1k', 'MFR-12FTF52-1K', 'Yageo 1/6 W, upright')
RHV = (('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical'), '22k', 'MFR-25FBF52-22K', 'Yageo 1/4 W: 0.1 W at 48 V')
RNIN = (('Resistor_THT', 'R_Array_SIP5'), '4x10k bussed', '4605X-101-103LF', 'Bourns SIP-5, pin 1 common')
LEDA = (('LED_THT', 'LED_D3.0mm'), 'LED amber 3 mm', 'LTL-4251', 'Lite-On yellow diffused 3 mm, or any 3 mm amber/yellow')
LEDR = (('LED_THT', 'LED_D3.0mm'), 'LED red 3 mm (HV)', '204-10SDRD/S530-A3-L', 'Everlight red diffused 3 mm, or any 3 mm red')
C10 = (('Capacitor_THT', 'CP_Radial_D5.0mm_P2.00mm'), '10uF 25V', 'GR106M025D11RR0VH4FP0', 'CX 10 uF 25 V 5 x 11 (LCSC C19576), or any 10 uF 25 V, 5 mm, 2 mm pitch')
C100 = (('Capacitor_THT', 'C_Disc_D3.0mm_W1.6mm_P2.50mm'), '100nF', '178MU0006', 'KNSCHA 100 nF 50 V X7R (LCSC C5632430), or any 100 nF 50 V X7R, 2.5 mm pitch')
BSW = (('Button_Switch_THT', 'SW_DIP_SPSTx01_Slide_9.78x4.72mm_W7.62mm_P2.54mm'), 'DIP x1 (BENCH)', 'DS01-254-S-01BE',
       'Same Sky 1-way DIP slide switch, or any 1-way 2.54 mm DIP slide on 7.62 mm rows; ON = bench mode')
TB = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-8-5.08_1x08_P5.08mm_Horizontal'), '8-way 5.08 mm screw terminal',
      'KF128-5.08-8P-KIT', 'four KF128-5.08-2P interlocking screw blocks (Cixi Kefa, LCSC C474952), or any 5.08 mm 8-way; rated >= 10 A')

RJ_NETS = {'1': 'SIG1', '2': 'GND', '3': 'SIG2', '4': 'SIG3', '5': 'GND', '6': 'BENCH', '7': 'SIG4', '8': 'EN'}
TB_NETS = {'1': 'VF', '2': 'OUT1', '3': 'VF', '4': 'OUT2', '5': 'VF', '6': 'OUT3', '7': 'VF', '8': 'OUT4'}
# U1 drives channels 1 (B) and 2 (A); U2 channels 3 (B) and 4 (A)
U_NETS = {1: {'2': 'SIG2', '4': 'SIG1', '7': 'DRV2', '5': 'DRV1', '6': 'EN', '3': 'GND'},
          2: {'2': 'SIG4', '4': 'SIG3', '7': 'DRV4', '5': 'DRV3', '6': 'EN', '3': 'GND'}}
PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3]}

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw driver board', REV, '4 low-side channels; gate drivers run from EN (D-060)')
sy = {}
def sym(lib, name, ref, part, x, y, nets, **kw):
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=nets, **kw)
sym('Connector', '8P8C', 'J1', RJ, 40, 50, RJ_NETS)
sym('Connector_Generic', 'Conn_01x02', 'J2', XIN, 40, 100, {'1': 'GND', '2': 'VIN'})
sym('Connector_Generic', 'Conn_01x02', 'J3', XOUT, 40, 120, {'1': 'GND', '2': 'VIN'})
sym('Device', 'Fuse', 'F1', FUSE, 70, 100, {'1': 'VF', '2': 'VIN'})
sym('Driver_FET', 'MIC4427', 'U1', DRV, 100, 50, U_NETS[1], nc_pins=['1', '8'])
sym('Driver_FET', 'MIC4427', 'U2', DRV, 100, 80, U_NETS[2], nc_pins=['1', '8'])
sym('Device', 'C_Polarized', 'C1', C10, 70, 140, {'1': 'EN', '2': 'GND'})
sym('Device', 'C', 'C2', C100, 85, 140, {'1': 'EN', '2': 'GND'})
sym('Device', 'C', 'C3', C100, 100, 140, {'1': 'EN', '2': 'GND'})
sym('Device', 'R_Network04', 'RN1', RNIN, 130, 140, {'1': 'GND', '2': 'SIG1', '3': 'SIG2', '4': 'SIG3', '5': 'SIG4'})
sym('Device', 'R', 'R13', RHV, 160, 140, {'1': 'VF', '2': 'HV_A'})
sym('Switch', 'SW_DIP_x01', 'SW1', BSW, 200, 140, {'1': 'BENCH', '2': 'GND'})
sym('Device', 'LED', 'D9', LEDR, 175, 140, {'1': 'GND', '2': 'HV_A'})
sym('Connector', 'Screw_Terminal_01x08', 'J4', TB, 250, 80, TB_NETS)
for k in range(1, 5):
    x = 140 + (k - 1) * 25
    sym('Device', 'R', 'R%d' % k, RG, x, 40, {'1': 'DRV%d' % k, '2': 'G%d' % k})
    sym('Device', 'R', 'R%d' % (k + 4), RGPD, x, 60, {'1': 'G%d' % k, '2': 'GND'})
    sym('Transistor_FET', 'BUZ11', 'Q%d' % k, Q, x, 85, {'1': 'G%d' % k, '2': 'OUT%d' % k, '3': 'GND'})
    sym('Device', 'D', 'D%d' % k, DF, x, 105, {'1': 'VF', '2': 'OUT%d' % k})
    sym('Device', 'R', 'R%d' % (k + 8), RLED, x, 120, {'1': 'DRV%d' % k, '2': 'LED%d' % k})
    sym('Device', 'LED', 'D%d' % (k + 4), LEDA, x + 10, 120, {'1': 'GND', '2': 'LED%d' % k})
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 40 + i * 15, 170, in_bom=False) for i in range(4)]
s.power_flag('VIN', 60, 90, 1); s.power_flag('GND', 60, 160, 2); s.power_flag('EN', 60, 40, 3); s.power_flag('VF', 80, 90, 4)
s.text('Low-side switching: the load sits between V+ and OUT n, at whatever voltage is on POWER IN (<= 48 V, D-071).', 30, 185)
s.text('EN powers the gate drivers: with EN off they are unpowered and 10k pulls every gate low (D-060).', 30, 190)
s.text('BENCH (RJ45 6): SW1 ON grounds it; the node then runs its saved bench rules with no host (firmware/PROTOCOL.md).', 30, 200)
s.text('The node ground (RJ45 2/5) joins the power ground here: the drivers reference the MOSFET sources.', 30, 195)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
kigen.lib_tables(HERE, ['Connector', 'Connector_Generic', 'Mechanical', 'Device', 'Driver_FET', 'Transistor_FET', 'Switch', 'power'],
                 ['Connector_RJ', 'Connector_AMASS', 'Fuse', 'Package_DIP', 'Package_TO_SOT_THT', 'Diode_THT',
                  'Resistor_THT', 'LED_THT', 'Capacitor_THT', 'TerminalBlock_Phoenix', 'MountingHole', 'Button_Switch_THT'])

# ------------------------------------------------------------------ board: placement
h = kigen.board_helpers(pcbnew)
b = h['new_board'](W, D, SCH)
names = ['GND', 'VIN', 'VF', 'EN', 'HV_A', 'BENCH'] + ['%s%d' % (p, k) for p in ('SIG', 'DRV', 'G', 'OUT', 'LED') for k in range(1, 5)]
NC = {(u, p): 'unconnected-(%s-NC-Pad%s)' % (u, p) for u in ('U1', 'U2') for p in ('1', '8')}
nets = h['nets'](b, ['/' + n for n in names] + list(NC.values()))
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

FC, BC = pcbnew.F_Cu, pcbnew.B_Cu
def T(net, pts, layer, w=kigen.RULES['track']):
    h['track'](b, N(net), [A(*p) for p in pts], layer, w, locked=True)

put('J1', RJ, 23.0, 14.2, 180, RJ_NETS)
put('J2', XIN, 31.6, 5.0, 0, {'1': 'GND', '2': 'VIN'})
put('J3', XOUT, 55.49, 5.0, 180, {'1': 'GND', '2': 'VIN'})   # + pads side by side
put('F1', FUSE, 61.5, 31.0, 90, {'1': 'VF', '2': 'VIN'})     # VIN clip at the top, VF at the bottom
put('U1', DRV, 28.0, 11.46, 0, U_NETS[1])
put('U2', DRV, 39.0, 11.46, 0, U_NETS[2])
put('C1', C10, 51.0, 16.0, 0, {'1': 'EN', '2': 'GND'})
put('C2', C100, 57.0, 12.6, -90, {'1': 'EN', '2': 'GND'})
put('C3', C100, 57.0, 17.4, -90, {'1': 'EN', '2': 'GND'})
CHX = [13.6 + 11.6 * i for i in range(4)]   # left edge of each channel column
for k, xc in enumerate(CHX, 1):
    m, xd = xc + 4.1, xc + 9.3
    put('R%d' % k, RG, m - 2.54, 22.0, 0, {'1': 'DRV%d' % k, '2': 'G%d' % k})
    put('R%d' % (k + 4), RGPD, xc + 1.25, 26.6, -90, {'1': 'G%d' % k, '2': 'GND'})
    put('Q%d' % k, Q, m, 26.6, -90, {'1': 'G%d' % k, '2': 'OUT%d' % k, '3': 'GND'})
    put('D%d' % k, DF, xd, 26.0, -90, {'1': 'VF', '2': 'OUT%d' % k})
    ly = 21.0 + 5.0 * (k - 1)
    put('D%d' % (k + 4), LEDA, 2.0, ly, 0, {'1': 'GND', '2': 'LED%d' % k})
    put('R%d' % (k + 8), RLED, 10.14, ly, 180, {'1': 'DRV%d' % k, '2': 'LED%d' % k})
put('RN1', RNIN, 1.5, 40.2, 0, {'1': 'GND', '2': 'SIG1', '3': 'SIG2', '4': 'SIG3', '5': 'SIG4'})
put('R13', RHV, 65.0, 35.8, 0, {'1': 'VF', '2': 'HV_A'})
put('D9', LEDR, 60.0, 40.0, 0, {'1': 'GND', '2': 'HV_A'})
put('SW1', BSW, 4.5, 17.0, 90, {'1': 'BENCH', '2': 'GND'})   # top-left corner, upright, beside the RJ45
TBX = 19.72
put('J4', TB, TBX, D - 5.4, 0, TB_NETS)
for (u, pn), net in NC.items():
    for p in fps[u].Pads():
        if p.GetNumber() == pn:
            p.SetNet(nets[net])
# high-current pads (and the RJ45 grounds, boxed in by signals) join the pours solid
for ref, pads in [('J1', '25'), ('J2', '1'), ('J3', '1')] + [('Q%d' % k, '3') for k in range(1, 5)]:
    for p in fps[ref].Pads():
        if p.GetNumber() in pads:
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# ------------------------------------------------------------------ board: power paths by hand (locked)
YBUS = 36.0
T('VIN', [(38.8, 5.0), (48.29, 5.0)], FC, 4.0)                                   # IN+ -> OUT+
T('VIN', [(49.8, 5.0), (49.8, 10.3), (61.5, 10.3), (61.5, 12.2)], FC, 2.5)        # -> fuse clip
T('VIN', [(61.5, 12.2), (66.5, 12.2)], FC, 2.0)
T('GND', [(31.6, 5.0), (31.6, 9.3), (55.49, 9.3), (55.49, 5.0)], BC, 2.0)         # IN- -> OUT-
T('VF', [(61.5, 31.0), (66.5, 31.0)], FC, 2.0)
T('VF', [(61.5, 31.0), (61.5, YBUS), (TBX, YBUS)], BC, 2.5)                       # V+ bus
for k in range(4):
    T('VF', [(TBX + 10.16 * k, YBUS), (TBX + 10.16 * k, D - 5.4)], BC, 2.0)        # bus -> V+ terminals
OUTX = [TBX + 5.08 + 10.16 * k for k in range(4)]
for k, xc in enumerate(CHX, 1):
    m, xd = xc + 4.1, xc + 9.3
    T('OUT%d' % k, [(m, 29.14), (xd, 28.54)], FC, 2.0)                             # drain -> diode anode
    T('OUT%d' % k, [(xd, 28.54), (xd, 33.0), (OUTX[k - 1], 35.5), (OUTX[k - 1], D - 5.4)], FC, 2.0)
    T('VF', [(xd, 26.0), (xc + 11.2, 26.9), (xc + 11.2, YBUS)], BC, 1.0)          # diode cathode -> bus
    T('G%d' % k, [(m, 22.0), (m, 26.6)], FC, 0.5)                                  # Rg -> gate
    T('G%d' % k, [(m, 26.6), (xc + 1.25, 26.6)], FC, 0.5)                          # gate -> pull-down

# ------------------------------------------------------------------ silkscreen
TX = lambda t, x, y, size=0.8, **kw: h['text'](b, t, *A(x, y), size, **kw)
for k in range(4):
    TX('+', TBX + 10.16 * k, D - 12.0, 1.0, bold=True)
    TX('%d' % (k + 1), OUTX[k], D - 12.0, 1.0, bold=True)
for k, xc in enumerate(CHX, 1):
    TX('%d' % k, 12.1, 21.0 + 5.0 * (k - 1), 0.8, bold=True)
TX('HV', 64.0, 42.6, 0.8, bold=True)
TX('BENCH', 8.7, 13.2, 0.8, bold=True).SetTextAngle(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
BS = pcbnew.B_SilkS
TX('vukery-hw · DRIVER BOARD · rev %s · MIT' % REV, 37.5, 47.6, 1.0, layer=BS)
TX('LOW SIDE: LOAD BETWEEN + AND n · 48 V MAX', 37.5, 40.6, 0.8, layer=BS)

kigen.autoroute(pcbnew, b, HERE, NAME)
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
