/* vk_frame: protocol v0 framing. MIT. */
#include "vk_frame.h"
#include <string.h>

uint16_t vk_crc16(const uint8_t *p, size_t n)
{
    uint16_t crc = 0xFFFF;                    /* CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF */
    while (n--) {
        crc ^= (uint16_t)(*p++) << 8;
        for (int i = 0; i < 8; i++)
            crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
    }
    return crc;
}

size_t vk_cobs_encode(const uint8_t *in, size_t n, uint8_t *out)
{
    size_t code_at = 0, o = 1;
    uint8_t code = 1;
    for (size_t i = 0; i < n; i++) {
        if (in[i] == 0) {
            out[code_at] = code;
            code_at = o++;
            code = 1;
        } else {
            out[o++] = in[i];
            if (++code == 0xFF) {
                out[code_at] = code;
                code_at = o++;
                code = 1;
            }
        }
    }
    out[code_at] = code;
    out[o++] = 0x00;
    return o;
}

int vk_cobs_decode(const uint8_t *in, size_t n, uint8_t *out, size_t cap)
{
    size_t i = 0, o = 0;
    while (i < n) {
        uint8_t code = in[i++];
        if (code == 0)
            return -1;
        for (uint8_t k = 1; k < code; k++) {
            if (i >= n || o >= cap || in[i] == 0)
                return -1;
            out[o++] = in[i++];
        }
        if (code != 0xFF && i < n) {
            if (o >= cap)
                return -1;
            out[o++] = 0;
        }
    }
    return (int)o;
}

size_t vk_frame_build(uint8_t node, uint8_t type, uint8_t seq, const uint8_t *body, size_t len, uint8_t *out)
{
    uint8_t raw[VK_FRAME_MAX];
    if (len > VK_BODY_MAX)
        return 0;
    raw[0] = node;
    raw[1] = type;
    raw[2] = seq;
    if (len)
        memcpy(raw + VK_FRAME_HDR, body, len);
    uint16_t crc = vk_crc16(raw, VK_FRAME_HDR + len);
    raw[VK_FRAME_HDR + len] = (uint8_t)(crc & 0xFF);
    raw[VK_FRAME_HDR + len + 1] = (uint8_t)(crc >> 8);
    return vk_cobs_encode(raw, VK_FRAME_HDR + len + 2, out);
}

int vk_frame_parse(const uint8_t *buf, size_t n, vk_msg_t *msg)
{
    if (n < VK_FRAME_HDR + 2 || n > VK_FRAME_MAX)
        return -1;
    uint16_t want = (uint16_t)(buf[n - 2] | (buf[n - 1] << 8));
    if (vk_crc16(buf, n - 2) != want)
        return -1;
    msg->node = buf[0];
    msg->type = buf[1];
    msg->seq = buf[2];
    msg->len = (uint8_t)(n - VK_FRAME_HDR - 2);
    msg->body = buf + VK_FRAME_HDR;
    return 0;
}

void vk_rx_init(vk_rx_t *rx)
{
    rx->n = 0;
    rx->overflow = 0;
}

int vk_rx_byte(vk_rx_t *rx, uint8_t b, vk_msg_t *msg)
{
    if (b != 0) {
        if (rx->n < sizeof rx->enc)
            rx->enc[rx->n++] = b;
        else
            rx->overflow = 1;
        return 0;
    }
    int ok = 0;
    if (!rx->overflow && rx->n) {
        int d = vk_cobs_decode(rx->enc, rx->n, rx->dec, sizeof rx->dec);
        ok = d > 0 && vk_frame_parse(rx->dec, (size_t)d, msg) == 0;
    }
    rx->n = 0;
    rx->overflow = 0;
    return ok;
}
