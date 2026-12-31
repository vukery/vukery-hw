#!/usr/bin/env python3
"""Flash a proximity rollover switch through a WCH-LinkE, then check what it runs. MIT.

    python3 tools/prox_flash.py                 # flash firmware/prox/prox.bin
    python3 tools/prox_flash.py prox-0.2.0.bin  # flash a given image
    python3 tools/prox_flash.py --info          # just ask the board what it runs
    python3 tools/prox_flash.py --live          # show its live readings (Ctrl-C to stop)
    python3 tools/prox_flash.py --power ...     # also power the board from the programmer's 3.3 V

Wiring: the board's SWD holes to the WCH-LinkE: DIO to SWDIO, CLK to SWCLK, GND to GND. Then
either 12 V on the board, or --power with the 3V3 hole to the programmer's 3V3 too (the board runs
from the programmer; the 12 V reading shows 0). Never both: leave the 3V3 lead off on 12 V. One
board at a time.

Needs minichlink, ch32fun's flashing program (MIT): `make -C firmware/prox deps tool` builds it
(it needs libusb: `brew install libusb` on a Mac). This tool runs it as a separate program.
"""
import argparse
import os
import pathlib
import select
import shutil
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_BIN = ROOT / 'firmware' / 'prox' / 'prox.bin'
BUILT = ROOT / 'firmware' / 'prox' / 'ch32fun' / 'minichlink' / 'minichlink'


def minichlink():
    if BUILT.exists():
        return str(BUILT)
    exe = shutil.which('minichlink')
    if exe:
        return exe
    sys.exit('minichlink not found: build it with `make -C firmware/prox deps tool` (needs libusb).')


def run(args):
    cmd = [minichlink(), *args]
    print('$', ' '.join(cmd))
    return subprocess.call(cmd)


def terminal(power, send, seconds=None, show=False):
    """Open minichlink's terminal, send each line in `send`, and collect what comes back for
    `seconds` (None: until Ctrl-C, printing as it arrives). Returns the lines."""
    args = [minichlink()] + (['-3'] if power else []) + ['-T']
    p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lines, buf = [], b''
    try:
        time.sleep(0.5)                       # let it find the programmer and attach
        try:
            for ln in send:
                p.stdin.write((ln + '\n').encode())
                p.stdin.flush()
        except OSError:                       # it has already quit: show why
            print((p.stdout.read() or b'').decode(errors='replace').strip())
            return lines
        end = None if seconds is None else time.time() + seconds
        while end is None or time.time() < end:
            if p.poll() is not None:
                buf += p.stdout.read() or b''
                break
            r, _, _ = select.select([p.stdout], [], [], 0.1)
            if r:
                buf += os.read(p.stdout.fileno(), 1024)
            while b'\n' in buf:
                ln, buf = buf.split(b'\n', 1)
                ln = ln.decode(errors='replace').strip()
                if ln:
                    lines.append(ln)
                    if show:
                        print(ln)
    except KeyboardInterrupt:
        pass
    finally:
        if p.poll() is None:
            try:
                p.stdin.write(b'quiet\n')
                p.stdin.flush()
                time.sleep(0.3)
            except OSError:
                pass
            p.terminate()
            try:
                p.wait(2)
            except subprocess.TimeoutExpired:
                p.kill()
    return lines


def info(power):
    for ln in terminal(power, ['info'], seconds=2.0):
        if 'vukery-prox' in ln:
            return ln[ln.index('vukery-prox'):]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('image', nargs='?', default=str(DEFAULT_BIN), help='firmware image (.bin)')
    ap.add_argument('--info', action='store_true', help='only ask the board what it runs')
    ap.add_argument('--live', action='store_true', help='show live readings')
    ap.add_argument('--power', action='store_true', help="power the board from the programmer's 3.3 V")
    a = ap.parse_args()

    if a.info:
        print(info(a.power) or 'The board did not answer (wiring? is our firmware on it?).')
        return
    if a.live:
        print('Live readings; Ctrl-C to stop.')
        terminal(a.power, ['live'], show=True)
        return

    image = pathlib.Path(a.image)
    if not image.exists():
        sys.exit('%s not found: build it with `make -C firmware/prox` or give an image.' % image)
    # write the image to flash, then restart the chip out of halt so it runs
    if run((['-3'] if a.power else []) + ['-w', str(image), 'flash', '-b']) != 0:
        sys.exit('minichlink could not flash the board: check the wiring and that the WCH-LinkE is '
                 'in RISC-V mode, its default (see firmware/prox/README.md).')
    time.sleep(0.5)
    print('Running:', info(a.power) or 'no answer')


if __name__ == '__main__':
    main()
