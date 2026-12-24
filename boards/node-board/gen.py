"""Generate the vukery-hw node board (rev A): schematic, PCB, routing, pours (MIT).

ESP32-S3 DevKitC-1 (N16R8) in two 1x22 sockets; 4 switch jacks read at 12 V by chained CD4021Bs
(the 4 spare bits read the node-number DIP); 5 universal jacks with series resistors and a
current-limited EN switch each; CAN (MCP2562) and the enable loop on CHAIN IN/OUT; a CD4538
watchdog that drops EN when the toggle stops or the loop opens; 12 V in on an XT30, 5 V made here.
Rev A: no power on the chain (D-077), 12 V in (D-078), single jacks (D-079), 100 x 100 mm (D-080).
All through-hole (D-074). Spec: README.md in this folder. Everything is autorouted (Freerouting).
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'node-board', 'A'
W, D = 100.0, 100.0
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)
A = lambda x, y: (OX + x, OY + y)

ROWS = 25.4     # dev board header rows, centre to centre (D-080: measure before ordering)
X1 = 42.0       # header pin 1 (antenna end); pin 22 and the USB end face the right edge
YN = 41.7       # north header (J3 on the dev board); the south header (J1) is YN + ROWS

# ------------------------------------------------------------------ parts (footprint, value, MPN, note)
R04 = ('Resistor_THT', 'R_Axial_DIN0204_L3.6mm_D1.6mm_P2.54mm_Vertical')
def RES(v, mpn_v):
    return (R04, v, 'MFR-12FTF52-' + mpn_v, 'Yageo 1/6 W metal film, upright')
RJ = (('Connector_RJ', 'RJ45_Amphenol_54602-x08_Horizontal'), 'RJ45 8P8C', 'R-RJ45S08P-A004', 'Ckmtw unshielded 8P8C (LCSC C2902702), same holes as Amphenol 54602-908LF; either fits')
SOCK = (('Connector_PinSocket_2.54mm', 'PinSocket_1x22_P2.54mm_Vertical'), '1x22 female header', 'HC-PM254-8.5H-1x22PZ',
        'Hong Cheng 1x22 female, 8.5 mm tall (LCSC C41376161), or any 2.54 mm 22-way socket ~8.5 mm tall')
XT = (('Connector_AMASS', 'AMASS_XT30UPB-M_1x02_P5.0mm_Vertical'), 'XT30 male (12 V IN)', 'XT30UPB-M', 'Amass vertical PCB')
SR = (('Package_DIP', 'DIP-16_W7.62mm'), 'CD4021BE', 'CD4021BE(XBLW)', 'XBLW CD4021BE (LCSC C18723481) or TI CD4021BE; 8-stage shift register, runs at 12 V')
MONO = (('Package_DIP', 'DIP-16_W7.62mm'), 'CD4538BE', 'TC4538BP(N,F)', 'Toshiba TC4538BP, TI CD14538BE or onsemi MC14538BCPG; dual monostable (watchdog: genuine part only)')
CAN = (('Package_DIP', 'DIP-8_W7.62mm'), 'MCP2562-E/P', 'MCP2562-E/P', 'Microchip CAN transceiver, 3.3 V logic side')
REG = (('Converter_DCDC', 'Converter_DCDC_RECOM_R-78E-0.5_THT'), 'K7805-1000R3', 'K7805-1000R3',
       'K7805-1000R3 5 V 1 A SIP-3 buck (Mornsun, JETEKPS LCSC C5378004) or RECOM R-78E5.0-1.0: same pinout')
RNPU = (('Resistor_THT', 'R_Array_SIP8'), '7x4.7k bussed', '4609X-101-472LF', 'Bourns SIP-8, pin 1 common')
RNSER = (('Resistor_THT', 'R_Array_SIP8'), '4x10k isolated', '4608X-102-103LF', 'Bourns SIP-8, 4 isolated')
RNDIP = (('Resistor_THT', 'R_Array_SIP5'), '4x10k bussed', '4605X-101-103LF', 'Bourns SIP-5, pin 1 common')
DIPSW = (('Button_Switch_THT', 'SW_DIP_SPSTx04_Slide_9.78x12.34mm_W7.62mm_P2.54mm'), 'DIP x4 (node number)', 'KH-BM2.54-4P',
         'Kinghel 4-way DIP (LCSC C962226), or any 4-way 2.54 mm DIP switch')
PNP = (('Package_TO_SOT_THT', 'TO-92_Inline'), 'BC327', 'BC327-40', 'PNP 800 mA, TO-92 C-B-E')
NPN = (('Package_TO_SOT_THT', 'TO-92_Inline'), '2N3904', '2N3904', 'NPN, TO-92 E-B-C')
PTC_EN = (('Capacitor_THT', 'C_Disc_D7.5mm_W2.5mm_P5.00mm'), 'PTC 100 mA', 'MF-R010', 'Bourns radial PTC, 0.1 A hold')
PTC_IN = (('Capacitor_THT', 'C_Disc_D7.5mm_W2.5mm_P5.00mm'), 'PTC 750 mA', 'MF-R075', 'Bourns radial PTC, 0.75 A hold')
SCHOT = (('Diode_THT', 'D_DO-41_SOD81_P2.54mm_Vertical_AnodeUp'), '1N5819', '1N5819', 'reverse-polarity block, upright')
TVS = (('Diode_THT', 'D_DO-15_P3.81mm_Vertical_AnodeUp'), 'P6KE18CA', 'P6KE18CA', '18 V TVS: a 48 V lead clamps and trips the PTC')
CLAMP = (('Diode_THT', 'D_DO-35_SOD27_P2.54mm_Vertical_AnodeUp'), 'BAT85', 'BAT85S-TAP', 'Vishay BAT85S; DATA clamp to 3.3 V, upright')
C100 = (('Capacitor_THT', 'C_Disc_D3.0mm_W1.6mm_P2.50mm'), '100nF', '178MU0006', 'KNSCHA 100 nF 50 V X7R (LCSC C5632430), or any 100 nF 50 V X7R, 2.5 mm pitch')
C470 = (('Capacitor_THT', 'C_Disc_D3.0mm_W1.6mm_P2.50mm'), '470nF', 'FG18X7R1H474KRT00', 'TDK 470 nF 50 V X7R, 2.5 mm pitch; watchdog timing')
CBIG = (('Capacitor_THT', 'CP_Radial_D6.3mm_P2.50mm'), '100uF 25V', 'EEU-FR1E101', 'any 100 uF 25 V electrolytic, 6.3 mm')
COUT = (('Capacitor_THT', 'CP_Radial_D5.0mm_P2.00mm'), '22uF 25V', 'KM226M025D11RR0VH2FP0', 'CX 22 uF 25 V 5 x 11 (LCSC C44583), or any 22 uF >= 10 V, 5 mm, 2 mm pitch')
JMP = (('Connector_PinHeader_2.54mm', 'PinHeader_1x02_P2.54mm_Vertical'), 'jumper', 'PH1-02-UA', '2-pin header + shunt')
LEDG = (('LED_THT', 'LED_D3.0mm'), 'LED green 3 mm', '204-10SYGD/S530-E2', 'Everlight green diffused 3 mm, or any 3 mm green')
LEDA = (('LED_THT', 'LED_D3.0mm'), 'LED amber 3 mm', 'LTL-4251', 'Lite-On yellow diffused 3 mm, or any 3 mm amber/yellow')

F = lambda part: {'MPN': part[2], 'Note': part[3]}

# ------------------------------------------------------------------ nets
# dev board headers, USB end to the right: J1 (3V3 .. 5V) on the south row, J3 (GND .. GND) north
GP_P = {1: ('4', '5', '6', '7'), 2: ('15', '16', '17', '18'), 3: ('8', '9', '10', '11'), 4: ('12', '13', '14', '21'),
        5: ('43', '44', '45', '46')}
J1_GPIO = ['3V3', '3V3', 'RST', '4', '5', '6', '7', '15', '16', '17', '18', '8', '3', '46', '9', '10', '11', '12', '13', '14', '5V', 'GND']
J3_GPIO = ['GND', '43', '44', '1', '2', '42', '41', '40', '39', '38', '37', '36', '35', '0', '45', '48', '47', '21', '20', '19', 'GND', 'GND']
GPIO_NET = {'3': 'ID', '1': 'DATA', '2': 'LOOPL', '38': 'BENCH_IN', '42': 'CAN_TX', '41': 'CAN_RX', '40': 'CLK', '39': 'LOAD', '0': 'WD', '47': 'LED'}
for n, pins in GP_P.items():
    for i, g in enumerate(pins, 1):
        GPIO_NET[g] = 'P%d_%d' % (n, i)
POWER_NET = {'3V3': '+3V3', '5V': '+5V', 'GND': 'GND'}

def header_nets(names):
    nets, nc = {}, []
    for k, g in enumerate(names, 1):
        if g in POWER_NET:
            nets[str(k)] = POWER_NET[g]
        elif g in GPIO_NET:
            nets[str(k)] = GPIO_NET[g]
        else:
            nc.append(str(k))
    return nets, nc

J1_NETS, J1_NC = header_nets(J1_GPIO)
J3_NETS, J3_NC = header_nets(J3_GPIO)
SW_NETS = lambda k: {**{str(i): 'SW%d_%d' % (k, i) for i in range(1, 8)}, '8': 'GND'}
UNI_NETS = lambda n: {'1': 'J%d_1' % n, '3': 'J%d_2' % n, '4': 'J%d_3' % n, '7': 'J%d_4' % n,
                      '2': 'GND', '5': 'GND', '6': 'BENCH', '8': 'EN%d' % n}
CHAIN_NETS = {'1': 'CANH', '2': 'CANL', '3': 'LOOP_OUT', '6': 'LOOP_RET', '7': 'GND', '8': 'GND'}
SR_D = ['7', '6', '5', '4', '13', '14', '15', '1']     # 4021 pins for D0..D7
def SR_NETS(k):
    m = {SR_D[i]: 'IN%d_%d' % (k, i + 1) for i in range(7)}
    m.update({SR_D[7]: 'DIP%d' % k, '8': 'GND', '16': '+12V', '10': 'CLK12', '9': 'LOAD12',
              '3': 'DATA12' if k == 1 else 'Q%d' % k, '11': 'Q%d' % (k + 1) if k < 4 else 'GND'})
    return m
PN = lambda m: {p: '/' + n if not n.startswith('unconnected') else n for p, n in m.items()}

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw node board', REV, 'ESP32-S3 node: 4 switch jacks, 5 universal jacks, CAN chain')
sy, NCPAD, NETS, PART = {}, {}, {}, {}
def sym(lib, name, ref, part, x, y, nets, nc=(), **kw):
    NETS[ref], PART[ref] = dict(nets), part
    sy[ref] = s.symbol(lib, name, ref, part[1], ':'.join(part[0]), x, y, fields=F(part), label_pins=nets, nc_pins=nc, **kw)
    for p in nc:
        NCPAD[(ref, p)] = kigen.nc_net(lib, name, ref, p)

sym('Connector_Generic', 'Conn_01x22', 'J1', SOCK, 40, 60, J1_NETS, J1_NC)
sym('Connector_Generic', 'Conn_01x22', 'J3', SOCK, 70, 60, J3_NETS, J3_NC)
sym('Connector_Generic', 'Conn_01x02', 'J2', XT, 40, 130, {'1': 'GND', '2': '+12V_IN'})
sym('Device', 'Polyfuse', 'F1', PTC_IN, 60, 130, {'1': '+12V_IN', '2': '+12VF'})
sym('Device', 'D_Schottky', 'D1', SCHOT, 80, 130, {'2': '+12VF', '1': '+12V'})
sym('Device', 'D_TVS', 'D2', TVS, 100, 140, {'1': '+12V', '2': 'GND'})
sym('Device', 'C_Polarized', 'C1', CBIG, 115, 140, {'1': '+12V', '2': 'GND'})
sym('Converter_DCDC', 'R-78E5.0-0.5', 'U7', REG, 135, 130, {'1': '+12V', '2': 'GND', '3': '+5V'})
sym('Device', 'C_Polarized', 'C2', COUT, 155, 140, {'1': '+5V', '2': 'GND'})
# switch side: 4 jacks, pull-ups to 12 V, series resistors, chained CD4021Bs; spare bits read the DIP
for k in range(1, 5):
    x = 200 + 130 * (k - 1)
    sym('Connector', '8P8C', 'J%d' % (10 + k), RJ, x, 30, SW_NETS(k))
    sym('Device', 'R_Network07', 'RN%d' % k, RNPU, x + 45, 30, {'1': '+12V', **{str(i + 1): 'SW%d_%d' % (k, i) for i in range(1, 8)}})
    sa = {}; sb = {}; nca = []; ncb = []
    for i in range(1, 8):
        tgt, j = (sa, i) if i <= 4 else (sb, i - 4)
        tgt[str(2 * j - 1)] = 'SW%d_%d' % (k, i); tgt[str(2 * j)] = 'IN%d_%d' % (k, i)
    sym('Device', 'R_Pack04_SIP', 'RN%d' % (4 + 2 * k - 1), RNSER, x, 90, sa)
    sym('Device', 'R_Pack04_SIP', 'RN%d' % (4 + 2 * k), RNSER, x + 45, 90, sb, nc=['7', '8'])
    sym('4xxx', '4021', 'U%d' % k, SR, x + 90, 60, SR_NETS(k), nc=['2', '12'])
    sym('Device', 'C', 'C%d' % (10 + k), C100, x + 110, 30, {'1': '+12V', '2': 'GND'})
sym('Device', 'R_Network04', 'RN13', RNDIP, 200, 150, {'1': '+12V', '2': 'DIP1', '3': 'DIP2', '4': 'DIP3', '5': 'DIP4'})
sym('Switch', 'SW_DIP_x04', 'SW1', DIPSW, 230, 150, {'1': 'DIP1', '2': 'DIP2', '3': 'DIP3', '4': 'DIP4',
                                                       '5': 'GND', '6': 'GND', '7': 'GND', '8': 'GND'})
# clock and load lifted to 12 V (inverted: firmware drives them active-high), data divided down
sym('Transistor_BJT', 'Q_NPN_EBC', 'Q6', NPN, 250, 130, {'1': 'GND', '2': 'CLKB', '3': 'CLK12'})
sym('Transistor_BJT', 'Q_NPN_EBC', 'Q7', NPN, 270, 130, {'1': 'GND', '2': 'LOADB', '3': 'LOAD12'})
sym('Device', 'R', 'R30', RES('2.2k', '2K2'), 250, 150, {'1': 'CLK', '2': 'CLKB'})
sym('Device', 'R', 'R31', RES('2.2k', '2K2'), 270, 150, {'1': 'LOAD', '2': 'LOADB'})
sym('Device', 'R', 'R32', RES('4.7k', '4K7'), 290, 130, {'1': '+12V', '2': 'CLK12'})
sym('Device', 'R', 'R33', RES('4.7k', '4K7'), 300, 130, {'1': '+12V', '2': 'LOAD12'})
sym('Device', 'R', 'R34', RES('10k', '10K'), 320, 130, {'1': 'DATA12', '2': 'DATA'})
sym('Device', 'R', 'R35', RES('3.3k', '3K3'), 330, 130, {'1': 'DATA', '2': 'GND'})
sym('Device', 'D_Schottky', 'D3', CLAMP, 340, 130, {'1': '+3V3', '2': 'DATA'})
# universal jacks: series resistor per pin, a PNP + PTC EN switch per jack
for n in range(1, 6):
    x = 200 + 45 * (n - 1)
    sym('Connector', '8P8C', 'J%d' % (20 + n), RJ, x, 180, UNI_NETS(n))
    for i in range(1, 5):
        sym('Device', 'R', 'R%d' % (100 + 10 * n + i), RES('330', '330R'), x + 15, 165 + 6 * i, {'1': 'P%d_%d' % (n, i), '2': 'J%d_%d' % (n, i)})
    sym('Transistor_BJT', 'Q_PNP_CBE', 'Q%d' % n, PNP, x + 10, 220, {'3': '+5V', '2': 'ENB%d' % n, '1': 'ENC%d' % n})
    sym('Device', 'R', 'R%d' % (100 + 10 * n + 5), RES('1k', '1K'), x, 230, {'1': 'ENB%d' % n, '2': 'ENDRV'})
    sym('Device', 'R', 'R%d' % (100 + 10 * n + 6), RES('10k', '10K'), x + 20, 230, {'1': '+5V', '2': 'ENB%d' % n})
    sym('Device', 'Polyfuse', 'F%d' % (1 + n), PTC_EN, x + 25, 220, {'1': 'ENC%d' % n, '2': 'EN%d' % n})
# watchdog: half A retriggers on WD edges, reset by the enable loop; half B unused and held reset
sym('4xxx', '4538', 'U5', MONO, 60, 200, {'1': 'GND', '2': 'WDRC', '3': 'LOOPL', '4': 'WDT', '5': '+3V3', '6': 'EN_OK',
                                          '15': 'GND', '14': '+3V3', '13': 'GND', '12': 'GND', '11': '+3V3',
                                          '8': 'GND', '16': '+3V3'},
    nc=['7', '9', '10'], units={1: (60, 200), 2: (100, 200), 3: (140, 200)})
sym('Device', 'R', 'R40', RES('1k', '1K'), 30, 195, {'1': 'WD', '2': 'WDT'})
sym('Device', 'R', 'R41', RES('100k', '100K'), 40, 215, {'1': '+3V3', '2': 'WDRC'})
sym('Device', 'C', 'C3', C470, 50, 225, {'1': 'WDRC', '2': 'GND'})
sym('Device', 'C', 'C4', C100, 160, 200, {'1': '+3V3', '2': 'GND'})
sym('Transistor_BJT', 'Q_NPN_EBC', 'Q8', NPN, 90, 240, {'1': 'GND', '2': 'ENBB', '3': 'ENDRV'})
sym('Device', 'R', 'R42', RES('2.2k', '2K2'), 70, 240, {'1': 'EN_OK', '2': 'ENBB'})
sym('Device', 'R', 'R43', RES('100k', '100K'), 80, 255, {'1': 'ENBB', '2': 'GND'})
# enable loop: HEAD sources it, END closes it, every node reads the return
sym('Device', 'R', 'R44', RES('1k', '1K'), 30, 270, {'1': '+5V', '2': 'LOOPSRC'})
sym('Connector_Generic', 'Conn_01x02', 'JP1', JMP, 45, 270, {'1': 'LOOPSRC', '2': 'LOOP_OUT'})
sym('Connector_Generic', 'Conn_01x02', 'JP2', JMP, 65, 270, {'1': 'LOOP_OUT', '2': 'LOOP_RET'})
sym('Device', 'R', 'R45', RES('10k', '10K'), 85, 270, {'1': 'LOOP_RET', '2': 'LOOPL'})
sym('Device', 'R', 'R46', RES('18k', '18K'), 95, 270, {'1': 'LOOPL', '2': 'GND'})
# chain: CAN and the loop
sym('Connector', '8P8C', 'J4', RJ, 130, 260, CHAIN_NETS, nc=['4', '5'])
sym('Connector', '8P8C', 'J5', RJ, 160, 260, CHAIN_NETS, nc=['4', '5'])
sym('Interface_CAN_LIN', 'MCP2562-E-P', 'U6', CAN, 130, 300, {'1': 'CAN_TX', '2': 'GND', '3': '+5V', '4': 'CAN_RX', '5': '+3V3',
                                                              '6': 'CANL', '7': 'CANH', '8': 'GND'})
sym('Device', 'C', 'C5', C100, 160, 300, {'1': '+5V', '2': 'GND'})
sym('Device', 'C', 'C6', C100, 170, 300, {'1': '+3V3', '2': 'GND'})
sym('Connector_Generic', 'Conn_01x02', 'JP3', JMP, 100, 300, {'1': 'CANH', '2': 'TERM'})
sym('Device', 'R', 'R47', RES('120', '120R'), 90, 300, {'1': 'TERM', '2': 'CANL'})
# board ID, lights
sym('Device', 'R', 'R48', RES('10k', '10K'), 30, 320, {'1': '+3V3', '2': 'ID'})
sym('Device', 'R', 'R49', RES('10k', '10K'), 40, 320, {'1': 'ID', '2': 'GND'})
sym('Device', 'R', 'R50', RES('2.2k', '2K2'), 60, 320, {'1': '+5V', '2': 'LPWR'})
sym('Device', 'LED', 'D4', LEDG, 70, 320, {'1': 'GND', '2': 'LPWR'})
sym('Device', 'R', 'R51', RES('1k', '1K'), 80, 320, {'1': 'LED', '2': 'LRUN'})
sym('Device', 'LED', 'D5', LEDA, 90, 320, {'1': 'GND', '2': 'LRUN'})
sym('Device', 'R', 'R52', RES('1k', '1K'), 100, 320, {'1': 'EN_OK', '2': 'LEN'})
# bench mode: pin 6 of every universal jack; a driver board's BENCH switch grounds it
sym('Device', 'R', 'R53', RES('10k', '10K'), 130, 320, {'1': '+3V3', '2': 'BENCH'})
sym('Device', 'R', 'R54', RES('1k', '1K'), 140, 320, {'1': 'BENCH', '2': 'BENCH_IN'})
sym('Device', 'LED', 'D6', LEDG, 110, 320, {'1': 'GND', '2': 'LEN'})
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 30 + i * 15, 350, in_bom=False) for i in range(4)]
for i, net in enumerate(['+12V_IN', 'GND', '+3V3', '+12V']):
    s.power_flag(net, 20 + 12 * i, 110, i + 1)
s.text('Switch lines are 12 V signals: 4.7k pull-up per line, 10k series into the CD4021B (D-073).', 20, 370)
s.text('EN on P1-P5 is live only while WD toggles (CD4538, ~47 ms) and the enable loop is closed (D-060).', 20, 375)
s.text('Rev A: no power on the chain; 12 V in on the XT30 from the power board (D-077, D-078).', 20, 380)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
kigen.lib_tables(HERE, ['Connector', 'Connector_Generic', 'Mechanical', 'Device', 'Transistor_BJT', 'Converter_DCDC',
                        '4xxx', 'Interface_CAN_LIN', 'Switch', 'power'],
                 ['Connector_RJ', 'Connector_PinSocket_2.54mm', 'Connector_AMASS', 'Package_DIP', 'Converter_DCDC',
                  'Resistor_THT', 'Button_Switch_THT', 'Package_TO_SOT_THT', 'Capacitor_THT', 'Diode_THT',
                  'Connector_PinHeader_2.54mm', 'LED_THT', 'MountingHole'])

# ------------------------------------------------------------------ board: placement
h = kigen.board_helpers(pcbnew)
b = h['new_board'](W, D, SCH)
names = sorted({n for m in NETS.values() for n in m.values()})
nets = h['nets'](b, ['/' + n for n in names] + sorted(set(NCPAD.values())))
N = lambda n: nets['/' + n]
h['holes'](b, W, D, hp, SCH)
fps = {}

def put(ref, x, y, rot=0):
    """Place ref with its pad 1 / origin at (x, y)."""
    part = PART[ref]
    pn = PN(NETS[ref])
    pn.update({p: n for (r, p), n in NCPAD.items() if r == ref})
    fp = h['place'](b, *part[0], ref, part[1], *A(x, y), rot=rot, path=sy[ref], sch_file=SCH,
                    pad_nets=pn, netmap=nets, fields=F(part))
    fp.Reference().SetVisible(False)
    fps[ref] = fp
    return fp

def box(ref, x0, y0, rot=0):
    """Place ref so its courtyard's top-left corner sits at (x0, y0)."""
    fp = put(ref, 0, 0, rot)
    fp.BuildCourtyardCaches()
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    dx = pcbnew.ToMM(bb.GetLeft()) - OX
    dy = pcbnew.ToMM(bb.GetTop()) - OY
    fp.SetPosition(h['V'](*A(-dx + x0, -dy + y0)))
    return fp

