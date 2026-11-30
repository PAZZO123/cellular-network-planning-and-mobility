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


def plan(spectrum_mhz, channel_khz, N, area_km2, radius_km):
    """Everything for one reuse factor, as a dictionary (one row of the summary table)."""
    S = total_channels(spectrum_mhz, channel_khz)
    k = channels_per_cell(S, N)
    C = cells_needed(area_km2, radius_km)
    return {"N": N, "total_channels": S, "channels_per_cell": k, "unused_channels": S - k * N,
            "cell_radius_km": radius_km, "cell_area_km2": round(hex_area_km2(radius_km), 3),
            "cells": C, "clusters": round(C / N, 1), "capacity": C * k,
            "capacity_per_km2": round(C * k / area_km2, 1), "Q": round(reuse_ratio(N), 3)}
