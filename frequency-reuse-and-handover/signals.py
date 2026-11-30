"""
Synthetic signal-strength (RSRP) traces for the handover simulator.

RSRP (Reference Signal Received Power) is what an LTE/5G phone measures for each
cell, in dBm. Typical values: about -70 dBm (excellent) down to about -110 dBm (weak).

A realistic trace is built from three parts, each with a physical meaning:

  1. linear TREND        path loss: the phone moves away from (or towards) the
                         base station, so the average level falls (or rises) steadily
  2. RANDOM WALK         slow shadowing: buildings, trees and hills block the signal
                         for a while; each sample is the previous one plus a small
                         random step, so the effect wanders slowly and is correlated
  3. independent NOISE   fast fading and measurement error: a fresh random value at
                         every sample, uncorrelated with the one before

  RSRP[t] = start + slope * t + walk[t] + noise[t]
"""
import numpy as np

SAMPLE_PERIOD_S = 0.1  # one measurement every 100 ms (so 300 samples = 30 seconds of walking)


def components(n, start, slope, walk_sigma, noise_sigma, rng):
    """Return the four parts separately: trend, random walk, noise, and their sum."""
    t = np.arange(n)
    trend = start + slope * t
    walk = np.cumsum(rng.normal(0.0, walk_sigma, n))   # cumulative sum of small Gaussian steps
    noise = rng.normal(0.0, noise_sigma, n)            # independent at every sample
    return trend, walk, noise, trend + walk + noise


def serving_trace(n=300, start=-75.0, slope=-0.08, walk_sigma=0.3, noise_sigma=2.0, seed=1):
    """Step 7: serving-cell RSRP as the phone moves AWAY (downward trend).
    Defaults: starts at -75 dBm and loses 0.08 dB per sample (24 dB over 30 s)."""
    rng = np.random.default_rng(seed)
    return components(n, start, slope, walk_sigma, noise_sigma, rng)
