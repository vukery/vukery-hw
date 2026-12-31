// ch32fun settings for the proximity rollover switch (CH32X035G8U6, 3.3 V, internal 48 MHz clock)
#ifndef _FUNCONFIG_H
#define _FUNCONFIG_H

#define FUNCONF_USE_HSI           1
#define FUNCONF_SYSTICK_USE_HCLK  1  // SysTick counts the 48 MHz clock: it times the oscillator
#define FUNCONF_USE_DEBUGPRINTF   1  // commands and replies through the programmer (minichlink -T)
#define FUNCONF_USE_USBPRINTF     0  // no USB on the board
#define FUNCONF_ENABLE_HPE        0
#define FUNCONF_USE_5V_VDD        0  // the board runs at 3.3 V
#define FUNCONF_DEBUG_HARDFAULT   0

#endif
