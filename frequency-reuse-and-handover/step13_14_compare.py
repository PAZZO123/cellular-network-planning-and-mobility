"""
Step 13: one figure with three stacked subplots sharing a time axis, one per rule
         (naive, hysteresis only, hysteresis + TTT). Each shows both curves and a
         marker for the currently serving cell, so ping-pong and the smoothed
         decisions are visible side by side.
Step 14: tabulate the handover count for all three rules, and check whether the
         SERVING cell's RSRP ever dropped below a minimum (default -100 dBm) before a
         delayed handover fired: the warning sign of a too-late handover.

An extra "over-tuned" rule (6 dB + 1.5 s TTT) is added to the table to show what
too-late looks like; it is not part of the three-panel figure.

Run:  python step13_14_compare.py [--min-rsrp -100]
Output: printed table + figures/step13_three_rules.png + figures/step14_summary.csv
"""
import argparse
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from handover import ping_pongs, run_rule
from signals import SAMPLE_PERIOD_S, neighbour_trace, serving_trace

ap = argparse.ArgumentParser()
ap.add_argument("--min-rsrp", type=float, default=-100.0, help="minimum acceptable serving RSRP, dBm")
args = ap.parse_args()
MIN = args.min_rsrp

n = 300
*_, cell_a = serving_trace(n)
*_, cell_b = neighbour_trace(n)
t = np.arange(n) * SAMPLE_PERIOD_S
first_cross = int(np.argmax(cell_b > cell_a))          # when B first becomes stronger at all

rules = [("Naive (no margin, no timer)", 0.0, 1),
         ("Hysteresis 3 dB", 3.0, 1),
         ("Hysteresis 3 dB + TTT 5 (0.5 s)", 3.0, 5),
         ("Over-tuned: 6 dB + TTT 15 (1.5 s)", 6.0, 15)]
results = []
for name, h, ttt in rules:
    serving, ho = run_rule(cell_a, cell_b, hysteresis_db=h, ttt_samples=ttt)
    srv_rsrp = np.where(serving == 0, cell_a, cell_b)     # what the phone is actually connected to
    last = ho[-1] if ho else n
    weak_before = np.nonzero(srv_rsrp[:last] < MIN)[0]  # serving below the minimum before the final handover
    results.append({"rule": name, "hysteresis_db": h, "ttt_samples": ttt, "handovers": len(ho),
                    "ping_pongs": ping_pongs(ho, serving), "final_handover_s": round(t[last], 1) if ho else None,
                    "delay_after_first_cross_s": round((last - first_cross) * SAMPLE_PERIOD_S, 1) if ho else None,
                    "min_serving_rsrp_dbm": round(float(srv_rsrp.min()), 1),
                    "samples_below_min_before_handover": len(weak_before),
                    "too_late_risk": "YES" if len(weak_before) else "no",
                    "serving": serving, "ho": ho, "srv": srv_rsrp})

# ---------------- Step 14: table ----------------
print(f"B first becomes stronger than A at t = {t[first_cross]:.1f} s.  Minimum acceptable serving RSRP: {MIN:g} dBm\n")
hdr = f"{'rule':<36}{'handovers':>10}{'ping-pongs':>11}{'final HO (s)':>13}{'delay (s)':>10}{'min serving':>12}{'< min before HO':>16}{'too late?':>10}"
print(hdr); print("-" * len(hdr))
for r in results:
    print(f"{r['rule']:<36}{r['handovers']:>10}{r['ping_pongs']:>11}{r['final_handover_s']:>13}{r['delay_after_first_cross_s']:>10}"
          f"{r['min_serving_rsrp_dbm']:>12}{r['samples_below_min_before_handover']:>16}{r['too_late_risk']:>10}")

os.makedirs("figures", exist_ok=True)
keys = [k for k in results[0] if k not in ("serving", "ho", "srv")]
with open(os.path.join("figures", "step14_summary.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows({k: r[k] for k in keys} for r in results)

# ---------------- Step 13: stacked figure (the three required rules) ----------------
NAVY, ORANGE, RED = "#0B1F3D", "#F28C18", "#D64541"
fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
for ax, r in zip(axes, results[:3]):
    serving = r["serving"]
    ax.plot(t, cell_a, color=NAVY, lw=1.1, alpha=0.85, label="cell A")
    ax.plot(t, cell_b, color=ORANGE, lw=1.1, alpha=0.85, label="cell B")
    # marker for the currently serving cell: a strip under the curves, blue = A, orange = B
    ax.scatter(t, np.full(n, -116.5), c=[NAVY if s == 0 else ORANGE for s in serving], marker="|", s=120, lw=2.2)
    for h in r["ho"]:
        ax.axvline(t[h], color=RED, lw=0.9, alpha=0.75)
    ax.axhline(MIN, color="#8A97AB", ls=":", lw=1.2)
    ax.text(29.9, MIN + 0.8, f"{MIN:g} dBm minimum", color="#8A97AB", ha="right", fontsize=9)
    ax.set_ylim(-118.5, -70); ax.set_ylabel("RSRP (dBm)")
    ax.set_title(f"{r['rule']}:  {r['handovers']} handover(s), {r['ping_pongs']} ping-pong(s)", loc="left", fontweight="bold", color=NAVY)
    ax.grid(color="#E2E8F0", alpha=0.7); ax.spines[["top", "right"]].set_visible(False)
axes[0].legend(frameon=False, loc="upper right", ncol=2)
axes[0].text(0.2, -114.6, "serving cell →", fontsize=9, color=NAVY)
axes[-1].set_xlabel("time (s)")
fig.suptitle("Step 13: same walk, three handover rules (red lines = handovers; strip at bottom = serving cell)",
             fontsize=13, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.97))
out = os.path.join("figures", "step13_three_rules.png")
fig.savefig(out, dpi=140)
print(f"\nSaved {out} and figures/step14_summary.csv")
