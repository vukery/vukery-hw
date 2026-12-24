# COMBAT short-run BOM (generated: `python3 tools/combat_bom.py`, do not edit by hand)

Through-hole, hand-soldered. Board counts: 2 nodes, 4 drivers, 6 switch, 1 RGB. MPNs are
examples: **verify** stock and price before ordering. Regenerate after any board changes.

## Bare boards (JLCPCB, 2 layers, 1.6 mm, black mask, white silk, no assembly)

| Board | For COMBAT | Spare | Order | Fab files |
|---|---|---|---|---|
| switch-board | 6 | 1 | 10 | `production/switch-board/` once released |
| rgb-board | 1 | 1 | 5 | `production/rgb-board/` once released |
| driver-board | 4 | 1 | 5 | `production/driver-board/` once released |
| node-board | 2 | 1 | 5 | `production/node-board/` once released |

Left out for now (designed, not in this order): core-power-board, rails-board. Their parts, fuses and leads are not counted.

## Parts for the boards above

| Buy | Need | Part | MPN (example) | Used on | Note |
|---|---|---|---|---|---|
| 40 | 33 | 100nF | 178MU0006 | rgb-board C2; driver-board C2,C3; node-board C4-C6,C11-C14 | KNSCHA 100 nF 50 V X7R (LCSC C5632430), or any 100 nF 50 V X7R, 2.5 mm pitch |
| 10 | 3 | 100uF 25V | EEU-FR1E101 | node-board C1 | any 100 uF 25 V electrolytic, 6.3 mm |
| 10 | 5 | 10uF 25V | GR106M025D11RR0VH4FP0 | driver-board C1 | CX 10 uF 25 V 5 x 11 (LCSC C19576), or any 10 uF 25 V, 5 mm, 2 mm pitch |
| 10 | 3 | 22uF 25V | KM226M025D11RR0VH2FP0 | node-board C2 | CX 22 uF 25 V 5 x 11 (LCSC C44583), or any 22 uF >= 10 V, 5 mm, 2 mm pitch |
| 10 | 3 | 470nF | FG18X7R1H474KRT00 | node-board C3 | TDK 470 nF 50 V X7R, 2.5 mm pitch; watchdog timing |
| 3 | 2 | 680uF 10V | EEU-FR1A681 | rgb-board C1 | Panasonic FR or any low-ESR 8 mm, 3.5 mm pitch |
| 4 | 3 | 1N5819 | 1N5819 | node-board D1 | reverse-polarity block, upright |
| 4 | 3 | BAT85 | BAT85S-TAP | node-board D3 | Vishay BAT85S; DATA clamp to 3.3 V, upright |
| 26 | 23 | LED amber 3 mm | LTL-4251 | driver-board D5-D8; node-board D5 | Lite-On yellow diffused 3 mm, or any 3 mm amber/yellow |
| 9 | 8 | LED green 3 mm | 204-10SYGD/S530-E2 | rgb-board D1; node-board D4,D6 | Everlight green diffused 3 mm, or any 3 mm green |
| 6 | 5 | LED red 3 mm (HV) | 204-10SDRD/S530-A3-L | driver-board D9 | Everlight red diffused 3 mm, or any 3 mm red |
| 4 | 3 | P6KE18CA | P6KE18CA | node-board D2 | 18 V TVS: a 48 V lead clamps and trips the PTC |
| 22 | 20 | UF4007 | UF4007 | driver-board D1-D4 | flyback, 1 A 1000 V ultrafast, mounted upright |
| 11 | 10 | 5x20 fuse clip (2 per fuse) | 01110501Z | driver-board F1 | Littelfuse 111 clips x2; fuse 5x20 slow-blow, value per use (D-017) |
| 17 | 15 | PTC 100 mA | MF-R010 | node-board F2-F6 | Bourns radial PTC, 0.1 A hold |
| 3 | 2 | PTC 5 A hold | MF-RG500-0 | rgb-board F1 | Bourns, 16 V; verify hold vs strips (D-065) |
| 4 | 3 | PTC 750 mA | MF-R075 | node-board F1 | Bourns radial PTC, 0.75 A hold |
| 8 | 7 | 11-way 5.08 mm screw terminal | KF128-5.08-11P-KIT | switch-board J2 | three KF128-5.08-3P + one KF128-5.08-2P interlocking screw blocks (Cixi Kefa, LCSC C474953 + C474952), or any 5.08 mm 11-way |
| 7 | 6 | 1x22 female header | HC-PM254-8.5H-1x22PZ | node-board J1,J3 | Hong Cheng 1x22 female, 8.5 mm tall (LCSC C41376161), or any 2.54 mm 22-way socket ~8.5 mm tall |
| 2 | 1 | 6-way 5.08 mm screw terminal (opto 12 V in/out, emitters) | KF128-5.08-6P-KIT | switch-board J3 | two KF128-5.08-3P interlocking screw blocks (LCSC C474953), or any 5.08 mm 6-way; only on boards with optos |
| 6 | 5 | 8-way 5.08 mm screw terminal | KF128-5.08-8P-KIT | driver-board J4 | four KF128-5.08-2P interlocking screw blocks (Cixi Kefa, LCSC C474952), or any 5.08 mm 8-way; rated >= 10 A |
| 9 | 8 | JST-SM 3-pin pigtail | JST-SM 3P pigtail | rgb-board J8-J11 | the mating half of the strip plug; solder to pads |
| 52 | 47 | RJ45 8P8C | R-RJ45S08P-A004 | switch-board J1; rgb-board J1; driver-board J1; node-board J4,J5,J11-J14,J21-J25 | Ckmtw unshielded 8P8C (LCSC C2902702), same holes as Amphenol 54602-908LF; either fits |
| 3 | 2 | XT30 female (5 V OUT) | XT30UPB-F | rgb-board J3 | Amass, vertical PCB |
| 6 | 5 | XT30 male (5 V IN) | XT30UPB-M | rgb-board J2; node-board J2 | Amass, vertical PCB; node-board: Amass vertical PCB |
| 6 | 5 | XT60 female (POWER OUT) | XT60PW-F | driver-board J3 | Amass vertical PCB; verify the part matches the footprint |
| 6 | 5 | XT60 male (POWER IN) | XT60PW-M | driver-board J2 | Amass vertical PCB; verify the part matches the footprint |
| 10 | 9 | jumper | PH1-02-UA | node-board JP1-JP3 | 2-pin header + shunt |
| 10 | 9 | 2N3904 | 2N3904 | node-board Q6-Q8 | NPN, TO-92 E-B-C |
| 17 | 15 | BC327 | BC327-40 | node-board Q1-Q5 | PNP 800 mA, TO-92 C-B-E |
| 22 | 20 | JMTC320N10A | JMTC320N10A | driver-board Q1-Q4 | JieJie 100 V 30 A, 36 mOhm at 4.5 V, TO-220 G-D-S (LCSC C2890433); Infineon IRL540NPBF fits too (D-032) |
| 20 | 6 | 100k | MFR-12FTF52-100K | node-board R41,R43 | Yageo 1/6 W metal film, upright |
| 30 | 20 | 10R | MFR-12FTF52-10R | driver-board R1-R4 | Yageo 1/6 W, upright |
| 20 | 10 | 10k | MFR-25FBF52-10K | rgb-board R5,R7-R10 | Yageo 1/4 W, mounted upright |
| 60 | 50 | 10k | MFR-12FTF52-10K | driver-board R5-R8; node-board R34,R45,R48,R49,R53,R116,R126,R136,R146,R156 | Yageo 1/6 W, upright; node-board: Yageo 1/6 W metal film, upright |
| 10 | 3 | 120 | MFR-12FTF52-120R | node-board R47 | Yageo 1/6 W metal film, upright |
| 10 | 3 | 18k | MFR-12FTF52-18K | node-board R46 | Yageo 1/6 W metal film, upright |
| 10 | 4 | 1k | MFR-25FBF52-1K | switch-board R1,R2; rgb-board R6 | only for a bare opto emitter; a wire link for opto boards (D-073); rgb-board: Yageo 1/4 W, mounted upright |
| 60 | 50 | 1k | MFR-12FTF52-1K | driver-board R9-R12; node-board R40,R44,R51,R52,R54,R115,R125,R135,R145,R155 | Yageo 1/6 W, upright; node-board: Yageo 1/6 W metal film, upright |
| 20 | 12 | 2.2k | MFR-12FTF52-2K2 | node-board R30,R31,R42,R50 | Yageo 1/6 W metal film, upright |
| 10 | 5 | 22k | MFR-25FBF52-22K | driver-board R13 | Yageo 1/4 W: 0.1 W at 48 V |
| 10 | 3 | 3.3k | MFR-12FTF52-3K3 | node-board R35 | Yageo 1/6 W metal film, upright |
| 70 | 60 | 330 | MFR-12FTF52-330R | node-board R111-R114,R121-R124,R131-R134,R141-R144,R151-R154 | Yageo 1/6 W metal film, upright |
| 20 | 8 | 330R | MFR-25FBF52-330R | rgb-board R1-R4 | Yageo 1/4 W, mounted upright |
| 20 | 6 | 4.7k | MFR-12FTF52-4K7 | node-board R32,R33 | Yageo 1/6 W metal film, upright |
| 9 | 8 | 4x10k bussed | 4605X-101-103LF | driver-board RN1; node-board RN13 | Bourns SIP-5, pin 1 common |
| 27 | 24 | 4x10k isolated | 4608X-102-103LF | node-board RN5-RN12 | Bourns SIP-8, 4 isolated |
| 14 | 12 | 7x4.7k bussed | 4609X-101-472LF | node-board RN1-RN4 | Bourns SIP-8, pin 1 common |
| 6 | 5 | DIP x1 (BENCH) | DS01-254-S-01BE | driver-board SW1 | Same Sky 1-way DIP slide switch, or any 1-way 2.54 mm DIP slide on 7.62 mm rows; ON = bench mode |
| 4 | 3 | DIP x4 (node number) | KH-BM2.54-4P | node-board SW1 | Kinghel 4-way DIP (LCSC C962226), or any 4-way 2.54 mm DIP switch |
| 14 | 12 | CD4021BE | CD4021BE(XBLW) | node-board U1-U4 | XBLW CD4021BE (LCSC C18723481) or TI CD4021BE; 8-stage shift register, runs at 12 V |
| 4 | 3 | CD4538BE | TC4538BP(N,F) | node-board U5 | Toshiba TC4538BP, TI CD14538BE or onsemi MC14538BCPG; dual monostable (watchdog: genuine part only) |
| 4 | 3 | K7805-1000R3 | K7805-1000R3 | node-board U7 | K7805-1000R3 5 V 1 A SIP-3 buck (Mornsun, JETEKPS LCSC C5378004) or RECOM R-78E5.0-1.0: same pinout |
| 4 | 3 | MCP2562-E/P | MCP2562-E/P | node-board U6 | Microchip CAN transceiver, 3.3 V logic side |
| 11 | 10 | MIC4427YN | MIC4427YN | driver-board U1,U2 | Microchip dual non-inverting gate driver; TC4427ACPA fits too |
| 3 | 2 | SN74HCT241N | CD74HCT241E | rgb-board U1 | TI CD74HCT241E (same pinout as SN74HCT241N); HCT so 3.3 V inputs read high at 5 V; socket optional |
| 1 | 8 | Servo header 1x3 | PREC040SAAN-RC | rgb-board J4-J7 | cut from a 40-pin 2.54 mm strip (Buy = 40-pin strips) |

