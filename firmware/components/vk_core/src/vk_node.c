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
    uint8_t b[5] = {(uint8_t)(n->armed | (n->host_heard << 1) | (n->loop_closed << 2)),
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
        for (int ch = b[0] * 4; ch < b[0] * 4 + 4; ch++) {   /* changing a port drops its channels */
            vk_coil_unconfigure(&n->coils, ch);
        }
        for (int i = 0; i < VK_RULES; i++)
            if (n->rules.r[i].kind && n->rules.r[i].ch / 4 == b[0])
                vk_rule_clear(&n->rules, &n->coils, i);
        n->port_kind[b[0]] = b[1];
        if (n->io.port_kind)
            n->io.port_kind(n->io.ctx, b[0], b[1]);
        ack(n, s);
        return;

    case VK_CONFIG_DRIVER: {
        if (m->len != 9 || b[0] >= VK_CHANNELS || n->port_kind[b[0] / 4] != VK_PORT_DRIVER || b[1] == 0) {
            nak(n, s, VK_NAK_BODY);
            return;
        }
        vk_coil_cfg_t cfg = {.max_pulse_ms = b[1], .hold_max_power = b[2], .hold_max_ms = u16(b + 3),
                             .rest_ms = u16(b + 5), .pwm_hz = u16(b + 7)};
        vk_coil_configure(&n->coils, b[0], &cfg);
        if (n->io.driver_cfg && n->io.driver_cfg(n->io.ctx, b[0], &n->coils.cfg[b[0]]) != 0) {
            vk_coil_unconfigure(&n->coils, b[0]);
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
    default:
        nak(n, s, VK_NAK_TYPE);
    }
}

void vk_node_tick(vk_node_t *n, uint32_t raw, bool loop_closed)
{
    n->ms++;

    /* host heartbeat (safety rule 3) */
    if (n->since_heartbeat < VK_HEARTBEAT_TIMEOUT_MS)
        n->since_heartbeat++;
    if (n->host_heard && n->since_heartbeat >= VK_HEARTBEAT_TIMEOUT_MS) {
        n->host_heard = false;
        if (n->armed) {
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
    if (n->armed && n->host_heard)
        n->wd_level ^= 1;
}
