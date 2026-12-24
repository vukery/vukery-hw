/* vk_rules: switch -> coil rules that run on the node every tick (flippers, slings, pops). MIT.
 * PROTOCOL.md safety rule 5: when a rule's switch opens, its coil turns off on the same tick. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "vk_coil.h"
#include "vk_switch.h"

#define VK_RULES 32
#define VK_NO_SWITCH 0xFF

typedef enum {
    VK_RULE_NONE = 0,
    VK_RULE_PULSE = 1,          /* close -> pulse */
    VK_RULE_PULSE_HOLD = 2,     /* close -> pulse, then hold until open */
    VK_RULE_PULSE_CANCEL = 3,   /* like 2; cancel_sw closing ends the pulse early (end-of-stroke) */
} vk_rule_kind_t;

typedef struct {
    uint8_t kind, sw, ch, pulse_ms, pulse_power, hold_power, cancel_sw;
    bool active;                /* fired and its switch not yet open */
} vk_rule_t;

typedef struct {
    vk_rule_t r[VK_RULES];
} vk_rules_t;

void vk_rules_init(vk_rules_t *rs);
int vk_rule_set(vk_rules_t *rs, vk_coils_t *c, int id, const vk_rule_t *rule);   /* 0, or -1 */
void vk_rule_clear(vk_rules_t *rs, vk_coils_t *c, int id);                       /* id 0xFF = all */
void vk_rules_release(vk_rules_t *rs, vk_coils_t *c);   /* turn off every active rule's coil */

/* After vk_switch_tick and before vk_coil_tick. armed = false: rules are watched but never fire.
 * Returns how many rule commands were clipped by a channel's limits this tick. */
int vk_rules_tick(vk_rules_t *rs, vk_coils_t *c, const vk_switches_t *s, bool armed);
