/* vk_node: one node's protocol v0 logic. MIT. */
#include "vk_node.h"
#include <string.h>

static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }

static void send(vk_node_t *n, uint8_t type, uint8_t seq, const uint8_t *body, uint8_t len)
{
    if (n->io.send)
        n->io.send(n->io.ctx, type, seq, body, len);
}

static void ack(vk_node_t *n, uint8_t seq) { send(n, VK_ACK, seq, NULL, 0); }

static void nak(vk_node_t *n, uint8_t seq, uint8_t code) { send(n, VK_NAK, seq, &code, 1); }

static void fault(vk_node_t *n, uint8_t code, uint8_t ch)
{
    uint8_t b[2] = {code, ch};
    send(n, VK_FAULT, 0, b, 2);
}

static void status(vk_node_t *n)
{
    uint8_t b[5] = {(uint8_t)(n->armed | (n->host_heard << 1) | (n->loop_closed << 2) | (n->bench_in << 3) |
                              (n->bench << 4) | ((n->profile_len > 0) << 5)),
                    (uint8_t)n->ms, (uint8_t)(n->ms >> 8), (uint8_t)(n->ms >> 16), (uint8_t)(n->ms >> 24)};
    send(n, VK_STATUS, 0, b, 5);
}

void vk_node_init(vk_node_t *n, uint8_t number, uint8_t board_id, const uint8_t fw[3], const vk_node_io_t *io)
{
    memset(n, 0, sizeof *n);
    n->number = number;
    n->board_id = board_id;
    memcpy(n->fw, fw, 3);
    if (io)
        n->io = *io;
    vk_coils_init(&n->coils);
    vk_switches_init(&n->sw);
    vk_rules_init(&n->rules);
    n->since_heartbeat = VK_HEARTBEAT_TIMEOUT_MS;   /* not heard until the first heartbeat */
}

void vk_node_disarm(vk_node_t *n)
{
    vk_rules_release(&n->rules, &n->coils);
    vk_coil_all_off(&n->coils);
    n->armed = false;
}

/* a driver channel that may be used: its port is set up for drivers and the channel configured */
static int channel_ok(vk_node_t *n, uint8_t ch)
{
    if (ch >= VK_CHANNELS || n->port_kind[ch / 4] != VK_PORT_DRIVER)
        return VK_NAK_BODY;
    if (!n->coils.cfg[ch].configured)
        return VK_NAK_UNCONFIGURED;
    return 0;
}

/* set a port's kind: its channels and any rule on them are dropped first */
static void set_port(vk_node_t *n, int port, int kind)
{
    for (int i = 0; i < VK_RULES; i++)
        if (n->rules.r[i].kind && n->rules.r[i].ch / 4 == port)
            vk_rule_clear(&n->rules, &n->coils, i);
    for (int ch = port * 4; ch < port * 4 + 4; ch++)
        vk_coil_unconfigure(&n->coils, ch);
    n->port_kind[port] = (uint8_t)kind;
    if (n->io.port_kind)
        n->io.port_kind(n->io.ctx, port, kind);
}

static int set_driver(vk_node_t *n, int ch, const vk_coil_cfg_t *cfg)
{
    if (vk_coil_configure(&n->coils, ch, cfg) != VK_OK)
        return -1;
    if (n->io.driver_cfg && n->io.driver_cfg(n->io.ctx, ch, &n->coils.cfg[ch]) != 0) {
        vk_coil_unconfigure(&n->coils, ch);
        return -2;
    }
    return 0;
}

/* back to the power-on state: everything off and unconfigured */
static void reset_config(vk_node_t *n)
{
    vk_node_disarm(n);
    vk_rule_clear(&n->rules, &n->coils, 0xFF);
    for (int p = 0; p < VK_PORTS; p++)
        set_port(n, p, VK_PORT_NONE);
    for (int i = 0; i < VK_SWITCHES; i++)
        vk_switch_configure(&n->sw, i, VK_DEBOUNCE_DEFAULT_MS, VK_DEBOUNCE_DEFAULT_MS, false);
}

/* ------------------------------------------------------------------ bench profile
 * "VKB" 0 | 5 port kinds | 20 x (configured, max_pulse, hold_max_power, hold_max_ms u16, rest u16,
 * pwm_hz u16) | 28 x (close_ms, open_ms, report) | 32 x (kind, sw, ch, pulse_ms, pulse_power,
 * hold_power, cancel_sw) | CRC-16 */
#define PROFILE_LEN (4 + VK_PORTS + VK_CHANNELS * 10 + VK_SWITCHES * 3 + VK_RULES * 7 + 2)

static void put16(uint8_t *p, uint16_t v) { p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); }

