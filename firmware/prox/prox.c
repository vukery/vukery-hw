// Proximity rollover switch firmware (CH32X035G8U6). The hardware layer: the oscillator timer,
// the output, the 12 V reading, USB commands and the restart into the bootloader. The detection
// itself is prox_sense.c, tested on a computer.
//
// Pins (boards/proximity-rollover-switch):
//   PA2  oscillator in: TIM2's external clock (ETR, with TIM2 remap 5)
//   PA3  12 V sense, ADC channel 3, through 100k / 10k
//   PA4  output FET gate: high pulls SW to ground (= ball)
//   PA5  LED
//   PC16/PC17 USB (PC17 held high at power-on by BOOT starts the chip's own USB bootloader)
#include <stdio.h>
#include <string.h>

#include "ch32fun.h"
#include "fsusb.h"
#include "prox_sense.h"

#define PROX_VERSION "0.1.0"

#define PIN_OSC    PA2
#define PIN_VSENSE PA3
#define PIN_OUT    PA4
#define PIN_LED    PA5
#define ADC_VSENSE 3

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
	uint16_t etps = etr_div == 8 ? TIM_ETPS : etr_div == 4 ? TIM_ETPS_1 : etr_div == 2 ? TIM_ETPS_0 : 0;
	TIM2->SMCFGR = TIM_ECE | etps; // external clock mode 2 from ETR, rising edge, no filter
	TIM2->PSC = 0;
	TIM2->ATRLR = (uint16_t)(reload - 1);
	TIM2->SWEVGR = TIM_UG;
	TIM2->CNT = 0;
	TIM2->INTFR = 0;
	if (irq) TIM2->DMAINTENR = TIM_UIE;
	TIM2->CTLR1 = TIM_ARPE | TIM_CEN;
}

// Counts the oscillator for 1 ms; returns its frequency in Hz (0 if it is not running).
static uint32_t osc_measure(void)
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
		if (hz / etr_div > 8000000 && etr_div < 8) { etr_div *= 2; continue; }
		return n < 20 ? 0 : hz;
	}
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
	NVIC_SetPriority(TIM2_IRQn, 0x00); // ahead of USB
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

// The 12 V line in millivolts (0 on USB power alone, less the diode).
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

// --- Bootloader -----------------------------------------------------------------------------

static void restart_to_bootloader(void)
{
	funDigitalWrite(PIN_OUT, 0);
	funDigitalWrite(PIN_LED, 0);
	NVIC_DisableIRQ(TIM2_IRQn);
	NVIC_DisableIRQ(USB_IRQn);
	AFIO->CTLR &= ~(UDP_PUE_MASK | UDM_PUE_MASK); // let go of the bus so the host sees us leave
	USBFS->BASE_CTRL = 0;
	Delay_Ms(50);
	FLASH->BOOT_MODEKEYR = FLASH_KEY1;
	FLASH->BOOT_MODEKEYR = FLASH_KEY2;
	FLASH->STATR = FLASH_STATR_BOOT_MODE; // start from the boot area (the built-in USB bootloader)
	RCC->RSTSCKR |= RCC_RMVF;
	PFIC->CFGR = 0xBEEF0080; // system reset
	for (;;) {}
}

// --- Commands over USB ------------------------------------------------------------------------
// One per line: info, live, quiet, recal, thr <ppm>, boot, help.

static prox det;
static char line[48];
static int line_n;
static volatile int line_ready;
static int live;

void HandleUSBInput(int numbytes, uint8_t *data)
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
	printf("vukery-prox " PROX_VERSION " osc=%luHz cycles=%lu div=%lu rate=%d thr=%lu\r\n",
	       (unsigned long)osc_hz, (unsigned long)cycles, (unsigned long)etr_div, SAMPLE_HZ,
	       (unsigned long)prox_threshold(&det));
}

static void cmd_live_line(void)
{
	printf("sig=%ld peak=%ld thr=%lu noise=%lu ball=%d balls=%lu recals=%lu v12=%lumV%s\r\n",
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
	else if (!strcmp(a, "recal")) { prox_recal(&det); printf("ok\r\n"); }
	else if (!strncmp(a, "thr ", 4)) {
		long v = 0;
		for (char *p = a + 4; *p >= '0' && *p <= '9'; p++) v = v * 10 + (*p - '0');
		if (v >= 20 && v <= 60000) { det.cfg.on_min_ppm = (uint16_t)v; printf("ok thr=%ld (until restart)\r\n", v); }
		else printf("thr must be 20 to 60000 ppm\r\n");
	}
	else if (!strcmp(a, "boot")) { printf("ok, restarting into the bootloader\r\n"); Delay_Ms(20); restart_to_bootloader(); }
	else printf("commands: info, live, quiet, recal, thr <ppm>, boot\r\n");
}

// --- Main loop ------------------------------------------------------------------------------

int main(void)
{
	SystemInit();
	funGpioInitAll();
	RCC->APB2PCENR |= RCC_APB2Periph_AFIO;
	RCC->APB1PCENR |= RCC_APB1Periph_TIM2;

	funPinMode(PIN_OUT, GPIO_CFGLR_OUT_10Mhz_PP);
	funDigitalWrite(PIN_OUT, 0);
	funPinMode(PIN_LED, GPIO_CFGLR_OUT_10Mhz_PP);
	funDigitalWrite(PIN_LED, 0);
	funPinMode(PIN_OSC, GPIO_CFGLR_IN_FLOAT);
	funPinMode(PIN_VSENSE, GPIO_CFGLR_IN_ANALOG);
	AFIO->PCFR1 = (AFIO->PCFR1 & ~AFIO_PCFR1_TIM2_REMAP) | (5u << 18); // TIM2_ETR on PA2

	adc_init();
	USBFSSetup();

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
