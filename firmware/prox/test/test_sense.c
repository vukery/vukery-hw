// Host tests for prox_sense: `make -C firmware/prox/test`
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#include "prox_sense.h"

static int checks, failed;
#define CHECK(c, ...) do { checks++; if (!(c)) { failed++; printf("FAIL %s:%d: ", __FILE__, __LINE__); \
	printf(__VA_ARGS__); printf("\n"); } } while (0)

#define RATE 2000          // samples a second
// Ticks per sample with no ball: 24,000 on rev A (48 MHz clock, about 1.2 MHz oscillator, about
// 600 cycles); 12,000 on the through-hole board (24 MHz clock). The tests run at both.
static double T0 = 24000.0;
static int AVG = 4; // samples summed: 4 on rev A, 8 on the through-hole board (the same 10 ppm step)

static void defaults(prox_cfg *c)
{
	prox_cfg_default(c);
	c->avg = (uint8_t)AVG;
}

static uint32_t rng = 12345;
static double gauss(void) // sum of uniforms: near enough to normal for this
{
	double s = 0;
	for (int i = 0; i < 12; i++) {
		rng = rng * 1664525u + 1013904223u;
		s += (rng >> 8) / 16777216.0;
	}
	return s - 6.0;
}

// Samples with the given ball signal (ppm), baseline offset (ppm) and noise (ppm, 1 sigma). Like
// the timers, which capture back-to-back periods, each sample is the difference of two rounded
// timestamps: the rounding carries over, so a sum of samples is right to one tick.
static double t_exact;
static long long t_said;
static uint32_t sample(double ball_ppm, double drift_ppm, double noise_ppm)
{
	double ppm = ball_ppm - drift_ppm + noise_ppm * gauss();
	t_exact += T0 * (1.0 - ppm * 1e-6);
	long long now = llround(t_exact);
	uint32_t ticks = (uint32_t)(now - t_said);
	t_said = now;
	return ticks;
}

typedef struct { int samples_on; int rises; int longest; } run_t;

static run_t run(prox *p, int n, double ball, double drift, double noise)
{
	run_t r = {0};
	int cur = 0;
	bool was = p->out;
	for (int i = 0; i < n; i++) {
		bool o = prox_step(p, sample(ball, drift, noise));
		if (o) { r.samples_on++; cur++; if (cur > r.longest) r.longest = cur; } else cur = 0;
		if (o && !was) r.rises++;
		was = o;
	}
	return r;
}

static void ready(prox *p, double noise)
{
	prox_cfg c;
	defaults(&c);
	prox_init(p, &c);
	run(p, 2 * RATE, 0, 0, noise); // settle, calibrate and learn the noise
}

static void t_startup(void)
{
	prox p;
	prox_cfg c;
	defaults(&c);
	prox_init(&p, &c);
	run_t r = run(&p, c.avg + c.settle + c.calib, 5000, 0, 3); // even with steel there, no output until running
	CHECK(r.samples_on == 0, "output during calibration (%d)", r.samples_on);
	CHECK(p.phase == PROX_RUN, "not running after calibration");
	CHECK(p.recals == 0, "recal count %u", p.recals);
}

static void t_calib_ball(void)
{
	prox p;
	prox_cfg c;
	defaults(&c);
	prox_init(&p, &c);
	run(&p, 300, 0, 0, 8);
	run(&p, 60, 3000, 0, 8); // a ball rolls past during calibration
	run(&p, RATE, 0, 0, 8);
	CHECK(p.phase == PROX_RUN, "not running");
	int32_t base_err = (int32_t)(p.base_q / (1 << 20)) - (int32_t)(AVG * T0);
	CHECK(base_err > -10 && base_err < 10, "baseline off by %d ticks after a ball in calibration", base_err);
	run_t r = run(&p, 5 * RATE, 0, 0, 8);
	CHECK(r.rises == 0, "false balls after calibration with a ball");
}

static void t_quiet(void)
{
	prox p;
	ready(&p, 8);
	run_t r = run(&p, 60 * RATE, 0, 0, 8);
	CHECK(r.rises == 0, "false balls on noise: %d", r.rises);
	CHECK(prox_noise(&p) >= 1 && prox_noise(&p) <= 10, "noise estimate %u (sigma 8, summed)", prox_noise(&p));
}

static void t_ball(void)
{
	prox p;
	ready(&p, 8);
	run_t r = run(&p, 60, 600, 0, 8); // 30 ms at 600 ppm
	CHECK(r.rises == 1, "ball rises %d", r.rises);
	CHECK(r.samples_on >= 50, "ball shown only %d samples", r.samples_on);
	r = run(&p, RATE, 0, 0, 8);
	CHECK(r.rises == 0 && !p.out, "not released after the ball");
	CHECK(p.balls == 1, "balls %u", p.balls);
}

static void t_fast_ball(void)
{
	prox p;
	ready(&p, 8);
	run_t r = run(&p, 4, 800, 0, 8); // 2 ms
	r = (run_t){r.samples_on + run(&p, 100, 0, 0, 8).samples_on, 0, 0};
	CHECK(r.samples_on >= p.cfg.hold_min - 2, "fast ball shown %d samples, want about %d", r.samples_on,
	      p.cfg.hold_min);
	CHECK(p.balls == 1, "fast ball count %u", p.balls);
}

