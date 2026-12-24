"""Generate the vukery-hw core power board (rev A): schematic, PCB, routing, pours (MIT).

48 V in twice (COIL IN, LOGIC IN), each with a fuse, TVS and NTC inrush limiter. The coil bank
(2 x 10,000 uF 80 V, D-083) feeds a high-side N-MOSFET that only conducts while the coin door is
closed (opto + isolated 1 W 12 V gate supply); a second opto gives a COIL ON contact for a switch
input. Two fused XT60 coil outputs. The logic input charges a small bank and goes out to a
48 -> 12 V module; the module's 12 V (or the owner's own 12 V) comes back and is shared out:
3 XT30 node feeds and a 12 V terminal on PTCs, and a 5x20-fused XT60 to the rails board.
All through-hole (D-074), 100 x 100 mm (D-082). Spec: README.md in this folder.
High-current paths are routed here by hand and locked; Freerouting routes the rest.
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'core-power-board', 'A'
W, D = 100.0, 100.0
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
TB_BIG = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal'), '2-way 5.08 mm terminal, 24 A',
          '1711725', 'Phoenix MKDS 3/ 2-5,08 (order no. 1711725; 24 A, 2.5 mm2) or equivalent')
TB_GND = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-3-3-5.08_1x03_P5.08mm_Horizontal'), '3-way 5.08 mm terminal, 24 A',
          '1711738', 'Phoenix MKDS 3/ 3-5,08 (order no. 1711738); the machine ground point')
TB2 = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'), '2-way 5.08 mm terminal',
       '1715721', 'Phoenix MKDS 1,5/ 2-5,08 (order no. 1715721) or any 5.08 mm')
TB4 = (('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal'), '4-way 5.08 mm terminal',
       '1715747', 'Phoenix MKDS 1,5/ 4-5,08 (order no. 1715747) or any 5.08 mm, rated >= 13 A')
XT60F = (('Connector_AMASS', 'AMASS_XT60-F_1x02_P7.20mm_Vertical'), 'XT60 female (OUT)', 'XT60PW-F',
         'Amass vertical PCB; verify the part matches the footprint')
XT30F = (('Connector_AMASS', 'AMASS_XT30UPB-F_1x02_P5.0mm_Vertical'), 'XT30 female (12 V OUT)', 'XT30UPB-F', 'Amass vertical PCB')
FUSE = (('Fuse', 'Fuseholder_Clip-5x20mm_Littelfuse_111_Lateral_P18.80x5.00mm_D1.17mm_Horizontal'), '5x20 fuse clips',
        '01110501Z', 'Littelfuse 111 clips x2; 5x20 slow-blow fuse, value per machine')
FUSE12 = (FUSE[0], '5x20 fuse clips', '01110501Z',
          'Littelfuse 111 clips x2; 5x20 slow-blow, value per the rails load (<= 10 A)')
CAN = (('Capacitor_THT', 'CP_Radial_D35.0mm_P10.00mm_SnapIn'), '10000uF 80V', 'ESMH800VNN103MA50U',
       'Chemi-Con ESMH 35 x 50 mm snap-in (D-083); Nichicon LLS1K103MELC or Rubycon 80USG10000MEFCSN35X50 also fit')
C1000 = (('Capacitor_THT', 'CP_Radial_D18.0mm_P7.50mm'), '1000uF 100V', 'ERS1KM102M35OT',
         'AISHI 18 x 35 105 C (LCSC C724666), or any 1000 uF >= 80 V, 18 mm, 7.5 mm pitch')
C470 = (('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm'), '470uF 25V', 'UHE1E471MPD', 'any 470 uF 25 V, 10 mm, 5 mm pitch')
C10 = (('Capacitor_THT', 'CP_Radial_D5.0mm_P2.00mm'), '10uF 25V', 'GR106M025D11RR0VH4FP0', 'CX 10 uF 25 V 5 x 11 (LCSC C19576), or any 10 uF 25 V, 5 mm, 2 mm pitch')
NTC_C = (('Varistor', 'RV_Disc_D16.5mm_W6.7mm_P7.5mm'), 'NTC 2.5R 9A', 'SL152R509',
         'Vishay Ametherm SL15 2.5 ohm 9 A 40 J, 16 mm (coil bank inrush ~29 J); leads 7.8 mm, bend to 7.5')
NTC_L = (('Varistor', 'RV_Disc_D12mm_W5mm_P7.5mm'), 'NTC 15R 4A', 'SL12 15004', 'Ametherm SL12 inrush limiter (logic); verify lead pitch')
TVS48 = (('Diode_THT', 'D_DO-201AD_P12.70mm_Horizontal'), '1.5KE68A', '1.5KE68A', '58 V stand-off TVS, 1500 W, unidirectional')
TVS12 = (('Diode_THT', 'D_DO-15_P5.08mm_Vertical_AnodeUp'), 'P6KE16A', 'P6KE16A', '13.6 V stand-off TVS, 600 W, upright')
SCHOT = (('Diode_THT', 'D_DO-201AD_P12.70mm_Horizontal'), 'SB5100', 'SB5100_AY_10001', 'PANJIT SB5100 (or MDD SR5100), 5 A 100 V Schottky: catches the coil bus when Q1 opens')
ZEN = (('Diode_THT', 'D_DO-41_SOD81_P2.54mm_Vertical_AnodeUp'), '1N4744A', '1N4744A', '15 V zener, gate-source clamp, upright')
Q = (('Package_TO_SOT_THT', 'TO-220-3_Vertical'), 'IRFB4110', 'IRFB4110PBF', 'Infineon 100 V 3.7 mOhm N-MOSFET, high side')
ISO = (('Converter_DCDC', 'Converter_DCDC_TRACO_TME_03xxS_05xxS_12xxS_Single_THT'), 'TME 1212S', 'TME 1212S',
       'Traco (or Murata MEE1S1212SC; Mornsun B1212S-1WR3 in 43s) 1 W isolated 12 -> 12 V, SIP-4: 1 GND, 2 +Vin, 3 -Vout, 4 +Vout')
OPTO = (('Package_DIP', 'DIP-4_W7.62mm'), 'PC817C', 'LTV-817-C', 'Lite-On LTV-817-C (rank C, CTR 200-400 %); Sharp PC817 rank C fits too')
R2W = (('Resistor_THT', 'R_Axial_DIN0414_L11.9mm_D4.5mm_P5.08mm_Vertical'), None, None, '2 W metal oxide, upright')
R4K7 = (R2W[0], '4.7k 2W', 'MO2WS-4K7±5%-TT63', 'bleeder: 0.5 W at 48 V, bank below 5 V in ~4 min')
R10K2 = (R2W[0], '10k 2W', 'MOR02SJ0103A10', 'UNI-ROYAL 2 W metal oxide (or any 2 W), upright')
R04 = ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical')
R22K = (R04, '22k', 'MFR-25FBF52-22K', 'Yageo 1/4 W, upright: 0.1 W at 48 V')
R10K = (R04, '10k', 'MFR-25FBF52-10K', 'Yageo 1/4 W, upright')
R1K = (R04, '1k', 'MFR-25FBF52-1K', 'Yageo 1/4 W, upright')
R2K2 = (R04, '2.2k', 'MFR-25FBF52-2K2', 'Yageo 1/4 W, upright')
PTC = (('Capacitor_THT', 'C_Disc_D9.0mm_W2.5mm_P5.00mm'), 'PTC 1.1 A', 'MF-R110', 'Bourns radial PTC, 1.1 A hold, 30 V')
LEDR = (('LED_THT', 'LED_D3.0mm'), 'LED red 3 mm', '204-10SDRD/S530-A3-L', 'Everlight red diffused 3 mm, or any 3 mm red')
LEDG = (('LED_THT', 'LED_D3.0mm'), 'LED green 3 mm', '204-10SYGD/S530-E2', 'Everlight green diffused 3 mm, or any 3 mm green')
JMP = (('Connector_PinHeader_2.54mm', 'PinHeader_1x02_P2.54mm_Vertical'), 'jumper (no door switch)', 'PH1-02-UA', '2-pin header + shunt')

PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3]}

# ref: (part, symbol lib, symbol name, pin nets)
PARTS = {
    # coil input and bank
    'J1': (TB_BIG, 'Connector', 'Screw_Terminal_01x02', {'1': 'CIN', '2': 'GND'}),
    'F1': (FUSE, 'Device', 'Fuse', {'1': 'CIN', '2': 'CIN_F'}),
    'D1': (TVS48, 'Device', 'D_Zener', {'1': 'CIN_F', '2': 'GND'}),
    'TH1': (NTC_C, 'Device', 'Thermistor_NTC', {'1': 'CIN_F', '2': 'BANK'}),
    'C1': (CAN, 'Device', 'C_Polarized', {'1': 'BANK', '2': 'GND'}),
    'C2': (CAN, 'Device', 'C_Polarized', {'1': 'BANK', '2': 'GND'}),
    'R1': (R4K7, 'Device', 'R', {'1': 'BANK', '2': 'GND'}),
    'R2': (R22K, 'Device', 'R', {'1': 'BANK', '2': 'HVB'}),
    'D6': (LEDR, 'Device', 'LED', {'1': 'GND', '2': 'HVB'}),
    # coin-door interlock: Q1 high side, gate from the isolated supply through U1
    'Q1': (Q, 'Transistor_FET', 'BUZ11', {'1': 'GATE', '2': 'BANK', '3': 'COIL'}),
    'PS1': (ISO, 'Connector_Generic', 'Conn_01x04', {'1': 'GND', '2': '+12V', '3': 'COIL', '4': 'ISO'}),
    'C5': (C10, 'Device', 'C_Polarized', {'1': 'ISO', '2': 'COIL'}),
    'R5': (R1K, 'Device', 'R', {'1': '+12V', '2': 'DOOR_A'}),
    'U1': (OPTO, 'Isolator', 'PC817', {'1': 'DOOR_A', '2': 'DOOR', '3': 'GATE', '4': 'ISO'}),
    'J12': (TB2, 'Connector', 'Screw_Terminal_01x02', {'1': 'DOOR', '2': 'GND'}),
    'JP1': (JMP, 'Connector_Generic', 'Conn_01x02', {'1': 'DOOR', '2': 'GND'}),
    'R7': (R10K, 'Device', 'R', {'1': 'GATE', '2': 'COIL'}),
    'D5': (ZEN, 'Device', 'D_Zener', {'1': 'GATE', '2': 'COIL'}),
    'D4': (SCHOT, 'Device', 'D_Schottky', {'1': 'COIL', '2': 'GND'}),
    # COIL ON: light + opto contact for a switch input
    'R8': (R10K2, 'Device', 'R', {'1': 'COIL', '2': 'CON_A'}),
    'D8': (LEDR, 'Device', 'LED', {'1': 'CON_K', '2': 'CON_A'}),
    'U2': (OPTO, 'Isolator', 'PC817', {'1': 'CON_K', '2': 'GND', '3': 'CON_E', '4': 'CON_C'}),
    'J13': (TB2, 'Connector', 'Screw_Terminal_01x02', {'1': 'CON_C', '2': 'CON_E'}),
    # coil outputs
    'F2': (FUSE, 'Device', 'Fuse', {'1': 'COIL', '2': 'CO1'}),
    'F3': (FUSE, 'Device', 'Fuse', {'1': 'COIL', '2': 'CO2'}),
    'J5': (XT60F, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'CO1'}),
    'J6': (XT60F, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'CO2'}),
    # a light after each coil-output fuse: lit = 48 V on that output (door closed, fuse good)
    'R10': (R22K, 'Device', 'R', {'1': 'CO1', '2': 'OL1'}),
    'D10': (LEDR, 'Device', 'LED', {'1': 'GND', '2': 'OL1'}),
    'R11': (R22K, 'Device', 'R', {'1': 'CO2', '2': 'OL2'}),
    'D11': (LEDR, 'Device', 'LED', {'1': 'GND', '2': 'OL2'}),
    # logic input, bank, module
    'J2': (TB_BIG, 'Connector', 'Screw_Terminal_01x02', {'1': 'LIN', '2': 'GND'}),
    'F4': (FUSE, 'Device', 'Fuse', {'1': 'LIN', '2': 'LIN_F'}),
    'D2': (TVS48, 'Device', 'D_Zener', {'1': 'LIN_F', '2': 'GND'}),
    'TH2': (NTC_L, 'Device', 'Thermistor_NTC', {'1': 'LIN_F', '2': 'L48'}),
    'C3': (C1000, 'Device', 'C_Polarized', {'1': 'L48', '2': 'GND'}),
    'R3': (R10K2, 'Device', 'R', {'1': 'L48', '2': 'GND'}),
    'R4': (R22K, 'Device', 'R', {'1': 'L48', '2': 'HVL'}),
    'D7': (LEDR, 'Device', 'LED', {'1': 'GND', '2': 'HVL'}),
    'J4': (TB4, 'Connector', 'Screw_Terminal_01x04', {'1': 'L48', '2': 'GND', '3': '+12V', '4': 'GND'}),
    # 12 V
    'C4': (C470, 'Device', 'C_Polarized', {'1': '+12V', '2': 'GND'}),
    'D3': (TVS12, 'Device', 'D_Zener', {'1': '+12V', '2': 'GND'}),
    'R9': (R2K2, 'Device', 'R', {'1': '+12V', '2': 'L12'}),
    'D9': (LEDG, 'Device', 'LED', {'1': 'GND', '2': 'L12'}),
    'RT1': (PTC, 'Device', 'Polyfuse', {'1': '+12V', '2': 'N1'}),
    'RT2': (PTC, 'Device', 'Polyfuse', {'1': '+12V', '2': 'N2'}),
    'RT3': (PTC, 'Device', 'Polyfuse', {'1': '+12V', '2': 'N3'}),
    'J8': (XT30F, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'N1'}),
    'J9': (XT30F, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'N2'}),
    'J10': (XT30F, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'N3'}),
    'RT4': (PTC, 'Device', 'Polyfuse', {'1': '+12V', '2': 'AUX'}),
    'J11': (TB2, 'Connector', 'Screw_Terminal_01x02', {'1': 'AUX', '2': 'GND'}),
    'F5': (FUSE12, 'Device', 'Fuse', {'1': '+12V', '2': 'RAILS'}),
    'J7': (XT60F, 'Connector_Generic', 'Conn_01x02', {'1': 'GND', '2': 'RAILS'}),
    'J3': (TB_GND, 'Connector', 'Screw_Terminal_01x03', {'1': 'GND', '2': 'GND', '3': 'GND'}),
}

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw core power board', REV, '48 V coil and logic inputs, coin-door interlock, 12 V shared out')
sy = {}
for i, (ref, (part, lib, name, nets)) in enumerate(PARTS.items()):
    x, y = 30 + (i % 9) * 30, 30 + (i // 9) * 30
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=nets)
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 30 + i * 15, 230, in_bom=False)
      for i in range(4)]
for n, (net, x) in enumerate([('CIN', 100), ('LIN', 130), ('GND', 160), ('+12V', 190), ('ISO', 220)], 1):
    s.power_flag(net, x, 250, n)
s.text('Coil: Q1 conducts only with the coin door closed (U1 lit). Door open = no 48 V on the coil outputs.', 30, 265)
s.text('PS1 is isolated: its output rides on COIL (Q1 source), so the gate sits ~12 V above the source.', 30, 270)
s.text('JP1 shorts the door input for machines without a door switch. The banks stay charged: see the HV lights.', 30, 275)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
kigen.lib_tables(HERE, ['Connector', 'Connector_Generic', 'Mechanical', 'Device', 'Transistor_FET', 'Isolator', 'power'],
                 ['TerminalBlock_Phoenix', 'Connector_AMASS', 'Fuse', 'Capacitor_THT', 'Varistor', 'Diode_THT',
                  'Package_TO_SOT_THT', 'Converter_DCDC', 'Package_DIP', 'Resistor_THT', 'LED_THT',
                  'Connector_PinHeader_2.54mm', 'MountingHole'])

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

def box(ref, x0, y0, rot=0):
    """Place ref so its courtyard's top-left corner sits at (x0, y0)."""
    fp = put(ref, 0, 0, rot)
    fp.BuildCourtyardCaches()
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    fp.SetPosition(h['V'](*A(x0 - (pcbnew.ToMM(bb.GetLeft()) - OX), y0 - (pcbnew.ToMM(bb.GetTop()) - OY))))
    return fp

