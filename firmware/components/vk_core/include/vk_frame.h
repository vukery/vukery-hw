/* vk_frame: protocol v0 framing (COBS + CRC-16/CCITT-FALSE). Pure C, no ESP-IDF. MIT. */
#pragma once
#include <stddef.h>
#include <stdint.h>

#define VK_FRAME_MAX 255                      /* largest decoded frame */
#define VK_FRAME_HDR 3                        /* node, type, seq */
#define VK_BODY_MAX (VK_FRAME_MAX - VK_FRAME_HDR - 2)
#define VK_COBS_MAX (VK_FRAME_MAX + VK_FRAME_MAX / 254 + 2)   /* encoded, with the 0x00 end */

typedef struct {
    uint8_t node, type, seq;
    uint8_t len;                              /* body length */
    const uint8_t *body;
} vk_msg_t;

uint16_t vk_crc16(const uint8_t *p, size_t n);

/* COBS. encode writes n + overhead bytes plus the trailing 0x00 and returns the total. decode takes
 * the bytes before the 0x00 and returns the decoded length, or -1 if malformed or too long. */
size_t vk_cobs_encode(const uint8_t *in, size_t n, uint8_t *out);
int vk_cobs_decode(const uint8_t *in, size_t n, uint8_t *out, size_t cap);

/* Build a complete wire frame (COBS, with the 0x00 end) into out (VK_COBS_MAX bytes). Returns its
 * length, or 0 if the body is too long. */
size_t vk_frame_build(uint8_t node, uint8_t type, uint8_t seq, const uint8_t *body, size_t len, uint8_t *out);

/* Check a decoded frame's length and CRC and point msg at its fields (msg->body points into buf).
 * Returns 0, or -1 if the frame is bad. */
int vk_frame_parse(const uint8_t *buf, size_t n, vk_msg_t *msg);

/* Byte-at-a-time receiver: feed every received byte; when a frame completes and checks out,
 * returns 1 and fills msg (valid until the next call). */
typedef struct {
    uint8_t enc[VK_COBS_MAX];
    uint8_t dec[VK_FRAME_MAX];
    size_t n;
    int overflow;
} vk_rx_t;

void vk_rx_init(vk_rx_t *rx);
int vk_rx_byte(vk_rx_t *rx, uint8_t b, vk_msg_t *msg);
