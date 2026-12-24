/* Host tests for vk_core: run with `make -C firmware/test`. Every PROTOCOL.md safety rule has a test. MIT. */
#include <stdio.h>
#include <string.h>
#include "vk_coil.h"
#include "vk_frame.h"
#include "vk_node.h"
#include "vk_rules.h"
#include "vk_switch.h"

static int fails, checks;
#define CHECK(c) do { checks++; if (!(c)) { fails++; printf("FAIL %s:%d: %s\n", __FILE__, __LINE__, #c); } } while (0)

/* ---------------------------------------------------------------- a fake host link */
typedef struct { uint8_t type, seq, len, body[64]; } sent_t;
static sent_t sent[512];
static int nsent;
static void cap_send(void *ctx, uint8_t type, uint8_t seq, const uint8_t *body, uint8_t len)
{
    (void)ctx;
    if (nsent < 512) {
        sent[nsent] = (sent_t){type, seq, len, {0}};
        memcpy(sent[nsent].body, body, len > 64 ? 64 : len);
        nsent++;
    }
}
static int count_type(uint8_t t) { int k = 0; for (int i = 0; i < nsent; i++) k += sent[i].type == t; return k; }
static sent_t *last(void) { return nsent ? &sent[nsent - 1] : NULL; }

static void msg(vk_node_t *n, uint8_t type, uint8_t seq, const uint8_t *body, uint8_t len)
{
    vk_msg_t m = {0, type, seq, len, body};
    vk_node_handle(n, &m);
}
static void ticks(vk_node_t *n, int k, uint32_t raw) { while (k--) vk_node_tick(n, raw, true, false); }
static void heartbeat(vk_node_t *n) { uint8_t b[2] = {0, 0}; msg(n, VK_HEARTBEAT, 0, b, 2); }

/* a node with P1 as a driver port and channel 0 configured: 40 ms max pulse, hold <= 64 for <= 1 s */
static void setup(vk_node_t *n)
{
    static const uint8_t fw[3] = {0, 1, 0};
    vk_node_io_t io = {.send = cap_send};
    vk_node_init(n, 3, 1, fw, &io);
    nsent = 0;
    uint8_t port[2] = {0, VK_PORT_DRIVER};
    msg(n, VK_CONFIG_PORT, 1, port, 2);
    uint8_t drv[9] = {0, 40, 64, 0xE8, 0x03, 50, 0, 0x10, 0x27};   /* hold 1000 ms, rest 50 ms, 10 kHz */
    msg(n, VK_CONFIG_DRIVER, 2, drv, 9);
    heartbeat(n);
    static const uint8_t arm[2] = {3, 1};             /* node 3, board id 1 */
    msg(n, VK_ARM, 3, arm, 2);
    vk_node_tick(n, 0, true, false);                          /* first scan (all open) and the loop closed */
    nsent = 0;
}

/* ---------------------------------------------------------------- framing */
static void test_frame(void)
{
    uint8_t body[200], wire[VK_COBS_MAX];
    for (int i = 0; i < 200; i++) body[i] = (uint8_t)(i % 7);   /* plenty of zeros */
    size_t n = vk_frame_build(2, VK_LED_DATA, 9, body, 200, wire);
    CHECK(n > 0 && wire[n - 1] == 0);
    for (size_t i = 0; i < n - 1; i++) CHECK(wire[i] != 0);

    vk_rx_t rx; vk_msg_t m; int got = 0;
    vk_rx_init(&rx);
    for (size_t i = 0; i < n; i++) got += vk_rx_byte(&rx, wire[i], &m);
    CHECK(got == 1 && m.node == 2 && m.type == VK_LED_DATA && m.seq == 9 && m.len == 200);
    CHECK(memcmp(m.body, body, 200) == 0);

    wire[5] ^= 0x01;                                    /* corrupt one byte: dropped */
    got = 0;
    for (size_t i = 0; i < n; i++) got += vk_rx_byte(&rx, wire[i], &m);
    CHECK(got == 0);

    uint8_t crc_in[] = "123456789";                    /* CRC-16/CCITT-FALSE check value */
    CHECK(vk_crc16(crc_in, 9) == 0x29B1);

    uint8_t big[254], enc[VK_COBS_MAX], dec[300];      /* a 254-byte run with no zeros */
    memset(big, 0x55, sizeof big);
    size_t e = vk_cobs_encode(big, sizeof big, enc);
    CHECK(vk_cobs_decode(enc, e - 1, dec, sizeof dec) == 254 && memcmp(dec, big, 254) == 0);
}

