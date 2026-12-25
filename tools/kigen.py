"""kigen: small helpers to generate vukery-hw KiCad projects from Python (MIT).

Run with KiCad's bundled Python (it has pcbnew):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3

Shared by every board, so they all get the same outline, holes, rules and silkscreen style
(D-068: node 75 × 75 mm, component boards 75 × 50 mm (D-075), one M3 hole pattern).
"""
import json, os, re, subprocess, uuid

KICAD = '/Applications/KiCad/KiCad.app/Contents'
SYMLIB = KICAD + '/SharedSupport/symbols/'
FPLIB = KICAD + '/SharedSupport/footprints/'
# the project's own footprints (lib/<name>.pretty), for parts KiCad's library lacks
LOCAL_FPLIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib')


def fplib_dir(lib):
    local = os.path.join(LOCAL_FPLIB, lib + '.pretty')
    return local if os.path.isdir(local) else FPLIB + lib + '.pretty'

MODELS3D = KICAD + '/SharedSupport/3dmodels/'
# stand-in models (tools/models3d.py), named after the footprint, for parts KiCad has no model for
STANDIN_DIR = os.path.join(LOCAL_FPLIB, 'vukery.3dshapes')
STANDIN_URI = '${KIPRJMOD}/../../lib/vukery.3dshapes/%s.wrl'   # boards/<board>/ to lib/


def use_standin_model(pcbnew, fp, name):
    """Point fp at its stand-in model when KiCad's own model file is missing or none is listed."""
    if not os.path.exists(os.path.join(STANDIN_DIR, name + '.wrl')):
        return
    models = list(fp.Models())
    def found(m):
        rel = m.m_Filename.split('}/', 1)[-1]
        base = os.path.splitext(os.path.join(MODELS3D, rel))[0]
        return any(os.path.exists(base + e) for e in ('.step', '.stp', '.wrl'))
    if models and any(found(m) for m in models):
        return
    fp.Models().clear()
    m = pcbnew.FP_3DMODEL()
    m.m_Filename = STANDIN_URI % name
    fp.Models().push_back(m)

# ---------------------------------------------------------------- shared mechanics (D-068)
HOLE_INSET = 4.0          # hole centres 4 mm in from each edge: 67 × 42 mm on a 75 × 50 board (D-075)
HOLE_FP = ('MountingHole', 'MountingHole_3.2mm_M3')   # NPTH, courtyard r = 3.5 mm (7 mm keep-out)
ORIGIN = (100.0, 100.0)   # board top-left in KiCad coordinates (mm); y grows toward the front edge

# JLCPCB 2-layer standard capabilities, with margin
FREEROUTING = os.path.expanduser('~/Applications/freerouting/freerouting-2.6.0.jar')

RULES = dict(clearance=0.2, track=0.3, via_d=0.6, via_drill=0.3, edge=0.4, min_track=0.15)


_rng = None


def seed(pcbnew, name):
    """Make every generated id repeatable (schematic and board), so a rebuild of an unchanged
    generator writes identical files and git shows only real changes."""
    global _rng
    import hashlib, random
    n = int(hashlib.sha256(name.encode()).hexdigest()[:8], 16)
    _rng = random.Random(n)
    pcbnew.KIID.SeedGenerator(n)


def uid():
    if _rng is None:
        return str(uuid.uuid4())
    return str(uuid.UUID(int=_rng.getrandbits(128), version=4))


# ---------------------------------------------------------------- schematic
def _skip_strings_block(text, start):
    """Return the balanced (...) block starting at index start, skipping strings."""
    depth, i, n = 0, start, len(text)
    while i < n:
        c = text[i]
        if c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == '\\' else 1
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1
    raise ValueError('unbalanced')


def lib_symbol(lib, name):
    """The library symbol `name` from `lib`, renamed to lib:name for a schematic's lib_symbols,
    plus its pins as {number: (x, y, angle, unit)} in symbol coordinates (y up). Unit 0 means
    the pin belongs to every unit (single-unit symbols put their pins in unit 1 or 0)."""
    text = open(SYMLIB + lib + '.kicad_sym').read()
    i = text.index('\t(symbol "%s"\n' % name) + 1
    blk = _skip_strings_block(text, i)
    if '(extends' in blk:
        raise ValueError('extends not supported: ' + name)
    blk = blk.replace('(symbol "%s"' % name, '(symbol "%s:%s"' % (lib, name), 1)
    pins = {}
    for m in re.finditer(r'\(symbol "%s_(\d+)_\d+"' % re.escape(name), blk):
        unit = int(m.group(1))
        sub = _skip_strings_block(blk, m.start())
        for q in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?\(number "([^"]+)"', sub, re.S):
            pins[q.group(4)] = (float(q.group(1)), float(q.group(2)), int(q.group(3)), unit)
    return blk, pins


