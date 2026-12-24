/* vk_coil: driver channels with hard limits (PROTOCOL.md, safety rule 2). Pure C. MIT.
 *
 * Runs from a 1 ms tick. Every channel starts unconfigured and off; an unconfigured channel never
 * turns on. Every pulse ends after at most max_pulse_ms (never above VK_MAX_PULSE_MS); holding is
 * limited to hold_max_power and hold_max_ms. Outputs are a duty, 0-255, read with vk_coil_out(). */
#pragma once
#include <stdbool.h>
#include <stdint.h>

#define VK_CHANNELS 20                 /* 5 ports x 4 signals */
#define VK_MAX_PULSE_MS 255            /* firmware ceiling for any pulse */
#define VK_HOLD_NONE 0                 /* hold_max_ms: the channel may not hold */
#define VK_HOLD_UNLIMITED 0xFFFF       /* hold_max_ms: no time limit at <= hold_max_power */

typedef struct {
    bool configured;
    uint8_t max_pulse_ms;              /* 1-255 */
    uint8_t hold_max_power;            /* 0-255 */
    uint16_t hold_max_ms;              /* VK_HOLD_NONE, 1-65534 ms, or VK_HOLD_UNLIMITED */
    uint16_t rest_ms;                  /* minimum off time before a rule may fire it again */
    uint16_t pwm_hz;                   /* for the hardware layer; not used here */
} vk_coil_cfg_t;

typedef enum { VK_COIL_OFF, VK_COIL_PULSE, VK_COIL_HOLD } vk_coil_state_t;

typedef struct {
    vk_coil_state_t state;
    uint16_t pulse_left;               /* ms of pulse still to run */
    uint8_t pulse_power, hold_power;
    bool hold_forever;
    uint16_t hold_left;                /* ms of hold still to run, unless hold_forever */
    uint16_t rest_left;                /* ms of rest still to run */
    uint8_t out;                       /* duty this tick */
} vk_coil_st_t;

typedef struct {
    vk_coil_cfg_t cfg[VK_CHANNELS];
    vk_coil_st_t st[VK_CHANNELS];
} vk_coils_t;

/* Return codes */
#define VK_OK 0
#define VK_CLIPPED 1                   /* done, but a limit cut it down */
#define VK_E_RANGE -1                  /* bad channel or body */
#define VK_E_UNCONFIGURED -2

void vk_coils_init(vk_coils_t *c);
int vk_coil_configure(vk_coils_t *c, int ch, const vk_coil_cfg_t *cfg);   /* also turns it off */
void vk_coil_unconfigure(vk_coils_t *c, int ch);

int vk_coil_pulse(vk_coils_t *c, int ch, uint8_t ms, uint8_t power);
/* Pulse, then hold. hold_ms 0 = until vk_coil_disable (still capped by hold_max_ms). */
int vk_coil_enable(vk_coils_t *c, int ch, uint8_t pulse_ms, uint8_t pulse_power, uint8_t hold_power,
                   uint16_t hold_ms);
void vk_coil_end_pulse(vk_coils_t *c, int ch);    /* drop to hold (or off) now: end-of-stroke */
void vk_coil_disable(vk_coils_t *c, int ch);
void vk_coil_all_off(vk_coils_t *c);

void vk_coil_tick(vk_coils_t *c);                 /* call every 1 ms */

static inline uint8_t vk_coil_out(const vk_coils_t *c, int ch) { return c->st[ch].out; }
static inline bool vk_coil_active(const vk_coils_t *c, int ch) { return c->st[ch].state != VK_COIL_OFF; }
static inline bool vk_coil_resting(const vk_coils_t *c, int ch) { return c->st[ch].rest_left > 0; }
