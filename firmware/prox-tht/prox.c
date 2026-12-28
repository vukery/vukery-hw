// Proximity rollover switch firmware, through-hole board (AVR32DA28, 5 V, internal 24 MHz clock).
// The hardware layer: oscillator timing, the output, the LED, serial commands. The detection
// itself is ../prox/prox_sense.c, shared with the SMT board and tested on a computer.
//
// Pins (boards/proximity-rollover-switch-tht):
//   PA0  USART0 TX   to the PROG header (a USB-serial adapter's RX), 115200 8N1
//   PA1  USART0 RX   from the PROG header
//   PA2  oscillator in (74HCU04 gate 3): event channel 0 -> TCA0 counts it
//   PA3  output FET gate: high pulls SW to ground (= ball)
//   PA4  LED
//   UPDI programming on its own pin
//
// Timing, all in hardware: TCA0 counts oscillator cycles and overflows every `cycles` of them;
// the overflow event makes TCB0 (frequency mode, 24 MHz) capture its count and start again. So
// each capture is the time of `cycles` oscillator cycles, back to back, with no interrupt delay in
// it: the interrupt only collects the captures.
#include <avr/interrupt.h>
#include <avr/io.h>
#include <avr/xmega.h>
#include <stdio.h>
#include <string.h>
#include <util/atomic.h>

#include "prox_sense.h"

#define PROX_VERSION "tht-0.1.0"
#define SAMPLE_HZ 2000
#define CPU_HZ 24000000UL

#define PIN_OSC PIN2_bm
#define PIN_OUT PIN3_bm
#define PIN_LED PIN4_bm

// --- Milliseconds (TCB1) --------------------------------------------------------------------

static volatile uint32_t ms_count;

ISR(TCB1_INT_vect)
{
	TCB1.INTFLAGS = TCB_CAPT_bm;
	ms_count++;
}

static uint32_t millis(void)
{
	uint32_t m;
	ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { m = ms_count; }
	return m;
}

static void ms_start(void)
{
	TCB1.CCMP = CPU_HZ / 1000 - 1;
	TCB1.CTRLB = TCB_CNTMODE_INT_gc;
	TCB1.INTCTRL = TCB_CAPT_bm;
	TCB1.CTRLA = TCB_CLKSEL_DIV1_gc | TCB_ENABLE_bm;
}

// --- Oscillator timing ----------------------------------------------------------------------

static volatile uint16_t ring[64];
static volatile uint8_t ring_head;
static uint8_t ring_tail;
static uint32_t osc_hz;    // measured at start
static uint16_t cycles;    // oscillator cycles per sample

ISR(TCB0_INT_vect)
{
	uint16_t t = TCB0.CCMP; // reading it clears the flag
	uint8_t h = ring_head;
	ring[h & 63] = t;
	ring_head = h + 1;
}

static void tca_count(uint16_t per)
{
	TCA0.SINGLE.CTRLA = 0;
	TCA0.SINGLE.CTRLESET = TCA_SINGLE_CMD_RESET_gc;
	TCA0.SINGLE.EVCTRL = TCA_SINGLE_CNTAEI_bm | TCA_SINGLE_EVACTA_CNT_POSEDGE_gc; // count PA2's edges
	TCA0.SINGLE.PER = per;
	TCA0.SINGLE.CNT = 0;
	TCA0.SINGLE.CTRLA = TCA_SINGLE_CLKSEL_DIV1_gc | TCA_SINGLE_ENABLE_bm;
}

// Counts the oscillator for 1 ms; returns its frequency in Hz (0 if it is not running).
static uint32_t osc_measure(void)
{
	TCB0.CTRLA = 0;
	TCB0.INTCTRL = 0;
	tca_count(0xFFFF);
	uint32_t m = millis();
	while (millis() == m) {}
	uint16_t a = TCA0.SINGLE.CNT;
	m = millis();
	while (millis() == m) {}
	uint16_t n = TCA0.SINGLE.CNT - a;
	return n < 20 ? 0 : (uint32_t)n * 1000;
}

static int osc_run(void)
{
	osc_hz = osc_measure();
	// The event input is sampled at 24 MHz: it must stay well under half of that.
	if (!osc_hz || osc_hz > 10000000UL) { osc_hz = 0; return 0; }
	uint32_t c = osc_hz / SAMPLE_HZ;   // about 12,000 ticks a sample: well inside TCB0's 16 bits
	if (c < 16) c = 16;
	cycles = (uint16_t)c;
	ring_tail = ring_head;
	tca_count(cycles - 1);
	TCB0.CTRLB = TCB_CNTMODE_FRQ_gc;    // capture and restart on each event
	TCB0.EVCTRL = TCB_CAPTEI_bm;
	TCB0.INTFLAGS = TCB_CAPT_bm;
	TCB0.INTCTRL = TCB_CAPT_bm;
	TCB0.CTRLA = TCB_CLKSEL_DIV1_gc | TCB_ENABLE_bm;
	return 1;
}

// --- Serial (USART0 on PA0/PA1) -------------------------------------------------------------

static int uart_put(char c, FILE *f)
{
	(void)f;
	while (!(USART0.STATUS & USART_DREIF_bm)) {}
	USART0.TXDATAL = (uint8_t)c;
	return 0;
}
static FILE uart_out = FDEV_SETUP_STREAM(uart_put, NULL, _FDEV_SETUP_WRITE);

