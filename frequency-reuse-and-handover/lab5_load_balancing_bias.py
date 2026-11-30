"""
Lab task 5: apply an asymmetric offset that favours handover TOWARDS one neighbour (cell B),
as operators do for load balancing (e.g. to pull users off a congested cell A), and observe
the effect on handover count and timing.

The offset is added to cell B's measurement only when B is the CANDIDATE, so with a bias of
X dB the rule hands over to B when  B + X > A + margin  (LTE calls this a Cell Individual
Offset, CIO). Handing back from B to A is NOT made easier.

Run:  python lab5_load_balancing_bias.py
Output: printed table + figures/lab5_load_balancing_bias.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from handover import ping_pongs, run_rule_multi
from signals import SAMPLE_PERIOD_S, neighbour_trace, serving_trace

n = 300
*_, cell_a = serving_trace(n)
*_, cell_b = neighbour_trace(n)
t = np.arange(n) * SAMPLE_PERIOD_S
H = 3.0
first_cross = int(np.argmax(cell_b > cell_a))

rows = []
print(f"Margin {H:g} dB. B first stronger at {t[first_cross]:.1f} s.\n")
print(f"{'bias to B':>9} {'TTT':>4} {'handovers':>10} {'ping-pongs':>11} {'A->B at':>8} {'A minus B then':>15} {'time on A':>10}")
for ttt in (1, 5):
    for bias in (0, 1, 2, 3, 4, 6):
        serving, ho = run_rule_multi([cell_a, cell_b], hysteresis_db=H, ttt_samples=ttt, offsets_db=[0.0, float(bias)])
        to_b = next((x for x in ho if serving[x] == 1), None)
        rows.append((ttt, bias, len(ho), ping_pongs(ho, serving), to_b))
        diff = cell_a[to_b] - cell_b[to_b] if to_b is not None else float("nan")
        print(f"{bias:>7} dB {ttt:>4} {len(ho):>10} {ping_pongs(ho, serving):>11} {t[to_b]:>7.1f}s {diff:>+13.1f} dB {np.mean(serving == 0) * 100:>9.0f}%")
print("\n'A minus B then' > 0 means the phone moved to B while A was still the stronger cell: that is the load-balancing effect.")

fig, (ax, bx) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={"width_ratios": [1.6, 1]})
sl = slice(80, 220)
ax.plot(t[sl], cell_a[sl], color="#0B1F3D", lw=1.3, label="cell A (congested)")
ax.plot(t[sl], cell_b[sl], color="#F28C18", lw=1.3, label="cell B")
for bias, col in ((0, "#8A97AB"), (4, "#2E9E6A")):
    serving, ho = run_rule_multi([cell_a, cell_b], hysteresis_db=H, ttt_samples=5, offsets_db=[0.0, float(bias)])
    for x in ho:
        ax.axvline(t[x], color=col, lw=2, label=f"bias {bias} dB: handover at {t[x]:.1f} s")
ax.set_title(f"Handover A→B with {H:g} dB margin + TTT 0.5 s: no bias vs 4 dB bias towards B", loc="left", fontweight="bold", color="#0B1F3D", fontsize=11)
ax.set_xlabel("time (s)"); ax.set_ylabel("RSRP (dBm)"); ax.legend(frameon=False, fontsize=9)
ax.grid(color="#E2E8F0"); ax.spines[["top", "right"]].set_visible(False)
for ttt, col, mk in ((1, "#F28C18", "s"), (5, "#2E9E6A", "o")):
    sub = [r for r in rows if r[0] == ttt]
    bx.plot([r[1] for r in sub], [t[r[4]] for r in sub], marker=mk, color=col, lw=2, label=f"time of A→B (TTT {ttt})")
bx.axhline(t[first_cross], color="#8A97AB", ls=":", lw=1.2); bx.text(5.9, t[first_cross] - 0.6, "B first stronger", ha="right", color="#8A97AB", fontsize=9)
bx.set_xlabel("bias towards B (dB)"); bx.set_ylabel("time of first A→B handover (s)")
bx.set_title("More bias = earlier move to B", loc="left", fontweight="bold", color="#0B1F3D", fontsize=11)
bx.legend(frameon=False, fontsize=9); bx.grid(color="#E2E8F0"); bx.spines[["top", "right"]].set_visible(False)
fig.suptitle("Lab task 5: biased handover threshold for load balancing", fontweight="bold", color="#0B1F3D")
fig.tight_layout(rect=(0, 0, 1, 0.94))
os.makedirs("figures", exist_ok=True)
fig.savefig(os.path.join("figures", "lab5_load_balancing_bias.png"), dpi=130)
print("Saved figures/lab5_load_balancing_bias.png")
