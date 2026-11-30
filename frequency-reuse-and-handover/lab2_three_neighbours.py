"""
Lab task 2: add a third cell (C) and make every rule choose the STRONGEST available
neighbour at each decision point.

Scenario: the phone leaves A; B rises as in step 8; C is a third tower whose signal
rises later and more steeply (the phone passes B and heads on towards C).

Run:  python lab2_three_neighbours.py
Output: printed table + figures/lab2_three_neighbours.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from handover import ping_pongs, run_rule_multi
from signals import SAMPLE_PERIOD_S, components, neighbour_trace, serving_trace

n = 300
*_, cell_a = serving_trace(n)
*_, cell_b = neighbour_trace(n)
*_, cell_c = components(n, start=-112.0, slope=0.11, walk_sigma=0.3, noise_sigma=2.0, rng=np.random.default_rng(3))
cells = [cell_a, cell_b, cell_c]
NAMES = "ABC"
t = np.arange(n) * SAMPLE_PERIOD_S

rules = [("Naive", 0.0, 1), ("Hysteresis 3 dB", 3.0, 1), ("Hysteresis 3 dB + TTT 5", 3.0, 5)]
print(f"{'rule':<26}{'handovers':>10}{'ping-pongs':>11}   sequence of serving cells")
res = []
for name, h, ttt in rules:
    serving, ho = run_rule_multi(cells, hysteresis_db=h, ttt_samples=ttt)
    seq = [NAMES[serving[0]]] + [NAMES[serving[x]] for x in ho]
    compact = " -> ".join(seq) if len(seq) <= 8 else " -> ".join(seq[:4]) + " -> ... -> " + " -> ".join(seq[-3:])
    res.append((name, serving, ho))
    print(f"{name:<26}{len(ho):>10}{ping_pongs(ho, serving):>11}   {compact}")
_, last = res[-1][1], res[-1][2]
print("\nHysteresis + TTT handovers:", ", ".join(f"{t[x]:.1f} s ({NAMES[res[-1][1][x - 1]]}->{NAMES[res[-1][1][x]]})" for x in last))

COL = ["#0B1F3D", "#F28C18", "#2E9E6A"]
fig, axes = plt.subplots(3, 1, figsize=(12, 9.5), sharex=True)
for ax, (name, serving, ho) in zip(axes, res):
    for c in range(3):
        ax.plot(t, cells[c], color=COL[c], lw=1.1, label=f"cell {NAMES[c]}")
    ax.scatter(t, np.full(n, -121), c=[COL[s] for s in serving], marker="|", s=120, lw=2.2)
    for x in ho:
        ax.axvline(t[x], color="#D64541", lw=0.9, alpha=0.75)
    ax.set_ylim(-123.5, -70); ax.set_ylabel("RSRP (dBm)")
    ax.set_title(f"{name}: {len(ho)} handovers, {ping_pongs(ho, serving)} ping-pongs", loc="left", fontweight="bold", color="#0B1F3D")
    ax.grid(color="#E2E8F0", alpha=0.7); ax.spines[["top", "right"]].set_visible(False)
axes[0].legend(frameon=False, loc="upper right", ncol=3)
axes[-1].set_xlabel("time (s)")
fig.suptitle("Lab task 2: three cells, always choosing the strongest neighbour (strip = serving cell)", fontweight="bold", color="#0B1F3D")
fig.tight_layout(rect=(0, 0, 1, 0.97))
os.makedirs("figures", exist_ok=True)
fig.savefig(os.path.join("figures", "lab2_three_neighbours.png"), dpi=130)
print("Saved figures/lab2_three_neighbours.png")
