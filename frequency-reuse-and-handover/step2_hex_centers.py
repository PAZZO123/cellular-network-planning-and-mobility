"""
Step 2: compute the centre coordinates of hexagonal cells arranged in rings
around an origin, using axial coordinates and a chosen cell radius R.

Run:  python step2_hex_centers.py [--rings 2] [--radius 1.0]
Output: a printed table, a geometry check, and figures/step2_hex_grid.png
"""
import argparse
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

from hexgrid import NEIGHBOUR_STEPS, axial_to_xy, hex_centers, hex_corners, ring_of

ap = argparse.ArgumentParser()
ap.add_argument("--rings", type=int, default=2)
ap.add_argument("--radius", type=float, default=1.0, help="cell radius R (centre to corner), e.g. km")
args = ap.parse_args()
R = args.radius

cells = hex_centers(args.rings, R)

# 1. Table of cells
print(f"Cells within {args.rings} rings, R = {R}:  {len(cells)} cells  (expected 1 + 3*k*(k+1) = {1 + 3 * args.rings * (args.rings + 1)})")
print(f"{'q':>3} {'r':>3} {'ring':>5} {'x':>8} {'y':>8}")
for q, r, x, y in sorted(cells, key=lambda c: (ring_of(c[0], c[1]), c[1], c[0])):
    print(f"{q:>3} {r:>3} {ring_of(q, r):>5} {x:>8.3f} {y:>8.3f}")

# 2. Geometry check: every neighbour pair must be exactly sqrt(3) * R apart
x0, y0 = axial_to_xy(0, 0, R)
dists = [math.dist((x0, y0), axial_to_xy(dq, dr, R)) for dq, dr in NEIGHBOUR_STEPS]
print(f"\nNeighbour distance: {dists[0]:.4f}  (sqrt(3)*R = {math.sqrt(3) * R:.4f})  all equal: {all(math.isclose(d, math.sqrt(3) * R) for d in dists)}")

# 3. Draw it
ring_colours = ["#0B1F3D", "#17A2C4", "#F28C18", "#2E9E6A", "#7B5CC4"]
fig, ax = plt.subplots(figsize=(7, 7))
for q, r, x, y in cells:
    k = ring_of(q, r)
    ax.add_patch(Polygon(hex_corners(x, y, R), closed=True, facecolor=ring_colours[k % 5], alpha=0.85 if k == 0 else 0.55, edgecolor="white", linewidth=2))
    ax.text(x, y + 0.12 * R, f"({q},{r})", ha="center", va="center", fontsize=10, color="white", fontweight="bold")
    ax.text(x, y - 0.25 * R, f"ring {k}", ha="center", va="center", fontsize=8, color="white")
ax.set_aspect("equal")
ax.autoscale_view()
ax.set_title(f"Hexagonal cells in {args.rings} rings around the origin (R = {R})", fontweight="bold", color="#0B1F3D")
ax.set_xlabel("x"); ax.set_ylabel("y")
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step2_hex_grid.png")
fig.tight_layout(); fig.savefig(out, dpi=160)
print(f"Saved {out}")