/* ---------------------------------------------------------------- rule 1: everything starts off */
static void test_unconfigured(void)
{
    vk_coils_t c;
    vk_coils_init(&c);
    CHECK(vk_coil_pulse(&c, 5, 10, 255) == VK_E_UNCONFIGURED);
    vk_coil_tick(&c);
    for (int ch = 0; ch < VK_CHANNELS; ch++) CHECK(vk_coil_out(&c, ch) == 0);

    vk_node_t n;
    setup(&n);
    uint8_t p[3] = {1, 10, 255};                       /* channel 1 was never configured */
    msg(&n, VK_PULSE, 7, p, 3);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_UNCONFIGURED);
    ticks(&n, 1, 0);
    CHECK(vk_coil_out(&n.coils, 1) == 0);

    uint8_t p2[3] = {4, 10, 255};                      /* channel 4 is on P2, not set up for drivers */
    msg(&n, VK_PULSE, 8, p2, 3);
    CHECK(last()->type == VK_NAK);
}

/* ---------------------------------------------------------------- rule 2: hard limits */
static void test_limits(void)
{
    vk_node_t n;
    setup(&n);
    nsent = 0;
    uint8_t p[3] = {0, 200, 255};                      /* asks 200 ms; the channel allows 40 */
    msg(&n, VK_PULSE, 9, p, 3);
    CHECK(count_type(VK_ACK) == 1 && count_type(VK_FAULT) == 1);
    int on = 0;
    for (int i = 0; i < 300; i++) { heartbeat(&n); ticks(&n, 1, 0); on += vk_coil_out(&n.coils, 0) > 0; }
    CHECK(on == 40);

    /* hold above hold_max_power is cut to it, and stops at hold_max_ms (1000 ms) */
    uint8_t e[6] = {0, 20, 255, 255, 0, 0};            /* hold 255 "until disabled" */
    msg(&n, VK_ENABLE, 10, e, 6);
    int pulse = 0, hold = 0;
    for (int i = 0; i < 1500; i++) {
        heartbeat(&n);
        ticks(&n, 1, 0);
        uint8_t o = vk_coil_out(&n.coils, 0);
        pulse += o == 255;
        hold += o == 64;
        CHECK(o == 0 || o == 255 || o == 64);
    }
    CHECK(pulse == 20 && hold == 1000);

    /* the firmware ceiling applies even to a careless configuration */
    vk_coils_t c;
    vk_coils_init(&c);
    vk_coil_cfg_t cfg = {.max_pulse_ms = 255, .hold_max_ms = VK_HOLD_NONE};
    vk_coil_configure(&c, 0, &cfg);
    CHECK(vk_coil_enable(&c, 0, 255, 255, 200, 0) == VK_CLIPPED);   /* hold not allowed at all */
    on = 0;
    for (int i = 0; i < 1000; i++) { vk_coil_tick(&c); on += vk_coil_out(&c, 0) > 0; }
    CHECK(on == 255);
}

/* ---------------------------------------------------------------- rule 3: host silence */
static void test_host_lost(void)
{
    vk_node_t n;
    setup(&n);
    uint8_t e[6] = {0, 10, 255, 32, 0, 0};             /* pulse then hold until disabled */
    msg(&n, VK_ENABLE, 11, e, 6);
    heartbeat(&n);
    nsent = 0;
    ticks(&n, VK_HEARTBEAT_TIMEOUT_MS - 1, 0);
    CHECK(n.armed && vk_coil_out(&n.coils, 0) == 32);
    ticks(&n, 1, 0);
    CHECK(!n.armed && vk_coil_out(&n.coils, 0) == 0);
    CHECK(count_type(VK_FAULT) == 1);

    uint8_t p[3] = {0, 10, 255};                       /* nothing fires until re-armed */
    msg(&n, VK_PULSE, 12, p, 3);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_NOT_ARMED);
    uint8_t arm[2] = {3, 1};
    msg(&n, VK_ARM, 13, arm, 2);                       /* and arming needs the host heard again */
    CHECK(last()->type == VK_NAK);
}

