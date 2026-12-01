"""
Step 5: build the scripted three-cell scenario and save its signal series.

The car starts next to A, passes B and ends next to C. Two decision points are built in:
  * A-B boundary (about 0.75 km): the two signals are close for a while and the noise makes
    the stronger cell flip back and forth: the test for ping-pong.
  * B-C boundary: at 2.12 km the road turns behind a building that blocks B by 18 dB:
    the test for a too-late handover.

Run:  python step5_scenario.py
Output: printed statistics + figures/step5_signals.csv + figures/step5_scenario.png
"""
import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

import config as cfg
from scenario import journey

J = journey()
x, t, tr = J["x_km"], J["t_s"], J["traces"]
R = np.vstack(tr)
best = R.argmax(axis=0)
names = cfg.CELL_NAMES

os.makedirs("figures", exist_ok=True)
with open(os.path.join("figures", "step5_signals.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["t_s", "x_km"] + [f"rsrp_{n}_dbm" for n in names] + ["strongest_cell"])
    for i in range(len(t)):
        w.writerow([f"{t[i]:.1f}", f"{x[i]:.3f}"] + [f"{tr[c][i]:.2f}" for c in range(3)] + [names[best[i]]])
print(f"Journey: {x[-1] - x[0]:.1f} km at {cfg.SPEED_M_S * 3.6:.0f} km/h = {t[-1]:.0f} s, {len(t):,} samples "
      f"-> figures/step5_signals.csv\n")

print(f"{'boundary':<12} {'zone (km)':>12} {'strongest flips':>16} {'time within 3 dB':>17} {'lowest strongest':>17}")
zones = {"A-B": (0.45, 1.05, 0, 1), "B-C": (1.95, 2.55, 1, 2)}
for name, (lo, hi, c1, c2) in zones.items():
    m = (x >= lo) & (x <= hi)
    flips = int(np.count_nonzero(np.diff(best[m]) != 0))
    close = np.count_nonzero(np.abs(tr[c1][m] - tr[c2][m]) <= 3) * cfg.SAMPLE_MS / 1000
    low = R.max(axis=0)[m].min()
    print(f"{name:<12} {lo:>5.2f}-{hi:<5.2f} {flips:>16} {close:>15.1f} s {low:>13.1f} dBm")
i_c = np.searchsorted(x, cfg.CORNER_KM)
print(f"\nAt the corner ({cfg.CORNER_KM} km, t = {t[i_c]:.1f} s) B falls from {tr[1][i_c - 1]:.1f} to {tr[1][i_c]:.1f} dBm "
      f"(RLF threshold {cfg.RLF_THRESHOLD_DBM:g}); C is {tr[2][i_c]:.1f} dBm.")
below = [(R[c] < cfg.RLF_THRESHOLD_DBM) for c in range(3)]
for c in range(3):
    print(f"   cell {names[c]} below {cfg.RLF_THRESHOLD_DBM:g} dBm on {below[c].mean():.0%} of the route")
print(f"   strongest cell below {cfg.RLF_THRESHOLD_DBM:g} dBm: {np.count_nonzero(R.max(axis=0) < cfg.RLF_THRESHOLD_DBM)} samples "
      "(coverage is complete if the phone is always on the best cell)")

# ---------------- figure ----------------
NAVY, RED, GREY = "#0B1F3D", "#D64541", "#6B7785"
COL = ["#17A2C4", "#7B5CC4", "#2E9E6A"]
fig, (mx, ax, bx) = plt.subplots(3, 1, figsize=(15, 9.5), gridspec_kw={"height_ratios": [1.1, 3, 0.45]}, sharex=True)
mx.plot([x[0], x[-1]], [0, 0], color=GREY, lw=6, solid_capstyle="round")
mx.text(x[0], -0.08, "road (car drives left to right)", color=GREY, fontsize=10, va="top")
for c, cx in enumerate(cfg.CELL_X_KM):
    mx.add_patch(Circle((cx, cfg.CELL_Y_KM), 0.035, color=COL[c]))
    mx.text(cx, cfg.CELL_Y_KM + 0.07, f"mast {names[c]}", ha="center", color=COL[c], fontweight="bold")
mx.add_patch(Rectangle((cfg.CORNER_KM, 0.035), 0.12, 0.09, color="#8A6E4B"))
mx.text(cfg.CORNER_KM + 0.14, 0.08, "building blocks B", color="#8A6E4B", fontsize=10, va="center")
mx.set_ylim(-0.17, 0.25); mx.axis("off")
mx.set_title("Scripted journey: road past three masts, 1.5 km apart", loc="left", fontweight="bold", color=NAVY)

for c in range(3):
    ax.plot(x, tr[c], color=COL[c], lw=1, label=f"cell {names[c]}")
ax.axhline(cfg.RLF_THRESHOLD_DBM, color=RED, ls=":", lw=1.5)
ax.text(1.05, -131, f"dotted line: RLF threshold {cfg.RLF_THRESHOLD_DBM:g} dBm", color=RED, fontweight="bold",
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.85))
for name, (lo, hi, _, _) in zones.items():
    ax.axvspan(lo, hi, color="#F28C18", alpha=0.08)
    ax.text((lo + hi) / 2, -62, f"{name} decision zone", ha="center", color="#B5651D", fontweight="bold")
ax.annotate(f"corner: B drops {cfg.CORNER_LOSS_DB:g} dB", (cfg.CORNER_KM, tr[1][i_c]), xytext=(cfg.CORNER_KM - 0.75, -127),
            color=RED, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED),
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85))
ax.set_ylim(-135, -55); ax.set_ylabel("RSRP (dBm)"); ax.grid(alpha=0.3)
ax.legend(loc="upper right", frameon=False, ncol=3)
ax.set_title("Signal series of the three cells along the route (path loss + shadowing + fading + corner)",
             loc="left", fontweight="bold", color=NAVY)
ax.spines[["top", "right"]].set_visible(False)
bx.bar(x, 1, width=x[1] - x[0], align="edge", color=[COL[b] for b in best])
bx.set_yticks([]); bx.set_title("strongest cell at each sample", loc="left", fontsize=10, color=NAVY)
for sp in bx.spines.values():
    sp.set_visible(False)
bx.set_xlabel("position along the road (km); 1 km = 100 s at 36 km/h")
fig.suptitle("Step 5: the scripted three-cell scenario A -> B -> C", fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.96))
out = os.path.join("figures", "step5_scenario.png")
fig.savefig(out, dpi=130)
print(f"\nSaved {out}")