SLOT = lambda k: 7.5 + 17.0 * k + 0.3
# jacks: back row CHAIN IN + S1-S4 (openings at the back edge), front row P1-P5, CHAIN OUT on the left edge
box('J4', SLOT(0), -0.32, 180)
for k in range(1, 5):
    box('J%d' % (10 + k), SLOT(k), -0.32, 180)
for n in range(1, 6):
    box('J%d' % (20 + n), SLOT(n - 1), 100.32 - 18.84, 0)
box('J5', -0.32, 46.0, 270)
# dev board sockets: pins run left to right from pin 1
put('J3', X1, YN, 90)
put('J1', X1, YN + ROWS, 90)
# switch columns under S1-S4: pull-up network and the two series networks (so each switch line
# crosses the dev board's socket row once, as INk_n); small parts fill the rest of each column
ZT = 18.7
SMALL = ['C11', 'C12', 'C13', 'C14', 'R30', 'R31', 'R32', 'R33', 'R34', 'R35', 'R40', 'R41', 'C3',
         'R42', 'R43', 'C4', 'R48', 'R49', 'R50', 'R51', 'R52', None, None, None, None, None, None, None, None, None, 'D3']
slots = []
for k in range(1, 5):
    x0 = 7.5 + 17.0 * k
    box('RN%d' % k, x0 + 0.2, ZT, 90)
    box('RN%d' % (4 + 2 * k - 1), x0 + 3.6, ZT, 90)
    box('RN%d' % (4 + 2 * k), x0 + 7.0, ZT, 90)
    for c in range(2):
        for r in range(4):
            slots.append((x0 + 10.6 + 3.3 * c, ZT + 5.3 * r))