static void uart_start(void)
{
	PORTA.DIRSET = PIN0_bm;
	USART0.BAUD = (uint16_t)((64UL * CPU_HZ / (16UL * 115200UL)) + 0.5);
	USART0.CTRLB = USART_TXEN_bm | USART_RXEN_bm;
	stdout = &uart_out;
}

// --- Commands: one per line: info, live, quiet, recal, thr <ppm> ----------------------------

static prox det;
static char line[32];
static uint8_t line_n;
static uint8_t live;

static void cmd_info(void)
{
	printf("vukery-prox " PROX_VERSION " osc=%luHz cycles=%u rate=%d avg=%u thr=%lu\r\n",
	       (unsigned long)osc_hz, cycles, SAMPLE_HZ, det.cfg.avg, (unsigned long)prox_threshold(&det));
}

static void cmd_live_line(void)
{
	printf("sig=%ld peak=%ld thr=%lu noise=%lu ball=%d balls=%lu recals=%lu%s\r\n",
	       (long)det.sig_ppm, (long)prox_take_peak(&det), (unsigned long)prox_threshold(&det),
	       (unsigned long)prox_noise(&det), det.out, (unsigned long)det.balls, (unsigned long)det.recals,
	       !osc_hz ? " NO-OSC" : det.phase != PROX_RUN ? " calibrating" : "");
}

static void run_command(void)
{
	char *a = line;
	if (!strcmp(a, "info")) cmd_info();
	else if (!strcmp(a, "live")) live = 1;
	else if (!strcmp(a, "quiet")) live = 0;
	else if (!strcmp(a, "recal")) { prox_recal(&det); printf("ok\r\n"); }
	else if (!strncmp(a, "thr ", 4)) {
		long v = 0;
		for (char *p = a + 4; *p >= '0' && *p <= '9'; p++) v = v * 10 + (*p - '0');
		if (v >= 20 && v <= 60000) { det.cfg.on_min_ppm = (uint16_t)v; printf("ok thr=%ld (until restart)\r\n", v); }
		else printf("thr must be 20 to 60000 ppm\r\n");
	}
	else printf("commands: info, live, quiet, recal, thr <ppm>\r\n");
}

static void poll_serial(void)
{
	while (USART0.STATUS & USART_RXCIF_bm) {
		char c = (char)USART0.RXDATAL;
		if (c == '\r' || c == '\n') {
			if (line_n) { line[line_n] = 0; run_command(); line_n = 0; }
		} else if (line_n < sizeof(line) - 1) {
			line[line_n++] = c;
		}
	}
}

// --- Main loop ------------------------------------------------------------------------------

static void out_set(bool on) { if (on) PORTA.OUTSET = PIN_OUT; else PORTA.OUTCLR = PIN_OUT; }
static void led_set(bool on) { if (on) PORTA.OUTSET = PIN_LED; else PORTA.OUTCLR = PIN_LED; }

int main(void)
{
	_PROTECTED_WRITE(CLKCTRL.OSCHFCTRLA, CLKCTRL_FRQSEL_24M_gc); // internal oscillator at 24 MHz
	_PROTECTED_WRITE(CLKCTRL.MCLKCTRLB, 0);                       // no prescaler
	_PROTECTED_WRITE(WDT.CTRLA, WDT_PERIOD_512CLK_gc);            // about half a second

	PORTA.OUTCLR = PIN_OUT | PIN_LED;
	PORTA.DIRSET = PIN_OUT | PIN_LED;
	PORTA.DIRCLR = PIN_OSC;
	EVSYS.CHANNEL0 = EVSYS_CHANNEL0_PORTA_PIN2_gc;   // the oscillator
	EVSYS.USERTCA0CNTA = EVSYS_USER_CHANNEL0_gc;     //   counted by TCA0
	EVSYS.CHANNEL1 = EVSYS_CHANNEL1_TCA0_OVF_LUNF_gc; // every `cycles` of them
	EVSYS.USERTCB0CAPT = EVSYS_USER_CHANNEL1_gc;     //   TCB0 captures the time

	uart_start();
	ms_start();
	sei();

	prox_cfg cfg;
	prox_cfg_default(&cfg);
	cfg.avg = 8; // 24 MHz: summing 8 samples (4 ms) gives the same 10 ppm step as the SMT board's 4
	prox_init(&det, &cfg);

	osc_run();
	uint32_t last_sample = millis(), last_live = last_sample, last_retry = last_sample;
	for (;;) {
		__builtin_avr_wdr();
		uint32_t now = millis();

		while (ring_tail != ring_head) {
			uint16_t ticks = ring[ring_tail & 63];
			ring_tail++;
			out_set(prox_step(&det, ticks));
			last_sample = now;
		}

		if (now - last_sample > 5) {
			// No samples: the oscillator has stopped. Show no ball, and try to start it again.
			if (det.phase != PROX_SETTLE || osc_hz) prox_step(&det, 0);
			out_set(false);
			osc_hz = 0;
			if (now - last_retry > 200) {
				last_retry = now;
				if (osc_run()) last_sample = millis();
			}
		}

		// LED: on with a ball; fast blink while calibrating; slow blink with no oscillator.
		bool led = !osc_hz ? (now % 1000) < 100 : det.phase != PROX_RUN ? (now % 125) < 40 : det.out;
		led_set(led);

		poll_serial();
		if (live && now - last_live > 100) {
			last_live = now;
			cmd_live_line();
		}
	}
}
