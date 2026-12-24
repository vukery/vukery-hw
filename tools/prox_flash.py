#!/usr/bin/env python3
"""Flash a proximity rollover switch over USB-C, then check what it runs. MIT.

    python3 tools/prox_flash.py                 # flash firmware/prox/prox.bin to the board plugged in
    python3 tools/prox_flash.py prox-0.1.0.bin  # flash a given image
    python3 tools/prox_flash.py --info          # just ask the board what it runs
    python3 tools/prox_flash.py --live          # show its live readings (Ctrl-C to stop)

Needs pyserial (python3 -m pip install pyserial) and wchisp, the WCH USB flashing program
(https://github.com/ch32-rs/wchisp; `cargo install wchisp`, or a release binary on your PATH).
This tool runs wchisp as a separate program; it contains none of its code.

A board with our firmware restarts into its USB bootloader when asked. A new board, or one whose
firmware does not answer: unplug it, hold BOOT, plug it in, let go of BOOT, then run this.
Plug in one board at a time.
"""
import argparse
import pathlib
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_BIN = ROOT / 'firmware' / 'prox' / 'prox.bin'

# Our firmware's USB ID (usb_config.h) and product name; the chip's bootloader shows as WCH's ID.
PROX_ID = (0x1209, 0x0001)
PROX_PRODUCT = 'vukery prox'


def serial_mod():
    try:
        import serial
        import serial.tools.list_ports
        return serial
    except ImportError:
        sys.exit('Needs pyserial: python3 -m pip install pyserial')


def find_ports():
    serial = serial_mod()
    out = []
    for p in serial.tools.list_ports.comports():
        if (p.vid, p.pid) == PROX_ID and PROX_PRODUCT in (p.product or p.description or ''):
            out.append(p.device)
    return out


def pick_port(want):
    if want:
        return want
    ports = find_ports()
    if len(ports) > 1:
        sys.exit('More than one rollover switch plugged in (%s): pick one with --port.' % ', '.join(ports))
    return ports[0] if ports else None


def command(port, cmd, wait=1.0):
    """Send one command line; return the lines that come back within `wait` seconds."""
    serial = serial_mod()
    with serial.Serial(port, 115200, timeout=0.1) as s:
        s.reset_input_buffer()
        s.write((cmd + '\n').encode())
        lines, buf, end = [], b'', time.time() + wait
        while time.time() < end:
            buf += s.read(256)
            while b'\n' in buf:
                ln, buf = buf.split(b'\n', 1)
                ln = ln.decode(errors='replace').strip()
                if ln:
                    lines.append(ln)
        return lines


def info(port):
    for ln in command(port, 'info'):
        if ln.startswith('vukery-prox'):
            return ln
    return None


def wchisp(*args):
    exe = shutil.which('wchisp')
    if not exe:
        sys.exit('wchisp not found. Install it (cargo install wchisp, or a release binary from\n'
                 'https://github.com/ch32-rs/wchisp) and put it on your PATH.')
    cmd = [exe, *args]
    print('$', ' '.join(cmd))
    return subprocess.call(cmd)


def bootloader_present():
    exe = shutil.which('wchisp')
    if not exe:
        return False
    # `wchisp info` fails when no chip is in its bootloader.
    r = subprocess.run([exe, 'info'], capture_output=True, text=True)
    return r.returncode == 0


def wait_for(pred, seconds):
    end = time.time() + seconds
    while time.time() < end:
        v = pred()
        if v:
            return v
        time.sleep(0.4)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('image', nargs='?', default=str(DEFAULT_BIN), help='firmware image (.bin or .hex)')
    ap.add_argument('--port', help='serial port of the board (found by its USB ID if left out)')
    ap.add_argument('--info', action='store_true', help='only ask the board what it runs')
    ap.add_argument('--live', action='store_true', help='show live readings')
    a = ap.parse_args()

    port = pick_port(a.port)
    if a.info:
        if not port:
            sys.exit('No rollover switch with our firmware found on USB.')
        print(info(port) or 'The board did not answer.')
        return
    if a.live:
        if not port:
            sys.exit('No rollover switch with our firmware found on USB.')
        serial = serial_mod()
        with serial.Serial(port, 115200, timeout=0.2) as s:
            s.write(b'live\n')
            try:
                while True:
                    ln = s.readline().decode(errors='replace').strip()
                    if ln:
                        print(ln)
            except KeyboardInterrupt:
                s.write(b'quiet\n')
        return

    image = pathlib.Path(a.image)
    if not image.exists():
        sys.exit('%s not found: build it with `make -C firmware/prox` or give an image.' % image)

    if port:
        print('Found', info(port) or 'a board that did not answer', 'on', port)
        print('Restarting it into the bootloader...')
        try:
            command(port, 'boot', wait=0.3)
        except Exception:
            pass  # it went away mid-reply, as it should
    if not wait_for(bootloader_present, 8):
        sys.exit('No board in its bootloader. Unplug it, hold BOOT, plug it in, let go of BOOT, and run this again.')

    if wchisp('flash', str(image)) != 0:
        sys.exit('wchisp could not flash the board.')

    print('Waiting for the board to come back...')
    port = wait_for(lambda: pick_port(a.port), 10)
    if not port:
        sys.exit('Flashed, but the board did not come back on USB: unplug it and plug it in again, '
                 'then check with --info.')
    got = wait_for(lambda: info(port), 5)
    print('Running:', got or 'no answer')


if __name__ == '__main__':
    main()
