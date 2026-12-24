/* vk_switch: debounce. MIT. */
#include "vk_switch.h"
#include <string.h>

void vk_switches_init(vk_switches_t *s)
{
    memset(s, 0, sizeof *s);
    for (int i = 0; i < VK_SWITCHES; i++)
        s->close_ms[i] = s->open_ms[i] = VK_DEBOUNCE_DEFAULT_MS;
}

int vk_switch_configure(vk_switches_t *s, int sw, uint8_t close_ms, uint8_t open_ms, bool report)
{
    if (sw < 0 || sw >= VK_SWITCHES)
        return -1;
    s->close_ms[sw] = close_ms ? close_ms : 1;
    s->open_ms[sw] = open_ms ? open_ms : 1;
    s->report[sw] = report;
    s->count[sw] = 0;
    return 0;
}

void vk_switch_tick(vk_switches_t *s, uint32_t raw)
{
    const uint32_t mask = (1u << VK_SWITCHES) - 1;
    raw &= mask;
    s->rose = s->fell = 0;
    if (!s->primed) {
        s->stable = raw;
        s->primed = true;
        return;
    }
    uint32_t diff = raw ^ s->stable;
    for (int i = 0; i < VK_SWITCHES; i++) {
        uint32_t bit = 1u << i;
        if (!(diff & bit)) {
            s->count[i] = 0;
            continue;
        }
        uint8_t need = (raw & bit) ? s->close_ms[i] : s->open_ms[i];
        if (++s->count[i] >= need) {
            s->count[i] = 0;
            s->stable ^= bit;
            if (raw & bit)
                s->rose |= bit;
            else
                s->fell |= bit;
        }
    }
}