def nc_net(lib, name, ref, num):
    """The net name KiCad gives an unconnected pin, so board pads match the schematic:
    unconnected-(REF[unit letter]-PINNAME-PadN), or unconnected-(REF-PadN) for an unnamed pin."""
    blk, pins = lib_symbol(lib, name)
    names = {m.group(2): m.group(1) for m in re.finditer(r'\(name "([^"]*)".*?\(number "([^"]+)"', blk, re.S)}
    units = {p[3] for p in pins.values()}
    letter = chr(ord('A') + pins[num][3] - 1) if len(units - {0}) > 1 else ''
    pin = names.get(num, '')
    mid = '' if pin in ('', '~') else '-' + pin.replace('/', '{slash}')   # KiCad escapes / in net names
    return 'unconnected-(%s%s%s-Pad%s)' % (ref, letter, mid, num)


class Schematic:
    def __init__(self, project, title, rev, comment=''):
        self.project, self.title, self.rev, self.comment = project, title, rev, comment
        self.root = uid()
        self.libs, self.items = {}, []

    def symbol(self, lib, name, ref, value, footprint, x, y, fields=None, label_pins=None, in_bom=True,
               on_board=True, nc_pins=(), units=None, dnp=False):
        """Place a symbol; label_pins maps pin number -> net label placed on that pin.
        units: {unit: (x, y)} for a multi-unit symbol (every unit is placed); default unit 1 at x, y.
        Returns the uuid of the first unit placed (the PCB footprint's path)."""
        key = lib + ':' + name
        if key not in self.libs:
            self.libs[key] = lib_symbol(lib, name)
        blk, pins = self.libs[key]
        g = 1.27  # snap to the 50 mil connection grid
        first = None
        for unit, (ux, uy) in sorted((units or {1: (x, y)}).items()):
            ux, uy = round(ux / g) * g, round(uy / g) * g
            u = uid()
            first = first or u
            mine = {n: p for n, p in pins.items() if p[3] in (0, unit) or (units is None)}
            props = [('Reference', ref, False, (ux, uy - 16)), ('Value', value, False, (ux, uy + 16)),
                     ('Footprint', footprint, True, (ux, uy)), ('Datasheet', '~', True, (ux, uy))]
            for k, v in (fields or {}).items():
                props.append((k, v, True, (ux, uy)))
            s = ['(symbol (lib_id "%s") (at %.2f %.2f 0) (unit %d) (exclude_from_sim no) (in_bom %s) '
                 '(on_board %s) (dnp %s) (uuid "%s")' % (key, ux, uy, unit, 'yes' if in_bom else 'no',
                                                         'yes' if on_board else 'no', 'yes' if dnp else 'no', u)]
            for k, v, hide, (px, py) in props:
                s.append('  (property "%s" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27))%s))'
                         % (k, v, px, py, ' (hide yes)' if hide else ''))
            for num in mine:
                s.append('  (pin "%s" (uuid "%s"))' % (num, uid()))
            s.append('  (instances (project "%s" (path "/%s" (reference "%s") (unit %d))))' % (self.project, self.root, ref, unit))
            s.append(')')
            self.items.append('\n'.join(s))
            for num, net in (label_pins or {}).items():
                if num not in mine:
                    continue
                px, py, ang, _ = pins[num]
                lx, ly = ux + px, uy - py
                # the label points away from the symbol body
                la = {0: 180, 180: 0, 90: 270, 270: 90}[ang]
                just = 'right' if la == 180 else 'left'
                self.items.append('(label "%s" (at %.2f %.2f %d) (fields_autoplaced yes) '
                                  '(effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'
                                  % (net, lx, ly, la, just, uid()))
            for num in nc_pins:
                if num not in mine:
                    continue
                px, py, _, _ = pins[num]
                self.items.append('(no_connect (at %.2f %.2f) (uuid "%s"))' % (ux + px, uy - py, uid()))
        return first

    def power_flag(self, net, x, y, n):
        """A PWR_FLAG on `net`, so ERC knows the net is driven (it comes in on a connector)."""
        return self.symbol('power', 'PWR_FLAG', '#FLG%02d' % n, 'PWR_FLAG', '', x, y,
                           label_pins={'1': net}, in_bom=False, on_board=False)

    def text(self, t, x, y, size=1.27):
        self.items.append('(text "%s" (exclude_from_sim no) (at %.2f %.2f 0) (effects (font (size %.2f %.2f)) (justify left bottom)) (uuid "%s"))'
                          % (t.replace('"', '\\"'), x, y, size, size, uid()))

    def save(self, path):
        out = ['(kicad_sch (version 20250114) (generator "kigen") (generator_version "10.0")',
               '(uuid "%s")' % self.root, '(paper "A4")',
               '(title_block (title "%s") (rev "%s") (company "vukery-hw · MIT licence") (comment 1 "%s"))'
               % (self.title, self.rev, self.comment),
               '(lib_symbols']
        out += [blk for blk, _ in self.libs.values()]
        out.append(')')
        out += self.items
        out.append('(sheet_instances (path "/" (page "1")))')
        out.append('(embedded_fonts no)')
        out.append(')')
        open(path, 'w').write('\n'.join(out) + '\n')


