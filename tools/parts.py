#!/usr/bin/env python3
"""Parts catalog, price history and per-vendor BOMs (MIT).

Files (all plain YAML, tracked in git):
  parts/catalog.yaml           every part the boards use, with its drop-in candidates
  parts/vendors.yaml           shipping and duty estimates per vendor (edit by hand)
  parts/prices/YYYY-MM-DD.yaml one snapshot per fetch day: stock, price breaks, MOQ, multiple

Commands:
  seed                 add a catalog entry for every board BOM line not in the catalog yet
  discover KEY [-n N]  search the vendors for alternatives to one entry (prints; nothing is saved)
  fetch [KEY ...]      price every candidate (or only KEY's) at LCSC and DigiKey into today's snapshot
  bom [CSV] [--name N] cost an order (default bom/combat-bom.csv) three ways: all LCSC, all DigiKey,
                       cheapest per line; writes bom/N-*.csv upload files and bom/N-PRICES.md
  history KEY          price and stock of KEY's candidates across every snapshot

LCSC needs no key. DigiKey needs a free Product Information API app (developer.digikey.com):
put DIGIKEY_CLIENT_ID=... and DIGIKEY_CLIENT_SECRET=... in ~/.config/vukery-hw/digikey.env (or the
environment); without them DigiKey is skipped.
Only part numbers and keywords are sent to the vendors.
"""
import argparse, csv, datetime, glob, json, math, os, sys, time
import requests, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(ROOT, 'parts')
CATALOG = os.path.join(PARTS, 'catalog.yaml')
VENDORS = os.path.join(PARTS, 'vendors.yaml')
PRICES = os.path.join(PARTS, 'prices')
UA = {'User-Agent': 'Mozilla/5.0 (parts-price-check)'}
VENDOR_NAMES = ('lcsc', 'digikey')


# ---------------------------------------------------------------- files

def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return yaml.safe_load(f) or default


def save(path, data, header=''):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(header)
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True, width=110)


def today():
    return datetime.date.today().isoformat()


def snapshots():
    """{date: snapshot}, oldest first."""
    out = {}
    for p in sorted(glob.glob(os.path.join(PRICES, '*.yaml'))):
        out[os.path.basename(p)[:-5]] = load(p, {})
    return out


def latest_prices():
    """Newest record per vendor and part number across all snapshots."""
    best = {v: {} for v in VENDOR_NAMES}
    for date, snap in snapshots().items():
        for v in VENDOR_NAMES:
            for pn, rec in (snap.get(v) or {}).items():
                best[v][pn] = dict(rec, date=date)
    return best


# ---------------------------------------------------------------- LCSC (no key)

def lcsc_detail(code):
    r = requests.get('https://wmsc.lcsc.com/ftps/wm/product/detail', params={'productCode': code},
                     headers=UA, timeout=25)
    res = (r.json() or {}).get('result')
    if not res:
        return None
    return dict(
        mpn=res.get('productModel'), mfr=res.get('brandNameEn'), package=res.get('encapStandard'),
        desc=res.get('productIntroEn') or res.get('productDescEn'),
        stock=int(res.get('stockNumber') or 0), moq=int(res.get('minBuyNumber') or 1),
        mult=int(res.get('split') or res.get('minBuyNumber') or 1),
        packing=res.get('productArrange'), status=res.get('productCycle') or 'unknown',
        breaks=[[int(p['ladder']), float(p['usdPrice'])] for p in res.get('productPriceList') or []],
        url='https://www.lcsc.com/product-detail/%s.html' % code)


def lcsc_search(keyword, n=20):
    """JLCPCB's parts search (LCSC numbers, with stock and prices)."""
    r = requests.post('https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList',
                      json={'keyword': keyword, 'currentPage': 1, 'pageSize': n}, headers=UA, timeout=25)
    lst = (((r.json() or {}).get('data') or {}).get('componentPageInfo') or {}).get('list') or []
    out = []
    for c in lst:
        prices = c.get('componentPrices') or []
        out.append(dict(lcsc=c.get('componentCode'), mpn=c.get('componentModelEn'), mfr=c.get('componentBrandEn'),
                        package=c.get('componentSpecificationEn'), stock=int(c.get('stockCount') or 0),
                        desc=c.get('describe'), price=prices[0]['productPrice'] if prices else None))
    return out


