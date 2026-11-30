"""
Step 5: plot each layout with Matplotlib, colouring hexagons by frequency group
and printing the group number at each centre; one subplot per N for side-by-side
comparison. The centre cluster is outlined in black and group-1 cells are drawn
solid, so you can see how far apart the cells reusing the same frequencies are.

Run:  python step5_plot_layouts.py
Output: figures/step5_reuse_layouts.png
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

from hexgrid import axial_to_xy, base_cluster, cells_within, frequency_group, hex_corners, ij_for, layout

PAL = ["#17A2C4", "#F28C18", "#2E9E6A", "#7B5CC4", "#D64541", "#3B6FD6", "#C99A06"]
R = 1.0

from matplotlib.patches import Circle

# Every panel shows the SAME area at the SAME scale (the 2-ring cluster layout of N = 7,
# the largest), so the spacing of same-group cells can be compared by eye.
WINDOW = 8.2 * R
fig, axes = plt.subplots(2, 2, figsize=(14, 14))
for ax, N in zip(axes.flat, (1, 3, 4, 7)):
    # The step 4 layout (19 clusters) extends past the window; fill the whole window with the
    # same labels (frequency_group is defined for every cell) so all four panels are complete.
    cells = dict(layout(N, cluster_rings=2))
    cells.update({(q, r): frequency_group(q, r, N) for q, r in cells_within(12)})
    centre = set(base_cluster(N))
    for (q, r), g in cells.items():
        x, y = axial_to_xy(q, r, R)
        if abs(x) > WINDOW + R or abs(y) > WINDOW + R:
            continue
        ax.add_patch(Polygon(hex_corners(x, y, R), closed=True, facecolor=PAL[(g - 1) % 7],
                             alpha=1.0 if g == 1 else 0.45, edgecolor="white", linewidth=1.0))
        if abs(x) < WINDOW - 0.3 and abs(y) < WINDOW - 0.3:   # only label cells fully inside the frame
            ax.text(x, y, str(g), ha="center", va="center", fontsize=9, color="white" if g == 1 else "#0B1F3D", fontweight="bold")
    for q, r in centre:                                   # outline the centre cluster
        x, y = axial_to_xy(q, r, R)
        ax.add_patch(Polygon(hex_corners(x, y, R), closed=True, fill=False, edgecolor="#0B1F3D", linewidth=2.5))
    D = math.sqrt(3 * N) * R                              # reuse distance: nearest group-1 cells sit on this circle
    ax.add_patch(Circle((0, 0), D, fill=False, edgecolor="#D64541", linewidth=2.5, linestyle="--"))
    i, j = ij_for(N)
    ax.set_title(f"N = {N}  (i = {i}, j = {j})   Q = D/R = √(3N) = {math.sqrt(3 * N):.2f}", fontsize=15, fontweight="bold", color="#0B1F3D")
    ax.set_xlim(-WINDOW, WINDOW); ax.set_ylim(-WINDOW, WINDOW); ax.set_aspect("equal"); ax.axis("off")

fig.suptitle("Frequency-reuse layouts at the same scale: centre cluster outlined, group 1 solid,\nred dashed circle = reuse distance D to the nearest cells using the same frequencies",
             fontsize=16, fontweight="bold", color="#0B1F3D")
fig.tight_layout(rect=(0, 0, 1, 0.95))
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step5_reuse_layouts.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
