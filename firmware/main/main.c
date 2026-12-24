/* vukery-hw node firmware: the hardware layer around vk_core. ESP-IDF, ESP32-S3. MIT.
 *
 * Core 1 runs the 1 ms control loop: take queued frames, scan the switches, run vk_node_tick, put
 * the coil duties on the pins and toggle the watchdog. Core 0 reads USB and queues frames for it,
 * so a slow or noisy host never delays the loop. All node state is touched only on core 1.
 *
 * Not in v0 yet: the CAN chain (frames for other node numbers are dropped), LED chains and servos
 * (ports can be set to those kinds, but nothing drives them). */
#include <stdio.h>
#include <string.h>
#include "driver/gpio.h"
#include "driver/ledc.h"
#include "driver/usb_serial_jtag.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_app_desc.h"
#include "esp_rom_sys.h"
#include "esp_system.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include "nvs.h"
#include "nvs_flash.h"
#include "soc/rtc_cntl_reg.h"
#include "vk_frame.h"
#include "vk_node.h"

/* ------------------------------------------------------------------ pins (boards/node-board/README.md) */
#define PIN_WATCHDOG GPIO_NUM_0
#define PIN_DATA GPIO_NUM_1
#define PIN_LOOP GPIO_NUM_2
#define PIN_LOAD GPIO_NUM_39     /* inverted by a 2N3904: GPIO high = CD4021 P/S low (shift) */
#define PIN_CLK GPIO_NUM_40      /* inverted: GPIO high -> low = CD4021 clock rising edge */
#define PIN_RUN GPIO_NUM_47
#define PIN_BENCH GPIO_NUM_38    /* pin 6 of P1-P5: low = a driver board's BENCH switch is on */
#define ADC_BOARD_ID ADC_CHANNEL_2   /* GPIO 3 on ADC1 */

static const gpio_num_t PORT_PIN[VK_PORTS][4] = {
    {4, 5, 6, 7}, {15, 16, 17, 18}, {8, 9, 10, 11}, {12, 13, 14, 21}, {43, 44, 45, 46},
};
#define CH_PIN(ch) PORT_PIN[(ch) / 4][(ch) % 4]

/* ------------------------------------------------------------------ state */
static vk_node_t node;
static QueueHandle_t rx_queue;
typedef struct { uint8_t n; uint8_t buf[VK_FRAME_MAX]; } rx_item_t;
static volatile int reboot_mode = -1;

/* ------------------------------------------------------------------ switch scan
 * Four chained CD4021Bs. After a load, U1's D7 is on DATA; each clock brings the next bit, down to
 * U1 D0, then U2 D7 ... U4 D0. D7 of register k is DIP switch k; D0..D6 are its jack's lines 1..7.
 * A closed switch (or a DIP switch set ON) pulls its input low. */
static uint32_t scan(uint8_t *dip)
{
    uint32_t raw = 0;
    uint8_t d = 0;
    gpio_set_level(PIN_LOAD, 0);          /* P/S high: load the inputs */
    esp_rom_delay_us(2);
    gpio_set_level(PIN_LOAD, 1);          /* P/S low: shift */
    esp_rom_delay_us(1);
    for (int b = 0; b < 32; b++) {
        if (b) {
            gpio_set_level(PIN_CLK, 0);   /* clock rises at the register */
            esp_rom_delay_us(2);
            gpio_set_level(PIN_CLK, 1);
            esp_rom_delay_us(1);
        }
        int closed = gpio_get_level(PIN_DATA) == 0;
        int reg = b / 8, bit = 7 - b % 8;
        if (!closed)
            continue;
        if (bit == 7)
            d |= (uint8_t)(1u << reg);
        else
            raw |= 1u << (reg * 7 + bit);
    }
    if (dip)
        *dip = d;
    return raw;
}

/* ------------------------------------------------------------------ driver outputs
 * A channel that may hold needs PWM: it gets one of the 8 LEDC channels (and one of 4 timers, one
 * per frequency). A pulse-only channel is a plain pin, on for any duty above 0. */