def norm(s):
    return ''.join(ch for ch in (s or '').upper() if ch.isalnum())


def lcsc_find(mpn):
    """LCSC number for an exact MPN, or None."""
    for c in lcsc_search(mpn, 30):
        if norm(c['mpn']) == norm(mpn) or norm(c['mpn']).startswith(norm(mpn)) and len(norm(c['mpn'])) <= len(norm(mpn)) + 2:
            return c['lcsc']
    return None


# ---------------------------------------------------------------- DigiKey (free API key)

class DigiKey:
    API = 'https://api.digikey.com'

    KEYFILE = os.path.expanduser('~/.config/vukery-hw/digikey.env')   # outside the repo, never committed

    def __init__(self):
        env = dict(os.environ)
        if os.path.exists(self.KEYFILE):
            for line in open(self.KEYFILE):
                if '=' in line and not line.lstrip().startswith('#'):
                    k, v = line.split('=', 1)
                    env.setdefault(k.strip().replace('export ', ''), v.strip().strip('"\''))
        self.id, self.secret = env.get('DIGIKEY_CLIENT_ID'), env.get('DIGIKEY_CLIENT_SECRET')
        self.token = None

    @property
    def ok(self):
        return bool(self.id and self.secret)

    def headers(self):
        if not self.token:
            r = requests.post(self.API + '/v1/oauth2/token', timeout=25, data=dict(
                client_id=self.id, client_secret=self.secret, grant_type='client_credentials'))
            r.raise_for_status()
            self.token = r.json()['access_token']
        return {'X-DIGIKEY-Client-Id': self.id, 'Authorization': 'Bearer ' + self.token,
                'X-DIGIKEY-Locale-Site': 'US', 'X-DIGIKEY-Locale-Language': 'en', 'X-DIGIKEY-Locale-Currency': 'USD'}

    @staticmethod
    def _variation(product, want=None):
        vs = product.get('ProductVariations') or []
        if want:
            for v in vs:
                if v.get('DigiKeyProductNumber') == want:
                    return v
        order = ('Cut Tape', 'Bulk', 'Tube', 'Tray', 'Bag', 'Box')   # loose quantities before reels
        vs = sorted(vs, key=lambda v: next((i for i, o in enumerate(order) if o in ((v.get('PackageType') or {}).get('Name') or '')), 9))
        return vs[0] if vs else None

    def detail(self, pn):
        r = requests.get(self.API + '/products/v4/search/%s/productdetails' % requests.utils.quote(pn, safe=''),
                         headers=self.headers(), timeout=25)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        p = r.json().get('Product') or {}
        v = self._variation(p, pn)
        if not v:
            return None
        return dict(
            pn=v.get('DigiKeyProductNumber'), mpn=p.get('ManufacturerProductNumber'),
            mfr=(p.get('Manufacturer') or {}).get('Name'), desc=(p.get('Description') or {}).get('ProductDescription'),
            stock=int(v.get('QuantityAvailableforPackageType') or p.get('QuantityAvailable') or 0),
            moq=int(v.get('MinimumOrderQuantity') or 1), mult=1,
            packing=(v.get('PackageType') or {}).get('Name'), status=(p.get('ProductStatus') or {}).get('Status'),
            breaks=[[int(b['BreakQuantity']), float(b['UnitPrice'])] for b in v.get('StandardPricing') or []],
            url=p.get('ProductUrl'))

    PACKAGE_PARAMS = ('Package / Case', 'Supplier Device Package', 'Size / Dimension', 'Lead Spacing', 'Pitch',
                      'Number of Positions', 'Mounting Type')

    def search(self, keyword, n=20, in_stock=True):
        body = {'Keywords': keyword, 'Limit': n, 'Offset': 0,
                'SortOptions': {'Field': 'Price', 'SortOrder': 'Ascending'}}
        if in_stock:
            body['FilterOptionsRequest'] = {'SearchOptions': ['InStock'], 'MarketPlaceFilter': 'ExcludeMarketPlace'}
        r = requests.post(self.API + '/products/v4/search/keyword', headers=self.headers(), timeout=25, json=body)
        r.raise_for_status()
        out = []
        for p in r.json().get('Products') or []:
            v = self._variation(p)
            price = (v.get('StandardPricing') or [{}])[0].get('UnitPrice') if v else None
            params = {q.get('ParameterText'): q.get('ValueText') for q in p.get('Parameters') or []}
            pkg = '; '.join('%s' % params[k] for k in self.PACKAGE_PARAMS if params.get(k) and params[k] != '-')
            out.append(dict(digikey=v.get('DigiKeyProductNumber') if v else None, mpn=p.get('ManufacturerProductNumber'),
                            mfr=(p.get('Manufacturer') or {}).get('Name'), stock=int(p.get('QuantityAvailable') or 0),
                            desc=(p.get('Description') or {}).get('ProductDescription'), price=price,
                            package=pkg, status=(p.get('ProductStatus') or {}).get('Status')))
        return out


