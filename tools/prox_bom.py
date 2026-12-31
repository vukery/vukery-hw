"""BOM for a batch of proximity rollover switches, and only them (MIT).

Two boards, two lists:
  default  boards/proximity-rollover-switch/: SMT, factory-assembled at JLCPCB. Parts with an LCSC
           number in its JLC list are fitted by JLC; the rest are hand-fitted and bought here.
           Writes bom/prox-bom.csv (the hand-fitted parts) and bom/PROX.md.
  --tht    boards/proximity-rollover-switch-tht/: through-hole, every part hand-soldered.
           Writes bom/prox-tht-bom.csv (every part) and bom/PROX-THT.md.
The CSVs have combat-bom.csv's columns, so tools/parts.py bom can price them.
Run after tools/build.sh for the board:
  python3 tools/prox_bom.py [--tht] [boards]   (default 5, JLCPCB's minimum of a design)
"""
import argparse, csv, math, os
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'bom')
ap = argparse.ArgumentParser()
ap.add_argument('--tht', action='store_true', help='the through-hole board')
ap.add_argument('boards', nargs='?', type=int, default=5)
args = ap.parse_args()
N, THT = args.boards, args.tht
BOARD = 'proximity-rollover-switch' + ('-tht' if THT else '')
SRC = os.path.join(ROOT, 'boards', BOARD, 'out')
NAME = 'prox-tht' if THT else 'prox'
SIZE = '98 × 33 mm' if THT else '86 × 33 mm'

# LCSC numbers from the parts catalog (verify stock before ordering)
CAT = yaml.safe_load(open(os.path.join(ROOT, 'parts', 'catalog.yaml')))
def lcsc(mpn):
    for c in CAT.get(mpn, {}).get('candidates', []):
        if c.get('lcsc') and c.get('dropin') == 'yes':
            return c['lcsc']
    return '?'

# loose parts bought with the hand-fitted ones: MPN, value, per board, note
LOOSE = [
    ('XHP-2', 'JST XH 2-pin housing', 1, 'JST; the plug for J4 (SW, GND)'),
    ('SXH-001T-P0.6', 'JST XH crimp contact', 2, 'JST, 26-22 AWG; spares for bad crimps'),
]
# off the board: item, quantity for N boards, note
OFF_BOARD = [
    ('XT30 lead, male–female', N, '12 V chain: one from the 12 V supply to the first board, then one '
     'board to the next; 18–20 AWG, length to suit'),
    ('Hook-up wire, 22–24 AWG, 2 colours', 1, 'J4 to the switch board input and GND, length to suit'),
    ('#4 × ⅜" pan-head wood screw', 4 * N, '4 a board; no longer than ⅜" or it comes through ½" ply'),
]
if THT:
    OFF_BOARD += [
        ('USB-serial adapter (CH340, CP2102 or FTDI), 3.3 or 5 V', 1,
         'programs the AVR over UPDI and shows live readings; one for every board'),
        ('1 kΩ resistor and 4 jumper leads (female)', 1,
         'the UPDI lead: adapter TX through 1 kΩ to UPDI, adapter RX straight to UPDI (firmware/prox-tht/README.md)'),
    ]
else:
    OFF_BOARD += [('WCH-LinkE programmer and 4 jumper leads (female–male)', 1,
                   'flashing, commands and live readings (`python3 tools/prox_flash.py`); one for every board. '
                   'Hold the male ends in J5\'s holes, or solder a 4-pin 2.54 mm header in')]


def expand(refs):
    out = []
    for part in refs.split(','):
        if '-' in part:
            a, b = part.split('-')
            pre = a.rstrip('0123456789')
            out += ['%s%d' % (pre, n) for n in range(int(a[len(pre):]), int(b[len(pre):]) + 1)]
        else:
            out.append(part)
    return out


bom = list(csv.DictReader(open(os.path.join(SRC, BOARD + '-bom.csv'))))
jlc = {}
if not THT:
    for row in csv.DictReader(open(os.path.join(SRC, BOARD + '-jlc-bom.csv'))):
        for r in expand(row['Designator']):
            jlc[r] = row['LCSC Part #']

smt, hand = [], []
for row in bom:
    refs = expand(row['Refs'])
    (smt if refs and all(jlc.get(r) for r in refs) else hand).append(dict(row, refs=refs))
for mpn, value, per, note in LOOSE:
    hand.append(dict(MPN=mpn, Value=value, Footprint='', Refs='J4 plug', Note=note, refs=['J4'] * per))