/* ---------------------------------------------------------------- rule 4: the watchdog follows */
static void test_watchdog(void)
{
    vk_node_t n;
    setup(&n);
    int edges = 0;
    uint8_t lvl = n.wd_level;
    for (int i = 0; i < 100; i++) { heartbeat(&n); ticks(&n, 1, 0); edges += n.wd_level != lvl; lvl = n.wd_level; }
    CHECK(edges == 100);

    msg(&n, VK_DISARM, 14, NULL, 0);                   /* disarmed: no edges */
    edges = 0;
    for (int i = 0; i < 100; i++) { heartbeat(&n); ticks(&n, 1, 0); edges += n.wd_level != lvl; lvl = n.wd_level; }
    CHECK(edges == 0);

    vk_node_t m;                                       /* host silent: edges stop with the timeout */
    setup(&m);
    heartbeat(&m);
    edges = 0;
    lvl = m.wd_level;
    for (int i = 0; i < 1000; i++) { ticks(&m, 1, 0); edges += m.wd_level != lvl; lvl = m.wd_level; }
    CHECK(edges == VK_HEARTBEAT_TIMEOUT_MS - 1);
}

/* ---------------------------------------------------------------- rule 5: rules release */
static void test_rules(void)
{
    vk_node_t n;
    setup(&n);
    /* flipper: switch 4 -> channel 0, pulse 30 ms at full, hold at 40 */
    uint8_t r[8] = {0, VK_RULE_PULSE_HOLD, 4, 0, 30, 255, 40, VK_NO_SWITCH};
    msg(&n, VK_RULE_SET, 15, r, 8);
    CHECK(last()->type == VK_ACK);

    uint32_t btn = 1u << 4;
    heartbeat(&n);
    ticks(&n, 3, btn);                                 /* 2 ms debounce, then the rule fires */
    CHECK(vk_coil_out(&n.coils, 0) == 255);
    for (int i = 0; i < 100; i++) { heartbeat(&n); ticks(&n, 1, btn); }
    CHECK(vk_coil_out(&n.coils, 0) == 40);             /* holding */
    heartbeat(&n);
    ticks(&n, 2, 0);                                   /* released: debounce 2 ms */
    ticks(&n, 1, 0);
    CHECK(vk_coil_out(&n.coils, 0) == 0);

    /* released during the pulse: still off at once */
    heartbeat(&n);
    ticks(&n, 60, 0);                                  /* past the 50 ms rest */
    heartbeat(&n);
    ticks(&n, 3, btn);
    CHECK(vk_coil_out(&n.coils, 0) == 255);
    ticks(&n, 3, 0);
    CHECK(vk_coil_out(&n.coils, 0) == 0);

    /* rest: a bouncing switch can't machine-gun the coil */
    heartbeat(&n);
    ticks(&n, 5, btn);
    CHECK(vk_coil_out(&n.coils, 0) == 0);              /* still resting from the last release */

    /* end-of-stroke: switch 5 ends the pulse early */
    uint8_t r2[8] = {0, VK_RULE_PULSE_CANCEL, 4, 0, 30, 255, 40, 5};
    msg(&n, VK_RULE_SET, 16, r2, 8);
    heartbeat(&n);
    ticks(&n, 60, 0);
    heartbeat(&n);
    ticks(&n, 3, btn);
    CHECK(vk_coil_out(&n.coils, 0) == 255);
    ticks(&n, 3, btn | (1u << 5));
    CHECK(vk_coil_out(&n.coils, 0) == 40);

    /* disarmed: rules never fire */
    heartbeat(&n);
    ticks(&n, 3, 0);
    msg(&n, VK_DISARM, 17, NULL, 0);
    heartbeat(&n);
    ticks(&n, 80, 0);
    heartbeat(&n);
    ticks(&n, 5, btn);
    CHECK(vk_coil_out(&n.coils, 0) == 0);
}

/* ---------------------------------------------------------------- rule 6: the loop is reported */
static void test_loop(void)
{
    vk_node_t n;
    setup(&n);
    nsent = 0;
    vk_node_tick(&n, 0, false, false);                        /* opens */
    CHECK(count_type(VK_FAULT) == 1 && count_type(VK_STATUS) == 1);
    vk_node_tick(&n, 0, true, false);                         /* closes: reported, nothing re-enabled by it */
    CHECK(count_type(VK_STATUS) == 2);
}