# top: the two coil-bank cans; right of them the coil outputs
box('C1', 1.7, 1.7)
box('C2', 37.6, 1.7)
box('J5', 75.5, 0.5)
box('J6', 75.5, 10.2)
box('F2', 75.8, 19.8)
box('F3', 75.8, 27.8)
# coil input row (terminal on the left edge)
box('J1', 0.3, 38.5, 270)
box('F1', 13.2, 38.2)
box('TH1', 36.75, 38.2)   # 17.0 mm courtyard between F1 (ends 36.58) and Q1 (54.0)
box('D1', 13.2, 46.6)
box('R1', 30.2, 46.6)
box('R2', 39.8, 46.6)
box('D6', 45.5, 46.6)
# interlock block
box('Q1', 54.0, 38.2)
box('D4', 65.2, 38.2)
box('D8', 82.0, 38.3)
box('PS1', 54.0, 44.0, 90)
box('U1', 66.6, 44.6)
box('U2', 77.0, 44.6)
box('R8', 54.0, 51.2)
box('C5', 63.6, 51.0)
box('D5', 69.7, 51.3)
box('R7', 76.2, 51.3)
box('R5', 81.6, 51.3)
# right edge: door, COIL ON, 12 V aux, ground block
box('J12', 88.8, 37.6, 90)
box('J13', 88.8, 49.2, 90)
box('J11', 88.8, 60.8, 90)
box('J3', 87.4, 72.4, 90)
# logic input (left edge), bank, module terminals (front edge)
box('J2', 0.3, 57.5, 270)
box('F4', 13.2, 57.2)
box('TH2', 13.2, 65.5)
box('R3', 26.3, 65.5)
box('D2', 13.2, 71.6)
box('R4', 30.2, 71.6)
box('D7', 30.4, 75.0)
box('C3', 37.2, 57.0)
box('J4', 8.5, 88.8)
# 12 V
box('C4', 56.5, 57.2)
box('D3', 67.6, 57.2)
box('R9', 76.8, 57.2)
box('JP1', 82.0, 56.9, 90)
box('D9', 67.6, 62.0)
box('RT4', 77.5, 62.5)
# output lights (front middle, under C3)
box('R10', 44.0, 76.6, 90); box('D10', 47.4, 76.6)
box('R11', 52.6, 76.6, 90); box('D11', 56.0, 76.6)
box('F5', 61.3, 78.6)
box('J7', 69.0, 88.3)
for k, x in enumerate([31.5, 44.5, 57.5]):
    box('J%d' % (8 + k), x, 92.8)
    box('RT%d' % (1 + k), x + 0.8, 88.6)