def buy(row, need):
    """SMT board: +1 spare a part, rounded up to LCSC's packs of 5. Through-hole: resistors and
    capacitors in tens (pennies each), the rest +1 spare for every 5 (the vendors' minimums are
    applied when tools/parts.py prices the order)."""
    if not THT:
        return int(math.ceil((need + max(1, need // 5)) / 5.0)) * 5
    if row['Refs'][:1] in ('R', 'C') and row['Footprint'].split(':')[0] in ('Resistor_THT', 'Capacitor_THT'):
        return max(10, int(math.ceil((need + 2) / 10.0)) * 10)
    return need + max(1, int(math.ceil(need / 5.0)))


def strips(boards):
    """40-pin header strips for the 5-pin PROG header."""
    return max(1, int(math.ceil(boards * 5 / 40.0)))


with open(os.path.join(OUT, NAME + '-bom.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['MPN', 'Value', 'Footprint', 'Need', 'Buy', 'Used on', 'Note'])
    for row in hand:
        need = len(row['refs']) * N
        if row['MPN'].startswith('PREC040'):
            need = qty = strips(need)                                # counted in 40-pin strips
        else:
            qty = buy(row, need)
        w.writerow([row['MPN'], row['Value'], row['Footprint'].split(':')[-1], need, qty,
                    '%s %s' % (BOARD, row['Refs']), row['Note']])

title = 'Proximity rollover switches, %s, %d boards' % ('through-hole' if THT else 'SMT', N)
cmd = 'python3 tools/prox_bom.py %s%d' % ('--tht ' if THT else '', N)
md = ['# %s (generated: `%s`, do not edit by hand)' % (title, cmd), '',
      'Only what %d proximity rollover switches need, nothing for the main boards. The switch board they' % N,
      'plug into and the 12 V supply are not counted. Part numbers are examples: **verify** stock and',
      'price before ordering. Regenerate after any change to the board.', '']
if THT:
    md += ['## 1. Bare boards (no assembly)', '',
           '| Item | Order | Files |', '|---|---|---|',
           '| PCB, 2 layers, 1.6 mm, %s | %d (JLCPCB makes 5 of a design; OSH Park makes them in threes) | '
           '`boards/%s/out/%s-gerbers.zip` |' % (SIZE, N, BOARD, BOARD), '',
           '## 2. Parts, all hand-soldered: `bom/%s-bom.csv`' % NAME, '',
           'Every part is through-hole, on a 2.54 mm grid or wider. Buy = Need plus spares; resistors and',
           'capacitors in tens. Header pins come as 40-pin strips (5 pins a board).', '',
           '| Buy | Need | Part | MPN (example) | LCSC | Refs | Note |', '|---|---|---|---|---|---|---|']
else:
    md += ['## 1. JLCPCB: boards, assembled', '',
           '| Item | Order | Files |', '|---|---|---|',
           '| PCB, 2 layers, 1.6 mm, %s | %d | `boards/%s/out/%s-gerbers.zip` |' % (SIZE, N, BOARD, BOARD),
           '| Assembly, top side, all %d boards | %d | `out/%s-jlc-bom.csv` + `out/%s-jlc-cpl.csv` |' % (N, N, BOARD, BOARD), '',
           'JLC buys and fits these. Quantity is for %d boards; JLC adds its own attrition. Check part' % N,
           'rotations in JLC\'s preview (U1, U2 and the SOT parts especially).', 'Order Economic assembly: extended parts carry a fee each; basic and preferred extended parts do not.', '',
           '| Qty | Part | LCSC | Refs | Note |', '|---|---|---|---|---|']
    for row in smt:
        md.append('| %d | %s | %s | %s | %s |' % (len(row['refs']) * N, row['Value'], jlc[row['refs'][0]], row['Refs'], row['Note']))
    md += ['', 'The sensing coil is etched on the board: no part to buy.', '',
           '## 2. Hand-fitted (LCSC or DigiKey): `bom/%s-bom.csv`' % NAME, '',
           'Soldered after the boards arrive. Buy = Need plus spares, in LCSC\'s packs of 5.', '',
           '| Buy | Need | Part | MPN (example) | LCSC | Refs | Note |', '|---|---|---|---|---|---|---|']
for row in hand:
    need = len(row['refs']) * N
    if row['MPN'].startswith('PREC040'):
        md.append('| %d strip | %d pins | %s | %s | %s | %s | %s |' % (strips(need), need * 5, row['Value'], row['MPN'],
                                                                     lcsc(row['MPN']), row['Refs'], row['Note']))
        continue
    md.append('| %d | %d | %s | %s | %s | %s | %s |' % (buy(row, need), need, row['Value'], row['MPN'],
                                                       lcsc(row['MPN']), row['Refs'], row['Note']))
if THT:
    md += ['', 'The sensing coil is etched on the board, and its centre link (NT1) is two plated holes joined in',
           'copper: nothing to buy or fit for either.']
md += ['', '## 3. ' + ('Wiring, mounting and programming' if THT else 'Wiring and mounting'), '', '| Qty | Item | Note |', '|---|---|---|']
md += ['| %d | %s | %s |' % (q, item, note) for item, q, note in OFF_BOARD]
md += ['', 'Each board takes one switch-board input (SW to the input, GND to GND); the node\'s pull-up',
       'sets the current. 12 V draw is a few mA a board.', '']
open(os.path.join(OUT, NAME.upper() + '.md'), 'w').write('\n'.join(md))
print('wrote bom/%s-bom.csv and bom/%s.md: %d boards, %d JLC lines, %d hand-fitted'
      % (NAME, NAME.upper(), N, len(smt), len(hand)))
