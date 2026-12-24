/* vk_switch: debounce for the 28 shift-register switches (+ 4 DIP bits). Pure C. MIT.
 * Fed the raw 32-bit scan once per 1 ms tick (bit n = 1 means switch n closed). */
#pragma once
#include <stdbool.h>
#include <stdint.h>

#define VK_SWITCHES 28
#define VK_DEBOUNCE_DEFAULT_MS 2

typedef struct {
    uint8_t close_ms[VK_SWITCHES], open_ms[VK_SWITCHES];
    bool report[VK_SWITCHES];
    uint8_t count[VK_SWITCHES];        /* ms the raw input has disagreed with the stable state */
    uint32_t stable;                   /* debounced states */
    uint32_t rose, fell;               /* edges in the last tick */
    bool primed;                       /* first scan sets the state without edges */
} vk_switches_t;

void vk_switches_init(vk_switches_t *s);
int vk_switch_configure(vk_switches_t *s, int sw, uint8_t close_ms, uint8_t open_ms, bool report);
void vk_switch_tick(vk_switches_t *s, uint32_t raw);

static inline bool vk_switch_closed(const vk_switches_t *s, int sw) { return (s->stable >> sw) & 1u; }
static inline bool vk_switch_rose(const vk_switches_t *s, int sw) { return (s->rose >> sw) & 1u; }
static inline bool vk_switch_fell(const vk_switches_t *s, int sw) { return (s->fell >> sw) & 1u; }