int vk_node_profile_build(const vk_node_t *n, uint8_t *out)
{
    uint8_t *p = out;
    *p++ = 'V'; *p++ = 'K'; *p++ = 'B'; *p++ = 0;
    memcpy(p, n->port_kind, VK_PORTS);
    p += VK_PORTS;
    for (int ch = 0; ch < VK_CHANNELS; ch++, p += 10) {
        const vk_coil_cfg_t *c = &n->coils.cfg[ch];
        p[0] = c->configured; p[1] = c->max_pulse_ms; p[2] = c->hold_max_power;
        put16(p + 3, c->hold_max_ms); put16(p + 5, c->rest_ms); put16(p + 7, c->pwm_hz); p[9] = 0;
    }
    for (int i = 0; i < VK_SWITCHES; i++, p += 3) {
        p[0] = n->sw.close_ms[i]; p[1] = n->sw.open_ms[i]; p[2] = n->sw.report[i];
    }
    for (int i = 0; i < VK_RULES; i++, p += 7) {
        const vk_rule_t *rl = &n->rules.r[i];
        p[0] = rl->kind; p[1] = rl->sw; p[2] = rl->ch; p[3] = rl->pulse_ms; p[4] = rl->pulse_power;
        p[5] = rl->hold_power; p[6] = rl->cancel_sw;
    }
    put16(p, vk_crc16(out, (size_t)(p - out)));
    return (int)(p - out) + 2;
}

static int profile_ok(const uint8_t *p, int len)
{
    return len == PROFILE_LEN && p[0] == 'V' && p[1] == 'K' && p[2] == 'B' && p[3] == 0 &&
           vk_crc16(p, (size_t)len - 2) == (uint16_t)(p[len - 2] | (p[len - 1] << 8));
}

int vk_node_set_profile(vk_node_t *n, const uint8_t *p, int len)
{
    if (!profile_ok(p, len))
        return -1;
    memcpy(n->profile, p, (size_t)len);
    n->profile_len = (uint16_t)len;
    return 0;
}

/* configure the node from its profile; anything out of range or refused by the hardware stays off */
static void apply_profile(vk_node_t *n)
{
    const uint8_t *p = n->profile + 4;
    for (int port = 0; port < VK_PORTS; port++)
        set_port(n, port, p[port] <= VK_PORT_SERVOS ? p[port] : VK_PORT_NONE);
    p += VK_PORTS;
    for (int ch = 0; ch < VK_CHANNELS; ch++, p += 10) {
        if (!p[0] || n->port_kind[ch / 4] != VK_PORT_DRIVER)
            continue;
        vk_coil_cfg_t c = {.max_pulse_ms = p[1], .hold_max_power = p[2], .hold_max_ms = (uint16_t)(p[3] | (p[4] << 8)),
                           .rest_ms = (uint16_t)(p[5] | (p[6] << 8)), .pwm_hz = (uint16_t)(p[7] | (p[8] << 8))};
        set_driver(n, ch, &c);
    }
    for (int i = 0; i < VK_SWITCHES; i++, p += 3)
        vk_switch_configure(&n->sw, i, p[0], p[1], p[2] & 1);
    for (int i = 0; i < VK_RULES; i++, p += 7) {
        vk_rule_t rl = {.kind = p[0], .sw = p[1], .ch = p[2], .pulse_ms = p[3], .pulse_power = p[4],
                        .hold_power = p[5], .cancel_sw = p[6]};
        if (rl.kind && rl.ch < VK_CHANNELS && n->port_kind[rl.ch / 4] == VK_PORT_DRIVER)
            vk_rule_set(&n->rules, &n->coils, i, &rl);
    }
}

static void bench_changed(vk_node_t *n)
{
    if (n->bench_in) {
        if (n->armed)
            fault(n, VK_F_BENCH_ON, 0xFF);           /* the switch wins over the host */
        reset_config(n);
        if (n->profile_len && profile_ok(n->profile, n->profile_len)) {
            apply_profile(n);
            n->bench = true;
            n->armed = true;
        } else {
            fault(n, VK_F_BENCH_EMPTY, 0xFF);        /* nothing saved: stay off */
        }
    } else {
        reset_config(n);                             /* off: wait for the host to set it up again */
        n->bench = false;
    }
    status(n);
}

static void coil_result(vk_node_t *n, uint8_t seq, int rc, uint8_t ch)
{
    if (rc == VK_E_UNCONFIGURED)
        nak(n, seq, VK_NAK_UNCONFIGURED);
    else if (rc < 0)
        nak(n, seq, VK_NAK_BODY);
    else {
        ack(n, seq);
        if (rc == VK_CLIPPED)
            fault(n, VK_F_CLIPPED, ch);
    }
}