# the XT30 footprints' own +/- marks collide at this spacing; the plugs are keyed
for ref in ('J8', 'J9', 'J10'):
    for it in list(fps[ref].GraphicalItems()):
        if it.GetClass() == 'PCB_TEXT':
            fps[ref].Remove(it)
for ref, fp in fps.items():
    for p in fp.Pads():
        if p.GetNetname() == '/GND':
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

if os.environ.get('PLACE_ONLY'):
    pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
    for ref in sorted(fps):
        print(ref, ' '.join('%s:%s(%.2f,%.2f)' % (p.GetNumber(), p.GetNetname().lstrip('/'),
              pcbnew.ToMM(p.GetPosition().x) - OX, pcbnew.ToMM(p.GetPosition().y) - OY) for p in fps[ref].Pads()))
    sys.exit(0)

# ------------------------------------------------------------------ board: high-current paths by hand (locked)
FC, BC = pcbnew.F_Cu, pcbnew.B_Cu

def P(ref, num, i=0):
    """Position (board mm) of the i-th pad numbered num, top to bottom."""
    ps = sorted([p for p in fps[ref].Pads() if p.GetNumber() == num], key=lambda p: (p.GetPosition().y, p.GetPosition().x))
    q = ps[i].GetPosition()
    return (pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY)

