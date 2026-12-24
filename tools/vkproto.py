"""Protocol v0 framing for vukery-hw nodes (firmware/PROTOCOL.md): COBS, CRC-16/CCITT-FALSE. MIT.

Shared by tools/flash.py and bench scripts. Needs pyserial only to talk to a port.
"""
import struct
import time

USB_VID, USB_PID = 0x303A, 0x1001          # ESP32-S3 USB Serial/JTAG
BROADCAST = 0xFF

HELLO, HEARTBEAT, ARM, DISARM = 0x01, 0x02, 0x03, 0x04
CONFIG_PORT, CONFIG_DRIVER, CONFIG_SWITCH = 0x10, 0x11, 0x12
PULSE, ENABLE, DISABLE = 0x20, 0x21, 0x22
RULE_SET, RULE_CLEAR = 0x30, 0x31
LED_DATA, SERVO = 0x40, 0x41
SWITCH_DUMP, REBOOT, BENCH_SAVE, BENCH_CLEAR = 0x50, 0x60, 0x61, 0x62
IDENT, SWITCH, SWITCHES, ACK, NAK, FAULT, STATUS = 0x80, 0x81, 0x82, 0x83, 0x84, 0x85, 0x86

NAMES = {v: k for k, v in globals().items() if k.isupper() and isinstance(v, int) and 0 < v < 0x100
         and k not in ('BROADCAST',)}


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def cobs_encode(data):
    out, block = bytearray(), bytearray()
    for b in data:
        if b == 0:
            out += bytes([len(block) + 1]) + block
            block = bytearray()
        else:
            block.append(b)
            if len(block) == 254:
                out += b'\xff' + block
                block = bytearray()
    out += bytes([len(block) + 1]) + block
    return bytes(out)


def cobs_decode(data):
    out, i = bytearray(), 0
    while i < len(data):
        code = data[i]
        if code == 0 or i + code > len(data):
            raise ValueError('bad COBS')
        out += data[i + 1:i + code]
        i += code
        if code != 0xFF and i < len(data):
            out.append(0)
    return bytes(out)


def frame(node, type_, seq=0, body=b''):
    raw = bytes([node, type_, seq]) + bytes(body)
    return cobs_encode(raw + struct.pack('<H', crc16(raw))) + b'\x00'


def parse(encoded):
    """Decode one frame (without its 0x00). Returns (node, type, seq, body) or None if bad."""
    try:
        raw = cobs_decode(encoded)
    except ValueError:
        return None
    if len(raw) < 5 or struct.unpack('<H', raw[-2:])[0] != crc16(raw[:-2]):
        return None
    return raw[0], raw[1], raw[2], raw[3:-2]


def find_ports():
    """Serial ports that look like an ESP32-S3 node (USB Serial/JTAG)."""
    from serial.tools import list_ports
    return [p.device for p in list_ports.comports() if p.vid == USB_VID and p.pid == USB_PID]


class Link:
    """A host link to the head node. Send heartbeats yourself (heartbeat()) at least every 50 ms
    while anything is armed."""

    def __init__(self, port, timeout=0.05):
        import serial
        self.ser = serial.Serial(port, 115200, timeout=timeout)
        self.buf = bytearray()
        self.seq = 0

    def close(self):
        self.ser.close()

    def send(self, node, type_, body=b''):
        self.seq = (self.seq + 1) & 0xFF or 1
        self.ser.write(frame(node, type_, self.seq, body))
        return self.seq

    def heartbeat(self):
        self.ser.write(frame(BROADCAST, HEARTBEAT, 0, struct.pack('<H', int(time.monotonic() * 1000) & 0xFFFF)))

    def frames(self, wait=0.2):
        """Yield frames that arrive within wait seconds."""
        end = time.monotonic() + wait
        while time.monotonic() < end:
            self.buf += self.ser.read(256)
            while b'\x00' in self.buf:
                enc, _, rest = self.buf.partition(b'\x00')
                self.buf = bytearray(rest)
                f = parse(bytes(enc)) if enc else None
                if f:
                    yield f

    def request(self, node, type_, body=b'', want=(ACK, NAK), wait=0.5):
        """Send, then return the first answer of a wanted type with the same seq (or None)."""
        seq = self.send(node, type_, body)
        for f in self.frames(wait):
            if f[1] in want and f[2] == seq:
                return f
        return None


def ident(body):
    proto, ma, mi, pa, node, board = body[:6]
    return {'proto': proto, 'version': '%d.%d.%d' % (ma, mi, pa), 'node': node, 'board_id': board}


if __name__ == '__main__':                 # self-check: CRC check value and COBS round trips
    assert crc16(b'123456789') == 0x29B1
    for data in (b'', b'\x00', b'\x00\x00', b'\x11\x00\x22', bytes(range(1, 255)), bytes(300)):
        assert cobs_decode(cobs_encode(data)) == data
    f = frame(2, LED_DATA, 9, bytes(i % 7 for i in range(200)))
    assert b'\x00' not in f[:-1] and parse(f[:-1]) == (2, LED_DATA, 9, bytes(i % 7 for i in range(200)))
    print(f.hex())
