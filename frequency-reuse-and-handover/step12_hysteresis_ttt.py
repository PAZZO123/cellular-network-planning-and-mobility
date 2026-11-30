"""
Step 12: hysteresis + time-to-trigger (TTT). Track how many consecutive samples the
entering condition (neighbour > serving + margin) has held, and execute the handover
only once that streak reaches the TTT length (default 5 samples = 0.5 s). The streak
resets whenever the condition breaks. Rerun on the same series and record the count.

Also sweeps TTT from 1 to 10 samples (3 dB margin) to show the price: later handovers.

Run:  python step12_hysteresis_ttt.py [--margin 3] [--ttt 5]
Output: printed handover list + figures/step12_hysteresis_ttt.png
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
ap.add_argument("--margin", type=float, default=3.0, help="hysteresis margin, dB")
ap.add_argument("--ttt", type=int, default=5, help="time-to-trigger, samples (1 sample = 0.1 s)")
args = ap.parse_args()
H, T = args.margin, args.ttt

n = 300
*_, cell_a = serving_trace(n)
*_, cell_b = neighbour_trace(n)
t = np.arange(n) * SAMPLE_PERIOD_S

_, naive_ho = naive_rule(cell_a, cell_b)
_, hyst_ho = run_rule(cell_a, cell_b, hysteresis_db=H, ttt_samples=1)
streak = []
serving, handovers = run_rule(cell_a, cell_b, hysteresis_db=H, ttt_samples=T, streak_log=streak)
streak = np.array(streak)

print(f"Hysteresis {H:g} dB + TTT {T} samples ({T * SAMPLE_PERIOD_S:.1f} s): {len(handovers)} handover(s)")
for k, h in enumerate(handovers, 1):
    frm, to = CELL_NAMES[serving[h - 1]], CELL_NAMES[serving[h]]
    print(f"  {k}. t = {t[h]:5.1f} s   {frm} -> {to}   (condition held from t = {t[h - T + 1]:.1f} s)")
print(f"Ping-pong events: {ping_pongs(handovers, serving)}")
print(f"Compare: naive {len(naive_ho)}, hysteresis only {len(hyst_ho)}, hysteresis + TTT {len(handovers)}")
starts = (streak[1:] > 0) & (streak[:-1] == 0)
print(f"Times the timer started but was reset before reaching {T}: {int(starts.sum()) + int(streak[0] > 0) - len(handovers)}"
      f"  <- each one is a spike that the TTT filtered out")
print(f"First handover: naive {t[naive_ho[0]]:.1f} s, hysteresis {t[hyst_ho[0]]:.1f} s, hysteresis + TTT {t[handovers[0]]:.1f} s")

print(f"\nTTT sweep with {H:g} dB margin (same walk):")
sweep = []
for ttt in range(1, 11):
    s_log, ho = run_rule(cell_a, cell_b, hysteresis_db=H, ttt_samples=ttt)
    sweep.append((ttt, len(ho), ping_pongs(ho, s_log), t[ho[0]]))
    print(f"  TTT {ttt:2d} ({ttt * SAMPLE_PERIOD_S:.1f} s): {len(ho)} handovers, {sweep[-1][2]} ping-pongs, first at {sweep[-1][3]:.1f} s")

NAVY, ORANGE, RED, GREEN, GREY = "#0B1F3D", "#F28C18", "#D64541", "#2E9E6A", "#8A97AB"
fig = plt.figure(figsize=(14, 7.5))
gs = fig.add_gridspec(2, 2, width_ratios=[2.2, 1], height_ratios=[1.4, 1])
ax, tx, sx = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[:, 1])
lo, hi = 100, 230
sl = slice(lo, hi)
for k in range(lo, hi):
    ax.axvspan(t[k] - SAMPLE_PERIOD_S / 2, t[k] + SAMPLE_PERIOD_S / 2, color="#D5EEF5" if serving[k] == 0 else "#FDEBD5", lw=0)
ax.plot(t[sl], cell_a[sl], color=NAVY, lw=1.5, label="cell A")
ax.plot(t[sl], cell_b[sl], color=ORANGE, lw=1.5, label="cell B")
ax.plot(t[sl], (np.where(serving == 0, cell_a, cell_b) + H)[sl], color=GREEN, lw=1, ls="--", label=f"serving + {H:g} dB")
for h in handovers:
    ax.axvline(t[h], color=RED, lw=2)
ax.set_title(f"Step 12: {H:g} dB + TTT {T} samples → {len(handovers)} handover (hysteresis only: {len(hyst_ho)}, naive: {len(naive_ho)})",
             loc="left", fontweight="bold", color=NAVY)
ax.set_ylabel("RSRP (dBm)"); ax.legend(frameon=False, loc="lower left", fontsize=9, ncol=3)
ax.grid(color="#E2E8F0", alpha=0.6); ax.spines[["top", "right"]].set_visible(False)

tx.step(t[sl], streak[sl], where="mid", color=NAVY, lw=1.5)
tx.axhline(T, color=RED, ls="--", lw=1.2); tx.text(t[hi - 1], T + 0.2, f"TTT = {T}", color=RED, ha="right")
tx.set_title("TTT timer: counts consecutive samples above the bar; resets to 0 when the condition breaks", loc="left", fontsize=10, color=NAVY)
tx.set_xlabel("time (s)"); tx.set_ylabel("streak"); tx.set_ylim(0, T + 1.5)
tx.grid(color="#E2E8F0", alpha=0.6); tx.spines[["top", "right"]].set_visible(False)
tx.set_xlim(ax.get_xlim())

tt = [s[0] for s in sweep]
sx.plot(tt, [s[1] for s in sweep], marker="o", color=RED, lw=2, label="handovers")
sx.axhline(1, color=GREEN, ls=":", lw=1.5)
sx.set_xlabel("TTT (samples of 0.1 s)"); sx.set_ylabel("handovers", color=RED)
sx2 = sx.twinx()
sx2.plot(tt, [s[3] for s in sweep], marker="s", color=GREY, lw=1.5, label="first handover time")
sx2.set_ylabel("first handover (s)", color=GREY)
sx.axvline(T, color=GREY, ls="--", lw=1)
sx.set_title("TTT sweep (3 dB margin)", loc="left", fontweight="bold", color=NAVY)
sx.grid(color="#E2E8F0"); sx.spines[["top"]].set_visible(False)
fig.tight_layout()
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step12_hysteresis_ttt.png")
fig.savefig(out, dpi=140)
print(f"\nSaved {out}")
