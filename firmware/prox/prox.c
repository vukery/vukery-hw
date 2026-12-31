// Proximity rollover switch firmware (CH32X035G8U6). The hardware layer: the oscillator timer,
// the output, the 12 V reading and the commands. The detection itself is prox_sense.c, tested on a
// computer. No USB: a WCH-LinkE on the SWD pins flashes the chip and carries the commands and
// replies (ch32fun's debug printf, `minichlink -T`).
//
// Pins (boards/proximity-rollover-switch):
//   PA2  oscillator in: TIM2's external clock (ETR, with TIM2 remap 5)
//   PA0  the same oscillator net: TIM2 CH1 with no remap, counted in external clock mode 1. A
//        fallback in case remap 5 does not put ETR on PA2 (not yet checked on a chip): the
//        firmware tries PA2 first, then PA0, and `info` says which one counts.
//   PA3  output FET gate: high pulls SW to ground (= ball)
//   PA4  12 V sense, ADC channel 4, through 100k / 10k (not PA3: channel 3 is missing on some
//        lots, datasheet note 3)
//   PA5  LED
//   PC18/PC19 SWD (SWDIO, SWCLK): flashing, commands and live readings
//   PC17 not used, held low by a 100k: high at power-on would start the chip's USB bootloader
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "ch32fun.h"
#include "prox_sense.h"

#define PROX_VERSION "0.2.0"

#define PIN_OSC    PA2
#define PIN_OSC_B  PA0
#define PIN_OUT    PA3
#define PIN_VSENSE PA4
#define PIN_LED    PA5
#define ADC_VSENSE 4

#define SAMPLE_HZ 2000
#define TICKS_MS (FUNCONF_SYSTEM_CORE_CLOCK / 1000)

// --- Oscillator timing ---------------------------------------------------------------------
// TIM2 counts oscillator cycles. Every `cycles` of them it interrupts, and the interrupt notes
// the 48 MHz SysTick count: the difference between two notes is one sample. Interrupt delay
// moves one note late and the next sample early by the same amount, so the detector, which
// sums a few samples, sees only the ends.

static volatile uint32_t ring[32];
static volatile uint32_t ring_head;
static uint32_t ring_tail;
static volatile uint32_t last_note;
static uint32_t cycles;   // oscillator cycles per sample
static uint32_t osc_hz;   // measured at start
static uint32_t etr_div;  // ETR prescaler (1, 2, 4 or 8) for a fast oscillator
static int osc_pa0;       // 0: ETR on PA2 (remap 5); 1: CH1 on PA0 (no remap, external clock mode 1)

void TIM2_IRQHandler(void) __attribute__((interrupt));
void TIM2_IRQHandler(void)
{
	uint32_t t = SysTick->CNTL;
	TIM2->INTFR = (uint16_t)~TIM_UIF;
	uint32_t h = ring_head;
	ring[h % 32] = t - last_note;
	last_note = t;
	ring_head = h + 1;
}

static void tim2_start(uint32_t reload, int irq)
{
	TIM2->CTLR1 = 0;
	TIM2->DMAINTENR = 0;
	if (osc_pa0) {
		// external clock mode 1: count rising edges of TI1 (CH1 on PA0), no prescaler
		AFIO->PCFR1 &= ~AFIO_PCFR1_TIM2_REMAP;
		TIM2->CCER = 0;
		TIM2->CHCTLR1 = TIM_CC1S_0;                         // CC1 is an input, mapped on TI1
		TIM2->SMCFGR = TIM_SMS | TIM_TS_2 | TIM_TS_0;       // SMS = 111, trigger TI1FP1
	} else {
		AFIO->PCFR1 = (AFIO->PCFR1 & ~AFIO_PCFR1_TIM2_REMAP) | (5u << 18); // TIM2_ETR on PA2
		uint16_t etps = etr_div == 8 ? TIM_ETPS : etr_div == 4 ? TIM_ETPS_1 : etr_div == 2 ? TIM_ETPS_0 : 0;
		TIM2->CHCTLR1 = 0;
		TIM2->SMCFGR = TIM_ECE | etps; // external clock mode 2 from ETR, rising edge, no filter
	}
	TIM2->PSC = 0;
	TIM2->ATRLR = (uint16_t)(reload - 1);
	TIM2->SWEVGR = TIM_UG;
	TIM2->CNT = 0;
	TIM2->INTFR = 0;
	if (irq) TIM2->DMAINTENR = TIM_UIE;
	TIM2->CTLR1 = TIM_ARPE | TIM_CEN;
}

// Counts the oscillator for 1 ms on the input chosen by osc_pa0; returns its frequency in Hz (0
// if nothing is counted).
static uint32_t osc_measure_on(void)
{
	NVIC_DisableIRQ(TIM2_IRQn);
	etr_div = 1;
	for (;;) {
		tim2_start(0x10000, 0);
		uint32_t t0 = SysTick->CNTL;
		while (SysTick->CNTL - t0 < TICKS_MS) {}
		uint32_t n = TIM2->CNT;
		uint32_t hz = n * 1000 * etr_div;
		// The ETR input must stay well under a quarter of 48 MHz after its prescaler.
		if (!osc_pa0 && hz / etr_div > 8000000 && etr_div < 8) { etr_div *= 2; continue; }
		return n < 20 ? 0 : hz;
	}
}

