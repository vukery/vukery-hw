// USB setup for the proximity rollover switch: one serial port (CDC ACM), for live readings,
// commands, and the restart into the bootloader. Read by ch32fun's fsusb library.
#ifndef _USB_CONFIG_H
#define _USB_CONFIG_H

#include "funconfig.h"
#include "ch32fun.h"

#define FUSB_BUFFERS_NUMBER   4 // EP0, EP1 in, EP2 out, EP3 in
#define FUSB_EP1_MODE         USBFS_EP_MODE_TX
#define FUSB_EP2_MODE         USBFS_EP_MODE_RX
#define FUSB_EP3_MODE         USBFS_EP_MODE_TX
#define FUSB_SUPPORTS_SLEEP   0
#define FUSB_HID_INTERFACES   0
#define FUSB_CURSED_TURBO_DMA 0
#define FUSB_HID_USER_REPORTS 0
#define FUSB_IO_PROFILE       0
#define FUSB_USE_HPE          FUNCONF_ENABLE_HPE
#define FUSB_USER_HANDLERS    1
#define FUSB_USE_DMA7_COPY    0
#define FUSB_VDD_5V           FUNCONF_USE_5V_VDD

#include "usb_defines.h"

// pid.codes test ID, for development only: a product shipped to others needs its own PID.
// tools/prox_flash.py finds the board by this ID and the product name.
#define PROX_USB_VID 0x1209
#define PROX_USB_PID 0x0001
#define PROX_USB_REV 0x0010

static const uint8_t device_descriptor[] = {
	18, 1,                  // length, DEVICE
	0x10, 0x01,             // USB 1.1
	0x02, 0x00, 0x00,       // class: communications device
	64,                     // EP0 packet size
	(uint8_t)PROX_USB_VID, (uint8_t)(PROX_USB_VID >> 8),
	(uint8_t)PROX_USB_PID, (uint8_t)(PROX_USB_PID >> 8),
	(uint8_t)PROX_USB_REV, (uint8_t)(PROX_USB_REV >> 8),
	1, 2, 3,                // manufacturer, product, serial strings
	1,                      // one configuration
};

static const uint8_t config_descriptor[] = {
	9, 2, 67, 0,            // CONFIGURATION, 67 bytes in all
	2, 1, 0,                // 2 interfaces, configuration 1, no name
	0x80, 50,               // bus powered, 100 mA

	// Interface 0: communications (CDC ACM), one notification endpoint
	9, 4, 0, 0, 1, 0x02, 0x02, 0x00, 0,
	5, 0x24, 0x00, 0x10, 0x01,  // header, CDC 1.10
	5, 0x24, 0x01, 0x00, 1,     // call management: none, data on interface 1
	4, 0x24, 0x02, 0x02,        // ACM: line coding and control line state
	5, 0x24, 0x06, 0, 1,        // union: control 0, data 1
	7, 5, 0x81, 0x03, 64, 0, 1, // EP1 IN, interrupt

	// Interface 1: data, bulk in and out
	9, 4, 1, 0, 2, 0x0A, 0x00, 0x00, 0,
	7, 5, 0x02, 0x02, 64, 0, 0, // EP2 OUT, bulk
	7, 5, 0x83, 0x02, 64, 0, 0, // EP3 IN, bulk
};

struct usb_string_descriptor_struct {
	uint8_t bLength;
	uint8_t bDescriptorType;
	uint16_t wString[];
};
#define PROX_STR(name, text) \
	const static struct usb_string_descriptor_struct name __attribute__((section(".rodata"))) = \
		{ sizeof(text), 3, { text } }
const static struct usb_string_descriptor_struct prox_lang __attribute__((section(".rodata"))) = { 4, 3, { 0x0409 } };
PROX_STR(prox_str_maker, u"vukery");
PROX_STR(prox_str_product, u"vukery prox");
PROX_STR(prox_str_serial, u"0");

const static struct descriptor_list_struct {
	uint32_t lIndexValue; // language/index << 16 | type << 8 | string index
	const uint8_t *addr;
	uint8_t length;
} descriptor_list[] = {
	{ 0x00000100, device_descriptor, sizeof(device_descriptor) },
	{ 0x00000200, config_descriptor, sizeof(config_descriptor) },
	{ 0x00000300, (const uint8_t *)&prox_lang, 4 },
	{ 0x04090301, (const uint8_t *)&prox_str_maker, sizeof(u"vukery") },
	{ 0x04090302, (const uint8_t *)&prox_str_product, sizeof(u"vukery prox") },
	{ 0x04090303, (const uint8_t *)&prox_str_serial, sizeof(u"0") },
};
#define DESCRIPTOR_LIST_ENTRIES (sizeof(descriptor_list) / sizeof(descriptor_list[0]))

#endif
