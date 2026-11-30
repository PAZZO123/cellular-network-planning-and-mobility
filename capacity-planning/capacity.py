"""
Capacity calculations used by every step of the planner.

    total channels      S = spectrum / channel bandwidth
    channels per cell   k = floor(S / N)
    hexagon area        A_cell = (3 * sqrt(3) / 2) * R^2
    cells in the area   C = ceil(area / A_cell)
    system capacity     C * k   (channels usable at the same moment across the area)
    reuse ratio         Q = D / R = sqrt(3N)
"""
import math


def total_channels(spectrum_mhz, channel_khz):
    """Step 2: how many duplex channels the licence holds."""
    return int(spectrum_mhz * 1000 // channel_khz)


def channels_per_cell(total, N):
    """Step 2: channels each cell of an N-cell cluster gets (whole channels only)."""
    return total // N


def hex_area_km2(radius_km):
    """Area of one hexagonal cell of radius R (centre to corner)."""
    return 3 * math.sqrt(3) / 2 * radius_km ** 2


def cells_needed(area_km2, radius_km):
    """Step 3: cells of radius R needed to cover the area (rounded up)."""
    return math.ceil(area_km2 / hex_area_km2(radius_km))


def reuse_ratio(N):
    """Step 4: co-channel reuse ratio Q = D/R."""
    return math.sqrt(3 * N)


def sir_db(N, path_loss_exp=4, interferers=6):
    """Step 4 (interpretation): signal-to-interference at the cell edge from the nearest
    co-channel cells, S/I = Q^n / interferers (first-tier approximation; Rappaport Ch. 3).
    6 interferers for omni cells, 2 for three-sector cells (see frequency-reuse-and-handover lab 6)."""
    return 10 * math.log10(reuse_ratio(N) ** path_loss_exp / interferers)


def erlang_b(traffic_erl, channels):
    """Step 6: blocking probability for `traffic_erl` Erlangs offered to `channels` channels
    (Erlang B, computed with the stable recursion B(0) = 1, B(c) = A*B(c-1) / (c + A*B(c-1)))."""
    b = 1.0
    for c in range(1, channels + 1):
        b = traffic_erl * b / (c + traffic_erl * b)
    return b


def erlang_capacity(channels, gos=0.02):
    """Step 6: most traffic (Erlangs) `channels` channels carry with blocking <= gos (bisection)."""
    if channels <= 0:
        return 0.0
    lo, hi = 0.0, float(channels) * 2
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if erlang_b(mid, channels) <= gos else (lo, mid)
    return lo


def plan(spectrum_mhz, channel_khz, N, area_km2, radius_km):
    """Everything for one reuse factor, as a dictionary (one row of the summary table)."""
    S = total_channels(spectrum_mhz, channel_khz)
    k = channels_per_cell(S, N)
    C = cells_needed(area_km2, radius_km)
    return {"N": N, "total_channels": S, "channels_per_cell": k, "unused_channels": S - k * N,
            "cell_radius_km": radius_km, "cell_area_km2": round(hex_area_km2(radius_km), 3),
            "cells": C, "clusters": round(C / N, 1), "capacity": C * k,
            "capacity_per_km2": round(C * k / area_km2, 1), "Q": round(reuse_ratio(N), 3),
            "D_km": round(reuse_ratio(N) * radius_km, 3), "SIR_dB": round(sir_db(N), 1)}
