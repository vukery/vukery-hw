/* vk_coil: driver channels with hard limits. MIT. */
#include "vk_coil.h"
#include <string.h>

static bool valid(int ch) { return ch >= 0 && ch < VK_CHANNELS; }

static void go_off(vk_coils_t *c, int ch)
{
    vk_coil_st_t *s = &c->st[ch];
    if (s->state != VK_COIL_OFF)
        s->rest_left = c->cfg[ch].rest_ms;
    s->state = VK_COIL_OFF;
    s->out = 0;
}

void vk_coils_init(vk_coils_t *c)
{
    memset(c, 0, sizeof *c);
}

int vk_coil_configure(vk_coils_t *c, int ch, const vk_coil_cfg_t *cfg)
{
    if (!valid(ch) || cfg->max_pulse_ms == 0)
        return VK_E_RANGE;
    memset(&c->st[ch], 0, sizeof c->st[ch]);
    c->cfg[ch] = *cfg;
    c->cfg[ch].configured = true;
    if (c->cfg[ch].max_pulse_ms > VK_MAX_PULSE_MS)
        c->cfg[ch].max_pulse_ms = VK_MAX_PULSE_MS;
    return VK_OK;
}

void vk_coil_unconfigure(vk_coils_t *c, int ch)
{
    if (!valid(ch))
        return;
    memset(&c->st[ch], 0, sizeof c->st[ch]);
    memset(&c->cfg[ch], 0, sizeof c->cfg[ch]);
}

int vk_coil_enable(vk_coils_t *c, int ch, uint8_t pulse_ms, uint8_t pulse_power, uint8_t hold_power,
                   uint16_t hold_ms)
{
    if (!valid(ch))
        return VK_E_RANGE;
    const vk_coil_cfg_t *k = &c->cfg[ch];
    if (!k->configured)
        return VK_E_UNCONFIGURED;
    int rc = VK_OK;

    if (pulse_ms > k->max_pulse_ms) {
        pulse_ms = k->max_pulse_ms;
        rc = VK_CLIPPED;
    }
    bool forever = false;
    if (hold_power) {
        if (k->hold_max_ms == VK_HOLD_NONE) {
            hold_power = 0;
            rc = VK_CLIPPED;
        } else {
            if (hold_power > k->hold_max_power) {
                hold_power = k->hold_max_power;
                rc = VK_CLIPPED;
            }
            if (k->hold_max_ms == VK_HOLD_UNLIMITED) {
                forever = hold_ms == 0;
            } else if (hold_ms == 0 || hold_ms > k->hold_max_ms) {
                if (hold_ms > k->hold_max_ms)
                    rc = VK_CLIPPED;
                hold_ms = k->hold_max_ms;
            }
        }
    }

    vk_coil_st_t *s = &c->st[ch];
    s->pulse_power = pulse_power;
    s->hold_power = hold_power;
    s->hold_forever = forever;
    s->hold_left = hold_ms;
    s->pulse_left = pulse_ms;
    if (pulse_ms && pulse_power)
        s->state = VK_COIL_PULSE;
    else if (hold_power && (forever || hold_ms))
        s->state = VK_COIL_HOLD;
    else
        go_off(c, ch);
    return rc;
}

int vk_coil_pulse(vk_coils_t *c, int ch, uint8_t ms, uint8_t power)
{
    return vk_coil_enable(c, ch, ms, power, 0, 0);
}

void vk_coil_end_pulse(vk_coils_t *c, int ch)
{
    if (!valid(ch) || c->st[ch].state != VK_COIL_PULSE)
        return;
    vk_coil_st_t *s = &c->st[ch];
    s->pulse_left = 0;
    if (s->hold_power && (s->hold_forever || s->hold_left))
        s->state = VK_COIL_HOLD;
    else
        go_off(c, ch);
}

void vk_coil_disable(vk_coils_t *c, int ch)
{
    if (valid(ch))
        go_off(c, ch);
}

void vk_coil_all_off(vk_coils_t *c)
{
    for (int ch = 0; ch < VK_CHANNELS; ch++)
        go_off(c, ch);
}

void vk_coil_tick(vk_coils_t *c)
{
    for (int ch = 0; ch < VK_CHANNELS; ch++) {
        vk_coil_st_t *s = &c->st[ch];
        if (!c->cfg[ch].configured) {          /* belt and braces: never drive an unconfigured channel */
            s->state = VK_COIL_OFF;
            s->out = 0;
            continue;
        }
        switch (s->state) {
        case VK_COIL_PULSE:
            if (s->pulse_left == 0) {
                vk_coil_end_pulse(c, ch);
                if (s->state == VK_COIL_HOLD)
                    goto hold;
                break;
            }
            s->out = s->pulse_power;
            s->pulse_left--;
            break;
        case VK_COIL_HOLD:
        hold:
            if (!s->hold_forever) {
                if (s->hold_left == 0) {
                    go_off(c, ch);
                    break;
                }
                s->hold_left--;
            }
            s->out = s->hold_power;
            break;
        case VK_COIL_OFF:
            s->out = 0;
            if (s->rest_left)
                s->rest_left--;
            break;
        }
    }
}
