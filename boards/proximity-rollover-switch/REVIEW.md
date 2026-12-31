# Proximity rollover switch rev A: pre-order review (2026-12-27; parts changed and USB removed 2026-12-30)

Every board gets this before it is ordered: fire and safety, fuses and overvoltage, then every
part, pin and net. ERC and DRC only prove the wiring and spacing; this is the rest. Each line is
**OK** (checked, with the source), **FIXED** (changed in this review), **OPEN** (must be done
before ordering) or **RISK** (accepted, with the reason).

Sources: CH32X035 datasheet V2.2 (WCH, from LCSC C7437027), HT75xx-1 datasheet rev 2.81
(Holtek), BHFUSE BSMD1206 series datasheet, SMAJ series datasheets (MDD; Hongjiacheng, from LCSC C19077535),
Samsung CL21C222JBFNNNE (LCSC C28260), Nexperia 74HC_HCT04 rev 6 (from LCSC C5590), ch32fun at the
pinned revision (minichlink's chip list, the CH32X035 debug printf example), JLC's parts library
(basic and preferred status), KiCad 10 symbols.

2026-12-30: USB-C taken off to save JLC's extended-part fee (every USB connector there is
extended). Gone with it: J3, R6, R7 (CC), D2 (USB power), SW1 and R4 (BOOT). A WCH-LinkE on the SWD
holes now flashes the board and carries its commands. U2 is now a 74HC04 (preferred) instead of a
74LVC1G04 (extended). Items below are updated to match.

## 1. Fire and safety

The board sits under a wooden playfield, so the question is: what can get hot, and what stops it.

| # | Item | Result |
|---|---|---|
| 1.1 | **12 V chain passing through** (every board downstream draws through it) | **FIXED.** Was 0.2 mm router tracks. Now a 1.2 mm hand-drawn track on the top, J1 to J2 (about 2.5 A for a 10 °C rise in 1 oz copper), so it stays cool up to the upstream 1.1 A PTC's trip current. The back pour stays whole. |
| 1.2 | **Where the chain may be fed** | **FIXED** (README): only from a fused or PTC output of 1.1 A or less (core power board NODE or 12 V AUX), never straight off a supply. |
| 1.3 | **A fault on the board itself** (cracked capacitor, solder bridge, failed regulator) | **FIXED.** F1, a 50 mA PTC (BSMD1206-005-60V), feeds everything on the board. Sustained fault power after F1 is under 12 V × 0.15 A = 1.8 W, spread over a part: warm, not a fire. Before this, a board fault was limited only by the upstream 1.1 A PTC (up to about 2 A) through a 1 A diode. |
| 1.4 | **Unfused copper left** | **OK.** Only J1, J2, the 1.2 mm track and F1's own 1 mm feed. A short there trips the upstream PTC. |
| 1.5 | **The coil** | **OK.** About 1–2 mA from a 3.3 V gate through 1 kΩ; not connected to 12 V. No heat. |
| 1.6 | **Board power at 12 V** | **OK** (redone 2026-12-30). About 15 mA at most (the micro, the 74HC04 gate biased mid-rail and driving the tank, the LED): 0.18 W. Regulator: (12 − 0.4 − 3.3) V × 15 mA ≈ 0.12 W in SOT-89 (200 °C/W) ≈ 25 °C rise. F1 holds 27 mA even at 85 °C. |
| 1.7 | **SW wire shorted to a supply while the output is on** | **RISK.** Q1 (2N7002, SOT-23) would carry about 0.15 A at 12 V (≈ 1.8 W) and fail. The energy is bounded by the upstream PTC, and FR4 is flame-retardant. Needs a wiring fault; a fix (a stronger FET or current limit) costs more than the risk is worth on a test batch. Revisit for rev B. |

## 2. Fuses and overvoltage

