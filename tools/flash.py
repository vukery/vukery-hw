#!/usr/bin/env python3
"""Flash a vukery-hw node over USB, then check what it runs. MIT.

    python3 tools/flash.py                      # flash firmware/build to the one node plugged in
    python3 tools/flash.py vukery-node-0.1.0.bin  # flash a release image (one merged .bin, at 0x0)
    python3 tools/flash.py --info               # just ask the node what it runs
    python3 tools/flash.py --merge out.bin      # make a release image from firmware/build

Plug the node's dev board in by its USB port (the one marked USB, not UART). Needs esptool and
pyserial: python3 -m pip install esptool pyserial
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import vkproto  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / 'firmware' / 'build'
VERSION = (ROOT / 'firmware' / 'version.txt').read_text().strip()


def esptool(*args, cwd=None):
    cmd = [sys.executable, '-m', 'esptool', *args]
    print('$', ' '.join(cmd))
    return subprocess.call(cmd, cwd=cwd)


def pick_port(want):
    if want:
        return want
    ports = vkproto.find_ports()
    if not ports:
        sys.exit('No node found on USB. Plug the dev board in by its USB port, or give --port.')
    if len(ports) > 1:
        sys.exit('More than one node plugged in (%s): pick one with --port.' % ', '.join(ports))
    return ports[0]


def hello(port, tries=10):
    """Ask the node for IDENT; None if it doesn't answer (no firmware yet, or not ours)."""
    for _ in range(tries):
        try:
            link = vkproto.Link(port)
        except Exception:
            time.sleep(0.5)
            continue
        try:
            f = link.request(vkproto.BROADCAST, vkproto.HELLO, want=(vkproto.IDENT,), wait=0.5)
            if f:
                return vkproto.ident(f[3])
        finally:
            link.close()
        time.sleep(0.3)
    return None


def to_bootloader(port):
    """Ask running firmware to restart into the USB bootloader (refused while armed)."""
    try:
        link = vkproto.Link(port)
        f = link.request(vkproto.BROADCAST, vkproto.REBOOT, bytes([1]))
        link.close()
    except Exception:
        return False
    if f and f[1] == vkproto.NAK:
        sys.exit('The node refused: it is armed. Stop the game (or unplug the host) and try again.')
    time.sleep(1.5)
    return bool(f)


def build_files():
    args = BUILD / 'flasher_args.json'
    if not args.exists():
        sys.exit('No build in %s: build first (cd firmware && idf.py build) or give a .bin.' % BUILD)
    j = json.loads(args.read_text())
    files = []
    for off, path in sorted(j['flash_files'].items(), key=lambda kv: int(kv[0], 16)):
        files += [off, str(BUILD / path)]
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('image', nargs='?', help='release image (.bin, flashed at 0x0); default: firmware/build')
    ap.add_argument('--port', help='serial port (default: the one node found on USB)')
    ap.add_argument('--info', action='store_true', help='only show what the node runs')
    ap.add_argument('--merge', metavar='OUT', help='write a release image from firmware/build and stop')
    ap.add_argument('--bootloader', action='store_true',
                    help='ask the firmware to enter the bootloader first (if esptool cannot reset it)')
    a = ap.parse_args()

    if a.merge:
        files = build_files()
        sys.exit(esptool('--chip', 'esp32s3', 'merge_bin', '-o', str(pathlib.Path(a.merge).resolve()),
                         '--flash_size', '16MB', *files))

    port = pick_port(a.port)
    if a.info:
        info = hello(port, tries=3)
        print(info if info else 'No answer from %s (no vukery firmware on it?)' % port)
        return

    files = ['0x0', str(pathlib.Path(a.image).resolve())] if a.image else build_files()
    before = hello(port, tries=1)
    if before:
        print('Node %d runs %s; flashing %s.' % (before['node'], before['version'], a.image or VERSION))
    if a.bootloader and not to_bootloader(port):
        print('No answer to the reboot request; trying esptool anyway.')

    rc = esptool('--chip', 'esp32s3', '--port', port, '--before', 'default_reset', '--after', 'hard_reset',
                 'write_flash', '--flash_size', '16MB', *files)
    if rc:
        sys.exit('esptool failed (%d). If it could not connect: hold BOOT, tap RESET, let go of BOOT, '
                 'and run this again.' % rc)

    time.sleep(2)                          # the port goes away and comes back after the reset
    port = pick_port(a.port)
    after = hello(port)
    if not after:
        sys.exit('Flashed, but the node does not answer HELLO. Unplug it, plug it back in, and run --info.')
    print('Done: node %d runs %s (protocol %d, board id %d).' % (after['node'], after['version'],
                                                                after['proto'], after['board_id']))
    if not a.image and after['version'] != VERSION:
        print('Warning: firmware/version.txt says %s.' % VERSION)


if __name__ == '__main__':
    main()