// PA2 (ETR) first; if it counts nothing, PA0 (CH1). Both pins are on the oscillator net.
static uint32_t osc_measure(void)
{
	osc_pa0 = 0;
	uint32_t hz = osc_measure_on();
	if (hz) return hz;
	osc_pa0 = 1;
	hz = osc_measure_on();
	if (!hz) osc_pa0 = 0;
	return hz;
}

static int osc_run(void)
{
	osc_hz = osc_measure();
	if (!osc_hz) return 0;
	uint32_t c = osc_hz / etr_div / SAMPLE_HZ;
	if (c < 16) c = 16;
	if (c > 0xFFFF) c = 0xFFFF;
	cycles = c;
	ring_tail = ring_head;
	last_note = SysTick->CNTL;
	tim2_start(cycles, 1);
	NVIC_SetPriority(TIM2_IRQn, 0x00);
	NVIC_EnableIRQ(TIM2_IRQn);
	return 1;
}

// --- 12 V reading -----------------------------------------------------------------------------

static void adc_init(void)
{
	RCC->APB2PCENR |= RCC_ADC1EN;
	RCC->APB2PRSTR |= RCC_ADC1RST;
	RCC->APB2PRSTR &= ~RCC_ADC1RST;
	ADC1->CTLR3 = (ADC1->CTLR3 & ~ADC_CTLR3_CLK_DIV) | ADC_CTLR3_CLK_DIV_3;
	ADC1->RSQR1 = 0;
	ADC1->RSQR2 = 0;
	ADC1->RSQR3 = ADC_VSENSE;
	ADC1->SAMPTR2 = 0x3FFFFFFF; // longest sample time: the divider is 9 kohm
	ADC1->CTLR2 |= ADC_ADON | ADC_EXTSEL;
}

// The 12 V line in millivolts, less the diode (0 when the programmer alone powers the board).
static uint32_t v12_mv(void)
{
	ADC1->CTLR2 |= ADC_SWSTART;
	uint32_t t0 = SysTick->CNTL;
	while (!(ADC1->STATR & ADC_EOC))
		if (SysTick->CNTL - t0 > TICKS_MS) return 0;
	uint32_t raw = ADC1->RDATAR & 0xFFF;
	return raw * 3300u * 11u / 4095u; // 3.3 V reference, divider 110k : 10k
}

// --- Watchdog -------------------------------------------------------------------------------

static void wdog_start(void)
{
	IWDG->CTLR = 0x5555;      // unlock
	IWDG->PSCR = 4;           // LSI / 64
	IWDG->RLDR = 1000;        // about half a second
	IWDG->CTLR = CTLR_KEY_Reload;
	IWDG->CTLR = CTLR_KEY_Enable;
}
static inline void wdog_feed(void) { IWDG->CTLR = CTLR_KEY_Reload; }

// --- Commands over the programmer ---------------------------------------------------------------
// One per line: info, live, quiet, recal, thr <ppm>, help. They arrive through the debug module
// (`minichlink -T` on the computer), as do the replies. The board runs the same with or without a
// programmer attached.

// Replies are queued and sent 7 bytes at a time (the most the debug module carries at once), only
// when the programmer has taken the last lot: printf would wait for it, and a live line takes it a
// few tens of ms to collect, long enough to overflow the sample ring. With no programmer attached
// the queue fills and new text is dropped.
static char outq[512];
static uint32_t outq_head, outq_tail;

static void say(const char *fmt, ...)
{
	char buf[160];
	va_list va;
	va_start(va, fmt);
	int n = mini_vsnprintf(buf, sizeof buf, fmt, va);
	va_end(va);
	if (n > (int)sizeof buf - 1) n = sizeof buf - 1;
	if (n <= 0 || outq_head - outq_tail + (uint32_t)n > sizeof outq) return; // full: drop it whole
	for (int i = 0; i < n; i++) outq[outq_head++ % sizeof outq] = buf[i];
}

static void say_pump(void)
{
	if (outq_head == outq_tail || !DebugPrintfBufferFree()) return;
	char chunk[7];
	int n = 0;
	while (n < 7 && outq_tail != outq_head) chunk[n++] = outq[outq_tail++ % sizeof outq];
	_write(0, chunk, n); // the buffer is free, so this does not wait
}

static prox det;
static char line[48];
static int line_n;
static volatile int line_ready;
static int live;

void handle_debug_input(int numbytes, uint8_t *data)
{
	for (int i = 0; i < numbytes; i++) {
		char c = (char)data[i];
		if (line_ready) return; // one at a time
		if (c == '\r' || c == '\n') {
			if (line_n) { line[line_n] = 0; line_ready = 1; }
		} else if (line_n < (int)sizeof(line) - 1) {
			line[line_n++] = c;
		}
	}
}

