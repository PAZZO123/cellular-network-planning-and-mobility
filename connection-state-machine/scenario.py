"""
Step 5: the scripted three-cell journey A -> B -> C.

A car drives along a straight road past three masts. For each cell, at every 100 ms sample:

  RSRP = RSRP(100 m) - 10 n log10(d / 100 m)     path loss with distance d to that mast
         + shadowing                              slow, correlated over ~50 m (buildings)
         + fading                                 fast, independent at every sample
         - corner loss (cell B only)              after the road turns behind a building

Shadowing uses the Gudmundson model: each new value keeps a fraction
rho = exp(-step / decorrelation distance) of the previous one, plus fresh randomness, so the
level wanders slowly with a standard deviation of SHADOW_SIGMA_DB.
"""
import math

import numpy as np

import config as cfg


def journey(seed=cfg.SCENARIO_SEED):
    """Return dict: t_s, x_km, traces (list of 3 arrays, dBm), and the parts for inspection."""
    step_m = cfg.SPEED_M_S * cfg.SAMPLE_MS / 1000
    n = int(round((cfg.ROUTE_KM[1] - cfg.ROUTE_KM[0]) * 1000 / step_m)) + 1
    x = cfg.ROUTE_KM[0] + np.arange(n) * step_m / 1000
    rng = np.random.default_rng(seed)
    rho = math.exp(-step_m / cfg.SHADOW_DECORR_M)
    traces, parts = [], []
    for c, cx in enumerate(cfg.CELL_X_KM):
        d_m = 1000 * np.hypot(x - cx, cfg.CELL_Y_KM)
        mean = cfg.RSRP_AT_100M_DBM - 10 * cfg.PATH_LOSS_EXP * np.log10(d_m / 100)
        shadow = np.empty(n)
        shadow[0] = rng.normal(0, cfg.SHADOW_SIGMA_DB)
        for i in range(1, n):
            shadow[i] = rho * shadow[i - 1] + math.sqrt(1 - rho ** 2) * rng.normal(0, cfg.SHADOW_SIGMA_DB)
        fading = rng.normal(0, cfg.FADING_SIGMA_DB, n)
        corner = np.where((c == 1) & (x >= cfg.CORNER_KM), -cfg.CORNER_LOSS_DB, 0.0)
        traces.append(mean + shadow + fading + corner)
        parts.append({"mean": mean, "shadow": shadow, "fading": fading, "corner": corner})
    return {"t_s": np.arange(n) * cfg.SAMPLE_MS / 1000, "x_km": x, "traces": traces, "parts": parts}
