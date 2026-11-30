"""
Step 8: generate a matching neighbour-cell RSRP series with an upward trend
(device approaching), its own random walk and independent noise, chosen so the
two curves cross and then stay close for a stretch.

Run:  python step8_neighbour_trace.py [--start -98] [--slope 0.05] [--seed 2]
Output: printed crossing statistics + figures/step8_both_traces.png
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from signals import SAMPLE_PERIOD_S, crossing_stats, neighbour_trace, serving_trace

ap = argparse.ArgumentParser()
ap.add_argument("--start", type=float, default=-98.0, help="neighbour starting RSRP, dBm")
ap.add_argument("--slope", type=float, default=0.05, help="neighbour trend, dB per sample (positive = approaching)")
ap.add_argument("--seed", type=int, default=2)
args = ap.parse_args()

n = 300
*_, serving = serving_trace(n)                                            # exactly the step 7 trace
s_trend = -75.0 + -0.08 * np.arange(n)
n_trend, _, _, neighbour = neighbour_trace(n, args.start, args.slope, seed=args.seed)
t = np.arange(n) * SAMPLE_PERIOD_S
st = crossing_stats(serving, neighbour, close_db=3.0)

print(f"Neighbour trend: {args.start:.0f} dBm rising {args.slope} dB/sample  ({n_trend[-1]:.1f} dBm after {t[-1] + SAMPLE_PERIOD_S:.0f} s)")
print(f"First time the neighbour is stronger : sample {st['first_cross']}  (t = {st['first_cross'] * SAMPLE_PERIOD_S:.1f} s)")
print(f"'Which cell is stronger' flips        : {st['flips']} times  <- each flip would be a handover for a naive rule")
print(f"Within ±3 dB of each other            : {st['close_samples']} samples ({st['close_samples'] * SAMPLE_PERIOD_S:.1f} s), "
      f"from t = {st['close_first'] * SAMPLE_PERIOD_S:.1f} s to {st['close_last'] * SAMPLE_PERIOD_S:.1f} s")

NAVY, ORANGE, RED = "#0B1F3D", "#F28C18", "#D64541"
fig, ax = plt.subplots(figsize=(11, 5.2))
lo, hi = st["close_first"] * SAMPLE_PERIOD_S, st["close_last"] * SAMPLE_PERIOD_S
ax.axvspan(lo, hi, color="#FBE4E2", label="curves within ±3 dB (the confusing zone)")
ax.plot(t, serving, color=NAVY, lw=1.5, label="serving cell A (moving away)")
ax.plot(t, neighbour, color=ORANGE, lw=1.5, label="neighbour cell B (approaching)")
ax.plot(t, s_trend, color=NAVY, lw=1, ls="--"); ax.plot(t, n_trend, color=ORANGE, lw=1, ls="--")
flip_idx = np.nonzero((neighbour > serving)[1:] != (neighbour > serving)[:-1])[0] + 1
ax.scatter(t[flip_idx], serving[flip_idx], color=RED, s=18, zorder=5, label=f"stronger cell flips ({len(flip_idx)})")
ax.set_xlabel("time (s)"); ax.set_ylabel("RSRP (dBm)")
ax.set_title("Step 8: serving and neighbour signals cross, then stay close for a while", fontweight="bold", color=NAVY, loc="left")
ax.legend(frameon=False, loc="lower left", fontsize=9)
ax.grid(color="#E2E8F0"); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step8_both_traces.png")
fig.savefig(out, dpi=140)
print(f"Saved {out}")