/* ---------------------------------------------------------------- switches */
static void test_switches(void)
{
    vk_node_t n;
    setup(&n);
    uint8_t cfg[4] = {6, 3, 3, 1};                     /* switch 6, 3 ms both ways, report */
    msg(&n, VK_CONFIG_SWITCH, 18, cfg, 4);
    nsent = 0;
    heartbeat(&n);
    ticks(&n, 1, 1u << 6);
    vk_node_tick(&n, 0, true, false);                         /* a 1 ms glitch: ignored */
    ticks(&n, 5, 0);
    CHECK(count_type(VK_MSG_SWITCH) == 0);
    ticks(&n, 3, 1u << 6);
    CHECK(count_type(VK_MSG_SWITCH) == 1 && last()->body[0] == 6 && last()->body[1] == 1);
    ticks(&n, 3, 0);
    CHECK(count_type(VK_MSG_SWITCH) == 2 && last()->body[1] == 0);
}

/* ---------------------------------------------------------------- hardware refuses a channel */
static int refuse_ch2(void *ctx, int ch, const vk_coil_cfg_t *cfg) { (void)ctx; (void)cfg; return ch == 2; }
static void test_hw_refuses(void)
{
    vk_node_t n;
    setup(&n);
    n.io.driver_cfg = refuse_ch2;
    uint8_t drv[9] = {2, 40, 64, 0xE8, 0x03, 50, 0, 0x10, 0x27};
    msg(&n, VK_CONFIG_DRIVER, 30, drv, 9);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_BUSY);
    CHECK(!n.coils.cfg[2].configured);
    uint8_t p[3] = {2, 10, 255};
    msg(&n, VK_PULSE, 31, p, 3);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_UNCONFIGURED);
}

/* ---------------------------------------------------------------- ARM names the node and board */
static void test_arm_identity(void)
{
    vk_node_t n;
    setup(&n);
    msg(&n, VK_DISARM, 40, NULL, 0);
    heartbeat(&n);
    uint8_t wrong_node[2] = {4, 1}, wrong_board[2] = {3, 1 + VK_BOARD_ID_SLACK + 1}, close[2] = {3, 0};
    msg(&n, VK_ARM, 41, wrong_node, 2);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_WRONG_BOARD && !n.armed);
    msg(&n, VK_ARM, 42, wrong_board, 2);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_WRONG_BOARD && !n.armed);
    msg(&n, VK_ARM, 43, NULL, 0);                      /* no body: refused */
    CHECK(last()->type == VK_NAK && !n.armed);
    msg(&n, VK_ARM, 44, close, 2);                     /* within the ADC slack: accepted */
    CHECK(last()->type == VK_ACK && n.armed);
}

/* ---------------------------------------------------------------- a held rule's coil always releases */
static void hold_flipper(vk_node_t *n)
{
    uint8_t r[8] = {0, VK_RULE_PULSE_HOLD, 4, 0, 30, 255, 40, VK_NO_SWITCH};
    msg(n, VK_RULE_SET, 50, r, 8);
    for (int i = 0; i < 60; i++) { heartbeat(n); ticks(n, 1, 1u << 4); }
}

