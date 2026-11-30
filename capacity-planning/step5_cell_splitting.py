"""
Step 5: cell splitting. Keep the reuse factor N fixed (N = 7, the one that met 18 dB in
step 4) and make the cells smaller. The same 730 km^2 then holds more cells, every cell
still gets 57 channels, so capacity grows with the NUMBER of cells: about 4x per halving.

Why interference does not get worse: Q = D/R = sqrt(3N) depends only on N. When R halves,
the reuse distance D halves too, so the ratio (and S/I) stays the same.

The price: more base stations, and each must transmit less power so its smaller cell does
not spill into neighbours: P_new = P_old * (R_new / R_old)^n.

Run:  python step5_cell_splitting.py
Output: printed tables + figures/step5_cell_splitting.png
"""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

import config as cfg
from capacity import cells_needed, channels_per_cell, hex_area_km2, plan, total_channels

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frequency-reuse-and-handover"))
from hexgrid import axial_to_xy, cells_within, frequency_group, hex_corners  # noqa: E402

N = cfg.SPLIT_N
R0 = cfg.SPLIT_RADII_KM[0]
rows = [plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, N, cfg.COVERAGE_AREA_KM2, R) for R in cfg.SPLIT_RADII_KM]

# ---- A. split the whole city ----
print(f"A. Whole city split, N = {N} ({rows[0]['channels_per_cell']} channels per cell)\n")
print(f"{'R (km)':>7} {'cell area':>10} {'cells':>7} {'capacity':>10} {'gain':>6} {'per km2':>8} {'D (km)':>7} {'S/I':>8} {'Tx power':>9}")
for r in rows:
    R = r["cell_radius_km"]
    p_db = 10 * math.log10((R / R0) ** cfg.PATH_LOSS_EXPONENT)
    print(f"{R:>7.2f} {r['cell_area_km2']:>8.3f}km2 {r['cells']:>7,} {r['capacity']:>10,} "
          f"{r['capacity'] / rows[0]['capacity']:>5.1f}x {r['capacity_per_km2']:>8.1f} {r['D_km']:>7.2f} {r['SIR_dB']:>5.1f} dB {p_db:>6.0f} dB")

# ---- B. split only the dense core ----
k = channels_per_cell(total_channels(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ), N)
rest = cfg.COVERAGE_AREA_KM2 - cfg.DENSE_CORE_KM2
core_cells = cells_needed(cfg.DENSE_CORE_KM2, cfg.CORE_RADIUS_KM)
rest_cells = cells_needed(rest, R0)
mixed_cells = core_cells + rest_cells
mixed_cap = mixed_cells * k
print(f"\nB. Split only the dense core ({cfg.DENSE_CORE_KM2:g} km2 at R = {cfg.CORE_RADIUS_KM} km, "
      f"remaining {rest:g} km2 at R = {R0} km)")
print(f"   core: {core_cells:,} cells -> {core_cells * k:,} calls ({core_cells * k / cfg.DENSE_CORE_KM2:.0f} per km2)")
print(f"   rest: {rest_cells:,} cells -> {rest_cells * k:,} calls ({rest_cells * k / rest:.0f} per km2)")
print(f"   total: {mixed_cells:,} cells -> {mixed_cap:,} calls "
      f"({mixed_cap / rows[0]['capacity']:.2f}x the unsplit city, with {mixed_cells - rows[0]['cells']:,} extra sites "
      f"instead of {rows[1]['cells'] - rows[0]['cells']:,} for splitting everywhere)")
print("\nS/I is the same at every R: splitting adds capacity without adding interference, but costs base stations.")

# ---------------- figure ----------------
NAVY, ORANGE, GREEN, GREY = "#0B1F3D", "#F28C18", "#2E9E6A", "#9AA5B1"
PAL = ["#17A2C4", "#F28C18", "#2E9E6A", "#7B5CC4", "#D64541", "#3B6FD6", "#C99A06"]
W = 2.5  # half-width of the drawn window, km (same window in every panel)
fig = plt.figure(figsize=(15, 9.5))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1])
for c, r in enumerate(rows):
    ax = fig.add_subplot(gs[0, c]); R = r["cell_radius_km"]
    ring = int(W / (1.5 * R)) + 3
    drawn = 0
    for q, rr in cells_within(ring):
        x, y = axial_to_xy(q, rr, R)
        if abs(x) > W + R or abs(y) > W + R:
            continue
        g = frequency_group(q, rr, N)
        ax.add_patch(Polygon(hex_corners(x, y, R), closed=True, facecolor=PAL[(g - 1) % 7],
                             alpha=1 if g == 1 else 0.3, edgecolor="white", lw=0.6))
        drawn += abs(x) <= W and abs(y) <= W
    ax.add_patch(Rectangle((-W, -W), 2 * W, 2 * W, fill=False, edgecolor=NAVY, lw=1.5))
    ax.set_xlim(-W, W); ax.set_ylim(-W, W); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"R = {R:g} km: {r['cells']:,} cells in Kigali\nD = {r['D_km']:.2f} km, S/I = {r['SIR_dB']:.1f} dB (unchanged)",
                 fontsize=12, fontweight="bold", color=NAVY)
    ax.set_xlabel(f"same {2 * W:g} km x {2 * W:g} km patch of city", color=NAVY)

bx = fig.add_subplot(gs[1, :2])
labels = [f"R = {r['cell_radius_km']:g} km\n(whole city)" for r in rows] + [f"core {cfg.CORE_RADIUS_KM:g} km,\nrest {R0:g} km"]
caps = [r["capacity"] for r in rows] + [mixed_cap]
cells = [r["cells"] for r in rows] + [mixed_cells]
bars = bx.bar(labels, caps, color=[GREEN] * len(rows) + [ORANGE], width=0.55)
for x, (cap, n) in enumerate(zip(caps, cells)):
    bx.text(x, cap + max(caps) * 0.02, f"{cap:,} calls\n{cap / caps[0]:.1f}x, {n:,} sites", ha="center", fontsize=10.5,
            fontweight="bold", color=NAVY)
bx.set_ylim(0, max(caps) * 1.25); bx.set_ylabel("simultaneous calls in Kigali (N = 7)")
bx.set_title("Capacity grows with the number of cells (green: split everywhere, orange: split only the city centre)",
             loc="left", fontweight="bold", color=NAVY, fontsize=11)
bx.spines[["top", "right"]].set_visible(False)

px = fig.add_subplot(gs[1, 2])
Rs = [r["cell_radius_km"] for r in rows]
px.plot(Rs, [10 * math.log10((R / R0) ** cfg.PATH_LOSS_EXPONENT) for R in Rs], color=NAVY, marker="o", lw=2.5)
for R in Rs:
    p = 10 * math.log10((R / R0) ** cfg.PATH_LOSS_EXPONENT)
    px.annotate(f"{p:.0f} dB", (R, p), textcoords="offset points", xytext=(10, 6) if R == R0 else (-12, -4),
                ha="left" if R == R0 else "right", color=NAVY, fontweight="bold")
px.set_xlim(1.1, 0.15); px.set_ylim(-27, 3); px.set_xticks(Rs); px.set_xlabel("cell radius R (km)")
px.set_ylabel("transmit power vs 1 km cell (dB)")
px.set_title("Smaller cells need less power", loc="left", fontweight="bold", color=NAVY, fontsize=11)
px.spines[["top", "right"]].set_visible(False); px.grid(alpha=0.3)

fig.suptitle(f"Step 5: cell splitting at N = {N} (same channels per cell, more cells, same interference)",
             fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.5)
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step5_cell_splitting.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
