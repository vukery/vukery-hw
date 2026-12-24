# vukery-hw protocol v0

How vukery (the host) talks to node boards. One node has USB plugged in and becomes the **head**:
it handles frames addressed to itself and passes the rest down the CAN chain, and passes the
chain's frames back up. Every node runs the same firmware.

Status: **draft, v0**. Nothing is frozen until a node has driven real coils.

## Safety rules (the firmware enforces these whatever the host sends)

1. **Everything starts off.** At power-on every output is off and every channel is unconfigured.
   A command for an unconfigured channel is refused (`NAK`, `E_UNCONFIGURED`) and never fires.
2. **Every channel has a hard on-time limit.** Every pulse ends after at most `max_pulse_ms`
   (configured, never above the firmware ceiling `VK_MAX_PULSE_MS` = 255 ms). Holding is allowed
   only at or below `hold_max_power`, and only for `hold_max_ms`: 0 means the channel may not hold
   at all, 65535 means no time limit (only for coils built to hold, such as flippers at their hold
   power). A command that asks for more is clipped to the limit and answered with `FAULT F_CLIPPED`.
3. **Host silence releases everything.** The host sends `HEARTBEAT` at least every 50 ms. A node
   that hears none for 250 ms turns every output off, disarms every rule and reports
   `FAULT F_HOST_LOST`. It stays off until the host reconfigures it (`ARM`).
4. **The hardware watchdog follows the firmware.** The node toggles GPIO 0 (the CD4538 watchdog)
   only from the same 1 kHz tick that runs the coil limits, and only while the node is armed and
   the host is heard (or bench mode is running, rule 7). If that tick stops, or the host goes quiet, EN drops in hardware within
   about 50 ms, which removes gate-driver power from every driver board.
5. **A rule's coil always releases.** When a rule's switch opens, the coil it holds turns off on
   the next tick, whatever else is pending. A rule fires again only after its channel's
   `rest_ms` has passed since it last turned off.
6. **The enable loop is reported, not trusted.** The node reads the loop on GPIO 2 and reports
   changes (`STATUS`); it never re-enables anything because the loop closed.
7. **Bench mode needs a physical switch.** A driver board's **BENCH** switch grounds pin 6 of the
   universal jacks of the node it is plugged into, which reads it on GPIO 38. Each node follows
   only its own jacks. Bench mode runs a profile the host saved
   earlier (`BENCH_SAVE`): its ports, coil limits, switch settings and rules, so flippers, slings
   and pops work with no host connected. Every limit in rule 2 still applies.
   - It starts only after the switch has read on for 500 ms, and stops within 20 ms of it going
     off. Switching on during a host game ends that game (`FAULT F_BENCH_ON`); with no profile
     saved, the node just stays off (`F_BENCH_EMPTY`).
   - While the switch is on the host may only look (`HELLO`, `SWITCH_DUMP`) and turn things off
     (`DISABLE`, `DISARM`); everything else is refused (`NAK E_BENCH`). `DISARM` stops bench mode
     until the switch is turned off and on again.
   - Switching off returns the node to its power-on state: everything off and unconfigured until
     the host sets it up and arms it again.
   - The enable loop and the watchdog still gate EN in hardware.

## USB link (host ↔ head)

- The ESP32-S3's built-in **USB Serial/JTAG** port (VID 0x303A, PID 0x1001). It shows up as a
  serial port; the baud rate setting is ignored. The same port flashes the firmware
  (`tools/flash.py`).
- **Frames** are COBS-encoded and end with a `0x00` byte. Decoded, a frame is:

  | Byte | Field |
  |---|---|
  | 0 | `node`: 0–15, or `0xFF` for every node |
  | 1 | `type` (tables below) |
  | 2 | `seq`: host counter, echoed in `ACK`/`NAK`; 0 in node-originated frames |
  | 3 … n−3 | body (little-endian fields) |
  | n−2, n−1 | CRC-16/CCITT-FALSE over bytes 0 … n−3, low byte first |

- Maximum decoded frame: 255 bytes. A frame with a bad CRC or length is dropped silently.

## Host → node