| # | Item | Result |
|---|---|---|
| 2.1 | F1 rating vs the board's draw | **OK.** Hold 50 mA at 25 °C, 35 mA at 60 °C, 27 mA at 85 °C (datasheet derating table); the board draws about 11 mA. Resistance 3.6–50 Ω: at most 0.55 V lost. 60 V, 40 A interrupt rating. |
| 2.2 | **Wrong voltage on the chain** (e.g. 48 V coil power by mistake) | **FIXED.** D3, SMAJ15A, now fitted (was not fitted) and moved after F1. It clamps; the current trips F1; the board survives. Before, 48 V would have reached the regulator (30 V maximum) and C3 (25 V). |
| 2.3 | Spikes on a long 12 V run | **FIXED** by the same D3. Clamp: 16.7 V minimum breakdown, 24.4 V at 16 A. Regulator maximum is 30 V; C3 is 25 V. |
| 2.4 | Reverse polarity (XT30 leads wired backwards) | **OK.** D1 blocks it; D3 conducts forward and trips F1. |
| 2.5 | Programmer's 3.3 V and 12 V connected together | **RISK.** Two 3.3 V regulators in parallel: the higher one feeds the board and the other's output, a few mA at most. The README and the flash tool say never both (3V3 lead only with `--power`, on a board without 12 V). On the programmer's 3.3 V alone, U3's output sits above its input: it may pass a little back into C3, and D1 keeps that off the 12 V line. |
| 2.6 | 12 V sense input during overvoltage | **OK.** 100k / 10k from the fused side: 1.1 V at 12 V, 2.2 V at the TVS clamp; pin maximum is VDD + 0.3 V. |
| 2.7 | MCU supply | **OK.** 3.3 V, inside the datasheet's 3.0–5.3 V. Decoupling 10 µF + 100 nF (datasheet asks for 4.7 µF + 0.1 µF). |

## 3. Microcontroller pins (CH32X035G8U6, QFN-28)

| # | Item | Result |
|---|---|---|
| 3.1 | Pin numbers vs the datasheet's QFN-28 drawing | **OK.** 2 VDD, pad GND, 5 PA0, 7 PA2, 8 PA3, 9 PA4, 10 PA5, 24 PC19/SWCLK, 25 PC18/SWDIO, 26 PC16/D−, 27 PC17/D+. |
| 3.2 | **Oscillator into TIM2's external clock on PA2** | **OK.** The pin table lists `T2ET_5` on PA2; note 2: the suffix is the remap value. The PA0 fallback (`T2C1`, default mapping) is also confirmed. |
| 3.3 | TIM2 remap field position (AFIO_PCFR1 bits 20:18) | **OK.** ch32fun's CH32X035 header (`AFIO_PCFR1_TIM2_REMAP`, 0x001C0000) agrees with what the firmware writes. Not from WCH's reference manual, so PA0 still covers it if wrong. |
| 3.4 | **12 V sense on PA3, ADC channel 3** | **FIXED.** Datasheet note 3: channels 3, 7, 11 and 15 are missing on lots whose lot number has a 0 in the fifth digit from the end. The sense is now on PA4 (channel 4) and the output on PA3 (a digital output is unaffected). |
| 3.5 | USB bootloader | **OK.** Not used now (no USB). Note 8: PC17 high at power-up enters it, so 3.6 still matters. |
| 3.6 | **PC17 floating at power-up** | **FIXED.** A floating PC17 could start the USB bootloader instead of the firmware. R12, 100 kΩ PC17 to GND, holds it low. The firmware leaves PC17 and PC10 (same pad) alone. |
| 3.7 | Pins bonded together inside this package (PB1/PB5, PC10/PC17, PC11/PC16) | **OK.** None used. |
| 3.8 | Unused pins left floating | **FIXED.** The firmware pulls up every unused pin the package brings out (not PB5 or PC10/PC11, which share pads with used pins). |
| 3.10 | **Flashing and commands over SWD** | **OK.** SWDIO PC18 (pin 25) and SWCLK PC19 (pin 24) to J5. minichlink lists the CH32X035 (chips.c), and ch32fun has a debug printf example for it (`examples_x035/debugprintfdemo`). Not yet tried on a chip. |
| 3.9 | Clock accuracy vs detection | **OK.** The internal 48 MHz clock drifts up to ±2.6 % over −40–85 °C. Warm-up drift is a few ppm a second; the baseline time constant is about 4 s and the drift test passes at 50 ppm/s. |

## 4. Every other part