# ---------------------------------------------------------------- project file
def lib_tables(folder, sym_libs, fp_libs):
    """Project library tables pointing at KiCad's bundled libraries, so kicad-cli and other
    machines resolve them without a global setup."""
    open(os.path.join(folder, 'sym-lib-table'), 'w').write('(sym_lib_table (version 7)\n' + ''.join(
        '  (lib (name "%s") (type "KiCad") (uri "${KICAD10_SYMBOL_DIR}/%s.kicad_sym") (options "") (descr ""))\n' % (l, l)
        for l in sym_libs) + ')\n')
    def uri(l):
        if os.path.isdir(os.path.join(LOCAL_FPLIB, l + '.pretty')):
            return '${KIPRJMOD}/../../lib/%s.pretty' % l
        return '${KICAD10_FOOTPRINT_DIR}/%s.pretty' % l
    open(os.path.join(folder, 'fp-lib-table'), 'w').write('(fp_lib_table (version 7)\n' + ''.join(
        '  (lib (name "%s") (type "KiCad") (uri "%s") (options "") (descr ""))\n' % (l, uri(l))
        for l in fp_libs) + ')\n')


def project_file(path, name):
    pro = {
        "board": {"design_settings": {
            "defaults": {"silk_text_size_h": 1.0, "silk_text_size_v": 1.0, "silk_text_thickness": 0.15,
                         "silk_line_width": 0.15},
            "rules": {"min_clearance": RULES['clearance'], "min_track_width": RULES['min_track'],
                      "min_via_diameter": 0.5, "min_through_hole_diameter": 0.3,
                      "min_hole_to_hole": 0.5, "min_copper_edge_clearance": RULES['edge'],
                      "min_silk_clearance": 0.0, "min_text_height": 0.8, "min_text_thickness": 0.15}}},
        "net_settings": {"classes": [{
            "name": "Default", "clearance": RULES['clearance'], "track_width": RULES['track'],
            "via_diameter": RULES['via_d'], "via_drill": RULES['via_drill'],
            "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "wire_width": 6, "bus_width": 12,
            "line_style": 0, "priority": 2147483647,
            "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)"}],
            "meta": {"version": 4}},
        "meta": {"filename": name + ".kicad_pro", "version": 3},
    }
    json.dump(pro, open(path, 'w'), indent=2)


