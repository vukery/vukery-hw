# Proximity rollover switch firmware

Firmware for the [proximity rollover switch](../../boards/proximity-rollover-switch/) (WCH
CH32X035G8U6), in C on [ch32fun](https://github.com/cnlohr/ch32fun) (MIT), which `make deps`
fetches at a fixed version.

Status: **v0.2.0, not yet run on a board.** The detection logic is tested on a computer; the
chip code compiles (Homebrew `riscv64-unknown-elf-gcc` 16.1, 6.9 KB of 62 KB flash) but has not
run. v0.2.0 drops USB: the board has none now, and a WCH-LinkE does flashing and commands.

## What it does

- **Times the oscillator:** TIM2 counts the coil oscillator on PA2 (its external clock input, with
  TIM2 remap 5). The board also wires the oscillator to PA0 (TIM2 CH1 with no remap): if PA2 counts
  nothing, the firmware counts on PA0 in external clock mode 1 instead, and `info` says which. At start it measures the oscillator for 1 ms and picks a cycle count for 2,000
  samples a second; each sample is the time of that many cycles against the 48 MHz clock.
- **Detects the ball** ([prox_sense.c](prox_sense.c)): sums the last 4 samples (2 ms), follows a
  slow baseline (slower toward the ball side than away from it), learns the noise, and reports a
  ball 3 steps above the threshold, released 10 steps below half of it. The threshold is 8 x the
  mean noise, but never under 150 ppm.
- **Never misses a fast ball:** the output stays on for at least 20 ms.
- **Fails open:** no oscillator, or a reading 10 % off the baseline for 0.1 s, turns the output off
  and calibrates again. A ball held for 20 s is taken as the new baseline (steel left on it, say).
- **Calibrates on its own:** at power-on it waits 50 ms, then averages a quarter-second of steady
  readings. A ball rolling past during that starts the average again.
- **LED:** on with a ball; a fast blink while calibrating; a slow blink with no oscillator.
- **Watchdog:** about half a second.

## Commands (through the programmer)

Commands and replies go through the WCH-LinkE on the SWD holes, by ch32fun's debug printf
(`minichlink -T` is the terminal). Replies are queued and sent a few bytes at a time when the
programmer takes them, so a slow terminal never holds up the sensing. One command per line:

| Command | Does |
|---|---|
| `info` | version, oscillator frequency, cycles per sample, threshold |
| `live` / `quiet` | ten lines a second of signal, peak, threshold, noise, ball, counters and the 12 V line, or stop |
| `recal` | calibrate again (nothing over the coil) |
| `thr <ppm>` | the lowest threshold, 20 to 60000, until the next restart |

`python3 tools/prox_flash.py --live` shows the live readings without a terminal program. Use them
while mounting: roll a ball over the spot and see the peak against the threshold.

## Test on a computer

```sh
make -C firmware/prox test
```

## Build

Install once (about 1 GB): the xPack RISC-V GCC, which has the C library headers ch32fun needs.
Download the build for your computer from
https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases, unpack it, and put its `bin`
on your PATH. On a Mac, Homebrew's `riscv64-unknown-elf-gcc` works too (ch32fun's default; tested
with GCC 16.1). Then:

```sh
make -C firmware/prox deps     # once: fetches ch32fun
make -C firmware/prox          # builds firmware/prox/prox.bin
```

## Flash through a WCH-LinkE

The programmer is a WCH-LinkE (about $5), in its default RISC-V mode. Build ch32fun's
`minichlink` (MIT) once; it needs libusb (`brew install libusb` on a Mac). The flash tool runs it
as a separate program.

```sh
make -C firmware/prox tool              # once: builds minichlink
python3 tools/prox_flash.py             # flash prox.bin, restart it, ask what it runs
python3 tools/prox_flash.py --info      # ask a board what it runs
python3 tools/prox_flash.py --power     # the same, powering the board from the programmer
```

Wiring, board to programmer: DIO to SWDIO, CLK to SWCLK, GND to GND. Power the board from its
12 V, or with `--power` from the programmer's 3V3 (join 3V3 to 3V3 too), never both. Every board
flashes the same way, new or not. One board at a time.

## Not yet

- Settings saved on the board (the threshold set with `thr` is lost at restart). Needed before boards
  go into a game: a ball in the next lane may read above the 150 ppm floor (board review 7.9).
- Timing the oscillator in hardware (a second timer capturing TIM2's update) instead of in the
  interrupt, if the readings show interrupt jitter.
