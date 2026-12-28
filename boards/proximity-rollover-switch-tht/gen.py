"""Generate the vukery-hw proximity rollover switch, through-hole (rev A): schematic, PCB, routing (MIT).

The hand-soldered version of boards/proximity-rollover-switch (which stays, factory-assembled SMT).
Same sensing: a PCB spiral coil in an LC oscillator; here a 74HCU04 runs it and an AVR32DA28 times
it in hardware (TCA0 counts oscillator cycles, TCB0 captures the time of each batch at 24 MHz).
Every part is through-hole on a 2.54 mm grid or wider; nothing to place by machine. Programmed
and read over a 5-pin header (UPDI + serial) with a USB-serial adapter. Spec: README.md here.
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'proximity-rollover-switch-tht', 'A'
W, D = 98.0, 33.0   # 33 mm wide (35 max), under 100 long: a stick, coil at one end
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)          # board-relative mm -> KiCad mm

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
RV = ('Resistor_THT', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical')
CD = ('Capacitor_THT', 'C_Disc_D3.0mm_W1.6mm_P2.50mm')
MCU = (('Package_DIP', 'DIP-28_W7.62mm'), 'AVR32DA28', 'AVR32DA28-I/SP',
       'Microchip, 28-pin DIP; AVR64DA28 / AVR128DA28 fit too')
INV = (('Package_DIP', 'DIP-14_W7.62mm'), '74HCU04', 'SN74HCU04N', 'TI unbuffered hex inverter, DIP-14: the oscillator')
LDO = (('Package_TO_SOT_THT', 'TO-92_Inline'), '78L05', 'L78L05ACZ', 'ST 5 V 100 mA, TO-92 (OUT-GND-IN)')
FET = (('Package_TO_SOT_THT', 'TO-92_Inline'), '2N7000', '2N7000TA', 'onsemi N-MOSFET 60 V, TO-92 (S-G-D): pulls SW low')
SCH_D = (('Diode_THT', 'D_DO-41_SOD81_P2.54mm_Vertical_AnodeUp'), '1N5819', '1N5819', '1 A 40 V Schottky, upright')
LED = (('LED_THT', 'LED_D3.0mm'), 'LED red 3 mm', '204-10SDRD/S530-A3-L', 'Everlight red diffused 3 mm, or any 3 mm red: ball seen')
C1N = (CD, '1nF C0G', 'FG18C0G1H102JNT06', 'TDK 1 nF 50 V C0G, 2.5 mm pitch: the tank (C0G drifts least)')
C100N = (CD, '100nF', '178MU0006', 'KNSCHA 100 nF 50 V X7R (LCSC C5632430), or any 100 nF 50 V X7R, 2.5 mm pitch')
C470N = (CD, '470nF', 'FG18X7R1H474KRT00', 'TDK 470 nF 50 V X7R, 2.5 mm pitch: 78L05 in and out')
R1K = (RV, '1k', 'MFR-12FTF52-1K', 'Yageo 1/6 W metal film, upright')
R100K = (RV, '100k', 'MFR-12FTF52-100K', 'Yageo 1/6 W metal film, upright')
R1M = (RV, '1M', 'MFR-12FTF52-1M', 'Yageo 1/6 W metal film, upright')
TIE = (('NetTie', 'NetTie-2_THT_Pad0.3mm'), 'coil link', '-', 'two plated holes joined in copper: nothing to fit')
XIN = (('Connector_AMASS', 'AMASS_XT30UPB-M_1x02_P5.0mm_Vertical'), 'XT30 male (12 V IN)', 'XT30UPB-M', 'Amass, vertical PCB')
XOUT = (('Connector_AMASS', 'AMASS_XT30UPB-F_1x02_P5.0mm_Vertical'), 'XT30 female (12 V OUT)', 'XT30UPB-F', 'Amass, vertical PCB')
OUTJ = (('Connector_JST', 'JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'), 'SW, GND', 'B2B-XH-A', 'JST XH 2-pin vertical')
PROG = (('Connector_PinHeader_2.54mm', 'PinHeader_1x05_P2.54mm_Vertical'), 'PROG', 'PREC040SAAN-RC',
        '5 pins cut from a 40-pin 2.54 mm strip (Sullins), or any: GND, 5V, UPDI, TX, RX')

# AVR32DA28 (28-pin SPDIP) pins used: 20 VDD, 14 AVDD, 15/21 GND, 19 UPDI, 22 PA0 = USART0 TX,
# 23 PA1 = RX, 24 PA2 = oscillator in (event channel 0 -> TCA0 count), 25 PA3 = output FET,
# 26 PA4 = LED. The rest are left unconnected.
MCU_NETS = {'20': '+5V', '14': '+5V', '15': 'GND', '21': 'GND', '19': 'UPDI', '22': 'TXD', '23': 'RXD',
            '24': 'OSC', '25': 'OUT_G', '26': 'LED_DRV'}
MCU_SYM = ('MCU_Microchip_AVR_Dx', 'AVR32DA28x-xSO')   # the SPDIP symbol extends this one: same pins
MCU_NC = [str(n) for n in range(1, 29) if str(n) not in MCU_NETS]
MCU_NCN = {p: kigen.nc_net(*MCU_SYM, 'U1', p) for p in MCU_NC}
# 74HCU04: gate 1 is the oscillator, gates 2 and 3 square its output for the micro; 4 to 6 unused
# (inputs to ground, outputs open)
INV_SYM = ('74xx', '74LS04')                            # 74HC(U)04 symbols extend this one: same pins
INV_NETS = {'1': 'COIL_A', '2': 'OSC_Y', '3': 'OSC_Y', '4': 'OSC_B', '5': 'OSC_B', '6': 'OSC',
            '9': 'GND', '11': 'GND', '13': 'GND', '7': 'GND', '14': '+5V'}
INV_NCN = {p: 'unconnected-(U2-Pad%s)' % p for p in ('8', '10', '12')}   # KiCad names these without the unit
PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3]}

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw proximity rollover switch, through-hole', REV,
                    'sees the ball through 1/2 in ply; SW pulled low while it is there')
sy = {}
def S(lib, name, ref, part, x, y, pins, nc=(), in_bom=True, units=None):
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=pins,
                       nc_pins=list(nc), in_bom=in_bom, units=units)

S(*MCU_SYM, 'U1', MCU, 170, 100, MCU_NETS, MCU_NC)
S(*INV_SYM, 'U2', INV, 0, 0, INV_NETS, ['8', '10', '12'],
  units={1: (70, 60), 2: (100, 60), 3: (130, 60), 4: (70, 130), 5: (100, 130), 6: (130, 130), 7: (40, 100)})
S('Regulator_Linear', 'MC78L05_TO92', 'U3', LDO, 60, 170, {'1': '+5V', '2': 'GND', '3': 'VIN'})
S('Transistor_FET', '2N7000', 'Q1', FET, 240, 150, {'1': 'GND', '2': 'OUT_G', '3': 'SW'})
S('Device', 'R', 'R8', R100K, 225, 165, {'1': 'OUT_G', '2': 'GND'})
S('Device', 'R', 'R9', R1K, 240, 190, {'1': 'LED_DRV', '2': 'LED_A'})
S('Device', 'LED', 'D4', LED, 255, 190, {'1': 'GND', '2': 'LED_A'})
S('Device', 'D_Schottky', 'D1', SCH_D, 30, 160, {'1': 'VIN', '2': '+12V'})
S('Device', 'D_Schottky', 'D2', SCH_D, 110, 185, {'1': '+5V', '2': 'VPROG'})
S('Device', 'C', 'C3', C470N, 40, 175, {'1': 'VIN', '2': 'GND'})
S('Device', 'C', 'C4', C470N, 80, 175, {'1': '+5V', '2': 'GND'})
S('Device', 'C', 'C5', C100N, 140, 160, {'1': 'GND', '2': '+5V'})
S('Device', 'C', 'C7', C100N, 155, 160, {'1': '+5V', '2': 'GND'})
S('Device', 'C', 'C6', C100N, 25, 100, {'1': '+5V', '2': 'GND'})
# oscillator: inverter, 1M bias, 1k into the tank, coil between the two 1 nF legs (a Pierce LC oscillator)
S('Device', 'C', 'C1', C1N, 40, 30, {'1': 'COIL_A', '2': 'GND'})
S('Device', 'C', 'C2', C1N, 110, 30, {'1': 'COIL_B', '2': 'GND'})
S('Device', 'R', 'R2', R1M, 70, 20, {'1': 'COIL_A', '2': 'OSC_Y'})
S('Device', 'R', 'R3', R1K, 90, 30, {'1': 'OSC_Y', '2': 'COIL_B'})
S('Device', 'NetTie_2', 'NT1', TIE, 75, 40, {'1': 'COIL_B', '2': 'COIL_A'}, in_bom=False)
S('Connector_Generic', 'Conn_01x02', 'J1', XIN, 20, 200, {'1': 'GND', '2': '+12V'})
S('Connector_Generic', 'Conn_01x02', 'J2', XOUT, 50, 200, {'1': 'GND', '2': '+12V'})
S('Connector_Generic', 'Conn_01x02', 'J4', OUTJ, 270, 150, {'1': 'SW', '2': 'GND'})
S('Connector_Generic', 'Conn_01x05', 'J5', PROG, 250, 100,
  {'1': 'GND', '2': 'VPROG', '3': 'UPDI', '4': 'TXD', '5': 'RXD'})
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 280 + i * 12, 200, in_bom=False)
      for i in range(4)]
s.power_flag('GND', 15, 185, 1); s.power_flag('VIN', 45, 155, 2); s.power_flag('+12V', 15, 150, 3)
s.text('NT1 sits at the centre of the PCB spiral: COIL_A -> top spiral -> NT1 -> bottom spiral -> COIL_B.', 20, 215)
s.text('So the spiral is in series with NT1 (KiCad needs a part where COIL_A meets COIL_B).', 20, 221)
s.text('J5: a USB-serial adapter programs the AVR over UPDI and reads the live values on TX/RX (115200).', 20, 227)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
kigen.lib_tables(HERE, ['MCU_Microchip_AVR_Dx', '74xx', 'Regulator_Linear', 'Connector_Generic', 'Transistor_FET',
                        'Device', 'Mechanical', 'power'],
                 ['Package_DIP', 'Package_TO_SOT_THT', 'Diode_THT', 'LED_THT', 'Resistor_THT', 'Capacitor_THT',
                  'NetTie', 'Connector_AMASS', 'Connector_JST', 'Connector_PinHeader_2.54mm', 'MountingHole'])

# ------------------------------------------------------------------ board
h = kigen.board_helpers(pcbnew)
b = h['new_board'](W, D, SCH)
names = ['GND', '+12V', 'VIN', '+5V', 'VPROG', 'COIL_A', 'COIL_B', 'OSC_Y', 'OSC_B', 'OSC', 'OUT_G', 'SW',
         'LED_DRV', 'LED_A', 'UPDI', 'TXD', 'RXD']
nets = h['nets'](b, ['/' + n for n in names] + list(MCU_NCN.values()) + list(INV_NCN.values()))
N = lambda n: nets['/' + n]
h['holes'](b, W, D, hp, SCH)
fps = {}


def put(ref, part, x, y, rot, pad_nets, nc=None):
    fp = h['place'](b, *part[0], ref, part[1], *A(x, y), rot=rot, path=sy[ref], sch_file=SCH,
                    pad_nets=PN(pad_nets), netmap=nets, fields=F(part))
    fp.Reference().SetVisible(False)
    for p in fp.Pads():
        if nc and p.GetNumber() in nc:
            p.SetNet(nets[nc[p.GetNumber()]])
    fps[ref] = fp
    return fp


# ---- the coil: a two-layer spiral, 28 mm across, at the left end (as on the SMT board)
CX, CY, R_OUT, PITCH, WIDTH = 16.5, 16.5, 14.0, 0.6, 0.3
DELTA = math.radians(6)                     # the two outer ends sit at -6 and +6 degrees
TURNS = 16 + DELTA / (2 * math.pi)          # so the inner ends both land at 0 degrees
R_IN = R_OUT - PITCH * TURNS
STEP = math.radians(5)
FC, BC = pcbnew.F_Cu, pcbnew.B_Cu


def spiral(net, layer, r0, dr, a0):
    """Points from angle a0 at radius r0, turning TURNS times (angle grows = clockwise from above),
    the radius changing by dr per turn."""
    n = int(round(2 * math.pi * TURNS / STEP))
    pts = []
    for i in range(n + 1):
        t = 2 * math.pi * TURNS * i / n
        r = r0 + dr * t / (2 * math.pi)
        pts.append(A(CX + r * math.cos(a0 + t), CY + r * math.sin(a0 + t)))
    h['track'](b, N(net), pts, layer, WIDTH, locked=True)
    return pts


# top: in from the outer end at -6 degrees; bottom: out from the centre to +6 degrees. Current turns the
# same way on both layers, so the two halves add.
top = spiral('COIL_A', FC, R_OUT, -PITCH, -DELTA)
bot = spiral('COIL_B', BC, R_IN, PITCH, 0.0)
# centre: the net tie's two plated holes, one a layer: top inner end -> pad 2; pad 1 -> bottom inner end
put('NT1', TIE, CX + 1.5, CY, 90, {'1': 'COIL_B', '2': 'COIL_A'})
h['track'](b, N('COIL_A'), [top[-1], h['pad_xy'](fps['NT1'], '2')], FC, WIDTH, locked=True)
h['track'](b, N('COIL_B'), [bot[0], h['pad_xy'](fps['NT1'], '1')], BC, WIDTH, locked=True)
LX = 32.6
LA = (LX, CY + R_OUT * math.sin(-DELTA))
LB = (LX, CY + R_OUT * math.sin(DELTA))

# ---- the oscillator, by the coil leads: tank capacitors nearest, the inverter beside them
put('C1', C1N, 36.0, 13.5, 90, {'1': 'COIL_A', '2': 'GND'})
put('C2', C1N, 36.0, 19.5, 270, {'1': 'COIL_B', '2': 'GND'})
put('R2', R1M, 36.0, 6.5, 0, {'1': 'COIL_A', '2': 'OSC_Y'})
put('R3', R1K, 36.0, 26.5, 0, {'1': 'OSC_Y', '2': 'COIL_B'})
put('U2', INV, 41.5, 8.88, 0, INV_NETS, nc=INV_NCN)
put('C6', C100N, 45.0, 5.0, 0, {'1': '+5V', '2': 'GND'})
# coil leads straight to the tank capacitors: A on the top layer, B on the bottom (the pads are holes)
h['track'](b, N('COIL_A'), [top[0], A(*LA), h['pad_xy'](fps['C1'], '1')], FC, 0.4, locked=True)
h['track'](b, N('COIL_B'), [bot[-1], A(*LB), h['pad_xy'](fps['C2'], '1')], BC, 0.4, locked=True)

# ---- the micro across the middle: pins 1-14 along the bottom row, 15-28 (port A) along the top
put('U1', MCU, 54.0, 20.32, 90, MCU_NETS, nc=MCU_NCN)
put('C5', C100N, 71.8, 9.5, 0, {'1': 'GND', '2': '+5V'})        # pins 21 (GND) and 20 (VDD), just above
put('C7', C100N, 84.0, 24.0, 0, {'1': '+5V', '2': 'GND'})       # pin 14 (AVDD), just below

# ---- top strip: 12 V OUT, then the 5 V supply
put('J2', XOUT, 53.0, 4.0, 0, {'1': 'GND', '2': '+12V'})
put('D1', SCH_D, 64.0, 4.5, 0, {'1': 'VIN', '2': '+12V'})
put('U3', LDO, 70.5, 5.0, 0, {'1': '+5V', '2': 'GND', '3': 'VIN'})
put('C3', C470N, 76.0, 4.5, 0, {'1': 'VIN', '2': 'GND'})
put('C4', C470N, 80.7, 4.5, 0, {'1': '+5V', '2': 'GND'})
put('D2', SCH_D, 86.0, 4.5, 0, {'1': '+5V', '2': 'VPROG'})
# ---- bottom strip: 12 V IN, the output plug and its transistor, the light
put('J1', XIN, 53.0, 29.0, 0, {'1': 'GND', '2': '+12V'})
put('J4', OUTJ, 64.5, 28.5, 0, {'1': 'SW', '2': 'GND'})
put('Q1', FET, 72.0, 29.0, 0, {'1': 'GND', '2': 'OUT_G', '3': 'SW'})
put('R8', R100K, 72.0, 25.0, 0, {'1': 'OUT_G', '2': 'GND'})
put('D4', LED, 79.0, 29.0, 0, {'1': 'GND', '2': 'LED_A'})
put('R9', R1K, 79.0, 25.0, 0, {'1': 'LED_DRV', '2': 'LED_A'})
# the 12 V chain passes straight through: a wide track on the back, around the micro's left end, so a
# short further down the chain trips the upstream fuse or PTC long before this track gets warm
h['track'](b, N('+12V'), [h['pad_xy'](fps['J2'], '2'), A(58.0, 9.0), A(51.5, 9.0), A(51.5, 24.0), A(58.0, 24.0),
                          h['pad_xy'](fps['J1'], '2')], pcbnew.B_Cu, 1.2, locked=True)
# ---- the end: the programming header between the two right-hand holes
put('J5', PROG, 94.0, 11.42, 0, {'1': 'GND', '2': 'VPROG', '3': 'UPDI', '4': 'TXD', '5': 'RXD'})
for ref in ('J1', 'J2'):
    for it in list(fps[ref].GraphicalItems()):
        if isinstance(it, pcbnew.PCB_TEXT) and it.GetText() == '+':
            fps[ref].Remove(it)
for ref in ('J1', 'J2', 'J4'):
    for p in fps[ref].Pads():
        if p.GetNetname() == '/GND':
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
for p in fps['U1'].Pads():                  # pin 21: tracks crowd its thermal spokes on the back
    if p.GetNumber() == '21':
        p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

# check the micro's orientation: port A along the top row, pin 1 at the left
p1, p24 = h['pad_xy'](fps['U1'], '1'), h['pad_xy'](fps['U1'], '24')
assert abs(p1[0] - A(54.0, 0)[0]) < 0.01 and p24[1] < p1[1], ('U1 orientation', p1, p24)

# ------------------------------------------------------------------ silkscreen
TX = lambda t, x, y, size=0.8, **kw: h['text'](b, t, *A(x, y), size, **kw)
TX('12 V OUT', 58.0, 8.6, 0.8)
TX('12 V IN', 58.0, 24.4, 0.8)
TX('SW', 64.5, 24.3, 0.8)
TX('GND', 67.3, 24.3, 0.8)
TX('BALL', 80.3, 31.9, 0.8)
for i, t in enumerate(('GND', '5V', 'UPDI', 'TX', 'RX')):
    TX(t, 92.4, 11.42 + 2.54 * i, 0.8, just='right')
BS = pcbnew.B_SilkS
TX('PROXIMITY ROLLOVER SWITCH (THT)', 70.5, 15.6, 0.8, layer=BS, bold=True)   # between the micro's pin rows
TX('vukery-hw · rev %s · MIT' % REV, 70.5, 17.6, 0.8, layer=BS)
TX('THIS SIDE TO', CX, CY - 2.4, 0.9, layer=BS, bold=True)
TX('THE PLAYFIELD', CX, CY + 2.4, 0.9, layer=BS, bold=True)

# ------------------------------------------------------------------ keep copper pours off the coil
def no_pour_disc(cx, cy, r):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True)
    z.SetLayerSet(pcbnew.LSET.AllCuMask())
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ol = z.Outline(); ol.NewOutline()
    for i in range(72):
        a = 2 * math.pi * i / 72
        ol.Append(pcbnew.FromMM(OX + cx + r * math.cos(a)), pcbnew.FromMM(OY + cy + r * math.sin(a)))
    b.Add(z)


no_pour_disc(CX, CY, R_OUT + 3.0)
h['edge_keepout'](b, W, D)
if not os.environ.get("NOROUTE"):   # NOROUTE=1: placement only, for a quick look
    kigen.autoroute(pcbnew, b, HERE, NAME)
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME, '- coil %.1f turns a layer, %.1f to %.1f mm radius' % (TURNS, R_IN, R_OUT))
