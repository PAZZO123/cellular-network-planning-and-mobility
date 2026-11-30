"""
Lab task 1: extend the reuse generator to N = 9 and N = 12 and discuss how the
capacity-versus-interference trade-off continues beyond N = 7.

Besides Q = D/R = sqrt(3N), we estimate the signal-to-interference ratio (S/I) at the
edge of a cell from its six nearest co-channel cells, the classic first-tier
approximation (Rappaport, Wireless Communications, Ch. 3):

    S/I = Q^n / 6          n = path-loss exponent (n = 4 in a typical urban area)

Run:  python lab1_larger_clusters.py
Output: printed table + figures/lab1_larger_clusters.png
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

from hexgrid import axial_to_xy, base_cluster, cells_within, frequency_group, hex_corners, ij_for, layout

PATH_LOSS_EXP = 4
print(f"{'N':>3} {'i,j':>5} {'Q':>6} {'spectrum/cell':>14} {'S/I (n=4)':>10}  groups in 2-ring layout")
rows = []
for N in (1, 3, 4, 7, 9, 12):
    Q = math.sqrt(3 * N)
    sir_db = 10 * math.log10(Q ** PATH_LOSS_EXP / 6)
    groups = len(set(layout(N, 2).values()))
    i, j = ij_for(N)
    rows.append((N, Q, sir_db))
    print(f"{N:>3} {f'{i},{j}':>5} {Q:6.2f} {100 / N:13.1f}% {sir_db:9.1f} dB  {groups}")
print("\nFor reference: analogue AMPS needed S/I >= 18 dB, which is why N = 7 was the classic choice.")

PAL = ["#17A2C4", "#F28C18", "#2E9E6A", "#7B5CC4", "#D64541", "#3B6FD6", "#C99A06", "#E377C2", "#8C564B", "#17BECF", "#BCBD22", "#7F7F7F"]
R, WIN = 1.0, 9.5
fig = plt.figure(figsize=(16, 6.2))
gs = fig.add_gridspec(1, 4, width_ratios=[1, 1, 1, 1.15])
for k, N in enumerate((7, 9, 12)):
    ax = fig.add_subplot(gs[0, k])
    for q, r in cells_within(13):
        x, y = axial_to_xy(q, r, R)
        if abs(x) > WIN + R or abs(y) > WIN + R:
            continue
        g = frequency_group(q, r, N)
        ax.add_patch(Polygon(hex_corners(x, y, R), closed=True, facecolor=PAL[(g - 1) % 12], alpha=1 if g == 1 else 0.4, edgecolor="white", lw=0.8))
        if g == 1 and abs(x) < WIN - 0.3 and abs(y) < WIN - 0.3:
            ax.text(x, y, "1", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    for q, r in base_cluster(N):
        x, y = axial_to_xy(q, r, R)
        ax.add_patch(Polygon(hex_corners(x, y, R), closed=True, fill=False, edgecolor="#0B1F3D", lw=2))
    ax.add_patch(Circle((0, 0), math.sqrt(3 * N) * R, fill=False, edgecolor="#D64541", lw=2, ls="--"))
    ax.set_xlim(-WIN, WIN); ax.set_ylim(-WIN, WIN); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"N = {N}:  Q = {math.sqrt(3 * N):.2f},  {100 / N:.0f}% per cell", fontweight="bold", color="#0B1F3D", fontsize=12)
bx = fig.add_subplot(gs[0, 3])
Ns = [r[0] for r in rows]
bx.bar([str(n) for n in Ns], [r[2] for r in rows], color=["#D64541" if r[2] < 18 else "#2E9E6A" for r in rows])
bx.axhline(18, color="#0B1F3D", ls="--", lw=1.2); bx.text(-0.4, 18.6, "18 dB (AMPS target)", fontsize=9, color="#0B1F3D")
for k, r in enumerate(rows):
    bx.text(k, r[2] + 0.5, f"{r[2]:.1f}", ha="center", fontsize=9)
bx2 = bx.twinx()
bx2.plot([str(n) for n in Ns], [100 / n for n in Ns], color="#F28C18", marker="o", lw=2)
bx2.set_ylabel("spectrum per cell (%)", color="#F28C18")
bx.set_ylabel("first-tier S/I (dB, n = 4)"); bx.set_xlabel("cluster size N")
bx.set_title("Interference falls, capacity falls", fontweight="bold", color="#0B1F3D", fontsize=11)
bx.spines[["top"]].set_visible(False)
fig.suptitle("Lab task 1: beyond N = 7 (group 1 solid, centre cluster outlined, red circle = reuse distance D)", fontweight="bold", color="#0B1F3D")
fig.tight_layout(rect=(0, 0, 1, 0.95))
os.makedirs("figures", exist_ok=True)
fig.savefig(os.path.join("figures", "lab1_larger_clusters.png"), dpi=130)
print("Saved figures/lab1_larger_clusters.png")
