/* vk_node: one node's protocol v0 logic, with no hardware in it. MIT.
 *
 * The firmware feeds it parsed frames (vk_node_handle) and calls vk_node_tick every 1 ms with the
 * raw switch scan. It answers through the send callback and drives LEDs and servos through the
 * optional hw callbacks. The coil duties to apply are vk_coil_out(&node->coils, ch), and
 * node->wd_level is the level to put on the watchdog pin this tick (it toggles only while it is
 * safe to keep EN alive). */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "vk_coil.h"
#include "vk_frame.h"
#include "vk_rules.h"
#include "vk_switch.h"

#define VK_PROTO_VERSION 0
#define VK_PORTS 5
#define VK_HEARTBEAT_TIMEOUT_MS 250
#define VK_BENCH_ON_MS 500       /* the BENCH switch must read on this long to start bench mode */
#define VK_BENCH_OFF_MS 20       /* ... and off this long to stop it */
#define VK_PROFILE_MAX 600       /* a saved bench profile (vk_node_profile_build) */

/* message types (PROTOCOL.md) */
enum {
    VK_HELLO = 0x01, VK_HEARTBEAT = 0x02, VK_ARM = 0x03, VK_DISARM = 0x04,
    VK_CONFIG_PORT = 0x10, VK_CONFIG_DRIVER = 0x11, VK_CONFIG_SWITCH = 0x12,
    VK_PULSE = 0x20, VK_ENABLE = 0x21, VK_DISABLE = 0x22,
    VK_RULE_SET = 0x30, VK_RULE_CLEAR = 0x31,
    VK_LED_DATA = 0x40, VK_SERVO = 0x41,
    VK_SWITCH_DUMP = 0x50, VK_REBOOT = 0x60, VK_BENCH_SAVE = 0x61, VK_BENCH_CLEAR = 0x62,
    VK_IDENT = 0x80, VK_MSG_SWITCH = 0x81, VK_MSG_SWITCHES = 0x82, VK_ACK = 0x83, VK_NAK = 0x84,
    VK_FAULT = 0x85, VK_STATUS = 0x86,
};
enum { VK_NAK_BODY = 1, VK_NAK_TYPE = 2, VK_NAK_UNCONFIGURED = 3, VK_NAK_NOT_ARMED = 4, VK_NAK_BUSY = 5,
       VK_NAK_WRONG_BOARD = 6, VK_NAK_BENCH = 7 };
#define VK_BOARD_ID_SLACK 8      /* ARM's board id may differ from the ADC reading by this much */
enum { VK_F_HOST_LOST = 1, VK_F_CLIPPED = 2, VK_F_LOOP_OPEN = 3, VK_F_BENCH_ON = 4, VK_F_BENCH_EMPTY = 5 };
enum { VK_PORT_NONE = 0, VK_PORT_DRIVER = 1, VK_PORT_LEDS = 2, VK_PORT_SERVOS = 3 };

typedef struct vk_node vk_node_t;

typedef struct {
    /* send a node-originated frame toward the host */
    void (*send)(void *ctx, uint8_t type, uint8_t seq, const uint8_t *body, uint8_t len);
    /* optional hardware hooks */
    void (*port_kind)(void *ctx, int port, int kind);
    /* a driver channel was configured; return nonzero if the hardware can't give it what it needs
     * (the node then unconfigures it and answers NAK busy) */
    int (*driver_cfg)(void *ctx, int ch, const vk_coil_cfg_t *cfg);
    void (*led_data)(void *ctx, int port, int chain, uint16_t first, const uint8_t *rgb, int pixels);
    void (*servo)(void *ctx, int port, int signal, uint16_t pulse_us);
    void (*reboot)(void *ctx, int into_bootloader);
    /* keep the bench profile across power cycles (len 0 = erase it) */
    void (*save_profile)(void *ctx, const uint8_t *profile, int len);
    void *ctx;
} vk_node_io_t;

struct vk_node {
    uint8_t number, board_id;
    uint8_t fw[3];
    vk_node_io_t io;
    vk_coils_t coils;
    vk_switches_t sw;
    vk_rules_t rules;
    uint8_t port_kind[VK_PORTS];
    bool armed;
    bool host_heard;             /* a heartbeat within VK_HEARTBEAT_TIMEOUT_MS */
    uint16_t since_heartbeat;    /* ms */
    bool loop_closed;
    uint32_t ms;
    uint32_t frames;             /* frames handled, for the RUN light's traffic blip */
    uint8_t wd_level;
    /* bench mode (PROTOCOL.md safety rule 7) */
    bool bench_in;               /* the BENCH switch, debounced */
    uint16_t bench_count;
    bool bench;                  /* running the saved profile with no host */
    uint8_t profile[VK_PROFILE_MAX];
    uint16_t profile_len;        /* 0 = none saved */
};

void vk_node_init(vk_node_t *n, uint8_t number, uint8_t board_id, const uint8_t fw[3], const vk_node_io_t *io);
void vk_node_handle(vk_node_t *n, const vk_msg_t *m);
/* raw: bit n = switch n closed. loop_closed: the enable loop return (GPIO 2). */
/* bench: the BENCH line (pin 6 of the universal jacks) is grounded by a driver board's switch */
void vk_node_tick(vk_node_t *n, uint32_t raw, bool loop_closed, bool bench);
/* Load a profile saved earlier (from flash, at start-up). 0, or -1 if it isn't a valid profile. */
int vk_node_set_profile(vk_node_t *n, const uint8_t *p, int len);
/* Write the node's current configuration as a bench profile; returns its length. */
int vk_node_profile_build(const vk_node_t *n, uint8_t *out);
void vk_node_disarm(vk_node_t *n);
