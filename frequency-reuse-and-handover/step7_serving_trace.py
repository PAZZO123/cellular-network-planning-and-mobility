"""
Step 7: generate a synthetic serving-cell RSRP series of about 300 samples from
a starting value, a downward linear trend (device moving away), a random-walk
component (cumulative small Gaussian steps), and independent Gaussian noise.

Run:  python step7_serving_trace.py [--seed 1] [--slope -0.08] [--walk 0.3] [--noise 2.0]
Output: printed statistics + figures/step7_serving_trace.png (each component and the sum)
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from signals import SAMPLE_PERIOD_S, serving_trace

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=1, help="random seed (same seed = same trace, so results are repeatable)")
ap.add_argument("--start", type=float, default=-75.0, help="starting RSRP, dBm")
ap.add_argument("--slope", type=float, default=-0.08, help="trend, dB per sample (negative = moving away)")
ap.add_argument("--walk", type=float, default=0.3, help="random-walk step size (std dev), dB")
ap.add_argument("--noise", type=float, default=2.0, help="independent noise (std dev), dB")
args = ap.parse_args()

n = 300
trend, walk, noise, rsrp = serving_trace(n, args.start, args.slope, args.walk, args.noise, args.seed)
t = np.arange(n) * SAMPLE_PERIOD_S

print(f"Serving-cell RSRP: {n} samples, one every {SAMPLE_PERIOD_S * 1000:.0f} ms ({t[-1] + SAMPLE_PERIOD_S:.0f} s of movement)")
print(f"  trend    : {trend[0]:.1f} -> {trend[-1]:.1f} dBm  (total change {trend[-1] - trend[0]:+.1f} dB)")
print(f"  walk     : wanders between {walk.min():+.1f} and {walk.max():+.1f} dB (slow, correlated)")
print(f"  noise    : std dev {noise.std():.2f} dB (fast, independent)")
print(f"  RSRP     : starts {rsrp[0]:.1f}, ends {rsrp[-1]:.1f}, min {rsrp.min():.1f}, max {rsrp.max():.1f} dBm")
print(f"  correlation of consecutive samples: walk {np.corrcoef(walk[:-1], walk[1:])[0, 1]:.2f}, noise {np.corrcoef(noise[:-1], noise[1:])[0, 1]:.2f}")

NAVY, CYAN, ORANGE, GREY = "#0B1F3D", "#17A2C4", "#F28C18", "#8A97AB"
fig, axes = plt.subplots(4, 1, figsize=(10, 10), sharex=True)
parts = [(trend, "1. Trend: path loss as the phone moves away", NAVY, "dBm"),
         (walk, "2. Random walk: slow shadowing (buildings, trees)", CYAN, "dB"),
         (noise, "3. Independent noise: fast fading and measurement error", GREY, "dB"),
         (rsrp, "Sum = serving-cell RSRP the phone measures", ORANGE, "dBm")]
for ax, (y, title, col, unit) in zip(axes, parts):
    ax.plot(t, y, color=col, lw=1.6 if col != GREY else 1.0)
    if y is rsrp:
        ax.plot(t, trend, color=NAVY, lw=1.2, ls="--", label="trend alone")
        ax.legend(frameon=False, loc="upper right")
    ax.set_title(title, loc="left", fontweight="bold", color=NAVY)
    ax.set_ylabel(unit)
    ax.grid(color="#E2E8F0"); ax.spines[["top", "right"]].set_visible(False)
axes[-1].set_xlabel("time (s)")
fig.suptitle("Step 7: building a realistic serving-cell signal from three parts", fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.97))
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step7_serving_trace.png")
fig.savefig(out, dpi=140)
print(f"Saved {out}")
