# Proximity rollover switch rev A: pre-order review (2026-12-27)

Every board gets this before it is ordered: fire and safety, fuses and overvoltage, then every
part, pin and net. ERC and DRC only prove the wiring and spacing; this is the rest. Each line is
**OK** (checked, with the source), **FIXED** (changed in this review), **OPEN** (must be done
before ordering) or **RISK** (accepted, with the reason).

Sources: CH32X035 datasheet V2.2 (WCH, from LCSC C7437027), HT75xx-1 datasheet rev 2.81
(Holtek), BHFUSE BSMD1206 series datasheet, SMAJ series datasheet (MDD), KiCad 10 symbols.

## 1. Fire and safety

The board sits under a wooden playfield, so the question is: what can get hot, and what stops it.

| # | Item | Result |
|---|---|---|
| 1.1 | **12 V chain passing through** (every board downstream draws through it) | **FIXED.** Was 0.2 mm router tracks. Now a 1.2 mm hand-drawn track on the top, J1 to J2 (about 2.5 A for a 10 °C rise in 1 oz copper), so it stays cool up to the upstream 1.1 A PTC's trip current. The back pour stays whole. |
| 1.2 | **Where the chain may be fed** | **FIXED** (README): only from a fused or PTC output of 1.1 A or less (core power board NODE or 12 V AUX), never straight off a supply. |
| 1.3 | **A fault on the board itself** (cracked capacitor, solder bridge, failed regulator) | **FIXED.** F1, a 50 mA PTC (BSMD1206-005-60V), feeds everything on the board. Sustained fault power after F1 is under 12 V × 0.15 A = 1.8 W, spread over a part: warm, not a fire. Before this, a board fault was limited only by the upstream 1.1 A PTC (up to about 2 A) through a 1 A diode. |
| 1.4 | **Unfused copper left** | **OK.** Only J1, J2, the 1.2 mm track and F1's own 1 mm feed. A short there trips the upstream PTC. |
| 1.5 | **The coil** | **OK.** About 1–2 mA from a 3.3 V gate through 1 kΩ; not connected to 12 V. No heat. |
| 1.6 | **Board power at 12 V** | **OK.** About 11 mA × 12 V ≈ 0.13 W. Regulator: 0.08 W in SOT-89 (200 °C/W) ≈ 16 °C rise. |
| 1.7 | **SW wire shorted to a supply while the output is on** | **RISK.** Q1 (2N7002, SOT-23) would carry about 0.15 A at 12 V (≈ 1.8 W) and fail. The energy is bounded by the upstream PTC, and FR4 is flame-retardant. Needs a wiring fault; a fix (a stronger FET or current limit) costs more than the risk is worth on a test batch. Revisit for rev B. |

## 2. Fuses and overvoltage

| # | Item | Result |
|---|---|---|
| 2.1 | F1 rating vs the board's draw | **OK.** Hold 50 mA at 25 °C, 35 mA at 60 °C, 27 mA at 85 °C (datasheet derating table); the board draws about 11 mA. Resistance 3.6–50 Ω: at most 0.55 V lost. 60 V, 40 A interrupt rating. |
| 2.2 | **Wrong voltage on the chain** (e.g. 48 V coil power by mistake) | **FIXED.** D3, SMAJ15A, now fitted (was not fitted) and moved after F1. It clamps; the current trips F1; the board survives. Before, 48 V would have reached the regulator (30 V maximum) and C3 (25 V). |
| 2.3 | Spikes on a long 12 V run | **FIXED** by the same D3. Clamp: 16.7 V minimum breakdown, 24.4 V at 16 A. Regulator maximum is 30 V; C3 is 25 V. |
| 2.4 | Reverse polarity (XT30 leads wired backwards) | **OK.** D1 blocks it; D3 conducts forward and trips F1. |
| 2.5 | USB and 12 V connected together | **OK.** D1 and D2 diode-OR: neither supply feeds the other. |
| 2.6 | 12 V sense input during overvoltage | **OK.** 100k / 10k from the fused side: 1.1 V at 12 V, 2.2 V at the TVS clamp; pin maximum is VDD + 0.3 V. |
| 2.7 | MCU supply | **OK.** 3.3 V; the datasheet requires 3.0–5.3 V with USB. Decoupling 10 µF + 100 nF (datasheet asks for 4.7 µF + 0.1 µF). |

## 3. Microcontroller pins (CH32X035G8U6, QFN-28)

