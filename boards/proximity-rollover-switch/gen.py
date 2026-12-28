"""Generate the vukery-hw proximity rollover switch (rev A): schematic, PCB, routing, pours (MIT).

Sees a steel ball through the playfield with a PCB spiral coil in an LC oscillator; a CH32X035
counts the oscillator and pulls SW low while the ball is over the coil. Factory-assembled SMT on
the top side (JLCPCB); the XT30s and the output plug are through-hole. USB-C for power, live
readings and flashing. Spec: README.md in this folder.
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'proximity-rollover-switch', 'A'
W, D = 86.0, 33.0   # 33 mm wide at most (35 max): a stick, coil at one end
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)          # board-relative mm -> KiCad mm

# ------------------------------------------------------------------ parts (footprint, value, MPN, note, LCSC)
R06 = ('Resistor_SMD', 'R_0603_1608Metric')
C06 = ('Capacitor_SMD', 'C_0603_1608Metric')
C08 = ('Capacitor_SMD', 'C_0805_2012Metric')
MCU = (('Package_DFN_QFN', 'WQFN-28-1EP_4x4mm_P0.4mm_EP2.7x2.7mm'), 'CH32X035G8U6', 'CH32X035G8U6', 'WCH RISC-V, USB without a crystal', 'C7437027')
INV = (('Package_TO_SOT_SMD', 'SOT-23-5'), '74LVC1G04', 'SN74LVC1G04DBVR', 'TI single inverter: the oscillator', 'C7827')
LDO = (('Package_TO_SOT_SMD', 'SOT-89-3'), 'HT7533-1', 'HT7533-1', 'Holtek 3.3 V, 100 mA, up to 24 V in', 'C14289')
USB = (('Connector_USB', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12'), 'USB-C', 'TYPE-C-31-M-12', 'HRO 16-pin USB 2.0 receptacle', 'C165948')
BTN = (('Button_Switch_SMD', 'SW_Push_1P1T_XKB_TS-1187A'), 'BOOT', 'TS-1187A-B-A-B', 'XKB 5.1 mm tact switch', 'C318884')
FET = (('Package_TO_SOT_SMD', 'SOT-23'), '2N7002', '2N7002', 'N-MOSFET 60 V: pulls SW low', 'C8545')
SCH_D = (('Diode_SMD', 'D_SMA'), 'SS14', 'SS14', '1 A 40 V Schottky', 'C2480')
PTC = (('Fuse', 'Fuse_1206_3216Metric'), 'PTC 50 mA', 'BSMD1206-005-60V',
       'BHFUSE 50 mA hold, ~150 mA trip, 60 V: limits a fault on this board (the chain is fused at its source)', 'C883115')
TVS = (('Diode_SMD', 'D_SMA'), 'SMAJ15A', 'SMAJ15A',
       'clamps spikes and wrong voltages after F1: a sustained one trips F1 instead of reaching the regulator', 'C113958')
LED = (('LED_SMD', 'LED_0603_1608Metric'), 'red', 'KT-0603R', '0603 red: ball seen', 'C2286')
C1N = (C06, '1nF C0G', 'CL10C102JB8NNNC', 'C0G 50 V: the tank (C0G: no temperature drift or microphonics to speak of)', 'C163508')
C100N = (C06, '100nF', 'CC0603KRX7R9BB104', 'X7R 50 V', 'C14663')
C10U = (C08, '10uF 25V', 'CL21A106KAYNNNE', 'X5R 25 V', 'C15850')
R0 = (R06, '0R', '0603WAF0000T5E', 'link at the coil centre, between the two spiral layers', 'C21189')
R100 = (R06, '100R', '0603WAF1000T5E', '1 %', 'C22775')
R1K = (R06, '1k', '0603WAF1001T5E', '1 %', 'C21190')
R4K7 = (R06, '4.7k', '0603WAF4701T5E', '1 %', 'C23162')
R5K1 = (R06, '5.1k', '0603WAF5101T5E', '1 %: USB-C sink', 'C23186')
R10K = (R06, '10k', '0603WAF1002T5E', '1 %', 'C25804')
R100K = (R06, '100k', '0603WAF1003T5E', '1 %', 'C25803')
R1M = (R06, '1M', '0603WAF1004T5E', '1 %', 'C22935')
XIN = (('Connector_AMASS', 'AMASS_XT30UPB-M_1x02_P5.0mm_Vertical'), 'XT30 male (12 V IN)', 'XT30UPB-M', 'Amass, vertical PCB; hand-fitted', 'C428721')
XOUT = (('Connector_AMASS', 'AMASS_XT30UPB-F_1x02_P5.0mm_Vertical'), 'XT30 female (12 V OUT)', 'XT30UPB-F', 'Amass, vertical PCB; hand-fitted', 'C108769')
OUTJ = (('Connector_JST', 'JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'), 'SW, GND', 'B2B-XH-A', 'JST XH 2-pin; hand-fitted', 'C158012')
SWD = (('Connector_PinHeader_1.27mm', 'PinHeader_1x04_P1.27mm_Vertical'), 'SWD', '-', 'pads only: 3V3, DIO, CLK, GND', '')

# CH32X035G8U6 pins used (datasheet V2.2, checked; numbers match KiCad's symbol): 2 VDD, 29 GND (pad),
# 7 PA2 = TIM2 external clock (oscillator in: T2ET_5, TIM2 remap 5), 5 PA0 = the same net on TIM2 CH1 with
# no remap (T2C1; a fallback, the firmware tries both), 8 PA3 = output FET, 9 PA4 = ADC channel 4 (12 V
# sense; not PA3: channels 3, 7, 11 and 15 are missing on some lots, datasheet note 3), 10 PA5 = LED,
# 24/25 SWD, 26/27 USB D-/D+. PC17 (D+) high at power-on enters the USB bootloader (note 8): BOOT
# pulls it up, R12 holds it low otherwise (on 12 V with no USB it would float). PB1/PB5 and
# PC10/PC11 are bonded to other pins inside this package (notes 4, 5): all unused here.
MCU_NETS = {'2': '+3V3', '29': 'GND', '7': 'OSC', '5': 'OSC', '8': 'OUT_G', '9': 'VSENSE', '10': 'LED_DRV',
            '24': 'SWCLK', '25': 'SWDIO', '26': 'USB_DM', '27': 'USB_DP'}
MCU_NC = [str(n) for n in range(1, 29) if str(n) not in MCU_NETS]
MCU_NCN = {p: kigen.nc_net('MCU_WCH_RiscV', 'CH32X035G8U6', 'U1', p) for p in MCU_NC}
INV_NC = kigen.nc_net('74xGxx', '74LVC1G04', 'U2', '1')
USB_NETS = {'A1': 'GND', 'A12': 'GND', 'B1': 'GND', 'B12': 'GND', 'A4': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'B9': 'VBUS',
            'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_DP', 'B6': 'USB_DP', 'A7': 'USB_DM', 'B7': 'USB_DM', 'SH': 'GND'}
USB_NCN = {p: kigen.nc_net('Connector', 'USB_C_Receptacle_USB2.0_16P', 'J3', p) for p in ('A8', 'B8')}
PN = lambda m: {p: '/' + n for p, n in m.items()}
F = lambda part: {'MPN': part[2], 'Note': part[3], 'LCSC': part[4]}

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw proximity rollover switch', REV, 'sees the ball through 1/2 in ply; SW pulled low while it is there')
sy = {}
def S(lib, name, ref, part, x, y, pins, nc=(), dnp=False, in_bom=True):
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=pins,
                       nc_pins=list(nc), dnp=dnp, in_bom=in_bom)

S('MCU_WCH_RiscV', 'CH32X035G8U6', 'U1', MCU, 150, 90, MCU_NETS, MCU_NC)
S('74xGxx', '74LVC1G04', 'U2', INV, 60, 60, {'2': 'COIL_A', '3': 'GND', '4': 'OSC_Y', '5': '+3V3'}, ['1'])
S('Regulator_Linear', 'HT75xx-1-SOT89', 'U3', LDO, 60, 150, {'1': 'GND', '2': 'VIN', '3': '+3V3'})
S('Connector', 'USB_C_Receptacle_USB2.0_16P', 'J3', USB, 240, 90, USB_NETS, ['A8', 'B8'])
S('Switch', 'SW_Push', 'SW1', BTN, 240, 150, {'1': '+3V3', '2': 'BOOT'})
S('Device', 'R', 'R4', R4K7, 260, 150, {'1': 'BOOT', '2': 'USB_DP'})
S('Device', 'R', 'R12', R100K, 275, 150, {'1': 'USB_DP', '2': 'GND'})
S('Device', 'R', 'R6', R5K1, 280, 130, {'1': 'CC1', '2': 'GND'})
S('Device', 'R', 'R7', R5K1, 295, 130, {'1': 'CC2', '2': 'GND'})
S('Transistor_FET', 'Q_NMOS_GSD', 'Q1', FET, 200, 170, {'1': 'OUT_G', '2': 'GND', '3': 'SW'})
S('Device', 'R', 'R8', R100K, 185, 180, {'1': 'OUT_G', '2': 'GND'})
S('Device', 'R', 'R9', R1K, 200, 200, {'1': 'LED_DRV', '2': 'LED_A'})
S('Device', 'LED', 'D4', LED, 215, 200, {'1': 'GND', '2': 'LED_A'})
S('Device', 'R', 'R10', R100K, 120, 170, {'1': '12V_F', '2': 'VSENSE'})
S('Device', 'R', 'R11', R10K, 135, 170, {'1': 'VSENSE', '2': 'GND'})
S('Device', 'Polyfuse', 'F1', PTC, 30, 125, {'1': '+12V', '2': '12V_F'})
S('Device', 'D_Schottky', 'D1', SCH_D, 30, 140, {'1': 'VIN', '2': '12V_F'})
S('Device', 'D_Schottky', 'D2', SCH_D, 30, 160, {'1': 'VIN', '2': 'VBUS'})
S('Device', 'D_Zener', 'D3', TVS, 15, 150, {'1': '12V_F', '2': 'GND'})
S('Device', 'C', 'C3', C10U, 45, 150, {'1': 'VIN', '2': 'GND'})
S('Device', 'C', 'C4', C10U, 80, 150, {'1': '+3V3', '2': 'GND'})
S('Device', 'C', 'C5', C100N, 120, 130, {'1': '+3V3', '2': 'GND'})
S('Device', 'C', 'C6', C100N, 75, 60, {'1': '+3V3', '2': 'GND'})
# oscillator: inverter, 1k into the tank, coil between the two 1 nF legs (a Pierce LC oscillator)
S('Device', 'C', 'C1', C1N, 40, 80, {'1': 'COIL_A', '2': 'GND'})
S('Device', 'C', 'C2', C1N, 90, 80, {'1': 'COIL_B', '2': 'GND'})
S('Device', 'R', 'R2', R1M, 60, 40, {'1': 'COIL_A', '2': 'OSC_Y'})
S('Device', 'R', 'R3', R1K, 80, 70, {'1': 'OSC_Y', '2': 'COIL_B'})
S('Device', 'R', 'R5', R100, 100, 60, {'1': 'OSC_Y', '2': 'OSC'})
S('Device', 'R', 'R1', R0, 65, 100, {'1': 'COIL_B', '2': 'COIL_A'})
S('Connector_Generic', 'Conn_01x02', 'J1', XIN, 20, 190, {'1': 'GND', '2': '+12V'})
S('Connector_Generic', 'Conn_01x02', 'J2', XOUT, 50, 190, {'1': 'GND', '2': '+12V'})
S('Connector_Generic', 'Conn_01x02', 'J4', OUTJ, 230, 180, {'1': 'SW', '2': 'GND'})
S('Connector_Generic', 'Conn_01x04', 'J5', SWD, 120, 40, {'1': '+3V3', '2': 'SWDIO', '3': 'SWCLK', '4': 'GND'}, dnp=True)
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 280 + i * 12, 200, in_bom=False) for i in range(4)]
s.power_flag('GND', 15, 175, 1); s.power_flag('VIN', 45, 135, 2); s.power_flag('+12V', 15, 135, 3); s.power_flag('VBUS', 260, 110, 4)
s.text('R1 sits at the centre of the PCB spiral: COIL_A -> top spiral -> R1 -> bottom spiral -> COIL_B.', 20, 215)
s.text('So the spiral is in series with R1 (KiCad needs a part where COIL_A meets COIL_B).', 20, 221)
s.text('Hold BOOT while powering up to enter the USB bootloader (D+ high at power-on).', 20, 227)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
kigen.lib_tables(HERE, ['MCU_WCH_RiscV', '74xGxx', 'Regulator_Linear', 'Connector', 'Connector_Generic', 'Switch',
                        'Transistor_FET', 'Device', 'Mechanical', 'power'],
                 ['Package_DFN_QFN', 'Package_TO_SOT_SMD', 'Connector_USB', 'Button_Switch_SMD', 'Diode_SMD', 'LED_SMD',
                  'Resistor_SMD', 'Capacitor_SMD', 'Fuse', 'Connector_AMASS', 'Connector_JST',
                  'Connector_PinHeader_1.27mm', 'MountingHole'])

# ------------------------------------------------------------------ board
h = kigen.board_helpers(pcbnew)
b = h['new_board'](W, D, SCH)
names = ['GND', '+3V3', 'VIN', '+12V', '12V_F', 'VBUS', 'COIL_A', 'COIL_B', 'OSC_Y', 'OSC', 'VSENSE', 'OUT_G', 'SW',
         'LED_DRV', 'LED_A', 'SWDIO', 'SWCLK', 'USB_DP', 'USB_DM', 'CC1', 'CC2', 'BOOT']
nets = h['nets'](b, ['/' + n for n in names] + list(MCU_NCN.values()) + list(USB_NCN.values()) + [INV_NC])
N = lambda n: nets['/' + n]
h['holes'](b, W, D, hp, SCH)
fps = {}


def put(ref, part, x, y, rot, pad_nets, nc=None, dnp=False):
    fp = h['place'](b, *part[0], ref, part[1], *A(x, y), rot=rot, path=sy[ref], sch_file=SCH,
                    pad_nets=PN(pad_nets), netmap=nets, fields=F(part))
    fp.Reference().SetVisible(False)
    for p in fp.Pads():
        if nc and p.GetNumber() in nc:
            p.SetNet(nets[nc[p.GetNumber()]])
    if dnp:
        fp.SetDNP(True)
    fps[ref] = fp
    return fp


# ---- the coil: a two-layer spiral, 28 mm across, at the left end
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
# centre: top inner end -> R1 pad 2; R1 pad 1 -> via -> bottom inner end
put('R1', R0, CX, CY, 0, {'1': 'COIL_B', '2': 'COIL_A'})
p1, p2 = h['pad_xy'](fps['R1'], '1'), h['pad_xy'](fps['R1'], '2')
h['track'](b, N('COIL_A'), [top[-1], p2], FC, WIDTH, locked=True)
VX = CX - 2.6
h['track'](b, N('COIL_B'), [p1, A(VX, CY)], FC, WIDTH, locked=True)
h['via'](b, N('COIL_B'), *A(VX, CY))
h['track'](b, N('COIL_B'), [A(VX, CY), bot[0]], BC, WIDTH, locked=True)
# leads out to the right, each on its own layer, ending on a via the router picks up
LX = 32.6
LA = (LX, CY + R_OUT * math.sin(-DELTA))
LB = (LX, CY + R_OUT * math.sin(DELTA))
h['track'](b, N('COIL_B'), [bot[-1], A(*LB)], BC, 0.4, locked=True)
h['via'](b, N('COIL_B'), *A(*LB))   # lead B comes up here; joined to C2 below

# ---- electronics, x 33..86 in three columns; everything SMD on the top side
# column A: 3.3 V supply on top, the oscillator by the coil leads, BOOT below
put('C3', C10U, 35.5, 6.5, 90, {'1': 'VIN', '2': 'GND'})
put('U3', LDO, 40.0, 6.5, 90, {'1': 'GND', '2': 'VIN', '3': '+3V3'})
put('C4', C10U, 44.5, 6.5, 90, {'1': '+3V3', '2': 'GND'})
put('D1', SCH_D, 40.0, 12.0, 180, {'1': 'VIN', '2': '12V_F'})
put('C1', C1N, 35.5, 16.5, 90, {'1': 'COIL_A', '2': 'GND'})
put('C2', C1N, 35.5, 22.0, 270, {'1': 'COIL_B', '2': 'GND'})
put('C6', C100N, 39.0, 15.4, 0, {'1': '+3V3', '2': 'GND'})
put('U2', INV, 39.0, 18.6, 0, {'2': 'COIL_A', '3': 'GND', '4': 'OSC_Y', '5': '+3V3'}, nc={'1': INV_NC})
put('R2', R1M, 39.0, 22.0, 0, {'1': 'COIL_A', '2': 'OSC_Y'})
put('R5', R100, 42.8, 16.5, 90, {'1': 'OSC_Y', '2': 'OSC'})
put('R3', R1K, 42.8, 21.0, 90, {'1': 'OSC_Y', '2': 'COIL_B'})
put('SW1', BTN, 39.0, 28.3, 0, {'1': '+3V3', '2': 'BOOT'})
# column B: the micro, USB power diode above, the light below
put('D2', SCH_D, 51.5, 5.5, 0, {'1': 'VIN', '2': 'VBUS'})
put('C5', C100N, 51.5, 11.8, 0, {'1': '+3V3', '2': 'GND'})
put('U1', MCU, 51.5, 16.5, 0, MCU_NETS, nc=MCU_NCN)
for p in fps['U1'].Pads():
    if p.GetNumber() == '':
        p.SetNet(N('GND'))
put('R10', R100K, 51.5, 21.5, 0, {'1': '12V_F', '2': 'VSENSE'})
put('R11', R10K, 51.5, 23.4, 0, {'1': 'VSENSE', '2': 'GND'})
put('R4', R4K7, 46.6, 28.3, 0, {'1': 'BOOT', '2': 'USB_DP'})
put('R12', R100K, 46.6, 26.6, 0, {'1': 'USB_DP', '2': 'GND'})
put('D4', LED, 51.0, 28.3, 0, {'1': 'GND', '2': 'LED_A'})
put('R9', R1K, 54.5, 28.3, 0, {'1': 'LED_DRV', '2': 'LED_A'})
# coil leads straight to the tank capacitors: A on the top layer, B up through its via
c1 = h['pad_xy'](fps['C1'], '1')
h['track'](b, N('COIL_A'), [top[0], A(*LA), c1], FC, 0.4, locked=True)
c2 = h['pad_xy'](fps['C2'], '1')
h['track'](b, N('COIL_B'), [A(*LB), c2], FC, 0.4, locked=True)
# thin stubs out of the used QFN pins: the 0.4 mm pitch leaves no room for a 0.3 mm track at the pad
ux, uy = pcbnew.ToMM(fps['U1'].GetPosition().x), pcbnew.ToMM(fps['U1'].GetPosition().y)
for p in fps['U1'].Pads():
    num = p.GetNumber()
    if num in MCU_NETS and num != '29':
        px, py = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
        dx, dy = px - ux, py - uy
        if abs(dx) > abs(dy):
            end = (px + (1.0 if dx > 0 else -1.0), py)
        else:
            end = (px, py + (1.0 if dy > 0 else -1.0))
        h['track'](b, p.GetNet(), [(px, py), end], FC, 0.18, locked=True)
# column C: 12 V OUT on the top edge, IN on the bottom (straight through), the output plug between,
# USB-C at the end
put('J2', XOUT, 61.5, 3.6, 0, {'1': 'GND', '2': '+12V'})
put('J1', XIN, 61.5, 29.4, 0, {'1': 'GND', '2': '+12V'})
for ref in ('J1', 'J2'):
    for it in list(fps[ref].GraphicalItems()):
        if isinstance(it, pcbnew.PCB_TEXT) and it.GetText() == '+':
            fps[ref].Remove(it)
# the 12 V chain passes straight through: a wide track on the top (the back pour stays whole), so a
# short further down the chain trips the upstream fuse or PTC long before this track gets warm. The
# only other unfused copper is F1's own feed, 1 mm wide: everything on the board is behind F1.
h['track'](b, N('+12V'), [h['pad_xy'](fps['J1'], '2'), h['pad_xy'](fps['J2'], '2')], FC, 1.2, locked=True)
put('F1', PTC, 70.0, 16.0, 0, {'1': '+12V', '2': '12V_F'})
h['track'](b, N('+12V'), [A(66.5, 16.0), h['pad_xy'](fps['F1'], '1')], FC, 1.0, locked=True)
put('J4', OUTJ, 62.5, 19.0, 90, {'1': 'SW', '2': 'GND'})
for p in fps['J4'].Pads():
    p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
put('R8', R100K, 69.5, 9.0, 0, {'1': 'OUT_G', '2': 'GND'})
put('Q1', FET, 69.5, 12.2, 0, {'1': 'OUT_G', '2': 'GND', '3': 'SW'})
put('J5', SWD, 70.0, 23.2, 90, {'1': '+3V3', '2': 'SWDIO', '3': 'SWCLK', '4': 'GND'}, dnp=True)
put('D3', TVS, 74.6, 29.5, 0, {'1': '12V_F', '2': 'GND'})
put('J3', USB, 81.6, 16.5,   # shell 0.4 mm back from the edge, so its silkscreen stays on the board
    90, USB_NETS, nc=USB_NCN)
put('R6', R5K1, 75.6, 14.0, 90, {'1': 'CC1', '2': 'GND'})
put('R7', R5K1, 75.6, 19.0, 90, {'1': 'CC2', '2': 'GND'})
for p in fps['J3'].Pads():
    if p.GetNumber() == 'SH':
        p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)   # shell lugs join the pour solid
# ground stitching between the columns, so the two pours stay one ground
for x, y in ((46.5, 24.6), (57.0, 9.0), (57.0, 24.0), (79.5, 9.5), (79.5, 23.8), (44.5, 31.0), (73.8, 25.3)):
    h['via'](b, N('GND'), *A(x, y))
for dx in (-0.65, 0.65):                    # thermal vias in the micro's centre pad, before routing
    for dy in (-0.65, 0.65):                # so the router keeps clear of them
        h['via'](b, N('GND'), *A(51.5 + dx, 16.5 + dy))

# ------------------------------------------------------------------ silkscreen
TX = lambda t, x, y, size=0.8, **kw: h['text'](b, t, *A(x, y), size, **kw)
TX('BOOT', 39.0, 24.4, 0.8)
TX('12 V IN', 57.9, 31.2, 0.8, just='right')
TX('12 V OUT', 57.9, 1.8, 0.8, just='right')
TX('SW', 62.5, 12.6, 0.8)
TX('BALL', 51.0, 30.9, 0.8)
TX('SWD', 68.6, 23.2, 0.8, just='right')
BS = pcbnew.B_SilkS
TX('PROXIMITY ROLLOVER SWITCH', 51.0, 9.0, 0.8, layer=BS, bold=True)
TX('vukery-hw · rev %s · MIT' % REV, 51.0, 24.5, 0.8, layer=BS)
TX('THIS SIDE TO', CX, CY - 1.0, 0.9, layer=BS, bold=True)
TX('THE PLAYFIELD', CX, CY + 1.0, 0.9, layer=BS, bold=True)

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


def prune_stubs():
    """The thin QFN stubs: keep each one only as far as the router uses it. Joined at its tip, it
    stays whole; joined partway along, it is cut back to that point; not joined, it goes."""
    tracks = list(b.GetTracks())
    for t in tracks:
        if t.GetClass() != 'PCB_TRACK' or abs(pcbnew.ToMM(t.GetWidth()) - 0.18) > 0.001:
            continue
        seg = pcbnew.SEG(t.GetStart(), t.GetEnd())
        reach = None                                        # farthest point along the stub that is used
        for o in tracks:
            if o is t or o.GetNetCode() != t.GetNetCode():
                continue
            if o.GetClass() == 'PCB_VIA':
                ends, ow = [o.GetPosition()], o.GetWidth(pcbnew.F_Cu)
            else:
                ends, ow = [o.GetStart(), o.GetEnd()], o.GetWidth()
            for e in ends:
                if seg.Distance(e) < (ow + t.GetWidth()) / 2:
                    d = (seg.NearestPoint(e) - t.GetStart()).EuclideanNorm()
                    if d > pcbnew.FromMM(0.3) and (reach is None or d > reach[0]):   # past the pad itself
                        reach = (d, seg.NearestPoint(e))
        if reach is None:
            b.Remove(t)
        elif (reach[1] - t.GetEnd()).EuclideanNorm() > pcbnew.FromMM(0.01):
            t.SetEnd(reach[1])


def stitch():
    """Ground vias on a 2.5 mm grid over the electronics, wherever nothing else is close, so the
    top and bottom pours join into one ground."""
    acc = pcbnew.FromMM(0.65)
    items = [t for t in b.GetTracks()] + [p for fp in b.GetFootprints() for p in fp.Pads()]
    smd = [fp.GetCourtyard(pcbnew.F_CrtYd) for fp in b.GetFootprints() if fp.GetAttributes() & pcbnew.FP_SMD]
    n = 0
    x = 35.0
    while x < W - 1.5:
        y = 1.5
        while y < D - 1.5:
            pt = pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
            if not any(c.Contains(pt) for c in smd) and not any(i.HitTest(pt, acc) for i in items):
                h['via'](b, N('GND'), OX + x, OY + y); n += 1
            y += 1.25
        x += 1.25
    return n


prune_stubs()
for ref, pad in (('C4', '2'), ('R11', '2')):    # tracks crowd these ground pads' thermal spokes
    for p in fps[ref].Pads():
        if p.GetNumber() == pad:
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
print('ground stitching vias:', stitch())
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME, '- coil %.1f turns a layer, %.1f to %.1f mm radius' % (TURNS, R_IN, R_OUT))
