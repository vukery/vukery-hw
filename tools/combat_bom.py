"""Roll the per-board parts lists up into a short-run BOM for COMBAT (MIT).

Reads boards/<board>/out/<board>-bom.csv (made by tools/build.sh), multiplies by how many of
each board COMBAT needs, adds spares and writes bom/:
  combat-bom.csv   one line per part, with the quantity to buy
  COMBAT.md        the same as a readable list, plus boards not designed yet and off-board items
Run after tools/build.sh for every board:  python3 tools/combat_bom.py
"""
import csv, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'bom')

# boards for COMBAT: build = for the machine, spare = extra built boards,
# pcbs = bare boards to order (JLCPCB's minimum is 5 of a design)
BOARDS = {
    'switch-board': dict(build=6, spare=1, pcbs=10),
    'rgb-board': dict(build=1, spare=1, pcbs=5),
    'driver-board': dict(build=4, spare=1, pcbs=5),
    'node-board': dict(build=2, spare=1, pcbs=5),
}
# designed but left out of this order for now (user, 2026-12-24): the power filter boards. Their
# parts, fuses and leads are not counted; move a board back into BOARDS to include it again.
DEFERRED = {
    'core-power-board': dict(build=1, spare=0, pcbs=5),
    'rails-board': dict(build=1, spare=0, pcbs=5),
}
# fitted on only some boards: ref -> how many boards get it (default: every board)
PARTIAL = {
    ('switch-board', 'J3'): 1,      # opto terminals: only where optos are wired (verify COMBAT's optos)
    ('switch-board', 'R1'): 1, ('switch-board', 'R2'): 1,
}
PENDING = []
# parts a board's BOM lists once per position but that come in more than one piece
PIECES = {'01110501Z': (2, '5x20 fuse clip (2 per fuse)')}
# the 5x20 glass fuses themselves (D-017: slow-blow, 250 V; the 48 V positions need a stated DC
# rating): where, board, fuses per board, value
FUSES = [
    ('driver-board F1', 'driver-board', 1, 'TBD: per the coils on that driver'),
    ('core-power-board F1 (COIL IN)', 'core-power-board', 1, 'TBD: per the 48 V supply and coil load'),
    ('core-power-board F2, F3 (coil OUT 1, 2)', 'core-power-board', 2, 'TBD: per the drivers on each output'),
    ('core-power-board F4 (LOGIC IN)', 'core-power-board', 1, 'TBD: per the 48 -> 12 V module input'),
    ('core-power-board F5 (RAILS 12 V)', 'core-power-board', 1, '<= 10 A, per the rails load'),
    ('rails-board F1 (48 V IN)', 'rails-board', 1, '3.15 A'),
    ('rails-board F2 (12 V OUT)', 'rails-board', 1, '<= 5 A, per the driver board on it'),
]
OFF_BOARD = [
    ('ESP32-S3 DevKitC-1 N16R8', 3, '2 nodes + 1 spare; sockets 25.4 mm apart (measure)'),
    ('Jumper shunt, 2.54 mm', 6, 'HEAD and END jumpers on the nodes'),
    ('XT30 lead, male–female (12 V to nodes)', 2, '12 V to each node, 18–20 AWG'),
    ('48 → 12 V DC-DC module', 1, 'only if the machine has no 12 V supply: >= 60 W, 48 V in (e.g. Mean Well DDR-60G-12)'),
    ('XT60 lead, male–female (12 V to the rails board)', 1, 'core power board RAILS to rails board 12 V IN, 14 AWG', 'rails-board'),
    ('Nylon M3 screw, nut and washers', 1, 'clamps the rails board 24 V toroid through its centre hole', 'rails-board'),
    ('Snap-in can clamp or tie', 2, 'the 35 × 52 mm coil-bank cans: a cable tie through the board or a clamp', 'core-power-board'),
    ('Patch cable, blue (switch)', 6, 'Cat5e/6, straight, length to suit'),
    ('Patch cable, red (driver)', 4, 'Cat5e/6, straight'),
    ('Patch cable, purple (RGB)', 1, 'Cat5e/6, straight'),
    ('Patch cable, white (chain)', 1, 'Cat5e/6, straight; node to node'),
    ('XT30 lead, male–female', 1, '5 V to the RGB board, 16–18 AWG'),
    ('XT60 lead, male–female', 4, 'coil power to the driver boards, 14–16 AWG'),
]


def expand(refs):
    """'R5,R7-R10' -> ['R5', 'R7', 'R8', 'R9', 'R10']"""
    out = []
    for part in refs.split(','):
        if '-' in part:
            a, b = part.split('-')
            pre = a.rstrip('0123456789')
            out += ['%s%d' % (pre, n) for n in range(int(a[len(pre):]), int(b[len(pre):]) + 1)]
        else:
            out.append(part)
    return out


def cheap(ref, footprint):
    """Pennies each: plain resistors, ceramic caps and small electrolytics. Not PTCs (RT), NTCs or
    the big electrolytics, which cost dollars each."""
    if ref.startswith(('RT', 'RV', 'RN', 'CN')):
        return False
    if ref[0] == 'R':
        return footprint.startswith(('R_Axial', 'R_Array'))
    if ref[0] == 'C':
        return footprint.startswith('C_Disc') or footprint.startswith(('CP_Radial_D5.0', 'CP_Radial_D6.3'))
    return False