# ---------------------------------------------------------------- catalog

def board_bom_lines():
    """Every line of every board's out/<board>-bom.csv, keyed like tools/combat_bom.py (MPN or Value)."""
    lines = {}
    for path in sorted(glob.glob(os.path.join(ROOT, 'boards', '*', 'out', '*-bom.csv'))):
        if path.endswith('-jlc-bom.csv'):
            continue                                     # JLC's assembly list: LCSC numbers, no MPN
        board = os.path.basename(os.path.dirname(os.path.dirname(path)))
        for row in csv.DictReader(open(path)):
            key = row['MPN'] or row['Value']
            ln = lines.setdefault(key, dict(value=row['Value'], footprint=row['Footprint'].split(':')[-1],
                                            mpn=row['MPN'], note=row['Note'], boards=[]))
            ln['boards'].append(board)
    return lines


def items(cand):
    """A candidate is one part, or a kit of parts that together replace one BOM unit."""
    if 'kit' in cand:
        return [dict(it, qty=it.get('qty', 1) * cand.get('qty', 1)) for it in cand['kit']]
    return [dict(cand, qty=cand.get('qty', 1))]


def cmd_seed(args):
    cat = load(CATALOG, {})
    added = 0
    for key, ln in board_bom_lines().items():
        if key in cat:
            continue
        cand = dict(mpn=ln['mpn'] or key, mfr=None, lcsc=None, digikey=None, dropin='yes', note='as designed')
        if ln['mpn']:
            try:
                cand['lcsc'] = lcsc_find(ln['mpn'])
            except Exception as e:
                print('  LCSC lookup failed for', key, e)
            time.sleep(0.4)
        cat[key] = dict(need=ln['value'] + (' — ' + ln['note'] if ln['note'] else ''), footprint=ln['footprint'],
                        boards=sorted(set(ln['boards'])), candidates=[cand])
        added += 1
        print('added', key, '->', cand['lcsc'] or '(no LCSC match)')
    save(CATALOG, dict(sorted(cat.items())), HEADER)
    print('catalog: %d entries (%d new)' % (len(cat), added))


def cmd_discover(args):
    cat = load(CATALOG, {})
    e = cat.get(args.key)
    if not e:
        sys.exit('no catalog entry %r' % args.key)
    words = e.get('search') or [args.key]
    dk = DigiKey()
    for w in words:
        print('== LCSC / JLCPCB: %s' % w)
        for c in sorted(lcsc_search(w, args.n), key=lambda c: (c['stock'] == 0, c['price'] or 9e9)):
            print('  %-10s %-26s %-18s %-22s stock %-7d $%s' % (c['lcsc'], (c['mpn'] or '')[:26], (c['mfr'] or '')[:18],
                                                               (c['package'] or '')[:22], c['stock'], c['price']))
        if dk.ok:
            print('== DigiKey: %s' % w)
            for c in dk.search(w, args.n):
                print('  %-22s %-26s %-18s stock %-7d $%s  %s | %s' % (c['digikey'], (c['mpn'] or '')[:26], (c['mfr'] or '')[:18],
                                                                    c['stock'], c['price'], (c['desc'] or '')[:40], (c['package'] or '')[:60]))