static void test_stuck_on(void)
{
    vk_node_t n;
    uint8_t all = 0xFF, port[2] = {0, VK_PORT_DRIVER};
    uint8_t drv[9] = {0, 40, 64, 0xE8, 0x03, 50, 0, 0x10, 0x27};

    setup(&n);                                         /* rule replaced while held */
    hold_flipper(&n);
    CHECK(vk_coil_out(&n.coils, 0) == 40);
    uint8_t r2[8] = {0, VK_RULE_PULSE, 7, 0, 20, 255, 0, VK_NO_SWITCH};
    msg(&n, VK_RULE_SET, 51, r2, 8);
    ticks(&n, 1, 1u << 4);
    CHECK(vk_coil_out(&n.coils, 0) == 0);

    setup(&n);                                         /* every rule cleared while held */
    hold_flipper(&n);
    msg(&n, VK_RULE_CLEAR, 52, &all, 1);
    ticks(&n, 1, 1u << 4);
    CHECK(vk_coil_out(&n.coils, 0) == 0);

    setup(&n);                                         /* its port set up again while held */
    hold_flipper(&n);
    msg(&n, VK_CONFIG_PORT, 53, port, 2);
    ticks(&n, 1, 1u << 4);
    CHECK(vk_coil_out(&n.coils, 0) == 0 && n.rules.r[0].kind == VK_RULE_NONE);

    setup(&n);                                         /* its channel configured again while held */
    hold_flipper(&n);
    msg(&n, VK_CONFIG_DRIVER, 54, drv, 9);
    ticks(&n, 1, 1u << 4);
    CHECK(vk_coil_out(&n.coils, 0) == 0);
    for (int i = 0; i < 200; i++) { heartbeat(&n); ticks(&n, 1, 1u << 4); }
    CHECK(vk_coil_out(&n.coils, 0) == 0);              /* and the still-held switch doesn't refire it */

    setup(&n);                                         /* disarmed mid-pulse: off at once */
    uint8_t p[3] = {0, 40, 255};
    msg(&n, VK_PULSE, 55, p, 3);
    ticks(&n, 5, 0);
    CHECK(vk_coil_out(&n.coils, 0) == 255);
    msg(&n, VK_DISARM, 56, NULL, 0);
    CHECK(vk_coil_out(&n.coils, 0) == 0);              /* before the next tick */
    ticks(&n, 1, 0);
    CHECK(vk_coil_out(&n.coils, 0) == 0);
}

/* ---------------------------------------------------------------- rule 7: bench mode */
static void bench_ticks(vk_node_t *n, int k, uint32_t raw, bool bench) { while (k--) vk_node_tick(n, raw, true, bench); }