# ---------------------------------------------------------------- board
def board_helpers(pcbnew):
    """Return helper functions bound to the pcbnew module."""
    mm = pcbnew.FromMM

    def V(x, y):
        return pcbnew.VECTOR2I(mm(x), mm(y))

    def new_board(w, d, sch_name):
        b = pcbnew.BOARD()
        ds = b.GetDesignSettings()
        ds.SetCopperLayerCount(2)
        # the same rules as the project file, so the autorouter's DSN carries them too
        ds.m_CopperEdgeClearance = mm(RULES['edge'] + 0.1)   # a little margin for the router
        ds.m_MinClearance = mm(RULES['clearance'])
        ds.m_TrackMinWidth = mm(RULES['min_track'])
        ox, oy = ORIGIN
        r = 1.0  # corner radius
        def seg(a, c):
            s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
            s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetWidth(mm(0.1)); b.Add(s)
        def arc(c, st, ang):
            s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
            s.SetCenter(V(*c)); s.SetStart(V(*st)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True)
            s.SetWidth(mm(0.1)); b.Add(s)
        x0, y0, x1, y1 = ox, oy, ox + w, oy + d
        seg((x0 + r, y0), (x1 - r, y0)); seg((x1, y0 + r), (x1, y1 - r))
        seg((x1 - r, y1), (x0 + r, y1)); seg((x0, y1 - r), (x0, y0 + r))
        arc((x1 - r, y0 + r), (x1 - r, y0), 90); arc((x1 - r, y1 - r), (x1, y1 - r), 90)
        arc((x0 + r, y1 - r), (x0 + r, y1), 90); arc((x0 + r, y0 + r), (x0, y0 + r), 90)
        return b

    def nets(b, names):
        out = {}
        for n in names:
            ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); out[n] = ni
        return out

    def place(b, lib, name, ref, value, x, y, rot=0, path=None, sch_file=None, pad_nets=None, netmap=None, fields=None):
        fp = pcbnew.FootprintLoad(fplib_dir(lib), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        use_standin_model(pcbnew, fp, name)
        fp.SetReference(ref); fp.SetValue(value)
        for k, v in (fields or {}).items():
            fp.SetField(k, v)
            fp.GetField(k).SetVisible(False)
        b.Add(fp)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(V(x, y))
        if path:
            fp.SetPath(pcbnew.KIID_PATH('/' + path))
            if sch_file:
                fp.SetSheetfile(sch_file); fp.SetSheetname('')
        for p in fp.Pads():
            if pad_nets and p.GetNumber() in pad_nets:
                p.SetNet(netmap[pad_nets[p.GetNumber()]])
        return fp

    def holes(b, w, d, sch_paths=None, sch_file=None):
        ox, oy = ORIGIN
        pts = [(ox + HOLE_INSET, oy + HOLE_INSET), (ox + w - HOLE_INSET, oy + HOLE_INSET),
               (ox + HOLE_INSET, oy + d - HOLE_INSET), (ox + w - HOLE_INSET, oy + d - HOLE_INSET)]
        for i, (x, y) in enumerate(pts):
            fp = place(b, *HOLE_FP, 'H%d' % (i + 1), 'M3', x, y,
                       path=(sch_paths[i] if sch_paths else None), sch_file=sch_file)
            fp.Reference().SetVisible(False)
        return pts

    def pad_xy(fp, num):
        for p in fp.Pads():
            if p.GetNumber() == num:
                q = p.GetPosition(); return pcbnew.ToMM(q.x), pcbnew.ToMM(q.y)
        raise KeyError(num)

    def track(b, net, pts, layer, width=RULES['track'], locked=False):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(mm(width))
            t.SetLayer(layer); t.SetNet(net); t.SetLocked(locked); b.Add(t)

    def via(b, net, x, y):
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(mm(RULES['via_drill']))
        v.SetWidth(mm(RULES['via_d'])); v.SetNet(net); b.Add(v)

    def text(b, t, x, y, size=1.0, layer=None, bold=False, just='center', thick=None):
        tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetLayer(pcbnew.F_SilkS if layer is None else layer)
        tx.SetTextSize(V(size, size)); tx.SetTextThickness(mm(thick or max(0.15, size * (0.2 if bold else 0.15))))
        tx.SetPosition(V(x, y))
        if layer == pcbnew.B_SilkS:
            tx.SetMirrored(True)
        tx.SetHorizJustify({'left': pcbnew.GR_TEXT_H_ALIGN_LEFT, 'right': pcbnew.GR_TEXT_H_ALIGN_RIGHT}.get(just, pcbnew.GR_TEXT_H_ALIGN_CENTER))
        b.Add(tx); return tx

    def rect(b, x0, y0, x1, y1, layer=None, width=0.15, fill=False):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetLayer(pcbnew.F_SilkS if layer is None else layer)
        s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); s.SetWidth(mm(width)); s.SetFilled(fill); b.Add(s)

    def pour(b, net, w, d, layers=(None, None), inset=0.0):
        ox, oy = ORIGIN
        zs = []
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net)
            ol = z.Outline(); ol.NewOutline()
            for x, y in [(ox + inset, oy + inset), (ox + w - inset, oy + inset), (ox + w - inset, oy + d - inset), (ox + inset, oy + d - inset)]:
                ol.Append(mm(x), mm(y))
            z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            b.Add(z); zs.append(z)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        return zs

    def edge_keepout(b, w, d, inset=0.65):
        """A ring just inside the board edge where tracks and vias are not allowed: the autorouter
        honours keepouts, but not the board's edge clearance."""
        ox, oy = ORIGIN
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True)
        z.SetLayerSet(pcbnew.LSET.AllCuMask())
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        ol = z.Outline(); ol.NewOutline()
        for x, y in [(ox, oy), (ox + w, oy), (ox + w, oy + d), (ox, oy + d)]:
            ol.Append(mm(x), mm(y))
        ol.NewHole()
        for x, y in [(ox + inset, oy + inset), (ox + inset, oy + d - inset), (ox + w - inset, oy + d - inset), (ox + w - inset, oy + inset)]:
            ol.Append(mm(x), mm(y), -1, 0)
        b.Add(z)

    return dict(V=V, new_board=new_board, edge_keepout=edge_keepout, nets=nets, place=place, holes=holes, pad_xy=pad_xy,
                track=track, via=via, text=text, rect=rect, pour=pour)