def cmd_fetch(args):
    cat = load(CATALOG, {})
    path = os.path.join(PRICES, today() + '.yaml')
    snap = load(path, {})
    for v in VENDOR_NAMES:
        snap.setdefault(v, {})
    dk = DigiKey()
    if not dk.ok:
        print('DigiKey skipped: set DIGIKEY_CLIENT_ID and DIGIKEY_CLIENT_SECRET')
    keys = args.keys or list(cat)
    n = 0
    for key in keys:
        for cand in cat[key]['candidates']:
            for it in items(cand):
                if it.get('lcsc') and it['lcsc'] not in snap['lcsc']:
                    try:
                        rec = lcsc_detail(it['lcsc'])
                    except Exception as e:
                        rec = dict(error=str(e)[:120])
                    snap['lcsc'][it['lcsc']] = rec or dict(error='not found')
                    n += 1
                    time.sleep(0.4)
                dk_key = it.get('digikey') or (it.get('mpn') if it.get('digikey_by_mpn', True) else None)
                if dk.ok and dk_key and dk_key not in snap['digikey']:
                    try:
                        rec = dk.detail(dk_key)
                    except Exception as e:
                        rec = dict(error=str(e)[:120])
                    snap['digikey'][dk_key] = rec or dict(error='not found')
                    n += 1
                    time.sleep(0.3)
        print('  %-28s done' % key[:28])
    snap = dict(date=today(), lcsc=dict(sorted(snap['lcsc'].items())), digikey=dict(sorted(snap['digikey'].items())))
    save(path, snap, '# price snapshot written by tools/parts.py fetch; do not edit\n')
    print('wrote %s (%d new records)' % (os.path.relpath(path, ROOT), n))


# ---------------------------------------------------------------- costing

# Skip an offer whose minimum order is over both MOQ_SKIP pieces and MOQ_TIMES x the need.
MOQ_SKIP, MOQ_TIMES = 100, 20


def cost(rec, qty, breaks_up=True):
    """Cheapest way to get at least qty from one vendor record: (qty to order, unit, extended) or None.
    Honours the minimum and the multiple, and (breaks_up) buys up to a higher break when that costs less in total."""
    if not rec or rec.get('error') or not rec.get('breaks'):
        return None
    moq, mult = max(1, rec.get('moq') or 1), max(1, rec.get('mult') or 1)
    breaks = sorted(rec['breaks'])
    if max(moq, breaks[0][0]) > max(MOQ_SKIP, MOQ_TIMES * qty):
        return None   # factory-order minimum (e.g. a 2,160-piece reel): not a real offer for this order

    def unit(q):
        u = breaks[0][1]
        for b, p in breaks:
            if q >= b:
                u = p
        return u
    first = max(qty, moq, breaks[0][0])
    tries = [first] + ([b for b, _ in breaks if b > first] if breaks_up else [])
    best = None
    for q in tries:
        q = int(math.ceil(q / float(mult)) * mult)
        ext = q * unit(q)
        if best is None or ext < best[2] - 1e-9:
            best = (q, unit(q), ext)
    return best


def quote(cand, qty, vendor, prices, breaks_up=True):
    """Price one candidate for qty BOM units at one vendor: dict or None if the vendor lacks any item."""
    total, lines, short = 0.0, [], False
    for it in items(cand):
        pn = it.get('lcsc') if vendor == 'lcsc' else (it.get('digikey') or it.get('mpn'))
        rec = prices[vendor].get(pn) if pn else None
        c = cost(rec, qty * it['qty'], breaks_up)
        if not c:
            return None
        if rec.get('stock', 0) < c[0]:
            short = True
        pn = rec.get('pn') or pn
        nxt = next(([b, u] for b, u in sorted(rec['breaks']) if b > c[0]), None)   # the next price break up
        lines.append(dict(pn=pn, mpn=rec.get('mpn') or it.get('mpn'), qty=c[0], unit=c[1], ext=c[2], stock=rec.get('stock'),
                          date=rec.get('date'), next=nxt))
        total += c[2]
    return dict(vendor=vendor, ext=total, short=short, lines=lines, cand=cand)


def pick(entry, qty, vendors, prices, allow_check=False, breaks_up=True):
    """Cheapest in-stock drop-in for qty across the given vendors (backordered only if nothing is in stock)."""
    qs = []
    for cand in entry['candidates']:
        if cand.get('dropin') != 'yes' and not (allow_check and cand.get('dropin') == 'check'):
            continue
        for v in vendors:
            q = quote(cand, qty, v, prices, breaks_up)
            if q:
                qs.append(q)
    if not qs:
        return None
    return min(qs, key=lambda q: (q['short'], q['ext']))