#define LEDC_NONE -1
static int8_t ch_ledc[VK_CHANNELS];
static uint8_t ch_duty[VK_CHANNELS];
static bool ledc_used[LEDC_CHANNEL_MAX];
static uint16_t timer_hz[LEDC_TIMER_MAX];
static uint8_t timer_refs[LEDC_TIMER_MAX];
static int8_t ledc_timer_of[LEDC_CHANNEL_MAX];

static void pin_low(gpio_num_t p)
{
    gpio_reset_pin(p);
    gpio_set_direction(p, GPIO_MODE_OUTPUT);
    gpio_set_level(p, 0);
}

static void release_pwm(int ch)
{
    int l = ch_ledc[ch];
    if (l == LEDC_NONE)
        return;
    ledc_stop(LEDC_LOW_SPEED_MODE, l, 0);
    ledc_used[l] = false;
    timer_refs[ledc_timer_of[l]]--;
    ch_ledc[ch] = LEDC_NONE;
    pin_low(CH_PIN(ch));
}

static int hw_driver_cfg(void *ctx, int ch, const vk_coil_cfg_t *cfg)
{
    (void)ctx;
    ch_duty[ch] = 0;
    if (cfg->hold_max_ms == VK_HOLD_NONE) {
        release_pwm(ch);
        gpio_set_level(CH_PIN(ch), 0);
        return 0;
    }
    uint16_t hz = cfg->pwm_hz ? cfg->pwm_hz : 10000;
    release_pwm(ch);
    int t = -1, l = -1;
    for (int i = 0; i < LEDC_TIMER_MAX && t < 0; i++)
        if (timer_refs[i] && timer_hz[i] == hz)
            t = i;
    for (int i = 0; i < LEDC_TIMER_MAX && t < 0; i++)
        if (!timer_refs[i]) {
            ledc_timer_config_t tc = {.speed_mode = LEDC_LOW_SPEED_MODE, .duty_resolution = LEDC_TIMER_8_BIT,
                                      .timer_num = i, .freq_hz = hz, .clk_cfg = LEDC_AUTO_CLK};
            if (ledc_timer_config(&tc) != ESP_OK)
                return 1;
            timer_hz[i] = hz;
            t = i;
        }
    for (int i = 0; i < LEDC_CHANNEL_MAX && l < 0; i++)
        if (!ledc_used[i])
            l = i;
    if (t < 0 || l < 0)
        return 1;                         /* out of PWM: the node NAKs the configuration */
    ledc_channel_config_t cc = {.gpio_num = CH_PIN(ch), .speed_mode = LEDC_LOW_SPEED_MODE, .channel = l,
                                .intr_type = LEDC_INTR_DISABLE, .timer_sel = t, .duty = 0, .hpoint = 0};
    if (ledc_channel_config(&cc) != ESP_OK)
        return 1;
    ledc_used[l] = true;
    ledc_timer_of[l] = (int8_t)t;
    timer_refs[t]++;
    ch_ledc[ch] = (int8_t)l;
    return 0;
}

static void hw_port_kind(void *ctx, int port, int kind)
{
    (void)ctx;
    (void)kind;
    for (int s = 0; s < 4; s++) {          /* every kind starts with its pins low */
        int ch = port * 4 + s;
        release_pwm(ch);
        pin_low(CH_PIN(ch));
        ch_duty[ch] = 0;
    }
}

static void apply_outputs(void)
{
    for (int ch = 0; ch < VK_CHANNELS; ch++) {
        if (node.port_kind[ch / 4] != VK_PORT_DRIVER)
            continue;
        uint8_t d = vk_coil_out(&node.coils, ch);
        if (d == ch_duty[ch])
            continue;
        ch_duty[ch] = d;
        if (ch_ledc[ch] != LEDC_NONE) {
            ledc_set_duty(LEDC_LOW_SPEED_MODE, ch_ledc[ch], d == 255 ? 256 : d);   /* 256 = fully on */
            ledc_update_duty(LEDC_LOW_SPEED_MODE, ch_ledc[ch]);
        } else {
            gpio_set_level(CH_PIN(ch), d > 0);
        }
    }
}

