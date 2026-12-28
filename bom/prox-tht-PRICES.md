# prox-tht: prices by vendor (generated: `python3 tools/parts.py bom`, do not edit)

Prices from the newest snapshot in `parts/prices/` for each part. Only candidates marked `dropin: yes`
in `parts/catalog.yaml` are used. Shipping and duty are the estimates in `parts/vendors.yaml`.

| Plan | Parts | Shipping + duty (est.) | Total | Lines not covered | Backordered |
|---|---|---|---|---|---|
| All LCSC | $33.81 | $20.00 | **$53.81** | 1 | 5 |
| All DigiKey | $37.32 | $7.00 | **$44.32** | 5 | 0 |
| Cheapest per line | $40.20 | $27.00 | **$67.20** | 0 | 0 |

## Quantities (cheapest per line)

Need = parts for the boards; Buy = Need plus extras and rounding (the column the order uses).
"Exact" orders that many (or the vendor minimum); "price breaks" moves up a break when the line costs less.

| Quantity | Price breaks | Parts | Shipping (est.) | Total | Pieces ordered |
|---|---|---|---|---|---|
| Need | no (exact) | $29.75 | $27.00 | **$56.75** | 326 |
| Need | yes | $29.51 | $27.00 | **$56.51** | 336 |
| Buy | no (exact) | $40.21 | $27.00 | **$67.21** | 379 |
| Buy | yes | $40.20 | $27.00 | **$67.20** | 383 |

## Cheapest per line

| Line | Need | Vendor | Part | Order | Unit | Extended | Next break | Stock | Note |
|---|---|---|---|---|---|---|---|---|---|
| 1nF C0G | 20 | digikey | FG18C0G1H102JNT06 445-173171-1-ND | 20 | $0.1600 | $3.20 | 50+ $0.1152 ($5.76) | 1614 |  |
| 470nF | 20 | digikey | FG18X7R1H474KRT00 445-181252-ND | 20 | $0.2080 | $4.16 | 50+ $0.1522 ($7.61) | 3202 |  |
| 100nF | 20 | lcsc | 178MU0006 C5632430 | 50 | $0.0180 | $0.90 | 500+ $0.0145 ($7.25) | 312550 |  |
| 1N5819 | 12 | lcsc | 1N5819 C2474 | 20 | $0.0379 | $0.76 | 200+ $0.0306 ($6.12) | 60040 |  |
| LED red 3 mm | 6 | lcsc | 204-10SDRD/S530-A3-L C84774 | 20 | $0.0339 | $0.68 | 200+ $0.0254 ($5.08) | 134500 |  |
| XT30 male (12 V IN) | 6 | lcsc | XT30UPB-M C428721 | 10 | $0.2661 | $2.66 | 50+ $0.2507 ($12.53) | 48600 |  |
| XT30 female (12 V OUT) | 6 | lcsc | XT30UPB-F30.G.Y C108769 | 10 | $0.2352 | $2.35 | 50+ $0.2214 ($11.07) | 83520 |  |
| SW, GND | 6 | lcsc | B2B-XH-A(LF)(SN) C158012 | 20 | $0.0376 | $0.75 | 200+ $0.0288 ($5.76) | 224040 |  |
| PROG | 1 | digikey | PREC040SAAN-RC S1012EC-40-ND | 1 | $0.4900 | $0.49 | 10+ $0.4130 ($4.13) | 34944 |  |
| 2N7000 | 6 | lcsc | 2N7000TA C107290 | 10 | $0.1482 | $1.48 | 50+ $0.1148 ($5.74) | 725 |  |
| 1M | 10 | digikey | MFR-12FTF52-1M 13-MFR-12FTF52-1MCT-ND | 10 | $0.0380 | $0.38 | 25+ $0.0320 ($0.80) | 1940 |  |
| 1k | 20 | lcsc | MFR-12FTF52-1K C1371015 | 50 | $0.0044 | $0.22 | 1500+ $0.0043 ($6.45) | 200 |  |
| 100k | 10 | digikey | MFR-12FTF52-100K 13-MFR-12FTF52-100KCT-ND | 10 | $0.0380 | $0.38 | 25+ $0.0320 ($0.80) | 3720 |  |
| AVR32DA28 | 6 | digikey | AVR32DA28-I/SP 150-AVR32DA28-I/SP-ND | 6 | $2.5800 | $15.48 | 25+ $2.3800 ($59.50) | 382 |  |
| 74HCU04 | 6 | lcsc | SN74HCU04N C2867641 | 6 | $0.5963 | $3.58 |  | 26 |  |
| 78L05 | 6 | lcsc | L78L05ACZ C57900 | 10 | $0.0975 | $0.98 | 50+ $0.0761 ($3.81) | 12875 |  |
| JST XH 2-pin housing | 6 | digikey | XHP-2 455-2266-ND | 10 | $0.0590 | $0.59 | 25+ $0.0556 ($1.39) | 152131 |  |
| JST XH crimp contact | 12 | lcsc | SXH-001T-P0.6 C140573 | 100 | $0.0116 | $1.16 | 1000+ $0.0088 ($8.80) | 915600 |  |

Upload files: `bom/prox-tht-lcsc.csv`, `bom/prox-tht-digikey.csv` (one vendor each) and `bom/prox-tht-best-lcsc.csv` +
`bom/prox-tht-best-digikey.csv` (the cheapest-per-line split). Both sites take Quantity + part number columns.
