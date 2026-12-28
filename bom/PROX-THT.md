# Proximity rollover switches, through-hole, 5 boards (generated: `python3 tools/prox_bom.py --tht 5`, do not edit by hand)

Only what 5 proximity rollover switches need, nothing for the main boards. The switch board they
plug into and the 12 V supply are not counted. Part numbers are examples: **verify** stock and
price before ordering. Regenerate after any change to the board.

## 1. Bare boards (no assembly)

| Item | Order | Files |
|---|---|---|
| PCB, 2 layers, 1.6 mm, 98 × 33 mm | 5 (JLCPCB makes 5 of a design; OSH Park makes them in threes) | `boards/proximity-rollover-switch-tht/out/proximity-rollover-switch-tht-gerbers.zip` |

## 2. Parts, all hand-soldered: `bom/prox-tht-bom.csv`

Every part is through-hole, on a 2.54 mm grid or wider. Buy = Need plus spares; resistors and
capacitors in tens. Header pins come as 40-pin strips (5 pins a board).

| Buy | Need | Part | MPN (example) | LCSC | Refs | Note |
|---|---|---|---|---|---|---|
| 20 | 10 | 1nF C0G | FG18C0G1H102JNT06 | C1623153 | C1,C2 | TDK 1 nF 50 V C0G, 2.5 mm pitch: the tank (C0G drifts least) |
| 20 | 10 | 470nF | FG18X7R1H474KRT00 | ? | C3,C4 | TDK 470 nF 50 V X7R, 2.5 mm pitch: 78L05 in and out |
| 20 | 15 | 100nF | 178MU0006 | C5632430 | C5-C7 | KNSCHA 100 nF 50 V X7R (LCSC C5632430), or any 100 nF 50 V X7R, 2.5 mm pitch |
| 12 | 10 | 1N5819 | 1N5819 | C2474 | D1,D2 | 1 A 40 V Schottky, upright |
| 6 | 5 | LED red 3 mm | 204-10SDRD/S530-A3-L | C84774 | D4 | Everlight red diffused 3 mm, or any 3 mm red: ball seen |
| 6 | 5 | XT30 male (12 V IN) | XT30UPB-M | C428721 | J1 | Amass, vertical PCB |
| 6 | 5 | XT30 female (12 V OUT) | XT30UPB-F | C108769 | J2 | Amass, vertical PCB |
| 6 | 5 | SW, GND | B2B-XH-A | C158012 | J4 | JST XH 2-pin vertical |
| 1 strip | 25 pins | PROG | PREC040SAAN-RC | C4355043 | J5 | 5 pins cut from a 40-pin 2.54 mm strip (Sullins), or any: GND, 5V, UPDI, TX, RX |
| 6 | 5 | 2N7000 | 2N7000TA | C107290 | Q1 | onsemi N-MOSFET 60 V, TO-92 (S-G-D): pulls SW low |
| 10 | 5 | 1M | MFR-12FTF52-1M | C1369542 | R2 | Yageo 1/6 W metal film, upright |
| 20 | 10 | 1k | MFR-12FTF52-1K | C1371015 | R3,R9 | Yageo 1/6 W metal film, upright |
| 10 | 5 | 100k | MFR-12FTF52-100K | C1369800 | R8 | Yageo 1/6 W metal film, upright |
| 6 | 5 | AVR32DA28 | AVR32DA28-I/SP | C3235566 | U1 | Microchip, 28-pin DIP; AVR64DA28 / AVR128DA28 fit too |
| 6 | 5 | 74HCU04 | SN74HCU04N | C2867641 | U2 | TI unbuffered hex inverter, DIP-14: the oscillator |
| 6 | 5 | 78L05 | L78L05ACZ | C57900 | U3 | ST 5 V 100 mA, TO-92 (OUT-GND-IN) |
| 6 | 5 | JST XH 2-pin housing | XHP-2 | C144401 | J4 plug | JST; the plug for J4 (SW, GND) |
| 12 | 10 | JST XH crimp contact | SXH-001T-P0.6 | C140573 | J4 plug | JST, 26-22 AWG; spares for bad crimps |

The sensing coil is etched on the board, and its centre link (NT1) is two plated holes joined in
copper: nothing to buy or fit for either.

## 3. Wiring, mounting and programming

| Qty | Item | Note |
|---|---|---|
| 5 | XT30 lead, male–female | 12 V chain: one from the 12 V supply to the first board, then one board to the next; 18–20 AWG, length to suit |
| 1 | Hook-up wire, 22–24 AWG, 2 colours | J4 to the switch board input and GND, length to suit |
| 20 | #4 × ⅜" pan-head wood screw | 4 a board; no longer than ⅜" or it comes through ½" ply |
| 1 | USB-serial adapter (CH340, CP2102 or FTDI), 3.3 or 5 V | programs the AVR over UPDI and shows live readings; one for every board |
| 1 | 1 kΩ resistor and 4 jumper leads (female) | the UPDI lead: adapter TX through 1 kΩ to UPDI, adapter RX straight to UPDI (firmware/prox-tht/README.md) |

Each board takes one switch-board input (SW to the input, GND to GND); the node's pull-up
sets the current. 12 V draw is a few mA a board.