def cmd_bom(args):
    cat, prices, vend = load(CATALOG, {}), latest_prices(), load(VENDORS, {})
    name = args.name or os.path.basename(args.csv).replace('-bom.csv', '').replace('.csv', '')
    order = [r for r in csv.DictReader(open(args.csv))]
    plans = {'lcsc': ('lcsc',), 'digikey': ('digikey',), 'best': ('lcsc', 'digikey')}
    result = {p: [] for p in plans}
    missing = []
    for r in order:
        key, qty = r['MPN'] or r['Value'], int(r['Buy'])
        e = cat.get(key)
        if not e:
            missing.append(key)
            for p in plans:
                result[p].append((r, None))
            continue
        for p, vs in plans.items():
            result[p].append((r, pick(e, qty, vs, prices, args.include_check)))

    def ship(vendor, sub):
        s = (vend.get(vendor) or {})
        fee = s.get('shipping', 0)
        if s.get('free_over') and sub >= s['free_over']:
            fee = 0
        return fee + sub * s.get('duty_pct', 0) / 100.0

    md = ['# %s: prices by vendor (generated: `python3 tools/parts.py bom`, do not edit)' % name, '',
          'Prices from the newest snapshot in `parts/prices/` for each part. Only candidates marked `dropin: yes`',
          'in `parts/catalog.yaml` are used. Shipping and duty are the estimates in `parts/vendors.yaml`.', '']
    summary = ['| Plan | Parts | Shipping + duty (est.) | Total | Lines not covered | Backordered |', '|---|---|---|---|---|---|']
    for p, vs in plans.items():
        rows = result[p]
        sub = {v: sum(q['ext'] for _, q in rows if q and q['vendor'] == v) for v in vs}
        fees = sum(ship(v, s) for v, s in sub.items() if s > 0)
        none = [r['MPN'] or r['Value'] for r, q in rows if not q]
        short = [r['MPN'] or r['Value'] for r, q in rows if q and q['short']]
        summary.append('| %s | $%.2f | $%.2f | **$%.2f** | %d | %d |' % (
            {'lcsc': 'All LCSC', 'digikey': 'All DigiKey', 'best': 'Cheapest per line'}[p],
            sum(sub.values()), fees, sum(sub.values()) + fees, len(none), len(short)))
        # upload files
        for v in vs:
            fn = os.path.join(ROOT, 'bom', '%s-%s%s.csv' % (name, '' if p != 'best' else 'best-', v))
            with open(fn, 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['Quantity', 'LCSC Part Number' if v == 'lcsc' else 'Digi-Key Part Number', 'Manufacturer Part Number', 'Customer Reference'])
                for r, q in rows:
                    if q and q['vendor'] == v:
                        for ln in q['lines']:
                            w.writerow([ln['qty'], ln['pn'], ln['mpn'], r['MPN'] or r['Value']])
    md += summary + ['']
    # how much the quantities cost: exactly what the boards need vs the Buy column, each with and without
    # moving up to a cheaper price break (vendor minimums and multiples apply in every case)
    strat = ['## Quantities (cheapest per line)', '',
             'Need = parts for the boards; Buy = Need plus extras and rounding (the column the order uses).',
             '"Exact" orders that many (or the vendor minimum); "price breaks" moves up a break when the line costs less.', '',
             '| Quantity | Price breaks | Parts | Shipping (est.) | Total | Pieces ordered |', '|---|---|---|---|---|---|']
    for col in ('Need', 'Buy'):
        for up in (False, True):
            sub, pcs = {}, 0
            for r in order:
                e = cat.get(r['MPN'] or r['Value'])
                q = pick(e, int(r.get(col) or r['Buy']), ('lcsc', 'digikey'), prices, args.include_check, up) if e else None
                if q:
                    sub[q['vendor']] = sub.get(q['vendor'], 0) + q['ext']
                    pcs += sum(ln['qty'] for ln in q['lines'])
            fees = sum(ship(v, x) for v, x in sub.items() if x > 0)
            strat.append('| %s | %s | $%.2f | $%.2f | **$%.2f** | %d |' % (col, 'yes' if up else 'no (exact)',
                         sum(sub.values()), fees, sum(sub.values()) + fees, pcs))
    md += strat + ['']
    print('\n'.join(strat[5:]))
    md += ['## Cheapest per line', '', '| Line | Need | Vendor | Part | Order | Unit | Extended | Next break | Stock | Note |',
           '|---|---|---|---|---|---|---|---|---|---|']
    for r, q in result['best']:
        key = r['MPN'] or r['Value']
        if not q:
            md.append('| %s | %s | — | **no priced drop-in** | | | | | | %s |' % (r['Value'], r['Buy'],
                      'not in catalog' if key in missing else 'add or verify a candidate'))
            continue
        for ln in q['lines']:
            nb = '%d+ $%.4f ($%.2f)' % (ln['next'][0], ln['next'][1], ln['next'][0] * ln['next'][1]) if ln['next'] else ''
            md.append('| %s | %s | %s | %s %s | %d | $%.4f | $%.2f | %s | %s | %s%s |' % (
                r['Value'], r['Buy'], q['vendor'], ln['mpn'], ln['pn'], ln['qty'], ln['unit'], ln['ext'], nb, ln['stock'],
                'BACKORDER ' if q['short'] else '', '' if q['cand'].get('note') == 'as designed' else (q['cand'].get('note') or '')))
    md += ['', 'Upload files: `bom/%s-lcsc.csv`, `bom/%s-digikey.csv` (one vendor each) and `bom/%s-best-lcsc.csv` +' % (name, name, name),
           '`bom/%s-best-digikey.csv` (the cheapest-per-line split). Both sites take Quantity + part number columns.' % name, '']
    out = os.path.join(ROOT, 'bom', '%s-PRICES.md' % name)
    open(out, 'w').write('\n'.join(md))
    print('\n'.join(summary))
    if missing:
        print('not in the catalog (run seed):', ', '.join(missing))
    print('wrote', os.path.relpath(out, ROOT))


