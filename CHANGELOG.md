# Changelog

One entry per board revision. A revision is fixed once released to `production/`.

## Unreleased

- **switch-board rev A:** 75 × 50 mm; RJ45 (7 switches + ground) to 11 screw terminals; opto
  terminals (12 V in/out, 2 emitters with resistor spots).
- **rgb-board rev A:** 75 × 50 mm; SN74HCT241N buffer enabled by EN; 4 channels with servo
  header and strip pads; 5 A PTC; XT30 IN/OUT.
- **driver-board rev A:** 75 × 50 mm; 4 × IRL540N, 2 × MIC4427 on EN, UF4007 flyback, 5×20 fuse,
  XT60 IN/OUT, 8 terminals; power hand-routed, logic autorouted.
- **node-board rev A:** 100 × 100 mm; ESP32-S3 DevKitC-1 in sockets (rows 25.4 mm, to measure);
  4 switch jacks read at 12 V by chained CD4021Bs (+ node-number DIP); 5 universal jacks with
  330 Ω series and a PTC-limited EN switch each; CD4538 watchdog and enable loop; MCP2562 CAN;
  12 V in on XT30, R-78E 5 V; no power on the chain.
- **core-power-board rev A:** 100 × 100 mm; COIL IN and LOGIC IN with 5×20 fuse, 1.5KE68A TVS
  and NTC each; coil bank 2 × 10,000 µF 80 V; IRFB4110 high-side coin-door interlock (PC817 +
  isolated TME 1212S gate supply, JP1 bypass) and COIL ON contact; 2 fused XT60 coil outputs;
  48 V out / 12 V in for a module; 3 XT30 node feeds and a 12 V terminal on PTCs; 5×20-fused
  XT60 to the rails board; 3-way ground block. Power hand-routed, the rest autorouted.
  A red light after each coil-output fuse (OUT 1, OUT 2).
- **rails-board rev A:** 100 × 100 mm; 12 V in on XT60, three LM2596T-ADJ bays (5 V LEDs on
  XT30, 6.3 V GI on XT60, 5 V servos on a terminal, ~3 A each); 48 V in on a fused terminal and an
  LM2576HVT-ADJ bay for 24 V (~3 A) with its 220 uH toroid clamped in the middle; 5×20-fused
  12 V out on XT60; MF-R400 PTC, light and test point on each output. Autorouted with net
  classes, regulator nets on the top layer.
- **proximity-rollover-switch rev A:** 86 × 33 mm, JLC-assembled; etched 28 mm two-layer spiral
  in a 74HC04 Pierce oscillator with 2.2 nF C0G tank capacitors (JLC basic), counted by a CH32X035 (TIM2 on PA2,
  PA0 fallback); 12 V straight through on a 1.2 mm track between XT30s, the board's own branch on
  a 50 mA PTC then an SMAJ15A TVS; HT7533 to 3.3 V; 2N7002 output on JST XH; no USB: SWD holes at
  2.54 mm for a WCH-LinkE (flashing, commands and live readings by debug printf), PC17 held low by
  100 kΩ. Every part but the micro and F1 is a JLC basic or preferred part. Pre-order review in
  `boards/proximity-rollover-switch/REVIEW.md`.
- **proximity-rollover-switch-tht rev A:** 98 × 33 mm; the SMT rollover switch's sensing, every
  part through-hole (87 joints): 74HCU04 Pierce oscillator on the etched 28 mm spiral (net tie at
  its centre), AVR32DA28 timing it in hardware (TCA0 counts, TCB0 captures at 24 MHz); 78L05 from
  12 V on XT30 IN/OUT; 2N7000 output on JST XH; 5-pin UPDI + serial header.