| Ref | Part | Check | Result |
|---|---|---|---|
| U2 | 74HC04D (SO-14), Nexperia | Gate 1: 1A pin 1 (COIL_A), 1Y pin 2 (OSC_Y); GND 7, VCC 14; inputs 3, 5, 9, 11, 13 to GND, outputs 4, 6, 8, 10, 12 open (datasheet pin table) | **OK** (2026-12-30; was 74LVC1G04, extended). 2.0–6.0 V supply, so 3.3 V is inside it. About 1.2 MHz with C1 = C2 = 2.2 nF, coil about 16 µH, about 5 Ω: the network through R3 feeds back 0.42 of the output, so the inverter needs a gain of about 2.4; a buffered HC gate has far more. Tank swing about ±0.9 V around 1.65 V, inside the rails; its slope at the threshold, about 150 ns/V, is inside the datasheet's input transition limit (139 ns/V at 4.5 V, 625 ns/V at 2 V). Propagation delay about 15 ns at 3.3 V (25 ns at 2 V, 9 ns at 4.5 V, typical): about 2 % of the period, so a small, slow shift with temperature, which the baseline follows. |
| U3 | HT7533-1 (SOT-89) | Pins 1 GND, 2 VIN, 3 VOUT; 30 V in; 100 mA | **OK.** |
| C1, C2 | 2.2 nF C0G 50 V, 0805 | Tank | **FIXED** (2026-12-30): were 1 nF C0G 0603 (extended, a fee); 2.2 nF C0G is a JLC basic part. The oscillator drops from about 1.8 to about 1.2 MHz: the firmware measures it at start-up (`prox.c`) and sets its counts from that, so samples still take 0.5 ms at the same resolution. A ball still changes the coil about as much (eddy currents in the steel at either frequency). Earlier: were X7R. |
| C3 | 10 µF 25 V X5R | VIN | **OK** with D3 fitted (24.4 V clamp). |
| C4–C6 | 10 µF, 100 nF | 3.3 V | **OK.** |
| D1 | SS14 | 40 V 1 A; cathode on VIN | **OK.** (D2, the USB power diode, gone.) |
| D3 | SMAJ15A (Hongjiacheng) | Cathode on 12V_F | **FIXED** (fitted, after F1). Maker changed 2026-12-30 (MDD C113958 to Hongjiacheng C19077535, a JLC preferred part): same ratings in its datasheet, 15 V stand-off, 16.7–18.5 V breakdown, 24.4 V clamp at 16.4 A, 400 W, 1 W steady; cathode band; SMA. |
| D4, R9 | red LED, 1 kΩ | about 1.4 mA from 3.3 V | **OK.** |
| F1 | BSMD1206-005-60V | see 2.1 | **FIXED** (new). |
| Q1, R8 | 2N7002, 100 kΩ | G/S/D = 1/2/3; Vgs(th) at most 2.5 V, driven at 3.3 V; 2.5 mA load | **OK.** See 1.7. |
| R1 | 0 Ω | Coil centre link | **OK.** |
| R2, R3, R5 | 1 MΩ, 1 kΩ, 100 Ω | Oscillator bias, drive, MCU input | **OK.** |
| R12 | 100 kΩ | PC17 hold-down | **FIXED** (new; kept when USB went). R4 and the BOOT button went with USB. |
| R10, R11 | 100 kΩ, 10 kΩ | 12 V sense from 12V_F | **FIXED** (was on the unfused side). |
| J1, J2 | XT30 male IN, female OUT | The live side is always the shrouded female | **OK.** |
| J4 | JST XH 2-pin | SW, GND | **OK.** |
| J5 | SWD holes, 2.54 mm | 1 3V3, 2 SWDIO, 3 SWCLK, 4 GND; not fitted (a header or held leads) | **OK.** Leads from the WCH-LinkE only while flashing or setting up; no ESD protection, bench use: **RISK** accepted. |

## 5. Assembly (JLC)

| # | Item | Result |
|---|---|---|
| 5.1 | Stock | **OK** (2026-12-27): every part in stock, the MCU about 5,000 (3,700 on 2026-12-30). New parts (2026-12-30): C28260 about 212,000, C19077535 about 3,300 (backup: SMBJ15A, C19077569, preferred, needs an SMB footprint), C5590 about 145,000. |
| 5.2 | Extended parts (a fee each) | CH32X035 and the PTC: two, about $6 an order (was six, $18). Order with **Economic** assembly: preferred extended parts carry no fee there. Checked 2026-12-30: the tank is now a basic part, the TVS and U2 preferred ones, USB gone (no USB connector at JLC is basic or preferred); no resettable fuse is basic or preferred, and the preferred micros either cost more than the fee saves or need a firmware rewrite (STM8S003). |
| 5.3 | Rotations and pin 1 | **OPEN.** Check in JLC's preview before paying: U1, U2, U3, Q1, D1, D3, D4, F1. |
| 5.4 | Through-hole parts | J1, J2, J4 fitted by hand (or by JLC for a fee). J5 left empty. |

## 6. Firmware

