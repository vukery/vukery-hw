#include "prox_sense.h"

// Baseline follow rates, as shifts: at 2,000 samples a second, 11 is about a second, 8 about an
// eighth of one. The baseline follows slowly toward the ball side (so a slow ball is not learned
// away) and faster the other way (warming up, steel moving off).
#define BASE_SLOW 11
#define BASE_FAST 8
#define NOISE_RATE 9
#define BQ 20 // baseline fraction bits: the slow follow still moves on a change of 0.04 ppm
#define NQ 12 // noise fraction bits

void prox_cfg_default(prox_cfg *c)
{
	c->on_min_ppm = 150;
	c->noise_k = 8;
	c->n_on = 3;
	c->n_off = 10;
	c->hold_min = 40;          // 20 ms
	c->stuck_max = 2000u * 20; // 20 s
	c->settle = 100;
	c->calib = 512;
	c->range_ppm = 100000;     // 10 %
	c->range_n = 200;
	c->avg = 4;
	c->calib_spread_ppm = 2000;
}

void prox_init(prox *p, const prox_cfg *c)
{
	*p = (prox){0};
	p->cfg = *c;
	if (p->cfg.n_on == 0) p->cfg.n_on = 1;
	if (p->cfg.n_off == 0) p->cfg.n_off = 1;
	if (p->cfg.calib == 0) p->cfg.calib = 1;
	if (p->cfg.avg == 0) p->cfg.avg = 1;
	if (p->cfg.avg > PROX_AVG_MAX) p->cfg.avg = PROX_AVG_MAX;
	prox_recal(p);
	p->recals = 0;
}

void prox_recal(prox *p)
{
	p->phase = PROX_SETTLE;
	p->left = p->cfg.settle;
	p->sum = 0;
	p->ball = false;
	p->out = false;
	p->run = 0;
	p->on_for = 0;
	p->hold_left = 0;
	p->odd = 0;
	p->sig_ppm = 0;
	p->wsum = 0;
	p->wn = 0;
	p->wi = 0;
	p->peak_ppm = INT32_MIN;
	p->noise_q = 0; // learned again
	p->recals++;
}

uint32_t prox_noise(const prox *p) { return p->noise_q >> NQ; }

uint32_t prox_threshold(const prox *p)
{
	uint32_t t = (uint32_t)p->cfg.noise_k * p->noise_q >> NQ;
	return t > p->cfg.on_min_ppm ? t : p->cfg.on_min_ppm;
}

int32_t prox_take_peak(prox *p)
{
	int32_t v = p->peak_ppm;
	p->peak_ppm = INT32_MIN; // the next sample sets it
	return v == INT32_MIN ? p->sig_ppm : v;
}

static int32_t signal_ppm(int64_t base_q, uint32_t ticks)
{
	int64_t d = base_q - ((int64_t)ticks << BQ);
	int64_t s = d * 1000000 / base_q;
	if (s > INT32_MAX) return INT32_MAX;
	if (s < -INT32_MAX) return -INT32_MAX;
	return (int32_t)s;
}

bool prox_step(prox *p, uint32_t raw)
{
	if (raw == 0) { // no oscillator: show no ball and start over
		if (p->phase != PROX_SETTLE || p->wn != 0 || p->left != p->cfg.settle) prox_recal(p);
		return false;
	}

	// One tick is about 40 ppm of a single sample (80 on the 24 MHz through-hole board), so the
	// detector works on the sum of the last few: finer steps for a short delay (4 samples is 2 ms).
	bool full = p->wn == p->cfg.avg;
	p->wsum += raw - (full ? p->win[p->wi] : 0);
	p->win[p->wi] = raw;
	p->wi = (uint8_t)((p->wi + 1) % p->cfg.avg);
	if (!full && ++p->wn < p->cfg.avg) return false;
	uint32_t ticks = p->wsum;

	switch (p->phase) {
	case PROX_SETTLE:
		if (p->left == 0 || --p->left == 0) {
			p->phase = PROX_CALIB;
			p->left = p->cfg.calib;
			p->sum = 0;
			p->lo = p->hi = ticks;
		}
		return false;
	case PROX_CALIB:
		p->sum += ticks;
		if (ticks < p->lo) p->lo = ticks;
		if (ticks > p->hi) p->hi = ticks;
		if ((uint64_t)(p->hi - p->lo) * 1000000 > (uint64_t)p->lo * p->cfg.calib_spread_ppm) {
			// Not steady (a ball rolling past, the oscillator still settling): start the average again.
			p->left = p->cfg.calib;
			p->sum = 0;
			p->lo = p->hi = ticks;
			return false;
		}
		if (--p->left == 0) {
			p->base_q = (int64_t)((p->sum << BQ) / p->cfg.calib);
			p->phase = PROX_RUN;
		}
		return false;
	case PROX_RUN:
		break;
	}

	int32_t s = signal_ppm(p->base_q, ticks);
	p->sig_ppm = s;
	if (s > p->peak_ppm) p->peak_ppm = s;

	int32_t lim = (int32_t)p->cfg.range_ppm;
	if (s > lim || s < -lim) {
		if (++p->odd >= p->cfg.range_n) {
			prox_recal(p);
			return false;
		}
		return p->out; // not a ball, and not something to learn from
	}
	p->odd = 0;

	int32_t on = (int32_t)prox_threshold(p);
	int32_t off = on / 2;

	if (!p->ball) {
		p->run = (s >= on) ? (uint8_t)(p->run + 1) : 0;
		if (p->run >= p->cfg.n_on) {
			p->ball = true;
			p->run = 0;
			p->on_for = 0;
			p->hold_left = p->cfg.hold_min;
			p->balls++;
		}
	} else {
		p->run = (s < off) ? (uint8_t)(p->run + 1) : 0;
		if (p->run >= p->cfg.n_off) {
			p->ball = false;
			p->run = 0;
		}
	}

	if (p->ball) {
		p->on_for++;
		if (p->cfg.stuck_max && p->on_for >= p->cfg.stuck_max) {
			// Held far longer than a ball rolls over: take what is there as the new baseline.
			p->base_q = (int64_t)ticks << BQ;
			p->ball = false;
			p->run = 0;
			p->hold_left = 0;
			p->recals++;
		}
	} else if (s < off) {
		// No ball: follow the baseline and learn the noise.
		// Constant divisors (not a variable shift): an 8-bit chip does these as shifts, where a
		// 64-bit division would take thousands of cycles.
		int64_t dx = ((int64_t)ticks << BQ) - p->base_q;
		p->base_q += (s < 0) ? dx / (1 << BASE_FAST) : dx / (1 << BASE_SLOW);
		int64_t a = s < 0 ? -(int64_t)s : s;
		if (a > 500000) a = 500000;
		int64_t n = (a << NQ) - (int64_t)p->noise_q;
		p->noise_q = (uint32_t)((int64_t)p->noise_q + n / (1 << NOISE_RATE));
	}

	if (p->hold_left) p->hold_left--;
	p->out = p->ball || p->hold_left > 0;
	return p->out;
}