| Type | Name | Body | Notes |
|---|---|---|---|
| 0x01 | `HELLO` | — | Node answers `IDENT`. Broadcast to find every node. |
| 0x02 | `HEARTBEAT` | u16 host_ms | Broadcast, every ≤ 50 ms. |
| 0x03 | `ARM` | u8 node, u8 board_id | Allows outputs after configuration (also clears `F_HOST_LOST`). Both must match the node's `IDENT` (board_id within ±8, the ADC's tolerance), or it answers `NAK E_WRONG_BOARD` and stays off, so a configuration meant for another node never runs. |
| 0x04 | `DISARM` | — | Everything off, rules disarmed. |
| 0x10 | `CONFIG_PORT` | u8 port (0–4 = P1–P5), u8 kind | kind: 0 none, 1 driver, 2 LED chains, 3 servos. |
| 0x11 | `CONFIG_DRIVER` | u8 ch, u8 max_pulse_ms, u8 hold_max_power, u16 hold_max_ms, u16 rest_ms, u16 pwm_hz | ch = port × 4 + signal (0–19). Powers are 0–255 = 0–100 %. |
| 0x12 | `CONFIG_SWITCH` | u8 sw, u8 debounce_close_ms, u8 debounce_open_ms, u8 flags | sw 0–27; flags bit 0 = report changes. |
| 0x20 | `PULSE` | u8 ch, u8 ms, u8 power | |
| 0x21 | `ENABLE` | u8 ch, u8 pulse_ms, u8 pulse_power, u8 hold_power, u16 hold_ms | hold_ms 0 = until `DISABLE` (still capped by hold_max_ms). |
| 0x22 | `DISABLE` | u8 ch | |
| 0x30 | `RULE_SET` | u8 rule, u8 kind, u8 sw, u8 ch, u8 pulse_ms, u8 pulse_power, u8 hold_power, u8 cancel_sw | kinds below. |
| 0x31 | `RULE_CLEAR` | u8 rule | 0xFF clears every rule. |
| 0x40 | `LED_DATA` | u8 port, u8 chain, u16 first, then RGB bytes | Up to 80 pixels a frame. |
| 0x41 | `SERVO` | u8 port, u8 signal, u16 pulse_us | 500–2500 µs, 50 Hz. |
| 0x50 | `SWITCH_DUMP` | — | Node answers `SWITCHES`. |
| 0x60 | `REBOOT` | u8 mode | 0 normal, 1 into the USB bootloader (for flashing). Refused while armed. |
| 0x61 | `BENCH_SAVE` | — | Save the current configuration as the bench profile, kept across power cycles. Refused while armed (writing flash stalls the control loop). |
| 0x62 | `BENCH_CLEAR` | — | Forget the bench profile. Refused while armed. |

**Rule kinds** (all run on the node every tick, so they never wait on USB or CAN):

| Kind | Name | Behaviour |
|---|---|---|
| 1 | pulse | switch closes → pulse `pulse_ms` at `pulse_power` (slings, pops). |
| 2 | pulse + hold | closes → pulse, then hold at `hold_power` until the switch opens (flippers). |
| 3 | pulse, cancel | like 2, but the full-power pulse ends early, dropping to hold, when `cancel_sw` closes (end-of-stroke). |

Configuration, coil and rule commands are answered with `ACK` or `NAK`. `HEARTBEAT`, `LED_DATA` and
`SERVO` are not answered.

## Node → host

| Type | Name | Body |
|---|---|---|
| 0x80 | `IDENT` | u8 proto (0), u8 fw_major, u8 fw_minor, u8 fw_patch, u8 node, u8 board_id |
| 0x81 | `SWITCH` | u8 sw, u8 state (1 = closed), u32 node_ms |
| 0x82 | `SWITCHES` | u32 bitmap (bit n = switch n closed) |
| 0x83 | `ACK` | — (seq echoed in byte 2) |
| 0x84 | `NAK` | u8 code: 1 bad body, 2 unknown type, 3 `E_UNCONFIGURED`, 4 not armed, 5 busy, 6 `E_WRONG_BOARD`, 7 `E_BENCH` (the BENCH switch is on) |
| 0x85 | `FAULT` | u8 code, u8 ch: 1 `F_HOST_LOST`, 2 `F_CLIPPED`, 3 `F_LOOP_OPEN`, 4 `F_BENCH_ON`, 5 `F_BENCH_EMPTY` |
| 0x86 | `STATUS` | u8 flags (bit 0 armed, 1 host heard, 2 loop closed, 3 BENCH switch on, 4 bench mode running, 5 bench profile saved), u32 node_ms |

## CAN chain (head ↔ other nodes)

- 1 Mbit/s classic CAN, 11-bit IDs: `id = priority << 8 | node << 4 | kind`, lower IDs win.
  - priority 0: `DISARM`, `HEARTBEAT`, `DISABLE`; 1: switch events; 2: coil commands and
    configuration; 3: LED and servo data.
- A USB frame for another node goes over CAN as a segmented transfer: the first CAN frame carries
  the type, seq and total length; each next frame carries a 1-byte index and 7 bytes of body.
- **Bandwidth:** about 40 KB/s of useful data, roughly 450 RGB pixels at 30 frames a second
  across the whole chain. Light-heavy nodes are better on the head, or a later protocol version
  runs light shows on the node.

## Version

`IDENT.proto` is 0 for this draft. The host refuses a node whose protocol it doesn't know.