void vk_node_handle(vk_node_t *n, const vk_msg_t *m)
{
    n->frames++;
    const uint8_t *b = m->body;
    uint8_t s = m->seq;
    int e;

    /* BENCH switch on: the host may look and turn things off, nothing else (safety rule 7) */
    if (n->bench_in) {
        switch (m->type) {
        case VK_HELLO: case VK_HEARTBEAT: case VK_SWITCH_DUMP: case VK_DISABLE:
            break;
        case VK_DISARM:                              /* stops bench mode until the switch is cycled */
            vk_node_disarm(n);
            n->bench = false;
            ack(n, s);
            return;
        case VK_LED_DATA: case VK_SERVO:
            return;
        default:
            nak(n, s, VK_NAK_BENCH);
            return;
        }
    }

    switch (m->type) {
    case VK_HELLO: {
        uint8_t id[6] = {VK_PROTO_VERSION, n->fw[0], n->fw[1], n->fw[2], n->number, n->board_id};
        send(n, VK_IDENT, s, id, 6);
        return;
    }
    case VK_HEARTBEAT:
        n->since_heartbeat = 0;
        n->host_heard = true;
        return;
    case VK_ARM:
        if (m->len != 2) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        if (b[0] != n->number || b[1] + VK_BOARD_ID_SLACK < n->board_id || b[1] > n->board_id + VK_BOARD_ID_SLACK) {
            nak(n, s, VK_NAK_WRONG_BOARD);  /* config meant for another node or board: never arm */
            return;
        }
        if (!n->host_heard) {
            nak(n, s, VK_NAK_NOT_ARMED);
            return;
        }
        n->armed = true;
        ack(n, s);
        return;
    case VK_DISARM:
        vk_node_disarm(n);
        ack(n, s);
        return;

    case VK_CONFIG_PORT:
        if (m->len != 2 || b[0] >= VK_PORTS || b[1] > VK_PORT_SERVOS) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        set_port(n, b[0], b[1]);                     /* changing a port drops its channels and rules */
        ack(n, s);
        return;

    case VK_CONFIG_DRIVER: {
        if (m->len != 9 || b[0] >= VK_CHANNELS || n->port_kind[b[0] / 4] != VK_PORT_DRIVER || b[1] == 0) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        vk_coil_cfg_t cfg = {.max_pulse_ms = b[1], .hold_max_power = b[2], .hold_max_ms = u16(b + 3),
                             .rest_ms = u16(b + 5), .pwm_hz = u16(b + 7)};
        if (set_driver(n, b[0], &cfg) != 0) {
            nak(n, s, VK_NAK_BUSY);
            return;
        }
        ack(n, s);
        return;
    }
    case VK_CONFIG_SWITCH:
        if (m->len != 4 || vk_switch_configure(&n->sw, b[0], b[1], b[2], b[3] & 1) != 0) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        ack(n, s);
        return;

    case VK_PULSE:
        if (m->len != 3) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        if ((e = channel_ok(n, b[0]))) {
            nak(n, s, (uint8_t)e);
            return;
        }
        if (!n->armed) {
            nak(n, s, VK_NAK_NOT_ARMED);
            return;
        }
        coil_result(n, s, vk_coil_pulse(&n->coils, b[0], b[1], b[2]), b[0]);
        return;
    case VK_ENABLE:
        if (m->len != 6) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        if ((e = channel_ok(n, b[0]))) {
            nak(n, s, (uint8_t)e);
            return;
        }
        if (!n->armed) {
            nak(n, s, VK_NAK_NOT_ARMED);
            return;
        }
        coil_result(n, s, vk_coil_enable(&n->coils, b[0], b[1], b[2], b[3], u16(b + 4)), b[0]);
        return;
    case VK_DISABLE:                             /* always allowed: turning off is never refused */
        if (m->len != 1 || b[0] >= VK_CHANNELS) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        vk_coil_disable(&n->coils, b[0]);
        ack(n, s);
        return;

    case VK_RULE_SET: {
        if (m->len != 8) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        if (b[3] < VK_CHANNELS && (e = channel_ok(n, b[3]))) {
            nak(n, s, (uint8_t)e);
            return;
        }
        vk_rule_t r = {.kind = b[1], .sw = b[2], .ch = b[3], .pulse_ms = b[4], .pulse_power = b[5],
                       .hold_power = b[6], .cancel_sw = b[7]};
        int rc = vk_rule_set(&n->rules, &n->coils, b[0], &r);
        if (rc == -2)
            nak(n, s, VK_NAK_UNCONFIGURED);
        else if (rc < 0)
            nak(n, s, VK_NAK_BODY);
        else
            ack(n, s);
        return;
    }
    case VK_RULE_CLEAR:
        if (m->len != 1 || (b[0] >= VK_RULES && b[0] != 0xFF)) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        vk_rule_clear(&n->rules, &n->coils, b[0]);
        ack(n, s);
        return;

    case VK_LED_DATA:
        if (m->len >= 4 && b[0] < VK_PORTS && n->port_kind[b[0]] == VK_PORT_LEDS && (m->len - 4) % 3 == 0 &&
            n->io.led_data)
            n->io.led_data(n->io.ctx, b[0], b[1], u16(b + 2), b + 4, (m->len - 4) / 3);
        return;
    case VK_SERVO:
        if (m->len == 4 && b[0] < VK_PORTS && b[1] < 4 && n->port_kind[b[0]] == VK_PORT_SERVOS && n->io.servo) {
            uint16_t us = u16(b + 2);
            if (us < 500)
                us = 500;
            if (us > 2500)
                us = 2500;
            n->io.servo(n->io.ctx, b[0], b[1], us);
        }
        return;

    case VK_SWITCH_DUMP: {
        uint32_t v = n->sw.stable;
        uint8_t d[4] = {(uint8_t)v, (uint8_t)(v >> 8), (uint8_t)(v >> 16), (uint8_t)(v >> 24)};
        send(n, VK_MSG_SWITCHES, s, d, 4);
        return;
    }
    case VK_REBOOT:
        if (m->len != 1 || b[0] > 1) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        if (n->armed) {
            nak(n, s, VK_NAK_BUSY);
            return;
        }
        ack(n, s);
        if (n->io.reboot)
            n->io.reboot(n->io.ctx, b[0]);
        return;
    case VK_BENCH_SAVE:
    case VK_BENCH_CLEAR: {
        static uint8_t buf[VK_PROFILE_MAX];
        int len = 0;
        if (n->armed) {                              /* saving writes flash and stalls the loop */
            nak(n, s, VK_NAK_BUSY);
            return;
        }
        if (m->type == VK_BENCH_SAVE) {
            len = vk_node_profile_build(n, buf);
            vk_node_set_profile(n, buf, len);
        } else {
            n->profile_len = 0;
        }
        if (n->io.save_profile)
            n->io.save_profile(n->io.ctx, buf, len);
        ack(n, s);
        return;
    }
    default:
        nak(n, s, VK_NAK_TYPE);
    }
}