| # | Item | Result |
|---|---|---|
| 6.1 | Pins match the board | **FIXED.** Output PA3, 12 V sense PA4 / channel 4, oscillator PA2 then PA0. No USB code; PC16's pad pulled up as PC11, PC17 left to R12. |
| 6.2 | **Compiled** | **OK** (2026-12-30, v0.2.0): Homebrew `riscv64-unknown-elf-gcc` 16.1, ch32fun at the pinned revision. 6.9 KB of 62 KB flash, 0.9 KB of 20 KB RAM; no warnings from our files with `-Wall -Wextra`. Not yet run on a chip. |
| 6.3 | Detection logic | **OK.** Tested on a computer: 74 checks pass. |
| 6.4 | Replies never hold up the sensing | **FIXED.** ch32fun's debug printf waits for the programmer to take each 7 bytes; a live line would take tens of ms and overflow the 16 ms sample ring. Replies now go into a queue, sent 7 bytes at a time only when the debug buffer is free. With no programmer, the queue fills and new text is dropped. |
| 6.5 | Flash tool | **OK** in part: `tools/prox_flash.py` runs minichlink (built here, `make -C firmware/prox tool`) and stops with minichlink's own message when no programmer is found. Not yet run with a WCH-LinkE. |

## 7. Fresh pass (2026-12-30)

A second review from the generated files, after USB came off and U2 changed.

| # | Item | Result |
|---|---|---|
| 7.1 | **Parts too near the board edge** | **FIXED.** JLC's assembly terms want component bodies 2.5 mm or more from the edge. U2's leads were about 2.0 mm away and D3's body about 2.1 mm. U2 moved up and right, D3 up; R2 and R12 moved to make room. Now U2's pads are 2.55 mm from the edge (its body about 4 mm) and D3's pads 3.6 mm. |
| 7.2 | U2 decoupling | **FIXED.** C6 was about 12 mm from U2's VCC pin after U2 moved; now 2.2 mm. |
| 7.3 | U2's ground pads in the pour | **FIXED.** Pin 13 had one thermal spoke (DRC); U2's ground pads now join the pour solid, as C4 and R11 already did. |
| 7.4 | Every pad's net against the schematic | **OK.** Read from the finished board for U1, U2, U3, D1, D3, F1, Q1, R2, R12, C6 and J5; ERC, DRC (with schematic parity) clean. |
| 7.5 | JLC files | **OK.** 23 parts placed, all with an LCSC number; parts list and placement file agree (17 lines). Every part a basic or preferred one but the CH32X035 and F1. |
| 7.6 | Fabrication limits | **OK.** Narrowest track 0.15 mm, vias 0.3 mm drill on 0.6 mm, clearance 0.2 mm: inside JLC's standard 2-layer limits. The CH32X035's 0.4 mm pitch is Economic assembly's limit, so it is allowed, with no margin. |
| 7.7 | **Coil, from its geometry** | **OK.** Summed self and mutual inductance of the 32 turns (elliptic-integral formula, checked against a direct integral): 16.6 µH, 3.0 Ω DC, 1.18 MHz with 2 × 2.2 nF. Matches the figures in U2's check. |
| 7.8 | Oscillator margin, earlier figure | **OK.** The 12-27 review's "gain of about 0.7" could not be reproduced; the circuit model behind U2's check gives 1.6 for the old 1 nF tank and 2.4 for this one. Either is far inside a buffered gate's gain. To measure on rev A: the oscillator starts and the frequency shows about 1.2 MHz in `info`. |
| 7.9 | **Ball signal, estimated** | **RISK** (firmware, not the board). The ball as a conducting sphere in the coil's field: about 2,900 ppm centred under 12.7 mm of ply (3,300 under 12 mm), 68 % of that 10 mm off centre. A ball in the **next lane** reads about 200 ppm at 30 mm centre to centre and 100 ppm at 35 mm. The firmware's threshold floor is 150 ppm, so a ball in a lane 30 mm away could trigger it. `thr` raises it, but is lost at restart: before boards go into a game, save the threshold on the board (or raise the default floor) from rev A's measurements. A rough model: steel's permeability lowers these a little. |
| 7.10 | SW output on a long wire | **RISK.** Q1 (60 V) has no clamp of its own against spikes picked up on a long run beside coil wiring; the node's pull-up and input set the level. Same as the other switch inputs; watch on rev A. |
| 7.11 | Steel screws near the coil | **OK.** The coil-end holes are 3.6 mm outside the outer turn. A fixed screw only moves the baseline, which the board calibrates out. |

## Before ordering

1. Upload the files built after this pass (7.1 moved parts): `out/` as built on 2026-12-30.
2. Check rotations in JLC's preview (5.3).
3. Have a WCH-LinkE for flashing (about $5; not needed to order the boards).
