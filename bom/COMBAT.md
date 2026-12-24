# COMBAT short-run BOM (generated: `python3 tools/combat_bom.py`, do not edit by hand)

Through-hole, hand-soldered. Board counts: 2 nodes, 4 drivers, 6 switch, 1 RGB, 1 power. MPNs are
examples: **verify** stock and price before ordering. Regenerate after any board changes.

## Bare boards (JLCPCB, 2 layers, 1.6 mm, black mask, white silk, no assembly)

| Board | For COMBAT | Spare | Order | Fab files |
|---|---|---|---|---|
| switch-board | 6 | 1 | 10 | `production/switch-board/` once released |
| rgb-board | 1 | 1 | 5 | `production/rgb-board/` once released |

## Parts for the boards above

| Buy | Need | Part | MPN (example) | Used on | Note |
|---|---|---|---|---|---|
| 10 | 2 | 100nF | K104K15X7RF5TL2 | rgb-board C2 | any 100 nF 50 V ceramic, 2.5 mm pitch |
| 10 | 2 | 680uF 10V | EEU-FR1A681 | rgb-board C1 | Panasonic FR or any low-ESR 8 mm, 3.5 mm pitch |
| 3 | 2 | LED green 3 mm (EN) | WP710A10GD | rgb-board D1 | Kingbright or any 3 mm green |
| 3 | 2 | PTC 5 A hold | MF-RG500-0 | rgb-board F1 | Bourns, 16 V; verify hold vs strips (D-065) |
| 8 | 7 | 11-way 5.08 mm screw terminal | MKDS 1,5/11-5,08 | switch-board J2 | Phoenix or any 5.08 mm screw terminal, 11 positions (or interlocking blocks that add up to 11) |
| 2 | 1 | 6-way 5.08 mm screw terminal (opto 12 V in/out, emitters) | MKDS 1,5/ 6-5,08 | switch-board J3 | Phoenix or any 5.08 mm screw terminal, 6 positions; only on boards with optos |
| 9 | 8 | JST-SM 3-pin pigtail | JST-SM 3P pigtail | rgb-board J8-J11 | the mating half of the strip plug; solder to pads |
| 10 | 9 | RJ45 8P8C | 54602-908LF | switch-board J1; rgb-board J1 | Amphenol or equivalent, unshielded |
| 3 | 2 | XT30 female (5 V OUT) | XT30UPB-F | rgb-board J3 | Amass, vertical PCB |
| 3 | 2 | XT30 male (5 V IN) | XT30UPB-M | rgb-board J2 | Amass, vertical PCB |
| 20 | 10 | 10k | MFR-25FBF52-10K | rgb-board R5,R7-R10 | Yageo 1/4 W, mounted upright |
| 10 | 4 | 1k | MFR-25FBF52-1K | switch-board R1,R2; rgb-board R6 | only for a bare opto emitter; a wire link for opto boards (D-073); rgb-board: Yageo 1/4 W, mounted upright |
| 20 | 8 | 330R | MFR-25FBF52-330R | rgb-board R1-R4 | Yageo 1/4 W, mounted upright |
| 3 | 2 | SN74HCT241N | SN74HCT241N | rgb-board U1 | TI; HCT so 3.3 V inputs read high at 5 V; socket optional |
| 1 | 8 | Servo header 1x3 | PREC040SAAN-RC | rgb-board J4-J7 | cut from a 40-pin 2.54 mm strip (Buy = 40-pin strips) |

## Not designed yet (added here as each board is generated)

| Board | For COMBAT | Main parts |
|---|---|---|
| Node board | 2 | ESP32-S3 DevKitC-1 N16R8 ×2 (+1 spare), CD4021B ×4, 48→12 V and 12→5 V bucks, CAN (D-073) |
| Driver board | 4 | IRL540NS ×4 per board, 5×20 fuse, XT60 IN/OUT (D-032, D-034, D-064) |
| Power board | 1 | two inputs, two banks, 12 V stage bay, bays A–C (D-070 to D-072) |

## Off-board

| Item | Qty | Note |
|---|---|---|
| Patch cable, blue (switch) | 6 | Cat5e/6, straight, length to suit |
| Patch cable, red (driver) | 4 | Cat5e/6, straight |
| Patch cable, purple (RGB) | 1 | Cat5e/6, straight |
| Patch cable, white (chain) | 1 | Cat5e/6, straight; node to node |
| XT30 lead, male–female | 1 | 5 V to the RGB board, 16–18 AWG |
| XT60 lead, male–female | 4 | coil power to the driver boards, 14–16 AWG |

Partly fitted: the switch board's opto terminal J3 and R1/R2 are counted on 1 board only (verify
whether COMBAT has optos). The RGB board's strip pigtails must mate with COMBAT's existing chain plugs
(**verify** they are JST-SM 3-pin).