static void cmd_info(void)
{
	say("vukery-prox " PROX_VERSION " osc=%luHz on=%s cycles=%lu div=%lu rate=%d thr=%lu\r\n",
	       (unsigned long)osc_hz, osc_pa0 ? "PA0" : "PA2", (unsigned long)cycles, (unsigned long)etr_div, SAMPLE_HZ,
	       (unsigned long)prox_threshold(&det));
}

static void cmd_live_line(void)
{
	say("sig=%ld peak=%ld thr=%lu noise=%lu ball=%d balls=%lu recals=%lu v12=%lumV%s\r\n",
	       (long)det.sig_ppm, (long)prox_take_peak(&det), (unsigned long)prox_threshold(&det),
	       (unsigned long)prox_noise(&det), det.out, (unsigned long)det.balls,
	       (unsigned long)det.recals, (unsigned long)v12_mv(),
	       !osc_hz ? " NO-OSC" : det.phase != PROX_RUN ? " calibrating" : "");
}

static void run_command(void)
{
	char *a = line;
	if (!strcmp(a, "info")) cmd_info();
	else if (!strcmp(a, "live")) live = 1;
	else if (!strcmp(a, "quiet")) live = 0;
	else if (!strcmp(a, "recal")) { prox_recal(&det); say("ok\r\n"); }
	else if (!strncmp(a, "thr ", 4)) {
		long v = 0;
		for (char *p = a + 4; *p >= '0' && *p <= '9'; p++) v = v * 10 + (*p - '0');
		if (v >= 20 && v <= 60000) { det.cfg.on_min_ppm = (uint16_t)v; say("ok thr=%ld (until restart)\r\n", v); }
		else say("thr must be 20 to 60000 ppm\r\n");
	}
	else say("commands: info, live, quiet, recal, thr <ppm>\r\n");
}

// --- Main loop ------------------------------------------------------------------------------

int main(void)
{
	SystemInit();
	funGpioInitAll();
	// Unused pins: pulled up, not floating (the datasheet's advice for the lowest current). Only
	// pins this package brings out. PB5 shares PB1's pad. PC11 shares PC16's pad (pin 26, unused):
	// pulled up as PC11. PC10 shares PC17's pad, which the board holds low: left alone.
	static const uint8_t unused[] = { PA1, PA6, PA7, PB0, PB1, PB3, PB4, PB6, PB7, PB8, PB9,
	                                  PB10, PB11, PB12, PC0, PC3, PC11, PC14, PC15 };
	for (unsigned i = 0; i < sizeof unused; i++) {
		funPinMode(unused[i], GPIO_CFGLR_IN_PUPD);
		funDigitalWrite(unused[i], 1);
	}
	RCC->APB2PCENR |= RCC_APB2Periph_AFIO;
	RCC->APB1PCENR |= RCC_APB1Periph_TIM2;

	funPinMode(PIN_OUT, GPIO_CFGLR_OUT_10Mhz_PP);
	funDigitalWrite(PIN_OUT, 0);
	funPinMode(PIN_LED, GPIO_CFGLR_OUT_10Mhz_PP);
	funDigitalWrite(PIN_LED, 0);
	funPinMode(PIN_OSC, GPIO_CFGLR_IN_FLOAT);
	funPinMode(PIN_OSC_B, GPIO_CFGLR_IN_FLOAT);
	funPinMode(PIN_VSENSE, GPIO_CFGLR_IN_ANALOG);

	adc_init();

	prox_cfg cfg;
	prox_cfg_default(&cfg);
	prox_init(&det, &cfg);

	wdog_start();
	osc_run();

	uint32_t last_sample = SysTick->CNTL;
	uint32_t last_live = last_sample, last_retry = last_sample;
	for (;;) {
		wdog_feed();
		uint32_t now = SysTick->CNTL;

		while (ring_tail != ring_head) {
			uint32_t ticks = ring[ring_tail % 32];
			ring_tail++;
			bool ball = prox_step(&det, ticks);
			funDigitalWrite(PIN_OUT, ball);
			last_sample = now;
		}

		if (now - last_sample > 5 * TICKS_MS) {
			// No samples: the oscillator has stopped. Show no ball, and try to start it again.
			if (det.phase != PROX_SETTLE || osc_hz) prox_step(&det, 0);
			funDigitalWrite(PIN_OUT, 0);
			osc_hz = 0;
			if (now - last_retry > 200 * TICKS_MS) {
				last_retry = now;
				if (osc_run()) last_sample = SysTick->CNTL;
			}
		}

		// LED: on with a ball; fast blink while calibrating; slow blink with no oscillator.
		uint32_t ms = now / TICKS_MS;
		int led = !osc_hz ? (ms % 1000) < 100 : det.phase != PROX_RUN ? (ms % 125) < 40 : det.out;
		funDigitalWrite(PIN_LED, led);

		poll_input();
		say_pump();
		if (line_ready) {
			run_command();
			line_n = 0;
			line_ready = 0;
		}
		if (live && now - last_live > 100 * TICKS_MS) {
			last_live = now;
			cmd_live_line();
		}
	}
}