# ---------------------------------------------------------------- autorouting
def autoroute(pcbnew, board, folder, name, passes=40, timeout=3600, dsn_fix=None):
    """Route every unrouted connection with Freerouting (headless), keeping existing tracks.
    Hand-routed tracks should be locked first: they export as protected wiring.
    dsn_fix, if given, rewrites the DSN text before routing (e.g. to keep a net class on one layer).
    Writes <folder>/out/route/<name>.dsn and .ses (kept for inspection)."""
    rd = os.path.join(folder, 'out', 'route')
    os.makedirs(rd, exist_ok=True)
    dsn, ses = os.path.join(rd, name + '.dsn'), os.path.join(rd, name + '.ses')
    if not pcbnew.ExportSpecctraDSN(board, dsn):
        raise RuntimeError('DSN export failed')
    if dsn_fix:
        text = dsn_fix(open(dsn).read())
        open(dsn, 'w').write(text)
    # an unchanged board (same DSN) reuses the last session: routing can take many minutes
    import hashlib
    digest = hashlib.sha256(open(dsn, 'rb').read()).hexdigest()
    stamp = os.path.join(rd, name + '.dsn.sha256')
    if os.path.exists(ses) and os.path.exists(stamp) and open(stamp).read() == digest:
        if not pcbnew.ImportSpecctraSES(board, ses):
            raise RuntimeError('SES import failed')
        _fix_necks(pcbnew, board)
        return
    for f in (ses, stamp):
        if os.path.exists(f):
            os.remove(f)
    with open(os.path.join(rd, 'freerouting.log'), 'w') as log:   # written as it runs
        subprocess.run(['java', '-jar', FREEROUTING, '-de', dsn, '-do', ses, '-mp', str(passes),
                        '--gui.enabled=false'], stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
    if not os.path.exists(ses):
        raise RuntimeError('Freerouting wrote no session; see out/route/freerouting.log')
    if not pcbnew.ImportSpecctraSES(board, ses):
        raise RuntimeError('SES import failed')
    open(stamp, 'w').write(digest)
    _fix_necks(pcbnew, board)


def _fix_necks(pcbnew, board):
    """Freerouting sometimes necks a track below the minimum where it enters a pad: widen those."""
    lo = pcbnew.FromMM(RULES['min_track'])
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_TRACK' and t.GetWidth() < lo:
            t.SetWidth(lo)
    # two vias of one net almost on top of each other (a router artefact): keep the first, and
    # join the second's position to it on both layers so every track stays connected
    gap = pcbnew.FromMM(0.5)
    vias = [t for t in board.GetTracks() if t.GetClass() == 'PCB_VIA']
    gone = set()
    for i, a in enumerate(vias):
        if id(a) in gone:
            continue
        for c in vias[i + 1:]:
            if id(c) in gone or a.GetNetCode() != c.GetNetCode():
                continue
            d = (a.GetPosition() - c.GetPosition()).EuclideanNorm()
            if d - (a.GetDrillValue() + c.GetDrillValue()) / 2 < gap:
                for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                    t = pcbnew.PCB_TRACK(board); t.SetStart(a.GetPosition()); t.SetEnd(c.GetPosition())
                    t.SetWidth(max(lo, pcbnew.FromMM(RULES['track']))); t.SetLayer(layer); t.SetNet(a.GetNet())
                    board.Add(t)
                board.Remove(c); gone.add(id(c))