static void t_weak(void)
{
	prox p;
	ready(&p, 8);
	run_t r = run(&p, 200, 90, 0, 8);
	CHECK(r.rises == 0, "a 90 ppm bump reported as a ball");
}

static void t_drift(void)
{
	prox p;
	ready(&p, 8);
	int rises = 0;
	for (int s = 0; s < 120; s++) // 3,000 ppm over two minutes, both ways
		rises += run(&p, RATE, 0, (s < 60 ? s : 120 - s) * 50.0, 8).rises;
	CHECK(rises == 0, "false balls on drift: %d", rises);
	run_t r = run(&p, 60, 600, 0, 8);
	CHECK(r.rises == 1, "ball after drift: %d", r.rises);
}

static void t_slow_ball(void)
{
	prox p;
	ready(&p, 8);
	// A ball creeping over the coil: up and down over 0.6 s.
	int on = 0;
	for (int i = 0; i < 1200; i++) {
		double b = 700.0 * sin(M_PI * i / 1200.0);
		bool o = prox_step(&p, sample(b, 0, 8));
		on += o;
	}
	CHECK(p.balls == 1, "slow ball counted %u times", p.balls);
	CHECK(on > 600, "slow ball shown %d samples", on);
}

static void t_stuck(void)
{
	prox p;
	ready(&p, 8);
	run(&p, 21 * RATE, 600, 0, 8);
	CHECK(!p.out, "still on after 21 s");
	CHECK(p.recals == 1, "recals %u", p.recals);
	run_t r = run(&p, 5 * RATE, 600, 0, 8);
	CHECK(r.rises == 0, "stuck steel counted again");
	r = run(&p, 5 * RATE, 0, 0, 8); // it leaves: the baseline comes back without a false ball
	CHECK(r.rises == 0, "false ball when steel left");
	r = run(&p, 60, 600, 0, 8);
	CHECK(r.rises == 1, "ball after stuck steel left: %d", r.rises);
}

static void t_dead(void)
{
	prox p;
	ready(&p, 8);
	run(&p, 10, 600, 0, 8);
	CHECK(p.out, "ball not shown");
	CHECK(!prox_step(&p, 0), "output on with no oscillator");
	CHECK(p.phase == PROX_SETTLE, "no recal on dead oscillator");
	for (int i = 0; i < 50; i++) prox_step(&p, 0);
	CHECK(!p.out, "output on with no oscillator");
}

static void t_range(void)
{
	prox p;
	ready(&p, 8);
	run_t r = run(&p, 400, -300000, 0, 8); // way off: a coil lead broken, say
	CHECK(p.recals >= 1, "no recal out of range");
	CHECK(r.rises == 0, "out-of-range low reported a ball");
	r = run(&p, 2 * RATE, 0, 0, 8);
	CHECK(p.phase == PROX_RUN, "not running again after the fault cleared");
	r = run(&p, 60, 600, 0, 8);
	CHECK(r.rises == 1, "ball after recal: %d", r.rises);
}

static void t_noisy(void)
{
	prox p;
	ready(&p, 60);
	run(&p, 5 * RATE, 0, 0, 60);
	CHECK(prox_threshold(&p) > p.cfg.on_min_ppm + 25, "threshold %u did not rise with noise", prox_threshold(&p));
	run_t r = run(&p, 60 * RATE, 0, 0, 60);
	CHECK(r.rises == 0, "false balls on heavy noise: %d", r.rises);
	r = run(&p, 60, 2000, 0, 60);
	CHECK(r.rises == 1, "strong ball in noise: %d", r.rises);
}

static void t_peak(void)
{
	prox p;
	ready(&p, 2);
	prox_take_peak(&p);
	run(&p, 20, 1000, 0, 2);
	int32_t pk = prox_take_peak(&p);
	CHECK(pk > 950 && pk < 1050, "peak %d", pk);
	run(&p, 400, 0, 0, 2);
	pk = prox_take_peak(&p);
	CHECK(pk < 950, "peak not reset: %d", pk);
}

static void suite(void)
{
	t_startup();
	t_calib_ball();
	t_quiet();
	t_ball();
	t_fast_ball();
	t_weak();
	t_drift();
	t_slow_ball();
	t_stuck();
	t_dead();
	t_range();
	t_noisy();
	t_peak();
}

int main(void)
{
	// rev A: 48 MHz, 4 summed; through-hole: 24 MHz, 8 summed (its firmware sets avg = 8)
	static const double clocks[] = {24000.0, 12000.0};
	static const int avgs[] = {4, 8};
	for (int i = 0; i < 2; i++) {
		int before = failed;
		T0 = clocks[i];
		AVG = avgs[i];
		rng = 12345;
		t_exact = 0;
		t_said = 0;
		suite();
		printf("ticks per sample %.0f, %d summed: %s\n", T0, AVG, failed == before ? "ok" : "FAILED");
	}
	printf("%d checks, %d failed\n", checks, failed);
	return failed != 0;
}
