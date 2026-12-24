# combat-check: prices by vendor (generated: `python3 tools/parts.py bom`, do not edit)

Prices from the newest snapshot in `parts/prices/` for each part. Only candidates marked `dropin: yes`
in `parts/catalog.yaml` are used. Shipping and duty are the estimates in `parts/vendors.yaml`.

| Plan | Parts | Shipping + duty (est.) | Total | Lines not covered | Backordered |
|---|---|---|---|---|---|
| All LCSC | $126.15 | $20.00 | **$146.15** | 2 | 13 |
| All DigiKey | $221.92 | $0.00 | **$221.92** | 7 | 1 |
| Cheapest per line | $125.98 | $27.00 | **$152.98** | 1 | 0 |

## Quantities (cheapest per line)

Need = parts for the boards; Buy = Need plus extras and rounding (the column the order uses).
"Exact" orders that many (or the vendor minimum); "price breaks" moves up a break when the line costs less.

| Quantity | Price breaks | Parts | Shipping (est.) | Total | Pieces ordered |
|---|---|---|---|---|---|
| Need | no (exact) | $110.73 | $27.00 | **$137.73** | 882 |
| Need | yes | $108.26 | $27.00 | **$135.26** | 902 |
| Buy | no (exact) | $125.98 | $27.00 | **$152.98** | 1126 |
| Buy | yes | $125.98 | $27.00 | **$152.98** | 1126 |

## Cheapest per line

