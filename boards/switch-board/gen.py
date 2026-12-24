"""Generate the vukery-hw switch board (rev A): schematic, PCB, routing, pours (MIT).

Spec: README.md in this folder. Decisions: D-057, D-058, D-068, D-073 (12 V switch sensing on
the node; opto 12 V terminals on every switch board, never on the RJ45).
Run with KiCad's Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import kigen
import pcbnew

NAME, REV = 'switch-board', 'A'
W, D = 75.0, 50.0   # D-075
OX, OY = kigen.ORIGIN
SCH = NAME + '.kicad_sch'
kigen.seed(pcbnew, NAME + '-rev' + REV)

RJ_FP = ('Connector_RJ', 'RJ45_Amphenol_54602-x08_Horizontal')
TB_FP = ('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-11-5.08_1x11_P5.08mm_Horizontal')

# terminal pad -> net (left to right as seen from the front edge): SW1..SW7, then GND x4
TB_NETS = {str(k): 'SW%d' % k for k in range(1, 8)}
TB_NETS.update({str(k): 'GND' for k in range(8, 12)})
RJ_NETS = {str(k): 'SW%d' % k for k in range(1, 8)}
RJ_NETS['8'] = 'GND'
RJ_VAL, TB_VAL = 'RJ45 8P8C (Ckmtw R-RJ45S08P-A004 or Amphenol 54602-908LF)', '11-way 5.08 mm screw terminal'
RJ_F = {'MPN': 'R-RJ45S08P-A004', 'Note': 'Ckmtw unshielded 8P8C (LCSC C2902702), same holes as Amphenol 54602-908LF; either fits'}
TB_F = {'MPN': 'KF128-5.08-11P-KIT', 'Note': 'three KF128-5.08-3P + one KF128-5.08-2P interlocking screw blocks (Cixi Kefa, LCSC C474953 + C474952), or any 5.08 mm 11-way'}
OT_F = {'MPN': 'KF128-5.08-6P-KIT', 'Note': 'two KF128-5.08-3P interlocking screw blocks (LCSC C474953), or any 5.08 mm 6-way; only on boards with optos'}
R_F = {'MPN': 'MFR-25FBF52-1K', 'Note': 'only for a bare opto emitter; a wire link for opto boards (D-073)'}
OT_FP = ('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-6-5.08_1x06_P5.08mm_Horizontal')
R_FP = ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal')
# opto terminal, physical left to right: 12V IN +, 12V IN -, 12V OUT +, 12V OUT -, EMIT1, EMIT2.
# It is rotated 180 (entries face the back edge), so pad 6 is leftmost.
OT_NETS = {'6': 'OPTO_12V', '5': 'OPTO_GND', '4': 'OPTO_12V', '3': 'OPTO_GND', '2': 'EMIT1', '1': 'EMIT2'}
OT_LABEL = {'6': 'IN+', '5': 'IN−', '4': 'OUT+', '3': 'OUT−', '2': 'E1', '1': 'E2'}
OT_VAL = '6-way 5.08 mm screw terminal (opto 12 V in/out, emitters)'
R_VAL = '1k 0.25 W for a bare opto emitter, or a wire link for opto boards'
PN = lambda m: {p: '/' + n for p, n in m.items()}  # schematic local labels become /NET

# ------------------------------------------------------------------ schematic
s = kigen.Schematic(NAME, 'vukery-hw switch board', REV, '7 switches + ground in the cable (D-058); no electronics')
j1 = s.symbol('Connector', '8P8C', 'J1', RJ_VAL, ':'.join(RJ_FP), 60, 80, fields=RJ_F, label_pins=RJ_NETS)
j2 = s.symbol('Connector', 'Screw_Terminal_01x11', 'J2', TB_VAL, ':'.join(TB_FP), 150, 80, fields=TB_F, label_pins=TB_NETS)
j3 = s.symbol('Connector', 'Screw_Terminal_01x06', 'J3', OT_VAL, ':'.join(OT_FP), 150, 125, fields=OT_F, label_pins=OT_NETS)
r1 = s.symbol('Device', 'R', 'R1', R_VAL, ':'.join(R_FP), 200, 120, fields=R_F, label_pins={'1': 'OPTO_12V', '2': 'EMIT1'})
r2 = s.symbol('Device', 'R', 'R2', R_VAL, ':'.join(R_FP), 220, 120, fields=R_F, label_pins={'1': 'OPTO_12V', '2': 'EMIT2'})
s.text('Opto 12 V comes from the power board or the machine supply on J3, never the RJ45 (D-073).', 120, 145)
s.text('OPTO_GND is separate from the switch GND so emitter current does not return through the node.', 120, 150)
hp = [s.symbol('Mechanical', 'MountingHole', 'H%d' % (i + 1), 'M3', ':'.join(kigen.HOLE_FP), 40 + i * 15, 130, in_bom=False)
      for i in range(4)]
s.text('Switch lines are 12 V signals pulled up on the node, ~3-5 mA per closed switch (D-073). Pin 8 is ground.', 30, 160)
s.save(os.path.join(HERE, SCH))
kigen.project_file(os.path.join(HERE, NAME + '.kicad_pro'), NAME)
kigen.lib_tables(HERE, ['Connector', 'Mechanical', 'Device'], ['Connector_RJ', 'TerminalBlock_Phoenix', 'MountingHole', 'Resistor_THT'])

# ------------------------------------------------------------------ board
h = kigen.board_helpers(pcbnew)
b = h['new_board'](W, D, SCH)
nets = h['nets'](b, ['/GND'] + ['/SW%d' % k for k in range(1, 8)] + ['/OPTO_12V', '/OPTO_GND', '/EMIT1', '/EMIT2'])
h['holes'](b, W, D, hp, SCH)

# RJ45 on the back edge (top), opening toward the node; rotated 180 so the opening faces -y
rj = h['place'](b, *RJ_FP, 'J1', RJ_VAL, OX + 22.0, OY + 14.2, rot=180, path=j1, sch_file=SCH,
                pad_nets=PN(RJ_NETS), netmap=nets, fields=RJ_F)
# 11-way terminal on the front edge, centred between the front holes
tb = h['place'](b, *TB_FP, 'J2', TB_VAL, OX + 12.1, OY + D - 5.4, rot=0, path=j2, sch_file=SCH,
                pad_nets=PN(TB_NETS), netmap=nets, fields=TB_F)
tb.Reference().SetVisible(False)  # the terminal numbers label it

# routing: F.Cu verticals, B.Cu horizontals, one channel per net (order avoids F.Cu overlaps)
chan = {1: 18.6, 3: 19.6, 5: 20.6, 2: 21.6, 4: 22.6, 6: 23.6, 7: 24.6}
for k in range(1, 8):
    n = nets['/SW%d' % k]
    px, py = h['pad_xy'](rj, str(k))
    tx, ty = h['pad_xy'](tb, str(k))
    y = OY + chan[k]
    h['track'](b, n, [(px, py), (px, y)], pcbnew.F_Cu)
    h['via'](b, n, px, y)
    h['track'](b, n, [(px, y), (tx, y)], pcbnew.B_Cu)
    h['via'](b, n, tx, y)
    h['track'](b, n, [(tx, y), (tx, ty)], pcbnew.F_Cu)

# opto terminal on the back edge, right of the RJ45; entries face the back edge
ot = h['place'](b, *OT_FP, 'J3', OT_VAL, OX + 60.0, OY + 5.4, rot=180, path=j3, sch_file=SCH,
                pad_nets=PN(OT_NETS), netmap=nets, fields=OT_F)
ot.Reference().SetVisible(False)
ra = h['place'](b, *R_FP, 'R1', R_VAL, OX + 57.5, OY + 13.5, rot=-90, path=r1, sch_file=SCH,
                pad_nets={'1': '/OPTO_12V', '2': '/EMIT1'}, netmap=nets, fields=R_F)
rb = h['place'](b, *R_FP, 'R2', R_VAL, OX + 65.0, OY + 13.5, rot=-90, path=r2, sch_file=SCH,
                pad_nets={'1': '/OPTO_12V', '2': '/EMIT2'}, netmap=nets, fields=R_F)
P = lambda fp, n: h['pad_xy'](fp, n)
v12, og = nets['/OPTO_12V'], nets['/OPTO_GND']
bus = OY + 8.6
inp, outp = P(ot, '6'), P(ot, '4')
# 12 V bus on B.Cu: IN+ -> OUT+ -> R1 and R2 (pad 1, top)
h['track'](b, v12, [inp, (inp[0], bus), (P(rb, '1')[0], bus), P(rb, '1')], pcbnew.B_Cu)
h['track'](b, v12, [(outp[0], bus), outp], pcbnew.B_Cu)
h['track'](b, v12, [(P(ra, '1')[0], bus), P(ra, '1')], pcbnew.B_Cu)
# opto return on F.Cu: IN- -> OUT- (kept off the switch GND)
gi, go = P(ot, '5'), P(ot, '3')
h['track'](b, og, [gi, (gi[0], OY + 10.4), (go[0], OY + 10.4), go], pcbnew.F_Cu)
# emitters: R bottom pad -> EMIT terminal, on F.Cu
for r, pad, net in ((ra, '2', '/EMIT1'), (rb, '1', '/EMIT2')):
    e = P(ot, pad); q = P(r, '2')
    h['track'](b, nets[net], [q, (e[0], q[1]), e], pcbnew.F_Cu)

# silkscreen (white on black mask; JLCPCB minimum 0.8 mm text)
T = h['text']
for pad, lab in OT_LABEL.items():
    x, y = P(ot, pad)
    T(b, lab, x, OY + 12.4, 0.8, bold=True)
T(b, 'OPTO 12 V · NEVER ON THE RJ45', OX + 41.5, OY + 13.8, 0.8)
T(b, 'R: BARE EMITTER', OX + 61.3, OY + 23.0, 0.8)
T(b, 'WIRE: OPTO BOARD', OX + 61.3, OY + 24.1, 0.8)
T(b, 'SWITCH BOARD', OX + 37.5, OY + 30.0, 1.2, bold=True)
T(b, '12 V SENSE · GND PIN 8', OX + 37.5, OY + 31.8, 0.8)
for k in range(1, 12):
    tx, ty = h['pad_xy'](tb, str(k))
    T(b, str(k) if k < 8 else 'G', tx, OY + D - 12.0, 1.0, bold=True)
# back side: name, licence and a small write-on box
BS = pcbnew.B_SilkS
T(b, 'vukery-hw · SWITCH BOARD · rev %s · MIT' % REV, OX + 30.0, OY + 2.6, 1.0, layer=BS)
h['rect'](b, OX + 12, OY + 27, OX + 63, OY + 36, layer=BS)
T(b, 'WRITE WHAT’S CONNECTED', OX + 37.5, OY + 26.0, 0.8, layer=BS)

h['pour'](b, nets['/GND'], W, D)
pcbnew.SaveBoard(os.path.join(HERE, NAME + '.kicad_pcb'), b)
print('wrote', NAME)