/* ------------------------------------------------------------------ USB */
static void hw_send(void *ctx, uint8_t type, uint8_t seq, const uint8_t *body, uint8_t len)
{
    (void)ctx;
    uint8_t wire[VK_COBS_MAX];
    size_t n = vk_frame_build(node.number, type, seq, body, len, wire);
    if (n)
        usb_serial_jtag_write_bytes(wire, n, 0);   /* never block the control loop */
}

static void hw_reboot(void *ctx, int into_bootloader)
{
    (void)ctx;
    reboot_mode = into_bootloader;
}

/* ------------------------------------------------------------------ bench profile in flash */
static void hw_save_profile(void *ctx, const uint8_t *p, int len)
{
    (void)ctx;
    nvs_handle_t h;
    if (nvs_open("vukery", NVS_READWRITE, &h) != ESP_OK)
        return;
    if (len > 0)
        nvs_set_blob(h, "bench", p, (size_t)len);
    else
        nvs_erase_key(h, "bench");
    nvs_commit(h);
    nvs_close(h);
}

static void load_profile(void)
{
    static uint8_t p[VK_PROFILE_MAX];
    size_t len = sizeof p;
    nvs_handle_t h;
    if (nvs_open("vukery", NVS_READONLY, &h) != ESP_OK)
        return;
    if (nvs_get_blob(h, "bench", p, &len) == ESP_OK)
        vk_node_set_profile(&node, p, (int)len);   /* ignored if it doesn't check out */
    nvs_close(h);
}

static void usb_task(void *arg)
{
    (void)arg;
    static vk_rx_t rx;
    static rx_item_t item;
    uint8_t buf[64];
    vk_rx_init(&rx);
    for (;;) {
        int n = usb_serial_jtag_read_bytes(buf, sizeof buf, pdMS_TO_TICKS(10));
        for (int i = 0; i < n; i++) {
            vk_msg_t m;
            if (!vk_rx_byte(&rx, buf[i], &m))
                continue;
            if (m.node != node.number && m.node != 0xFF)
                continue;                 /* TODO(v0): relay to the CAN chain */
            item.n = (uint8_t)(m.len + VK_FRAME_HDR + 2);
            memcpy(item.buf, rx.dec, item.n);
            xQueueSend(rx_queue, &item, 0);   /* full queue: dropped, the host retries */
        }
    }
}

/* ------------------------------------------------------------------ control loop (core 1) */
static void control_task(void *arg)
{
    (void)arg;
    static rx_item_t item;
    TickType_t wake = xTaskGetTickCount();
    for (;;) {
        vTaskDelayUntil(&wake, 1);
        for (int k = 0; k < 8 && xQueueReceive(rx_queue, &item, 0); k++) {
            vk_msg_t m;
            if (vk_frame_parse(item.buf, item.n, &m) == 0)
                vk_node_handle(&node, &m);
        }
        vk_node_tick(&node, scan(NULL), gpio_get_level(PIN_LOOP), gpio_get_level(PIN_BENCH) == 0);
        apply_outputs();
        gpio_set_level(PIN_WATCHDOG, node.wd_level);

        /* RUN: solid when armed, 2 Hz when the host is heard, 0.5 Hz when waiting, long-on short-off in
         * bench mode; a 15 ms dark
         * blip on top for frames received, at most every 100 ms, so traffic is visible */
        static uint32_t seen, blip_until, next_blip;
        uint32_t t = node.ms;
        if (node.frames != seen) {
            seen = node.frames;
            if (t >= next_blip) {
                blip_until = t + 15;
                next_blip = t + 100;
            }
        }
        int run = node.bench ? (t % 1000) < 800           /* bench mode: long on, short off */
                  : node.armed ? 1 : node.host_heard ? (t / 250) & 1 : (t / 1000) & 1;
        gpio_set_level(PIN_RUN, t < blip_until ? !run : run);

        if (reboot_mode >= 0 && !node.armed) {
            vk_node_disarm(&node);
            apply_outputs();
            vTaskDelay(pdMS_TO_TICKS(50));   /* let the ACK out */
            if (reboot_mode == 1)
                REG_WRITE(RTC_CNTL_OPTION1_REG, RTC_CNTL_FORCE_DOWNLOAD_BOOT);
            esp_restart();
        }
    }
}

