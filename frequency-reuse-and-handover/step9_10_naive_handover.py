"""
Steps 9-10: the naive handover trigger.

Step 9:  whenever the neighbour's current value newly exceeds the serving cell's,
         with no margin and no timer, record a handover and swap which cell is serving.
Step 10: run it over the full series, plot both curves with a vertical marker at every
         handover, and print the total count (expect many near the noisy crossover).

Run:  python step9_10_naive_handover.py
Output: printed handover list + figures/step10_naive_handovers.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from handover import CELL_NAMES, naive_rule, ping_pongs
from signals import SAMPLE_PERIOD_S, neighbour_trace, serving_trace

n = 300
*_, cell_a = serving_trace(n)       # step 7 trace: the phone starts on cell A
*_, cell_b = neighbour_trace(n)     # step 8 trace
t = np.arange(n) * SAMPLE_PERIOD_S

serving, handovers = naive_rule(cell_a, cell_b, start_cell=0)
pp = ping_pongs(handovers, serving, window_samples=10)

print(f"Naive rule: {len(handovers)} handovers in {n * SAMPLE_PERIOD_S:.0f} s")
for k, h in enumerate(handovers, 1):
    frm, to = CELL_NAMES[serving[h - 1]], CELL_NAMES[serving[h]]
    gap = "" if k == 1 else f"   ({(h - handovers[k - 2]) * SAMPLE_PERIOD_S:.1f} s after the previous one)"
    print(f"  {k:2d}. t = {t[h]:5.1f} s   {frm} -> {to}   A = {cell_a[h]:6.1f}  B = {cell_b[h]:6.1f} dBm{gap}")
print(f"\nPing-pong events (back to the cell just left within 1 s): {pp} of {len(handovers) - 1} return handovers")
print(f"Ideal number of handovers for this walk: 1 (A -> B once, around t = 13 s)")

NAVY, ORANGE, RED = "#0B1F3D", "#F28C18", "#D64541"
fig, (ax, zx) = plt.subplots(2, 1, figsize=(11, 8), gridspec_kw={"height_ratios": [1.15, 1]})
for axis, (lo, hi) in ((ax, (0, n)), (zx, (100, 210))):
    sl = slice(lo, hi)
    # background colour = which cell is serving at that moment
    for k in range(lo, hi):
        axis.axvspan(t[k] - SAMPLE_PERIOD_S / 2, t[k] + SAMPLE_PERIOD_S / 2, color="#D5EEF5" if serving[k] == 0 else "#FDEBD5", lw=0)
    axis.plot(t[sl], cell_a[sl], color=NAVY, lw=1.5, label="cell A")
    axis.plot(t[sl], cell_b[sl], color=ORANGE, lw=1.5, label="cell B")
    for h in handovers:
        if lo <= h < hi:
            axis.axvline(t[h], color=RED, lw=0.9, alpha=0.8)
    axis.set_ylabel("RSRP (dBm)"); axis.grid(color="#E2E8F0", alpha=0.6); axis.spines[["top", "right"]].set_visible(False)
ax.set_title(f"Step 10: naive rule makes {len(handovers)} handovers (red lines); background = serving cell (blue A, peach B)",
             loc="left", fontweight="bold", color=NAVY, fontsize=11)
ax.plot([], [], color=RED, lw=1, label="handover"); ax.legend(frameon=False, loc="lower left", ncol=3)
zx.set_title("Zoom on 10–21 s: the phone bounces A → B → A → B (ping-pong)", loc="left", fontweight="bold", color=NAVY, fontsize=11)
zx.set_xlabel("time (s)")
fig.tight_layout()
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step10_naive_handovers.png")
fig.savefig(out, dpi=140)
print(f"Saved {out}")