def buy(need, ref, footprint=''):
    """Quantity to order: cheap passives in tens with spares, everything else +10% (at least +1)."""
    if ref == 'strip':
        return int(math.ceil(need * 3 / 40.0))          # 3-pin headers cut from 40-pin strips
    if cheap(ref, footprint):
        return max(10, int(math.ceil((need + 5) / 10.0)) * 10)
    return need + max(1, int(math.ceil(need * 0.1)))


lines = {}
for board, n in BOARDS.items():
    path = os.path.join(ROOT, 'boards', board, 'out', board + '-bom.csv')
    for row in csv.DictReader(open(path)):
        refs = expand(row['Refs'])
        boards = n['build'] + n['spare']
        need = sum(min(PARTIAL.get((board, r), boards), boards) for r in refs)
        key = row['MPN'] or row['Value']
        ln = lines.setdefault(key, dict(mpn=row['MPN'], value=row['Value'], footprint=row['Footprint'].split(':')[-1],
                                        note=row['Note'], need=0, where=[], ref=refs[0]))
        ln['need'] += need
        if row['Note'] and row['Note'] not in ln['note']:
            ln['note'] += '; %s: %s' % (board, row['Note'])
        if len(row['Value']) < len(ln['value']):
            ln['value'] = row['Value']                   # the plainest name when boards share a part
        if row['MPN'].startswith('PREC040'):
            ln['ref'] = 'strip'
        ln['where'].append('%s %s' % (board, row['Refs']))

for key, (k, name) in PIECES.items():
    if key in lines:
        lines[key]['need'] *= k
        lines[key]['value'] = name
rows = sorted(lines.values(), key=lambda l: (l['ref'][0], l['value']))
for l in rows:
    if l['ref'] == 'strip':
        l['note'] += ' (Buy = 40-pin strips)'
with open(os.path.join(OUT, 'combat-bom.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['MPN', 'Value', 'Footprint', 'Need', 'Buy', 'Used on', 'Note'])
    for l in rows:
        w.writerow([l['mpn'], l['value'], l['footprint'], l['need'], buy(l['need'], l['ref'], l['footprint']), '; '.join(l['where']), l['note']])

md = ['# COMBAT short-run BOM (generated: `python3 tools/combat_bom.py`, do not edit by hand)', '',
      'Through-hole, hand-soldered. Board counts: 2 nodes, 4 drivers, 6 switch, 1 RGB. MPNs are',
      'examples: **verify** stock and price before ordering. Regenerate after any board changes.', '',
      '## Bare boards (JLCPCB, 2 layers, 1.6 mm, black mask, white silk, no assembly)', '',
      '| Board | For COMBAT | Spare | Order | Fab files |', '|---|---|---|---|---|']
for board, n in BOARDS.items():
    md.append('| %s | %d | %d | %d | `production/%s/` once released |' % (board, n['build'], n['spare'], n['pcbs'], board))
if DEFERRED:
    md += ['', 'Left out for now (designed, not in this order): ' + ', '.join(DEFERRED) +
           '. Their parts, fuses and leads are not counted.']
md += ['', '## Parts for the boards above', '', '| Buy | Need | Part | MPN (example) | Used on | Note |', '|---|---|---|---|---|---|']
for l in rows:
    md.append('| %d | %d | %s | %s | %s | %s |' % (buy(l['need'], l['ref'], l['footprint']), l['need'], l['value'], l['mpn'], '; '.join(l['where']), l['note']))
if PENDING:
    md += ['', '## Not designed yet (added here as each board is generated)', '', '| Board | For COMBAT | Main parts |', '|---|---|---|']
    md += ['| %s | %d | %s |' % p for p in PENDING]
md += ['', '## Fuses (5×20 mm glass, slow-blow, D-017)', '',
       'One line per fuse position. Values marked TBD are chosen per machine; the 48 V positions need a fuse with a',
       'stated DC rating. Buy includes a spare of each.', '',
       '| Buy | Need | Where | Value |', '|---|---|---|---|']
for where, board, per, value in FUSES:
    if board not in BOARDS:
        continue
    nb = BOARDS[board]['build'] + BOARDS[board]['spare']
    md.append('| %d | %d | %s | %s |' % (per * nb + max(1, per), per * nb, where, value))
md += ['', '## Off-board', '', '| Item | Qty | Note |', '|---|---|---|']
md += ['| %s | %d | %s |' % o[:3] for o in OFF_BOARD if len(o) < 4 or o[3] in BOARDS]
md += ['', 'Partly fitted: the switch board\'s opto terminal J3 and R1/R2 are counted on 1 board only (verify',
       'whether COMBAT has optos). The RGB board\'s strip pigtails must mate with COMBAT\'s existing chain plugs',
       '(**verify** they are JST-SM 3-pin).', '']
open(os.path.join(OUT, 'COMBAT.md'), 'w').write('\n'.join(md))
print('wrote bom/combat-bom.csv and bom/COMBAT.md:', len(rows), 'parts')
