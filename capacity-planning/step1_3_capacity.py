"""
Steps 1-3 of the capacity planner.

Step 1: show the inputs (all defined in config.py).
Step 2: total channels in the licence, and channels per cell for each candidate N.
Step 3: cells of radius R needed to cover the area, and total system capacity per N.

Run:  python step1_3_capacity.py
"""
import config as cfg
from capacity import cells_needed, channels_per_cell, hex_area_km2, plan, total_channels

print("STEP 1: inputs (config.py)")
print(f"  spectrum            {cfg.TOTAL_SPECTRUM_MHZ:g} MHz")
print(f"  channel bandwidth   {cfg.CHANNEL_BANDWIDTH_KHZ:g} kHz per duplex channel")
print(f"  candidate N         {cfg.CANDIDATE_N}")
print(f"  coverage area       {cfg.COVERAGE_AREA_KM2:g} km^2 (City of Kigali)")
print(f"  cell radius R       {cfg.CELL_RADIUS_KM:g} km")

S = total_channels(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ)
print(f"\nSTEP 2: total channels = {cfg.TOTAL_SPECTRUM_MHZ:g} MHz / {cfg.CHANNEL_BANDWIDTH_KHZ:g} kHz = {S} duplex channels")
for N in cfg.CANDIDATE_N:
    k = channels_per_cell(S, N)
    print(f"  N = {N}:  {S} / {N} = {S / N:7.2f}  ->  {k:3d} channels per cell  ({S - k * N} left over)")

A = hex_area_km2(cfg.CELL_RADIUS_KM)
C = cells_needed(cfg.COVERAGE_AREA_KM2, cfg.CELL_RADIUS_KM)
print(f"\nSTEP 3: one hexagon of R = {cfg.CELL_RADIUS_KM:g} km covers (3*sqrt(3)/2) * R^2 = {A:.3f} km^2")
print(f"  cells needed = {cfg.COVERAGE_AREA_KM2:g} / {A:.3f} = {cfg.COVERAGE_AREA_KM2 / A:.1f}  ->  {C} cells (rounded up)")
print(f"\n  {'N':>3} {'ch/cell':>8} {'cells':>6} {'clusters':>9} {'system capacity':>16} {'per km^2':>9}")
for N in cfg.CANDIDATE_N:
    p = plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, N, cfg.COVERAGE_AREA_KM2, cfg.CELL_RADIUS_KM)
    print(f"  {N:>3} {p['channels_per_cell']:>8} {p['cells']:>6} {p['clusters']:>9} {p['capacity']:>16,} {p['capacity_per_km2']:>9}")
print("\n  'system capacity' = channels that can be in use at the same moment across the whole city.")
