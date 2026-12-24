# COMBAT short-run BOM (generated: `python3 tools/combat_bom.py`, do not edit by hand)

Through-hole, hand-soldered. Board counts: 2 nodes, 4 drivers, 6 switch, 1 RGB, 1 core power, 1 rails. MPNs are
examples: **verify** stock and price before ordering. Regenerate after any board changes.

## Bare boards (JLCPCB, 2 layers, 1.6 mm, black mask, white silk, no assembly)

| Board | For COMBAT | Spare | Order | Fab files |
|---|---|---|---|---|
| switch-board | 6 | 1 | 10 | `production/switch-board/` once released |
| rgb-board | 1 | 1 | 5 | `production/rgb-board/` once released |
| driver-board | 4 | 1 | 5 | `production/driver-board/` once released |
| node-board | 2 | 1 | 5 | `production/node-board/` once released |
| core-power-board | 1 | 0 | 5 | `production/core-power-board/` once released |
| rails-board | 1 | 0 | 5 | `production/rails-board/` once released |

## Parts for the boards above

| Buy | Need | Part | MPN (example) | Used on | Note |
|---|---|---|---|---|---|
| 3 | 2 | 10000uF 80V | LLS1K103MELC | core-power-board C1,C2 | Nichicon LS 35 x 52 mm snap-in (D-083); Rubycon 80USG10000MEFCSN35X50 also fits |
| 2 | 1 | 1000uF 100V | UHE2A102MHD | core-power-board C3 | any 1000 uF >= 80 V, 18 mm, 7.5 mm pitch |
| 40 | 33 | 100nF | K104K15X7RF5TL2 | rgb-board C2; driver-board C2,C3; node-board C4-C6,C11-C14 | any 100 nF 50 V ceramic, 2.5 mm pitch |
| 10 | 3 | 100uF 25V | EEU-FR1E101 | node-board C1 | any 100 uF 25 V electrolytic, 6.3 mm |
| 20 | 6 | 10uF 25V | EEU-FR1E100 | driver-board C1; core-power-board C5 | any 10 uF 25 V electrolytic, 2 mm pitch |
| 2 | 1 | 220uF 63V low ESR | EEU-FS1J221 | rails-board C41 | Panasonic FS or any low-ESR 220 uF >= 63 V, 12.5 mm, ripple >= 1.5 A |
| 10 | 3 | 22uF 10V | EEU-FR1A220 | node-board C2 | any 22 uF 10 V electrolytic, 5 mm |
| 10 | 3 | 470nF | K474K15X7RF53H5 | node-board C3 | watchdog timing, X7R 2.5 mm pitch |
| 2 | 1 | 470uF 25V | UHE1E471MPD | core-power-board C4 | any 470 uF 25 V, 10 mm, 5 mm pitch |
| 4 | 3 | 470uF 25V low ESR | EEU-FR1E471 | rails-board C11,C21,C31 | Panasonic FR or any low-ESR 470 uF 25 V, 10 mm, ripple >= 1.5 A |
| 2 | 1 | 470uF 35V low ESR | EEU-FR1V471 | rails-board C42 | Panasonic FR or any low-ESR 470 uF 35 V, <= 12.5 mm |
| 3 | 2 | 680uF 10V | EEU-FR1A681 | rgb-board C1 | Panasonic FR or any low-ESR 8 mm, 3.5 mm pitch |
| 4 | 3 | 680uF 16V low ESR | UHE1C681MPD | rails-board C12,C22,C32 | Nichicon UHE or any low-ESR 680 uF >= 16 V, 10 mm, 5 mm pitch |
| 3 | 2 | 1.5KE68A | 1.5KE68A | core-power-board D1,D2 | 58 V stand-off TVS, 1500 W, unidirectional |
| 2 | 1 | 1N4744A | 1N4744A | core-power-board D5 | 15 V zener, gate-source clamp, upright |
| 4 | 3 | 1N5819 | 1N5819 | node-board D1 | reverse-polarity block, upright |
| 4 | 3 | BAT85 | BAT85 | node-board D3 | DATA clamp to 3.3 V, upright |
| 26 | 23 | LED amber 3 mm | WP710A10YD | driver-board D5-D8; node-board D5 | Kingbright or any 3 mm amber |
| 16 | 14 | LED green 3 mm | WP710A10GD | rgb-board D1; node-board D4,D6; core-power-board D9; rails-board D12,D22,D32,D42,D52 | Kingbright or any 3 mm green |
| 13 | 11 | LED red 3 mm | WP710A10ID | driver-board D9; core-power-board D6-D8,D10,D11; rails-board D2 | Kingbright or any 3 mm red |
| 3 | 2 | P6KE16A | P6KE16A | core-power-board D3; rails-board D3 | 13.6 V stand-off TVS, 600 W, upright |
| 4 | 3 | P6KE18CA | P6KE18CA | node-board D2 | 18 V TVS: a 48 V lead clamps and trips the PTC |
| 2 | 1 | P6KE56A | P6KE56A | rails-board D1 | 47.8 V stand-off TVS, 600 W, upright |
| 3 | 2 | SB5100 | SB5100 | core-power-board D4; rails-board D41 | 5 A 100 V Schottky: catches the coil bus when Q1 opens; rails-board: 5 A 100 V Schottky catch diode, upright |
| 4 | 3 | SB540 | SB540 | rails-board D11,D21,D31 | 5 A 40 V Schottky catch diode, upright |
| 22 | 20 | UF4007 | UF4007 | driver-board D1-D4 | flyback, 1 A 1000 V ultrafast, mounted upright |
| 27 | 24 | 5x20 fuse clip (2 per fuse) | 01110501Z | driver-board F1; core-power-board F1-F5; rails-board F1; rails-board F2 | Littelfuse 111 clips x2; fuse 5x20 slow-blow, value per use (D-017); core-power-board: Littelfuse 111 clips x2; 5x20 slow-blow fuse, value per machine,Littelfuse 111 clips x2; 5x20 slow-blow, value per the rails load (<= 10 A); rails-board: Littelfuse 111 clips x2; 5x20 slow-blow 3.15 A for the 24 V bay; rails-board: Littelfuse 111 clips x2; 5x20 slow-blow, value per the driver board load (<= 5 A) |
| 17 | 15 | PTC 100 mA | MF-R010 | node-board F2-F6 | Bourns radial PTC, 0.1 A hold |
| 3 | 2 | PTC 5 A hold | MF-RG500-0 | rgb-board F1 | Bourns, 16 V; verify hold vs strips (D-065) |
| 4 | 3 | PTC 750 mA | MF-R075 | node-board F1 | Bourns radial PTC, 0.75 A hold |
| 4 | 3 | TO-220 clip heatsink | 576802B03900G | rails-board HS1-HS3 | Boyd/Aavid 5768 plug-in, 27 C/W; solder tab to GND (the regulator tab is GND) |
| 2 | 1 | TO-220 heatsink 13.4 C/W | 531002B02500G | rails-board HS4 | Boyd/Aavid 5310 extruded, 25.4 mm tall; regulator bolted to the web with an M3 screw; no insulator needed (the tab is GND) |
| 8 | 7 | 11-way 5.08 mm screw terminal | MKDS 1,5/11-5,08 | switch-board J2 | Phoenix or any 5.08 mm screw terminal, 11 positions (or interlocking blocks that add up to 11) |
| 7 | 6 | 1x22 female header | PPTC221LFBN-RC | node-board J1,J3 | Sullins or any 2.54 mm 22-way socket, ~8.5 mm tall |
| 6 | 5 | 2-way 5.08 mm terminal | 1715721 | core-power-board J11-J13; rails-board J2,J5 | Phoenix MKDS 1,5/ 2-5,08 (order no. 1715721) or any 5.08 mm; rails-board: Phoenix MKDS 1,5/ 2-5,08 (order no. 1715721) or any 5.08 mm, rated >= 8 A |
| 3 | 2 | 2-way 5.08 mm terminal, 24 A | MKDS 3/ 2-5,08 | core-power-board J1,J2 | Phoenix MKDS 3 (24 A, 2.5 mm2) or equivalent |
| 2 | 1 | 3-way 5.08 mm terminal, 24 A | MKDS 3/ 3-5,08 | core-power-board J3 | Phoenix MKDS 3; the machine ground point |
| 2 | 1 | 4-way 5.08 mm terminal | MKDS 1,5/ 4-5,08 | core-power-board J4 | Phoenix or any 5.08 mm, rated >= 13 A |
| 2 | 1 | 6-way 5.08 mm screw terminal (opto 12 V in/out, emitters) | MKDS 1,5/ 6-5,08 | switch-board J3 | Phoenix or any 5.08 mm screw terminal, 6 positions; only on boards with optos |
| 6 | 5 | 8-way 5.08 mm screw terminal | 1715789 | driver-board J4 | Phoenix MKDS 1,5/ 8-5,08 (order no. 1715789) or any 5.08 mm, 8 positions; rated >= 10 A |
| 9 | 8 | JST-SM 3-pin pigtail | JST-SM 3P pigtail | rgb-board J8-J11 | the mating half of the strip plug; solder to pads |
| 52 | 47 | RJ45 8P8C | 54602-908LF | switch-board J1; rgb-board J1; driver-board J1; node-board J4,J5,J11-J14,J21-J25 | Amphenol or equivalent, unshielded |
| 7 | 6 | XT30 female (5 V OUT) | XT30UPB-F | rgb-board J3; core-power-board J8-J10; rails-board J3 | Amass, vertical PCB; core-power-board: Amass vertical PCB; rails-board: Amass vertical PCB; matches the RGB board XT30 IN |
| 6 | 5 | XT30 male (5 V IN) | XT30UPB-M | rgb-board J2; node-board J2 | Amass, vertical PCB; node-board: Amass vertical PCB |
| 13 | 11 | XT60 female (OUT) | XT60PW-F | driver-board J3; core-power-board J5-J7; rails-board J4,J6,J7 | Amass vertical PCB; verify the part matches the footprint |
| 7 | 6 | XT60 male (12 V IN) | XT60PW-M | driver-board J2; rails-board J1 | Amass vertical PCB; verify the part matches the footprint; rails-board: Amass vertical PCB; a male-female XT60 lead from the core board RAILS output |
| 11 | 10 | jumper | PH1-02-UA | node-board JP1-JP3; core-power-board JP1 | 2-pin header + shunt |
| 2 | 1 | 220uH 4.4A | 2200LL-221-H-RC | rails-board L4 | Bourns 2200 series toroid, 220 uH, 4.4 A, 63 mOhm; verify lead pitch; nylon M3 screw + washer through the centre |
| 4 | 3 | 33uH 3.5A | 2000-330-H-RC | rails-board L1-L3 | Bourns 2000 series toroid, 33 uH, 3.5 A, 54 mOhm |
| 2 | 1 | TME 1212S | TME 1212S | core-power-board PS1 | Traco 1 W isolated 12 -> 12 V, SIP-4: 1 GND, 2 +Vin, 3 -Vout, 4 +Vout |
| 10 | 9 | 2N3904 | 2N3904 | node-board Q6-Q8 | NPN, TO-92 E-B-C |
| 17 | 15 | BC327 | BC327-40 | node-board Q1-Q5 | PNP 800 mA, TO-92 C-B-E |
| 2 | 1 | IRFB4110 | IRFB4110PBF | core-power-board Q1 | Infineon 100 V 3.7 mOhm N-MOSFET, high side |
| 22 | 20 | IRL540N | IRL540NPBF | driver-board Q1-Q4 | Infineon 100 V logic-level, TO-220 (D-032) |
| 10 | 2 | 1.5k | MFR-25FBF52-1K5 | rails-board R13,R33 | Yageo 1 % 1/4 W metal film, upright |
| 20 | 6 | 100k | MFR-12FTF52-100K | node-board R41,R43 | Yageo 1/6 W metal film, upright |
| 30 | 20 | 10R | MFR-12FTF52-10R | driver-board R1-R4 | Yageo 1/6 W, upright |
| 20 | 12 | 10k | MFR-25FBF52-10K | rgb-board R5,R7-R10; core-power-board R7; rails-board R43 | Yageo 1/4 W, mounted upright; core-power-board: Yageo 1/4 W, upright; rails-board: Yageo 1 % 1/4 W metal film, upright |
| 60 | 47 | 10k | MFR-12FTF52-10K | driver-board R5-R8; node-board R34,R45,R48,R49,R116,R126,R136,R146,R156 | Yageo 1/6 W, upright; node-board: Yageo 1/6 W metal film, upright |
| 10 | 2 | 10k 2W | MO-2W-10K | core-power-board R3,R8 | 2 W metal oxide, upright |
| 10 | 3 | 120 | MFR-12FTF52-120R | node-board R47 | Yageo 1/6 W metal film, upright |
| 10 | 1 | 18.7k | MFR-25FBF52-18K7 | rails-board R41 | Yageo 1 % 1/4 W metal film, upright |
| 10 | 3 | 18k | MFR-12FTF52-18K | node-board R46 | Yageo 1/6 W metal film, upright |
| 20 | 9 | 1k | MFR-25FBF52-1K | switch-board R1,R2; rgb-board R6; core-power-board R5; rails-board R12,R22,R32,R42 | only for a bare opto emitter; a wire link for opto boards (D-073); rgb-board: Yageo 1/4 W, mounted upright; core-power-board: Yageo 1/4 W, upright; rails-board: Yageo 1 % 1/4 W metal film, upright |
| 60 | 47 | 1k | MFR-12FTF52-1K | driver-board R9-R12; node-board R40,R44,R51,R52,R115,R125,R135,R145,R155 | Yageo 1/6 W, upright; node-board: Yageo 1/6 W metal film, upright |
| 20 | 12 | 2.2k | MFR-12FTF52-2K2 | node-board R30,R31,R42,R50 | Yageo 1/6 W metal film, upright |
| 10 | 2 | 2.2k | MFR-25FBF52-2K2 | core-power-board R9; rails-board R23 | Yageo 1/4 W, upright; rails-board: Yageo 1 % 1/4 W metal film, upright |
| 20 | 10 | 22k | MFR-25FBF52-22K | driver-board R13; core-power-board R2,R4,R10,R11; rails-board R1 | Yageo 1/4 W: 0.1 W at 48 V; core-power-board: Yageo 1/4 W, upright: 0.1 W at 48 V; rails-board: Yageo 1 % 1/4 W metal film, upright |
| 10 | 2 | 3.09k | MFR-25FBF52-3K09 | rails-board R11,R31 | Yageo 1 % 1/4 W metal film, upright |
| 10 | 3 | 3.3k | MFR-12FTF52-3K3 | node-board R35 | Yageo 1/6 W metal film, upright |
| 70 | 60 | 330 | MFR-12FTF52-330R | node-board R111-R114,R121-R124,R131-R134,R141-R144,R151-R154 | Yageo 1/6 W metal film, upright |
| 20 | 8 | 330R | MFR-25FBF52-330R | rgb-board R1-R4 | Yageo 1/4 W, mounted upright |
| 10 | 1 | 4.12k | MFR-25FBF52-4K12 | rails-board R21 | Yageo 1 % 1/4 W metal film, upright |
| 20 | 6 | 4.7k | MFR-12FTF52-4K7 | node-board R32,R33 | Yageo 1/6 W metal film, upright |
| 10 | 1 | 4.7k | MFR-25FBF52-4K7 | rails-board R53 | Yageo 1 % 1/4 W metal film, upright |
| 10 | 1 | 4.7k 2W | MO-2W-4K7 | core-power-board R1 | bleeder: 0.5 W at 48 V, bank below 5 V in ~4 min |
| 9 | 8 | 4x10k bussed | 4605X-101-103LF | driver-board RN1; node-board RN13 | Bourns SIP-5, pin 1 common |
| 27 | 24 | 4x10k isolated | 4608X-102-103LF | node-board RN5-RN12 | Bourns SIP-8, 4 isolated |
| 14 | 12 | 7x4.7k bussed | 4609X-101-472LF | node-board RN1-RN4 | Bourns SIP-8, pin 1 common |
| 5 | 4 | PTC 1.1 A | MF-R110 | core-power-board RT1-RT4 | Bourns radial PTC, 1.1 A hold, 30 V |
| 5 | 4 | PTC 4 A hold | MF-R400 | rails-board RT1-RT4 | Bourns radial PTC, 4 A hold, 30 V; verify body width against the footprint |
| 4 | 3 | DIP x4 (node number) | 78B04ST | node-board SW1 | CTS or any 4-way 2.54 mm DIP switch |
| 2 | 1 | NTC 15R 4A | SL12 15004 | core-power-board TH2 | Ametherm SL12 inrush limiter (logic); verify lead pitch |
| 2 | 1 | NTC 2.5R 12A | SL15 2R512 | core-power-board TH1 | Ametherm SL15 inrush limiter (coil bank); verify lead pitch |
| 7 | 6 | test point | 5010 | rails-board TP1,TP3-TP7 | Keystone 5010 red (5011 black for GND) |
| 2 | 1 | test point GND | 5011 | rails-board TP2 | Keystone 5011 black |
| 14 | 12 | CD4021BE | CD4021BE | node-board U1-U4 | TI 8-stage shift register, runs at 12 V |
| 4 | 3 | CD4538BE | CD14538BE | node-board U5 | TI CD14538BE (TI name for the 4538) or onsemi MC14538BCPG; dual monostable (watchdog) |
| 2 | 1 | LM2576HVT-ADJ | LM2576HVT-ADJ/NOPB | rails-board U4 | TI LM2576HV, 60 V in, 3 A buck, 52 kHz; keep the 48 V supply <= 52 V |
| 4 | 3 | LM2596T-ADJ | LM2596T-ADJ/NOPB | rails-board U1-U3 | TI LM2596T-ADJ (staggered leads) or onsemi LM2596TVADJG; 3 A buck, 150 kHz; verify lead form |
| 4 | 3 | MCP2562-E/P | MCP2562-E/P | node-board U6 | Microchip CAN transceiver, 3.3 V logic side |
| 11 | 10 | MIC4427YN | MIC4427YN | driver-board U1,U2 | Microchip dual non-inverting gate driver; TC4427ACPA fits too |
| 3 | 2 | PC817C | LTV-817-C | core-power-board U1,U2 | Lite-On LTV-817-C (rank C, CTR 200-400 %); Sharp PC817 rank C fits too |
| 4 | 3 | R-78E5.0-1.0 | R-78E5.0-1.0 | node-board U7 | RECOM 5 V 1 A SIP-3 buck, 7-28 V in (verify the 1.0 A part on this footprint) |
| 3 | 2 | SN74HCT241N | CD74HCT241E | rgb-board U1 | TI CD74HCT241E (same pinout as SN74HCT241N); HCT so 3.3 V inputs read high at 5 V; socket optional |
| 1 | 8 | Servo header 1x3 | PREC040SAAN-RC | rgb-board J4-J7 | cut from a 40-pin 2.54 mm strip (Buy = 40-pin strips) |