def T(net, pts, w, layer=FC):
    h['track'](b, N(net), [A(*p) for p in pts], layer, w, locked=True)

def clip(net, ref, num, w):
    """Join the two legs of one fuse clip."""
    T(net, [P(ref, num, 0), P(ref, num, 1)], w)

def inlet(net, term, fuse, w):
    """Input terminal pin 1 to the fuse's input clip, meeting the clip's leg-to-leg track."""
    j, a, c = P(term, '1'), P(fuse, '1', 0), P(fuse, '1', 1)
    m = (a[0], j[1])
    T(net, [j, m], w); T(net, [a, m], w); T(net, [m, c], w)

# coil input: J1 -> F1 -> TH1 -> bank; TVS after the fuse
inlet('CIN', 'J1', 'F1', 3.0)
clip('CIN_F', 'F1', '2', 3.0)
T('CIN_F', [P('F1', '2', 0), P('TH1', '1')], 3.0)
T('CIN_F', [P('F1', '2', 1), (29.5, 46.6), (17.6, 47.4), P('D1', '1')], 1.0)
# bank bus: C1+ and C2+ (under the cans), TH1, Q1 drain
c1, c2, q = P('C1', '1'), P('C2', '1'), P('Q1', '2')
T('BANK', [c1, (c1[0], 33.0), (46.0, 33.0), (c2[0], 28.6), c2], 4.0)
T('BANK', [(c2[0], 28.6), (c2[0], 36.0), (P('TH1', '2')[0], 37.6), P('TH1', '2')], 3.0)
T('BANK', [(c2[0], 36.0), (q[0], 36.0)], 3.0)
T('BANK', [(q[0], 36.0), (q[0], 38.6)], 2.0)
T('BANK', [(q[0], 38.6), q], 1.2)
# switched coil bus: Q1 source -> catch diode, both output fuses
qs = P('Q1', '3')
T('COIL', [qs, (qs[0], 38.8), (63.0, 37.4)], 1.5)
T('COIL', [(63.0, 37.4), (64.5, 36.4), (76.0, 36.4), P('F3', '1', 1)], 3.0)
T('COIL', [P('F2', '1', 0), P('F2', '1', 1), P('F3', '1', 0), P('F3', '1', 1)], 2.5)
T('COIL', [(P('D4', '1')[0], 36.4), P('D4', '1')], 2.0)
# coil outputs: F2 -> J5 (round the right), F3 -> J6 (under F2's fuse body)
clip('CO1', 'F2', '2', 2.5)
T('CO1', [P('F2', '2', 0), (93.5, 17.7), (93.5, 9.0), P('J5', '2')], 2.5)
clip('CO2', 'F3', '2', 2.5)
j6 = P('J6', '2')
T('CO2', [P('F3', '2', 0), (91.5, P('F3', '2', 0)[1]), (86.0, 24.0), (86.0, 20.0), (j6[0], 16.8), j6], 2.5)
# logic input: J2 -> F4 -> TH2 -> logic bank and the module terminal
inlet('LIN', 'J2', 'F4', 2.0)
clip('LIN_F', 'F4', '2', 2.0)
T('LIN_F', [P('F4', '2', 1), (32.5, 65.3), (17.5, 65.3), P('TH2', '1')], 1.5)
T('LIN_F', [P('TH2', '1'), P('D2', '1')], 1.0)
t2, j41 = P('TH2', '2'), P('J4', '1')
T('L48', [t2, (t2[0], 82.0), (j41[0], 88.0), j41], 1.5)
T('L48', [(t2[0], 80.0), (P('C3', '1')[0], 80.0), P('C3', '1')], 1.5)
# 12 V from the module: bus along the front, node PTCs, rails fuse; a spur north to C4 and the aux PTC
j43, f5a, f5b = P('J4', '3'), P('F5', '1', 0), P('F5', '1', 1)
YB = 86.4
T('+12V', [j43, (j43[0], YB), (f5b[0], YB), f5b], 3.0)
T('+12V', [f5b, f5a], 3.0)
for k in (1, 2, 3):
    r = P('RT%d' % k, '1')
    T('+12V', [(r[0], YB), r], 1.2)
    T('N%d' % k, [P('RT%d' % k, '2'), P('J%d' % (7 + k), '2')], 1.2)
