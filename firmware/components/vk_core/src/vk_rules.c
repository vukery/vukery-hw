/* vk_rules: local switch -> coil rules. MIT. */
#include "vk_rules.h"
#include <string.h>

void vk_rules_init(vk_rules_t *rs)
{
    memset(rs, 0, sizeof *rs);
}

static void release(vk_rules_t *rs, vk_coils_t *c, int id)
{
    vk_rule_t *r = &rs->r[id];
    if (r->active && r->kind != VK_RULE_PULSE)
        vk_coil_disable(c, r->ch);
    r->active = false;
}

int vk_rule_set(vk_rules_t *rs, vk_coils_t *c, int id, const vk_rule_t *rule)
{
    if (id < 0 || id >= VK_RULES)
        return -1;
    if (rule->kind < VK_RULE_PULSE || rule->kind > VK_RULE_PULSE_CANCEL)
        return -1;
    if (rule->sw >= VK_SWITCHES || rule->ch >= VK_CHANNELS)
        return -1;
    if (rule->kind == VK_RULE_PULSE_CANCEL && rule->cancel_sw >= VK_SWITCHES)
        return -1;
    if (!c->cfg[rule->ch].configured)
        return -2;
    release(rs, c, id);
    rs->r[id] = *rule;
    rs->r[id].active = false;
    return 0;
}

void vk_rule_clear(vk_rules_t *rs, vk_coils_t *c, int id)
{
    for (int i = 0; i < VK_RULES; i++) {
        if (id != 0xFF && i != id)
            continue;
        release(rs, c, i);
        rs->r[i].kind = VK_RULE_NONE;
    }
}

void vk_rules_release(vk_rules_t *rs, vk_coils_t *c)
{
    for (int i = 0; i < VK_RULES; i++)
        release(rs, c, i);
}

int vk_rules_tick(vk_rules_t *rs, vk_coils_t *c, const vk_switches_t *s, bool armed)
{
    int clipped = 0;
    for (int i = 0; i < VK_RULES; i++) {
        vk_rule_t *r = &rs->r[i];
        if (r->kind == VK_RULE_NONE)
            continue;
        bool closed = vk_switch_closed(s, r->sw);

        if (r->active) {
            if (!closed) {                      /* rule 5: the switch opened, the coil releases */
                release(rs, c, i);
                continue;
            }
            if (r->kind == VK_RULE_PULSE_CANCEL && vk_switch_closed(s, r->cancel_sw))
                vk_coil_end_pulse(c, r->ch);
            continue;
        }
        if (!armed || !vk_switch_rose(s, r->sw) || vk_coil_resting(c, r->ch))
            continue;

        int rc = r->kind == VK_RULE_PULSE
                     ? vk_coil_pulse(c, r->ch, r->pulse_ms, r->pulse_power)
                     : vk_coil_enable(c, r->ch, r->pulse_ms, r->pulse_power, r->hold_power, 0);
        if (rc >= 0)
            r->active = true;
        if (rc == VK_CLIPPED)
            clipped++;
    }
    return clipped;
}