| Line | Need | Vendor | Part | Order | Unit | Extended | Next break | Stock | Note |
|---|---|---|---|---|---|---|---|---|---|
| 100nF | 40 | lcsc | 178MU0006 C5632430 | 50 | $0.0180 | $0.90 | 500+ $0.0145 ($7.25) | 312550 |  |
| 100uF 25V | 10 | digikey | EEU-FR1E101 P14413-ND | 10 | $0.2970 | $2.97 | 50+ $0.2192 ($10.96) | 16670 |  |
| 10uF 25V | 10 | lcsc | GR106M025D11RR0VH4FP0 C19576 | 50 | $0.0193 | $0.97 | 500+ $0.0158 ($7.90) | 12850 |  |
| 22uF 25V | 10 | lcsc | KM226M025D11RR0VH2FP0 C44583 | 50 | $0.0181 | $0.91 | 500+ $0.0150 ($7.50) | 19600 |  |
| 470nF | 10 | digikey | FG18X7R1H474KRT00 445-181252-ND | 10 | $0.2080 | $2.08 | 50+ $0.1522 ($7.61) | 3202 |  |
| 680uF 10V | 3 | digikey | EEU-FR1A681 P14376-ND | 3 | $0.7500 | $2.25 | 10+ $0.4720 ($4.72) | 3789 |  |
| 1N5819 | 4 | lcsc | 1N5819 C2474 | 20 | $0.0379 | $0.76 | 200+ $0.0306 ($6.12) | 60040 |  |
| BAT85 | 4 | lcsc | BAT85S-TAP C3312828 | 5 | $0.1404 | $0.70 | 50+ $0.1111 ($5.56) | 5270 |  |
| LED amber 3 mm | 26 | digikey | LTL-4251 160-1961-ND | 26 | $0.1400 | $3.64 | 100+ $0.0975 ($9.75) | 11352 |  |
| LED green 3 mm | 9 | lcsc | 204-10SYGD/S530-E2 C409438 | 20 | $0.0414 | $0.83 | 200+ $0.0329 ($6.58) | 39420 |  |
| LED red 3 mm (HV) | 6 | lcsc | 204-10SDRD/S530-A3-L C84774 | 20 | $0.0339 | $0.68 | 200+ $0.0254 ($5.08) | 134500 |  |
| P6KE18CA | 4 | lcsc | P6KE18CA C8926 | 5 | $0.0883 | $0.44 | 50+ $0.0702 ($3.51) | 4070 |  |
| UF4007 | 22 | lcsc | UF4007 C84067 | 40 | $0.0301 | $1.20 | 200+ $0.0238 ($4.76) | 1620 |  |
| 5x20 fuse clip (2 per fuse) | 11 | digikey | 01110501Z F4189-ND | 11 | $0.1500 | $1.65 | 50+ $0.1244 ($6.22) | 254078 |  |
| PTC 100 mA | 17 | lcsc | MF-R010 C89660 | 20 | $0.1481 | $2.96 | 50+ $0.1187 ($5.93) | 3750 |  |
| PTC 5 A hold | 3 | digikey | MF-RG500-0 MF-RG500-0-ND | 3 | $1.1000 | $3.30 | 5+ $0.9100 ($4.55) | 1337 |  |
| PTC 750 mA | 4 | lcsc | MF-R075 C208478 | 5 | $0.1447 | $0.72 | 50+ $0.1147 ($5.73) | 1820 |  |
| 11-way 5.08 mm screw terminal | 8 | lcsc | KF128-5.08-3P-AA C474953 | 25 | $0.3206 | $8.02 | 50+ $0.2568 ($12.84) | 16440 |  |
| 11-way 5.08 mm screw terminal | 8 | lcsc | KF128-5.08-2P-AA C474952 | 10 | $0.1945 | $1.95 | 50+ $0.1522 ($7.61) | 54985 |  |
| 1x22 female header | 7 | lcsc | HC-PM254-8.5H-1x22PZ C41376161 | 10 | $0.2282 | $2.28 | 50+ $0.1787 ($8.94) | 21120 |  |
| 6-way 5.08 mm screw terminal (opto 12 V in/out, emitters) | 2 | lcsc | KF128-5.08-3P-AA C474953 | 5 | $0.3206 | $1.60 | 50+ $0.2568 ($12.84) | 16440 |  |
| 8-way 5.08 mm screw terminal | 6 | lcsc | KF128-5.08-2P-AA C474952 | 25 | $0.1945 | $4.86 | 50+ $0.1522 ($7.61) | 54985 |  |
| JST-SM 3-pin pigtail | 9 | — | **no priced drop-in** | | | | | | add or verify a candidate |
| RJ45 8P8C | 52 | lcsc | R-RJ45S08P-A004 C2902702 | 55 | $0.1786 | $9.82 | 160+ $0.1559 ($24.94) | 26290 |  |
| XT30 female (5 V OUT) | 3 | lcsc | XT30UPB-F30.G.Y C108769 | 5 | $0.2352 | $1.18 | 50+ $0.2214 ($11.07) | 83520 |  |
| XT30 male (5 V IN) | 6 | lcsc | XT30UPB-M C428721 | 10 | $0.2661 | $2.66 | 50+ $0.2507 ($12.53) | 48600 |  |
| XT60 female (POWER OUT) | 6 | lcsc | XT60PW-F C428722 | 6 | $0.6517 | $3.91 | 10+ $0.6137 ($6.14) | 81300 |  |
| XT60 male (POWER IN) | 6 | lcsc | XT60PW-M C98732 | 6 | $0.5922 | $3.55 | 10+ $0.5558 ($5.56) | 80446 |  |
| jumper | 10 | digikey | PH1-02-UA 2057-PH1-02-UA-ND | 10 | $0.0310 | $0.31 | 100+ $0.0265 ($2.65) | 211711 |  |
| 2N3904 | 10 | digikey | 2N3904 4878-2N3904CT-ND | 10 | $0.0880 | $0.88 | 100+ $0.0543 ($5.43) | 2232 | formed leads (2.54 mm): bend to fit 1.27 mm |
| BC327 | 17 | lcsc | BC327-40 C713608 | 20 | $0.0626 | $1.25 | 100+ $0.0508 ($5.08) | 3190 |  |
| JMTC320N10A | 22 | lcsc | JMTC320N10A C2890433 | 22 | $0.3335 | $7.34 | 30+ $0.2942 ($8.83) | 200 |  |
| 100k | 20 | digikey | MFR-12FTF52-100K 13-MFR-12FTF52-100KCT-ND | 20 | $0.0380 | $0.76 | 25+ $0.0320 ($0.80) | 3720 |  |
| 10R | 30 | digikey | MFR-12FTF52-10R 13-MFR-12FTF52-10RCT-ND | 30 | $0.0320 | $0.96 | 50+ $0.0280 ($1.40) | 4820 |  |
| 10k | 20 | digikey | MFR-25FBF52-10K 10.0KXBK-ND | 20 | $0.0420 | $0.84 | 25+ $0.0348 ($0.87) | 102596 |  |
| 10k | 60 | digikey | MFR-12FTF52-10K 13-MFR-12FTF52-10KCT-ND | 60 | $0.0280 | $1.68 | 100+ $0.0245 ($2.45) | 3370 |  |
| 120 | 10 | digikey | MFR-12FTF52-120R 13-MFR-12FTF52-120RCT-ND | 10 | $0.0380 | $0.38 | 25+ $0.0320 ($0.80) | 473 |  |
| 18k | 10 | lcsc | MFR-12FTF52-18K C3496321 | 50 | $0.0046 | $0.23 | 500+ $0.0045 ($2.25) | 2200 |  |
| 1k | 10 | lcsc | MFR-25FBF52-1K C1364484 | 20 | $0.0251 | $0.50 | 200+ $0.0195 ($3.90) | 13720 |  |
| 1k | 60 | lcsc | MFR-12FTF52-1K C1371015 | 100 | $0.0044 | $0.44 | 1500+ $0.0043 ($6.45) | 200 |  |
| 2.2k | 20 | digikey | MFR-12FTF52-2K2 13-MFR-12FTF52-2K2CT-ND | 20 | $0.0380 | $0.76 | 25+ $0.0320 ($0.80) | 1784 |  |
| 22k | 10 | digikey | MFR-25FBF52-22K MFR-25FBF52-22K-ND | 10 | $0.0420 | $0.42 | 25+ $0.0348 ($0.87) | 13075 |  |
| 3.3k | 10 | digikey | MFR-12FTF52-3K3 13-MFR-12FTF52-3K3CT-ND | 10 | $0.0380 | $0.38 | 25+ $0.0320 ($0.80) | 3253 |  |
| 330 | 70 | digikey | MFR-12FTF52-330R 13-MFR-12FTF52-330RCT-ND | 70 | $0.0280 | $1.96 | 100+ $0.0245 ($2.45) | 4353 |  |
| 330R | 20 | digikey | MFR-25FBF52-330R MFR-25FBF52-330R-ND | 20 | $0.0420 | $0.84 | 25+ $0.0348 ($0.87) | 3328 |  |
| 4.7k | 20 | digikey | MFR-12FTF52-4K7 13-MFR-12FTF52-4K7CT-ND | 20 | $0.0380 | $0.76 | 25+ $0.0320 ($0.80) | 3070 |  |
| 4x10k bussed | 9 | lcsc | 4605X-101-103LF C840666 | 10 | $0.1748 | $1.75 | 50+ $0.1374 ($6.87) | 110 |  |
| 4x10k isolated | 27 | digikey | 4608X-102-103LF 4608X-2-103LF-ND | 27 | $0.1912 | $5.16 | 50+ $0.1694 ($8.47) | 82215 |  |
| 7x4.7k bussed | 14 | digikey | 4609X-101-472LF 4609X-101-472LF-ND | 14 | $0.2490 | $3.49 | 25+ $0.2104 ($5.26) | 29047 |  |
| DIP x4 (node number) | 4 | lcsc | KH-BM2.54-4P C962226 | 5 | $0.3086 | $1.54 | 50+ $0.2384 ($11.92) | 2455 |  |
| CD4021BE | 14 | lcsc | CD4021BE(LX) C22390237 | 15 | $0.2470 | $3.71 | 50+ $0.1882 ($9.41) | 125 | clone brand, 3-15 V |
| CD4538BE | 4 | lcsc | CD4538BE(LX) C32710636 | 5 | $0.2316 | $1.16 | 50+ $0.1818 ($9.09) | 300 | clone brand, 3-12 V (board runs it at 3.3 V) |
| K7805-1000R3 | 4 | lcsc | K7805-1000R3 C42163271 | 4 | $1.2752 | $5.10 | 10+ $1.1661 ($11.66) | 203 | clone brand; 11.9 x 7.7 mm body |
| MCP2562-E/P | 4 | digikey | MCP2562-E/P MCP2562-E/P-ND | 4 | $1.3100 | $5.24 | 25+ $1.1000 ($27.50) | 415 |  |
| MIC4427YN | 11 | lcsc | MIC4427BN-TUDI C55064248 | 11 | $0.4533 | $4.99 | 50+ $0.4008 ($20.04) | 42 | clone brand |
| SN74HCT241N | 3 | digikey | CD74HCT241E 296-2144-5-ND | 3 | $1.9600 | $5.88 | 20+ $1.3455 ($26.91) | 566 |  |
| Servo header 1x3 | 1 | digikey | PREC040SAAN-RC S1012EC-40-ND | 1 | $0.4900 | $0.49 | 10+ $0.4130 ($4.13) | 34944 |  |

Upload files: `bom/combat-check-lcsc.csv`, `bom/combat-check-digikey.csv` (one vendor each) and `bom/combat-check-best-lcsc.csv` +
`bom/combat-check-best-digikey.csv` (the cheapest-per-line split). Both sites take Quantity + part number columns.