void vk_node_tick(vk_node_t *n, uint32_t raw, bool loop_closed, bool bench)
{
    n->ms++;

    /* BENCH switch: slow to turn on, quick to turn off (safety rule 7) */
    if (bench != n->bench_in) {
        if (++n->bench_count >= (bench ? VK_BENCH_ON_MS : VK_BENCH_OFF_MS)) {
            n->bench_in = bench;
            n->bench_count = 0;
            bench_changed(n);
        }
    } else {
        n->bench_count = 0;
    }

    /* host heartbeat (safety rule 3) */
    if (n->since_heartbeat < VK_HEARTBEAT_TIMEOUT_MS)
        n->since_heartbeat++;
    if (n->host_heard && n->since_heartbeat >= VK_HEARTBEAT_TIMEOUT_MS) {
        n->host_heard = false;
        if (n->armed && !n->bench) {
            vk_node_disarm(n);
            fault(n, VK_F_HOST_LOST, 0xFF);
        }
    }

    /* enable loop: reported, never trusted (safety rule 6) */
    if (loop_closed != n->loop_closed) {
        n->loop_closed = loop_closed;
        if (!loop_closed)
            fault(n, VK_F_LOOP_OPEN, 0xFF);
        status(n);
    }

    /* switches, then rules, then coils */
    vk_switch_tick(&n->sw, raw);
    uint32_t changed = n->sw.rose | n->sw.fell;
    for (int i = 0; changed && i < VK_SWITCHES; i++) {
        if (!((changed >> i) & 1u) || !n->sw.report[i])
            continue;
        uint8_t ev[6] = {(uint8_t)i, (uint8_t)vk_switch_closed(&n->sw, i), (uint8_t)n->ms,
                         (uint8_t)(n->ms >> 8), (uint8_t)(n->ms >> 16), (uint8_t)(n->ms >> 24)};
        send(n, VK_MSG_SWITCH, 0, ev, 6);
    }
    if (vk_rules_tick(&n->rules, &n->coils, &n->sw, n->armed))
        fault(n, VK_F_CLIPPED, 0xFF);
    if (!n->armed)
        vk_coil_all_off(&n->coils);
    vk_coil_tick(&n->coils);

    /* hardware watchdog (safety rule 4): toggle only while armed and the host is heard */
    if (n->armed && (n->host_heard || n->bench))
        n->wd_level ^= 1;
}