## Fuses (5×20 mm glass, slow-blow, D-017)

One line per fuse position. Values marked TBD are chosen per machine; the 48 V positions need a fuse with a
stated DC rating. Buy includes a spare of each.

| Buy | Need | Where | Value |
|---|---|---|---|
| 6 | 5 | driver-board F1 | TBD: per the coils on that driver |

## Off-board

| Item | Qty | Note |
|---|---|---|
| ESP32-S3 DevKitC-1 N16R8 | 3 | 2 nodes + 1 spare; sockets 25.4 mm apart (measure) |
| Jumper shunt, 2.54 mm | 6 | HEAD and END jumpers on the nodes |
| XT30 lead, male–female (12 V to nodes) | 2 | 12 V to each node, 18–20 AWG |
| 48 → 12 V DC-DC module | 1 | only if the machine has no 12 V supply: >= 60 W, 48 V in (e.g. Mean Well DDR-60G-12) |
| Patch cable, blue (switch) | 6 | Cat5e/6, straight, length to suit |
| Patch cable, red (driver) | 4 | Cat5e/6, straight |
| Patch cable, purple (RGB) | 1 | Cat5e/6, straight |
| Patch cable, white (chain) | 1 | Cat5e/6, straight; node to node |
| XT30 lead, male–female | 1 | 5 V to the RGB board, 16–18 AWG |
| XT60 lead, male–female | 4 | coil power to the driver boards, 14–16 AWG |

Partly fitted: the switch board's opto terminal J3 and R1/R2 are counted on 1 board only (verify
whether COMBAT has optos). The RGB board's strip pigtails must mate with COMBAT's existing chain plugs
(**verify** they are JST-SM 3-pin).
