"""
Step 3: assign each hexagon a frequency-group label 1..N from its axial
coordinates and the two cluster-tiling offset vectors derived from the
integers i, j with N = i^2 + ij + j^2.

Run:  python step3_frequency_groups.py [--N 7]
Checks, for every valid N up to 12:
  * exactly N different groups are used
  * the nearest same-group cell is D = sqrt(3N) * R away (so Q = D/R = sqrt(3N))
  * for N >= 3, no cell shares a group with any of its six neighbours
Draws figures/step3_groups_N<N>.png for the chosen N.
"""
import argparse
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

from hexgrid import (NEIGHBOUR_STEPS, axial_to_xy, cells_within, frequency_group, hex_corners,
                     ij_for, tiling_vectors, valid_cluster_sizes)

ap = argparse.ArgumentParser()
ap.add_argument("--N", type=int, default=7)
args = ap.parse_args()
R = 1.0

print("Valid cluster sizes up to 30:", valid_cluster_sizes(30))
print("(5, 6, 8, 10, 11 ... are missing: no whole numbers i, j give them)\n")

print(f"{'N':>3} {'i':>2} {'j':>2} {'a':>8} {'b':>8} {'groups':>7} {'D/R found':>10} {'sqrt(3N)':>9} {'neighbours differ':>18}")
for N in valid_cluster_sizes(12):
    i, j = ij_for(N)
    a, b = tiling_vectors(N)
    cells = cells_within(6)
    groups = {frequency_group(q, r, N) for q, r in cells}
    # nearest other cell with the same group as the centre
    g0 = frequency_group(0, 0, N)
    d = min(math.dist((0, 0), axial_to_xy(q, r, R)) for q, r in cells if (q, r) != (0, 0) and frequency_group(q, r, N) == g0)
    # neighbours never share a group (only possible when N >= 3)
    ok = all(frequency_group(q, r, N) != frequency_group(q + dq, r + dr, N) for q, r in cells_within(3) for dq, dr in NEIGHBOUR_STEPS)
    ok_txt = "n/a (one group)" if N == 1 else str(ok)
    print(f"{N:>3} {i:>2} {j:>2} {str(a):>8} {str(b):>8} {len(groups):>7} {d / R:>10.3f} {math.sqrt(3 * N):>9.3f} {ok_txt:>18}")

# Draw the chosen N so we can see the groups
N = args.N
pal = ["#17A2C4", "#F28C18", "#2E9E6A", "#7B5CC4", "#D64541", "#3B6FD6", "#C99A06", "#E377C2", "#8C564B", "#17BECF", "#BCBD22", "#7F7F7F"]
fig, ax = plt.subplots(figsize=(7, 7))
for q, r in cells_within(3):
    x, y = axial_to_xy(q, r, R)
    g = frequency_group(q, r, N)
    ax.add_patch(Polygon(hex_corners(x, y, R), closed=True, facecolor=pal[(g - 1) % len(pal)], alpha=1.0 if g == 1 else 0.6, edgecolor="white", linewidth=2))
    ax.text(x, y, str(g), ha="center", va="center", fontsize=14, color="white", fontweight="bold", zorder=5)
a, b = tiling_vectors(N)
for vec, col, name in ((a, "#0B1F3D", "a"), (b, "#D64541", "b")):
    x1, y1 = axial_to_xy(*vec, R)
    L = math.hypot(x1, y1)
    ux, uy = x1 / L, y1 / L                      # start/stop the arrow just outside the two hexagon labels
    ax.annotate("", xy=(x1 - 0.35 * ux, y1 - 0.35 * uy), xytext=(0.35 * ux, 0.35 * uy),
                arrowprops=dict(arrowstyle="-|>", lw=2.5, color=col), zorder=4)
    ax.text(x1 / 2 + 0.25 * uy, y1 / 2 - 0.25 * ux, name, color=col, fontsize=15, fontweight="bold", zorder=6)
ax.set_aspect("equal"); ax.autoscale_view(); ax.axis("off")
i, j = ij_for(N)
ax.set_title(f"Frequency groups for N = {N}  (i = {i}, j = {j})\narrows a = {a}, b = {b} reach the nearest group-1 cells",
             fontweight="bold", color="#0B1F3D", fontsize=12)
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", f"step3_groups_N{N}.png")
fig.tight_layout(); fig.savefig(out, dpi=160)
print(f"\nSaved {out}")
