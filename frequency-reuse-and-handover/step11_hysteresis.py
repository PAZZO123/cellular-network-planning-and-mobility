"""
Step 11: hysteresis-only trigger. Hand over only when the neighbour exceeds the
serving cell by MORE than a chosen margin (default 3 dB). Rerun over the same
series as steps 9-10 and record the new handover count.

Also sweeps the margin from 0 to 6 dB, to show how the count falls as the margin grows.

Run:  python step11_hysteresis.py [--margin 3]
Output: printed handover list + figures/step11_hysteresis.png
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from handover import CELL_NAMES, naive_rule, ping_pongs, run_rule
from signals import SAMPLE_PERIOD_S, neighbour_trace, serving_trace

ap = argparse.ArgumentParser()
ap.add_argument("--margin", type=float, default=3.0, help="hysteresis margin in dB")
args = ap.parse_args()
H = args.margin

n = 300
*_, cell_a = serving_trace(n)
*_, cell_b = neighbour_trace(n)
t = np.arange(n) * SAMPLE_PERIOD_S

_, naive_ho = naive_rule(cell_a, cell_b)
serving, handovers = run_rule(cell_a, cell_b, hysteresis_db=H, ttt_samples=1)
pp = ping_pongs(handovers, serving)

print(f"Hysteresis rule (neighbour must be > serving + {H:g} dB): {len(handovers)} handovers  (naive rule: {len(naive_ho)})")
for k, h in enumerate(handovers, 1):
    frm, to = CELL_NAMES[serving[h - 1]], CELL_NAMES[serving[h]]
    lead = (cell_b[h] - cell_a[h]) if to == "B" else (cell_a[h] - cell_b[h])
    gap = "" if k == 1 else f"   ({(h - handovers[k - 2]) * SAMPLE_PERIOD_S:.1f} s after the previous one)"
    print(f"  {k}. t = {t[h]:5.1f} s   {frm} -> {to}   new cell ahead by {lead:4.1f} dB{gap}")
print(f"Ping-pong events (back within 1 s): {pp}")
print(f"First handover: t = {t[handovers[0]]:.1f} s (naive: {t[naive_ho[0]]:.1f} s) -> {(handovers[0] - naive_ho[0]) * SAMPLE_PERIOD_S:.1f} s later")

print("\nMargin sweep (same walk):")
sweep = []
for m in np.arange(0, 6.5, 0.5):
    s_log, ho = run_rule(cell_a, cell_b, hysteresis_db=m, ttt_samples=1)
    sweep.append((m, len(ho), ping_pongs(ho, s_log), t[ho[0]] if ho else None))
    print(f"  {m:3.1f} dB: {len(ho):2d} handovers, {sweep[-1][2]:2d} ping-pongs, first at {sweep[-1][3]:.1f} s")

NAVY, ORANGE, RED, GREEN = "#0B1F3D", "#F28C18", "#D64541", "#2E9E6A"
fig, (ax, sx) = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [2.2, 1]})
lo, hi = 100, 230
sl = slice(lo, hi)
for k in range(lo, hi):
    ax.axvspan(t[k] - SAMPLE_PERIOD_S / 2, t[k] + SAMPLE_PERIOD_S / 2, color="#D5EEF5" if serving[k] == 0 else "#FDEBD5", lw=0)
ax.plot(t[sl], cell_a[sl], color=NAVY, lw=1.5, label="cell A")
ax.plot(t[sl], cell_b[sl], color=ORANGE, lw=1.5, label="cell B")
serving_level = np.where(serving == 0, cell_a, cell_b)
ax.plot(t[sl], (serving_level + H)[sl], color=GREEN, lw=1, ls="--", label=f"serving + {H:g} dB (bar to beat)")
for h in handovers:
    ax.axvline(t[h], color=RED, lw=1.5)
ax.set_title(f"Step 11: {H:g} dB hysteresis → {len(handovers)} handovers (naive: {len(naive_ho)})", loc="left", fontweight="bold", color=NAVY)
ax.set_xlabel("time (s)"); ax.set_ylabel("RSRP (dBm)"); ax.legend(frameon=False, loc="lower left", fontsize=9, ncol=2)
ax.grid(color="#E2E8F0", alpha=0.6); ax.spines[["top", "right"]].set_visible(False)

ms = [s[0] for s in sweep]
sx.plot(ms, [s[1] for s in sweep], marker="o", color=RED, lw=2, label="handovers")
sx.plot(ms, [s[2] for s in sweep], marker="s", color=NAVY, lw=1.5, label="ping-pongs")
sx.axhline(1, color=GREEN, ls=":", lw=1.5); sx.text(5.9, 1.6, "ideal = 1", color=GREEN, ha="right")
sx.axvline(H, color="#8A97AB", ls="--", lw=1)
sx.set_title("Margin sweep", loc="left", fontweight="bold", color=NAVY)
sx.set_xlabel("hysteresis margin (dB)"); sx.set_ylabel("count"); sx.legend(frameon=False)
sx.grid(color="#E2E8F0"); sx.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step11_hysteresis.png")
fig.savefig(out, dpi=140)
print(f"\nSaved {out}")