def cmd_history(args):
    cat = load(CATALOG, {})
    e = cat.get(args.key) or sys.exit('no catalog entry %r' % args.key)
    snaps = snapshots()
    for cand in e['candidates']:
        for it in items(cand):
            for v, pn in (('lcsc', it.get('lcsc')), ('digikey', it.get('digikey') or it.get('mpn'))):
                if not pn:
                    continue
                print('%s %s (%s)' % (v, pn, it.get('mpn')))
                for date, snap in snaps.items():
                    rec = (snap.get(v) or {}).get(pn)
                    if rec and rec.get('breaks'):
                        print('   %s  stock %-8s %s' % (date, rec.get('stock'), '  '.join('%d+ $%.4f' % (b, p) for b, p in rec['breaks'][:5])))


HEADER = '''# vukery-hw parts catalog (MIT). One entry per part the boards use, keyed like the board BOMs
# (MPN, or Value when there is no MPN). Each candidate is something that drops in: same footprint,
# pinout and ratings. dropin: yes = checked and used for pricing; check = looks right, verify before
# use; no = kept so nobody re-tries it. Vendor part numbers: lcsc (Cxxxx), digikey (xxx-ND).
# A kit replaces one BOM unit with several parts:  kit: [{mpn, lcsc, digikey, qty}, ...]
# Edit by hand; tools/parts.py seed only adds new entries. Prices live in parts/prices/.
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('seed').set_defaults(fn=cmd_seed)
    d = sub.add_parser('discover'); d.add_argument('key'); d.add_argument('-n', type=int, default=15); d.set_defaults(fn=cmd_discover)
    f = sub.add_parser('fetch'); f.add_argument('keys', nargs='*'); f.set_defaults(fn=cmd_fetch)
    b = sub.add_parser('bom'); b.add_argument('csv', nargs='?', default=os.path.join(ROOT, 'bom', 'combat-bom.csv'))
    b.add_argument('--name'); b.add_argument('--include-check', action='store_true', help='also price dropin: check candidates (writes bom/N-check-*)')
    b.set_defaults(fn=cmd_bom)
    h = sub.add_parser('history'); h.add_argument('key'); h.set_defaults(fn=cmd_history)
    args = ap.parse_args()
    args.fn(args)


if __name__ == '__main__':
    main()
