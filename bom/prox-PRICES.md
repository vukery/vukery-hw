# prox: prices by vendor (generated: `python3 tools/parts.py bom`, do not edit)

Prices from the newest snapshot in `parts/prices/` for each part. Only candidates marked `dropin: yes`
in `parts/catalog.yaml` are used. Shipping and duty are the estimates in `parts/vendors.yaml`.

| Plan | Parts | Shipping + duty (est.) | Total | Lines not covered | Backordered |
|---|---|---|---|---|---|
| All LCSC | $8.04 | $20.00 | **$28.05** | 0 | 0 |
| All DigiKey | $0.59 | $7.00 | **$7.59** | 4 | 0 |
| Cheapest per line | $7.51 | $27.00 | **$34.52** | 0 | 0 |

## Quantities (cheapest per line)

Need = parts for the boards; Buy = Need plus extras and rounding (the column the order uses).
"Exact" orders that many (or the vendor minimum); "price breaks" moves up a break when the line costs less.

| Quantity | Price breaks | Parts | Shipping (est.) | Total | Pieces ordered |
|---|---|---|---|---|---|
| Need | no (exact) | $4.92 | $27.00 | **$31.92** | 135 |
| Need | yes | $4.92 | $27.00 | **$31.92** | 135 |
| Buy | no (exact) | $7.51 | $27.00 | **$34.52** | 150 |
| Buy | yes | $7.51 | $27.00 | **$34.52** | 150 |

## Cheapest per line

| Line | Need | Vendor | Part | Order | Unit | Extended | Next break | Stock | Note |
|---|---|---|---|---|---|---|---|---|---|
| XT30 male (12 V IN) | 10 | lcsc | XT30UPB-M C428721 | 10 | $0.2661 | $2.66 | 50+ $0.2507 ($12.53) | 48600 |  |
| XT30 female (12 V OUT) | 10 | lcsc | XT30UPB-F30.G.Y C108769 | 10 | $0.2352 | $2.35 | 50+ $0.2214 ($11.07) | 83520 |  |
| SW, GND | 10 | lcsc | B2B-XH-A(LF)(SN) C158012 | 20 | $0.0376 | $0.75 | 200+ $0.0288 ($5.76) | 224040 |  |
| JST XH 2-pin housing | 10 | digikey | XHP-2 455-2266-ND | 10 | $0.0590 | $0.59 | 25+ $0.0556 ($1.39) | 152131 |  |
| JST XH crimp contact | 15 | lcsc | SXH-001T-P0.6 C140573 | 100 | $0.0116 | $1.16 | 1000+ $0.0088 ($8.80) | 915600 |  |

Upload files: `bom/prox-lcsc.csv`, `bom/prox-digikey.csv` (one vendor each) and `bom/prox-best-lcsc.csv` +
`bom/prox-best-digikey.csv` (the cheapest-per-line split). Both sites take Quantity + part number columns.
