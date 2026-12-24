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