/* ------------------------------------------------------------------ start */
static uint8_t read_board_id(void)
{
    adc_oneshot_unit_handle_t adc;
    adc_oneshot_unit_init_cfg_t uc = {.unit_id = ADC_UNIT_1};
    adc_oneshot_chan_cfg_t cc = {.atten = ADC_ATTEN_DB_12, .bitwidth = ADC_BITWIDTH_12};
    int raw = 0;
    if (adc_oneshot_new_unit(&uc, &adc) != ESP_OK)
        return 0;
    adc_oneshot_config_channel(adc, ADC_BOARD_ID, &cc);
    adc_oneshot_read(adc, ADC_BOARD_ID, &raw);
    adc_oneshot_del_unit(adc);
    return (uint8_t)(raw >> 4);
}

void app_main(void)
{
    /* every output low before anything else (PROTOCOL.md safety rule 1) */
    for (int ch = 0; ch < VK_CHANNELS; ch++) {
        pin_low(CH_PIN(ch));
        ch_ledc[ch] = LEDC_NONE;
    }
    pin_low(PIN_WATCHDOG);
    pin_low(PIN_RUN);
    pin_low(PIN_CLK);
    pin_low(PIN_LOAD);
    gpio_set_level(PIN_CLK, 1);           /* register clock idles low */
    gpio_reset_pin(PIN_DATA);
    gpio_set_direction(PIN_DATA, GPIO_MODE_INPUT);
    gpio_reset_pin(PIN_LOOP);
    gpio_set_direction(PIN_LOOP, GPIO_MODE_INPUT);
    gpio_reset_pin(PIN_BENCH);                /* pulled up on the board (10 k) and here */
    gpio_set_direction(PIN_BENCH, GPIO_MODE_INPUT);
    gpio_set_pull_mode(PIN_BENCH, GPIO_PULLUP_ONLY);

    uint8_t dip = 0;
    scan(&dip);
    uint8_t fw[3] = {0, 0, 0};
    unsigned a = 0, b = 0, c = 0;
    if (sscanf(esp_app_get_description()->version, "%u.%u.%u", &a, &b, &c) == 3) {
        fw[0] = (uint8_t)a;
        fw[1] = (uint8_t)b;
        fw[2] = (uint8_t)c;
    }
    vk_node_io_t io = {.send = hw_send, .port_kind = hw_port_kind, .driver_cfg = hw_driver_cfg,
                       .reboot = hw_reboot, .save_profile = hw_save_profile};
    vk_node_init(&node, dip, read_board_id(), fw, &io);
    if (nvs_flash_init() != ESP_OK) {         /* a damaged store is wiped: the profile is saved again */
        nvs_flash_erase();
        nvs_flash_init();
    }
    load_profile();

    usb_serial_jtag_driver_config_t uc = USB_SERIAL_JTAG_DRIVER_CONFIG_DEFAULT();
    usb_serial_jtag_driver_install(&uc);
    rx_queue = xQueueCreate(16, sizeof(rx_item_t));

    xTaskCreatePinnedToCore(control_task, "vk_ctl", 4096, NULL, configMAX_PRIORITIES - 2, NULL, 1);
    xTaskCreatePinnedToCore(usb_task, "vk_usb", 4096, NULL, 5, NULL, 0);
}