| # | Item | Result |
|---|---|---|
| 3.1 | Pin numbers vs the datasheet's QFN-28 drawing | **OK.** 2 VDD, pad GND, 5 PA0, 7 PA2, 8 PA3, 9 PA4, 10 PA5, 24 PC19/SWCLK, 25 PC18/SWDIO, 26 PC16/D−, 27 PC17/D+. |
| 3.2 | **Oscillator into TIM2's external clock on PA2** | **OK.** The pin table lists `T2ET_5` on PA2; note 2: the suffix is the remap value. The PA0 fallback (`T2C1`, default mapping) is also confirmed. |
| 3.3 | TIM2 remap field position (AFIO_PCFR1 bits 20:18) | **OK.** ch32fun's CH32X035 header (`AFIO_PCFR1_TIM2_REMAP`, 0x001C0000) agrees with what the firmware writes. Not from WCH's reference manual, so PA0 still covers it if wrong. |
| 3.4 | **12 V sense on PA3, ADC channel 3** | **FIXED.** Datasheet note 3: channels 3, 7, 11 and 15 are missing on lots whose lot number has a 0 in the fifth digit from the end. The sense is now on PA4 (channel 4) and the output on PA3 (a digital output is unaffected). |
| 3.5 | **USB bootloader entry** | **OK.** Note 8: PC17 (D+) high at power-up enters it; BOOT pulls D+ up through 4.7 kΩ. |
| 3.6 | **D+ floating at power-up on 12 V with no USB** | **FIXED.** A floating PC17 could boot a board into the bootloader instead of the firmware. R12, 100 kΩ D+ to GND, holds it low; BOOT still wins (3.15 V through 4.7 kΩ), and the USB pull-up is unaffected. |
| 3.7 | Pins bonded together inside this package (PB1/PB5, PC10/PC17, PC11/PC16) | **OK.** None used. |
| 3.8 | Unused pins left floating | **FIXED.** The firmware pulls up every unused pin the package brings out (not PB5 or PC10/PC11, which share pads with used pins). |
| 3.9 | Clock accuracy vs detection | **OK.** The internal 48 MHz clock drifts up to ±2.6 % over −40–85 °C. Warm-up drift is a few ppm a second; the baseline time constant is about 4 s and the drift test passes at 50 ppm/s. |

## 4. Every other part

| Ref | Part | Check | Result |
|---|---|---|---|
| U2 | 74LVC1G04 (SOT-23-5) | Pins 2 A, 3 GND, 4 Y, 5 VCC, 1 NC; 3.3 V | **OK.** Oscillation margin: needs a gain of about 0.7 at 1.7 MHz (C1 = C2 = 1 nF, coil about 16 µH, about 5 Ω); far exceeded. Tank swing about ±1.2 V around 1.65 V, inside the rails. |
| U3 | HT7533-1 (SOT-89) | Pins 1 GND, 2 VIN, 3 VOUT; 30 V in; 100 mA | **OK.** |
| C1, C2 | 1 nF C0G 50 V | Tank | **FIXED** earlier (were X7R). |
| C3 | 10 µF 25 V X5R | VIN | **OK** with D3 fitted (24.4 V clamp). |
| C4–C6 | 10 µF, 100 nF | 3.3 V | **OK.** |
| D1, D2 | SS14 | 40 V 1 A; cathode on VIN | **OK.** |
| D3 | SMAJ15A | Cathode on 12V_F | **FIXED** (fitted, after F1). |
| D4, R9 | red LED, 1 kΩ | about 1.4 mA from 3.3 V | **OK.** |
| F1 | BSMD1206-005-60V | see 2.1 | **FIXED** (new). |
| Q1, R8 | 2N7002, 100 kΩ | G/S/D = 1/2/3; Vgs(th) at most 2.5 V, driven at 3.3 V; 2.5 mA load | **OK.** See 1.7. |
| R1 | 0 Ω | Coil centre link | **OK.** |
| R2, R3, R5 | 1 MΩ, 1 kΩ, 100 Ω | Oscillator bias, drive, MCU input | **OK.** |
| R4, R12 | 4.7 kΩ, 100 kΩ | BOOT, D+ hold-down | **FIXED** (R12 new). |
| R6, R7 | 5.1 kΩ | USB-C sink | **OK.** |
| R10, R11 | 100 kΩ, 10 kΩ | 12 V sense from 12V_F | **FIXED** (was on the unfused side). |
| J1, J2 | XT30 male IN, female OUT | The live side is always the shrouded female | **OK.** |
| J3 | USB-C 16-pin | D+/D− on A6/B6, A7/B7 | **OK.** No ESD diodes: **RISK**, bench use only. |
| J4 | JST XH 2-pin | SW, GND | **OK.** |
| J5 | SWD pads | Not fitted | **OK.** |

## 5. Assembly (JLC)

| # | Item | Result |
|---|---|---|
| 5.1 | Stock | **OK** (2026-12-27): every part in stock, the MCU about 5,000. |
| 5.2 | Extended parts (a fee each) | CH32X035, 74LVC1G04, USB-C, 1 nF C0G, the PTC, SMAJ15A: six, about $18 an order. No basic-part equivalent found for the C0G, PTC or TVS. |
| 5.3 | Rotations and pin 1 | **OPEN.** Check in JLC's preview before paying: U1, U2, U3, Q1, J3, D1–D4, F1. |
| 5.4 | Through-hole parts | J1, J2, J4 fitted by hand (or by JLC for a fee). |

## 6. Firmware

| # | Item | Result |
|---|---|---|
| 6.1 | Pins match the board | **FIXED.** Output PA3, 12 V sense PA4 / channel 4, oscillator PA2 then PA0. |
| 6.2 | **Compiled** | **OK** (2026-12-27): Homebrew `riscv64-unknown-elf-gcc` 16.1, ch32fun at the pinned revision. 9.5 KB of 62 KB flash, 0.8 KB of 20 KB RAM; no warnings from our files with `-Wall -Wextra`. Not yet run on a chip. |
| 6.3 | Detection logic | **OK.** Tested on a computer: 74 checks pass. |

## Before ordering

1. Check rotations in JLC's preview (5.3).