static void test_bench(void)
{
    vk_node_t n;
    setup(&n);
    uint8_t r[8] = {0, VK_RULE_PULSE_HOLD, 4, 0, 30, 255, 40, VK_NO_SWITCH};
    msg(&n, VK_RULE_SET, 60, r, 8);

    /* no profile saved: the switch turns everything off and nothing fires */
    bench_ticks(&n, VK_BENCH_ON_MS, 0, true);
    CHECK(n.bench_in && !n.bench && !n.armed && count_type(VK_FAULT) == 2);   /* BENCH_ON, BENCH_EMPTY */
    bench_ticks(&n, 100, 1u << 4, true);
    CHECK(vk_coil_out(&n.coils, 0) == 0);
    uint8_t arm[2] = {3, 1};
    heartbeat(&n);
    msg(&n, VK_ARM, 61, arm, 2);                       /* the host can't arm while the switch is on */
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_BENCH);
    msg(&n, VK_BENCH_SAVE, 62, NULL, 0);               /* nor save a profile */
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_BENCH);
    bench_ticks(&n, VK_BENCH_OFF_MS, 0, false);
    CHECK(!n.bench_in && !n.coils.cfg[0].configured); /* off: back to the power-on state */

    /* save a profile from a host configuration, then run it with no host at all */
    setup(&n);
    msg(&n, VK_RULE_SET, 63, r, 8);
    uint8_t saved[VK_PROFILE_MAX];
    int saved_len = 0;
    msg(&n, VK_BENCH_SAVE, 64, NULL, 0);               /* refused while armed: a flash write stalls the loop */
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_BUSY && n.profile_len == 0);
    msg(&n, VK_DISARM, 64, NULL, 0);
    msg(&n, VK_BENCH_SAVE, 64, NULL, 0);
    CHECK(last()->type == VK_ACK && n.profile_len > 0);
    memcpy(saved, n.profile, n.profile_len);
    saved_len = n.profile_len;

    static const uint8_t fw[3] = {0, 1, 0};           /* power cycle: a fresh node with the saved profile */
    vk_node_io_t io = {.send = cap_send};
    vk_node_init(&n, 3, 1, fw, &io);
    CHECK(vk_node_set_profile(&n, saved, saved_len) == 0);
    bench_ticks(&n, VK_BENCH_ON_MS - 1, 0, true);
    CHECK(!n.bench);                                   /* not until the switch has been on 500 ms */
    bench_ticks(&n, 1, 0, true);
    CHECK(n.bench && n.armed && n.coils.cfg[0].configured && n.rules.r[0].kind == VK_RULE_PULSE_HOLD);

    int edges = 0;                                     /* no heartbeat ever: still armed, watchdog runs */
    uint8_t lvl = n.wd_level;
    for (int i = 0; i < 1000; i++) { bench_ticks(&n, 1, 0, true); edges += n.wd_level != lvl; lvl = n.wd_level; }
    CHECK(n.armed && edges == 1000);

    bench_ticks(&n, 3, 1u << 4, true);                 /* the flipper works, with its limits */
    CHECK(vk_coil_out(&n.coils, 0) == 255);
    bench_ticks(&n, 100, 1u << 4, true);
    CHECK(vk_coil_out(&n.coils, 0) == 40);

    uint8_t p[3] = {0, 40, 255};                       /* host commands that fire are refused */
    msg(&n, VK_PULSE, 65, p, 3);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_BENCH);

    bench_ticks(&n, VK_BENCH_OFF_MS - 1, 1u << 4, false);   /* switch off: everything off within 20 ms */
    CHECK(n.bench);
    bench_ticks(&n, 1, 1u << 4, false);
    CHECK(!n.bench && !n.armed && vk_coil_out(&n.coils, 0) == 0 && !n.coils.cfg[0].configured);
    edges = 0;
    for (int i = 0; i < 100; i++) { bench_ticks(&n, 1, 0, false); edges += n.wd_level != lvl; lvl = n.wd_level; }
    CHECK(edges == 0);

    /* the host's DISARM stops bench mode until the switch is cycled */
    bench_ticks(&n, VK_BENCH_ON_MS, 0, true);
    CHECK(n.bench && n.armed);
    msg(&n, VK_DISARM, 66, NULL, 0);
    CHECK(!n.armed && !n.bench);
    bench_ticks(&n, 1000, 1u << 4, true);
    CHECK(!n.armed && vk_coil_out(&n.coils, 0) == 0);

    /* a host-armed game: the switch wins, everything is reconfigured from the profile */
    setup(&n);
    vk_node_set_profile(&n, saved, saved_len);
    uint8_t e[6] = {0, 10, 255, 32, 0, 0};
    msg(&n, VK_ENABLE, 67, e, 6);
    heartbeat(&n);
    bench_ticks(&n, 20, 0, true);
    CHECK(vk_coil_out(&n.coils, 0) == 32);             /* a 20 ms blip of the switch does nothing */
    heartbeat(&n);
    bench_ticks(&n, 5, 0, false);
    heartbeat(&n);
    nsent = 0;
    bench_ticks(&n, VK_BENCH_ON_MS, 0, true);
    CHECK(n.bench && count_type(VK_FAULT) == 1 && vk_coil_out(&n.coils, 0) == 0);   /* the host's hold dropped */

    /* a corrupt profile is never loaded */
    saved[10] ^= 1;
    CHECK(vk_node_set_profile(&n, saved, saved_len) == -1);
    CHECK(vk_node_set_profile(&n, saved, 10) == -1);
}

/* ---------------------------------------------------------------- misc */
static void test_misc(void)
{
    vk_node_t n;
    setup(&n);
    uint8_t rb[1] = {1};                               /* no reboot into the bootloader while armed */
    msg(&n, VK_REBOOT, 19, rb, 1);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_BUSY);
    msg(&n, VK_HELLO, 20, NULL, 0);
    CHECK(last()->type == VK_IDENT && last()->body[0] == VK_PROTO_VERSION && last()->body[4] == 3);
    msg(&n, 0x7E, 21, NULL, 0);
    CHECK(last()->type == VK_NAK && last()->body[0] == VK_NAK_TYPE);
    uint8_t d[1] = {0};                                /* DISABLE is accepted even when disarmed */
    msg(&n, VK_DISARM, 22, NULL, 0);
    msg(&n, VK_DISABLE, 23, d, 1);
    CHECK(last()->type == VK_ACK);
}

int main(void)
{
    test_frame();
    test_unconfigured();
    test_limits();
    test_host_lost();
    test_watchdog();
    test_rules();
    test_loop();
    test_switches();
    test_hw_refuses();
    test_arm_identity();
    test_stuck_on();
    test_bench();
    test_misc();
    printf("%d checks, %d failed\n", checks, fails);
    return fails != 0;
}
