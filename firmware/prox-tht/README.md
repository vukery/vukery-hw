# Proximity rollover switch firmware, through-hole board

Firmware for the [through-hole proximity rollover switch](../../boards/proximity-rollover-switch-tht/)
(Microchip AVR32DA28, 28-pin DIP, 5 V, internal 24 MHz clock), in plain C with avr-gcc and
avr-libc. The ball detection is shared with the SMT board: [../prox/prox_sense.c](../prox/prox_sense.c).

Status: **tht-0.1.0, not yet compiled or run on a board.** The detection logic is tested on a
computer at this board's timing (24 MHz, 8 samples summed) as well as the SMT board's.

## What it does

- **Times the oscillator in hardware:** PA2 feeds event channel 0; TCA0 counts its edges and
  overflows every `cycles` of them, chosen at start for 2,000 samples a second; the overflow event
  makes TCB0 (frequency mode, 24 MHz) capture and restart. The interrupt only collects captures.
- **Detects the ball** with the shared detector, summing 8 samples (4 ms): the same 10 ppm step as
  the SMT board's 4 samples at 48 MHz.
- **Fails open, calibrates on its own, LED and watchdog:** as on the SMT board (see
  [../prox/README.md](../prox/README.md)).

## Commands (serial, 115200 8N1, on the PROG header's TX/RX)

| Command | Does |
|---|---|
| `info` | version, oscillator frequency, cycles per sample, samples summed, threshold |
| `live` / `quiet` | ten lines a second of signal, peak, threshold, noise, ball and counters, or stop |
| `recal` | calibrate again (nothing over the coil) |
| `thr <ppm>` | the lowest threshold, 20 to 60000, until the next restart |

## Tools (install once)

```sh
brew tap osx-cross/avr && brew install avr-gcc   # avr-gcc and avr-libc with AVR DA support
brew install avrdude                             # 7.0 or newer: programs over UPDI with a serial adapter
python3 -m pip install pyserial                  # for `make live`
```

## Wiring the USB-serial adapter

Any USB-serial adapter (CH340, CP2102, FTDI), 3.3 or 5 V logic. To the board's PROG header:

| Adapter | PROG pin | For |
|---|---|---|
| GND | 1 GND | always |
| 5V | 2 5V | powers the board on the bench; leave off when it has 12 V |
| TX **through a 1 kΩ resistor** | 3 UPDI | programming |
| RX | 3 UPDI | programming |
| RX | 4 TX | live readings |
| TX | 5 RX | commands |

Programming uses the first three rows (TX and RX both to UPDI, TX through the resistor). For
live readings, move the two leads to TX and RX as in the last two rows.

## Build, program, watch

```sh
make -C firmware/prox-tht                                     # builds prox.hex
make -C firmware/prox-tht flash PORT=/dev/cu.usbserial-110    # programs the board over UPDI
make -C firmware/prox-tht live PORT=/dev/cu.usbserial-110     # live readings (Ctrl-C to stop)
make -C firmware/prox-tht test                                # the detection tests, on this computer
```

`ls /dev/cu.*` shows the adapter's port. The chip's fuses are left at Microchip's defaults.

## Not yet

- Settings saved on the board (the threshold set with `thr` is lost at restart).
- Brown-out detection set in the fuses.