for ref, (x, y) in zip(SMALL, slots):
    if ref:
        box(ref, x, y, 90)
# under the dev board: the four CD4021Bs (2 x 2), the watchdog, the three transistors
UY = YN + 1.81 + 0.15
for j in range(4):
    box('U%d' % (j + 1), 36.0 + 21.0 * (j % 2), UY + 9.95 * (j // 2), 90)
box('U5', 78.6, UY, 90)
box('Q6', 78.8, UY + 10.2); box('Q7', 84.6, UY + 10.2); box('Q8', 90.4, UY + 10.2)
# chain corner: CAN transceiver, END jumpers, DIP switch; loop parts in the left strip
box('U6', 7.8, ZT); box('C5', 17.9, ZT, 90); box('C6', 20.4, ZT, 90)
box('R47', 17.9, ZT + 5.1)
box('JP3', 18.6, ZT + 7.7); box('JP2', 18.6, ZT + 14.3)
box('SW1', 7.8, ZT + 11.1)
box('JP1', 0.4, 8.0); box('RN13', 4.1, 8.0, 90)
box('R44', 0.9, 14.6, 90); box('R45', 0.9, 19.6, 90); box('R46', 0.9, 24.6, 90)
# power: XT30, PTC, reverse block, TVS, bulk, 5 V module
box('J2', 19.0, 40.3)
box('F1', 19.0, 47.0); box('D1', 27.5, 47.0)
box('D2', 19.0, 50.6); box('C1', 27.0, 50.6)
box('U7', 19.0, 58.0); box('C2', 0.9, 29.6)
# lights on the left edge, under CHAIN OUT
box('D4', 0.6, 63.6); box('D5', 5.8, 63.6); box('D6', 11.0, 63.6)
# universal columns above P1-P5: 4 series resistors, EN switch (PNP, 2 resistors, PTC)
for n in range(1, 6):
    x0 = 7.5 + 17.0 * (n - 1)
    yt = YN + ROWS + 1.81 + 0.2
    for i in range(3):
        box('R%d' % (100 + 10 * n + i + 1), x0 + 0.3 + 4.8 * i, yt)
    box('R%d' % (100 + 10 * n + 4), x0 + 0.3, yt + 2.5)
    box('R%d' % (100 + 10 * n + 5), x0 + 5.1, yt + 2.5)
    box('R%d' % (100 + 10 * n + 6), x0 + 9.9, yt + 2.5)
    box('Q%d' % n, x0 + 0.3, yt + 5.0)
    box('F%d' % (1 + n), x0 + 6.2, yt + 5.0)
# BENCH pull-up and series resistor: front-right corner, beside P5 (pin 6 of every universal jack)
box('R53', 90.8, yt); box('R54', 90.8, yt + 2.5)

for fp in fps.values():
    for p in fp.Pads():
        if p.GetNetname() == '/GND':
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

if os.environ.get('PLACE_ONLY'):
    pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
    print('placed', NAME); sys.exit(0)

# ------------------------------------------------------------------ silkscreen
TX = lambda t, x, y, size=0.8, **kw: h['text'](b, t, *A(x, y), size, **kw)
BS = pcbnew.B_SilkS
PADS = []
for fp in fps.values():
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        PADS.append((pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY,
                     pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY))
def clear(x0, y0, x1, y1, m=0.4):
    return all(x1 + m < a or x0 - m > c or y1 + m < bb or y0 - m > d for a, bb, c, d in PADS)
def back_text(lines, w, size):
    hgt = len(lines) * size * 1.6
    for y in [8.0 + 0.25 * i for i in range(300)]:
        for x in [10.0 + 0.5 * i for i in range(160)]:
            if x + w > 92 or y + hgt > 92:
                continue
            if clear(x, y, x + w, y + hgt):
                for i, t in enumerate(lines):
                    TX(t, x + w / 2, y + size * 0.8 + i * size * 1.6, size, layer=BS)
                return
    raise RuntimeError('no room for the back title')
back_text(['vukery-hw · NODE BOARD · rev %s · MIT' % REV, '12 V IN · NO POWER ON THE CHAIN'], 34.0, 1.0)

h['edge_keepout'](b, W, D)
kigen.autoroute(pcbnew, b, HERE, NAME, passes=100)   # dense: the default 40 passes leave one net
h['pour'](b, N('GND'), W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