T('+12V', [f5a, (f5a[0], 72.0), (P('RT4', '1')[0], 66.5), P('RT4', '1')], 1.5)
T('+12V', [(f5a[0], 72.0), (P('C4', '1')[0], 72.0), P('C4', '1')], 1.5)
clip('RAILS', 'F5', '2', 3.0)
j7 = P('J7', '2')
T('RAILS', [P('F5', '2', 1), (j7[0], 88.6), j7], 3.0)
ja = P('J11', '1')
T('AUX', [P('RT4', '2'), (90.0, ja[1]), ja], 1.2)

# ------------------------------------------------------------------ silkscreen
def TX(t, x, y, size=0.8, angle=0, **kw):
    tx = h['text'](b, t, *A(x, y), size, **kw)
    if angle:
        tx.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    return tx
BS = pcbnew.B_SilkS
TX('COIL IN', 6.4, 51.6, 1.0, bold=True); TX('48 V · + TOP', 6.4, 53.4, 0.8)
TX('LOGIC IN', 6.4, 70.8, 1.0, bold=True); TX('48 V · + TOP', 6.4, 72.6, 0.8)
TX('COIL FUSE', 24.9, 42.1, 0.8); TX('LOGIC FUSE', 24.9, 61.1, 0.8)
TX('OUT 1 FUSE', 87.5, 23.7, 0.8); TX('OUT 2 FUSE', 87.5, 31.7, 0.8)
TX('OUT 1', 96.2, 9.0, 0.8, bold=True); TX('OUT 2', 96.2, 14.8, 0.8, bold=True); TX('48 V COIL', 96.2, 17.6, 0.8)
TX('BANK HV', 48.0, 52.7, 0.8, bold=True)
TX('INTERLOCK', 64.0, 37.4, 0.8)
TX('COIL ON', 84.4, 37.4, 0.8, bold=True)
TX('COIN DOOR', 88.0, 43.2, 0.8, angle=90)
TX('COIL ON', 88.0, 53.8, 0.8, angle=90)
TX('NO DOOR SW', 85.0, 61.6, 0.8)
TX('12 V AUX', 88.0, 66.6, 0.8, angle=90)
TX('GROUND', 86.6, 80.5, 0.8, angle=90, bold=True)
TX('12 V', 70.0, 68.2, 0.8, bold=True)
TX('OUT 1', 47.5, 82.4, 0.8, bold=True); TX('OUT 2', 56.1, 82.4, 0.8, bold=True)
TX('LOGIC HV', 32.9, 81.2, 0.8, bold=True)
TX('48 OUT', 11.6, 87.4, 0.8); TX('GND', 16.7, 87.4, 0.8); TX('12 IN', 21.8, 87.4, 0.8); TX('GND', 26.8, 87.4, 0.8)
TX('48-12 V MODULE', 19.2, 85.6, 0.8, bold=True)
for k in range(3):
    TX('NODE %d' % (k + 1), 37.1 + 13.0 * k, 87.5, 0.8)
TX('12 V TO NODES', 50.0, 84.4, 0.8, bold=True)
TX('RAILS 12 V FUSE', 73.0, 77.6, 0.8)
TX('CORE POWER BOARD · rev %s' % REV, 14.0, 78.4, 1.0, bold=True)
TX('BANKS STAY CHARGED:', 14.0, 80.4, 0.8); TX('WAIT FOR HV LIGHTS OFF', 14.0, 82.0, 0.8)
TX('vukery-hw · CORE POWER BOARD · rev %s · MIT' % REV, 37.0, 8.0, 1.0, layer=BS)
TX('COIL BANK 2 x 10,000 uF 80 V · LOGIC 1000 uF', 37.0, 9.8, 0.8, layer=BS)
TX('COIL OUTPUTS LIVE ONLY WITH THE COIN DOOR CLOSED', 37.0, 11.6, 0.8, layer=BS)

h['edge_keepout'](b, W, D)
if not os.environ.get('HAND_ONLY'):   # HAND_ONLY=1: check the hand routing before autorouting
    kigen.autoroute(pcbnew, b, HERE, NAME)
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
