// Ball detection for the proximity rollover switch, with no hardware in it (tested on a computer).
//
// Each sample is the time, in 48 MHz ticks, of a fixed number of oscillator cycles. A steel ball
// near the coil lowers its inductance, so the oscillator runs faster and the sample gets shorter.
// The signal is how much shorter than the baseline, in parts per million.
#ifndef PROX_SENSE_H
#define PROX_SENSE_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
	uint16_t on_min_ppm;   // the lowest the "ball" threshold may go
	uint8_t  noise_k;      // threshold = noise_k x mean noise, if that is higher than on_min_ppm
	uint8_t  n_on;         // samples in a row above the threshold to report a ball
	uint8_t  n_off;        // samples in a row below half the threshold to release it
	uint16_t hold_min;     // samples: the shortest ball reported, so a fast ball is never missed
	uint32_t stuck_max;    // samples: a ball held this long is taken as a new baseline (0 = never)
	uint16_t settle;       // samples thrown away after a (re)start, while the oscillator settles
	uint16_t calib;        // samples averaged for the first baseline
	uint32_t range_ppm;    // a signal beyond this either way is not a ball: recalibrate
	uint16_t range_n;      //   after this many samples in a row
	uint8_t  avg;          // samples summed for each step (1 to PROX_AVG_MAX)
	uint16_t calib_spread_ppm; // calibration restarts if the samples spread wider than this
} prox_cfg;

#define PROX_AVG_MAX 8

typedef enum { PROX_SETTLE, PROX_CALIB, PROX_RUN } prox_phase;

typedef struct {
	prox_cfg cfg;
	prox_phase phase;
	uint32_t left;          // samples left in this phase
	uint64_t sum;           // calibration sum
	uint32_t lo, hi;        // calibration spread
	uint32_t win[PROX_AVG_MAX]; // the last few samples
	uint32_t wsum;
	uint8_t wi, wn;
	int64_t base_q;         // baseline period, ticks x 2^20
	int32_t sig_ppm;        // last signal (positive = ball side)
	int32_t peak_ppm;       // highest signal since last read (for setting up)
	uint32_t noise_q;       // mean |signal| with no ball, ppm x 2^12
	bool ball;              // detector state (before the hold stretch)
	bool out;               // what the output shows
	uint8_t run;            // samples in a row toward a change of state
	uint32_t on_for;        // samples the ball has been seen
	uint32_t hold_left;     // samples of minimum hold still to show
	uint16_t odd;           // samples in a row out of range
	uint32_t balls;         // balls seen since start
	uint32_t recals;        // recalibrations (range, stuck, asked for)
} prox;

// The defaults, for 2,000 samples a second.
void prox_cfg_default(prox_cfg *c);
void prox_init(prox *p, const prox_cfg *c);
// Starts again from settling, keeping the counters.
void prox_recal(prox *p);
// One sample (0 = no oscillator); returns the output (true = ball).
bool prox_step(prox *p, uint32_t ticks);
// The threshold in force now, in ppm.
uint32_t prox_threshold(const prox *p);
// Mean noise in ppm (rounded down).
uint32_t prox_noise(const prox *p);
// Returns the peak signal since the last call, and resets it.
int32_t prox_take_peak(prox *p);

#endif