## Fuses (5×20 mm glass, slow-blow, D-017)

One line per fuse position. Values marked TBD are chosen per machine; the 48 V positions need a fuse with a
stated DC rating. Buy includes a spare of each.

| Buy | Need | Where | Value |
|---|---|---|---|
| 6 | 5 | driver-board F1 | TBD: per the coils on that driver |
| 2 | 1 | core-power-board F1 (COIL IN) | TBD: per the 48 V supply and coil load |
| 4 | 2 | core-power-board F2, F3 (coil OUT 1, 2) | TBD: per the drivers on each output |
| 2 | 1 | core-power-board F4 (LOGIC IN) | TBD: per the 48 -> 12 V module input |
| 2 | 1 | core-power-board F5 (RAILS 12 V) | <= 10 A, per the rails load |
| 2 | 1 | rails-board F1 (48 V IN) | 3.15 A |
| 2 | 1 | rails-board F2 (12 V OUT) | <= 5 A, per the driver board on it |

## Off-board

| Item | Qty | Note |
|---|---|---|
| ESP32-S3 DevKitC-1 N16R8 | 3 | 2 nodes + 1 spare; sockets 25.4 mm apart (measure) |
| Jumper shunt, 2.54 mm | 6 | HEAD and END jumpers on the nodes |
| XT30 lead, male–female (12 V to nodes) | 2 | core power board NODE 1–2 to each node, 18–20 AWG |
| 48 → 12 V DC-DC module | 1 | only if the machine has no 12 V supply: >= 60 W, 48 V in (e.g. Mean Well DDR-60G-12) |
| XT60 lead, male–female (12 V to the rails board) | 1 | core power board RAILS to rails board 12 V IN, 14 AWG |
| Nylon M3 screw, nut and washers | 1 | clamps the rails board 24 V toroid through its centre hole |
| Snap-in can clamp or tie | 2 | the 35 × 52 mm coil-bank cans: a cable tie through the board or a clamp |
| Patch cable, blue (switch) | 6 | Cat5e/6, straight, length to suit |
| Patch cable, red (driver) | 4 | Cat5e/6, straight |
| Patch cable, purple (RGB) | 1 | Cat5e/6, straight |
| Patch cable, white (chain) | 1 | Cat5e/6, straight; node to node |
| XT30 lead, male–female | 1 | 5 V to the RGB board, 16–18 AWG |
| XT60 lead, male–female | 4 | coil power to the driver boards, 14–16 AWG |

Partly fitted: the switch board's opto terminal J3 and R1/R2 are counted on 1 board only (verify
whether COMBAT has optos). The RGB board's strip pigtails must mate with COMBAT's existing chain plugs
(**verify** they are JST-SM 3-pin).
