# Node firmware

One firmware for every node board (ESP32-S3 DevKitC-1 N16R8), in C on ESP-IDF. The protocol it
speaks is in [PROTOCOL.md](PROTOCOL.md), including the safety rules the firmware enforces
whatever the host sends.

Status: **v0, not yet run on a board.** The core logic is tested on a computer (below); the
ESP-IDF build has not been compiled or flashed yet.

## Layout

```
components/vk_core/   the node's logic with no hardware in it: framing, coil limits, debounce,
                      rules, the protocol handler. Tested on a computer.
main/main.c           the hardware layer: pins, switch scan, PWM, USB, the 1 ms control loop
test/                 host tests for vk_core (one per safety rule, and more)
PROTOCOL.md           protocol v0
version.txt           the firmware version (the node reports it in IDENT)
```

On the node, core 1 runs the 1 ms control loop (messages, switch scan, rules, coil limits, outputs,
watchdog) and core 0 reads USB, so a slow or noisy host never delays the loop.

## Test on a computer

Needs only a C compiler (clang or gcc):

```sh
make -C firmware/test          # builds with UndefinedBehaviorSanitizer and runs every check
```

Add AddressSanitizer with `make -C firmware/test SAN=address,undefined` where it works (on some
macOS setups it hangs at startup, even on an empty program).

## Build for the node

Install ESP-IDF v5.4 or later once (about 2 GB):

```sh
mkdir -p ~/esp && cd ~/esp
git clone -b v5.4.1 --recursive https://github.com/espressif/esp-idf.git
~/esp/esp-idf/install.sh esp32s3
```

Then, in each new terminal:

```sh
. ~/esp/esp-idf/export.sh
cd firmware && idf.py build
```

## Flash over USB

Plug the dev board in by its **USB** port (not UART). With a build in `firmware/build`:

```sh
python3 -m pip install esptool pyserial    # once
python3 tools/flash.py                     # find the node, flash it, check the version it reports
python3 tools/flash.py --info              # just ask a node what it runs
python3 tools/flash.py --merge vukery-node-0.1.0.bin   # one-file release image
python3 tools/flash.py vukery-node-0.1.0.bin           # flash a release image
```

The node refuses to restart into the bootloader while armed. If esptool can't connect, hold BOOT,
tap RESET, let go of BOOT, and run it again.

## What v0 does and doesn't do yet

- **Done:** protocol framing; every safety rule in PROTOCOL.md; drivers with pulse, pulse + hold,
  and hard limits; rules (pulse, pulse + hold, pulse with end-of-stroke cancel); switch debounce
  and events; the hardware watchdog toggle; node number from the DIP switch; board ID; USB;
  reboot into the bootloader; ARM must name this node and its board, or the node stays off;
  bench mode (a driver board's BENCH switch runs a saved profile with no host, PROTOCOL.md rule 7).
- **RUN light:** solid when armed, 2 Hz when the host is heard, 0.5 Hz when waiting for a host,
  long on and short off in bench mode, with a short blip for frames arriving.
- **PWM:** a channel that may hold gets one of the ESP32-S3's 8 PWM channels (and one of 4
  frequencies). A ninth such channel is refused (`NAK busy`). A pulse-only channel is a plain pin,
  so its pulse is always at full power.
- **Not yet:** the CAN chain (frames for other nodes are dropped), LED chains, servos, and a
  scan faster than 1 kHz.
- **At power-on**, before the firmware runs, the ESP32-S3 boot ROM prints on GPIO 43 (P5). EN is
  off then (the watchdog isn't running yet), so the driver boards' gate drivers are unpowered,
  but don't wire anything to P5 that would act on those pulses with EN off.
